#!/usr/bin/env python3
# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""Pack the model library's vehicles and vehicle equipment for the live3d mod.

  uv run tools/bake_live3d.py build/mods/live3d/models.dat

The GLB files stay the only source. Every model keeps its full detail as level
0, and its simpler levels are the ones that models/tiers.py put into the same
GLB. Each level states its largest error in model units, so the renderer can
pick one from the size on screen. Equipment is stored apart from the hulls and
joins them at the sockets named by the game's layout slot.

The header is text, one record per line, and ends at a blank line. Offsets are
in bytes from there. All binary data is little endian:

  people OFFSET              embedded format-2 pack of skinned City models (bake_battle_models)
  model KEY VERTEX_OFFSET COUNT INDEX_OFFSET COUNT TEXTURE_OFFSET SIZE
  part LEVEL ERROR FIRST COUNT TEXTURED R G B METAL ROUGH GLOW_R GLOW_G GLOW_B WORKS MOVE
  move fan|flame|recoil|rotor ROOT RADIUS and a column-major 4x4 matrix
  slot NUMBER HIDDEN and a column-major 4x4 matrix
  port NUMBER X Y Z            where a weapon that the hull does not show fires from, by slot
  size MIN_X MIN_Y MIN_Z MAX_X MAX_Y MAX_Z
  end X Y Z                    the outermost points to port, starboard, up and ahead
  exhaust X Y Z                where the fire of an engine inside the hull leaves
  weapon gun|beam|launcher SIZE R G B     its flash
  muzzle X Y Z                 one for each barrel
  halo X Y Z RADIUS R G B      light around the core of an energy weapon
  device lamps|sight R G B     what an item inside the hull shows outside it
  opacity A                    of a part of the dimension gate

MOVE is 0, or the number of the model's `move` line that places the part: a fan
turns about its Z axis, a flame grows from ROOT on it and a gun kicks back along
it. The glow of a part that WORKS follows its engine or weapon. A model of a
damaged craft has `:damaged` after its key. The models `effect:flame`,
`effect:flash` and `effect:shield` are unit shapes of light from effects.glb and
have no records. models/effects.js says how all of it looks. Colours are linear.
The dimension gate is one model for each of its shapes, which portals.js moves.

A vertex is eight floats: position, normal and texture coordinates. A model has
three square RGB textures with full mip chains: colour at SIZE, then surface and
normals at half of it.
"""

from __future__ import annotations

import argparse
import io
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LIBRARY = Path(__file__).parent / "city-explorer/models/glb"
EFFECTS = LIBRARY.parent / "effects.glb"
GATE = ("bubble", "pyramid", "edges", "cool", "hot")  # The parts of dimension-gate.glb
SHAPES = ("flame", "flash", "shield")  # Its ring is for looks that the game does not draw.
SHARP_ZOOM = 12  # Pixels per unit up to which the colour stays sharp
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# From models/effects.js. Only devices whose work the game's state tells are here.
POWDER = 0xFFB050
SHOTS = ((r"disruptor|stasis", 0xD788C4), (r"bolter|lancer|laser|plasma", 0xFCFCBC))
LAUNCHERS = r"missile|bomb|glm|multi-system"
# The original pictures of the alien ships show no guns. Their equipment layouts, all alike, hold
# a weapon ahead of the middle and one on each side: port and ahead, as shares of the half size.
PORTS = ((0, .5), (.8, .5), (-.8, .5))
DEVICES = {
    "advanced-control-system": ("lamps", 0x4AA0FF),
    "bio-transport-module": ("lamps", 0xDDE8FF),
    "cargo-module": ("lamps", 0xFFC070),
    "passenger-module": ("lamps", 0xFFE0B0),
    "light-weapons-control": ("sight", 0x4060FF),
    "medium-weapons-control": ("sight", 0x4060FF),
    "heavy-weapons-control": ("sight", 0x4060FF),
}


class Glb:
    def __init__(self, path: Path):
        data = path.read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        self.json = json.loads(data[20 : 20 + size])
        self.data = data[28 + size :]
        self.info = self.json["scenes"][0].get("extras", {}).get("openapoc", {})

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


def corners(glb: Glb, primitive: dict, world: np.ndarray) -> np.ndarray:
    """Return a primitive's vertices as the pack stores them."""
    at = primitive["attributes"]
    points = glb.array(at["POSITION"]) @ world[:3, :3].T + world[:3, 3]
    normals = glb.array(at["NORMAL"]) @ np.linalg.inv(world[:3, :3])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    uv = glb.array(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(points), 2))
    return np.hstack([points, normals, uv]).astype("<f4")


