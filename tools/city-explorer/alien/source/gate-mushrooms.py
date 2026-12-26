"""The Dimension Gate Generator and the giant mushrooms of the Alien Dimension.

    blender -b --factory-startup -P alien/source/gate-mushrooms.py

Writes alien/models/gate-mushrooms.glb. Points are glTF points: y is up and a
map level is LEVEL high. Every shape is a skin round an upright axis. Its
outline is the surface that craft already fly round, so relief is only ever cut
into it (`cut`, in model units). `fine` is relief too small for the mesh. Both
are shaded into the paint, because the viewer has no normal maps.

The baker copies the paint under every quad into a sheet that all models share.
It adds 4 texels to each side and rounds the height up to 8, 16, 32 and so on.
So every quad here has whole texels for edges and is 4 or 12 texels high. In
the texture, angles run down and the way along a shape runs to the right.

The gate follows the UFOpaedia: a mossy head with a belt of holes, a fluted
neck and knotted fingers. Only the sprites show the mushrooms. Their caps
stand higher than craft used to know them, to match those sprites."""

import math
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "models/gate-mushrooms.glb"
WIDTH, HEIGHT = 1024, 512
LEVEL = 16 / math.sqrt(1.5)
# How far the rim and dome of a cap stand above the level that it belongs to,
# as in the sprite. The neck stretches down from there.
LIFT = 8 / math.sqrt(1.5)
TAU = 2 * math.pi

# ------------------------------------------------------------------- noise


def lattice(cell, seed):
    """Repeatable values, 0 to 1, for whole-numbered cells."""
    c = cell.astype(np.int64)
    h = (c[..., 0] * 73856093 ^ c[..., 1] * 19349663 ^ c[..., 2] * 83492791 ^ seed * 2654435761) & 0xFFFFFFFF
    for shift, by in ((16, 0x45D9F3B), (15, 0x2C1B3C6D), (16, 1)):
        h = ((h ^ h >> shift) * by) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def noise(p, scale, seed=0, octaves=3):
    """Smooth noise about 0.5. scale is the size of the largest features."""
    total, gain, weight = 0, 0.5, 0
    for o in range(octaves):
        q = p * (2**o / scale) + 17.3 * o
        cell = np.floor(q)
        f = q - cell
        f = f * f * (3 - 2 * f)
        value = 0
        for corner in np.ndindex(2, 2, 2):
            w = np.prod(np.where(corner, f, 1 - f), axis=-1)
            value = value + w * lattice(cell + corner, seed + o)
        total, weight, gain = total + gain * value, weight + gain, gain / 2
    return total / weight


def cells(p, seed=0):
    """Distance from the edge between the two nearest seeds, and the nearest one's value."""
    cell = np.floor(p)
    first, second = np.full(p.shape[:-1], 9.0), np.full(p.shape[:-1], 9.0)
    value = np.zeros(p.shape[:-1])
    for step in np.ndindex(3, 3, 3):
        at = cell + np.array(step) - 1
        spot = at + np.stack([lattice(at, seed + k) for k in (1, 2, 3)], -1)
        d = np.linalg.norm(spot - p, axis=-1)
        near = d < first
        second = np.where(near, first, np.minimum(second, d))
        first = np.where(near, d, first)
        value = np.where(near, lattice(at, seed + 4), value)
    return second - first, value


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- paint


def rgb(h):
    return np.array([h >> 16 & 255, h >> 8 & 255, h & 255], float)


def mix(a, b, t):
    a, b = (rgb(c) if isinstance(c, int) else c for c in (a, b))
    return a + (b - a) * np.asarray(t)[..., None]


