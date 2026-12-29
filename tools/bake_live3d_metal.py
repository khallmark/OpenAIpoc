#!/usr/bin/env python3
"""Bake Live3D's GL shader strings into native Metal stages and binding tables.

    python3 tools/bake_live3d_metal.py build-ios/game/ui/live3d path/to/metalshaders.h

Requires glslangValidator and spirv-cross on PATH. No target executable is run.
"""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path


TILEVIEW = Path(__file__).resolve().parents[1] / "game/ui/tileview"
VERSION = "#version 300 es"
TARGETS = {"2d": 0x0DE1, "3d": 0x806F, "2d_array": 0x8C1A}
# These are GL depth attachments read as sampler2D, not comparison samplers.
DEPTH_READS = {"skyDepth", "sceneDepth", "oddGlass", "evenGlass", "depthMap"}


def sources(directory):
    # bake_viewer_shaders.mjs emits one raw string per shader. bake_battle_shaders.mjs
    # splits the longer ones into adjacent literals, including mid-line splits.
    strings = {}
    for stem in ("city", "model", "ground", "unit"):
        header = (directory / f"{stem}shaders.h").read_text()
        literals = re.findall(
            r'constexpr char (\w+)\[\]\s*=\s*R"(GLSL|glsl)\((.*?)\)\2"\s*;', header, re.S
        )
        if not literals or len(literals) != header.count("constexpr char "):
            raise ValueError(f"Unexpected string declarations in {stem}shaders.h")
        for name, tag, body in literals:
            strings[name] = re.sub(rf'\){tag}"\s*R"{tag}\(', '', body)

    # GroundGL::rich replaces just the version directive when materials are named.
    for name in ("groundFragment", "compositeFragment"):
        strings[name + "Rich"] = strings[name].replace(VERSION, strings["surfaceHeader"], 1)

    city = (TILEVIEW / "citygl.cpp").read_text()
    ground = (TILEVIEW / "groundgl.cpp").read_text()
    # The anonymous backdrop stages and city cell test are literal C++ strings.
    strings["cellFragment"], strings["cityBackdropVertex"], strings["cityBackdropFragment"] = (
        re.findall(r'R"\((#version .*?)\)"', city, re.S)
    )
    strings["groundBackdropVertex"], strings["groundBackdropFragment"] = re.findall(
        r'R"\((#version .*?)\)"', ground, re.S
    )
    strings["emptyFragment"] = json.loads(re.search(r'"#version [^"\n]+"', city).group())

    debris = (TILEVIEW / "live3d/debris.cpp").read_text()
    for stage in ("vertex", "fragment"):
        prefix, snippet, body = re.search(
            rf'{stage}Shader\s*=\s*std::string\((".*?")\)\s*\+\s*(\w+)\s*\+\s*R"glsl\((.*?)\)glsl"',
            debris, re.S,
        ).groups()
        strings["debris" + stage.title()] = json.loads(prefix) + strings[snippet] + body

    for name, source in strings.items():
        if name not in ("sceneProject", "sceneNearby", "surfaceHeader"):
            yield name, source


def translate(source, vertex, spv, tools):
    # Vulkan's relaxed rules put the original free uniforms in one std140 block.
    # Only the compiler input changes; lookup still uses the exact GL source.
    glsl = source.replace(VERSION, "#version 310 es", 1)
    glsl = glsl.replace("gl_VertexID", "gl_VertexIndex").replace("gl_InstanceID", "gl_InstanceIndex")
    subprocess.run(
        [tools.glslang, "--quiet", "-V", "-R", "-Os", "--set-default-uniform-block", "LiveUniforms",
         "0", "0", "--auto-map-bindings", "--auto-map-locations", "--stdin", "-S",
         "vert" if vertex else "frag", "-o", spv],
        input=glsl, text=True, check=True,
    )
    reflection = json.loads(subprocess.check_output([tools.spirv_cross, spv, "--reflect"]))
    # Row zero is GL's bottom row in every render target, so gl_FragCoord and
    # texture lookups need no further inversion. Remap clip z from [-w,w] to [0,w].
    msl = subprocess.check_output(
        [tools.spirv_cross, spv, "--msl", "--msl-version", "20300", "--flip-vert-y", "--fixup-clipspace"],
        text=True,
    )
    # Stages compile separately. A fragment can read an arbitrary subset of the
    # vertex outputs in a different order, so link by the GLSL name, not locnN.
    varyings = {v["location"]: v["name"] for v in reflection.get("outputs" if vertex else "inputs", [])}
    msl = re.sub(r'user\(locn(\d+)\)', lambda m: f'user(live_{varyings[int(m[1])]})', msl)
    return msl, reflection


def uniforms(reflection):
    if not reflection.get("ubos"):
        return 0, []
    block, = reflection["ubos"]
    fields = []
    for member in reflection["types"][block["type"]]["members"]:
        stride = member.get("array_stride", member.get("matrix_stride", 0))
        fields.append(f'{{"{member["name"]}", {member["offset"]}, {stride}}}')
    # Reflection stops after the last member; Metal includes struct tail padding.
    return (block["block_size"] + 15) & ~15, fields


