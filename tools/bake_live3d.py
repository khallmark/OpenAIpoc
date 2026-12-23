#!/usr/bin/env python3
# /// script
# dependencies = ["numpy", "pillow", "meshoptimizer"]
# ///
"""Pack the model library's vehicles and vehicle equipment for the live3d mod.

  uv run tools/bake_live3d.py build/mods/live3d/models.dat

The GLB files stay the only source. Every model keeps its full detail as level
0 and gains simpler levels. Each level states its largest error in model units,
so the renderer can pick one from the size on screen. Equipment is stored apart
from the hulls and joins them at the sockets named by the game's layout slot.

The header is text, one record per line, and ends at a blank line. Offsets are
in bytes from there. All binary data is little endian:

  model KEY VERTEX_OFFSET COUNT INDEX_OFFSET COUNT TEXTURE_OFFSET SIZE
  part LEVEL ERROR FIRST COUNT TEXTURED R G B METAL ROUGH GLOW_R GLOW_G GLOW_B MOVE
  move fan|flame ROOT and a column-major 4x4 matrix
  slot NUMBER HIDDEN and a column-major 4x4 matrix

MOVE is 0, or the number of the model's `move` line that places the part: a fan
turns about its Z axis and a flame grows from ROOT on it. A model of a damaged
craft has `:damaged` after its key.

A vertex is eight floats: position, normal and texture coordinates. A model has
three square RGB textures with full mip chains: colour at SIZE, then surface and
normals at half of it.
"""

from __future__ import annotations

import argparse
import io
import json
import struct
import sys
from pathlib import Path

import meshoptimizer
import numpy as np
from PIL import Image

LIBRARY = Path(__file__).parent / "city-explorer/models/glb"
RATIOS = (0.35, 0.1, 0.03)
SHARP_ZOOM = 12  # Pixels per unit up to which the colour stays sharp
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


class Glb:
    def __init__(self, path: Path):
        data = path.read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        self.json = json.loads(data[20 : 20 + size])
        self.data = data[28 + size :]
        self.info = self.json["scenes"][0]["extras"]["openapoc"]

    def view(self, index: int) -> bytes:
        v = self.json["bufferViews"][index]
        start = v.get("byteOffset", 0)
        return self.data[start : start + v["byteLength"]]

    def array(self, index: int) -> np.ndarray:
        a = self.json["accessors"][index]
        if self.json["bufferViews"][a["bufferView"]].get("byteStride"):
            raise ValueError("interleaved accessors are not supported")
        width = WIDTHS[a["type"]]
        flat = np.frombuffer(self.view(a["bufferView"]), TYPES[a["componentType"]],
                             a["count"] * width, a.get("byteOffset", 0))
        return flat.reshape(-1, width) if width > 1 else flat

    def nodes(self):
        """Yield every node with its matrix in model space."""

        def visit(index, parent):
            node = self.json["nodes"][index]
            world = parent @ local_matrix(node)
            yield node, world
            for child in node.get("children", []):
                yield from visit(child, world)

        for root in self.json["scenes"][0]["nodes"]:
            yield from visit(root, np.eye(4))


def local_matrix(node: dict) -> np.ndarray:
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    m = np.eye(4)
    m[:3, :3] = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]) * np.array(node.get("scale", (1, 1, 1)))
    m[:3, 3] = node.get("translation", (0, 0, 0))
    return m


