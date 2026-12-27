"""The Alien Farm and the Maintenance Factory of the Alien Dimension.

    blender --background --factory-startup --python-exit-code 1 --python alien/source/farm-maintenance.py

writes alien/models/farm-maintenance.glb. farm-maintenance.json holds the
outline of the first models: craft stop at every face, so everything but the
farm's roots is drawn inside it. No original art is read.

x and y are map units, y towards the viewer, and heights have the same scale.
The baker copies the paint under every quad to a shared sheet, so each quad
uses one CELL x CELL square, and repeated parts repeat their squares. The two
halves of a body also share theirs, as they never show together."""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "models" / "farm-maintenance.glb"
OUTLINE = json.loads((HERE / "farm-maintenance.json").read_text())
CELL, SHEET = 12, 1024
TAU = math.tau
rad = np.radians


# ---------------------------------------------------------------- numbers


def step(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(h):
    return np.array([(h >> s) & 255 for s in (16, 8, 0)], float)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def lattice(i, seed):
    h = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535


def noise(p, seed=0):
    """Smooth noise, 0 to 1, at points (..., 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for c in np.ndindex(2, 2, 2):
        out = out + lattice(i + np.array(c), seed) * np.prod(np.where(np.array(c), f, 1 - f), -1)
    return out


def cloud(p, seed=0, octaves=4):
    return sum(noise(p * 2**k, seed + k) / 2**k for k in range(octaves)) / sum(1 / 2**k for k in range(octaves))


def cords(p, seed=0, wide=0.05):
    """1 on thin lines that branch and meet."""
    return 1 - step(0, wide, np.abs(cloud(p, seed, 3) - 0.5))


# ------------------------------------------------------------- the outline


class Outline:
    """Distance from an inner point to the first model's skin, by direction."""

    def __init__(self, name):
        o = OUTLINE[name]
        self.center = np.array(o["center"])
        self.table = np.array(o["radius"])
        self.low, self.high = rad(o["low"]), rad(o["high"])

    def of(self, table, turn, lift):
        n, m = table.shape[1], table.shape[0]
        u = (np.asarray(turn) / TAU * n) % n
        v = np.clip((np.asarray(lift) - self.low) / (self.high - self.low) * (m - 1), 0, m - 1.000001)
        i, j = np.floor(u).astype(int) % n, np.floor(v).astype(int)
        f, g = u - np.floor(u), v - j
        at = lambda a, b: table[b, a % n]
        return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g

    def point(self, r, turn, lift):
        r, turn, lift = np.broadcast_arrays(np.asarray(r, float), turn, lift)
        return self.center + np.stack([r * np.cos(turn) * np.cos(lift), r * np.sin(turn) * np.cos(lift), r * np.sin(lift)], -1)

    def calm(self, across, along, blur):
        """The outline without its narrow bumps: the least radius nearby, blurred."""
        t = self.table
        roll = lambda a, i, j: np.roll(a[np.clip(np.arange(len(a)) + j, 0, len(a) - 1)], i, 1)
        t = np.min([roll(t, i, j) for i in range(-across, across + 1) for j in range(-along, along + 1)], 0)
        for _ in range(blur):
            t = (2 * t + roll(t, 1, 0) + roll(t, -1, 0) + roll(t, 0, 1) + roll(t, 0, -1)) / 6
        return np.minimum(t, self.table)

    def lifts(self, rows):
        """Heights as angles, evenly spaced along the mean outline."""
        e = np.linspace(self.low, self.high, 600)
        r = self.of(self.table.mean(1, keepdims=True).repeat(2, 1), 0, e)
        q = np.stack([r * np.cos(e), r * np.sin(e)], -1)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        return np.interp(np.linspace(0, s[-1], rows + 1), s, e)


def facing(angle):
    """Turn of a direction, in degrees to the right of the original's camera."""
    return rad(45 - angle)


# --------------------------------------------------------------- the mesh


class Model:
    def __init__(self, name):
        self.name, self.quads, self.body = name, [], 0

    def grid(self, p, at, columns=None, out=None, first=True):
        """Quads over points p[row][column]. at is the paint's corner cell; the
        paint repeats every `columns` cells. Faces turn away from `out`."""
        p = np.asarray(p, float)
        columns = columns or p.shape[1] - 1
        for j in range(p.shape[0] - 1):
            for i in range(p.shape[1] - 1):
                c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                q = np.array([p[a] for a in c])
                x, y = at[0] + (i % columns) * CELL, at[1] + j * CELL
                uv = [(x, y), (x + CELL, y), (x + CELL, y + CELL), (x, y + CELL)]
                n = np.cross(q[2] - q[0], q[3] - q[1])
                if np.linalg.norm(n) < 1e-9:
                    continue
                if out is not None and n @ (q.mean(0) - (out(j, i) if callable(out) else out)) < 0:
                    q, uv = q[::-1], uv[::-1]
                self.quads.append((q, uv, first and i < columns))

    def tube(self, line, at, sides, repeat=None, shape=None, first=True, sunk=0):
        """Rings round a line of (x, y, z, radius). The first `sunk` rings hide
        in the body and keep the slant of the next."""
        line = np.asarray(line, float)
        c, r = line[:, :3], line[:, 3]
        d = np.gradient(c, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        d[:sunk] = d[sunk]
        up = np.array([0, 0, 1.0]) if abs(d[0][2]) < 0.9 else np.array([1.0, 0, 0])
        rings = []
        for k in range(len(c)):
            up = up - d[k] * (up @ d[k])
            up /= np.linalg.norm(up)
            side = np.cross(d[k], up)
            a = np.arange(sides + 1) * TAU / sides
            w = r[k] * (shape(k, a) if shape else 1)
            rings.append(c[k] + (np.cos(a) * w)[:, None] * side + (np.sin(a) * w)[:, None] * up)
        self.grid(rings, at, repeat, lambda j, i: (c[j] + c[j + 1]) / 2, first)
        return rings

    def object(self, quads):
        """x, y of the map and height become Blender's x, -y and z. The export
        turns them into the GLB's x, z and y."""
        verts, faces, uvs, owner = [], [], [], []
        for q, uv, first in quads:
            pts = [(a[0], -a[1], a[2]) for a in q][::-1]
            uv = uv[::-1]
            # Drop the double corner at a tip, and start at the shorter diagonal.
            keep = [i for i in range(4) if np.linalg.norm(np.subtract(pts[i], pts[i - 1])) > 1e-4]
            pts, uv = [pts[i] for i in keep], [uv[i] for i in keep]
            if len(pts) < 3:
                continue
            if len(pts) == 4 and np.linalg.norm(np.subtract(pts[0], pts[2])) > np.linalg.norm(np.subtract(pts[1], pts[3])):
                pts, uv = pts[1:] + pts[:1], uv[1:] + uv[:1]
            n = len(verts)
            verts += pts
            # Triangles in pairs that share their first and third corners: the baker joins them again.
            for t in ((0, 1, 2), (0, 2, 3))[: len(pts) - 2]:
                faces.append(tuple(n + i for i in t))
                uvs += [(uv[i][0] / SHEET, 1 - uv[i][1] / SHEET) for i in t]
                owner.append(first)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(verts, [], faces)
        layer = me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", np.array(uvs).ravel())
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob, np.array(uvs).reshape(-1, 3, 2), np.array(owner)


# ------------------------------------------------------------ paint places

FARM_SKIN, FARM_GRID = (0, 0), (48, 36)
PLANT_SKIN, PLANT_GRID = (0, 444), (60, 48)
EYE, EYE_GRID = (588, 0), (20, 5)
LIP, LIP_GRID = (840, 0), (8, 6)
ROOT, ROOT_GRID = (588, 72), (8, 10)
FOOT, FOOT_GRID = (696, 72), (12, 6)
LEG, LEG_GRID = (852, 84), (10, 8)
HORN, HORN_GRID = (588, 204), (10, 13)
VEIN, VEIN_GRID = (720, 204), (2, 2)

SKIRT = [(facing(-14 + 36 * k), rad(23.5), 6.3, 12.0) for k in range(10)]
# Where each root leaves the foot, then for each of its tips the swing, the reach
# and the share of the way at which it parts from the trunk.
ROOTS = [
    (-40, [(-24, 50, 0.22), (3, 56, 0.5), (21, 46, 0.4)]),
    (8, [(-19, 47, 0.35), (-3, 55, 0.5), (22, 52, 0.2)]),
    (60, [(-17, 50, 0.25), (13, 55, 0.4)]),
    (107, [(-21, 46, 0.3), (2, 53, 0.5), (19, 49, 0.25)]),
    (157, [(-15, 52, 0.3), (14, 47, 0.35)]),
    (207, [(-20, 48, 0.25), (4, 54, 0.45), (20, 47, 0.35)]),
    (268, [(-20, 53, 0.3), (-1, 47, 0.5), (20, 51, 0.2)]),
]
DOME = [(facing(-23 + 60 * k), rad(63.5), 6.7, 9.7) for k in range(6)]


# ---------------------------------------------------------------- the farm


class Farm(Outline):
    """A mound of mottled hide with a ring of glassy eyes round its foot,
    another round its crown, and forked roots that hold the ground."""

    def __init__(self):
        super().__init__("farm")
        self.quiet = self.calm(0, 0, 1)
        self.rim = self.lifts(400)
        r = self.of(self.table.mean(1, keepdims=True).repeat(2, 1), 0, self.rim)
        self.along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r * np.cos(self.rim)), np.diff(r * np.sin(self.rim))))])
        self.girth = r * np.cos(self.rim)

    def near(self, turn, lift, eyes):
        """Distance to the nearest eye: 0 at its middle, 1 at its edge."""
        s, best = np.interp(lift, self.rim, self.along), 99.0
        for t, e, w, h in eyes:
            across = (np.asarray(turn) - t + math.pi) % TAU - math.pi
            wide = np.interp(lift, self.rim, self.girth)
            best = np.minimum(best, np.hypot(across * wide / w, (s - np.interp(e, self.rim, self.along)) / h))
        return best

    def hide(self, turn, lift):
        turn, lift = np.asarray(turn, float), np.asarray(lift, float)
        near = np.minimum(self.near(turn, lift, SKIRT), self.near(turn, lift, DOME))
        p = half(turn, self.of(self.quiet, turn, lift) * np.cos(lift), np.sin(lift) * 34)
        inset = 0.4 + 1.1 * step(0.4, 0.7, cloud(p * 0.11, 3, 2))
        inset = inset + 1.9 * (1 - step(0.8, 1.2, near)) - 0.6 * np.exp(-((near - 1.3) / 0.2) ** 2)
        # Folds run down the foot, and meet on the crown.
        folds = 0.5 + 0.5 * np.cos(12 * (turn - facing(0)))
        inset = inset + 1.8 * folds**2 * (1 - step(rad(-12), rad(9), lift))
        inset = inset + 1.3 * (0.5 + 0.5 * np.cos(6 * (turn - facing(-23)))) ** 2 * step(rad(74), rad(82), lift)
        return self.of(self.quiet, turn, lift) - np.maximum(inset, 0.45)

    def build(self):
        m = Model("farm")
        cols, rows = FARM_GRID
        turn, lift = np.meshgrid(np.arange(2 * cols + 1) * TAU / (2 * cols), self.lifts(rows)[::-1])
        r = self.hide(turn, lift)
        r[0] = r[0].mean()
        p = self.point(r, turn, lift)
        p[-1, :, 2] = 0  # the wall stands on the ground
        m.grid(p, FARM_SKIN, cols, self.center)
        for k, eye in enumerate(SKIRT + DOME):
            self.eye(m, eye, k == 0)
        m.body = len(m.quads)
        for k, (at, tips) in enumerate(ROOTS):
            self.root(m, at, tips, k)
        return m

    def spot(self, eye, across, along):
        """The direction of a point of an eye, given in shares of its size."""
        t, e, w, h = eye
        s = np.interp(e, self.rim, self.along) + along * h
        lift = np.interp(s, self.along, self.rim)
        return t + across * w / np.interp(lift, self.rim, self.girth), lift

    def eye(self, m, eye, first):
        cols, rows = EYE_GRID
        a, k = np.meshgrid(np.arange(cols + 1) * TAU / cols, np.array([0, 0.3, 0.56, 0.78, 0.94, 1.04]))
        turn, lift = self.spot(eye, k * np.cos(a), k * np.sin(a))
        inner = self.hide(turn, lift)
        dome = 4.2 * np.sqrt(np.clip(1 - (k / 1.04) ** 2, 0, 1)) - 0.3
        r = np.minimum(inner + dome, self.of(self.table, turn, lift) - 0.5)
        m.grid(self.point(r, turn, lift), EYE, None, self.center, first)
        # A rolled lip holds the glass.
        n = 3 * LIP_GRID[0]
        a = np.arange(n + 1) * TAU / n
        turn, lift = self.spot(eye, 1.03 * np.cos(a), 1.03 * np.sin(a))
        c = self.point(self.hide(turn, lift) + 0.1, turn, lift)
        thick = 0.6 + 0.12 * np.cos(3 * a + eye[0] * 5)
        rings = []
        for i in range(n + 1):
            out = c[i] - self.center
            d = c[(i + 1) % n] - c[(i - 1) % n]
            d, out = d / np.linalg.norm(d), out / np.linalg.norm(out)
            side = np.cross(d, out)
            out = np.cross(side, d)
            b = np.arange(LIP_GRID[1] + 1) * TAU / LIP_GRID[1]
            rings.append(c[i] + thick[i] * (np.cos(b)[:, None] * side / np.linalg.norm(side) + np.sin(b)[:, None] * out))
        rings = np.array(rings)
        for j in range(LIP_GRID[1]):
            m.grid(rings[:, j : j + 2].transpose(1, 0, 2), (LIP[0], LIP[1] + j * CELL), LIP_GRID[0], lambda _, i: (c[i] + c[i + 1]) / 2, first)

    def root(self, m, at, tips, k):
        """Thick arms that leave the foot as one webbed trunk and part on the way
        to their tips, low on the ground."""
        t = np.linspace(0, 1, ROOT_GRID[1] + 1)
        for i, (swing, reach, fork) in enumerate(tips):
            away = 28 + (reach - 28) * t
            bend = 11 * np.sin(t * 6.5 + 2.4 * i + 1.7 * k) * t * (1 - t) * 2
            turn = facing(at + swing * (0.16 + 0.84 * step(fork - 0.2, 1.05, t)) + bend)
            thick = np.interp(t, [0, 0.2, 0.45, 0.7, 0.9, 1], [6.2, 5.3, 4.1, 2.7, 1.5, 0.15])
            thick = thick * (1 + 0.1 * np.sin(t * 13 + 2 * i + k))
            high = np.interp(t, [0, 0.15, 0.35, 0.6, 0.85, 1], [7.5, 5.0, 2.8, 1.5, 0.7, 0.3])
            line = np.stack([self.center[0] + away * np.cos(turn), self.center[1] + away * np.sin(turn), high, thick], -1)
            knots = lambda j, a: (1 - 0.15 * (0.5 + 0.5 * np.cos(3 * a + 0.5 * j + i))) / np.hypot(np.cos(a), np.sin(a) / 0.72)
            m.tube(line, ROOT, ROOT_GRID[0], shape=knots, first=k == i == 0)


