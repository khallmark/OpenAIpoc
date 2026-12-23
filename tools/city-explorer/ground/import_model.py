"""Turn a finished file from models/glb into a light prop model.

blender --background --factory-startup --python-exit-code 1 --python ground/import_model.py -- \\
    autotrans --triangles 3000 [--as NAME] [--inks 3] [--resting] [--drop flame,exhaust] [--pose pose.json]

Writes ground/props/enhanced/library/NAME.js, which library.js draws. Surfaces
nobody can see are removed, the rest is simplified to the budget, and each
material becomes at most --inks flat palette colors. --resting also removes what
only shows from below. A pose replaces the local rotation or translation of the
joints it names, with the same numbers as a clip keyframe.
"""

import argparse
import base64
import json
import math
import re
import struct
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def options():
    parser = argparse.ArgumentParser(prog="import_model.py")
    parser.add_argument("model")
    parser.add_argument("--triangles", type=int, required=True)
    parser.add_argument("--as", dest="name")
    parser.add_argument("--inks", type=int, default=3)
    parser.add_argument("--resting", action="store_true")
    parser.add_argument("--drop", default="", help="names of nodes to leave out, separated by commas")
    parser.add_argument("--pose", type=Path)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


class Model:
    """The triangles of a GLB in its own space: y up, nose along z."""

    def __init__(self, path, drop, pose):
        raw = path.read_bytes()
        size = struct.unpack("<I", raw[12:16])[0]
        self.doc = json.loads(raw[20:20 + size])
        self.data = raw[28 + size:]
        nodes = self.doc["nodes"]
        names = [n.get("name", "") for n in nodes]
        for part in ("rotation", "translation"):
            for joint, value in pose.get(part, {}).items():
                nodes[names.index(joint)][part] = value
        for name in drop:
            if name not in names:
                raise SystemExit(f"{path.stem} has no part {name}. It has: {', '.join(names)}")
        self.points, self.uv, self.faces, self.material = [], [], [], []
        self.count = 0
        world = {}

        def walk(i, parent):
            n = nodes[i]
            if "matrix" in n:
                local = np.array(n["matrix"], float).reshape(4, 4).T
            else:
                x, y, z, w = n.get("rotation", (0, 0, 0, 1))
                local = np.array(Matrix.LocRotScale(
                    Vector(n.get("translation", (0, 0, 0))), Quaternion((w, x, y, z)), Vector(n.get("scale", (1, 1, 1)))))
            world[i] = parent @ local
            for child in n.get("children", ()):
                walk(child, world[i])

        for i in self.doc["scenes"][self.doc.get("scene", 0)]["nodes"]:
            walk(i, np.eye(4))
        for i, n in enumerate(nodes):
            if "mesh" in n and i in world and n.get("name") not in drop:
                self.add(n, world)
        self.points = np.concatenate(self.points)
        self.uv = np.concatenate(self.uv)
        self.faces = np.concatenate(self.faces)
        self.material = np.concatenate(self.material)

    def read(self, index):
        a = self.doc["accessors"][index]
        view = self.doc["bufferViews"][a["bufferView"]]
        kind, width = np.dtype(TYPES[a["componentType"]]), WIDTH[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = view.get("byteStride", kind.itemsize * width)
        rows = np.ndarray((a["count"], width), kind, self.data, start, (step, kind.itemsize))
        return rows / np.iinfo(kind).max if a.get("normalized") else rows.copy()

    def add(self, node, world):
        skin = self.doc["skins"][node["skin"]] if "skin" in node else None
        for part in self.doc["meshes"][node["mesh"]]["primitives"]:
            at = part["attributes"]
            p = self.read(at["POSITION"])
            p = np.c_[p, np.ones(len(p))]
            if skin:
                rest = self.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
                joints = np.stack([world[j] @ m for j, m in zip(skin["joints"], rest)])
                weight = self.read(at["WEIGHTS_0"])
                moved = np.einsum("nkij,nj->nki", joints[self.read(at["JOINTS_0"]).astype(int)], p)
                p = np.einsum("nk,nki->ni", weight / weight.sum(1, keepdims=True), moved)
            else:
                p = p @ world[self.doc["nodes"].index(node)].T
            self.points.append(p[:, :3])
            self.uv.append(self.read(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(p), 2)))
            faces = self.read(part["indices"]).astype(int).reshape(-1, 3) + self.count
            self.faces.append(faces)
            self.material.append(np.full(len(faces), part["material"]))
            self.count += len(p)

    def color(self, material):
        """The base color of a material as a picture of sRGB bytes, or one color."""
        m = self.doc["materials"][material]
        flat = m.get("pbrMetallicRoughness", {})
        if "baseColorTexture" not in flat:
            rgb = np.clip(m.get("emissiveFactor", flat.get("baseColorFactor", (1, 1, 1))), 0, 1)[:3]
            return np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055).reshape(1, 1, 3) * 255
        image = self.doc["images"][self.doc["textures"][flat["baseColorTexture"]["index"]]["source"]]
        view = self.doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        with tempfile.NamedTemporaryFile(suffix="." + image["mimeType"].split("/")[1]) as f:
            f.write(self.data[start:start + view["byteLength"]])
            f.flush()
            loaded = bpy.data.images.load(f.name)
            w, h = loaded.size
            pixels = np.empty(w * h * loaded.channels, np.float32)
            loaded.pixels.foreach_get(pixels)
        return pixels.reshape(h, w, -1)[::-1, :, :3] * 255


def lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    xyz = c @ np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]).T / [.9505, 1, 1.089]
    f = np.where(xyz > .008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def palette():
    """The colors props may use, from the table in props.js."""
    table = re.search(r"export const inks=\{(.*?)\};", (HERE / "props.js").read_text(), re.S)[1]
    found = [(int(i), int(c, 16)) for i, c in re.findall(r"(\d+):0x(\w+)", table)]
    return np.array([i for i, _ in found]), lab([[c >> 16, c >> 8 & 255, c & 255] for _, c in found])


def seen(points, faces, resting):
    """Which triangles some ray from outside can reach."""
    tree = BVHTree.FromPolygons(points.tolist(), faces.tolist())
    size = float(np.ptp(points, axis=0).max())
    rays = []
    for i in range(160):
        y = 1 - (2 * i + 1) / 160
        r, a = math.sqrt(1 - y * y), i * 2.399963
        if not resting or y > -.05:
            rays.append(Vector((r * math.cos(a), y, r * math.sin(a))))
    keep = np.zeros(len(faces), bool)
    for i, f in enumerate(faces):
        a, b, c = (Vector(points[j]) for j in f)
        normal = (b - a).cross(c - a)
        if normal.length < 1e-12:
            continue
        normal.normalize()
        spots = [a * u + b * v + c * w + normal * size * 2e-4 for u, v, w in
                 ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8))]
        keep[i] = any(ray.dot(normal) > .02 and tree.ray_cast(p, ray)[0] is None for p in spots for ray in rays)
    return keep


def islands(faces):
    """A number for each triangle that says which connected piece it belongs to."""
    root = list(range(int(faces.max()) + 1))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for a, b, c in faces.tolist():
        root[find(a)] = root[find(b)] = find(c)
    return np.unique([find(f[0]) for f in faces.tolist()], return_inverse=True)[1]


def areas(points, faces):
    a, b, c = (points[faces[:, i]] for i in range(3))
    return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2