def blur(h, size, wrap):
    """A box blur, twice, that runs on round the shape."""
    for axis, n in ((0, size), (1, size)) * 2:
        n = min(n, h.shape[axis] // 2 - 1)
        pad = [(0, 0), (0, 0)]
        pad[axis] = (n + 1, n)
        s = np.cumsum(np.pad(h, pad, mode="edge" if axis or not wrap else "wrap"), axis=axis)
        hi, lo = np.take(s, range(2 * n + 1, s.shape[axis]), axis), np.take(s, range(0, s.shape[axis] - 2 * n - 1), axis)
        h = (hi - lo) / (2 * n + 1)
    return h


sheet = np.full((HEIGHT, WIDTH, 3), rgb(0x5A6428))


def shade(color, height, strength, wrap=True):
    """Light ridges and dark hollows, at two sizes."""
    k = 0.6 * (height - blur(height, 1, wrap)) + 0.4 * (height - blur(height, 6, wrap))
    return color * (1 + np.clip(k * strength, -0.6, 0.45))[..., None]


def paint(tile, color):
    (x, y), (h, w) = tile, color.shape[:2]
    sheet[y : y + h, x : x + w] = np.clip(color, 0, 255)


# ------------------------------------------------------------------ shapes


class Shape:
    def __init__(self):
        self.points, self.faces, self.uvs = [], [], []

    def grid(self, points, tile, size, close=False):
        """Quads through rows of points, seen from the side where the rows
        climb and the columns run to the right. Each covers size texels."""
        (x, y), (w, h) = tile, size
        rows, cols = points.shape[:2]
        start = len(self.points)
        self.points += points.reshape(-1, 3).tolist()

        def corner(i, j):
            return start + i * cols + (j % cols if close else j), ((x + i * w) / WIDTH, 1 - (y + j * h) / HEIGHT)

        for i in range(rows - 1):
            for j in range(cols if close else cols - 1):
                quad = [corner(i, j), corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j)]
                if np.allclose(points[i + 1, 0], points[i + 1, -1]):
                    quad.pop()
                self.faces.append([a for a, _ in quad])
                self.uvs.append([b for _, b in quad])

    def skin(self, outline, sides, rows, tile, size, look, axis=lambda y: (0, 0), light=1.0, bulge=lambda a, y: 1):
        """A closed skin round an axis. outline lists (height, radius), foot
        first. rows are the mesh's heights along it, from 0 to 1. look(angle,
        point, height, 0 to 1 along the outline) returns cut, fine and color.
        bulge(angle, height) makes the outline uneven."""
        ys, rs = np.array(outline, float).T
        along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(rs)))])
        along /= along[-1]

        def surface(a, t):
            y, r = np.interp(t, along, ys), np.interp(t, along, rs)
            e = 0.012
            dy = np.interp(t + e, along, ys) - np.interp(t - e, along, ys)
            dr = np.interp(t + e, along, rs) - np.interp(t - e, along, rs)
            long = np.hypot(dy, dr) + 1e-9
            cx, cz = axis(y)
            # Clockwise on the map, so that the faces look outward.
            out = np.stack([np.cos(a), np.zeros_like(a), -np.sin(a)], -1)
            r = r * bulge(a, y)
            p = np.stack([cx + r * np.cos(a), y, cz - r * np.sin(a)], -1)
            normal = out * (dy / long)[..., None] - np.array([0, 1, 0]) * (dr / long)[..., None]
            cut, fine, color = look(a, p, y, t)
            return p, normal, np.minimum(np.maximum(cut, 0), 0.9 * r), fine, color

        rows = np.asarray(rows, float)
        a, t = np.meshgrid(np.arange(sides) * TAU / sides, rows)
        p, normal, cut, _, _ = surface(a, t)
        self.grid(p - normal * cut[..., None], tile, size, close=True)

        w, h = size[0] * (len(rows) - 1), size[1] * sides
        t, a = np.meshgrid(np.interp((np.arange(w) + 0.5) / size[0], np.arange(len(rows)), rows), (np.arange(h) + 0.5) * TAU / h)
        _, _, cut, fine, color = surface(a, t)
        paint(tile, shade(color, fine - cut, light))

    def object(self, name, at):
        mesh = bpy.data.meshes.new(name)
        turned = [(x, -z, y) for x, y, z in self.points]
        mesh.from_pydata(turned, [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [c for face in self.uvs for uv in face for c in uv])
        mesh.materials.append(bpy.data.materials["flesh"])
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        ob = bpy.data.objects.new(name, mesh)
        ob.location = (at[0], -at[2], at[1])
        bpy.context.scene.collection.objects.link(ob)
        return ob


# -------------------------------------------------------------------- gate

# Height, then the radius every 15 degrees from the head's long axis to its short
# one. The four quarters are alike. These are the bounds that craft fly round.
HEAD = [
    (-0.6, 21.9, 21.9, 21.9, 21.9, 21.7, 21.9, 21.9), (0.3, 22.8, 23.1, 23.2, 21.9, 21.6, 21.8, 21.8), (1, 22.1, 22.2, 21.7, 21.2, 21.1, 20.9, 21.4),
    (2, 21.4, 21.4, 20.1, 20.2, 20.7, 20.2, 21.2), (3.5, 19.2, 19.6, 18.2, 19.9, 19.9, 19.4, 19.7), (5, 16.8, 17.2, 16.6, 19.1, 19, 18.4, 18.3),
    (7, 13.3, 14.9, 14.6, 14.8, 14.3, 14, 14.6), (9, 11.2, 12.6, 12.5, 12.6, 12.1, 12.2, 12.3), (11, 10.7, 10.8, 11.6, 11.4, 11.1, 11.1, 11.3),
    (13, 11.3, 10.9, 11.4, 11, 10.9, 11, 11), (15, 12.2, 11.4, 11.2, 11.2, 11.6, 11.3, 11.4), (17, 13.4, 12.6, 12.4, 12.7, 12.8, 13, 13.1),
    (19, 15, 14.4, 14.4, 14.7, 15.1, 15.2, 15.4), (21, 16.7, 16.6, 16.6, 16.9, 17.2, 17, 18.2), (23, 18.8, 18.7, 18.8, 19.3, 18.7, 18.7, 20.8),
    (25, 21.4, 21.2, 21.3, 21.8, 20.6, 21.4, 23.7), (27, 23.8, 23.6, 23.6, 23, 22.8, 24.1, 25.1), (29, 25.9, 25.6, 25.7, 24.7, 25.3, 26.1, 25.7),
    (31, 27.4, 26.9, 27.3, 27.1, 27.6, 26.9, 27.2), (33, 28.4, 28, 28.3, 29.2, 29.2, 28.1, 27.8), (35, 28.9, 28.5, 28.5, 29.8, 29.6, 28.6, 28.2),
    (37, 29, 28.7, 28.6, 29.7, 29.9, 29, 28.4), (39, 28.8, 28.5, 28.6, 28.9, 29.6, 28.8, 28.3), (42, 28.1, 27.8, 27.9, 27.8, 28.8, 28.6, 27.9),
    (45, 28.3, 28.4, 28, 28.1, 28.4, 28.1, 27.8), (48, 28.3, 28.5, 28.6, 28.7, 28.7, 28.3, 28.2), (51, 27.8, 27.6, 27.9, 28.1, 28.5, 28.6, 27.7),
    (54, 27.1, 26.4, 26.6, 27.1, 27.7, 28.1, 26.9), (57, 26.2, 25.5, 25.6, 26.1, 26.5, 27.3, 26.7), (60, 25.4, 24.7, 24.7, 25.1, 25.3, 26.1, 26.3),
    (63, 24.4, 23.8, 23.8, 23.9, 24.1, 24.7, 25.2), (66, 22.4, 22.6, 22.5, 22.6, 22.8, 23.3, 23.8), (69, 19.7, 21, 20.8, 20.9, 21.4, 21.4, 21.8),
    (72, 17.7, 19.9, 18.6, 18.9, 19.1, 18.3, 18.3), (75, 16.5, 17.9, 15.5, 15.7, 16.1, 16.3, 16.6), (77, 15.1, 16, 13.3, 13.4, 14.2, 14.4, 15.1),
    (79, 12.9, 13.2, 10.8, 10.7, 11.1, 12.2, 12.6), (80.5, 8.5, 11, 9.2, 9, 9.1, 9.3, 9.9), (82, 5.7, 8.3, 7.1, 6.9, 7, 6.9, 6.9),
    (82.7, 4.9, 5.9, 5.8, 5.8, 5.8, 5.8, 5.7), (83, 0, 0, 0, 0, 0, 0, 0)
]
# Height, middle (x, z) and radius of each finger, foot first. The second is an
# open tube. The spire, third, and the tube and the last finger stand where the
# sprite shows their feet on the head.
FINGERS = [
    [(57.1, -5.6, 19.8, 3.0), (60.5, -6.1, 21.8, 4.3), (64, -6.6, 23.6, 4.15), (67.5, -6.9, 24.7, 3.6), (70.9, -7.1, 25.3, 3.2), (77.9, -7, 25.1, 2.5), (81.3, -7, 25.1, 2.1)],
    [(75.5, -3.5, -11.5, 4.2), (80, -3.5, -11.5, 4.1), (86, -3.4, -11.6, 3.7), (91.4, -3.2, -11.8, 3.4)],
    [(79, 0.3, 4.6, 3.5), (83, 0.3, 4.6, 3.5), (89, 0.3, 4.5, 3.3), (97, 0.1, 4.2, 2.7), (107, 0, 4, 2.2), (120, 0, 4, 2.05)],
    [(64.8, 16.1, -3.6, 2.9), (68.9, 17.9, -4.1, 2.4), (73.1, 19.5, -4.5, 1.95), (75.2, 19.7, -4.5, 1.7), (79.3, 19.5, -4.5, 1.2)],
    [(60, 16.6, 2.1, 3.0), (65.6, 18.7, 2.3, 4.7), (68.8, 20, 2.4, 4.4), (72, 21, 2.5, 3.9), (75.1, 21.8, 2.6, 3.55), (81.5, 21.5, 2.6, 2.75), (84.6, 21.5, 2.6, 2.3)],
    [(62, 9.8, 14.6, 3.2), (67, 10.6, 14.9, 3.6), (73.5, 11.2, 14.9, 3.4), (80, 11.5, 14.7, 2.8), (87, 11.8, 14.4, 2.4), (95, 12, 14, 2.15), (102.9, 12.1, 13.8, 1.95)],
]
# Direction in degrees from x towards z, and reach, of the roots.
ROOTS = [(154, 31), (-178, 24), (-157, 23.3), (-135, 28.4), (125, 24.8), (-111, 27.2), (105, 30.2), (-90, 25.7), (81, 30.7), (-58, 24.7), (55, 29.8), (39, 23.6), (-38, 29.1), (-13, 27.2), (11, 29.7)]
FLUTES = 28
# Folds in the hide: the direction they start in, in degrees from x towards z,
# their highest and lowest point, how far they sweep round, and half the width
# between a pair of them. The first four leave a finger; the sprite hides the rest.
FOLDS = [(104, 68, 44, -0.5, 4.6), (58, 78, 46, -0.55, 5.0), (4, 74, 44, -0.6, 5.2), (-28, 72, 52, -0.4, 0),
         (-75, 80, 46, -0.6, 4.4), (-130, 81, 50, -0.5, 0), (170, 80, 45, -0.55, 4.6)]


def moss(p, light, seed=0):
    """Olive hide, from light 0 in the hollows to 1 where it bulges."""
    t = np.clip(light + 0.9 * (noise(p, 9, 40 + seed) - 0.5) + 0.7 * (noise(p, 1.6, 44 + seed, 2) - 0.5), 0, 1)
    c = mix(mix(0x414F1A, 0x7C9236, step(0, 0.5, t)), 0xC6C862, step(0.5, 1, t))
    rust = step(0.6, 0.75, noise(p, 5, 50 + seed))
    return mix(c, 0x74783A, 0.35 * rust)


def head(a, p, y, t):
    belt = step(27.5, 31, y) * (1 - step(43, 48, y + 5 * (noise(p, 14, 3, 1) - 0.5)))
    dome = step(43, 50, y)
    stem = step(1, 9, y) * (1 - step(24, 30, y))
    foot = 1 - step(4, 11, y)

    # Folds run up the neck, spread over the foot and die away under the head.
    wave = 0.5 + 0.5 * np.cos(a * FLUTES + 1.7 * (noise(p * (1, 0.25, 1), 9, 5, 2) - 0.5) * 4)
    folds = (1.25 * stem + 0.5 * foot) * wave**1.6

    # Tall holes between strands. They open wide in the middle of the belt.
    q = np.stack([p[..., 0], p[..., 1] * 0.62, p[..., 2]], -1) + 2.4 * (np.stack([noise(p, 5, 60 + k, 2) for k in range(3)], -1) - 0.5)
    edge, kind = cells(q / 5.6, 7)
    hole = step(0.07, 0.27, edge) * belt * (kind > 0.1)
    lumps = noise(p, 11, 9, 2)
    # Long folds sweep down and round from the fingers, two from most of them.
    way, girth = np.arctan2(p[..., 2] - 1, p[..., 0] + 1), np.hypot(p[..., 0] + 1, p[..., 2] - 1)
    sway = 3.2 * (noise(p, 13, 21, 2) - 0.5)
    crease = 0
    for start, top, low, sweep, width in FOLDS:
        down = np.clip(top - y, 0, None)
        off = np.mod(way - math.radians(start) - sweep * down / 30 + math.pi, TAU) - math.pi
        for side in (-1, 1) if width else (0,):
            away = np.abs(off * girth - side * (width + 0.12 * down) + sway)
            crease = np.maximum(crease, step(2.9, 0, away) * step(top + 5, top, y) * step(low, low + 9, y))
    crease = crease * dome

    # The hide swells where a finger grows out of it.
    swell = 0
    for finger in FINGERS:
        d = np.min([np.hypot(np.hypot(p[..., 0] - x, p[..., 2] - z), 0.7 * (p[..., 1] - h)) - r for h, x, z, r in finger[:4]], axis=0)
        swell = np.maximum(swell, 1 - step(0.5, 6, d))
    cut = folds + 2.4 * hole + (1 - 0.7 * swell) * dome * (0.5 * step(0.45, 0.75, lumps) + 1.6 * crease) + 0.25 * belt * noise(p, 4, 12, 2)

    tufts = noise(p, 2.4, 30, 4)
    fine = 1.5 * (tufts - 0.5) * (1 - 0.6 * hole)
    light = 0.62 + 0.16 * dome + 0.18 * swell + 0.5 * (tufts - 0.5) - 0.28 * np.clip(folds, 0, 1) - 0.5 * crease - 0.16 * step(30, 22, y) * step(16, 22, y)
    color = moss(p, light)
    color = mix(color, mix(0x2C160C, 0x5C3018, noise(p, 2.2, 36, 2)), 0.95 * hole)
    color = mix(color, 0xC6CC58, 0.55 * belt * (1 - step(0.02, 0.1, edge)))
    return cut, fine, mix(color, 0x2E3410, 0.55 * np.clip(folds, 0, 1) ** 2)


def finger(keys, tile, count, seed):
    hs, xs, zs, rs = np.array(keys, float).T
    top, end = hs[-1], rs[-1]
    ys = np.concatenate([np.linspace(hs[0], top - end, 40), top - end + end * np.sin(np.linspace(0.1, math.pi / 2, 9))])
    r = np.interp(ys, hs, rs) * np.sqrt(np.clip(1 - np.clip((ys - top + end) / end, 0, 1) ** 2, 0, 1))
    r[-1] = 0

    def look(a, p, y, t):
        radius = np.interp(y, hs, rs)
        rings = 0.5 + 0.5 * np.cos(y * 1.9 + 3 * noise(p, 5, seed, 2))
        knots = noise(p * (1, 0.8, 1), 6.5, seed + 1, 2)
        cut = radius * 0.2 * step(0.42, 0.72, knots) * step(1, 0.93, t)
        fine = 1.1 * (noise(p, 1.6, seed + 2, 3) - 0.5) - 0.1 * rings
        color = moss(p, 0.74 - 0.35 * step(0.4, 0.75, knots) - 0.08 * rings, seed)
        # The sprite's fingers end in a small, raw pore.
        return cut, fine, mix(color, 0x9A5A4A, 0.75 * step(0.975, 0.995, t))

    rows = np.concatenate([np.linspace(0, 0.93, count - 3), [0.96, 0.985, 1]])
    GATE.skin(list(zip(ys, r)), 12, rows, tile, (7, 4), look, lambda y: (np.interp(y, hs, xs), np.interp(y, hs, zs)), 1.1)


def tube(keys, tile, count, seed):
    """A finger that ends in a raw, open mouth. A floor closes it a short way down."""
    hs, xs, zs, rs = np.array(keys, float).T
    top, end = hs[-1], rs[-1]
    deep = 2.6
    outline = list(zip(hs[:-1], rs[:-1])) + [(top - 0.7, end), (top, end - 0.35), (top - 0.1, end - 0.8), (top - deep, end - 1.2), (top - deep - 0.2, 0)]
    ys, r = np.array(outline).T
    along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(r)))])
    along /= along[-1]
    lip = along[-4]

    def look(a, p, y, t):
        knots = noise(p * (1, 0.8, 1), 6.5, seed + 1, 2)
        raw = step(lip - 0.09, lip - 0.03, t + 0.05 * (noise(p, 1.8, seed + 3, 2) - 0.5))
        cut = np.interp(y, hs, rs) * 0.16 * step(0.42, 0.72, knots) * (1 - raw)
        fine = 1.1 * (noise(p, 1.6, seed + 2, 3) - 0.5)
        hide = moss(p, 0.74 - 0.35 * step(0.4, 0.75, knots), seed)
        flesh = mix(mix(0xC8685C, 0xE09A8E, noise(p, 1.6, seed + 4, 2)), 0x8A3A78, step(lip + 0.02, lip + 0.14, t))
        return cut, fine, mix(hide, flesh, raw)

    rows = np.concatenate([np.linspace(0, along[-5], count - 6), along[-4:-1], [0.5 * (along[-2] + 1), 1]])
    rows = np.sort(np.append(rows, 0.5 * (along[-3] + along[-2])))
    GATE.foot = range(len(GATE.points), len(GATE.points) + 12)
    GATE.skin(outline, 12, rows, tile, (7, 4), look, lambda y: (np.interp(y, hs, xs), np.interp(y, hs, zs)), 1.1)