# --------------------------------------------------- the maintenance factory


class Plant(Outline):
    """A heart that pumps the city's food: swollen lobes, cords of vessels and
    cut arteries, on stalks with suckered feet."""

    def __init__(self):
        super().__init__("maintenance")
        self.limbs = OUTLINE["maintenance"]["limbs"]
        self.quiet = self.table

    def groove(self, turn, lift):
        """Depth, 0 to 1, of the clefts between the lobes."""
        turn, lift = np.asarray(turn, float), np.asarray(lift, float)
        deep = 0.0
        for at, wave, wide, low, high, much in ((-5, 7, 4.0, -80, 48, 1.0), (37, -9, 3.6, -60, 62, 0.8), (-62, 10, 6.0, 5, 70, 0.4), (88, 8, 6.0, -70, 20, 0.45)):
            for half_turn in (0, 180):
                line = facing(at + half_turn + wave * np.sin(2.6 * lift + at))
                d = ((turn - line + math.pi) % TAU - math.pi) * np.cos(lift) * 46
                on = step(rad(low - 14), rad(low + 14), lift) * (1 - step(rad(high - 18), rad(high + 18), lift))
                deep = np.maximum(deep, much * on * np.exp(-np.abs(d / wide) ** 1.5))
        return deep

    def hide(self, turn, lift):
        turn, lift = np.asarray(turn, float), np.asarray(lift, float)
        base = self.of(self.quiet, turn, lift)
        p = half(turn, 46 * np.cos(lift), 46 * np.sin(lift))
        lumps = 0.8 * step(0.45, 0.8, cloud(p * 0.06, 11, 2)) + 0.3 * step(0.4, 0.8, cloud(p * 0.17, 17, 2))
        return base - 0.4 - lumps - 3.8 * self.groove(turn, lift)

    def build(self):
        m = Model("maintenance")
        cols, rows = PLANT_GRID
        turn, lift = np.meshgrid(np.arange(2 * cols + 1) * TAU / (2 * cols), self.lifts(rows)[::-1])
        r = self.hide(turn, lift)
        r[0], r[-1] = r[0].mean(), r[-1].mean()
        self.skin = self.point(r, turn, lift)
        m.grid(self.skin, PLANT_SKIN, cols, self.center)
        m.body = len(m.quads)
        seen = set()
        for k, limb in enumerate(self.limbs):
            kind = limb["kind"]
            {"horn": self.artery, "leg": self.stalk, "foot": self.sucker}[kind](m, np.array(limb["line"]), k, kind not in seen)
            seen.add(kind)
        self.vessels(m)
        return m

    def on_skin(self, p, height):
        """Points p moved along their rays from the middle to `height` above the
        body's flat quads, which lie up to a unit off the surface of hide()."""
        d = p - self.center
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        n = self.skin.shape[1] - 1
        i = np.floor(np.arctan2(d[..., 1], d[..., 0]) / TAU * n).astype(int) % n
        a, b, c, e = (q - self.center for q in (self.skin[:-1, i], self.skin[:-1, i + 1], self.skin[1:, i + 1], self.skin[1:, i]))
        # Each quad is cut at its shorter diagonal, as in Model.object.
        cut = (np.linalg.norm(a - c, axis=-1) <= np.linalg.norm(b - e, axis=-1))[..., None]
        far = 0
        for t in ((a, b, np.where(cut, c, e)), (np.where(cut, a, b), c, e)):
            side = np.stack([(np.cross(t[k], t[k - 2]) * d).sum(-1) for k in range(3)])
            hit = (side > -1e-6).all(0) | (side < 1e-6).all(0)
            normal = np.cross(t[1] - t[0], t[2] - t[0])
            slant = (normal * d).sum(-1)
            hit &= np.abs(slant) > 1e-9
            far = np.maximum(far, np.where(hit, (normal * t[0]).sum(-1) / np.where(hit, slant, 1), 0).max(0))
        return self.center + d * (far + height)[..., None]

    @staticmethod
    def spread(line, rows, end=1.0):
        t = np.linspace(0, end, rows + 1) * (len(line) - 1)
        return np.stack([np.interp(t, np.arange(len(line)), line[:, i]) for i in range(4)], -1)

    def artery(self, m, line, k, first):
        """A cut vessel: a wide root, a narrow neck, and an open, rolled mouth."""
        line = line[:-1]
        d = self.center - line[0, :3]
        root = np.append(line[0, :3] + d / np.linalg.norm(d) * 6, line[0, 3] * 0.5)
        q = self.spread(np.vstack([root, line]), 9, 0.96)
        t = np.linspace(0, 1, 10)
        q[:, 3] *= 0.965 * (1 - 0.05 * np.sin(math.pi * np.clip((t - 0.2) / 0.75, 0, 1)) - 0.02 * np.cos(t * 26))
        tip, end = q[-1], q[-1, :3] - q[-2, :3]
        end /= np.linalg.norm(end)
        w = tip[3]
        # The mouth folds in over its edge and ends in the dark.
        inner = [np.append(tip[:3] - end * a * w, w * b) for a, b in ((0.0, 0.78), (0.5, 0.66), (1.3, 0.55), (1.5, 0.02))]
        ribs = lambda j, a: 1 - 0.06 * (0.5 + 0.5 * np.cos(5 * a + k))
        m.tube(q, HORN, HORN_GRID[0], shape=ribs, first=first, sunk=2)
        rings = self.rings_at(end, np.vstack([q[-1], inner]), HORN_GRID[0], lambda a: ribs(9, a), q)
        m.grid(rings, (HORN[0], HORN[1] + 9 * CELL), None, tip[:3] + end * 40, first)
        flip(m, len(inner) * HORN_GRID[0])

    @staticmethod
    def rings_at(axis, rows, sides, shape, line):
        """Flat rings that continue the last ring of the tube round `line`."""
        c = line[:, :3]
        d = np.gradient(c, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        d[:2] = d[2]
        up = np.array([0, 0, 1.0]) if abs(d[0][2]) < 0.9 else np.array([1.0, 0, 0])
        for v in d:
            up = up - v * (up @ v)
            up /= np.linalg.norm(up)
        side = np.cross(d[-1], up)
        a = np.arange(sides + 1) * TAU / sides
        return [p[:3] + (np.cos(a) * p[3] * shape(a))[:, None] * side + (np.sin(a) * p[3] * shape(a))[:, None] * up for p in np.asarray(rows)]

    def stalk(self, m, line, k, first):
        d = self.center + [0, 0, -10] - line[-1, :3]
        top = np.append(line[-1, :3] + d / np.linalg.norm(d) * 9, line[-1, 3] * 0.9)
        q = self.spread(np.vstack([line, top]), LEG_GRID[1])
        q[:, 3] *= 0.97 * (0.95 + 0.05 * np.cos(np.arange(len(q)) * 2.1 + k))
        m.tube(q, LEG, LEG_GRID[0], shape=lambda j, a: 1 - 0.10 * (0.5 + 0.5 * np.cos(5 * a + 0.35 * j)), first=first)

    def sucker(self, m, line, k, first):
        """A foot that grips with a scalloped edge."""
        line = line[:-1]
        q = self.spread(line, FOOT_GRID[1])
        q[0, 3] *= 0.75  # closes round the stalk
        n = 2 * FOOT_GRID[0]
        a = np.arange(n + 1) * TAU / n
        rings = []
        for j, (x, y, z, r) in enumerate(q):
            out = j / FOOT_GRID[1]
            w = r * 0.97 * (1 - 0.09 * out * (0.5 + 0.5 * np.cos(8 * a + k)))
            rings.append(np.stack([x + w * np.cos(a), y + w * np.sin(a), np.full(n + 1, z - 0.05)], -1))
        m.grid(rings, FOOT, FOOT_GRID[0], np.array([line[0, 0], line[0, 1], -20.0]), first)

    def vessels(self, m):
        """Cords that branch over the lobes and end at the clefts."""
        rnd = np.random.default_rng(8)
        starts = [(facing(a), rad(e), h, 1.0) for a, e, h in (
            (-72, 30, 2.6), (-48, 8, 0.4), (-30, 40, 3.6), (-20, -8, 2.9), (12, 24, -0.5), (18, -14, 0.2), (30, 48, -1.2), (52, 30, 0.1), (60, 2, 0.5),
            (75, -22, 2.7), (98, 36, 3.4), (112, 6, 0.3), (130, -12, 2.8), (150, 28, -0.4), (165, 4, 0.3), (190, 34, 3.2), (205, -10, 0.2),
            (228, 20, 2.9), (246, -20, 0.4), (262, 40, 3.5), (278, 10, 0.1), (-95, -14, 0.6))]
        first = True
        while starts:
            turn, lift, head, size = starts.pop()
            line = []
            steps = int(15 * size)
            for i in range(steps):
                line.append((turn, lift, 0.62 * size * (1 - i / steps) ** 0.6 + 0.12))
                head += rnd.normal(0, 0.42)
                turn += 2.3 * math.cos(head) / max(8, 46 * math.cos(lift))
                lift += 2.3 * math.sin(head) / 46
                if abs(lift) > rad(68) or self.groove(turn, lift) > 0.25:
                    break
                if size > 0.5 and i in (4, 8):
                    starts.append((turn, lift, head + (0.9 if i == 4 else -0.9), size * 0.6))
            if len(line) < 3:
                continue
            # Short pieces, so that they bend with the quads below them.
            at = np.linspace(0, len(line) - 1, 2 * len(line) - 1)
            t, e, w = (np.interp(at, np.arange(len(line)), v) for v in np.array(line).T)
            c = self.point(self.hide(t, e), t, e)
            side = np.cross(np.gradient(c, axis=0), c - self.center)
            side *= 2 * w[:, None] / np.linalg.norm(side, axis=1, keepdims=True)
            rows = self.on_skin(np.stack([c + side, c, c - side]), 0.05 + np.stack([0 * w, np.minimum(w, 0.2), 0 * w]))
            for j in range(2):
                m.grid(rows[j : j + 2], (VEIN[0], VEIN[1] + j * CELL), VEIN_GRID[0], self.center, first)
                first = first and j == 0


def flip(m, count):
    """Turn the last faces round."""
    m.quads[-count:] = [(q[::-1], uv[::-1], first) for q, uv, first in m.quads[-count:]]


def half(turn, r, z):
    """A place for noise that both halves of a body share."""
    return np.stack(np.broadcast_arrays(np.cos(2 * turn) * r / 2 + 91, np.sin(2 * turn) * r / 2 + 57, z + 133), -1)


# ---------------------------------------------------------------- the paint


def cells(grid):
    """Texel middles of a block of cells, as shares of its width and height."""
    w, h = grid[0] * CELL, grid[1] * CELL
    return np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)


