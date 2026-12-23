"""Rippled stone pillars of the church and the Senate, and the baluster vase.

01F94 carries a bronze globe and 01F95 a tall needle. The church stands the
needle on the globe's roof, but both also stand alone, so they are two props.
The needle starts at the bottom of its tile, where no floor slab lies."""

from statue_parts import *


def pillar(m, r, profile, mat):
    """Eight flat strips. Each is a hair wider than its side, so the edges
    between them stay sharp. profile is [offset, height]."""
    half = math.tan(pi / 8)
    m.loft([[((r + q) / cos(pi / 8) * cos(a), (r + q) / cos(pi / 8) * sin(a), z) for a in (pi / 8 + i * TAU / 8 for i in range(8))] for q, z in profile], mat)


def ripples(n, top, deep):
    return [(deep * (cos(i * pi / 2) - 1) / 2, top * i / (n * 4)) for i in range(n * 4 + 1)]


def paints(R):
    return (stone(f"{R}.stone.plate", 0xE4DFB8, 0xA89A80), metal(f"{R}.bronze.trim", 0xA8A860, 0.24, 0x4A4828))


def globe():
    R = "globe-pillar"
    cream, bronze = paints(R)
    m = Prop()
    pillar(m, 7.15, ripples(3, 17.4, 0.75), cream)
    m.turned([(6.2, 17.3), (6.2, 17.9), (5.4, 18.2)], bronze, 20)
    r, rows = 7.0, 10
    ball = [(r * cos(t), 22.3 + r * sin(t)) for t in ((-0.42 + i / rows * 0.92) * pi for i in range(rows + 1))]
    m.turned([(max(q, 0.0), z) for q, z in ball], bronze, 20)
    finish(m, angle=50)


def spire():
    R = "spire-pillar"
    cream, bronze = paints(R)
    m = Prop()
    with m.at((0.2, 0, 0)):
        pillar(m, 5.5, [(0, 0.03 - SLAB), *ripples(2, 12.6, 0.6), (-1.3, 14.9), (-3.2, 16.5)], cream)
        m.turned([(q, z * T) for q, z in ((2.35, 10), (1.75, 10.9), (1.6, 11.9), (1.05, 12.4), (0.95, 13.9), (0.5, 14.4), (0.38, 16.4), (0, 17.4))], bronze, 12)
    finish(m, angle=50, low=-SLAB)


OUTLINE = [(4.6, 0), (5.25, 1.1), (3.95, 3.1), (5.15, 4.9), (3.7, 6.9), (4.6, 8.0), (5.25, 9.4), (4.6, 10.8), (3.75, 11.8), (4.95, 13.1), (4.1, 14.4), (5.75, 16.4), (5.45, 16.8)]


def vase():
    R = "baluster-vase"
    glaze = lacquer(f"{R}.glaze.paint", 0xA3B4A8, 0.16, 0x5C6A62)
    dark = coat(f"{R}.inside.dark", 0x1C1810, 0.8, bevel=0)
    m = Prop()
    outline = [*OUTLINE, (4.2, 15.4), (3.2, 13.6), (0, 13.4)]
    m.turned([(r, z * T) for r, z in outline], lambda k: dark if k >= len(OUTLINE) + 1 else glaze, 20)
    finish(m, angle=70)


USES = ["statue_parts.py"]
MODELS = {
    "globe-pillar": prop(globe, ["01F94"], ["back"]),
    "spire-pillar": prop(spire, ["01F95"], ["back"]),
    "baluster-vase": prop(vase, ["01F96", "06F26", "36F18"], ["back", "inside"]),
}
