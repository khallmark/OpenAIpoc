"""The Organic Factory of the Alien Dimension: a pitted tent of tissue that
flares towards a ring of veined eggs. Its crown is torn open on pink bulbs.

blender --background --factory-startup --python-exit-code 1 --python alien/source/organic.py

All paint is computed here; no original art enters the file. Shapes use map
axes: x and y along the map, z up, in units of 1/32 tile."""

import math
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "models" / "organic.glb"
SIZE = 1024
TAU = 2 * math.pi

# ------------------------------------------------------------------- noise


def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((h ^ (h >> 15)) & 0xFFFFFF) / 0x1000000


def noise(p, scale, octaves=3, seed=0):
    """Smooth noise, about -1 to 1. scale is the size of the largest blotches."""
    total, norm, amp, q = 0.0, 0.0, 1.0, p / scale
    for o in range(octaves):
        i = np.floor(q).astype(np.int64)
        f = q - i
        f = f * f * (3 - 2 * f)
        value = 0.0
        for c in range(8):
            d = [(c >> k) & 1 for k in range(3)]
            w = np.prod([f[..., k] if d[k] else 1 - f[..., k] for k in range(3)], axis=0)
            value = value + w * _hash(i[..., 0] + d[0], i[..., 1] + d[1], i[..., 2] + d[2], seed + o)
        total, norm, amp, q = total + amp * (value * 2 - 1), norm + amp, amp * 0.5, q * 2.03 + 7.1
    return total / norm * 1.6


def cells(p, scale, seed=0):
    """Distance to the nearest scattered point, in units, a number for it, and
    the width of the seam towards the next point."""
    q = p / scale
    i = np.floor(q).astype(np.int64)
    best, second, who = np.full(q.shape[:-1], 9.0), np.full(q.shape[:-1], 9.0), np.zeros(q.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = (i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
                at = [n[k] + 0.15 + 0.7 * _hash(*n, seed + k) for k in range(3)]
                d = sum((q[..., k] - at[k]) ** 2 for k in range(3))
                near = d < best
                second = np.where(near, best, np.minimum(second, d))
                best, who = np.where(near, d, best), np.where(near, _hash(*n, seed + 5), who)
    return np.sqrt(best) * scale, who, (np.sqrt(second) - np.sqrt(best)) * scale / 2


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(h):
    return np.array([h >> 16, h >> 8 & 255, h & 255], float)


def over(base, color, k):
    k = np.clip(k, 0, 1)[..., None]
    return base * (1 - k) + (rgb(color) if isinstance(color, int) else color) * k


def turn(a, b):
    """Signed angle from b to a, in degrees."""
    return (a - b + 180) % 360 - 180


def cord(u, v, path, wrap):
    """Distance to a line through (u, v, width) points, and its width there."""
    best, wide = np.full(u.shape, 1e9), np.zeros(u.shape)
    for (a, b, w), (c, d, x) in zip(path, path[1:]):
        du = (u - a + wrap / 2) % wrap - wrap / 2
        e, f = c - a, d - b
        t = np.clip((du * e + (v - b) * f) / max(e * e + f * f, 1e-9), 0, 1)
        dist = np.hypot(du - t * e, v - b - t * f)
        near = dist < best
        best, wide = np.where(near, dist, best), np.where(near, w + (x - w) * t, wide)
    return best, wide


def vines(rng, starts, reach, wide, sway, fork=0.5):
    """Branching veins as lists of (u, v, width), from (u, v, direction)."""
    out = []
    for u, v, up in starts:
        long, w = reach * rng.uniform(0.65, 1.1), wide * rng.uniform(0.8, 1.15)
        n = max(4, int(long / 2.2))
        path, lean = [(u, v, w)], rng.uniform(-0.5, 0.5)
        for k in range(n):
            lean = 0.72 * lean + rng.normal(0, sway)
            u, v = u + 2.2 * lean, v + up * 2.2 * math.sqrt(max(0.1, 1 - min(0.9, lean * lean)))
            path.append((u, v, w * (1 - 0.78 * (k + 1) / n)))
            if 1 < k < n - 2 and rng.random() < fork:
                side, a, b, x = rng.choice((-1, 1)), u, v, path[-1][2] * 0.75
                twig = [(a, b, x)]
                for m in range(rng.integers(3, 6)):
                    a, b = a + side * rng.uniform(0.9, 1.9), b + up * rng.uniform(0.6, 1.7)
                    twig.append((a, b, x * (1 - (m + 1) / 6)))
                out.append(twig)
        out.append(path)
    return out


def relief(u, v, paths, wrap):
    """How strongly a net of cords covers each point: core and soft edge."""
    core, halo = np.zeros(u.shape), np.zeros(u.shape)
    for path in paths:
        d, w = cord(u, v, path, wrap)
        core = np.maximum(core, 1 - step(w * 0.55, w * 1.15, d))
        halo = np.maximum(halo, 1 - step(w, w * 2.6 + 0.4, d))
    return core, halo


# ------------------------------------------------------------------- body

# The bare outline, (radius, height), from the ground up, measured on the sprite.
OUTLINE = [(38.0, 0), (37.4, 7), (36.0, 15), (33.7, 25), (31.2, 35), (28.4, 45), (25.8, 53), (24.2, 57), (22.2, 61), (19.6, 65), (16.5, 69)]
FOLDS = [(12, 1.0), (58, 0.75), (84, 1.0), (128, 0.8), (171, 1.0), (214, 0.8), (247, 1.0), (289, 0.7), (322, 1.2)]
BODY = (128, 68)
# Rows of the grid up to the torn rim. The rest line the opening down to FLOOR,
# a closed bowl a short way below the rim, so that no craft can enter.
OUTER = 58
FLOOR = 52
# Mean height of the rim, and how much lower it is towards the camera (45
# degrees), where the bulbs show.
RIM = (57.0, 3.5)
# The tent swells over the ends of the two tubes. Their axis is at this y and
# height; they end at x = 32.4, and the swelling reaches x = 34.3.
TUBE = (-16.0, 35.1, 34.3)

_o = np.array(OUTLINE, float)
_s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_o, axis=0).T))])
LONG = _s[-1]