def put(sheet, at, picture):
    sheet[at[1] : at[1] + picture.shape[0], at[0] : at[0] + picture.shape[1]] = picture


def ring(u, v, across, along):
    """A place for noise on a tube."""
    return np.stack([np.cos(u * TAU) * across + 40, np.sin(u * TAU) * across + 40, v * along + 40], -1)


def paint(farm, plant):
    sheet = np.zeros((SHEET, SHEET, 3)) + rgb(0x5A3A48)

    # The farm's hide: pale leather with brown stains and violet-black patches.
    u, v = cells(FARM_GRID)
    turn, lift = u * math.pi, np.interp(1 - v, np.linspace(0, 1, FARM_GRID[1] + 1), farm.lifts(FARM_GRID[1]))
    p = half(turn, farm.of(farm.quiet, turn, lift) * np.cos(lift), np.sin(lift) * 34)
    near = np.minimum(farm.near(turn, lift, SKIRT), farm.near(turn, lift, DOME))
    c = mix(rgb(0x9A4E68), rgb(0xF8B4AC), step(0.36, 0.58, cloud(p * 0.13, 41)))
    c = mix(c, rgb(0x6E3428), 0.85 * step(0.5, 0.58, cloud(p * 0.19, 47)))
    c = mix(c, rgb(0x3E1A66), 0.92 * step(0.51, 0.56, cloud(p * 0.17, 53, 3)) * step(1.15, 1.35, near))
    c = mix(c, rgb(0xE2B8AE), 0.35 * np.exp(-((near - 1.25) / 0.1) ** 2))
    c = mix(c, rgb(0x2A1424), 0.8 * (1 - step(1.0, 1.16, near)))
    c = mix(c, rgb(0x4A2634), 0.5 * (1 - step(rad(-14), rad(4), lift)))
    put(sheet, FARM_SKIN, c)

    # The factory's hide: pink muscle, deep red in the clefts.
    u, v = cells(PLANT_GRID)
    turn, lift = u * math.pi, np.interp(1 - v, np.linspace(0, 1, PLANT_GRID[1] + 1), plant.lifts(PLANT_GRID[1]))
    p = half(turn, 46 * np.cos(lift), 46 * np.sin(lift))
    deep = plant.groove(turn, lift)
    c = mix(rgb(0xF09CA6), rgb(0xFFC4BE), step(0.36, 0.6, cloud(p * 0.075, 61)))
    c = mix(c, rgb(0xC46880), 0.45 * step(0.5, 0.68, cloud(p * 0.2, 67)))
    c = mix(c, rgb(0xE08898), 0.35 * step(0.54, 0.7, cloud(p * 0.05, 71, 3)))
    c = mix(c, rgb(0xAC5070), 0.35 * step(0.52, 0.66, cloud(p * np.array([0.12, 0.12, 0.3]), 73)))
    c = mix(c, rgb(0xFFD6CE), 0.3 * cords(p * 0.13, 79, 0.03))
    c = mix(c, rgb(0x702048), 0.85 * step(0.2, 0.95, deep))
    c = mix(c, rgb(0x9C5068), 0.5 * (1 - step(rad(-62), rad(-22), lift)))
    put(sheet, PLANT_SKIN, c)

    # Pinkish violet glass as in the city sprite, brightest above the middle.
    u, v = cells(EYE_GRID)
    k = np.interp(v, np.linspace(0, 1, 6), [0, 0.3, 0.56, 0.78, 0.94, 1.04])
    x, y = k * np.cos(u * TAU), k * np.sin(u * TAU)
    c = mix(rgb(0xB04AA8), rgb(0x843A84), step(0.25, 1.0, np.hypot(x, y - 0.12)))
    c = mix(c, rgb(0xD064CA), 0.7 * (1 - step(0.0, 0.62, np.hypot(x * 1.3, (y - 0.38) * 1.1))))
    c = mix(c, rgb(0xE890E4), 0.55 * (1 - step(0.05, 0.2, np.hypot(x * 1.5, y - 0.48))))
    c = mix(c, rgb(0x3C2050), step(0.9, 1.02, k))
    # Four bits a channel would show as rings, so scatter the steps.
    c = c + (np.random.default_rng(3).random(c.shape[:2])[..., None] - 0.5) * 15
    put(sheet, EYE, c)

    u, v = cells(LIP_GRID)
    p = ring(u, v, 2.4, 2)
    c = mix(rgb(0x9C6464), rgb(0xE6C0B4), step(0.35, 0.65, cloud(p * 0.9, 83)))
    put(sheet, LIP, mix(c, rgb(0x4C2838), 0.5 * step(0.55, 0.7, cloud(p * 1.4, 89))))

    u, v = cells(ROOT_GRID)
    p = ring(u, v, 1.6, 12)
    c = mix(rgb(0xB87068), rgb(0xFFD2C0), step(0.34, 0.6, cloud(p * np.array([1.5, 1.5, 0.16]), 97)))
    c = mix(c, rgb(0x6A3444), 0.6 * step(0.54, 0.7, cloud(p * np.array([1.1, 1.1, 0.3]), 101)))
    put(sheet, ROOT, mix(c, rgb(0x5A2C34), 0.8 * step(0.8, 1.0, v)))

    u, v = cells(LEG_GRID)
    p = ring(u, v, 3, 16)
    c = mix(rgb(0xCC7C90), rgb(0xFABAB8), step(0.36, 0.64, cloud(p * np.array([0.9, 0.9, 0.18]), 103)))
    put(sheet, LEG, mix(c, rgb(0x5C2448), 0.7 * step(0.55, 1.0, v)))

    u, v = cells(FOOT_GRID)
    p = ring(u, 0 * v, 3 + 5 * v, 1)
    c = mix(rgb(0xD07E94), rgb(0xFCBEBC), step(0.36, 0.64, cloud(p * 0.5, 107)))
    c = mix(c, rgb(0x7A3860), 0.5 * (0.5 + 0.5 * np.cos(v * 26)) * step(0.2, 0.6, v))
    put(sheet, FOOT, mix(c, rgb(0x5A2648), step(0.86, 1.0, v)))

    u, v = cells(HORN_GRID)
    wall, k = HORN_GRID[1] - 4, v * HORN_GRID[1]
    p = ring(u, v, 2, 18)
    c = mix(rgb(0xD88898), rgb(0xFFD6CE), step(0.34, 0.66, cloud(p * np.array([1.4, 1.4, 0.25]), 109)))
    c = mix(c, rgb(0xA64460), 0.7 * (1 - step(0.5, 4.5, k)))
    c = mix(c, rgb(0xF8DCD0), 0.7 * step(wall - 1.2, wall, k) * (1 - step(wall + 0.8, wall + 1.2, k)))
    c = mix(c, rgb(0x8E2038), step(wall + 0.7, wall + 1.6, k))
    put(sheet, HORN, mix(c, rgb(0x2A0818), step(wall + 1.5, wall + 2.8, k)))

    u, v = cells(VEIN_GRID)
    c = mix(rgb(0xF4A8AE), rgb(0xFFC8C4), 0.8 * (1 - np.abs(2 * v - 1)))
    put(sheet, VEIN, c)
    return sheet