def simplify(indices: np.ndarray, vertices: np.ndarray, ratio: float) -> tuple[np.ndarray, float]:
    """Return fewer triangles over the same vertices and the error in units."""
    positions = np.ascontiguousarray(vertices[:, :3], np.float32)
    target = max(12, int(len(indices) * ratio) // 3 * 3)
    out, error = np.zeros(len(indices), np.uint32), np.zeros(1, np.float32)
    count = meshoptimizer.simplify(out, indices, positions, target_index_count=target,
                                   target_error=0.2, result_error=error,
                                   options=meshoptimizer.SIMPLIFY_PRUNE)
    # Many small closed parts can stop the careful method early. Far away only
    # the silhouette matters, so let the other method merge them.
    if count > target * 2:
        count = meshoptimizer.simplify_sloppy(out, indices, positions, target_index_count=target,
                                              target_error=0.2, result_error=error)
    return out[:count].copy(), float(error[0]) * float(meshoptimizer.simplify_scale(positions))


def material(glb: Glb, index: int) -> tuple:
    m = glb.json["materials"][index]
    pbr = m.get("pbrMetallicRoughness", {})
    strength = m.get("extensions", {}).get("KHR_materials_emissive_strength", {})
    glow = np.array(m.get("emissiveFactor", (0, 0, 0))) * strength.get("emissiveStrength", 1)
    textured = "baseColorTexture" in pbr
    return (int(textured), *(pbr.get("baseColorFactor", (1, 1, 1, 1))[:3]),
            pbr.get("metallicFactor", 1), pbr.get("roughnessFactor", 1), *glow)


def maps(glb: Glb) -> dict[str, Image.Image]:
    """The model's three pictures. Every textured material shares them."""
    g, found = glb.json, {}
    for m in g["materials"]:
        pbr = m.get("pbrMetallicRoughness", {})
        for name, texture in (("color", pbr.get("baseColorTexture")),
                              ("surface", pbr.get("metallicRoughnessTexture")),
                              ("normal", m.get("normalTexture"))):
            if texture is None:
                continue
            source = g["textures"][texture["index"]]["source"]
            if found.setdefault(name, source) != source:
                raise ValueError(f"materials use different {name} pictures")
    return {k: Image.open(io.BytesIO(glb.view(g["images"][v]["bufferView"]))).convert("RGB")
            for k, v in found.items()}


def texture_size(vertices: np.ndarray, indices: np.ndarray, limit: int) -> int:
    """The smallest size that gives a texel per pixel at SHARP_ZOOM."""
    p, uv = vertices[indices, :3].reshape(-1, 3, 3), vertices[indices, 6:].reshape(-1, 3, 2)
    area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum()
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    share = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()
    size = 64
    while size < limit and size * np.sqrt(share / max(area, 1e-6)) < SHARP_ZOOM:
        size *= 2
    return size


def bake(glb: Glb) -> tuple[list[str], np.ndarray, np.ndarray, bytes, int]:
    mount = np.eye(4)
    for node, world in glb.nodes():
        if node.get("name") == "mount":
            mount = np.linalg.inv(world)
    groups: dict[tuple, list[np.ndarray]] = {}
    vertices, base, records, moves = [], 0, [], 0
    slots = glb.info.get("slots") or {}
    for node, world in glb.nodes():
        name = node.get("name", "")
        world = mount @ world
        if name in slots:
            hidden = int(name in (glb.info.get("hidden") or []))
            values = " ".join(f"{v:.6g}" for v in world.T.reshape(-1))
            records.append(f"slot {int(name[5:])} {hidden} {values}")
        if "mesh" not in node:
            continue
        move, kind = 0, next((k for k in ("fan", "flame") if name.startswith(k)), None)
        if kind:
            moves += 1
            move = moves
            top = max(glb.array(p["attributes"]["POSITION"])[:, 2].max()
                      for p in glb.json["meshes"][node["mesh"]]["primitives"])
            values = " ".join(f"{v:.6g}" for v in world.T.reshape(-1))
            records.append(f"move {kind} {top:.6g} {values}")
            world = np.eye(4)
        turn = np.linalg.inv(world[:3, :3]).T
        for p in glb.json["meshes"][node["mesh"]]["primitives"]:
            at = p["attributes"]
            points = glb.array(at["POSITION"]) @ world[:3, :3].T + world[:3, 3]
            normals = glb.array(at["NORMAL"]) @ turn.T
            normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
            uv = glb.array(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(points), 2))
            vertices.append(np.hstack([points, normals, uv]).astype("<f4"))
            faces = glb.array(p["indices"]).astype(np.uint32) + base
            groups.setdefault((*material(glb, p["material"]), move), []).append(faces)
            base += len(points)
    vertex = np.vstack(vertices)
    shapes = {key: np.concatenate(faces) for key, faces in groups.items()}
    index, first = [], 0
    for level, ratio in enumerate((1.0, *RATIOS)):
        # Lamps are a few triangles each and set the colour of a distant craft.
        made = {k: simplify(f, vertex, ratio) if level and k[0] else (f, 0.0)
                for k, f in shapes.items()}
        error = max(e for _, e in made.values())
        for key, (faces, _) in made.items():
            if len(faces):
                values = " ".join(f"{v:.6g}" for v in key)
                records.append(f"part {level} {error:.6g} {first} {len(faces)} {values}")
                index.append(faces)
                first += len(faces)
    pictures, pixels, size = maps(glb), b"", 0
    if pictures:
        painted = np.concatenate([f for k, f in shapes.items() if k[0]])
        size = texture_size(vertex, painted, max(i.width for i in pictures.values()))
        for name, side in (("color", size), ("surface", size // 2), ("normal", size // 2)):
            picture = pictures[name]
            while side:
                pixels += picture.resize((side, side), Image.Resampling.BOX).tobytes()
                side //= 2
    return records, vertex, np.concatenate(index).astype("<u4"), pixels, size


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--library", type=Path, default=LIBRARY)
    args = parser.parse_args()
    header, blobs, offset, count = ["OAL2"], [], 0, 0

    def store(blob: bytes) -> int:
        nonlocal offset
        start = offset
        blobs.append(blob)
        offset += len(blob)
        return start

    for path in sorted(args.library.glob("*.glb")):
        glb = Glb(path)
        # Battle models have other units.
        if glb.info["kind"] not in ("craft", "ufo", "pod"):
            continue
        keys = glb.info.get("covers", [])
        if base := glb.info.get("variantOf"):
            keys = [f"{k}:damaged" for k in Glb(args.library / f"{base}.glb").info["covers"]]
        records, vertex, index, pixels, size = bake(glb)
        places = (store(vertex.tobytes()), len(vertex), store(index.tobytes()), len(index),
                  store(pixels), size)
        for key in keys:
            header += [f"model {key} " + " ".join(map(str, places)), *records]
            count += 1
        levels: dict[int, list] = {}
        for r in (r.split() for r in records if r.startswith("part")):
            level = levels.setdefault(int(r[1]), [0, float(r[2])])
            level[0] += int(r[4]) // 3
        print(f"{path.stem:32} {size:5} px  " +
              "  ".join(f"{n} (±{e:.2f})" for n, e in levels.values()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as out:
        out.write(("\n".join(header) + "\n\n").encode())
        for blob in blobs:
            out.write(blob)
    print(f"{count} models, {args.output.stat().st_size / 2**20:.1f} MiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