def ahead(right, front, z):
    """A map point from its distance right of and in front of the middle, as
    the camera sees it."""
    return np.array([(right + front) / math.sqrt(2), (front - right) / math.sqrt(2), z])


# Bulbs, read from the sprite: right, front, height, radius and stretch. The
# last three break through the hide.
BULBS = [
    (0.0, 10.8, 60.5, 9.12, 0.92), (-12.6, 7.65, 59.5, 7.22, 1.0), (12.6, 6.3, 60.5, 8.36, 1.05), (-9.45, 18.0, 56.0, 5.32, 1.05),
    (9.0, 18.0, 55.5, 4.37, 1.2), (2.7, -4.05, 61.5, 8.93, 0.9), (-9.9, -8.55, 58.0, 7.6, 0.95), (11.25, -9.9, 58.5, 6.08, 1.0),
    (19.0, 19.3, 47.5, 3.1, 1.15), (-23.22, -5.4, 50.5, 3.3, 1.35), (7.2, -22.86, 51.0, 3.6, 1.2),
]
BULB = (20, 10)
# The rear and the small ones borrow the skin of another.
BULB_SKIN = {7: 3, 9: 8, 10: 8}
# Horns and torn strands from the rim up: right, front, height, radius.
STRANDS = [
    [(-19.35, 4.5, 54.0, 2.7), (-18.9, 0.9, 64.0, 2.1), (-13.95, -3.6, 69.8, 1.5), (-7.65, -6.3, 71.9, 0.9), (-3.6, -7.2, 71.6, 0.2)],
    [(19.62, 4.5, 54.0, 2.8), (19.35, 1.35, 64.0, 2.2), (15.3, -2.7, 69.8, 1.6), (9.9, -5.85, 72.1, 0.9), (6.3, -7.2, 71.8, 0.2)],
    [(5.04, 20.7, 49.0, 2.6), (6.66, 19.8, 58.5, 2.1), (7.38, 14.4, 66.0, 1.9), (8.1, 4.5, 70.8, 1.4), (9.45, -4.5, 71.8, 0.6)],
    [(-4.68, 20.88, 49.0, 2.4), (-5.58, 20.25, 59.0, 1.9), (-7.65, 13.95, 65.8, 1.6), (-8.55, 4.5, 69.6, 1.0), (-11.25, -2.7, 70.4, 0.3)],
    [(-14.0, 15.8, 50.0, 2.2), (-17.4, 14.6, 58.0, 1.7), (-17.0, 10.0, 66.0, 1.1), (-13.0, 6.0, 70.0, 0.2)],
    [(-5.4, -15.5, 53.0, 2.4), (-6.3, -18.9, 64.5, 1.9), (-3.15, -14.85, 69.5, 1.1), (0.0, -11.7, 70.5, 0.2)],
    [(9.7, -13.5, 52.0, 2.3), (12.6, -16.65, 63.5, 1.8), (9.9, -13.5, 68.5, 1.0), (7.65, -10.8, 69.5, 0.2)],
]
STRAND = (6, 12)


