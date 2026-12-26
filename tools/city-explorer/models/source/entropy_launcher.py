"""Entropy Launcher, a grown weapon. Proportions follow the side view behind
the text of UFOpaedia plate W46 and the main picture there."""

from handheld_parts import *

ID = "entropy-launcher"
P = Plan(133.6, (590, 385))


def banded(m, path, radius, a, b, sides=10):
    """A hose of alternating rings."""
    pts, rows, mats = [Vector(p) for p in path], [], []
    for k, p in enumerate(pts):
        d = (pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        side = Vector((1, 0, 0))
        up = d.cross(side).normalized()
        side = up.cross(d)
        q = radius * (1.0 if k % 2 else 0.86)
        rows.append([p + (side * cos(t) + up * sin(t)) * q for t in [i * TAU / sides for i in range(sides)]])
    loft(m, rows, lambda k, i: a if k % 3 == 0 else b)


def build():
    COMB, PINK, LENS, BLACK, CRIMSON, PEBBLED, STEEL, VEIN, LIP = paint(ID, "comb", "pink", "lens", "black", "oxblood", "pebbled", "steel", "vein", "lip")
    m = Mesh(ID)

    # Puckered mouth and a neck that widens to the shoulders.
    rows = []
    for px, py, w, h in [(130, 262, 4, 4), (92, 262, 13, 12), (78, 262, 24, 22), (71, 262, 34, 32), (72, 262, 40, 38), (80, 262, 42, 40)]:
        rows.append([P.at(px, py - h * sin(a), w * cos(a)) for a in [i * TAU / 24 for i in range(24)]])
    # Continue the lip into the neck. A separate neck cap blocks the throat.
    lip_end = len(rows) - 1
    for px, py, w, h in [(84, 261, 43, 40), (130, 259, 47, 42), (190, 255, 58, 46), (250, 248, 74, 50), (320, 238, 92, 56), (390, 226, 102, 62), (450, 212, 100, 66), (510, 196, 92, 68), (545, 190, 70, 56)]:
        row = []
        for a in [i * TAU / 24 for i in range(24)]:
            p = Vector(P.at(px, py - h * sin(a), w * cos(a)))
            row.append(p + Vector((cos(a), 0, sin(a))) * 0.05 * noise.noise(p * 3.3))
        rows.append(row)
    loft(m, rows, lambda k, i: BLACK if k == 0 else LIP if k < lip_end else PINK)
    for s in (-1, 1):  # two glossy black domes
        m.xf = Matrix.Translation(P.at(318, 184, s * 48)) @ Matrix.Rotation(math.radians(24), 4, "X") @ Matrix.Rotation(math.radians(s * -14), 4, "Y")
        m.ball((0, 0, 0), (P.r(52), P.r(92), P.r(46)), LENS, sides=18, rings=12)
        m.xf = Matrix()
        # Red veins along the neck.
        for start, drop in ((96, 0), (150, 16), (214, -6)):
            path = []
            for k in range(7):
                px = start + 13 * k
                w, h = curve([(80, 43, 40), (190, 58, 46), (320, 92, 56)], px)
                a = math.radians(12 - drop + 9 * sin(k * 1.5))
                path.append(P.at(px, 259 - (px - 100) * 0.06 - h * 1.0 * sin(a), s * w * 1.0 * cos(a)))
            m.tube(path, lambda t: P.r(4.6 - 2.6 * t), VEIN, sides=5)

    # Egg-shaped bulb, tilted up, with a barred window on each side.
    tilt = Matrix.Translation(P.at(640, 160)) @ Matrix.Rotation(math.radians(24), 4, "X")
    m.xf = tilt
    m.ball((0, 0, 0), (P.r(138), P.r(158), P.r(106)), COMB, sides=26, rings=16)
    turned(m, [(P.r(148), P.r(30)), (P.r(152), P.r(33)), (P.r(172), P.r(33)), (P.r(180), P.r(28)), (P.r(192), P.r(28)), (P.r(192), P.r(20)), (P.r(180), 0)], STEEL, sides=16)
    for s in (-1, 1):
        at = lambda u, v, lift=0.0: Vector((s * P.r(138 * math.sqrt(max(0, 1 - (u / 158) ** 2 - (v / 106) ** 2)) + lift), P.r(u), P.r(v)))
        centre, n = 14, 24
        rim = lambda k, lift: [at(centre + 92 * k * cos(a), 56 * k * sin(a), lift) for a in [i * TAU / n for i in range(n)]]
        loft(m, [rim(1.06, -6), rim(1.0, 5), rim(0.92, 5), rim(0.88, 2), rim(0.5, 4), rim(0.06, 5)], lambda k, i: BLACK if k < 3 else CRIMSON)
        for u in (-38, 0, 38):
            h = 54 * math.sqrt(1 - (u / 92) ** 2)
            m.tube([at(centre + u - 6 + 12 * (k / 4), lerp(-h, h, k / 4), 6) for k in range(5)], P.r(4), STEEL, sides=6)
    m.xf = Matrix()

    # Two banded hoses arch from the shoulders to the top of the bulb.
    keys = [(0, 446, 178), (0.18, 456, 118), (0.38, 486, 56), (0.6, 540, 20), (0.8, 594, 24), (1, 634, 72)]
    for s in (-1, 1):
        banded(m, [P.at(*curve(keys, k / 40), s * (44 + 14 * k / 40)) for k in range(41)], P.r(17), BLACK, STEEL)

    # Smooth housing under the body, then trigger group and grip.
    rows = []
    for px, k in ((372, 0.88), (376, 1), (506, 1), (560, 0.96), (600, 0.8)):
        rows.append([P.at(px, 282 - 25 * k * sin(a), 44 * k * cos(a)) for a in [i * TAU / 18 for i in range(18)]])
    loft(m, rows, CRIMSON)
    for points, w in (([(424, 300), (430, 336), (446, 352), (470, 356), (498, 344), (520, 338)], 10), ([(470, 300), (478, 322), (474, 340)], 7)):
        m.tube([P.at(*p) for p in points], P.r(w), CRIMSON if w > 8 else STEEL, sides=8)
    section = [(-0.62, 0), (0.62, 0), (1, 0.14), (1, 0.30), (1, 0.86), (0.7, 1), (-0.7, 1), (-1, 0.86), (-1, 0.30), (-1, 0.14)]
    rows = []
    for fx, fy, bx, by, w in [(512, 270, 618, 262, 40), (520, 300, 626, 292, 41), (536, 385, 645, 372, 42), (552, 462, 662, 446, 44), (555, 482, 664, 466, 43), (560, 490, 660, 476, 36)]:
        f, b = Vector(P.at(fx, fy)), Vector(P.at(bx, by))
        rows.append([f.lerp(b, v) + Vector((P.r(w) * u, 0, 0)) for u, v in section])
    loft(m, rows, lambda k, i: PEBBLED if k < 4 and i in (3, 4, 5, 6, 7) else CRIMSON, smooth=False)

    finish(m, P.at(410, 285), P.at(71, 262), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_ENTROPY_LAUNCHER"],
                       "inferred": ["right side, mirrored from the left", "carved trigger group, simplified"]})}