def root(angle, reach, tile, seed):
    """A tapering root that lies on the ground and runs up into the neck."""
    sides, s = 10, np.linspace(0, 1, 11)
    way = np.radians(angle - np.interp(s, (0, 0.5, 0.8, 1), (6, 5, 2.5, 0)))[:, None]
    r = 9.5 + (reach - 9.5) * s
    high = np.interp(s, (0, 0.32, 0.55, 0.78, 0.93, 1), (10.4, 7.0, 5.0, 3.4, 1.8, 0.7))
    wide = np.interp(s, (0, 0.32, 0.55, 0.78, 0.93, 1), (3.9, 3.4, 3.0, 2.2, 1.2, 0.3))
    rnd = lattice(np.stack([np.arange(11), np.full(11, seed), np.zeros(11)], -1), 5)
    knot = 0.91 + 0.09 * rnd
    a = np.linspace(0, TAU, sides, endpoint=False)
    # Seen from its tip, a root's skin runs round clockwise.
    across = np.sin(a) * (wide * knot)[:, None]
    y = np.maximum(high[:, None] * (0.45 + 0.52 * np.cos(a) * knot[:, None]), -0.45)
    c, n = np.cos(way), np.sin(way)
    p = np.stack([r[:, None] * c - across * n, y, r[:, None] * n + across * c], -1)
    GATE.grid(p, tile, (12, 12), close=True)