def outline(s):
    r, z = (sum(np.interp(s + d, _s, _o[:, k]) for d in (-1.5, -0.5, 0.5, 1.5)) / 4 for k in (0, 1))
    # Averaging must not move the two ends.
    end = np.minimum(1, np.minimum(s, LONG - s) / 2)
    return np.interp(s, _s, _o[:, 0]) * (1 - end) + r * end, np.interp(s, _s, _o[:, 1]) * (1 - end) + z * end


def rim(angle):
    """Height of the torn edge. It rises where a strand grows out of it."""
    a = np.radians(angle)
    high = RIM[0] - RIM[1] * np.cos(np.radians(turn(angle, 45))) + 2.4 * noise(np.stack([26 * np.cos(a), 26 * np.sin(a), 0 * a], -1), 9, 2, 5)
    for path in STRANDS:
        x, y, z = ahead(*path[0][:3])
        d = np.radians(turn(angle, math.degrees(math.atan2(y, x)))) * 26
        high = high + (z + 6.0 - high) * np.exp(-(d / (1.6 * path[0][3])) ** 2)
    return high


def body(angle, v):
    """Points and paint of the tent at angles in degrees and grid rows v."""
    rng = np.random.default_rng(11)
    edge = np.interp(rim(angle), _o[:, 1], _s)
    s, q = np.minimum(v / OUTER, 1) * edge, np.maximum(v - OUTER, 0) / (BODY[1] - OUTER)
    r, z = outline(s)
    dr, dz = (outline(np.clip(s + 0.4, 0, LONG))[k] - outline(np.clip(s - 0.4, 0, LONG))[k] for k in (0, 1))
    size = np.maximum(np.hypot(dr, dz), 1e-6)
    out, up = dz / size, -dr / size
    a = np.radians(angle)
    # A rounded nose swells over each tube end and blends into the hide. It is
    # shorter below, where craft pass between the tent and the eggs.
    side = np.maximum(np.abs(np.cos(a)), 0.2)
    drop = (z - TUBE[1]) * np.where(z < TUBE[1], 1.15, 1)
    wide = np.hypot(TUBE[2] / side * np.sin(a) - TUBE[0], drop)
    nose = (TUBE[2] - 0.13 * np.maximum(wide - 8.4, 0) ** 2) / side
    near = step(15, 9, wide)
    r = np.where(nose > r - 12, (r + nose + np.hypot(r - nose, 2.5)) / 2, r)
    p = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    arc = np.radians(angle) * 27

    # Deep folds divide the foot into buttresses. They close towards the crown.
    bend = angle + 9 * noise(p, 17, 2, 3)
    fold = np.zeros(s.shape)
    for at, deep in FOLDS:
        d = np.abs(turn(bend, at))
        fold = np.maximum(fold, deep * np.exp(-(d / (5.5 + 6.5 * step(32, 0, z))) ** 2))
    low = step(50, 8, z)
    swell, sponge = noise(p, 15, 2, 21), noise(p, 5, 3, 23)
    lift = -7.0 * fold * low + (2.2 * np.minimum(swell - 0.35, 0.2) + 0.8 * np.minimum(sponge, 0.3)) * step(0, 6, z)
    # Raised lips round the bulbs that break through the hide.
    lip = np.zeros(s.shape)
    for right, front, high, wide, tall in BULBS[8:]:
        x, y, high = ahead(right, front, high)
        d = np.hypot(np.radians(turn(angle, math.degrees(math.atan2(y, x)))) * r, (z - high) / tall) / wide
        lip = np.maximum(lip, np.exp(-((d - 1.05) / 0.3) ** 2))
    lift = lift + 0.9 * lip
    frayed = step(5.0, 0.5, edge - s + 1.5 * noise(p, 4, 2, 9))
    skin = (1 - frayed) * (1 - lip)

    # Pores of three sizes, many of them sunk.
    pore = np.zeros(s.shape)
    for scale, share, wide, seed in ((9.0, 0.7, 1.7, 41), (4.8, 0.6, 0.95, 43), (2.6, 0.5, 0.5, 47)):
        d, n, _ = cells(p + 0.7 * noise(p, 3, 2, seed + 1)[..., None], scale, seed)
        w = wide * (0.7 + 0.8 * ((n * 7.3) % 1))
        pore = np.maximum(pore, (n < share) * (1 - step(w * 0.6, w * 1.25, d)) * min(1, 0.55 + scale / 14))
    pore = pore * skin * step(1.5, 5, z)
    lift = lift - 1.3 * pore

    # Veins climb from between the eggs; thick roots curl round the foot.
    starts = [(math.radians(at + rng.uniform(-9, 9)) * 27, rng.uniform(0, 3), 1) for at, _ in FOLDS for _ in range(2)]
    vein, halo = relief(arc, s, vines(rng, starts, 40, 1.05, 0.34, 0.42), 27 * TAU)
    starts = [(math.radians(t) * 27, rng.uniform(1, 9), rng.choice((1, 1, -1))) for t in [6, 18, 27, 36, 44, 53, 62, 70] + list(rng.uniform(85, 355, 17))]
    root, shade = relief(arc, s, vines(rng, starts, 9, 1.05, 0.75, 0.2), 27 * TAU)
    foot = step(21, 13, z)
    vein, halo, root, shade = vein * skin, halo * skin, root * foot, shade * foot
    lift = lift + 0.6 * vein + 0.5 * root * (1 - 0.3 * vein)

    # Paint. Light and shadow come from the viewer; only creases darken here.
    mott, fine = noise(p, 11, 3, 61), noise(p, 2.2, 3, 67)
    c = np.broadcast_to(rgb(0xD2B47E), s.shape + (3,)).copy()
    c = over(c, 0xF4E6BC, step(-0.2, 0.7, mott + 0.5 * swell) * 0.8)
    c = over(c, 0xA49C44, step(-0.05, 0.8, noise(p, 15, 3, 71) + 0.45 * step(28, 46, z)) * 0.7)
    c = over(c, 0x8C6644, step(0.1, 0.9, noise(p, 9, 3, 73) + 0.2 * step(24, 5, z)) * 0.5)
    pale = np.maximum(np.exp(-(turn(angle, 100) / 34) ** 2), 0.6) * step(5, 13, z) * step(46, 30, z)
    c = over(c, 0xFFF8E2, pale * 0.8)
    c = over(c, 0xFFFAEA, step(0.0, 0.7, fine + 0.4 * sponge) * 0.85)
    c = over(c, 0x5E3E20, step(0.05, 0.75, -fine - 0.5 * sponge) * 0.75)
    fibre = noise(np.stack([arc * 1.0, s * 0.13, z * 0], -1), 1.7, 2, 79)
    c = over(c, 0x5E3A22, step(0.1, 0.7, fibre) * step(18, 5, z) * 0.55)
    c = over(c, 0x3A1C14, np.clip(fold * low * 1.15 - 0.12, 0, 0.86) * step(30, 9, z))
    c = over(c, 0x33160F, step(5, 0, z) * 0.6)
    c = over(c, 0x4A2416, halo * 0.55)
    c = over(c, 0x8E2F20, vein * 0.95)
    c = over(c, 0xC4603A, vein * step(0.0, 0.8, fine) * 0.6)
    c = over(c, 0x2A100C, shade * 0.75)
    c = over(c, over(np.broadcast_to(rgb(0xB9582A), c.shape), 0xE39A54, step(-0.1, 0.6, fine)), root * 0.95)
    c = over(c, 0x1C0D08, pore * 0.92)
    c = over(c, over(np.broadcast_to(rgb(0x5A2A1E), c.shape), 0xB07A48, step(-0.1, 0.7, fine) * 0.8), np.maximum(frayed, lip) * 0.9)
    c = over(c, over(np.broadcast_to(rgb(0x2C0C20), c.shape), 0x6A2850, step(-0.2, 0.8, mott + 0.5 * fine)), step(0, 0.08, q))

    lift = lift * (1 - near)
    r, z = np.maximum(r + lift * out, 0), np.maximum(z + lift * up, 0)
    z = np.where(v <= 0, 0, z)
    # Over the lip and down to the floor of the opening.
    r = r - np.interp(q, [0, 0.07, 0.15, 0.4], [0, 1.3, 2.2, 5.0])
    r = np.where(q > 0.4, r * (1 - q) / 0.6, r)
    z = z + 0.3 * step(0, 0.07, q) - (z + 0.3 - FLOOR) * step(0.07, 0.4, q)
    return np.stack([r * np.cos(a), r * np.sin(a), z], -1), c


