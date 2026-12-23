# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.3.5", "scipy==1.16.3", "meshoptimizer==0.2.30a0"]
# ///
"""Give every model in glb/ and humans/glb/ its simpler levels of detail.

  uv run tiers.py                 build what is missing or out of date
  uv run tiers.py --all           build everything again
  uv run tiers.py --check         build everything in memory and compare
  uv run tiers.py --library DIR [ID ...]

The levels go into the GLB itself; levels.py describes how. Each is a list of
triangles over the full model's own vertices, so textures, normals, skin weights,
clips and sockets are the same at every level. Each starts from the full model,
not from the level before, and nothing of the full model changes.

An error is the largest distance in model units between the level and the full
model, at rest and in the poses below. A viewer multiplies it by its pixels per
unit. `tiers` in spec.json is the SHA-256 of this script when all were last built.
"""

import argparse
import ctypes
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import meshoptimizer
import numpy as np
from meshoptimizer._loader import lib
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import levels as inside

HERE = Path(__file__).resolve().parent
# How far each level may leave the GLB, in model units. A triangle count as the
# goal would drop whole plates to reach it. At 0.75 pixels these start to serve
# below 12, 3.75 and 1.25 pixels per unit.
BUDGETS = (0.06, 0.2, 0.6)
WORTH = 0.8  # A level must have at most this share of the one before.
LIMIT = 0.05  # largest error of any level, as a share of the model's size
# A thin plate or key lies so close to what is under it that its loss is a small
# error, but its color goes too. A piece may lose at most half its surface, unless
# that is less than this many squares of the level's error, about a pixel in sight.
SPECK = 8
# The library only estimates its error. Ask for less until the measured one fits.
TRIES = (1.4, 1, 0.7, 0.5, 0.35, 0.25, 0.17, 0.12, 0.08)
NORMAL = 0.35  # how much a bend in the shading counts, against a distance
KEPT = 9  # The library takes 32 numbers for a corner: its normal and nine more places.
# Where limbs bend most. Creatures use up to six moments of their own clips.
POSES = (("walk", 0.25), ("walk", 0.75), ("run", 0.3), ("kneel", 0.5), ("prone", 0.5), ("crawl", 0.4), ("aim", 0.5), ("aim_kneel", 0.5), ("aim_prone", 0.5), ("throw", 0.5))
TYPES = {5120: "<i1", 5121: "<u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
TOPS = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
# The Python package leaves this one function without types, and ctypes cannot guess them.
_size, _floats, _ints = ctypes.c_size_t, ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint)
lib.meshopt_simplifyWithAttributes.restype = _size
lib.meshopt_simplifyWithAttributes.argtypes = [
    _ints, _ints, _size, _floats, _size, _size, _floats, _size, _floats, _size,
    ctypes.POINTER(ctypes.c_ubyte), _size, ctypes.c_float, ctypes.c_uint, _floats]


class Glb:
    def __init__(self, path):
        self.stored = path.read_bytes()
        self.data = inside.without(self.stored)
        self.json, self.body = inside.unpack(self.data)
        self.info = self.json["scenes"][0]["extras"]["openapoc"]
        self.nodes = self.json["nodes"]
        self.parent = {c: k for k, n in enumerate(self.nodes) for c in n.get("children", [])}

    def array(self, index):
        a = self.json["accessors"][index]
        view = self.json["bufferViews"][a["bufferView"]]
        if view.get("byteStride"):
            raise ValueError("interleaved accessors are not supported")
        width = WIDTHS[a["type"]]
        out = np.frombuffer(self.body, TYPES[a["componentType"]], a["count"] * width, view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, width)
        return out / TOPS[a["componentType"]] if a.get("normalized") else out


def matrix(t, r, s):
    x, y, z, w = r
    m = np.eye(4)
    m[:3, :3] = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s)
    m[:3, 3] = t
    return m


def worlds(glb, tracks=None):
    """The matrix of every node, at rest or with the turns in `tracks` by name."""
    out = {}

    def at(k):
        if k not in out:
            n = glb.nodes[k]
            if "matrix" in n:
                own = np.array(n["matrix"], float).reshape(4, 4).T
            else:
                moved = (tracks or {}).get(n.get("name"), {})
                own = matrix(*(moved.get(p, n.get(p, rest)) for p, rest in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1)))))
            out[k] = at(glb.parent[k]) @ own if k in glb.parent else own
        return out[k]

    return [at(k) for k in range(len(glb.nodes))]


