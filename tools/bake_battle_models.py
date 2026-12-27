#!/usr/bin/env python3
# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""Pack the model library's people, aliens and hand-held items for the live 3D battle.

  uv run tools/bake_battle_models.py MOD_FOLDER/battle/models.dat

The GLB files stay the only source. Unlike the craft of tools/bake_live3d.py these models
are skinned, so the pack keeps their skeletons and clips. The file is a uint32 length, that
much JSON, and the data the JSON points into: offsets are bytes from the end of the JSON and
all numbers are little endian.

A part is its name, level, node, skin (or -1), first index and index count, then its paint. Level
0 is the full model. The simpler ones are those that models/tiers.py put into the GLB, and
`errors` states the largest error of each in model units.

A vertex is 16 floats: position, normal, texture coordinates, four joints and four weights.
A node is its parent and ten floats: translation, rotation (x y z w) and scale. A clip's
track names a node by its place in `names`, so models can share clips. Pictures are square
RGB without mip levels: colour at SIZE, surface and normals at half of it.

debris.dat beside it holds the broken pieces of debris.glb, also after a uint32 length and JSON.
Each piece fills -1 to 1 and is so many vertices from its first, of nine floats: position and
normal with z up, texture coordinates, and how much of the piece's own material a face shows. The
picture after them has that material's colour and the shade of its grain.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import subprocess
from pathlib import Path

import numpy as np
from bake_live3d import LIBRARY, Glb, errors, maps, material, simpler
from PIL import Image, ImageDraw

KINDS = ("agent", "alien", "turret", "weapon", "item")
LARGEST = {"agent": 1024, "alien": 1024, "turret": 1024}  # texels; others get 512
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
PATHS = ("translation", "rotation", "scale")
CHECKLIST = LIBRARY.parent / "checklist.json"
# Where the built-in attacks of models without a muzzle leave them: a joint, and a point on the
# resting model that moves with it. Worms spit and bite with the maw, and an egg shoots from its
# tube. The sprites do not show where the Queenspawn's shot starts, so its mouth is a guess.
ATTACKS = {
    "hyperworm": ("spine_1", (0, 1.75, 8.4)),
    "multiworm": ("spine_1", (0, 4, 19.4)),
    "multiworm-egg": ("tube_4", (3.32, 6.99, 6.71)),
    "multiworm-egg-turned": ("tube_4", (-5.79, 6.99, 4.76)),
    "queenspawn": ("head", (0, 4.9, 20.9)),
}


class Pack:
    def __init__(self):
        self.blob, self.names = bytearray(), {}

    def put(self, data: np.ndarray | bytes) -> int:
        self.blob += b"\0" * (-len(self.blob) % 4)
        start = len(self.blob)
        self.blob += data.tobytes() if isinstance(data, np.ndarray) else data
        return start

    def name(self, text: str) -> int:
        return self.names.setdefault(text, len(self.names))


def read(glb: Glb, index: int) -> np.ndarray:
    """An accessor as rows of numbers, with normalized integers as floats."""
    a = glb.json["accessors"][index]
    kind = TYPES[a["componentType"]]
    flat = np.frombuffer(glb.view(a["bufferView"]), kind, a["count"] * WIDTHS[a["type"]], a.get("byteOffset", 0))
    if a.get("normalized"):
        flat = np.maximum(flat.astype("<f4") / np.iinfo(kind).max, -1)
    return flat.reshape(a["count"], -1)


def clips(pack: Pack, glb: Glb) -> dict:
    made = {}
    for clip in glb.json.get("animations", []):
        tracks, end = [], 0.0
        for channel in clip["channels"]:
            sampler, target = clip["samplers"][channel["sampler"]], channel["target"]
            if target["path"] not in PATHS:
                continue
            if sampler.get("interpolation", "LINEAR") == "CUBICSPLINE":
                raise ValueError(f"{clip['name']}: cubic tracks are not supported")
            times, values = read(glb, sampler["input"])[:, 0], read(glb, sampler["output"])
            end = max(end, float(times[-1]))
            tracks.append([pack.name(glb.json["nodes"][target["node"]]["name"]), PATHS.index(target["path"]),
                           len(times), pack.put(times.astype("<f4")), pack.put(values.astype("<f4")),
                           int(sampler.get("interpolation") == "STEP")])
        made[clip["name"]] = [end, tracks]
    return made