def root_paint(tile, seed):
    s, a = np.meshgrid((np.arange(120) + 0.5) / 120, (np.arange(120) + 0.5) * TAU / 120)
    p = np.stack([3.5 * np.cos(a), 24 * s + 40 * seed, 3.5 * np.sin(a)], -1)
    grain = noise(p * (1, 0.3, 1), 2.2, 70 + seed, 3)
    up = 0.5 + 0.5 * np.cos(a)
    color = moss(p, 0.34 + 0.5 * up - 0.5 * step(0.5, 0.75, grain), seed)
    color = mix(color, 0x5C4A2C, 0.7 * step(0.8, 1, s))
    paint(tile, shade(color * (0.5 + 0.5 * step(0, 0.55, up))[..., None], -grain, 1.6))


def skirt(tile):
    """A low, ragged web of moss round the foot, as wide as in the sprite. It
    stays inside the original's own plate on the ground, 1.6 high, and below any craft."""
    sides, rings = 40, 4

    def reach(a):
        # The sprite's web has three long points; the one at the back is inferred.
        way = np.degrees(-a)
        point = sum(g * np.exp(-(((way - at + 180) % 360 - 180) / 11) ** 2) for at, g in ((-45, 11), (65, 9), (135, 11), (-135, 8)))
        q = np.stack([np.cos(a), np.zeros_like(a), np.sin(a)], -1)
        x, z = np.cos(a), -np.sin(a)
        plate = np.minimum(np.where(x > 0, 30, 34) / np.maximum(np.abs(x), 1e-6), np.where(z > 0, 34, 30) / np.maximum(np.abs(z), 1e-6))
        return np.minimum(24.5 + point + 7 * noise(q * 9, 2.2, 160, 2), plate * 0.98)

    a, t = np.meshgrid(np.arange(sides) * TAU / sides, np.linspace(1, 0, rings + 1))
    r = 18 + (reach(a) - 18) * t
    p = np.stack([r * np.cos(a), 0 * r, -r * np.sin(a)], -1)
    p[..., 1] = np.interp(t, (0, 0.5, 0.8, 1), (1.0, 0.7, 0.35, -0.2)) * (0.75 + 0.5 * noise(p, 7, 162, 1))
    GATE.grid(p, tile, (8, 12), close=True)

    t, a = np.meshgrid(1 - (np.arange(8 * rings) + 0.5) / (8 * rings), (np.arange(12 * sides) + 0.5) * TAU / (12 * sides))
    r = 18 + (reach(a) - 18) * t
    p = np.stack([r * np.cos(a), 0 * r, -r * np.sin(a)], -1)
    web, _ = cells(p / 3.4 + 0.7 * noise(p, 4, 164, 2)[..., None], 166)
    grain = noise(p, 2.2, 168, 3)
    green = step(0.25, 0.6, 1.0 - 0.95 * t + 0.35 * step(0.3, 0.05, web) + 0.9 * (grain - 0.5))
    ground = mix(0x3E403E, 0x5E5848, step(0.35, 0.65, grain))
    paint(tile, shade(mix(ground, moss(p, 0.42 + 0.9 * (grain - 0.5) - 0.25 * step(0.1, 0.4, web), 9), green), grain, 1.2))


