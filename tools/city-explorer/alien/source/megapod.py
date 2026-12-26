"""The Megapod Chamber: a veined, four-legged body.

    blender --background --factory-startup --python-exit-code 1 --python alien/source/megapod.py

writes alien/models/megapod.glb. The body, three legs and the veins of the front
follow the original picture. That picture hides the fourth leg, the back and the
underside, so those are inferred. Points are (x, y, z): x and y in map units from
the model's origin, z up. All axes are equal here, so a map height is z * RISE.

The bake stores the paint under each distinct rectangle of texture once, with a
border. So every quad covers one CELL by CELL square of whole texels, and the
lower legs, toes and veins repeat a few squares instead of adding more."""

import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "models/source"))
sys.dont_write_bytecode = True
import bpy  # noqa: E402

import kit  # noqa: E402
from flesh_parts import Flesh, sweep  # noqa: E402

RISE = math.sqrt(1.5)
SIZE = 1024
CELL = 12
SIDES = 26  # Quads along each edge of the body's six patches.
ROUND = 16  # Quads around a leg.
ROOT = 5  # Rings of each leg with paint of their own, where it leaves the body.
AT = (355, -79, 0)  # Only keeps the models apart in Blender.
CENTER = np.array((-2.3, -2.4))  # Blender's y runs away from the viewer.
# The body and thighs keep the outline of the model that came before, because craft
# stop at every face. Ridges reach that outline and detail is cut into it. The
# shins, ankles and toes are as slim as in the original picture.
# The body as (radius, height), from under the belly to the crown:
OUTLINE = [(0, 29.3), (4, 30.4), (8.5, 33.4), (15, 36.4), (23.3, 39.4), (30.7, 42.3), (39.9, 45.3), (46.2, 48.2), (48.6, 51), (48, 54), (46.5, 57), (45.7, 60),
           (44.7, 63), (43.9, 66), (42.8, 69), (40.8, 72), (38, 75), (34.9, 77.8), (31.9, 80.8), (28.7, 83.8), (25.3, 86.7), (21.6, 89.7), (16.7, 92.6), (8.6, 95.5), (0, 97.3)]
# Legs from the hip to the ankle: (x, y, z, radius).
LEGS = [
    [(-9, 34.5, 62.4, 10.6), (-13.8, 41.2, 58.6, 9.5), (-20.6, 50.5, 52.3, 8.6), (-25.9, 57.3, 45.3, 7.4), (-28.2, 59.2, 37.3, 6.3), (-28.9, 59.6, 27.3, 4.9), (-31, 58.8, 18.7, 4.0), (-32.3, 58, 11.1, 3.6), (-32.4, 58, 5.6, 3.6)],
    [(19.1, 29.6, 55.9, 10.6), (22, 33.2, 52.1, 9.7), (26, 38, 46.5, 8.8), (28.8, 41.3, 40.3, 7.3), (29.4, 41.7, 33.2, 6.0), (28, 41, 24.3, 4.6), (27.6, 38.8, 16.6, 3.9), (28.2, 37.6, 10.2, 3.6), (28, 37.4, 5.6, 3.6)],
    [(34.1, 5.6, 52.7, 10.6), (40.7, 5, 49.1, 9.5), (49.8, 4.2, 43.8, 8.6), (56.4, 3.4, 37.9, 7.3), (58.3, 2.7, 31.3, 6.0), (56.7, 1.8, 22.9, 4.6), (57.3, 0.4, 15.7, 3.9), (57.6, 0.2, 9.7, 3.6), (57.5, 0.2, 5.5, 3.6)],
    [(-19.5, -19.5, 47.4, 10.6), (-16.4, -28.7, 44.1, 9.4), (-12, -41.4, 39.4, 8.3), (-8, -51.4, 34.1, 6.8), (-5.1, -55.6, 28.1, 5.6), (-3.1, -57.7, 20.4, 4.4), (0.7, -59.9, 14.5, 3.9), (4.1, -61.5, 9.2, 3.6), (5.6, -62.6, 5.4, 3.6)],
]
# Each toe runs from inside the ankle to its tip on the ground.
TOES = [
    [((-31.7, 59), (-48, 59.2)), ((-32.4, 57.8), (-40.3, 72.1)), ((-33.7, 57.9), (-25.3, 71.9))],
    [((28.5, 36.8), (22, 51.7)), ((27.2, 36.9), (36.9, 50.1)), ((26.7, 38.2), (42.9, 36.3))],
    [((57.3, 1.2), (65.5, -13)), ((57.3, -1.2), (65.5, 13)), ((56.7, 0), (73, 0))],
    [((7.1, -63.2), (-6.3, -72.6)), ((5.9, -62.7), (7.4, -78.9)), ((4.8, -63.5), (19.7, -70.2))],
]
# Veins the original shows, as pixels of its picture from the model's origin,
# and the thickness of each.
SEEN = [
    (1.2, [(-16, -94), (-21, -92.5), (-25, -90), (-27, -85), (-30, -79)]),
    (0.8, [(-20, -93), (-14, -97), (-11, -99)]),
    (1.35, [(-47, -79), (-46, -74), (-46, -71), (-51, -69), (-52, -66), (-53, -59), (-53, -54), (-55, -50), (-58, -42)]),
    (1.0, [(-46, -71), (-42, -72), (-35, -73)]),
    (0.95, [(-53, -59), (-48, -59), (-42, -58), (-37, -62)]),
    (0.95, [(-53, -54), (-49, -50), (-44, -48), (-40, -47)]),
    (1.1, [(-40, -45), (-36, -39), (-32, -36), (-25, -34), (-18, -34), (-13, -37), (-14, -42)]),
    (1.0, [(-18, -34), (-10, -33), (-4, -33), (2, -31), (8, -29), (13, -27), (18, -25)]),
    (1.25, [(18, -25), (22, -28), (24, -31), (26, -34), (30, -36), (36, -36), (42, -36), (46, -38), (48, -42), (47, -47), (47, -52), (45, -56), (43, -61)]),
    (0.85, [(45, -56), (51, -60), (54, -66)]),
    (0.85, [(26, -34), (30, -40), (32, -43)]),
    (0.8, [(29, -103), (31, -100), (34, -95), (37, -93)]),
    (0.9, [(42, -36), (44, -32), (39, -29), (36, -25)]),
    (0.8, [(-81, -56), (-76, -55), (-70, -56), (-66, -61)]),
]


