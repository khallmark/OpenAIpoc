"""Basalt pillars, craters and the pit of the Alien Dimension.

    blender --background --factory-startup --python-exit-code 1 --python alien/source/pillars-craters.py

Writes alien/models/pillars-craters.glb. Shapes are authored in map units, as
in terrain.mjs: 32 to a tile, 16 to a level, x and y along the map, z up. All
paint is made here; no original art is read.

Craft stop at every drawn face, so the pillars' column plan and heights, the tube
passage and the craters' rims are fixed, and all relief is cut into them. Two
outlines follow the original picture instead. Its bare crater is a low cone with
a small mouth, and its pit runs out to the front edges of the tile. Neither
closes a way through.

The scene stores each different rectangle of paint once, in bands 16, 32 or 64
texels high with a border of 2. So the shapes share few rectangles, and those
are 12, 28 or 60 texels high.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent.parent / "models/pillars-craters.glb"
RISE = math.sqrt(3 / 2)  # models.mjs stretches heights by this
TAU = math.tau


def noise(*values):
    """hash() of shapes.mjs. The outlines depend on these exact numbers."""
    h = 0x9E3779B1
    for v in values:
        h = ((h ^ (math.trunc(v) & 0xFFFFFFFF)) * 0x85EBCA6B) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * 0xC2B2AE35) & 0xFFFFFFFF
        h ^= h >> 16
    return h / 4294967296


# ------------------------------------------------------------------- paint

SHEET = 512
sheet = np.zeros((SHEET, SHEET, 3))
rng = np.random.default_rng(7)
FACE, PITCH, TALL, DENSITY = 12, 16, 124, 3  # texels; DENSITY is per map unit of height
BASALT = [(44, 45, 49), (70, 73, 79), (102, 109, 120), (126, 140, 157)]  # turned from the light, to it


def grain(h, w, rough=1.0):
    """Mottling in patches of a few texels, about -1 to 1."""
    out = np.zeros((h, w))
    for step, weight in ((8, 0.5), (3, 0.6), (1, 0.45)):
        cells = rng.normal(size=(h // step + 2, w // step + 2))
        out += weight * np.kron(cells, np.ones((step, step)))[:h, :w]
    return out * rough


def store(x, y, picture):
    """Place a picture with a border that repeats its edge."""
    padded = np.pad(picture, ((2, 2), (2, 2), (0, 0)), mode="edge")
    h, w = padded.shape[:2]
    sheet[y - 2 : y - 2 + h, x - 2 : x - 2 + w] = padded


def face_paint(tone, warm=0.0):
    """One side of a column: a lit left arris, a dark right one, streaks and cracks."""
    base = np.array(tone, float)
    picture = np.repeat(np.repeat(base[None, None], TALL, 0), FACE, 1)
    picture *= (1 + 0.09 * grain(TALL, FACE) + 0.1 * rng.normal(size=(1, FACE)))[..., None]
    y = int(rng.integers(8, 24))
    while y < TALL - 3:  # hairline cracks with a lit lower lip
        a, b = sorted(rng.choice(FACE + 1, 2, replace=False))
        picture[y, a:b] *= 0.55
        picture[y + 1, a:b] *= 1.2
        y += int(rng.integers(12, 34))
    picture[:, 0] = picture[:, 0] * 0.5 + np.array((128, 148, 168)) * 0.5 * (0.45 + base.mean() / 130)
    picture[:, 1] = picture[:, 1] * 0.75 + np.array((104, 120, 138)) * 0.25 * (0.45 + base.mean() / 130)
    picture[:, -2] *= 0.72
    picture[:, -1] = picture[:, -1] * 0.3 + 5
    return picture * (1 + warm * np.array((0.32, 0.12, -0.1)))


VARIANTS = 6
for t, tone in enumerate(BASALT):
    for n in range(VARIANTS):
        store(2 + PITCH * (t * VARIANTS + n), 2, face_paint(tone))
# The pit's columns: brown above, black below, with nearly black gaps between them.
for n in range(8):
    shade = np.clip(1.15 - np.arange(TALL) / (44 if n % 4 == 1 else 30), 0, 1)[:, None, None] ** 1.5
    store(2 + PITCH * (4 * VARIANTS + n), 2, 13 + face_paint((20, 19, 20) if n % 2 == 0 else (98, 92, 87) if n % 4 == 1 else (52, 50, 50), 0.35) * shade)

CROWN, CROWN_Y = 28, 132
for n in range(8):  # broken column ends
    v, u = np.mgrid[:CROWN, :CROWN] / (CROWN - 1) - 0.5
    lit = 1 + 0.22 * (v - u) + 0.13 * grain(CROWN, CROWN)
    store(2 + 32 * n, CROWN_Y, np.array((86, 94, 104) if n < 5 else (62, 66, 73))[None, None] * lit[..., None])
CHIP = (260, CROWN_Y)  # the worn arris round a column's end
store(*CHIP, np.linspace(1.12, 0.85, 12)[:, None, None] * np.array((118, 134, 151)) * (1 + 0.07 * grain(12, 28))[..., None])
JOINT = (294, CROWN_Y)
store(*JOINT, np.array((46, 48, 53)) * (1 + 0.15 * grain(12, 28))[..., None])
BLACK = (326, CROWN_Y)
store(*BLACK, np.full((12, 12, 3), 14.0))

# Scorched blocks, from the brink (row 0) down to the floor, and plain stone.
SOOT, STONE, SOOT_Y = 0, 1, 166
for kind, (hot, cold) in enumerate((((40, 40, 44), (15, 14, 16)), ((102, 109, 118), (16, 16, 18)))):
    for n in range(4):
        run = np.linspace(0, 1, 40)[:, None, None] ** (0.6 if kind == SOOT else 1.0)
        picture = np.array(hot) * (1 - run) + np.array(cold) * run
        picture = picture * (1 + 0.16 * grain(40, 24))[..., None]
        picture[:, 0] *= 1.35
        picture[:, -1] *= 0.5
        store(2 + 28 * (4 * kind + n), SOOT_Y, picture)

DISC, DISC_Y = 56, 212
v, u = (np.mgrid[:DISC, :DISC] + 0.5) / DISC * 2 - 1
far, turn = np.hypot(u, v), np.arctan2(v, u)
heat = 1.12 - far * (0.86 + 0.1 * np.sin(3 * turn + 1) + 0.07 * np.sin(7 * turn)) + 0.07 * grain(DISC, DISC)
stops = [0.1, 0.3, 0.52, 0.78, 1.0]
glow = [(96, 10, 5), (178, 14, 4), (222, 92, 14), (236, 172, 30), (248, 230, 92)]
store(2, DISC_Y, np.dstack([np.interp(heat, stops, [c[k] for c in glow]) for k in range(3)]))
# The floor round the lava, lit red from within, and the cold floor.
ember = np.clip(3.2 - far * 3.3 + 0.12 * grain(DISC, DISC), 0, 1)[..., None]
store(66, DISC_Y, np.array((15, 13, 14)) * (1 + 0.2 * grain(DISC, DISC))[..., None] + ember * np.array((150, 12, 2)))
store(130, DISC_Y, np.array((24, 24, 27)) * (1 + 0.26 * grain(DISC, DISC))[..., None])
COLLAR, COLLAR_Y = 128, 274
v, u = (np.mgrid[:COLLAR, :COLLAR] + 0.5) / COLLAR * 32 - 16
worn = np.clip((np.hypot(u, v) - 14.6 + 0.8 * grain(COLLAR, COLLAR)) / 2, 0.25, 1)[..., None]
store(2, COLLAR_Y, np.array((104, 111, 121)) * worn * (1 + 0.24 * grain(COLLAR, COLLAR))[..., None])


# ---------------------------------------------------------------- geometry


class Shape:
    def __init__(self):
        self.points, self.faces, self.uvs, self.lava = [], [], [], []

    def face(self, corners, uvs, out, lava=False):
        """A flat face whose front looks along `out`."""
        points = [(x, -y, z / RISE) for x, y, z in corners]
        a, b, c = (np.array(p) for p in points[:3])
        normal = np.cross(b - a, c - a)
        if len(points) == 4:
            normal = normal + np.cross(c - a, np.array(points[3]) - a)
        if normal @ (out[0], -out[1], out[2]) < 0:
            # Keep the first corner, and with it the diagonal of a bent quad.
            points, uvs = points[:1] + points[:0:-1], uvs[:1] + uvs[:0:-1]
        first = len(self.points)
        self.points += points
        self.uvs += [(round(u) / SHEET, 1 - round(v) / SHEET) for u, v in uvs]
        self.faces.append(tuple(range(first, len(self.points))))
        self.lava.append(lava)


def strip(column, top, height):
    """Texels of a wall, as upper right, upper left, lower left, lower right."""
    x, y = 2 + PITCH * column, 2 + top
    return [(x + FACE, y), (x, y), (x, y + height), (x + FACE, y + height)]


def side(column, pick, height):
    """One of the shared rectangles, of about the right height."""
    texels = min((12, 28, 60), key=lambda v: abs(math.log(v / max(1, height * DENSITY))))
    return strip(column, 32 * int(4 * pick) if texels < 60 else 64 * int(2 * pick), texels)


def tone(angle, *seed):
    """Paint for a side that looks along `angle`. The original's light comes over +y."""
    lit = 0.5 + 0.42 * math.cos(angle - TAU * 0.29) + 0.34 * (noise(*seed, 71) - 0.5)
    return VARIANTS * min(3, max(0, int(lit * 4))) + int(VARIANTS * noise(*seed, 72))