def simplify(points, faces, material, budget):
    """Collapse edges down to the budget. Loose bits too small to survive go first."""
    mesh = bpy.data.meshes.new("prop")
    mesh.from_pydata(points.tolist(), [], faces.tolist())
    mesh.polygons.foreach_set("material_index", material.astype(np.int32))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=float(np.ptp(points, axis=0).max()) * 1e-4)
    bm.to_mesh(mesh)
    bm.free()
    item = bpy.data.objects.new("prop", mesh)
    bpy.context.scene.collection.objects.link(item)

    def result(source):
        n = len(source.polygons)
        f, m, p = np.empty(n * 3, np.int32), np.empty(n, np.int32), np.empty(len(source.vertices) * 3, np.float32)
        source.polygons.foreach_get("vertices", f)
        source.polygons.foreach_get("material_index", m)
        source.vertices.foreach_get("co", p)
        return p.reshape(-1, 3).astype(float), f.reshape(-1, 3), m

    p, f, m = result(mesh)
    group = islands(f)
    area = np.bincount(group, areas(p, f))
    # Each piece needs a few triangles, so a small budget holds only the large ones.
    keep = np.isin(group, np.argsort(-area)[:max(1, budget // 12)])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(~keep)], context="FACES")
    left = len(bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    if left > budget:
        change = item.modifiers.new("fewer", "DECIMATE")
        change.ratio = budget / left
        change.use_collapse_triangulate = True
    done = item.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    return *result(done), int((~keep).sum())


def paint(model, points, faces, material, limit):
    """One ink for each triangle, from the picture on the nearest original surface."""
    numbers, table = palette()
    keys, look, ink = [], {}, np.zeros(len(faces), int)
    near = {}
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for i, edge in enumerate(np.sort(faces[:, [a, b]], axis=1).tolist()):
            near.setdefault(tuple(edge), []).append(i)
    beside = [[] for _ in faces]
    for shared in near.values():
        for i in shared:
            beside[i] += [j for j in shared if j != i and material[j] == material[i]]
    size = areas(points, faces)
    for number in np.unique(material):
        mine = np.flatnonzero(material == number)
        picture, own = model.color(number), model.faces[model.material == number]
        tree = BVHTree.FromPolygons(model.points.tolist(), own.tolist())
        h, w = picture.shape[:2]
        colors = np.empty((len(mine), 3))
        for row, i in enumerate(mine):
            a, b, c = points[faces[i]]
            spots = []
            for u, v, t in ((1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)):
                hit, _, face, _ = tree.find_nearest(Vector(a * u + b * v + c * t))
                p, q, r = model.points[own[face]]
                share = np.linalg.lstsq(np.stack([q - p, r - p], 1), np.array(hit) - p, rcond=None)[0]
                at = np.array([1 - share.sum(), *share]) @ model.uv[own[face]] % 1
                spots.append(picture[min(h - 1, int(at[1] * h)), min(w - 1, int(at[0] * w))])
            # The middle value ignores a scratch or a seam under one sample.
            colors[row] = np.median(spots, axis=0)
        tone, weight = lab(colors), size[mine] + 1e-12
        centers = [np.average(tone, axis=0, weights=weight)]
        group = np.zeros(len(mine), int)
        while len(centers) < limit:
            # Start another color where the ones so far fit worst, if they miss by much.
            miss = np.linalg.norm(tone - np.array(centers)[group], axis=1)
            trial = centers + [tone[np.argmax(miss * np.sqrt(weight))]]
            for _ in range(20):
                parts = np.argmin(np.linalg.norm(tone[:, None] - np.array(trial), axis=2), axis=1)
                trial = [np.average(tone[parts == k], axis=0, weights=weight[parts == k]) if (parts == k).any() else c
                         for k, c in enumerate(trial)]
            gap = min(np.linalg.norm(trial[a] - trial[b]) for a in range(len(trial)) for b in range(a))
            if gap < 14 or min(weight[parts == k].sum() for k in range(len(trial))) < weight.sum() * .02:
                break
            centers, group = trial, parts
        # A few stray triangles of another color read as dirt, so they join their surroundings.
        spot = {int(i): int(g) for i, g in zip(mine, group)}
        visited = set()
        for i in spot:
            if i in visited:
                continue
            patch, todo, edge = [], [i], {}
            visited.add(i)
            while todo:
                j = todo.pop()
                patch.append(j)
                for o in beside[j]:
                    if spot[o] != spot[i]:
                        edge[spot[o]] = edge.get(spot[o], 0) + size[o]
                    elif o not in visited:
                        visited.add(o)
                        todo.append(o)
            if edge and size[patch].sum() < size.sum() * .004:
                for j in patch:
                    spot[j] = max(edge, key=edge.get)
        slot = model.doc["materials"][number]["name"].split(".", 1)[1]
        for k in sorted(set(spot.values())):
            key = f"{slot}/{k}"
            look[key] = int(numbers[np.argmin(np.linalg.norm(table - centers[k], axis=1))])
            for i, g in spot.items():
                if g == k:
                    ink[i] = len(keys)
            keys.append(key)
    return keys, look, ink


def main():
    arg = options()
    pose = json.loads(arg.pose.read_text()) if arg.pose else {}
    model = Model(HERE.parent / "models/glb" / f"{arg.model}.glb", [d for d in arg.drop.split(",") if d], pose)
    keep = seen(model.points, model.faces, arg.resting)
    points, faces, material, small = simplify(model.points, model.faces[keep], model.material[keep], arg.triangles)
    keys, look, ink = paint(model, points, faces, material, arg.inks)
    used, index = np.unique(faces, return_inverse=True)
    points, faces = points[used], index.reshape(-1, 3)
    unit = float(np.abs(points).max()) / 32767
    pack = lambda values, kind: base64.b64encode(np.asarray(values).astype(kind).tobytes()).decode()
    command = " ".join(sys.argv[sys.argv.index("--") + 1:])
    name = arg.name or arg.model
    out = HERE / "props/enhanced/library" / f"{name}.js"
    out.write_text(
        f"// Made by ground/import_model.py -- {command}\n"
        f"export default {{\n    look:{json.dumps(look, separators=(',', ':'))},\n"
        f"    unit:{unit:.9g},\n    points:'{pack(np.rint(points / unit), '<i2')}',\n"
        f"    faces:'{pack(faces, '<u2')}',\n    keys:'{pack(ink, 'u1')}',\n}};\n")
    print(json.dumps(dict(file=str(out), triangles=len(faces), was=len(model.faces), hidden=int((~keep).sum()),
                          small=small, low=points.min(0).round(3).tolist(), high=points.max(0).round(3).tolist(), look=look)))


main()