def tracks(glb, clip, part):
    """Where a clip has each node after `part` of its length."""
    out = {}
    samplers = clip["samplers"]
    end = max(glb.array(s["input"])[-1, 0] for s in samplers)
    for c in clip["channels"]:
        s = samplers[c["sampler"]]
        times, values = glb.array(s["input"])[:, 0], glb.array(s["output"]).astype(float)
        k = int(np.clip(np.searchsorted(times, part * end) - 1, 0, max(0, len(times) - 2)))
        if len(times) == 1:
            v = values[0]
        else:
            f = float(np.clip((part * end - times[k]) / (times[k + 1] - times[k]), 0, 1))
            a, b = values[k], values[k + 1]
            if c["target"]["path"] == "rotation" and a @ b < 0:
                b = -b
            v = a + (b - a) * f
        if c["target"]["path"] == "rotation":
            v = v / np.linalg.norm(v)
        out.setdefault(glb.nodes[c["target"]["node"]]["name"], {})[c["target"]["path"]] = v
    return out


def poses(glb, library):
    """The node matrices at rest and in each pose."""
    out = [worlds(glb)]
    if not glb.json.get("skins"):
        return out
    own = {a["name"]: a for a in glb.json.get("animations", [])}
    if glb.info["rig"] == "own":
        names = sorted(own)
        for name in names[:: max(1, len(names) // 3)][:3]:
            out += [worlds(glb, tracks(glb, own[name], part)) for part in (0.35, 0.8)]
        return out
    body = glb.info.get("body")
    shared = Glb(library / (f"humans/glb/{body}.clips.glb" if body else "glb/humanoid-clips.glb"))
    clips = {a["name"]: a for a in shared.json["animations"]}
    for name, part in POSES:
        turns = tracks(shared, clips[name], part)
        if name in own:
            for node, moved in tracks(glb, own[name], part).items():
                turns[node] = {**turns.get(node, {}), **moved}
        out.append(worlds(glb, turns))
    return out


class Mesh:
    """All primitives of one node as one mesh, so that no gap opens between two materials."""

    def __init__(self, glb, index, posed):
        node = glb.nodes[index]
        self.name = node["name"]
        self.primitives = glb.json["meshes"][node["mesh"]]["primitives"]
        at = [p["attributes"] for p in self.primitives]
        self.point = np.vstack([glb.array(a["POSITION"]) for a in at]).astype("f4")
        normal = np.vstack([glb.array(a["NORMAL"]) for a in at]).astype("f4")
        self.counts = [len(glb.array(a["POSITION"])) for a in at]
        self.first = np.cumsum([0, *self.counts])
        self.faces = np.vstack([glb.array(p["indices"]).astype("u4").reshape(-1, 3) + f for p, f in zip(self.primitives, self.first)])
        self.place = np.unique(np.round(self.point, 4), axis=0, return_inverse=True)[1].ravel()
        self.piece = self.pieces()
        self.area = self.areas(self.faces)
        self.extra, self.weight = [normal], [NORMAL] * 3
        if "skin" in node:
            skin = glb.json["skins"][node["skin"]]
            joint = np.vstack([glb.array(a["JOINTS_0"]) for a in at]).astype(int)
            share = np.vstack([glb.array(a["WEIGHTS_0"]) for a in at])
            bind = glb.array(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
            homogeneous = np.c_[self.point, np.ones(len(self.point))]
            self.shapes = []
            for world in posed:
                bones = np.array([world[j] for j in skin["joints"]]) @ bind
                self.shapes.append(np.einsum("vk,vkij,vj->vi", share, bones[joint], homogeneous)[:, :3])
            # Tell the library where each corner goes in the poses that differ most.
            # Bones say less: corners of two far bones may move alike, or not at all.
            still = [p - p.mean(0) for p in self.shapes]
            pick = [0]
            while len(pick) < min(KEPT + 1, len(still)):
                pick.append(int(np.argmax([min(np.abs(a - still[k]).max() for k in pick) for a in still])))
            self.extra += [self.shapes[k].astype("f4") for k in pick[1:]]
            self.weight += [1] * 3 * (len(pick) - 1)
        else:
            self.shapes = [self.point @ posed[0][index][:3, :3].T + posed[0][index][:3, 3]]

    def pieces(self):
        """The number of the connected piece that each corner belongs to, apart for each material."""
        own = np.repeat(np.arange(len(self.counts)), self.counts)
        same = np.unique(np.c_[own, self.place], axis=0, return_inverse=True)[1].ravel()
        a, b, c = same[self.faces].T
        n = same.max() + 1
        return connected_components(coo_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, c])), (n, n)), False)[1][same]

    def areas(self, faces):
        """The surface of each piece."""
        a, b, c = (self.point[faces[:, k]].astype(float) for k in range(3))
        return np.bincount(self.piece[faces[:, 0]], np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2, self.piece.max() + 1)

    def lost(self, faces, error):
        """The pieces that these faces no longer show."""
        gone = self.area - self.areas(faces)
        return (gone > self.area / 2) & (gone > SPECK * error**2)

    def open(self):
        """The corners on open edges, as places."""
        a = np.sort(np.vstack([self.place[self.faces[:, [k, (k + 1) % 3]]] for k in range(3)]), 1)
        edges, count = np.unique(a[a[:, 0] != a[:, 1]], axis=0, return_counts=True)
        return {tuple(p) if on else None for p, on in zip(self.places(), np.isin(self.place, edges[count == 1]))} - {None}

    def places(self):
        return np.round(self.point, 3).tolist()

    def simpler(self, budget, fixed, whole):
        """Fewer faces, but all of the pieces in `whole`. The library would drop a small one even if it could not move."""
        kept = whole[self.piece[self.faces[:, 0]]]
        edge = np.isin(self.place, self.place[whole[self.piece]])
        indices = self.faces[~kept].ravel()
        if not len(indices):
            return self.faces
        out = np.zeros(len(indices), "u4")
        count = meshoptimizer.simplify_with_attributes(
            out, indices, self.point, np.ascontiguousarray(np.hstack(self.extra)), np.array(self.weight, "f4"),
            vertex_lock=(fixed | edge).astype("u1"), target_index_count=0,
            target_error=budget, options=meshoptimizer.SIMPLIFY_ERROR_ABSOLUTE | meshoptimizer.SIMPLIFY_PRUNE)
        return np.vstack([out[:count].reshape(-1, 3), self.faces[kept]])

    def lists(self, faces):
        """The faces of each primitive, over its own vertices."""
        of = np.searchsorted(self.first, faces, "right") - 1
        if (of != of[:, :1]).any():
            raise ValueError(f"{self.name}: a face spans two materials")
        return [faces[of[:, 0] == k] - f for k, f in enumerate(self.first[:-1])]

    def error(self, faces, limit):
        """The largest distance in any pose, or infinity once one is over the limit."""
        worst = 0.0
        for shape in self.shapes:
            for pair in ((self.faces, faces), (faces, self.faces)):
                worst = max(worst, apart(shape, *pair))
                if worst > limit:
                    return np.inf
        return worst

    def within(self, budget, fixed):
        """The fewest faces that stay within the budget, and their error."""
        last = None
        for part in TRIES:
            whole = np.zeros(len(self.area), bool)
            faces = self.simpler(part * budget, fixed, whole)
            if not len(faces) or len(faces) == last:
                continue
            last = len(faces)
            # What a level must show depends on its own error, since that decides when it serves.
            while (error := self.error(faces, budget)) <= budget:
                if not (gone := self.lost(faces, error)).any():
                    return faces, error
                whole |= gone
                faces = self.simpler(part * budget, fixed, whole)
        return self.faces, 0.0