def column(shape, x, y, r, low, high, seed, sides=6, joints=True, foot=None):
    """A basalt column with a broken end, inside the prism of the given radius."""
    turn = noise(seed, sides) * 2
    angles = [turn + j * TAU / sides for j in range(sides)]

    def ring(k, z):
        return [(x + k * r * math.cos(a), y + k * r * math.sin(a), z(a) if callable(z) else z) for a in angles]

    # The break slopes a little and is dished, so its arris stays at the old height.
    slope, toward = 0.45 * noise(seed, 21) ** 2, TAU * noise(seed, 22)
    end = lambda a: high - slope * (1 - math.cos(a - toward)) / 2
    rings = [ring(1, end)]
    z = high - 3.5 - 6 * noise(seed, 23)
    bottom = low if foot is None else max(low, foot)
    while joints and z > bottom + 4:
        rings += [ring(1, z), ring(0.92, z - 0.3), ring(1, z - 0.75)]
        z -= 11 + 12 * noise(seed, z)
    rings.append(ring(1, bottom))
    for k, (above, below) in enumerate(zip(rings, rings[1:])):
        cut = joints and k % 3 and k < len(rings) - 1
        for j in range(sides):
            i, middle = (j + 1) % sides, angles[j] + TAU / sides / 2
            if cut:
                u, v = JOINT
                uv = [(u + 12, v), (u, v), (u, v + 12), (u + 12, v + 12)]
            else:
                uv = side(tone(middle, seed, j), noise(seed, j, k), above[j][2] - below[j][2])
            shape.face([above[j], above[i], below[i], below[j]], uv, (math.cos(middle), math.sin(middle), 0))
    crown = ring(0.84, lambda a: end(a) - 0.35)
    for j in range(sides):
        i, middle = (j + 1) % sides, angles[j] + TAU / sides / 2
        u, v = CHIP
        uv = [(u + 12, v), (u, v), (u, v + 12), (u + 12, v + 12)]
        shape.face([crown[j], crown[i], rings[0][i], rings[0][j]], uv, (math.cos(middle), math.sin(middle), 1))
    n = int(8 * noise(seed, 24))
    uv = [(2 + 32 * n + CROWN / 2 + 13 * math.cos(a - turn), CROWN_Y + CROWN / 2 + 13 * math.sin(a - turn)) for a in angles]
    for j in range(1, sides - 1, 2):
        ids = [0, j, j + 1] + ([j + 2] if j + 2 < sides else [])
        shape.face([crown[i] for i in ids], [uv[i] for i in ids], (0, 0, 1))