def bulb(n, angle, t):
    """Points and paint of bulb n at angles in degrees and t from foot to top.
    What lies deeper in the bowl is left out."""
    right, front, high, wide, tall = BULBS[n]
    a, e = np.radians(angle), (-0.25 + 0.75 * t) * math.pi
    way = np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1)
    q = way * wide + 70 * n
    lump, fine = noise(q, wide * 1.1, 2, 151), noise(q, 1.7, 3, 157)
    d, who, _ = cells(q, 3.4, 163)
    p = ahead(right, front, high) + way * (wide * (1 + 0.17 * min(1, wide / 7) * lump))[..., None] * [1, 1, tall]
    c = np.broadcast_to(rgb(0xDC84C8), t.shape + (3,)).copy()
    c = over(c, 0xB85AA0, step(0.0, 0.8, lump) * 0.6)
    c = over(c, 0xF9D2F1, step(-0.1, 0.6, fine + 0.7 * way[..., 2] - 0.3) * 0.85)
    c = over(c, 0x7A2C66, (who < 0.3) * step(0.75, 0.35, d) * 0.8)
    return p, over(c, 0x4A1638, step(0.45, -0.35, way[..., 2] + 0.25 * lump) * 0.85)


def strand(n, side, row):
    """Points of strand n: a smooth line through its marks, thin at the tip."""
    marks = np.array([[*ahead(*m[:3]), m[3]] for m in STRANDS[n]])
    marks = np.vstack([2 * marks[0] - marks[1], marks, 2 * marks[-1] - marks[-2]])
    t = np.arange(STRAND[1] + 1) / STRAND[1] * (len(marks) - 3)
    i = np.minimum(t.astype(int), len(marks) - 4)
    f = (t - i)[:, None]
    a, b, c, d = (marks[i + k] for k in range(4))
    line = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    line, wide = line[:, :3], np.maximum(line[:, 3], 0.1)
    along = np.gradient(line, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    flat = np.cross(along, np.cross(line[-1] - line[0], (0, 0, 1.0)))
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    high = np.cross(flat, along)
    a = side / STRAND[0] * TAU
    knob = 1 + 0.18 * noise(np.stack([np.cos(a) * 2, np.sin(a) * 2, row * 1.3 + 40 * n], -1), 2.5, 2, 171)
    return line[row] + (wide[row] * knob)[..., None] * (np.cos(a)[..., None] * flat[row] + np.sin(a)[..., None] * high[row])


# ------------------------------------------------------------------- eggs

# Where each egg stands (x, y), then its radius and height, as in the first model
# so that craft fly as before. Three follow the sprite instead: the second is
# narrower, and the fourth and twelfth are taller. The rest is read from
# the sprite: where the pale flank faces (degrees on the map, 45 is towards the
# camera), how much is pale, a yellow-green tint, and a pale foot. Eggs 8 to 10
# of the ring stand where the sprite shows little or nothing; they borrow
# another's skin.
EGGS = [
    (53.0, 8.4, 11.12, 25.4, 88, 0.40, 0.2, 0.2),
    (42.0, 29.1, 9.00, 24.0, 100, 0.62, 0.7, 0.0),
    (25.3, 44.6, 11.55, 26.4, 80, 0.62, 0.5, 0.1),
    (3.5, 51.4, 11.42, 34.0, 95, 0.88, 0.8, 0.8),
    (-19.8, 49.4, 9.75, 22.3, 85, 0.98, 0.5, 0.9),
    (-38.5, 35.2, 11.12, 25.4, 105, 1.02, 0.6, 0.3),
    (-50.9, 15.3, 9.65, 22.1, 118, 0.70, 0.4, 0.2),
    (-51.7, -8.2, 10.05, 23.0, 230, 0.5, 0, 0),
    (-42.6, -29.5, 10.32, 23.6, 215, 0.5, 0, 0),
    (-26.6, -46.9, 9.73, 22.2, 290, 0.5, 0, 0),
    (-3.5, -52.6, 10.25, 23.4, 92, 0.70, 0.7, 0.1),
    (19.5, -48.6, 11.26, 31.0, 90, 0.66, 0.6, 0.7),
    (39.7, -36.3, 9.61, 21.9, 98, 0.81, 0.2, 0.8),
    (51.3, -15.4, 12.08, 27.6, 95, 0.48, 0.3, 0.5),
]
SHARED = {7: 5, 8: 2, 9: 10}
OLD_EGG = ([0, 0.03, 0.117, 0.25, 0.413, 0.587, 0.75, 0.883, 0.97, 1], [0, 0.389, 0.713, 0.924, 1, 0.946, 0.787, 0.557, 0.287, 0])
NEW_EGG = ([0, 0.03, 0.117, 0.25, 0.413, 0.587, 0.75, 0.883, 0.97, 1], [0, 0.389, 0.713, 0.924, 1, 0.945, 0.775, 0.535, 0.26, 0])
EGG = (28, 13)
EGG_CELL = (5, 12)
# Rows stand closer together at the round ends.
EGG_ROWS = np.array([0, 0.02, 0.07, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.74, 0.83, 0.91, 0.97, 1])


def egg(n, angle, t, skin=None):
    """Points and paint of egg n at angles in degrees and heights 0 to 1."""
    x, y, r, h, *_ = EGGS[n]
    k = SHARED.get(n, n)
    *_, face, pale, green, light = EGGS[k]
    angle = np.asarray(angle, float)
    paint = angle - (EGGS[n][4] - face)
    a, b = np.radians(angle), np.radians(paint)
    ring = np.interp(t, *NEW_EGG)
    q = np.stack([ring * r * np.cos(b), ring * r * np.sin(b), t * h * 0.95], -1) + 100 * k
    lump = np.minimum(0.04 * noise(q, 8, 2, 101) + 0.01, 0)
    rng = np.random.default_rng(200 + k)
    arc, high = b * r * 0.9, t * h * 1.15
    starts = [(rng.uniform(0, TAU) * r * 0.9, rng.uniform(0, 3), 1) for _ in range(6)] + [(rng.uniform(0, TAU) * r * 0.9, h * rng.uniform(0.85, 1.0), -1) for _ in range(5)]
    vein, halo = relief(arc, high, vines(rng, starts, h * 0.75, 0.62, 0.5, 0.45), TAU * r * 0.9)
    pore = np.zeros(t.shape)
    for scale, share, w, seed in ((4.4, 0.5, 0.62, 111), (2.3, 0.45, 0.4, 113)):
        d, i, _ = cells(q, scale, seed)
        pore = np.maximum(pore, (i < share) * (1 - step(w * 0.6, w * 1.3, d)))
    pore = pore * (1 - vein)

    mott, fine = noise(q, 6, 3, 121), noise(q, 1.5, 3, 127)
    # The pale flank fades into crust round the back and over the top.
    flank = 0.5 + 0.5 * np.cos(np.radians(turn(paint, face)))
    show = flank * 1.0 + 0.75 * pale - 0.6 * step(0.5, 1.0, t) + 0.42 * mott + 0.45 * fine
    show = np.maximum(step(0.35, 1.25, show), 0.5 * step(0.1, 0.95, mott + 0.5 * fine))
    c = np.broadcast_to(rgb(0x84483A), t.shape + (3,)).copy()
    c = over(c, 0xAA6C58, step(0.0, 0.7, fine) * 0.7)
    c = over(c, 0x542822, step(0.0, 0.8, -mott + 0.5 * step(0.6, 1, t)) * 0.75)
    meat = over(np.broadcast_to(rgb(0xD0BE9C), c.shape), 0xFCF6E6, step(0.0, 0.6, fine))
    meat = over(meat, 0xB4AC6C, green * step(-0.1, 0.7, noise(q, 5, 2, 131) + 0.6 * step(0.3, 0.75, t)) * 0.9)
    meat = over(meat, 0xE8B49C, light * step(0.45, 0.15, t) * 0.7)
    c = over(c, meat, show * 0.95)
    c = over(c, 0x5A241A, step(0.25, 0.8, -fine) * 0.5)
    c = over(c, 0x3A1210, halo * 0.6)
    c = over(c, 0x9C3226, vein * 0.95)
    c = over(c, 0xD0705A, vein * step(0.1, 0.8, fine) * 0.6)
    c = over(c, 0x1E0C0A, pore * 0.85)
    c = over(c, 0x240E0A, step(0.12, 0.0, t) * 0.75)

    limit = np.interp(t, *OLD_EGG) * r * 0.98
    out = np.minimum(ring * r * (1 + lump) + (0.4 * vein - 0.35 * pore) * step(0, 0.1, t) * step(1, 0.9, t), limit)
    out = np.where((t <= 0) | (t >= 1), 0, out)
    return np.stack([x + out * np.cos(a), y + out * np.sin(a), np.maximum(0.02, t * h)], -1), c


# ------------------------------------------------------------------ roots

# Distance from the middle, sideways turn, height and radius of the roots that
# tie the tent to its eggs. Each second one is the mirror of its neighbour.
ROOT = [(31.0, 0.0, 14.5, 2.3), (34.5, -1.4, 12.6, 2.1), (37.4, -3.0, 10.2, 1.9), (39.6, -3.6, 7.8, 1.7), (41.2, -2.0, 5.6, 1.6), (42.6, 0.6, 3.7, 1.5), (43.8, 2.2, 2.3, 1.39), (44.9, 2.0, 1.4, 1.2), (45.9, 1.0, 1.0, 1.0), (46.6, 0.3, 0.8, 0.7)]
ROOTS = (6, 9)
KINDS = 4


def root(n, side, row):
    turn_, first = (1, 2.1) if n % 2 == 0 else (-1, 16.4)
    at = first + (n // 2) * 360 / 14
    line = np.array([(d * math.cos(math.radians(at + turn_ * w)), d * math.sin(math.radians(at + turn_ * w)), z) for d, w, z, _ in ROOT])
    along = np.gradient(line, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    flat = np.cross(along, (0, 0, 1.0))
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    high = np.cross(flat, along)
    a = side / ROOTS[0] * TAU
    wide = np.where((row == 0) | (row > 6), 0.6, 0.7) * np.array(ROOT)[row, 3]
    p = line[row] + wide[..., None] * (np.cos(a)[..., None] * flat[row] + np.sin(a)[..., None] * high[row])
    p[..., 2] = np.maximum(p[..., 2], 0.05)
    return p


def bark(kind, u, v):
    """Paint of a root, u round it and v along it, both 0 to 1."""
    q = np.stack([np.cos(u * TAU) * 1.6, np.sin(u * TAU) * 1.6, v * 24], -1) + 50 * kind
    fine, long = noise(q, 1.6, 3, 141), noise(q * [1, 1, 0.16], 1.0, 2, 143)
    c = np.broadcast_to(rgb((0xA8854E, 0xB9602E, 0x8E3A24, 0xC0A468, 0x7A4430)[kind]), u.shape + (3,)).copy()
    c = over(c, 0xEAD29A, step(0.1, 0.8, fine) * 0.6)
    c = over(c, 0x4A2014, step(0.0, 0.7, long) * 0.8)
    c = over(c, 0x2A110B, 0.6 * step(0.12, 0.0, v) + 0.45 * step(0.8, 1.0, v))
    return over(c, 0x34160E, 0.55 * step(-0.2, -0.9, np.sin(u * TAU)))


# ---------------------------------------------------------------- assembly

image = np.zeros((SIZE, SIZE, 3))
points, corners, wraps = [], [], []


def patch(left, top, wide, high, paint):
    """Fill a rectangle of the sheet from paint(u, v), 0 to 1 at texel centers."""
    u, v = np.meshgrid((np.arange(wide) + 0.5) / wide, (np.arange(high) + 0.5) / high)
    image[top:top + high, left:left + wide] = paint(u, v)


def sheet(grid, left, top, cell, flip=False):
    """Join a grid of points, foot first and running from x towards y. Each
    quad covers whole texels, and its two triangles stay together."""
    rows, cols = grid.shape[0] - 1, grid.shape[1] - 1
    base = len(points)
    points.extend(grid.reshape(-1, 3).tolist())
    at = lambda j, i: base + j * (cols + 1) + i
    uv = lambda j, i: ((left + i * cell[0]) / SIZE, 1 - (top + j * cell[1]) / SIZE)
    for j in range(rows):
        for i in range(cols):
            quad = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            # The map's axes are left-handed, so an outer face turns clockwise.
            if not flip:
                quad = [quad[0], *quad[:0:-1]]
            for tri in ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])):
                a, b, c = (np.array(points[at(*k)]) for k in tri)
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-7:
                    continue
                corners.append([at(*k) for k in tri])
                wraps.append([uv(*k) for k in tri])