def padded(picture: Image.Image, triangles: np.ndarray) -> Image.Image:
    """The picture with the space between its islands filled from the nearest ones. A unit is
    some 20 pixels high in play, so its mip levels would mix that black into every colour."""
    side = picture.width
    mask = Image.new("L", (side, side))
    pen = ImageDraw.Draw(mask)
    for corners in triangles * side:
        pen.polygon([tuple(c) for c in corners], fill=1, outline=1)
    weight = np.asarray(mask, "<f4")[..., None]
    levels = [(np.asarray(picture, "<f4") * weight, weight)]
    while levels[-1][1].shape[0] > 1:
        levels.append(tuple(sum(a[y::2, x::2] for y in (0, 1) for x in (0, 1)) for a in levels[-1]))
    filled = None
    for color, weight in reversed(levels):
        mean = color / np.maximum(weight, 1)
        filled = mean if filled is None else np.where(weight > 0, mean, filled.repeat(2, 0).repeat(2, 1))
    return Image.fromarray(np.uint8(np.rint(filled)))


def model(pack: Pack, glb: Glb, hands: int, covers: list) -> dict:
    nodes = glb.json["nodes"]
    parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", [])}
    # A parent before its children, so one pass places every node.
    order, queue = [], list(glb.json["scenes"][0]["nodes"])
    while queue:
        order.append(queue.pop(0))
        queue += nodes[order[-1]].get("children", [])
    place = {node: i for i, node in enumerate(order)}
    skeleton = []
    for i in order:
        if "matrix" in nodes[i]:
            raise ValueError(f"{glb.info['id']}: node matrices are not supported")
        skeleton.append([pack.name(nodes[i].get("name", "")), place[parents[i]] if i in parents else -1,
                         *nodes[i].get("translation", (0, 0, 0)), *nodes[i].get("rotation", (0, 0, 0, 1)),
                         *nodes[i].get("scale", (1, 1, 1))])
    if attack := ATTACKS.get(glb.info["id"]):
        joint, point = attack
        index = next(i for i in order if nodes[i].get("name") == joint)
        world = next(world for node, world in glb.nodes() if node is nodes[index])
        local = np.linalg.inv(world) @ (*point, 1)
        skeleton.append([pack.name("muzzle"), place[index], *(round(float(v), 4) for v in local[:3]),
                         0, 0, 0, 1, 1, 1, 1])
    skins = [[[place[j] for j in skin["joints"]],
              pack.put(read(glb, skin["inverseBindMatrices"]).astype("<f4"))] for skin in glb.json.get("skins", [])]
    vertices, indices, parts, base, first = [], [], [], 0, 0
    for i in order:
        node = nodes[i]
        if "mesh" not in node:
            continue
        for k, p in enumerate(glb.json["meshes"][node["mesh"]]["primitives"]):
            at, count = p["attributes"], glb.json["accessors"][p["attributes"]["POSITION"]]["count"]
            columns = [read(glb, at[key]).astype("<f4") if key in at else np.zeros((count, width), "<f4")
                       for key, width in (("POSITION", 3), ("NORMAL", 3), ("TEXCOORD_0", 2), ("JOINTS_0", 4))]
            weights = np.zeros((count, 4), "<f4")
            if "WEIGHTS_0" in at:
                weights = read(glb, at["WEIGHTS_0"])
            vertices.append(np.hstack([*columns, weights]).astype("<f4"))
            m = glb.json["materials"][p["material"]]
            opacity = m.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1, 1))[3]
            paint = [*(round(float(v), 5) for v in material(glb, p["material"])),
                     opacity if m.get("alphaMode") == "BLEND" else 1]
            name = re.sub(r"\.\d+$", "", node.get("name", ""))
            for level, faces in enumerate((read(glb, p["indices"])[:, 0], *simpler(glb, node, k))):
                if len(faces):
                    parts.append([name, level, place[i], node.get("skin", -1), first, len(faces), *paint])
                    indices.append(faces.astype("<u4") + base)
                    first += len(faces)
            base += count
    vertex, index = np.vstack(vertices), np.concatenate(indices)
    pictures, size, start = maps(glb), 0, 0
    if pictures:
        size = min(LARGEST.get(glb.info["kind"], 512), max(p.width for p in pictures.values()))
        size = 1 << (size.bit_length() - 1)
        islands = vertex[index, 6:8].reshape(-1, 3, 2)
        blank = {"surface": (255, 255, 255), "normal": (128, 128, 255)}
        start = pack.put(b"".join(
            padded((pictures.get(name) or Image.new("RGB", (4, 4), blank.get(name, (255,) * 3)))
                   .resize((side, side), Image.Resampling.BOX), islands).tobytes()
            for name, side in (("color", size), ("surface", size // 2), ("normal", size // 2))))
    return dict(kind=glb.info["kind"], rig=glb.info.get("rig") or "", body=glb.info.get("body") or "",
                art=glb.info.get("art") or "", covers=covers, hands=hands, nodes=skeleton,
                skins=skins, parts=parts, errors=errors(glb),
                vertices=[pack.put(vertex), len(vertex)], indices=[pack.put(index), len(index)], pictures=[start, size], clips=clips(pack, glb))


def debris(out: Path) -> None:
    glb, shapes, rows, first = Glb(LIBRARY / "debris.glb"), {}, [], 0
    for node, _ in glb.nodes():
        for p in glb.json["meshes"][node["mesh"]]["primitives"]:
            at, half = p["attributes"], np.array(node["extras"]["half"])
            place, normal, uv, bare = (read(glb, at[key]) for key in ("POSITION", "NORMAL", "TEXCOORD_0", "TEXCOORD_1"))
            # The library has y up and z ahead.
            place, normal = (v[:, (0, 2, 1)] * (1, -1, 1) for v in (place, normal))
            made = np.hstack([place / half, normal * half, uv, bare[:, :1]])[read(glb, p["indices"])[:, 0]]
            start, count = shapes.get(node["name"], (first, 0))
            shapes[node["name"]] = (start, count + len(made))
            rows.append(made.astype("<f4"))
            first += len(made)
    found, size = maps(glb), 512
    color, surface = (np.asarray(found[key].resize((size, size), Image.Resampling.BOX)) for key in ("color", "surface"))
    text = json.dumps(dict(shapes=shapes, vertices=first, size=size), separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    out.write_bytes(struct.pack("<I", len(text)) + text + np.vstack(rows).tobytes() + np.dstack([color, surface[..., 0]]).tobytes())
    print(len(shapes), "broken pieces,", out.stat().st_size >> 10, "KB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--dances", action="store_true", help="Include the optional LIVE3D_DANCE preview clips")
    args = parser.parse_args()
    rows = [row for row in json.loads(CHECKLIST.read_text()) if row.get("model")]
    both = {row["model"] for row in rows if row.get("hands") == 2}
    # The checklist also gives a model to kinds of people that look like others. Where all looks
    # share one picture set the game shows no difference, so only the main one counts.
    listed = {(row["key"], row["model"]) for row in rows}
    same = {(row["key"], look) for row in rows if len(row.get("art", "").split()) == 1
            # Egg appearances share pictures but have distinct animation packs.
            if row["key"] != "AGENTTYPE_MULTIWORM_EGG"
            for look in row.get("looks", []) if look != row["model"]}
    pack, models = Pack(), {}
    # The Devastator core uses the sphere, not the crossed billboards.
    effects = Glb(LIBRARY.parent / "effects.glb")
    effects.info.update(id="effects", kind="prop")
    effects.json["scenes"][0]["nodes"] = [i for i, node in enumerate(effects.json["nodes"]) if node["name"] == "shield"]
    models["effects"] = model(pack, effects, 1, [])
    models["battle-hits"] = model(pack, Glb(LIBRARY / "battle-hits.glb"), 1, [])
    shared = clips(pack, Glb(LIBRARY / "humanoid-clips.glb"))
    dances = LIBRARY.parent / "dances"
    if args.dances:
        shared.update(clips(pack, Glb(dances / "humanoid.glb")))
        # Anthropods and Skeletoids share the human rig and are classified as agents.
        aliens = {row["key"] for row in rows if row.get("group") == "aliens" and row.get("build") != "city creature"}
    for path in sorted(LIBRARY.glob("*.glb")):
        glb = Glb(path)
        covers = {*(glb.info.get("covers") or []), *(key for key, name in listed if name == path.stem)}
        covers = sorted(key for key in covers if (key, path.stem) not in same)
        if glb.info.get("kind") in KINDS and covers:
            models[path.stem] = model(pack, glb, 2 if path.stem in both else 1, covers)
            if args.dances and glb.info.get("rig"):
                if aliens.intersection(covers):
                    models[path.stem]["alienFinale"] = True
                if glb.info["rig"] == "own":
                    key = path.stem
                elif path.stem in ("upper-class-female", "civilian-female-2"):
                    key = f"skirt-{path.stem}"
                else:
                    continue  # Shared humanoid clips.
                models[path.stem]["clips"].update(clips(pack, Glb(dances / f"{key}.glb")))
    stamp = subprocess.run(["node", LIBRARY.parents[1] / "ground/stamps.mjs", "people"],
                           check=True, capture_output=True, text=True).stdout.strip()
    text = json.dumps(dict(format=2, stamp=stamp, clips=shared, models=models, names=list(pack.names)), separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(struct.pack("<I", len(text)) + text + pack.blob)
    debris(args.out.with_name("debris.dat"))
    print(len(models), "models,", len(shared), "shared clips,", len(text) >> 10, "KB of JSON,", len(pack.blob) >> 20, "MB")


if __name__ == "__main__":
    main()