def pillar(levels, tube, seed):
    """A bundle of columns. A tube it carries runs between the outer ones."""
    shape, end, plan = Shape(), 16 * levels, {}
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = 4.7 * (i + j / 2), 4.07 * j
            d, n = math.hypot(x, y), noise(seed, i + 9, j + 9)
            if d > 11.6:
                continue
            high = end + (2 + 3 * n if d < 5 else -end * (0.3 + 2 * n) if n < 0.2 else -4 * n)
            if tube:
                high = end + 3 + n if abs(y if tube == "x" else x) < 8.6 else end + 9 + 13 * n
            plan[i, j] = (x, y, high)
    for (i, j), (x, y, high) in plan.items():
        # Leave out what the columns all round it hide.
        near = [plan.get((i + a, j + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))]
        foot = min(p[2] for p in near) - 7 if all(near) else None
        column(shape, x, y, 2.75, -1, high, seed * 50 + i * 7 + j, foot=foot)
    for i in range(16):
        a, d = (i + noise(seed, i, 5)) * math.pi / 8, 12.5 + 4.5 * noise(seed, i, 6)
        column(shape, d * math.cos(a), d * math.sin(a), 1.9, -1, 3 + 13 * noise(seed, i, 7) ** 2, seed * 90 + i, 5, joints=False)
    return shape


