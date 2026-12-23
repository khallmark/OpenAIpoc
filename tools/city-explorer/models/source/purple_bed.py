"""A low modern bed: a plain purple cover, a red headboard with brass studs and
a gilded foot rail. It stands on four tiles."""

from bed_parts import *

USES = ["bed_parts.py"]
ID = "purple-bed"
W, L = 14.3, 19.6
STUDS = [k * W for k in (-0.82, -0.42, 0, 0.42, 0.82)]


def studded(n, c, r):
    """Seven gilt studs painted on the red band of the foot rail."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    pitch = (2 * W - 2.8) / 6
    u = n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("DIVIDE", x, pitch), 0.5)), 0.5)
    v = n.math("SUBTRACT", z, 6.25)
    d = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("MULTIPLY", u, pitch), 2), n.math("POWER", v, 2)))
    foot = n.math("LESS_THAN", y, -L + 1)
    dot = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(d, 0.45, 0.6)), foot)
    return n.mix(dot, c, rgb(0xF7DB75)), r, (n.math("MULTIPLY", dot, n.math("SUBTRACT", 1.0, d)), 0.4)


def build():
    red = material(f"{ID}.board.paint", 0x8E1720, rough=0.32, bevel=0.2, custom=studded)
    cap = material(f"{ID}.cap.paint", 0xA82416, rough=0.32, bevel=0.2)
    gold = material(f"{ID}.gilt.trim", 0xF0CC62, rough=0.28, metal=0.85, bevel=0.15)
    frame = material(f"{ID}.frame.dark", 0x211A14, rough=0.55, bevel=0.15)
    edge = wood(f"{ID}.edge.paint", 0x7D3C20, 0x4A2012, "y")
    cover = fabric(f"{ID}.cover.suit", 0x9A4596, shade=0.05, size=9, deep=0.7)

    m = Bed(ID)
    for x in (-W + 1.6, W - 1.6):
        m.slab((x - 0.7, -L + 1.1, 0), (x + 0.7, -L + 2.5, 4.6), edge)
    m.slab((-W + 0.3, -L + 0.4, 4.4), (W - 0.3, L - 0.9, 7.3), frame)
    m.slab((-W + 0.05, -L + 0.4, 7.2), (W - 0.05, L - 0.9, 7.95), edge)

    # Foot rail: a red band between two gilded moldings.
    m.slab((-W, -L, 4.4), (W, -L + 0.6, 8.2), red)
    for z in (4.2, 7.3):
        m.slab((-W - 0.1, -L - 0.25, z), (W + 0.1, -L + 0.5, z + 1), gold)

    # The cover is one skin that climbs over a full-width bolster.
    side = [(-L + 0.25, 7.9), (-L + 0.25, 9.6), (-L + 0.9, 10.15), (L - 5.5, 10.2), (L - 4.7, 11.0), (L - 2.4, 13.7), (L - 1.6, 13.9), (L - 0.85, 13.5)]
    rows = []
    for y, z in side:
        rows.append([(-W + 0.05, y, 7.9), (-W + 0.05, y, max(7.9, z - 0.7)), (-W + 0.7, y, z), (W - 0.7, y, z), (W - 0.05, y, max(7.9, z - 0.7)), (W - 0.05, y, 7.9)])
    m.sheet(rows, cover)

    # The headboard reaches the floor, so the bed needs no back legs.
    m.slab((-W - 0.1, L - 0.9, 0), (W + 0.1, L, 17), red)
    m.slab((-W - 0.25, L - 1.05, 17), (W + 0.25, L + 0.12, 17.9), cap)
    for x in STUDS:
        m.lathe([(L - 0.85, 0.75), (L - 1.2, 0.55), (L - 1.35, 0.0)], gold, axis="y", at=(x, 0, 15.5), sides=6, caps=False, flow=-1)
    finish(m)


MODELS = {ID: (build, extras(["14F64", "14F65", "14F66", "14F67", "15F135", "15F136", "15F137", "15F138"], "back of the headboard", "far side"))}