def textures(msl, source):
    # The backend drops unused textures and assigns independent Metal indices.
    # Reflect the actual entry arguments, not SPIR-V descriptor bindings.
    slots = dict(re.findall(r'\bsampler (\w+)Smplr \[\[sampler\((\d+)\)\]\]', msl))
    shadows = set(re.findall(r'\bsampler2DShadow\s+(\w+)', source))
    samplers = []
    arguments = re.findall(
        r'\b(?:texture|depth)(\w+)<(\w+)> (\w+) \[\[texture\((\d+)\)\]\]', msl
    )
    if len(arguments) != msl.count("[[texture(") or len(slots) != msl.count("[[sampler("):
        raise ValueError("unrecognised Metal texture or sampler argument")
    for shape, kind, name, texture in arguments:
        compare = name in shadows
        if compare or name in DEPTH_READS:
            # Relaxed Vulkan may emit a colour texture plus spvDepthCast. Bind a
            # real depth2d throughout, including parameters of called functions.
            msl = re.sub(rf'\btexture2d<float> {name}\b', f'depth2d<float> {name}', msl)
            msl = msl.replace(f'spvDepthCast({name})', name)
            # depth2d.read/sample returns a scalar rather than float4.
            msl = re.sub(rf'(\b{name}\.(?:read|sample)\(.*?\))\.x\b', r'\1', msl)
        samplers.append(
            f'{{"{name}", {texture}, {slots.get(name, -1)}, {TARGETS[shape]:#x}, '
            f'{int(kind in ("int", "uint"))}, {int(compare)}}}'
        )
    return msl, samplers


HEADER = """// Generated by tools/bake_live3d_metal.py. Do not edit.
#pragma once
#include <cstring>
#include <vector>

namespace OpenApoc::MetalScene
{
struct Field { const char *name; int offset; int stride; };
struct Sampler { const char *name; int texture; int sampler; unsigned target; bool integer; bool depth; };
struct Shader
{
    const char *msl;
    const char *entry;
    int bytes;
    std::vector<Field> fields;
    std::vector<Sampler> samplers;
    unsigned attributes;
    unsigned integerAttributes;
    unsigned outputs;
    bool specializeOutside;
};

inline const Shader *shader(const char *source, bool vertex)
{
    struct Stage { const char *source; bool vertex; Shader shader; };
    static const Stage stages[] = {
"""
FOOTER = """    };
    for (const auto &stage : stages)
        if (stage.vertex == vertex && std::strcmp(source, stage.source) == 0)
            return &stage.shader;
    return nullptr;
}
} // namespace OpenApoc::MetalScene
"""


def stage(name, source, vertex, spv, tools):
    # These four paths (city, land, ruins and their shadows) share a shader.
    # Keep the original source as the lookup key, but let the Metal compiler
    # remove the other three paths for each pipeline.
    specialize = name in ("cityVertex", "cityFragment")
    shader = source
    if specialize:
        shader, count = re.subn(r'\buniform\s+int\s+outside\s*;',
                                'layout(constant_id = 0) const int outside = 0;', source)
        if count != 1:
            raise ValueError(f"Expected one outside selector in {name}")
    msl, reflection = translate(shader, vertex, spv, tools)
    if specialize and '[[function_constant(0)]]' not in msl:
        raise ValueError(f"Missing outside specialization in {name}")
    size, fields = uniforms(reflection)
    msl, samplers = textures(msl, source)
    # SPIR-V still includes unused attributes (e.g. skin in alienVertex),
    # whereas Metal needs a vertex descriptor only for active stage inputs.
    attributes = integers = outputs = 0
    for kind, slot in re.findall(r'\b(\w+) \w+ \[\[attribute\((\d+)\)', msl):
        bit = 1 << int(slot)
        attributes |= bit
        if kind.startswith(("int", "uint")):
            integers |= bit
    for slot in re.findall(r'\[\[color\((\d+)\)', msl):
        outputs |= 1 << int(slot)
    entry = re.search(r'^(?:vertex|fragment) \w+ (\w+)\(', msl, re.M)[1]
    return f'''        // {name}
        {{R"GLSL({source})GLSL", {int(vertex)}, {{R"MSL({msl})MSL", "{entry}", {size},
         {{{", ".join(fields)}}},
         {{{", ".join(samplers)}}}, {attributes:#x}, {integers:#x}, {outputs:#x}, {int(specialize)}}}}},
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--glslang", default="glslangValidator")
    parser.add_argument("--spirv-cross", default="spirv-cross")
    args = parser.parse_args()
    stages = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, source in sources(args.directory):
            vertex = "gl_Position" in source
            if (source, vertex) not in stages:
                try:
                    stages[source, vertex] = stage(name, source, vertex, Path(tmp) / f"{name}.spv", args)
                except Exception as e:
                    raise RuntimeError(f"Failed to bake {name}: {e}") from e
    args.output.write_text(HEADER + "".join(stages.values()) + FOOTER)


if __name__ == "__main__":
    main()