SECTORS = 22


def block(kind, i, b, low, high):
    """Paint of a scorched or plain block, as upper right, upper left, lower left, lower right."""
    x = 2 + 28 * (4 * kind + int(4 * noise(i, b, 34)))
    return [(x + 24, SOOT_Y + high), (x, SOOT_Y + high), (x, SOOT_Y + low), (x + 24, SOOT_Y + low)]


def cone(shape, rings):
    """The bare crater: smooth stone that closes in to a mouth, a little to one side."""
    outer, rim, shoulder = rings[:3]
    lift = lambda k, i, low, high: low + (high - low) * noise(i, k, 25, 35)

    def ring(k, r, low, high, shift):
        return [(r * math.cos(a) * w - shift, r * math.sin(a) * w + shift, lift(k, i, low, high))
                for i in range(SECTORS) for a, w in ((i * TAU / SECTORS, 0.97 + 0.06 * noise(i, k, 25, 36)),)]

    # The crest stays below the rim, so a craft that clears the rim clears it all.
    down = [outer, rim, shoulder, ring(3, 17.5, 6.2, 6.7, 1.4), ring(4, 11.6, 6.5, 7, 2.8),
            ring(5, 9.4, 4.4, 5.2, 2.8), ring(6, 7.4, 1.6, 2.2, 2.8)]
    rows = (0, 0, 0, 0, 13, 27)
    for i in range(SECTORS):
        j, a = (i + 1) % SECTORS, (i + 0.5) * TAU / SECTORS
        for k, (p, q) in enumerate(zip(down, down[1:])):
            shape.face([p[i], p[j], q[j], q[i]], block(STONE, i, k, rows[k] + 12, rows[k]), (0.5 * math.cos(a), 0.5 * math.sin(a), 1) if k < 1 else (0, 0, 1))
        shape.face([down[-1][i], down[-1][j], (-2.8, 2.8, 1)], floor_paint(130, i, j), (0, 0, 1))
    return shape


def floor_paint(left, i, j, inner=0.0, outer=1.0):
    """Paint of one sector of a floor. It ignores the jitter, so that all craters share it."""
    at = lambda i, k: (left + DISC / 2 * (1 + k * math.cos(i * TAU / SECTORS)), DISC_Y + DISC / 2 * (1 + k * math.sin(i * TAU / SECTORS)))
    return [at(i, outer), at(j, outer)] + ([at(j, inner), at(i, inner)] if inner else [at(0, 0)])