def spread(shape, faces, step):
    """Points on every face, at most about `step` apart, and the face of each."""
    a, b, c = (shape[faces[:, k]] for k in range(3))
    long = np.sqrt(np.max([((u - v) ** 2).sum(1) for u, v in ((a, b), (b, c), (c, a))], 0))
    parts = np.clip(np.ceil(long / step), 2, 40).astype(int)
    points, owner = [], []
    for n in np.unique(parts):
        some = np.flatnonzero(parts == n)
        i, j = (x.ravel() for x in np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij"))
        i, j = i[i + j <= n] / n, j[i + j <= n] / n
        points.append((a[some, None] + i[:, None] * (b - a)[some, None] + j[:, None] * (c - a)[some, None]).reshape(-1, 3))
        owner.append(np.repeat(some, len(i)))
    return np.vstack(points), np.concatenate(owner)


def apart(shape, faces, others):
    """The largest distance from the first surface to the second. Only near faces
    are tried, so it can be too large but never too small."""
    step = 0.02 * float(np.linalg.norm(np.ptp(shape[faces.ravel()], 0)))
    points = np.unique(spread(shape, faces, step)[0].astype("f4"), axis=0)
    spots, owner = spread(shape, others, step)
    tree, found = cKDTree(spots), np.full(len(points), np.inf)
    # Most points lie on both surfaces. Search widely only for the few that do not.
    for near in (4, 24, 96):
        left = np.flatnonzero(found > (0 if near == 4 else 0.3 * found.max()))
        if not len(left):
            break
        _, k = tree.query(points[left], k=min(near, len(spots)))
        k = owner[k.reshape(len(left), -1)]
        a, b, c = (shape[others[k, i]] for i in range(3))
        found[left] = np.minimum(found[left], np.sqrt(to_triangle(points[left][:, None], a, b, c).min(1)))
    return float(found.max())


def to_triangle(p, a, b, c):
    """Squared distances from points to triangles."""
    def dot(u, v):
        return (u * v).sum(-1)

    def side(u, v):
        d = v - u
        t = np.clip(dot(p - u, d) / np.maximum(dot(d, d), 1e-20), 0, 1)
        e = p - u - t[..., None] * d
        return dot(e, e)

    out = np.minimum(np.minimum(side(a, b), side(b, c)), side(c, a))
    n = np.cross(b - a, c - a)
    area = dot(n, n)
    inside = area > 1e-18
    for u, v in ((a, b), (b, c), (c, a)):
        inside = inside & (dot(np.cross(v - u, p - u), n) >= 0)
    return np.where(inside, np.minimum(out, dot(p - a, n) ** 2 / np.maximum(area, 1e-20)), out)


def seams(meshes):
    """The corners where two parts of a suit meet. Another suit has them in the
    same place, so no level may move them."""
    edges = [m.open() for m in meshes]
    met = [e & set().union(*edges[:k], *edges[k + 1 :]) for k, e in enumerate(edges)]
    return [np.array([tuple(p) in some for p in m.places()], bool) for m, some in zip(meshes, met)]


def build(job):
    path, library = job
    glb = Glb(path)
    posed = poses(glb, library)
    meshes = [Mesh(glb, k, posed) for k, n in enumerate(glb.nodes) if "mesh" in n]
    everything = np.vstack([m.shapes[0] for m in meshes])
    size = float(np.linalg.norm(everything.max(0) - everything.min(0)))
    full = before = sum(len(m.faces) for m in meshes)
    levels, fixed = [], seams(meshes)
    reason, kept, errors = "", {m.name: len(m.faces) for m in meshes}, {m.name: 0.0 for m in meshes}
    for budget in dict.fromkeys(min(b, LIMIT * size) for b in BUDGETS):
        made = {}
        for m, lock in zip(meshes, fixed):
            faces, error = m.within(budget, lock)
            if len(faces) < kept[m.name]:
                made[m.name] = (m, faces, error)
        count = sum(len(made[n][1]) if n in made else kept[n] for n in kept)
        if count > WORTH * before:
            reason = f"{100 * count / before:.0f}% of the triangles are needed to stay within {budget:.2f} units"
            continue
        nodes = {}
        for name, (m, faces, error) in made.items():
            kept[name], errors[name] = len(faces), max(errors[name], error)
            nodes[name] = [part.astype("<u2" if vertices <= 65536 else "<u4").ravel() for part, vertices in zip(m.lists(faces), m.counts)]
        before = count
        # A level can match the surface exactly. The full mesh still serves the closest views.
        error = float(f"{max(0.001, *errors.values()):.4g}")
        if levels and error <= levels[-1]["error"]:  # The level before would never be drawn.
            nodes = {**levels.pop()["nodes"], **nodes}
        levels.append({"triangles": count, "error": error, "nodes": nodes})
    steps = "  ".join(f"{x['triangles']} (±{x['error']:.3g})" for x in levels)
    return path, inside.add(glb.data, levels, reason), f"{path.stem:34} {full:6}  {steps or reason}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--library", type=Path, default=HERE)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("models", nargs="*")
    args = parser.parse_args()
    spec = args.library / "spec.json"
    recipe = hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    same = json.loads(spec.read_text()).get("tiers") == recipe
    paths = {p.stem: p for folder in ("glb", "humans/glb") for p in sorted((args.library / folder).glob("*.glb"))}
    files = {k: Glb(p) for k, p in paths.items()}
    paths = {k: p for k, p in paths.items() if files[k].info["kind"] != "clips"}
    if unknown := set(args.models) - set(paths):
        parser.error(f"unknown models: {sorted(unknown)}")
    some, everything = bool(args.models), args.all or args.check or not same
    jobs = [(p, args.library) for k, p in paths.items() if (k in args.models if some else everything or files[k].stored == files[k].data)]
    built = []
    with ProcessPoolExecutor() as pool:
        for done in pool.map(build, jobs):
            built.append(done)
            if len(built) % 20 == 0:
                print(f"{len(built)} of {len(jobs)}", file=sys.stderr, flush=True)
    wrong = [path.stem for path, data, _ in built if path.read_bytes() != data]
    if args.check:
        print("\n".join(f"{n}: not what tiers.py makes" for n in wrong) or f"{len(built)} models repeat exactly")
        return bool(wrong) or not same
    for path, data, line in built:
        path.write_bytes(data)
        print(line)
    if not some and not same:
        spec.write_text(re.sub(r'"tiers": "\w*"', f'"tiers": "{recipe}"', spec.read_text()))
    print(f"{len(built)} built, {len(wrong)} of them changed, {len(paths)} models in all")
    return 0


if __name__ == "__main__":
    sys.exit(main())