GATE = Shape()


def gate():
    def spread(low, high, n):
        return list(np.linspace(low, high, n, endpoint=False))

    table = np.array(HEAD, float)
    ys, rs = table[:, 0], table[:, 1:].mean(1)

    def bulge(a, y):
        off = np.abs((-np.degrees(a) - 39.5 + 90) % 180 - 90) / 15
        side = np.minimum(off.astype(int), 5)
        radii = np.stack([np.interp(y.ravel(), ys, table[:, 1 + k]) for k in range(7)], -1)
        pick = np.arange(side.size)
        near, far = radii[pick, side.ravel()], radii[pick, side.ravel() + 1]
        return (near + (far - near) * (off - side).ravel()).reshape(y.shape) / np.maximum(np.interp(y, ys, rs), 1e-6)

    along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(rs)))])
    at = lambda y: float(np.interp(y, ys, along) / along[-1])
    # Close rows where the holes are, wide ones up the neck.
    rows = [0.0] + spread(at(0.2), at(9), 7) + spread(at(9), at(27), 12) + spread(at(27), at(48), 21) + spread(at(48), at(83), 29) + [1.0]
    GATE.skin(list(zip(ys, rs)), 128, rows, (0, 0), (7, 4), head, lambda y: (-1, 1), 0.55, bulge)
    finger(FINGERS[2], (530, 390), 32, 80)
    finger(FINGERS[5], (760, 390), 16, 125)
    for k, i in enumerate((0, 1, 3, 4)):
        (tube if i == 1 else finger)(FINGERS[i], (530 + 110 * k, 458), 16, 90 + 7 * i)
    tiles = [(850, 124 * k) for k in range(3)]
    for k, tile in enumerate(tiles):
        root_paint(tile, k)
    for k, (angle, reach) in enumerate(ROOTS):
        root(angle, reach, tiles[k % 3], k)
    skirt((980, 26))


