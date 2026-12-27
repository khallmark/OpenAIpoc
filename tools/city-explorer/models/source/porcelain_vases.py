"""The blue and white vase of the offices and the Temple, 06F17.

Cobalt painting under a clear glaze: petals round the foot, four flowers in
round frames with scrolls between them, a row of pearls on the shoulder and
lappets up the neck. The foot ring and the lip are gilt, as in the sprite."""

from statue_parts import *

# [radius, map height]
OUTSIDE = [(3.5, 0), (3.62, 0.25), (3.6, 0.5), (3.62, 1.3), (3.75, 2.4), (3.95, 3.2), (4.15, 4), (4.35, 4.8), (4.55, 5.6), (4.73, 6.4), (4.86, 7), (4.8, 7.8), (4.45, 8.8),
           (3.85, 9.65), (3.45, 10.2), (3.38, 10.7), (3.42, 11.2), (3.65, 11.75), (4, 12.2), (4.45, 12.62), (4.75, 12.9)]
LIP = [(4.75, 12.9), (4.87, 13.1), (4.83, 13.3), (4.6, 13.36), (4.4, 13.25)]
INSIDE = [(4.4, 13.25), (3.9, 12.4), (3.2, 11.3), (3.05, 10.4), (3.4, 9.4), (0, 9.0)]
BLUE, PALE, WHITE = 0x2C55A0, 0x7C96D2, 0xECEEF0


def painting(n, c, r):
    m = n.math
    blue, pale, white = rgb(BLUE), rgb(PALE), rgb(WHITE)
    xyz = n.new("SeparateXYZ", {0: n.pos}).outputs
    a, h = m("ARCTAN2", xyz[1], xyz[0]), m("DIVIDE", xyz[2], T)
    # -1 to 1 across each of k repeats round the vase.
    across = lambda k, shift=0.0: m("SUBTRACT", m("MULTIPLY", m("FRACT", m("ADD", m("MULTIPLY", a, k / TAU), shift)), 2.0), 1.0)
    soft = 0.035
    over = lambda v, edge: n.ramp(m("SUBTRACT", v, edge), -soft, soft)
    under = lambda v, edge: m("SUBTRACT", 1.0, over(v, edge))
    both = lambda p, q: m("MULTIPLY", p, q)
    hyp = lambda p, q: m("SQRT", m("ADD", m("MULTIPLY", p, p), m("MULTIPLY", q, q)))
    near = lambda v, at, w: under(m("ABSOLUTE", m("SUBTRACT", v, at)), w)

    # Petals round the foot, pale with a white edge on blue.
    u = m("ABSOLUTE", across(8))
    t = m("DIVIDE", m("SUBTRACT", h, 0.95), 2.05)
    w = m("MULTIPLY", m("SQRT", m("MAXIMUM", m("SUBTRACT", 1.0, m("MULTIPLY", t, t)), 0.0)), 0.86)
    petals = n.mix(under(u, w), blue, n.mix(under(u, m("SUBTRACT", w, 0.22)), white, pale))

    # A flower in a round frame, four times, and scrolls between.
    x, y = m("MULTIPLY", across(4), 3.6), m("MULTIPLY", m("SUBTRACT", h, 5.45), T)
    d, turn = hyp(x, y), m("ARCTAN2", y, x)
    curl = m("ADD", m("SINE", m("MULTIPLY", x, 3.1)), m("COSINE", m("ADD", m("MULTIPLY", y, 2.4), x)))
    field = n.mix(over(curl, 0.75), white, n.mix(over(curl, 1.08), pale, blue))
    reach = m("ADD", m("MULTIPLY", m("ABSOLUTE", m("COSINE", m("MULTIPLY", turn, 2.5))), 0.95), 0.95)
    flower = n.mix(under(d, reach), white, n.mix(under(d, m("SUBTRACT", reach, 0.4)), blue, pale))
    flower = n.mix(under(d, 0.5), flower, blue)
    flower = n.mix(over(d, 2.45), flower, blue)
    body = n.mix(under(d, 2.9), field, flower)

    # Pearls on the shoulder.
    d = hyp(m("MULTIPLY", across(12), 1.2), m("MULTIPLY", m("SUBTRACT", h, 8.72), T))
    pearls = n.mix(under(d, 0.95), white, n.mix(under(d, 0.72), blue, n.mix(under(d, 0.4), pale, blue)))

    # Lappets up the neck with a dot over each.
    u = across(10)
    t = m("DIVIDE", m("SUBTRACT", h, 9.6), 3.1)
    leaf = under(t, m("MULTIPLY", m("SUBTRACT", 1.0, m("ABSOLUTE", u)), 0.5))
    dot = under(hyp(m("MULTIPLY", u, 1.4), m("MULTIPLY", m("SUBTRACT", t, 0.72), 3.4)), 0.38)
    neck = n.mix(dot, n.mix(leaf, white, pale), blue)

    c = n.mix(over(h, 3.0), petals, n.mix(over(h, 7.95), body, n.mix(over(h, 9.6), pearls, neck)))
    c = n.mix(under(h, 0.95), c, blue)
    for at in (3.0, 7.95, 9.5):
        c = n.mix(near(h, at, 0.13), c, blue)
    return c, r, None


def vase():
    R = "porcelain-vase"
    glaze = coat(f"{R}.glaze.paint", WHITE, 0.12, bevel=0.06, custom=painting)
    gilt = metal(f"{R}.gilt.trim", 0xD0A850, 0.26, 0x6A4A18)
    white = coat(f"{R}.inside.paint", 0xD9DCDD, 0.2, grime=(0x6E7880, 0.6), bevel=0)
    m = Prop()
    outline = [*OUTSIDE, *LIP, *INSIDE]
    lip, inside = len(OUTSIDE) + 1, len(OUTSIDE) + len(LIP) + 1
    m.turned([(r, z * T) for r, z in outline], lambda k: gilt if k <= 1 or lip <= k < inside else white if k >= inside else glaze, 24)
    finish(m, size=1024, angle=70)


USES = ["statue_parts.py"]
MODELS = {
    "porcelain-vase": prop(vase, ["06F17"], ["back", "inside"]),
}
