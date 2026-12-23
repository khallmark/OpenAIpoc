"""A grand piano over five tiles, its lid propped open. The far side, the tail leg
and the underside are inferred. The case has to fit under one storey, so the lid
opens less than on a real piano."""

from film_parts import *

USES = ["film_parts.py"]
LOW, RIM, SLOPE = 8.0, 12.4, 0.143

# The outline from the tail to the keyboard as (y, straight side, bent side). The bent
# side stays out of the tile beside the tail, which holds no part of the piano.
SIDES = [(12.6, 9.5, 13.5), (13, 6.6, 16.2), (14, 4.4, 18.6), (16, 2.6, 20.8), (19, 1.5, 22.4), (23, 1.2, 23.4), (27, 1.2, 25), (31, 1.2, 27.4), (35, 1.2, 30.2),
         (39, 1.2, 33.2), (42, 1.2, 36.2), (45, 1.2, 39.6), (48, 1.2, 42.8), (51, 1.2, 45.2), (54, 1.2, 46.4), (57, 1.2, 46.8)]


def inset(points, d):
    out = []
    for i, p in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        out.append((p[0] + (b[1] - a[1]) / n * d, p[1] - (b[0] - a[0]) / n * d))
    return out


def piano():
    s, pen = Stuff("film-grand-piano"), Pen("film-grand-piano", center=(24, 36))
    case = s.new("case", "paint", 0x241C1C, 0.12)
    edge = s.new("edge", "paint", 0x4A2A18, 0.22, custom=grain(0x2C160A, 1))
    under = s.new("under", "paint", 0x3A2212, 0.4, custom=grain(0x24140A, 1))
    board = s.new("board", "paint", 0xB08040, 0.35, custom=grain(0x8A5E2A, 1))
    gold = s.new("frame", "trim", 0xCFA050, 0.3, 0.9)
    outer = [(a, y) for y, a, _ in SIDES] + [(b, y) for y, _, b in reversed(SIDES)]
    n, half = len(outer), len(outer) // 2
    inner = inset(outer, 1.1)
    inner[half - 1], inner[half] = (2.3, 57), (45.7, 57)  # the ends at the keyboard are square

    def strips(points, z, inside_, mat):
        pen.part()
        for i in range(1, half):
            q = [(*p, z(p)) for p in (points[i - 1], points[i], points[n - 1 - i], points[n - i])]
            m = middle(q)
            pen.face(q, (m[0], m[1], m[2] + inside_), mat)

    def into(a, b):
        m = math.hypot(b[0] - a[0], b[1] - a[1])
        return (b[1] - a[1]) / m, (a[0] - b[0]) / m

    # The case: a bent rim round a bed with the sounding board and strings.
    pen.part()
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = outer[i], outer[j], inner[j], inner[i]
        x, y = into(a, b)
        wall = ((a[0] + b[0]) / 2 + x * 0.4, (a[1] + b[1]) / 2 + y * 0.4, LOW + 2)
        lining = ((c[0] + d[0]) / 2 - x * 0.4, (c[1] + d[1]) / 2 - y * 0.4, LOW + 3)
        pen.face([(*a, LOW), (*b, LOW), (*b, RIM - 0.15), (*a, RIM - 0.15)], wall, case)
        pen.face([(*a, RIM - 0.15), (*b, RIM - 0.15), (*c, RIM), (*d, RIM)], wall, edge)
        if i != half - 1:
            pen.face([(*d, 10), (*c, 10), (*c, RIM), (*d, RIM)], lining, edge)
    strips(outer, lambda p: LOW, 5, under)
    strips(inner, lambda p: 10, -5, board)
    # The iron frame crosses the board, with the strings fanned over it.
    for i in range(16):
        x = 4.6 + i * 2.5
        end = max([15.5, *(y + 2.5 for y, _, b in SIDES if b < x + 3)])
        pen.rod([(x, end, 10.9), (x + 0.4, 54, 10.9)], 0.09, s.chrome, 3, caps=False)
    for x, y in ((8, 17), (20, 24), (30, 37)):
        pen.rod([(x, y, 10.6), (x + 2, 54, 10.6)], 0.6, gold, 4)
    pen.box((3, 52.6, 10), (45.5, 54.4, 11.5), gold, 0.2)

    # The key bed with its cheeks, white keys and black keys.
    pen.box((1.2, 57, 7.4), (46.8, 71.4, 9), case, 0.25)
    pen.box((1.2, 70, 8.9), (46.8, 71.5, 9.6), case, 0.2)
    for x, X in ((1.2, 3.6), (44.4, 46.8)):
        pen.box((x, 57, 8.9), (X, 70.2, 11.6), case, 0.5)
    pen.box((1.4, 56.4, 9), (46.6, 59.6, RIM - 0.05), case, 0.25)
    gaps = 40.8 / 28

    def keys(nn, c, r):
        x, y, _ = xyz(nn)[:3]
        u = nn.math("FRACT", nn.math("DIVIDE", nn.math("ADD", x, 24 - 3.6), gaps))
        line = nn.math("LESS_THAN", nn.math("ABSOLUTE", nn.math("SUBTRACT", u, 0.5)), 0.455)
        return nn.mix(line, rgb(0x55504A), c), r, (line, 0.06)
    pen.box((3.6, 62, 8.9), (44.4, 69.6, 9.75), s.new("keys", "paint", 0xEFEFE8, 0.22, custom=keys), 0.12)
    for i in range(1, 28):
        if i % 7 in (0, 3):
            continue
        x = 3.6 + i * gaps
        ring = lambda z, e: [(x - 0.42 + e, 61.9, z), (x + 0.42 - e, 61.9, z), (x + 0.42 - e, 66.6 - e * 3, z), (x - 0.42 + e, 66.6 - e * 3, z)]
        pen.loft([ring(9.7, 0), ring(10.3, 0.1)], s.black, caps=(False, True))
    pen.box((3.4, 59.4, 9), (44.6, 62.05, 10.9), case, 0.15)
    # The music desk and two sheets.
    with pen.within(lambda p: (p[0], 59 - (p[2] - 12.4) * 0.45 + p[1], p[2])):
        pen.box((9, -0.2, 12.2), (37, 0.15, 15.6), edge, 0.1)
        pen.box((8.4, -0.2, 12.2), (37.6, 1, 12.6), edge)
        for x in (11, 24.2):
            pen.box((x, 0.2, 12.6), (x + 10.5, 0.32, 17.2), s.new("paper", "paint", 0xEFEDE4, 0.8, custom=staves))

    # A blue cloth lies folded beside the sheets and hangs over the front.
    cloth = s.new("cloth", "suit", 0x4D8ADB, 0.85, custom=woven)
    pen.box((37.9, 52.4, RIM - 0.1), (45.4, 60, RIM + 0.45), cloth, 0.2)
    pen.box((38.1, 59.5, 10.2), (45.2, 60.05, RIM + 0.3), cloth, 0.2)

    # The lid climbs from its hinge on the straight side. Its top has a paler panel.
    lid = [(max(0.6, x), min(57, y)) for x, y in inset(outer, -0.35)]
    t = 0.5
    put = lambda p, h: (1 + (p[0] - 1) * 0.969, p[1], RIM + 0.35 + (p[0] - 1) * SLOPE + h)
    pen.part()
    for i in range(n):
        a, b = lid[i], lid[(i + 1) % n]
        x, y = into(a, b)
        pen.face([put(a, 0), put(b, 0), put(b, t), put(a, t)], put(((a[0] + b[0]) / 2 + x * 0.3, (a[1] + b[1]) / 2 + y * 0.3), t / 2), case)
    for h, side, mat in ((0, 6, under), (t, -6, case)):
        for i in range(1, half):
            q = [put(p, h) for p in (lid[i - 1], lid[i], lid[n - 1 - i], lid[n - i])]
            m = middle(q)
            pen.face(q, (m[0], m[1], m[2] + side), mat)
    panel, inlay = inset(lid, 3), s.new("panel", "paint", 0x6E6A68, 0.18)
    panel[half - 2:half + 2] = (3.85, 53), (3.85, 54), (43.7, 54), (43.2, 53.2)  # square at the keyboard
    pen.part()
    for i in range(1, half):
        q = [put(p, t + 0.06) for p in (panel[i - 1], panel[i], panel[n - 1 - i], panel[n - i])]
        m = middle(q)
        pen.face(q, (m[0], m[1], m[2] - 6), inlay)
    for y in (22, 38, 53):
        pen.rod([(1, y - 1.2, RIM + 0.2), (1, y + 1.2, RIM + 0.2)], 0.35, s.brass, 6)
    pen.rod([(43, 51.5, RIM - 0.4), put((38.5, 51), 0.05)], 0.36, s.brass, 6)

    # Three turned legs on brass wheels, and the pedals.
    for x, y in ((6, 62), (42, 62), (11.5, 19)):
        pen.turn([(0, 3.4), (1.1, 3.5), (1.5, 3.8), (1.1, 4.2), (1.7, 6.6), (1.5, 7.2), (2.1, 7.5), (2.1, 8.1), (0, 8.12)], case, at=(x, y), sides=14)
        pen.rod([(x - 0.5, y, 2.72), (x + 0.5, y, 2.72)], 1.17, s.brass, 12)
    for x in (22.4, 25.6):
        pen.rod([(x, 59, 8), (x, 59.6, 3.6)], 0.35, s.brass, 6)
    pen.box((20.8, 58.4, 3.1), (27.2, 60.8, 4), case, 0.2)
    for x in (22.2, 24, 25.8):
        pen.box((x - 0.45, 60.6, 3.1), (x + 0.45, 63.2, 3.45), s.brass, 0.1)
    finish(pen, 1024)


def staves(n, c, r):
    """Five-line staves on the sheets, too small to read."""
    z = xyz(n)[2]
    v = n.math("FRACT", n.math("MULTIPLY", z, 0.62))
    line = n.math("LESS_THAN", n.math("FRACT", n.math("MULTIPLY", v, 8.0)), 0.3)
    return n.mix(n.math("MULTIPLY", n.math("MULTIPLY", line, n.math("LESS_THAN", v, 0.62)), 0.45), c, rgb(0x6A665E)), r, None


MODELS = {"film-grand-piano": prop(piano, 195, 196, 197, 198, 199, inferred=["straight side", "tail leg", "underside"])}