def errors(glb: Glb) -> list[float]:
    """The largest error of each simpler level. A new model has none until models/tiers.py ran."""
    return glb.info.get("levels", {}).get("errors", [])


def simpler(glb: Glb, node: dict, part: int) -> list[np.ndarray]:
    """The triangles of one primitive at each simpler level that models/tiers.py put into the GLB."""
    nodes, meshes = glb.json["nodes"], glb.json["meshes"]
    full = meshes[node["mesh"]]["primitives"][part]
    ids = node.get("extensions", {}).get("MSFT_lod", {}).get("ids")
    if not ids:  # A node without levels never changes.
        return [glb.array(full["indices"])] * len(errors(glb))
    out = []
    for step in ids:
        # A level may not need a material at all.
        same = [p for p in meshes[nodes[step]["mesh"]]["primitives"]
                if p["attributes"]["POSITION"] == full["attributes"]["POSITION"]]
        out.append(glb.array(same[0]["indices"]) if same else np.zeros(0, np.uint32))
    return out


def material(glb: Glb, index: int) -> tuple:
    m = glb.json["materials"][index]
    pbr = m.get("pbrMetallicRoughness", {})
    strength = m.get("extensions", {}).get("KHR_materials_emissive_strength", {})
    glow = np.array(m.get("emissiveFactor", (0, 0, 0))) * strength.get("emissiveStrength", 1)
    textured = "baseColorTexture" in pbr
    return (int(textured), *(pbr.get("baseColorFactor", (1, 1, 1, 1))[:3]),
            pbr.get("metallicFactor", 1), pbr.get("roughnessFactor", 1), *glow)


def linear(color: int) -> list[float]:
    parts = [(color >> shift & 255) / 255 for shift in (16, 8, 0)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]


def row(kind: str, *values) -> str:
    return " ".join([kind, *(v if isinstance(v, str) else f"{v:.6g}" for v in values)])


def works(glb: Glb, mount: np.ndarray, core) -> list[str]:
    """What createEffects() in models/effects.js finds out about a model's working parts."""
    model, fits, records = glb.info["id"], glb.info.get("fits"), []
    nodes = {node.get("name", ""): (node, mount @ world) for node, world in glb.nodes()}
    if fits is None and "exhaust" in nodes:
        records.append(row("exhaust", *nodes["exhaust"][1][:3, 3]))
    if fits == "weapon":
        spark = next((c for name, c in SHOTS if re.search(name, model)), POWDER)
        launcher = re.search(LAUNCHERS, model) is not None
        kind = "launcher" if launcher else "beam" if core is not None else "gun"
        node, world = nodes["muzzle"]
        x, y, z = node.get("translation", (0, 0, 0))
        records.append(row("weapon", kind, 0.5 + 0.055 * abs(z) + 0.25 * launcher, *linear(spark)))
        # Twin guns share one muzzle point between their barrels.
        barrels = [n.get("translation", (0, 0, 0))[0] for name, (n, _) in nodes.items()
                   if re.match("(tube|gun)_", name)]
        for across in barrels or [x]:
            records.append(row("muzzle", *(world[:3, 3] + world[:3, 0] * (across - x))))
    if model in DEVICES:
        look, color = DEVICES[model]
        records.append(row("device", look, *linear(color)))
    return records


def ports(points: np.ndarray, faces: np.ndarray) -> list[str]:
    """Put the weapons of an alien ship on the underside of its hull."""
    low, high = points.min(axis=0), points.max(axis=0)
    middle, half = (low + high) / 2, (high - low) / 2
    a, b, c = (points[faces.reshape(-1, 3)[:, i]] for i in range(3))
    area = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2])
    a, b, c, area = (v[np.abs(area) > 1e-9] for v in (a, b, c, area))  # not the upright faces
    records = []
    for slot, (port, ahead) in enumerate(PORTS):
        for share in np.arange(1, 0, -.05):  # move in from an edge that is not there
            x, z = (middle + half * (port, 0, ahead) * share)[[0, 2]]
            # The heights at which an upright line there meets the hull.
            u = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (z - a[:, 2])) / area
            v = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (x - a[:, 0]) * (b[:, 2] - a[:, 2])) / area
            hit = (u >= 0) & (v >= 0) & (u + v <= 1)
            if hit.any():
                y = (a[:, 1] + u * (b[:, 1] - a[:, 1]) + v * (c[:, 1] - a[:, 1]))[hit].min()
                records.append(row("port", slot, x, y, z))
                break
    return records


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


