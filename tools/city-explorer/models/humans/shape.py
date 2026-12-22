"""Shape adult bodies from the CC0 MakeHuman base mesh.

Points keep MakeHuman's axes: x to the person's left, y up, z forward, one
unit to a decimetre. `Base` holds the unshaped mesh; every mask, hem and
hairline is measured on it, so one description lands on the same feature of
every person. The data folder is mpfb2's `src/mpfb/data`; see README.md.
"""

import gzip
import itertools
import json
from functools import cached_property
from pathlib import Path

import numpy as np

# The front view of the unshaped head that `paint.py` draws on.
LEFT, RIGHT, LOW, HIGH = -0.75, 0.75, 6.1, 8.0
# The front and back views of the unshaped body that `relief.py` draws on.
BODY = -5.0, 5.0, -8.3, 6.0
RACES = ("african", "asian", "caucasian")


def three(v, lo, mid, hi):
    """Blend weights of three named steps for a value from 0 to 1."""
    return [(n, w) for n, w in ((lo, max(0, 1 - 2 * v)), (mid, 1 - abs(2 * v - 1)), (hi, max(0, 2 * v - 1))) if w > 0]


class Base:
    def __init__(self, data):
        self.data = Path(data)
        rows = [line.split() for line in (self.data / "3dobjs/base.obj").read_text().splitlines()]
        self.rest = np.array([r[1:4] for r in rows if r and r[0] == "v"], float)
        self.uv = np.array([r[1:3] for r in rows if r and r[0] == "vt"], float)
        corners = [[c.split("/") for c in r[1:]] for r in rows if r and r[0] == "f"]
        self.faces = [[int(c[0]) - 1 for c in f] for f in corners]
        self.face_uv = [[int(c[1]) - 1 for c in f] for f in corners]
        groups = json.loads((self.data / "mesh_metadata/basemesh_vertex_groups.json").read_text())
        self.groups = {k: np.concatenate([np.arange(a, b + 1) for a, b in v]) for k, v in groups.items()}
        self._targets = {}

    def target(self, path):
        if path not in self._targets:
            file = self.data / "targets" / f"{path}.target.gz"
            if not file.exists():
                raise FileNotFoundError(path)
            rows = [r.split() for r in gzip.open(file, "rt") if r.strip() and r[0] != "#"]
            self._targets[path] = np.array([r[0] for r in rows], int), np.array([r[1:4] for r in rows], float).reshape(-1, 3)
        return self._targets[path]

    def faces_of(self, group):
        """Indices of the faces whose corners all lie in a group."""
        inside = np.zeros(len(self.rest), bool)
        inside[self.groups[group]] = True
        return [k for k, f in enumerate(self.faces) if inside[f].all()]

    @cached_property
    def normals(self):
        out = np.zeros_like(self.rest)
        for k in self.faces_of("body"):
            f = self.faces[k]
            out[f] += np.cross(self.rest[f[2]] - self.rest[f[0]], self.rest[f[3]] - self.rest[f[1]])
        return out / np.maximum(1e-9, np.linalg.norm(out, axis=1))[:, None]

    def joint(self, points, name):
        return points[self.groups[f"joint-{name}"]].mean(0)

    def shape(self, sex, age=0.0, muscle=0.5, weight=0.5, height=0.5, cup=0.5, firm=0.5, ideal=0.0, race=(1, 1, 1), parts=()):
        """Return the points of one adult. Age runs from 0 (25 years) to 1 (90).

        `race` weighs MakeHuman's three regional face and body averages.
        `parts` is {target: weight}; a "~" in a name means both sides."""
        points = self.rest.copy()

        def add(path, w):
            if abs(w) > 1e-4:
                ids, move = self.target(path)
                points[ids] += move * w

        ages = [(n, w) for n, w in (("young", 1 - age), ("old", age)) if w > 0]
        builds = list(itertools.product(three(muscle, "minmuscle", "averagemuscle", "maxmuscle"), three(weight, "minweight", "averageweight", "maxweight")))
        for a, w in ages:
            for name, r in zip(RACES, race):
                add(f"macrodetails/{name}-{sex}-{a}", w * r / sum(race))
            for (m, x), (k, y) in builds:
                part = w * x * y
                add(f"macrodetails/universal-{sex}-{a}-{m}-{k}", part)
                tall = "maxheight" if height > 0.5 else "minheight"
                add(f"macrodetails/height/{sex}-{a}-{m}-{k}-{tall}", part * abs(2 * height - 1))
                add(f"macrodetails/proportions/{sex}-{a}-{m}-{k}-idealproportions", part * ideal)
                if sex == "female":
                    for (c, u), (f, v) in itertools.product(three(cup, "mincup", "averagecup", "maxcup"), three(firm, "minfirmness", "averagefirmness", "maxfirmness")):
                        try:
                            add(f"breast/{sex}-{a}-{m}-{k}-{c}-{f}", part * u * v)
                        except FileNotFoundError:
                            pass  # MakeHuman stores no file for its neutral step.
        for path, w in dict(parts).items():
            for side in "lr" if "~" in path else "l":
                add(path.replace("~", side), w)
        points[:, 1] -= points[self.groups["body"], 1].min()
        return points

    def bones(self):
        """The CC0 53-bone skeleton: {name: (parent, joint group)}, parents first, and weights."""
        if not hasattr(self, "_bones"):
            rigs = self.data / "rigs/standard"
            rows = json.loads((rigs / "rig.game_engine.json").read_text())
            left, order = dict(rows), {}
            while left:
                for k in [k for k, v in left.items() if not v["parent"] or v["parent"] in order]:
                    order[k] = left[k]["parent"], left.pop(k)["head"].get("cube_name")
            weights = np.zeros((len(self.rest), len(order)))
            names = list(order)
            for k, rows in json.loads((rigs / "weights.game_engine.json").read_text())["weights"].items():
                ids, w = np.array(rows, float).reshape(-1, 2).T
                weights[ids.astype(int), names.index(k)] = w
            weights /= np.maximum(1e-9, weights.sum(1))[:, None]
            self._bones = order, weights
        return self._bones

    def pose(self, points, turns):
        """Turn joints by {bone: (x, y, z) degrees} about the body's own axes."""
        bones, weights = self.bones()
        world, out = {}, np.zeros_like(points)
        for k, (name, (parent, cube)) in enumerate(bones.items()):
            at = np.eye(4) if not parent else world[parent]
            if name in turns:
                m = np.eye(4)
                for axis, angle in enumerate(np.radians(turns[name])):
                    c, s, r = np.cos(angle), np.sin(angle), np.eye(4)
                    i, j = [(1, 2), (2, 0), (0, 1)][axis]
                    r[i, i], r[j, j], r[i, j], r[j, i] = c, c, -s, s
                    m = r @ m
                h = points[self.groups[cube]].mean(0)
                m[:3, 3] = h - m[:3, :3] @ h
                at = at @ m
            world[name] = at
            out += weights[:, k : k + 1] * (points @ at[:3, :3].T + at[:3, 3])
        loose = weights.sum(1) < 0.5
        out[loose] = points[loose]
        out[:, 1] -= out[self.groups["body"], 1].min()
        return out


def mirror(turns):
    """Expand names ending in "_" to both sides; right is the mirror of left."""
    out = {}
    for k, (x, y, z) in turns.items():
        out.update({k + "l": (x, y, z), k + "r": (x, -y, -z)} if k.endswith("_") else {k: (x, y, z)})
    return out


CURL = {f"{f}_0{i}_": (0, 0, -a) for f, a in (("index", 4), ("middle", 6), ("ring", 8), ("pinky", 10)) for i in (1, 2, 3)}
# Weight on the right leg, left foot ahead, arms hanging.
STAND = mirror({"upperarm_": (3, 0, -30), "lowerarm_": (-13, 0, -4), "hand_": (4, 28, 8), "clavicle_": (0, 0, -3), "thumb_01_": (0, 0, -10), "thumb_02_": (0, 0, -8), **CURL}) | {
    "pelvis": (0, 0, -2.0), "spine_01": (0, 0, 2.0), "spine_02": (0, 0, 1.2), "spine_03": (0, 0, 1.0), "neck_01": (0, 0, -1.2),
    "thigh_l": (-9, 9, -4), "calf_l": (13, 0, 0), "foot_l": (-4, 0, 3), "thigh_r": (1, -5, 5.5), "foot_r": (-1, 0, -4)}