# --------------------------------------------------------------- mushrooms


def stalk(foot, lift, plain=False):
    """The skin of a stem. lift is its height in the whole mushroom, so that
    grain and paint run on from one piece to the next. A plain one loses its
    ribs at the top, where a cap sits on it."""

    def look(a, p, y, t):
        q = p + (0, lift, 0)
        grain = noise(q * (1, 0.16, 1), 2.6, 100, 3)
        fibre = 0.5 + 0.5 * np.cos(a * 12 + 5 * (noise(q * (1, 0.3, 1), 7, 104, 2) - 0.5))
        spread = step(4.5, 0, y) * foot
        cut = (0.45 + 0.4 * step(0.35, 0.7, grain)) * fibre * (step(LEVEL, LEVEL - 2.5, y) if plain else 1) + 0.6 * spread * (0.5 + 0.5 * np.cos(a * 6 + 1))
        dark = np.clip(0.6 * fibre + 0.9 * step(0.42, 0.68, grain), 0, 1)
        color = mix(mix(0xE2CDAA, 0xB4BAB4, step(0.42, 0.66, noise(q * (1, 0.4, 1), 6, 108, 3))), 0x645B50, 0.8 * dark)
        return cut, 0.6 * (noise(q, 1.0, 110, 2) - 0.5) - 0.5 * grain, mix(color, 0xD2D6CC, 0.45 * spread)

    return look