def crater(r, floor):
    """A funnel of broken blocks. Its outer slope meets the rock of terrain.mjs."""
    shape, rim, lava = Shape(), 7 if r > 10 else 5, floor == "lava"
    rings = []
    for k, (d, h) in enumerate(((r + 3, 0.8), (r + 1, rim), (r - 2, rim - 0.6), (r * 0.62, 2), (r * 0.45, 1.2))):
        rings.append([])
        for i in range(SECTORS):
            a, q = i * TAU / SECTORS, d * (1 + (0.07 if k < 3 else 0.02) * (noise(i, k, r) - 0.5) * 2)
            rings[k].append((math.cos(a) * q, math.sin(a) * q, h + (1.6 * noise(i, k, 9) if k < 3 else 0)))
    if floor == "rock" and r > 10:
        return cone(shape, rings)
    # Every block follows the funnel, some of them sunk a little below it.
    middle = [tuple(a + (b - a) * (0.45 + 0.2 * noise(i, r, 31)) for a, b in zip(rings[2][i], rings[3][i])) for i in range(SECTORS)]
    bands = [(rings[1], rings[2]), (rings[2], middle), (middle, rings[3])]
    sunk = [[(0.45, 0.9, 0.7)[b] * noise(i, b, r, 33) for i in range(SECTORS)] for b in range(3)]

    soot = lambda i, b, low, high: block(SOOT, i, b, low, high)
    down = lambda p, z: (p[0], p[1], p[2] - z)
    for i in range(SECTORS):
        j, a = (i + 1) % SECTORS, (i + 0.5) * TAU / SECTORS
        out, across = (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)
        for b, (p, q) in enumerate(bands):
            z, row = sunk[b][i], 13 * b
            shape.face([down(p[i], z), down(p[j], z), down(q[j], z), down(q[i], z)], soot(i, b, row + 12, row), (0, 0, 1))
            for ends, other, look in (((q[i], q[j]), sunk[b + 1][i] if b < 2 else 0, out), ((p[j], q[j]), sunk[b][j], across)):
                if abs(z - other) > 0.02:
                    high, low, sign = min(z, other), max(z, other), 1 if z > other else -1
                    shape.face([down(ends[0], high), down(ends[1], high), down(ends[1], low), down(ends[0], low)],
                               soot(i, b + 9, 39, 27), tuple(sign * v for v in look))
        z, beside = sunk[0][i], sunk[0][j]
        shape.face([rings[0][i], rings[0][j], down(rings[1][j], z), down(rings[1][i], z)], soot(i, 5, 0, 12), (*out[:2], 0.3))
        shape.face([rings[0][j], down(rings[1][j], z), down(rings[1][j], beside)], soot(i, 6, 12, 0)[:3], across if z < beside else (-across[0], -across[1], 0))

    for i in range(SECTORS):
        j = (i + 1) % SECTORS
        shape.face([rings[3][i], rings[3][j], rings[4][j], rings[4][i]], floor_paint(66 if lava else 130, i, j, 0.72), (0, 0, 1))
        shape.face([rings[4][i], rings[4][j], (0, 0, 1)], floor_paint(2 if lava else 130, i, j, 0, 1 if lava else 0.72), (0, 0, 1), lava)
    return shape