def build():
    # Body: 4 x 4 texels to a quad.
    n, m = BODY
    patch(0, 0, 4 * n, 4 * m, lambda u, v: body(u * 360, v * m)[1])
    a, row = np.meshgrid(np.arange(n + 1) * 360 / n, np.arange(m + 1.0))
    grid, _ = body(a, row)
    grid[:, -1] = grid[:, 0]
    grid[-1] = (0, 0, grid[-1, :, 2].mean())
    sheet(grid, 0, 0, (4, 4))
    # Bulbs: 4 x 4 texels to a quad, right of the body on the sheet.
    n, m = BULB
    a, t = np.meshgrid(np.arange(n + 1) * 360 / n, np.arange(m + 1) / m)
    for k in range(len(BULBS)):
        own = BULB_SKIN.get(k, k)
        spot = (512 + own % 6 * 4 * n, own // 6 * 4 * m)
        if own == k:
            patch(*spot, 4 * n, 4 * m, lambda u, v: bulb(k, u * 360, v)[1])
        sheet(bulb(k, a, t)[0], *spot, (4, 4))
    # Strands: 4 x 4 texels to a quad, below the bulbs.
    n, m = STRAND
    for k in range(len(STRANDS)):
        spot = (512 + k * 4 * n, 8 * BULB[1])
        patch(*spot, 4 * n, 4 * m, lambda u, v: bark(4, u, v))
        side, row = np.meshgrid(np.arange(n + 1), np.arange(m + 1))
        sheet(strand(k, side.astype(float), row), *spot, (4, 4), True)
    # Eggs: 5 x 12 texels to a quad, a skin of its own for each egg in sight.
    n, m = EGG
    own = [k for k in range(len(EGGS)) if k not in SHARED]
    place = {k: (i % 7 * EGG_CELL[0] * n, 4 * BODY[1] + i // 7 * EGG_CELL[1] * m) for i, k in enumerate(own)}
    for k in own:
        patch(*place[k], EGG_CELL[0] * n, EGG_CELL[1] * m, lambda u, v: egg(k, u * 360, np.interp(v * m, np.arange(m + 1), EGG_ROWS))[1])
    for k in range(len(EGGS)):
        turned = EGGS[k][4] - EGGS[SHARED.get(k, k)][4]
        a, t = np.meshgrid(np.arange(n + 1) * 360 / n + turned, EGG_ROWS)
        grid, _ = egg(k, a, t)
        grid[:, -1] = grid[:, 0]
        sheet(grid, *place[SHARED.get(k, k)], EGG_CELL)
    # Roots: four kinds of bark, 4 x 4 texels to a quad.
    n, m = ROOTS
    top = 4 * BODY[1] + 2 * EGG_CELL[1] * EGG[1]
    for k in range(KINDS):
        patch(k * 4 * n, top, 4 * n, 4 * m, lambda u, v: bark(k, u, v))
    for k in range(2 * len(EGGS)):
        side, row = np.meshgrid(np.arange(n + 1), np.arange(m + 1))
        sheet(root(k, side.astype(float), row), (k * 3 + k // 4) % KINDS * 4 * n, top, (4, 4), True)


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    picture = bpy.data.images.new("paint", SIZE, SIZE, alpha=False)
    pixels = np.ones((SIZE, SIZE, 4), np.float32)
    pixels[..., :3] = np.round(np.clip(image[::-1], 0, 255)) / 255
    picture.pixels.foreach_set(pixels.ravel())
    picture.pack()
    flesh = bpy.data.materials.new("flesh")
    nodes = flesh.node_tree
    shader = next(k for k in nodes.nodes if k.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = 0.7
    paint = nodes.nodes.new("ShaderNodeTexImage")
    paint.image = picture
    nodes.links.new(paint.outputs["Color"], shader.inputs["Base Color"])
    mesh = bpy.data.meshes.new("organic")
    # Blender's y runs against the map's.
    mesh.from_pydata([(x, -y, z) for x, y, z in points], [], corners)
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array(wraps, np.float32).ravel())
    mesh.materials.append(flesh)
    node = bpy.data.objects.new("organic", mesh)
    node.location = (507, -64, 0)
    bpy.context.scene.collection.objects.link(node)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_normals=False, export_image_format="AUTO")
    print(f"organic: {len(corners)} triangles, {OUT.stat().st_size} bytes")


build()
export()