def lobes(turn, rate, plain=()):
    """Three broad lobes that wind round with height. At the heights in plain,
    where pieces meet, the outline is a true circle."""

    def bulge(a, y):
        k = np.min([step(0, 2.2, np.abs(y - h)) for h in plain], axis=0)
        return 0.957 + k * (0.038 + 0.041 * np.cos(3 * (-a - np.radians(turn + rate * y))))

    return bulge


def cap_skin(a, p, y, t):
    # The neck continues the stem below it.
    _, grain, pale = stalk(0, 2 * LEVEL)(a, p, y, t)
    neck, bare = step(1.6, 0, y), step(7, 1, y)
    p, y = p - (0, LIFT, 0), y - LIFT
    over = step(6.0, 7.6, y)
    edge, _ = cells(p / 7.5 + 0.5 * noise(p, 5, 120, 2)[..., None], 121)
    lumps = step(0.32, 0.0, edge)
    ribs = 0.5 + 0.5 * np.cos(a * 16 + 3 * noise(p, 6, 124, 2))
    rough = noise(p, 3.0, 126, 3)
    rim = 1 - 0.85 * step(9.5, 7.2, y) * step(5.6, 6.4, y)
    cut = rim * over * (0.6 * lumps + 0.35 * step(0.45, 0.75, rough)) + (1 - over) * (1 - neck) * 0.5 * ribs + 0.6 * step(0.8, 0, np.abs(y - 5.4))
    fine = 1.6 * (noise(p, 1.8, 132, 4) - 0.5)
    tone = np.clip(0.5 + 1.5 * (noise(p, 4.5, 134, 4) - 0.5) - 0.3 * lumps, 0, 1)
    color = mix(mix(0x34332F, 0x626055, step(0.1, 0.5, tone)), 0x928672, step(0.55, 0.95, tone))
    color = mix(color, 0x969A96, 0.6 * step(0.54, 0.72, noise(p, 6, 138, 5)) * step(6.5, 9, y))
    under = mix(0x5E564C, 0x2E2B2A, 0.4 * ribs + 0.6 * step(0.35, 0.65, rough))
    color = mix(mix(under, pale, bare), color, over)
    return cut * (1 - neck), fine * (1 - neck) + grain * neck, color


def mushrooms():
    even = lambda n: np.linspace(0, 1, n)
    base, high, low, cap = Shape(), Shape(), Shape(), Shape()
    shaft = [(0, 6.78), (3.3, 6.88), (8.2, 6.78), (LEVEL, 7.35)]
    stem = lobes(16, 4.36, (0, LEVEL))
    high.skin(shaft, 24, even(11), (646, 0), (7, 12), stalk(0, LEVEL, True), light=0.9, bulge=stem)
    low.skin([(0, 9.95), (1.0, 9.0), (2, 8.05), (3.3, 6.88), (8.2, 6.78), (LEVEL, 7.35)], 24, even(11), (720, 0), (7, 12), stalk(1, LEVEL, True), light=0.9, bulge=lobes(16, 4.36, (LEVEL,)))
    base.skin([(0.1, 9.9), (1.1, 9.9), (2, 8.9), (3.3, 7.4), (6.5, 6.67), (LEVEL, 6.78)], 24, [0, 0.07, 0.16, 0.27, 0.45, 0.63, 0.82, 1], (794, 0), (7, 12), stalk(1, 0), light=0.9, bulge=lobes(24, 6.2, (LEVEL,)))
    # Pale threads spread from the foot, as in the sprite.
    tile = (976, 0)
    s, a = np.meshgrid((np.arange(40) + 0.5) / 40, (np.arange(24) + 0.5) / 12 - 1)
    p = np.stack([3 * a, 9 * s, 0 * s], -1)
    grain = noise(p * (1, 0.25, 1), 1.0, 140, 3)
    paint(tile, mix(mix(0xD8DCD2, 0xE0CAA8, step(0.45, 0.6, noise(p, 3, 144, 2))), 0x5C5C58, np.clip(0.55 * np.abs(a) ** 2 + 0.6 * step(0.5, 0.75, grain), 0, 1)))
    for k in range(14):
        way = (k + 0.35 * math.sin(5 * k)) * TAU / 14
        reach = 13.0 + 0.6 * math.sin(3.7 * k)
        s = np.linspace(0, 1, 5)
        r = 7.6 + (reach - 7.6) * s
        crest = np.interp(r, (7.6, 9.4, 13.2), (1.2, 1.0, 0.24))
        wide = np.interp(s, (0, 0.5, 1), (1.5, 1.0, 0.12))
        bend = way + 0.12 * math.sin(2.3 * k) * s**2
        c, n = np.cos(bend), np.sin(bend)
        rows = [np.stack([r * c - e * wide * n, crest if e == 0 else 0 * r, r * n + e * wide * c], -1) for e in (1, 0, -1)]
        base.grid(np.stack(rows, 1), tile, (10, 12))
    outline = [(0, 7.35), (0.5, 7.36), (1.2, 8.2), (2.9, 10.0), (6.5, 13.0), (10, 15.1), (12.5, 16.1)]
    outline += [(y + LIFT, r) for y, r in ((7.2, 16.5), (8.8, 16.0), (10.15, 14.8), (11.85, 12.3), (12.7, 9.7), (13.5, 7.0), (13.85, 3), (14.1, 0))]
    ys, rs = np.array(outline).T
    along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(rs)))])
    rows = np.concatenate([np.interp((0, 0.5, 1.7, 3.6, 5.4, 7.6, 9.8, 11.7, 12.8), ys, along) / along[-1], np.linspace(np.interp(13.7, ys, along) / along[-1], 1, 8)])
    cap.skin(outline, 32, rows, (530, 0), (7, 12), cap_skin, light=0.8, bulge=lobes(27 - 6.6 * LIFT, 6.6, (0,)))
    # The names say which map tile a stem stands for, and whether tile 47 is below it.
    return [low.object("stem/48/false", (10, 0, 10)), base.object("stem/47/false", (43, 0, 15)),
            cap.object("cap", (83, 0, 17)), high.object("stem/48/true", (116, 0, 8))]