def blend(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def chance(cell, salt):
    """Repeatable noise from whole numbers, 0 to 1."""
    h = np.full(cell.shape[:-1], salt * 7919 + 17, np.uint32)
    for i in range(3):
        h = (h ^ cell[..., i].astype(np.int64).astype(np.uint32)) * np.uint32(0x85EBCA6B)
        h ^= h >> np.uint32(13)
        h = h * np.uint32(0xC2B2AE35)
        h ^= h >> np.uint32(16)
    return h / 4294967296


def noise(p, size, octaves=1, salt=0):
    out, total = 0, 0
    for o in range(octaves):
        q = p / (size / 2**o)
        c = np.floor(q).astype(int)
        f = q - c
        f = f * f * (3 - 2 * f)
        v = 0
        for k in range(8):
            d = np.array((k & 1, k >> 1 & 1, k >> 2))
            v = v + chance(c + d, salt + o) * np.prod(np.where(d, f, 1 - f), -1)
        out, total = out + v / 2**o, total + 1 / 2**o
    return out / total


def cells(p, size, salt=0):
    """Distances to the nearest and second nearest of scattered points."""
    q = p / size
    c = np.floor(q).astype(int)
    a = b = np.full(q.shape[:-1], 9.0)
    for k in range(27):
        g = c + np.array((k % 3, k // 3 % 3, k // 9)) - 1
        s = g + np.stack([chance(g, salt + i) for i in range(3)], -1)
        d = np.sqrt(((q - s) ** 2).sum(-1))
        a, b = np.minimum(a, d), np.minimum(np.maximum(a, d), b)
    return a, b


def brown(p):
    """1 on the brown back, 0 on the pale flank that faces the viewer's left."""
    d = p - np.array((*CENTER, 60))
    d = d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6)
    facing = d @ np.array((-0.52, -0.84, 0.02))
    return blend(0.44, 0.10, facing + 0.66 * (noise(p, 14, 4, 5) - 0.5))


def creases(p, size, salt):
    """Folds of loose hide: 1 along lines that run mostly up the body."""
    bent = p * (1, 1, 0.55) + 0.55 * size * np.stack([noise(p, size * 1.3, 2, salt + 10 * i) for i in range(3)], -1)
    return np.maximum(1 - 9 * np.abs(noise(bent, size, 2, salt + 40) - 0.5), 0)


class Megapod(Flesh):
    def __init__(self):
        super().__init__(4)
        # Signed distance to the outline, on a table that is read back smoothly.
        keyed = [(k, *p) for k, p in enumerate(OUTLINE)]
        line = np.array([kit.curve(keyed, k * (len(OUTLINE) - 1) / 240) for k in range(241)])
        line[:, 0] = np.maximum(line[:, 0], 0)
        self.step = 0.5
        r, z = np.meshgrid(np.arange(0, 90, 0.5), np.arange(-10, 125, 0.5), indexing="ij")
        p = np.stack([r, z], -1)
        far, inside = np.full(r.shape, 1e9), np.zeros(r.shape, bool)
        for a, b in zip(line, line[1:]):
            t = np.clip(((p - a) @ (b - a)) / max(1e-9, (b - a) @ (b - a)), 0, 1)
            far = np.minimum(far, np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1))
            if a[1] != b[1]:
                inside ^= ((a[1] <= z) != (b[1] <= z)) & (r < a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
        self.table = np.where(inside, -far, far)
        c = (*CENTER, 62)
        self.shapes.append(("body", (np.array(c, float), np.array(c, float), 49, 49), "body", 4))

    def outline(self, p):
        r = np.hypot(p[..., 0] - CENTER[0], p[..., 1] - CENTER[1]) / self.step
        z = (p[..., 2] + 10) / self.step
        i, j = np.clip(r.astype(int), 0, self.table.shape[0] - 2), np.clip(z.astype(int), 0, self.table.shape[1] - 2)
        f, g, t = np.clip(r - i, 0, 1), np.clip(z - j, 0, 1), self.table
        return (t[i, j] * (1 - f) + t[i + 1, j] * f) * (1 - g) + (t[i, j + 1] * (1 - f) + t[i + 1, j + 1] * f) * g

    def leg(self, path, radii):
        """One leg as a single shape: blending its parts would swell it."""
        self.shapes.append(("leg", list(zip(path, path[1:], radii, radii[1:])), "leg", 3))

    def _far(self, kind, d, p):
        if kind == "leg":
            return np.min([Flesh._far("limb", part, p) for part in d], 0)
        if kind != "body":
            return Flesh._far(kind, d, p)
        out = np.array(self.outline(p))
        near = np.abs(out) < 7
        q = p[near]
        if len(q):
            # Everything presses in from the outline: folds, creases, and the
            # furrow that sets the pale shoulder apart from the hump of the back.
            d = (q - np.array((*CENTER, 60))) / 49
            furrow = np.exp(-(((d @ np.array((-0.52, -0.84, 0.1)) - 0.30 - 0.12 * np.sin(5 * d[:, 0])) / 0.10) ** 2)) * blend(0.05, 0.4, d[:, 2])
            out[near] += 0.35 * noise(q, 15, 2, 8) + 0.8 * creases(q, 13, 3) + 1.1 * furrow + 0.08
        return out


def turned(p):
    """Map y runs towards the viewer, Blender's away from it."""
    return (p[0], -p[1], *p[2:])


class Sheet:
    """Quads, and the square of texture that each one shows."""

    def __init__(self):
        self.verts, self.faces, self.uvs = [], [], []
        self.colors = np.zeros((SIZE, SIZE, 3))
        self.taken = 0

    def cell(self, colors):
        """Paint the next free square, given as rows of texels."""
        wide = SIZE // CELL - 1
        x, y = 4 + CELL * (self.taken % wide), 4 + CELL * (self.taken // wide)
        if y + CELL > SIZE - 4:
            raise ValueError("The texture is full")
        self.taken += 1
        self.colors[y:y + CELL, x:x + CELL] = colors
        return x, y

    def add(self, points):
        self.verts += [tuple(map(float, p)) for p in points]
        return list(range(len(self.verts) - len(points), len(self.verts)))

    def quad(self, ids, at):
        """Corners in the order of the square's (0, 0), (1, 0), (1, 1), (0, 1)."""
        self.faces.append(ids)
        self.uvs += [((at[0] + CELL * u) / SIZE, (at[1] + CELL * v) / SIZE) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(ids)]


def within(corners):
    """Values at the texels of squares, from their four corners: (n, 4, k) to (n, CELL, CELL, k)."""
    t = (np.arange(CELL) + 0.5) / CELL
    v, u = np.meshgrid(t, t, indexing="ij")
    w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v], -1)
    return np.einsum("vuk,nkc->nvuc", w, corners)


def leave(f, start, along, far):
    """How far each ray runs before it leaves the skin; far if it does not."""
    out = np.full(len(start), float(far))
    open_ = np.ones(len(start), bool)
    for s in np.arange(far * 0.2, far, 0.4):
        hit = open_ & (f.field(start + along * s) > 0)
        out[hit] = s
        open_ &= ~hit
    low, high = np.maximum(out - 0.4, 0), out.copy()
    for _ in range(9):
        mid = (low + high) / 2
        outside = f.field(start + along * mid[:, None]) > 0
        low, high = np.where(outside, low, mid), np.where(outside, mid, high)
    return np.where(open_, far, high)


def shade(f, p, n):
    """Cavities: how much of the room above the skin is taken."""
    taken = sum(np.clip(1 - f.field(p + n * d) / d, 0, 1) for d in (2.5, 7, 16)) / 3
    return 1 - 0.6 * blend(0.12, 0.85, taken)


def color(*v):
    return np.array(v, float)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def grain(p, c):
    """Lift the paint, because the map's dim violet light takes most from the green.
    The scene keeps 16 steps per channel, and a little grain hides the steps."""
    return np.clip(c * (1.42, 1.55, 1.32) + 11 * (chance(np.floor(p * 3.7).astype(int), 81) - 0.5)[..., None], 0, 255)


def pale_skin(p):
    fine, broad = noise(p, 1.9, 3, 21), noise(p, 8, 4, 25)
    c = mix(color(114, 134, 110), color(146, 165, 154), blend(0.40, 0.60, broad))  # green hide with gray patches
    c = c * (0.86 + 0.28 * fine)[..., None]
    c = mix(c, color(74, 82, 62), 0.5 * creases(p, 5.2, 31))
    return mix(c, color(92, 100, 80), 0.4 * creases(p, 2.6, 33))


def hide(p):
    fine, broad = noise(p, 1.7, 3, 22), noise(p, 7, 4, 41)
    c = mix(color(99, 89, 67), color(134, 132, 97), blend(0.38, 0.66, broad))
    c = mix(c, color(126, 140, 114), 0.55 * blend(0.58, 0.70, noise(p, 2.6, 2, 43)))
    c = c * (0.78 + 0.42 * fine)[..., None]
    c = mix(c, color(44, 37, 30), 0.7 * creases(p, 5.2, 31))
    return mix(c, color(56, 48, 38), 0.5 * creases(p, 2.6, 33))


def body_paint(p, light, lines):
    back = brown(p)
    c = mix(pale_skin(p), hide(p), back)
    c = c * (1 - 0.3 * creases(p, 13, 3))[..., None]
    # Each vein lies in a darker groove.
    near = np.full(p.shape[:-1], 9.0)
    for line, r in lines:
        for a, b in zip(line, line[1:]):
            box = np.all((p > np.minimum(a, b) - 4) & (p < np.maximum(a, b) + 4), -1)
            if box.any():
                s = p[box]
                t = np.clip((s - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)
                near[box] = np.minimum(near[box], np.linalg.norm(s - a - t[:, None] * (b - a), axis=1) / r)
    c = mix(c, c * 0.6, blend(4.2, 1.6, near))
    c = mix(c, mix(color(150, 178, 166), color(164, 162, 132), back), blend(1.9, 1.0, near))
    # Fine threads of the same net.
    a, b = cells(p + 5 * np.stack([noise(p, 7, 2, 61 + i) for i in range(3)], -1), 13, 63)
    thread = blend(0.035, 0.012, b - a) * blend(0.45, 0.6, noise(p, 16, 2, 65))
    c = mix(c, mix(color(130, 162, 150), color(142, 142, 112), back), 0.65 * thread)
    return c * light


def leg_paint(q, along):
    """q lies on a straight leg, so that every leg can wear the same skin."""
    turn = np.arctan2(q[..., 1], q[..., 0])
    side = np.cos(turn - 0.55) + 1.5 * (noise(q * (1, 1, 0.5), 7, 3, 51) - 0.5)
    c = mix(pale_skin(q), hide(q), blend(0.35, -0.25, side))
    ridge = np.cos(4 * turn + 5 * along)
    c = c * (0.98 + 0.18 * blend(-0.9, 0.7, ridge))[..., None]
    return mix(c, color(146, 164, 138), 0.35 * blend(0.75, 1, along))


def build():
    f, s = Megapod(), Sheet()
    paths = []
    for leg in LEGS:
        path = np.array([tuple(p) for p in sweep([turned(p[:3]) for p in leg], 22)])
        far = np.cumsum([0, *(math.dist(a[:3], b[:3]) for a, b in zip(leg, leg[1:]))])
        radius = np.interp(np.arange(23) / 22, far / far[-1], [p[3] for p in leg]) * (1 - 0.04 * (np.arange(23) % 3 == 1))
        paths.append((path, radius))
    whole = Megapod()
    for path, radius in paths:
        whole.leg(list(path), list(radius))

    def lay(points, r):
        """Lay a vein on the skin: straight runs with sudden kinks, like lightning."""
        points = np.array(points, float)
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
        t = np.linspace(0, far[-1], max(4, round(far[-1] / 1.9)))
        q = np.stack([np.interp(t, far, points[:, i]) for i in range(3)], -1)
        q[1:-1] += [[dice.uniform(-0.55, 0.55) for _ in range(3)] for _ in q[1:-1]]
        for _ in range(14):
            q = q - whole.normal(q, 0.3) * np.clip(whole.field(q), -2, 2)[:, None] * 0.8
        lines.append((q, r))

    # The original's veins: each pixel is a line of sight that meets the skin.
    lines, dice = [], random.Random(4)
    for r, pixels in SEEN:
        points = []
        for u, v in pixels:
            t = np.arange(140, -60, -0.25)
            ray = np.stack([u / 2 + t, u / 2 - t, (t - v) / RISE], -1)
            hit = np.flatnonzero(whole.field(ray) < 0)
            if len(hit):
                points.append(ray[hit[0]])
        if len(points) < 2:
            raise ValueError(f"The vein {pixels} misses the body")
        lay(points, 0.5 * r)
    # Inferred veins climb the sides that the original hides and fork on the way.

    def climb(turn, z, lean, r, steps):
        points = []
        for k in range(steps):
            a = math.radians(turn)
            wide = float(np.interp(z, [p[1] for p in OUTLINE[4:]], [p[0] for p in OUTLINE[4:]]))
            points.append((CENTER[0] + wide * math.cos(a), CENTER[1] - wide * math.sin(a), z))
            if r > 0.45 and k in (3, 6):
                climb(turn, z, -math.copysign(dice.uniform(6, 10), lean), r * 0.8, 4)
            kink = dice.uniform(-1.1, 1.6)
            turn, z = turn + lean * kink, z + dice.uniform(1.6, 5.4)
        lay(points, r)

    for turn, lean in ((166, -5), (204, 6), (243, -6), (283, 6), (322, -5)):
        climb(turn, 47, lean, dice.uniform(0.54, 0.64), 9)
    # So do two on every leg; the original shows them on the three it shows.
    for n, (path, radius) in enumerate(paths):
        for start, a, end in ((3, 0.9, 19), (6, 2.6, 15)):
            points = []
            for k in range(start, end):
                d = path[k + 1] - path[k - 1]
                side = np.cross(d, (1, 0, 0))
                side /= np.linalg.norm(side)
                up = np.cross(d / np.linalg.norm(d), side)
                a += dice.uniform(-0.38, 0.38)
                points.append(path[k] + (side * math.cos(a) + up * math.sin(a)) * (radius[k] - 0.3))
            lay(points, 0.5)

    # The body: six patches of a rounded cube, cast outwards on to the skin.
    middle = np.array((*CENTER, 58))
    grid = np.tan(np.linspace(-1, 1, SIDES + 1) * math.pi / 4)
    b, a = np.meshgrid(grid, grid, indexing="ij")
    one = np.ones_like(a)
    for way in ((one, a, b), (-one, -a, b), (-a, one, b), (a, -one, b), (a, b, one), (a, -b, -one)):
        d = np.stack(way, -1).reshape(-1, 3)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        p = middle + d * leave(f, np.repeat(middle[None], len(d), 0), d, 90)[:, None]
        # Swell towards the legs, and stay just below the skin that joins them.
        p = p + f.normal(p, 0.3) * np.clip(-whole.field(p) - 0.35, 0, 1.6)[:, None]
        light = shade(whole, p, f.normal(p, 0.3))
        ids = np.array(s.add(p)).reshape(SIDES + 1, -1)
        quads = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], -1).reshape(-1, 4)
        at = within(np.concatenate([p, light[:, None]], 1)[quads - ids[0, 0]])
        paint = grain(at[..., :3], body_paint(at[..., :3], at[..., 3:], lines))
        for q, c in zip(quads.tolist(), paint):
            s.quad(q, s.cell(c))

    # The legs. Rings reach outwards from the bone to the skin they share with the body.
    shared = {}
    turn = np.arange(ROUND + 1) * math.tau / ROUND
    for n, (path, radius) in enumerate(paths):
        side, rows, flat = None, [], []
        for k, p in enumerate(path):
            d = path[min(k + 1, 22)] - path[max(k - 1, 0)]
            d /= np.linalg.norm(d)
            side = np.cross(d, (1, 0, 0)) if side is None else side - d * (side @ d)
            side /= np.linalg.norm(side)
            ring = side * np.cos(turn)[:, None] + np.cross(d, side) * np.sin(turn)[:, None]
            far = leave(whole, np.repeat(p[None], len(ring), 0), ring, radius[k] + 3.5)
            # Sinews twist down to the toes. They only narrow the leg.
            far = far - 0.10 * radius[k] * blend(2, 7, k) * blend(0.1, -1, np.cos(4 * turn + 5 * k / 22))
            rows.append(p + ring * far[:, None])
            flat.append(np.stack([5.4 * np.cos(turn), 5.4 * np.sin(turn), np.full(len(turn), 2.8 * k)], -1))
        rows, flat = np.array(rows), np.array(flat)
        ids = np.array(s.add(rows.reshape(-1, 3))).reshape(23, -1)
        light = np.ones((23, ROUND + 1))
        light[:ROOT + 1] = shade(whole, rows[:ROOT + 1].reshape(-1, 3), whole.normal(rows[:ROOT + 1].reshape(-1, 3), 0.3)).reshape(ROOT + 1, -1)
        light[ROOT] = 0.93
        for k in range(22):
            for i in range(ROUND):
                pick = lambda v: np.stack([v[k, i], v[k, i + 1], v[k + 1, i + 1], v[k + 1, i]])
                key = (k, i) if k >= ROOT else (k, i, n)
                if key not in shared:
                    q = within(pick(flat)[None])[0]
                    along = q[..., 2] / (2.8 * 22)
                    c = leg_paint(q, along)
                    if k < ROOT:
                        p = within(np.concatenate([pick(rows), pick(light)[:, None]], 1)[None])[0]
                        own = body_paint(p[..., :3], np.ones((CELL, CELL, 1)), lines)
                        c = mix(own, c, blend(2.4 * 2.8, ROOT * 2.8, q[..., 2])) * p[..., 3:]
                    else:
                        c = c * 0.93
                    shared[key] = s.cell(grain(q, c))
                s.quad([ids[k, i], ids[k, i + 1], ids[k + 1, i + 1], ids[k + 1, i]], shared[key])
        end = s.add([path[-1] - (0, 0, 2)])[0]
        for i in range(ROUND):
            s.quad([ids[22, i], ids[22, i + 1], end], shared[21, i])

    # Twelve toes with one skin. They spread from the ankle like roots, each
    # with a knuckle and a claw that grows out of the hide.
    stations = [(0, 2.5), (0.18, 2.8), (0.32, 2.25), (0.43, 2.3), (0.53, 1.85), (0.64, 1.75), (0.78, 1.3), (0.9, 0.8), (1.0, 0.15)]
    for toes in TOES:
        for start, tip in toes:
            a, b = np.array(turned((*start, 7.1))), np.array(turned((*tip, 0.5)))
            d = (b - a) / np.linalg.norm(b - a)
            side = np.cross((0, 0, 1), d)
            side /= np.linalg.norm(side)
            up = np.cross(d, side)
            turn = np.arange(9) * math.tau / 8
            rows = np.array([a + (b - a) * t + r * (side * np.cos(turn)[:, None] + up * np.sin(turn)[:, None]) for t, r in stations])
            rows[..., 2] = np.maximum(rows[..., 2], 0)
            ids = np.array(s.add(rows.reshape(-1, 3))).reshape(len(stations), -1)
            for k in range(len(stations) - 1):
                for i in range(8):
                    key = ("toe", k, i)
                    if key not in shared:
                        q = within(np.array([(2 * math.cos(turn[i + x]), 2 * math.sin(turn[i + x]), 17 * stations[k + y][0]) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])[None])[0]
                        top = 0.80 + 0.2 * blend(-1.5, 1.5, q[..., 1])[..., None]
                        c = mix(pale_skin(q), hide(q), 0.8 * blend(0.2, -1.4, q[..., 1] + 3 * (noise(q, 3, 2, 93) - 0.5)))
                        c = mix(c, color(126, 150, 58), 0.7 * blend(6, 11, q[..., 2]) * blend(0.42, 0.62, noise(q, 3.5, 2, 91)))
                        c = mix(c, color(168, 164, 150), blend(12.4, 14.2, q[..., 2] + 2.4 * noise(q * (1, 1, 0.2), 1.2, 2, 95)))
                        shared[key] = s.cell(grain(q, c * top))
                    s.quad([ids[k, i], ids[k, i + 1], ids[k + 1, i + 1], ids[k + 1, i]], shared[key])

    # Veins stand on the skin as low arches of three quads.
    tones = [(color(136, 164, 150), color(172, 190, 182)), (color(136, 134, 104), color(180, 176, 146))]
    vein = {}
    for tone, (dark, bright) in enumerate(tones):
        for i in range(3):
            for v in range(6):
                q = within(np.array([(i, 0, v * 5.0), (i + 1, 0, v * 5.0), (i + 1, 0, v * 5 + 2.0), (i, 0, v * 5 + 2.0)], float)[None])[0]
                lift = np.sin(math.pi * q[..., 0] / 3)
                vein[tone, i, v] = s.cell(grain(q, mix(dark * 0.8, bright, np.clip(lift * 0.9 + 0.16 * (noise(q, 0.9, 2, 97) - 0.5), 0, 1))))
    for line, r in lines:
        n = whole.normal(line, 0.3)
        d = np.gradient(line, axis=0)
        side = np.cross(n, d)
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
        t = np.linspace(0, 1, len(line))
        wide = r * np.clip(np.minimum(t * 8 + 0.4, (1 - t) * 1.6), 0.1, 1)[:, None]
        rows = np.stack([line + side * wide * x + n * (wide * y - z) for x, y, z in ((1.15, 0, 0.7), (0.5, 0.85, 0.22), (-0.5, 0.85, 0.22), (-1.15, 0, 0.7))], 1)
        ids = np.array(s.add(rows.reshape(-1, 3))).reshape(len(line), 4)
        tone = brown(line) > 0.5
        for k in range(len(line) - 1):
            for i in range(3):
                s.quad([ids[k, i], ids[k, i + 1], ids[k + 1, i + 1], ids[k + 1, i]], vein[int(tone[k]), i, dice.randrange(6)])

    return s


