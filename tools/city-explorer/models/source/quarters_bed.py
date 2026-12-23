"""The bed of the X-COM living quarters, on two tiles between a pair of slatted
A-frames. The head has shelves of bedding, and a lamp lights each end."""

from bed_parts import *

USES = ["bed_parts.py"]
ID = "quarters-bed"
# The bed stands nearer one side of its frames than the other.
W, FAR = 11.7, -7.0
TOP, PEAK = 23.2, 1.9
half = lambda z: W - (W - PEAK) * z / TOP


def pool(at, wide, color, much):
    """Lamplight on what lies near it, as the sprites paint it."""
    def make(n, c, r):
        d = n.new("VectorMath", {0: n.new("VectorMath", {0: n.pos, 1: at}, operation="SUBTRACT").outputs[0], 1: [1 / w for w in wide]}, operation="MULTIPLY").outputs[0]
        far = n.new("VectorMath", {0: d}, operation="LENGTH").outputs["Value"]
        return n.mix(n.math("MULTIPLY", n.ramp(far, 1.0, 0.1), much), c, rgb(color))
    return make


def lit_sheet(n, c, r):
    c, r, h = folds(shade=0.08, size=7)(n, c, r)
    c = pool((2, 12, 12.4), (8, 8, 6), 0xF1E9BE, 0.85)(n, c, r)
    return pool((2, -14, 12.4), (7.5, 7.5, 6), 0xF1E3C2, 0.8)(n, c, r), r, h


def lit_panel(n, c, r):
    # Only the side that faces the bed is lit.
    inside = n.math("GREATER_THAN", n.new("SeparateXYZ", {0: n.pos}).outputs[1], -22.3)
    return n.mix(inside, c, pool((0, -21.5, 14), (6.5, 6, 6.5), 0xD9A34C, 0.8)(n, c, r)), r, None


def checked(n, c, r):
    """Blue linen with a small pale check."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    band = lambda v: n.math("GREATER_THAN", n.math("FRACT", n.math("DIVIDE", v, 1.4)), 0.55)
    return n.mix(n.math("MULTIPLY", n.math("ADD", band(x), band(z)), 0.22), c, rgb(0x9DB8C8)), r, None


def frame(m, t, white, back, slat, post, cap):
    wide = lambda a, b: sorted((t * a, t * b))
    y, Y = wide(21, 23.8)
    for s in (-1, 1):
        m.prism([(s * W, 0), (s * (W - 2.1), 0), (s * (PEAK - 0.9), TOP), (s * PEAK, TOP)], y, Y, white, axis="y", bevel=0)
    y, Y = wide(22.1, 22.6)
    m.prism([(-half(0) + 1, 0), (half(0) - 1, 0), (PEAK - 1, TOP), (1 - PEAK, TOP)], y, Y, back, axis="y", bevel=0)
    # Louvers on the outside, each tipped out at the bottom.
    for z, Z in ((0, 3.8), (5.6, 9.2), (10.9, 14.1), (15.7, 18.4)):
        a, b = half(z) - 2.0, half(Z) - 2.0
        p = [(-a, t * 23.7, z), (a, t * 23.7, z), (b, t * 22.95, Z), (-b, t * 22.95, Z)]
        q = [(x, t * 22.55, h) for x, _, h in p]
        m.flat(p, slat, (0, t, 0))
        m.flat([p[3], p[2], q[2], q[3]], slat, (0, 0, 1))
        m.flat([p[0], p[1], q[1], q[0]], slat, (0, 0, -1))
    m.slab((-1.3, t * 22.4 - 1.3, TOP - 0.6), (1.3, t * 22.4 + 1.3, 28.1), post)
    m.slab((-1.7, t * 22.4 - 1.5, 28.0), (1.7, t * 22.4 + 1.5, 28.9), cap)


def build():
    white = material(f"{ID}.frame.paint", 0xCFBAA6, rough=0.5, bevel=0.25)
    back = material(f"{ID}.back.paint", 0x595151, rough=0.6, bevel=0, custom=lit_panel)
    slat = material(f"{ID}.slat.paint", 0xAEAE9A, rough=0.5, bevel=0.2)
    post = material(f"{ID}.post.plate", 0x798686, rough=0.32, metal=0.7, bevel=0.2)
    cap = material(f"{ID}.cap.dark", 0x383830, rough=0.5, bevel=0.15)
    plinth = material(f"{ID}.plinth.paint", 0x412414, rough=0.7, bevel=0)
    recess = material(f"{ID}.recess.dark", 0x283028, rough=0.8, bevel=0)
    rail = material(f"{ID}.rail.paint", 0x59829A, rough=0.45, bevel=0.2)
    sheet = material(f"{ID}.sheet.suit", 0xB2B29E, rough=0.93, bevel=0.45, custom=lit_sheet)
    linen = material(f"{ID}.linen.suit", 0x4F7CA6, rough=0.93, bevel=0.3, custom=checked)
    cloth = fabric(f"{ID}.cloth.suit", 0xD08F24, bevel=0.3)
    red = fabric(f"{ID}.blanket.suit", 0x7A1420, shade=0.15, size=5, bevel=0.3)
    shelf = wood(f"{ID}.shelf.paint", 0x71593C, 0x4A3826, "x")
    lamp = material(f"{ID}.lamp.glow", 0xFFE28A, glow=2.2)

    m = Bed(ID)
    for t in (-1, 1):
        frame(m, t, white, back, slat, post, cap)
    m.slab((FAR + 0.5, -21.1, 0), (W - 0.5, 21.1, 1.9), plinth)
    m.slab((FAR + 1, -21.1, 1.8), (W - 1, 21.1, 10.1), recess)
    for side, s in ((W, 1), (FAR, -1)):
        x = side - s * 0.7
        for i in range(7):
            y = -18 + i * 6
            m.slab((x - 0.5, y - 0.95, 1.3), (x + 0.5, y + 0.95, 9.7), white)
        x = side - s * 0.6
        m.slab((x - 0.6, -21.1, 9.3), (x + 0.6, 21.1, 11.4), rail)
    m.slab((FAR + 0.9, -21, 9.8), (W - 0.9, 21, 12.4), sheet)

    # Shelves at the head, with folded linen and a yellow cloth.
    for z in (14.1, 18.6):
        m.slab((-half(z) + 1.6, 20.1, z - 0.6), (half(z) - 1.6, 22.2, z), shelf)
    m.slab((-half(14.2) + 2.6, 20.5, 14.1), (half(14.2) - 2.6, 22, 17.2), linen)
    m.slab((-2.7, 20.5, 18.6), (2.7, 22, 19.5), cloth)
    m.slab((-1.7, 20.8, 19.5), (1.7, 22, 21.4), linen)
    # A red blanket turned back across the corner.
    a, b, c = (W - 0.8, 20.6), (W - 0.8, 6.8), (-3.0, 20.6)
    m.prism([a, c, b], 12.2, 12.95, red, axis="z", bevel=0)

    # One lamp over the foot and one under the lower shelf.
    m.slab((-1.5, -22.2, 17), (1.5, -20.2, 18), cap)
    m.slab((-1.2, -21.6, 16), (1.2, -20.35, 17), lamp)
    m.slab((-1.2, 20.35, 12.7), (1.2, 21.6, 13.5), lamp)
    finish(m)


MODELS = {ID: (build, extras(["37F152", "37F153", "37F154", "37F155"], "far side", "back of the head frame"))}