# ------------------------------------------------------------------ export


def soften(objects, distance, amount):
    """Darken the paint where the finished shapes shut out the sky."""
    material = bpy.data.materials["flesh"]
    tree = material.node_tree
    tree.nodes.clear()
    image = bpy.data.images.new("shade", WIDTH, HEIGHT)
    image.generated_color = (1, 1, 1, 1)
    image.colorspace_settings.name = "Non-Color"
    out, glow = tree.nodes.new("ShaderNodeOutputMaterial"), tree.nodes.new("ShaderNodeEmission")
    sky, target = tree.nodes.new("ShaderNodeAmbientOcclusion"), tree.nodes.new("ShaderNodeTexImage")
    sky.samples, sky.inputs["Distance"].default_value, target.image = 16, distance, image
    tree.links.new(sky.outputs["AO"], glow.inputs["Color"])
    tree.links.new(glow.outputs[0], out.inputs["Surface"])
    tree.nodes.active = target
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.device, scene.cycles.samples, scene.cycles.seed = "CYCLES", "CPU", 16, 1
    for ob in scene.objects:
        ob.select_set(ob in objects)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.bake(type="EMIT", margin=2, use_clear=False)
    got = np.array(image.pixels[:], float).reshape(HEIGHT, WIDTH, 4)[::-1, :, :1]
    # The roots share their paint and the web lies flat, so they keep the shade they were given.
    got[:372, 850:] = got[:, 976:] = 1
    sheet[:] = sheet * (1 - amount * (1 - blur(got[..., 0], 1, False)[..., None]))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world = bpy.data.worlds.new("world")
    material = bpy.data.materials.new("flesh")
    material.use_nodes = True
    gate()
    objects = [GATE.object("gate", (357, 0, 198))] + mushrooms()
    soften(objects, 9, 0.75)
    # The head falls away behind the tube, so its open foot goes further down to
    # end inside the hide. Doing it here leaves the paint of the head as it was.
    for i in GATE.foot:
        objects[0].data.vertices[i].co.z -= 2.5

    paint_ = bpy.data.images.new("paint", WIDTH, HEIGHT, alpha=False)
    pixels = np.ones((HEIGHT, WIDTH, 4), np.float32)
    pixels[..., :3] = np.round(np.clip(sheet, 0, 255))[::-1] / 255
    paint_.pixels.foreach_set(pixels.ravel())
    paint_.pack()
    tree = material.node_tree
    tree.nodes.clear()
    out, look, picture = (tree.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "BsdfPrincipled", "TexImage"))
    picture.image, picture.interpolation, picture.extension = paint_, "Closest", "EXTEND"
    look.inputs["Roughness"].default_value = 0.55
    tree.links.new(picture.outputs[0], look.inputs["Base Color"])
    tree.links.new(look.outputs[0], out.inputs["Surface"])
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_normals=False,
                              export_image_format="AUTO", export_animations=False, export_apply=False)
    for ob in objects:
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
    print(OUT.name, OUT.stat().st_size, "bytes")


main()
