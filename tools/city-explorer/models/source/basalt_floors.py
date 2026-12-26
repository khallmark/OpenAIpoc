"""Basalt floors under the Dimension Gates: broken columns that fill a tile side by side.

Sprites 48G98 and 48G105 to 48G116. The plain floors beside them, 48G60 to 48G79, are
low enough to stay flat slabs with their own paint, so the tops here lie near the same height.

The sprites repeat four patterns of columns. Every column is a cell of the tile's plan
and has a height of its own. Cells share their corners and a wall stands wherever two
heights differ, so a tile has no gaps and no hidden faces inside. Its outer sides go down
to the floor's underside and close against any neighbour.

At the rim of the pit a tile is part rock and part empty. There the empty cells are a
black floor near the underside, and the rock breaks off to it."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Across, down, height and radius of each column, in the map's units from the tile's back
# corner. People stand at a height of 2.
PATTERNS = {
    "a": [(3.5, 6.0, 2.9, 4.4), (1.6, 12.7, 2.2, 2.6), (2.4, 20.0, 2.0, 4.0), (9.5, 15.1, 2.5, 4.4), (15.0, 6.4, 2.7, 4.8),
          (20.6, 13.0, 1.5, 3.8), (21.8, 4.2, 1.7, 2.8), (19.5, 20.0, 1.1, 3.4), (12.5, 21.8, 0.6, 3.0), (8.5, 0.8, 0.7, 2.2)],
    "b": [(5.2, 4.4, 2.4, 4.2), (1.5, 9.6, 2.1, 2.8), (1.2, 16.0, 1.8, 2.8), (2.6, 22.0, 2.1, 2.8), (9.6, 17.4, 2.5, 5.2),
          (15.5, 5.8, 2.7, 5.2), (22.2, 4.4, 1.7, 2.8), (20.6, 13.4, 1.9, 3.8), (14.4, 13.0, 0.7, 1.8), (19.6, 21.0, 1.3, 3.8)],
    "c": [(5.2, 4.1, 2.3, 4.0), (4.6, 11.0, 2.1, 3.4), (6.0, 18.9, 2.6, 5.0), (12.6, 6.0, 2.0, 2.8), (15.4, 1.2, 1.7, 2.8),
          (21.4, 2.6, 2.1, 3.2), (20.4, 12.0, 2.3, 4.6), (13.8, 15.6, 1.5, 2.6), (10.0, 10.4, 0.6, 1.8), (17.6, 21.6, 1.1, 3.6)],
    "d": [(4.0, 4.0, 2.0, 3.8), (10.4, 3.6, 2.3, 3.2), (8.9, 11.0, 2.8, 3.8), (5.0, 17.4, 2.2, 3.4), (2.0, 10.6, 1.4, 2.4),
          (16.7, 15.6, 2.6, 4.4), (17.4, 5.6, 1.7, 3.4), (22.0, 9.8, 1.4, 2.8), (11.4, 20.6, 1.2, 2.8), (22.0, 1.4, 1.2, 2.2),
          (1.8, 22.2, 1.6, 2.4), (21.6, 21.0, 0.8, 2.8)],
}
EMPTY = 0.3
# A thick column and two stumps stand on 48G98.
PILLAR = ((5.8, 12.0, 9.4, 4.9), (7.4, 4.0, 4.0, 2.4), (11.2, 14.6, 4.8, 2.4))


def cells(columns):
    """The part of the tile that belongs to each column: nearest by its own radius."""
    out = []
    for i, (x, y, _, r) in enumerate(columns):
        poly = [(0, 0), (24, 0), (24, 24), (0, 24)]
        for j, (u, v, _, s) in enumerate(columns):
            if i == j:
                continue
            a, b = 2 * (u - x), 2 * (v - y)
            c = u * u + v * v - s * s - x * x - y * y + r * r
            cut = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                d, e = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
                if d <= 0:
                    cut.append(p)
                if d * e < 0:
                    t = d / (d - e)
                    # On the tile's edge it stays exactly there.
                    cut.append(tuple(m if m == n else m + (n - m) * t for m, n in zip(p, q)))
            poly = cut
        out.append(poly)

    # Corners that nearly meet become one, those on the tile's edge first.
    spots, name = [], {}
    rim = lambda p: [c if c in (0, 24) else None for c in p]
    for p in sorted({p for poly in out for p in poly}, key=lambda p: rim(p).count(None)):
        near = [q for q in spots if math.dist(p, q) < 0.8 and all(e is None or e == f for e, f in zip(rim(p), rim(q)))]
        name[p] = min(near, key=lambda q: math.dist(p, q)) if near else p
        if not near:
            spots.append(p)
    rings = []
    for poly in out:
        ring = [name[p] for p in poly]
        rings.append([p for p, q in zip(ring, ring[1:] + ring[:1]) if p != q])
    return rings


def rounded(columns, gap):
    """Paint and bumps that round off each column toward the dark gaps between them."""
    def make(n, c, r):
        near = None
        for x, y, _, size in columns:
            away = n.new("VectorMath", {0: n.scaled((1, 1, 0)), 1: (x - 12, 12 - y, 0)}, operation="DISTANCE").outputs["Value"]
            past = n.math("SUBTRACT", away, size)
            near = past if near is None else n.math("MINIMUM", near, past)
        near = n.math("ADD", near, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 0.9))
        dark = n.ramp(near, -0.2, 0.7)
        return n.mix(n.math("MULTIPLY", dark, 0.8), c, rgb(gap)), r, (n.math("SUBTRACT", 1.0, n.ramp(near, -0.7, 0.6)), 0.45)
    return make


def floor(name, pattern, stone, side, gap, gone=(), standing=()):
    """gone: the columns that are missing, where the pit begins. standing: taller ones on top."""
    def build():
        k, f = Plan("floor"), Finish(name, bevel=0.18)
        columns = PATTERNS[pattern]
        rock = [c for i, c in enumerate(columns) if i not in gone]
        top = f.new("top.hide", stone, 0.9, vary=(side, 0.8, 0.65), grime=(gap, 0.6), grime_size=1.0, custom=rounded([*rock, *standing], gap))
        flank = f.new("side.hide", side, 0.92, vary=(gap, 0.6, 0.7), grime=(gap, 0.9), grime_size=1.8)
        # Metal without a color mirrors nothing, so it is as black as the floor of the pit.
        void = f.new("empty.dark", 0x000000, 1.0, 1.0, bevel=0) if gone else None
        # Rock leans a little out of the floor, and the gaps lie deeper.
        high = [EMPTY if i in gone else 2 + (c[2] - 2) * (1.1 if c[2] > 2 else 1.4) for i, c in enumerate(columns)]
        plans = cells(columns)
        at = lambda p, z: (p[0] - 12, p[1] - 12, z)
        beside, stops = {}, {}
        for i, plan in enumerate(plans):
            for p, q in zip(plan, plan[1:] + plan[:1]):
                beside[p, q] = i
                stops.setdefault(p, {0}).add(high[i])
        for i, plan in enumerate(plans):
            middle = [sum(p[n] for p in plan) / len(plan) for n in (0, 1)]
            k.face([at(p, high[i]) for p in plan], at(middle, high[i] - 1), void if i in gone else top)
            for p, q in zip(plan, plan[1:] + plan[:1]):
                other = beside.get((q, p))
                foot = high[other] if other is not None else 0
                if foot >= high[i]:
                    continue
                # Every height at which a face meets this wall's ends is a corner of it.
                up = lambda s: sorted(z for z in stops[s] if foot <= z <= high[i])
                k.face([*(at(p, z) for z in up(p)), *(at(q, z) for z in reversed(up(q)))], at(middle, (foot + high[i]) / 2),
                       void if i in gone else flank)
        k.face([(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], (0, 0, 1), flank)
        for x, y, z, r in standing:
            shaft = f.new("shaft.hide", _mixed(stone, side), 0.9, vary=(side, 0.5, 0.6), grime=(gap, 0.8), grime_size=1.6)
            k.lathe([(r, 0.4), (r, z - 0.3), (r - 0.5, z), (0, z)], lambda i: shaft if i == 0 else top, (x - 12, y - 12), 8)
        k.done(256, occlusion=2.5, sharp=20, margin=4)
    return build


def _mixed(a, b):
    return sum(((a >> s & 255) * 2 + (b >> s & 255)) // 3 << s for s in (0, 8, 16))


RIM = dict(stone=0x454649, side=0x2A2422, gap=0x040303)
MODELS = {name: entry(floor(name, pattern, **look), tag, "far sides", "underside") for name, pattern, look, tag in (
    ("basalt-floor-pillar", "b", dict(stone=0x958A83, side=0x5C5450, gap=0x080606, standing=PILLAR), "48G98"),
    # The rim, named by the corners of the tile that are rock.
    ("basalt-rim-back", "a", dict(**RIM, gone=(2, 5, 6, 7, 8, 9)), "48G105"),
    ("basalt-rim-front", "b", dict(**RIM, gone=(0, 1, 2, 3, 5, 6)), "48G106"),
    ("basalt-rim-right", "c", dict(**RIM, gone=(0, 1, 2, 3, 4, 6, 7, 8, 9)), "48G107"),
    ("basalt-rim-left", "d", dict(**RIM, gone=(0, 1, 2, 4, 5, 6, 7, 8, 9, 11)), "48G108"),
    ("basalt-rim-back-left", "a", dict(**RIM, gone=(5, 6, 7, 8, 9)), "48G109"),
    ("basalt-rim-front-right", "b", dict(**RIM, gone=(0, 1, 2, 3)), "48G110"),
    ("basalt-rim-back-right", "c", dict(**RIM, gone=(2, 7, 8, 9)), "48G111"),
    ("basalt-rim-front-left", "d", dict(**RIM, gone=(0, 1, 6, 7, 9)), "48G112"),
    ("basalt-rim-not-front", "a", dict(**RIM, gone=(7, 8)), "48G113"),
    ("basalt-rim-not-back", "b", dict(**RIM, gone=(0, 1)), "48G114"),
    ("basalt-rim-not-right", "c", dict(**RIM, gone=(4, 5)), "48G115"),
    ("basalt-rim-not-left", "d", dict(**RIM, gone=(3, 4, 10)), "48G116"),
)}