# ------------------------------------------------------------ bake and save


def shade(models):
    """Soft shadow for the first copy of each square. Limbs stand on one half
    of a body only, so the body, which shares its paint, is shaded without them."""
    size = SHEET
    image = bpy.data.images.new("shade", size, size, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new("shade")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    ao, glow, out, tex = (nodes.new("ShaderNode" + k) for k in ("AmbientOcclusion", "Emission", "OutputMaterial", "TexImage"))
    ao.samples, ao.inputs["Distance"].default_value = 24, 7.0
    links.new(ao.outputs["AO"], glow.inputs["Color"])
    links.new(glow.outputs[0], out.inputs["Surface"])
    tex.image = image
    nodes.active = tex
    clear = True
    for m in models:
        body, limbs = m.quads[: m.body], m.quads[m.body :]
        for quads in (body, [(q, uv, False) for q, uv, _ in body] + limbs):
            ob, uv, owner = m.object(quads)
            ob.data.materials.append(mat)
            uv[~owner] += 5  # outside the picture
            ob.data.uv_layers[0].data.foreach_set("uv", uv.ravel())
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            bpy.ops.object.bake(type="EMIT", margin=0, use_clear=clear)
            clear = False
            bpy.data.objects.remove(ob)
    got = np.empty(size * size * 4, np.float32)
    image.pixels.foreach_get(got)
    return got.reshape(size, size, 4)[::-1, :, 0]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.seed = 0
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    farm, plant = Farm(), Plant()
    models = [farm.build(), plant.build()]
    dark = shade(models)
    objects = [m.object(m.quads)[0] for m in models]
    # The noise of the shadow would cost more in the scene file than the paint.
    pad = np.pad(dark, 1, mode="edge")
    dark = sum(pad[1 + i : SHEET + 1 + i, 1 + j : SHEET + 1 + j] * (2 - abs(i)) * (2 - abs(j)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 16
    # A vessel is part of the skin, so it takes no shadow from it.
    dark[VEIN[1] : VEIN[1] + VEIN_GRID[1] * CELL, VEIN[0] : VEIN[0] + VEIN_GRID[0] * CELL] = 0.85
    # Nor does a root turn black where it leaves the foot.
    root = dark[ROOT[1] : ROOT[1] + ROOT_GRID[1] * CELL, ROOT[0] : ROOT[0] + ROOT_GRID[0] * CELL]
    root[:] = 0.6 + 0.4 * root
    # The middle of an eye is triangles, which leave half of their squares black.
    eye = dark[EYE[1] : EYE[1] + EYE_GRID[1] * CELL, EYE[0] : EYE[0] + EYE_GRID[0] * CELL]
    eye[: CELL + 2] = eye[CELL + 2]
    eye[:, -1] = eye[:, -2]
    c = paint(farm, plant)
    c = np.clip(c * (0.32 + 0.74 * dark[..., None]), 0, 255)
    # The scene keeps four bits of each channel.
    c = np.round(c / 17) * 17 / 255

    image = bpy.data.images.new("farm-maintenance", SHEET, SHEET, alpha=False)
    image.pixels.foreach_set(np.concatenate([c, np.ones((SHEET, SHEET, 1))], -1)[::-1].astype(np.float32).ravel())
    image.file_format = "PNG"
    image.pack()
    mat = bpy.data.materials.new("flesh")
    mat.use_nodes = True
    mat.use_backface_culling = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    surface = mat.node_tree.nodes["Principled BSDF"]
    surface.inputs["Roughness"].default_value = 0.5
    mat.node_tree.links.new(tex.outputs[0], surface.inputs["Base Color"])
    for ob, x in zip(objects, (0, 125)):
        ob.data.materials.append(mat)
        ob.location.x = x  # apart, so that Blender shows both
    OUT.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_normals=False, export_yup=True, export_apply=False,
                              export_animations=False, export_image_format="AUTO", export_extras=False)
    for ob in objects:
        print(ob.name, len(ob.data.polygons), "triangles")


main()