def pit():
    """A shaft lined with columns that sink into black, open to the tile's front edges."""
    shape, deep = Shape(), -26
    # The original's mouth is the square from -8 to 16. Ours also keeps the round shaft
    # of radius 15.2 that craft could enter before.
    angles = sorted([j * TAU / 32 for j in range(32)] + [math.atan2(16, -8), math.atan2(-8, 16) + TAU])

    def reach(a, low, high):
        """How far the square from low to high extends along an angle."""
        ways = [(high if v > 0 else low) / v for v in (math.cos(a), math.sin(a)) if abs(v) > 1e-9]
        return min(ways)

    def out(a, r):
        return (r * math.cos(a), r * math.sin(a))

    radii = [max(15.2, reach(a, -8, 16)) for a in angles]
    ground = lambda p: (2 + COLLAR / 32 * (p[0] + 16), COLLAR_Y + COLLAR / 32 * (p[1] + 16))
    black = [(BLACK[0] + u, BLACK[1] + v) for u, v in ((12, 0), (0, 0), (0, 12), (12, 12))]

    def wall(p, q, paint, look):
        shape.face([(*p, 16), (*q, 16), (*q, -5), (*p, -5)], paint, look)
        shape.face([(*p, -5), (*q, -5), (*q, deep), (*p, deep)], black, look)

    for j, start in enumerate(angles):
        i = (j + 1) % len(angles)
        a = (start + angles[i] + (TAU if i == 0 else 0)) / 2
        mouth = [out(angles[k], radii[k]) for k in (j, i)]
        edge = [out(angles[k], reach(angles[k], -16, 16)) for k in (j, i)]
        ring = [mouth[0], mouth[1]] + [e for e, m in ((edge[1], mouth[1]), (edge[0], mouth[0])) if math.dist(e, m) > 0.01]
        if len(ring) > 2:
            shape.face([(*p, 16) for p in ring], [ground(p) for p in ring], (0, 0, 1))
        inward, pick = (-math.cos(a), -math.sin(a), 0), 4 * VARIANTS + 2 * int(4 * noise(j, 41))
        front = [tuple(0.93 * v for v in p) for p in mouth] if j % 2 else mouth
        wall(front[1], front[0], strip(pick + j % 2, 0, 60), inward)
        shape.face([(*front[0], deep), (*front[1], deep), (0, 0, deep)], black[:3], (0, 0, 1))
        if j % 2:  # a column that stands forward
            shape.face([(*p, 16) for p in (front[0], front[1], mouth[1], mouth[0])], [(CHIP[0] + u, CHIP[1] + v) for u, v in ((12, 0), (0, 0), (0, 12), (12, 12))], (0, 0, 1))
            for k, turn in ((0, -1), (1, 1)):
                wall(mouth[k], front[k], strip(pick, 0, 60), (-turn * math.sin(a), turn * math.cos(a), 0))
    # Broken columns stand along the back. The mouth has none in front.
    clamp = lambda v: min(15.4, max(-15.4, v))
    for i in range(20):
        a, d = (i + 0.6 * noise(i, 1)) * math.pi / 10, 16.2 + 2 * noise(i, 2)
        if noise(i, 6) >= 0.3 and reach(a, -8, 16) < 15.2:
            column(shape, clamp(d * math.cos(a)), clamp(d * math.sin(a)), 1.7, 15, 17.5 + 5 * noise(i, 3), i + 300, 5, joints=False)
    return shape


# ------------------------------------------------------------------ export

PILLARS = [(1, "", s) for s in (1, 2, 3, 4)] + [(2, "", s) for s in (2, 3, 4)] + [(3, "", s) for s in (1, 2, 4)]
PILLARS += [(2, "x", s) for s in (1, 2, 3, 4)] + [(2, "y", s) for s in (1, 3, 4)]


def material(name, picture):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    tree = made.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Metallic"].default_value = 0
    shader.inputs["Roughness"].default_value = 0.95
    image = tree.nodes.new("ShaderNodeTexImage")
    image.image, image.interpolation, image.extension = picture, "Closest", "EXTEND"
    tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    if name == "lava":
        tree.links.new(image.outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = 0.6
    return made


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    picture = bpy.data.images.new("paint", SHEET, SHEET, alpha=False)
    pixels = np.ones((SHEET, SHEET, 4), np.float32)
    # The scene keeps 16 levels a channel. Round here, so the file shows the result.
    pixels[..., :3] = np.round(np.clip(sheet, 0, 255) / 17)[::-1] / 15
    picture.pixels.foreach_set(pixels.ravel())
    picture.file_format = "PNG"
    picture.pack()
    materials = [material(name, picture) for name in ("rock", "lava")]
    models = [(f"pillar/{n}/{tube}/{seed}", pillar(n, tube, seed)) for n, tube, seed in PILLARS]
    models += [(f"crater/{r}/{floor}", crater(r, floor)) for r, floor in ((10, "lava"), (17, "lava"), (10, "rock"), (25, "rock"))]
    models.append(("pit", pit()))
    for k, (name, shape) in enumerate(models):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(shape.points, [], shape.faces)
        for made in materials[: 1 + any(shape.lava)]:
            mesh.materials.append(made)
        mesh.polygons.foreach_set("material_index", [int(v) for v in shape.lava])
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", [v for uv in shape.uvs for v in uv])
        mesh.validate()
        thing = bpy.data.objects.new(name, mesh)
        # Apart only so that Blender shows each of them. models.mjs ignores it.
        thing.location = (70 * (k % 6), -70 * (k // 6), 0)
        bpy.context.scene.collection.objects.link(thing)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_normals=False,
                              export_animations=False, export_skins=False, export_morph=False)
    print(f"{OUT.name}: {OUT.stat().st_size} bytes")


main()