def main():
    kit.reset()
    s = build()
    me = bpy.data.meshes.new("megapod")
    me.from_pydata(s.verts, [], [tuple(map(int, q)) for q in s.faces])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(s.uvs, np.float32).ravel())
    ob = bpy.data.objects.new("megapod", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = AT
    image = bpy.data.images.new("paint", SIZE, SIZE, alpha=False)
    image.pixels.foreach_set(np.concatenate([np.round(s.colors) / 255, np.ones((SIZE, SIZE, 1))], -1).astype(np.float32).ravel())
    image.pack()
    flesh = bpy.data.materials.new("flesh")
    nodes = kit.Nodes(flesh)
    shader, out = nodes.new("BsdfPrincipled", {"Roughness": 0.8}), nodes.new("OutputMaterial")
    nodes.set(out.inputs["Surface"], shader.outputs[0])
    nodes.set(shader.inputs["Base Color"], nodes.new("TexImage", image=image, interpolation="Closest").outputs[0])
    me.materials.append(flesh)
    path = HERE.parent / "models/megapod.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_image_format="AUTO", export_normals=False,
                              export_texcoords=True, export_animations=False, export_copyright="Authored for OpenApoc. No original game art.")
    print(f"BUILT megapod: {sum(len(q) - 2 for q in s.faces)} triangles, {len(s.faces)} faces, {s.taken} squares, {path.stat().st_size / 1024:.0f} KiB")


main()