def paint_maps(pictures: dict[str, Image.Image], size: int) -> bytes:
    """The three pictures with all their levels."""
    pixels = b""
    for name, side in (("color", size), ("surface", size // 2), ("normal", size // 2)):
        while side:
            pixels += pictures[name].resize((side, side), Image.Resampling.BOX).tobytes()
            side //= 2
    return pixels


def bake(glb: Glb) -> tuple[list[str], np.ndarray, np.ndarray, bytes, int]:
    mount = np.eye(4)
    for node, world in glb.nodes():
        if node.get("name") == "mount":
            mount = np.linalg.inv(world)
    groups: dict[tuple, list[list[np.ndarray]]] = {}  # by paint, then by level
    vertices, base, records, moves = [], 0, [], 0
    slots = glb.info.get("slots") or {}
    model, everything = glb.info["id"], []
    kinds = {"engine": ("fan", "flame")}.get(glb.info.get("fits"), ())
    names = [m["name"] for m in glb.json["materials"]]
    pod = glb.info["kind"] == "pod"
    core = next((np.array(m["emissiveFactor"]) for m in glb.json["materials"]
                 if pod and m["name"].endswith("glow")), None)
    records += works(glb, mount, core)
    kicks = glb.info.get("fits") == "weapon" and any(r.startswith("weapon gun") for r in records)
    saddled = any(node.get("name") == "saddle" for node, _ in glb.nodes())
    for node, world in glb.nodes():
        name = node.get("name", "")
        world = mount @ world
        if name in slots:
            hidden = int(name in (glb.info.get("hidden") or []))
            values = " ".join(f"{v:.6g}" for v in world.T.reshape(-1))
            records.append(f"slot {int(name[5:])} {hidden} {values}")
        if "mesh" not in node:
            continue
        shape = [glb.array(p["attributes"]["POSITION"])
                 for p in glb.json["meshes"][node["mesh"]]["primitives"]]
        everything += [points @ world[:3, :3].T + world[:3, 3] for points in shape]
        move, kind = 0, next((k for k in kinds if name.startswith(k)), None)
        if kicks and (name == "gun" or (saddled and name == model)):
            kind = "recoil"
        if kicks and name == "rotor":
            kind = "rotor"
        if kind:
            moves += 1
            move = moves
            top = np.max([points.max(axis=0) for points in shape], axis=0)
            records.append(row("move", kind, top[2], top[0], *world.T.reshape(-1)))
            world = np.eye(4)
        for k, p in enumerate(glb.json["meshes"][node["mesh"]]["primitives"]):
            vertices.append(corners(glb, p, world))
            points = vertices[-1][:, :3]
            faces = [glb.array(p["indices"]), *simpler(glb, node, k)]
            paint, called = material(glb, p["material"]), names[p["material"]]
            working = pod and called.endswith("glow")
            if working and glb.info["fits"] == "weapon":
                middle = (points.min(axis=0) + points.max(axis=0)) / 2
                radius = np.linalg.norm(points - middle, axis=1).max()
                records.append(row("halo", *middle, max(0.3, radius * 1.5), *core))
            # The fibres of a disruptor carry the light of the core they grow on.
            if core is not None and called == f"{model}.shag.hide":
                paint, working = (*paint[:6], *(core * 0.55)), True
            groups.setdefault((*paint, int(working), move), []).append(
                [f.astype(np.uint32) + base for f in faces])
            base += len(points)
    vertex, points = np.vstack(vertices), np.vstack(everything)
    records.append(row("size", *points.min(axis=0), *points.max(axis=0)))
    for way in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1)):
        records.append(row("end", *points[(points @ way).argmax()]))
    shapes = {key: [np.concatenate(level) for level in zip(*faces)] for key, faces in groups.items()}
    if glb.info["kind"] == "ufo":
        records += ports(vertex[:, :3], np.concatenate([made[0] for made in shapes.values()]))
    index, first = [], 0
    for level, error in enumerate((0, *errors(glb))):
        for key, made in shapes.items():
            faces = made[level]
            if len(faces):
                values = " ".join(f"{v:.6g}" for v in key)
                records.append(f"part {level} {error:.6g} {first} {len(faces)} {values}")
                index.append(faces)
                first += len(faces)
    pictures, pixels, size = maps(glb), b"", 0
    if pictures:
        painted = np.concatenate([f[0] for k, f in shapes.items() if k[0]])
        size = texture_size(vertex, painted, max(i.width for i in pictures.values()))
        pixels = paint_maps(pictures, size)
    return records, vertex, np.concatenate(index).astype("<u4"), pixels, size


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--library", type=Path, default=LIBRARY)
    args = parser.parse_args()
    header, blobs, offset, count = ["OAL3"], [], 0, 0

    def store(blob: bytes) -> int:
        nonlocal offset
        start = offset
        blobs.append(blob)
        offset += len(blob)
        return start

    for path in sorted(args.library.glob("*.glb")):
        glb = Glb(path)
        if glb.info["id"] == "overspawn":
            # This city-sized alien uses a character rig. Give it the game's vehicle key
            # instead of the model gallery's CITY_OVERSPAWN.
            from bake_battle_models import Pack, model

            pack = Pack()
            creature = model(pack, glb, 1, ["VEHICLETYPE_OVERSPAWN"])
            text = json.dumps(dict(format=2, names=list(pack.names), clips={}, models={"overspawn": creature}),
                              separators=(",", ":")).encode()
            header.append(f"people {store(struct.pack('<I', len(text)) + text + pack.blob)}")
            count += 1
            print(f"{path.stem:32} {len(creature['clips'])} clips")
            continue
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
    effects = Glb(EFFECTS)
    meshes = {node.get("name"): (effects.json["meshes"][node["mesh"]]["primitives"], world)
              for node, world in effects.nodes() if "mesh" in node}
    for name in SHAPES:
        (primitive,), world = meshes[name]
        vertex, index = corners(effects, primitive, world), effects.array(primitive["indices"])
        places = (store(vertex.tobytes()), len(vertex),
                  store(index.astype("<u4").tobytes()), len(index), offset, 0)
        header.append(f"model effect:{name} " + " ".join(map(str, places)))
    curtain = Glb(EFFECTS.with_name("curtain.glb"))
    pictures = maps(curtain)
    size = pictures["color"].width
    pixels = store(paint_maps(pictures, size))
    for name in ("straight", "bend"):
        (primitive,) = next(m for m in curtain.json["meshes"] if m["name"] == name)["primitives"]
        vertex = corners(curtain, primitive, np.eye(4))
        index = curtain.array(primitive["indices"])
        places = (store(vertex.tobytes()), len(vertex), store(index.astype("<u4").tobytes()),
                  len(index), pixels, size)
        header.append(f"model curtain:{name} " + " ".join(map(str, places)))
    gate = Glb(args.library / "dimension-gate.glb")
    pictures = maps(gate)
    size = pictures["color"].width
    pixels = store(paint_maps(pictures, size))
    for name in GATE:
        (primitive,) = next(m for m in gate.json["meshes"] if m["name"] == name)["primitives"]
        # The placed copies of a spark only show the gate at rest.
        vertex, index = corners(gate, primitive, np.eye(4)), gate.array(primitive["indices"])
        paint = material(gate, primitive["material"])
        factor = gate.json["materials"][primitive["material"]]["pbrMetallicRoughness"].get(
            "baseColorFactor", (1, 1, 1, 1))
        places = (store(vertex.tobytes()), len(vertex), store(index.astype("<u4").tobytes()),
                  len(index), pixels, size if paint[0] else 0)
        header += [f"model {gate.info['covers'][0]}:{name} " + " ".join(map(str, places)),
                   row("part", 0, 0, 0, len(index), *paint, 0, 0), row("opacity", factor[3]),
                   row("size", *vertex[:, :3].min(axis=0), *vertex[:, :3].max(axis=0))]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as out:
        out.write(("\n".join(header) + "\n\n").encode())
        for blob in blobs:
            out.write(blob)
    print(f"{count} models, {args.output.stat().st_size / 2**20:.1f} MiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
