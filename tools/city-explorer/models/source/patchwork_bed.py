"""A chromed bedstead with ball finials, wire ends and a patchwork quilt. It
stands on four tiles."""

from bed_parts import *

USES = ["bed_parts.py"]
ID = "patchwork-bed"
W, L = 10.5, 16.4
RED, YELLOW, GREEN, BLUE, PINK, SKY, ORANGE, BROWN = 0x9E180C, 0xEBD718, 0x18AE10, 0x0A1FB4, 0xC33892, 0x5E8ED8, 0xC78A20, 0x65381C

# Rows of patches from the foot to the pillows: where each ends, then its
# colors from the far side to the near one.
ROWS = [(-12.0, (BROWN, ORANGE, BROWN)), (-7.4, (SKY, SKY, ORANGE)), (-3.0, (PINK,) * 3), (3.4, (BLUE,) * 3), (9.0, (RED, YELLOW, GREEN)), (99, (BROWN,) * 3)]
SPLIT = (-5.2, 2.6)


def patches(n, c, r):
    """Sewn patches: plain colors, a stitched groove along every seam."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    c, near = rgb(ROWS[0][1][0]), 9.0
    for k, (end, colors) in enumerate(ROWS):
        row = rgb(colors[0])
        for at, before, color in zip(SPLIT, colors, colors[1:]):
            if color != before:
                row = n.mix(n.math("GREATER_THAN", x, at), row, rgb(color))
        c = row if k == 0 else n.mix(n.math("GREATER_THAN", y, ROWS[k - 1][0]), c, row)
        if end < 99:
            near = n.math("MINIMUM", n.math("ABSOLUTE", n.math("SUBTRACT", y, end)), near)
    puff = n.ramp(near, 0.0, 1.1)
    c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(near, 0.05, 0.4)), 0.45), c, (0.01, 0.01, 0.015))
    return c, r, (n.math("ADD", puff, n.math("MULTIPLY", n.noise(0.22, 1), 0.8)), 0.6)


def scrap_pillow(n, c, r):
    """Three patches on top; pink and blue show at the sides."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    u = n.math("SUBTRACT", n.math("ABSOLUTE", x), 5.0)
    u = n.math("MULTIPLY", u, n.math("SIGN", x))
    c = n.mix(n.math("GREATER_THAN", u, -2.4), rgb(RED), rgb(YELLOW))
    c = n.mix(n.math("GREATER_THAN", u, 0.9), c, rgb(GREEN))
    # Height above the leaning middle of the pillow.
    h = n.math("SUBTRACT", z, n.math("ADD", 13.0, n.math("MULTIPLY", n.math("SUBTRACT", y, 12.7), 0.53)))
    c = n.mix(n.math("LESS_THAN", h, -0.35), c, n.mix(n.math("GREATER_THAN", u, 0), rgb(BLUE), rgb(PINK)))
    return c, r, (n.noise(0.3, 1), 1.0)


def build():
    steel = material(f"{ID}.post.trim", 0xCAD6E2, rough=0.24, metal=0.75, bevel=0)
    wire = material(f"{ID}.wire.trim", 0xC2CCD2, rough=0.35, metal=0.5, bevel=0)
    rose = material(f"{ID}.rose.paint", 0xC7928A, rough=0.35, bevel=0)
    sheet = fabric(f"{ID}.sheet.suit", 0xBEBEBE, bevel=0.45)
    quilt = material(f"{ID}.quilt.suit", BLUE, rough=0.92, bevel=0, custom=patches)
    pillow = material(f"{ID}.pillow.suit", YELLOW, rough=0.92, bevel=0, custom=scrap_pillow)

    m = Bed(ID)
    for y, tall, short in ((L, 20.6, 17.0), (-L, 17.0, 14.2)):
        for x in (-W, W):
            m.bar(x, y, 0, tall, 0.85, steel)
            m.ball((x, y, tall + 0.9), 1.45, steel, sides=6, rings=4)
        for x in (-W / 2, 0, W / 2):
            m.bar(x, y, 4.2, short, 0.6, steel, sides=5)
            m.ball((x, y, short + 0.75), 1.25, steel, sides=6, rings=3)
        for z in (4.2, 10.3):
            m.tube([(-W, y, z), (W, y, z)], 0.45, steel, sides=4, caps=False)
        # Crossed wires with a rose at each crossing fill the ends.
        for i in range(4):
            x, X = -W + i * W / 2, -W + (i + 1) * W / 2
            m.tube([(x, y, 4.2), (X, y, 10.3)], 0.17, wire, sides=3, caps=False)
            m.tube([(x, y, 10.3), (X, y, 4.2)], 0.17, wire, sides=3, caps=False)
            m.ball(((x + X) / 2, y, 7.25), 0.7, rose, sides=4, rings=2)
    for s in (-1, 1):
        # Side rails. The posts hide their ends and the mattress their inner faces.
        x, X = s * (W - 0.65), s * (W + 0.05)
        m.flat([(X, -L, 4.2), (X, L, 4.2), (X, L, 6.5), (X, -L, 6.5)], steel, (s, 0, 0))
        m.flat([(x, -L, 6.5), (x, L, 6.5), (X, L, 6.5), (X, -L, 6.5)], steel, (0, 0, 1))
    m.slab((-W + 0.7, -L + 0.8, 4.6), (W - 0.7, L - 0.8, 9.6), sheet)

    # Every wide row of patches swells between its seams.
    ends = [-14.6, *[e for e, _ in ROWS[:-1]], 10.6]
    line = lambda y, out: [(x, y, z) for x, z in dome(W + 0.45 + out, 3.3, 14.4 + out * 1.4, 9)]
    rows = [line(ends[0], 0)]
    for a, b in zip(ends, ends[1:]):
        rows += [line((a + b) / 2, 0.45)] * (b - a > 3) + [line(b, 0)]
    m.sheet(rows, quilt)
    m.flat(rows[0], quilt, (0, -1, 0))
    m.flat(rows[-1], quilt, (0, 1, 0))
    for x in (-5, 5):
        m.pillow((x, 12.7, 13.0), (4.8, 3.3, 1.8), pillow, tilt=28, sides=10)
    finish(m)


MODELS = {ID: (build, extras(["05F134", "05F135", "05F136", "05F137", "14F41"], "headboard behind the pillows", "far side"))}
