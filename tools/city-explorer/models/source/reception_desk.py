"""A blue two-tile reception desk with a keyboard tray.

Each half is its own piece, because a few rooms hold a half without its partner.
The right half has its back to the north and an arm down the east side; the left
half is its mirror."""

from counter_parts import *

USES = ["counter_parts.py"]
OUTER = [(-12, -12), (-2, -12), (5, -12), (10.5, -12), (12, -10.5), (12, 2), (12, 12)]
INNER = [(-12, -6), (-2, -6), (3, -5), (6.5, -3), (8, -1.2), (9.5, 3), (9.5, 12)]


def half(name, mirror):
    look = Look(name)
    panel = look("panel.paint", 0x00289A, 0.36)
    post = look("post.paint", 0x0C1879, 0.36)
    band = look("band.trim", 0x696130, 0.38, 0.35)
    top = look("top.paint", 0xB6B6B6, 0.34)
    tray = look("tray.plate", 0x828282, 0.5)
    board = look("keyboard.dark", 0x616161, 0.6)
    key = look("key.paint", 0x9EA69E, 0.55)
    paper = look("paper.paint", 0xEFEFEF, 0.8)
    m = Prop(name, joins="w", mirror=mirror)

    def ring(profile):
        """Points a true distance in from one side of the desk toward the other."""
        rings = []
        for a, b in zip(OUTER, INNER):
            size = math.dist(a, b)
            way = [(q - p) / size for p, q in zip(a, b)]
            rings.append([tuple(v + d * w for v, w in zip(b, [-w for w in way])) + (z,) if near else
                          tuple(v + d * w for v, w in zip(a, way)) + (z,) for d, z, near in profile])
        return rings

    m.loft(ring([(0.35, 0, 1), (0.35, 0, 0), (0.35, 8, 0), (0.35, 8, 1)]), lambda j, i: post if j == 1 and i == 3 else panel, panel)
    for z, Z in ((0, 0.8), (6.8, 8)):
        m.loft(ring([(0.6, z, 0), (0.1, z, 0), (0.1, Z, 0), (0.6, Z, 0)]), band, bevel=0.1)
    m.loft(ring([(0, 7.95, 1), (0, 7.95, 0), (0, 8.55, 0), (0, 8.55, 1)]), top, bevel=0.2)

    # The tray hangs from the inner side and slopes to the clerk.
    drop = lambda y: 8.25 - (y + 6.4) * 0.1

    def slab(x, X, y, Y, h, H, mat, bevel=0.0):
        m.extrude([(y, drop(y) + h), (Y, drop(Y) + h), (Y, drop(Y) + H), (y, drop(y) + H)], "x", x, X, mat, bevel)

    slab(-12, 3.5, -6.4, 0.8, -0.7, 0, tray, 0.12)
    slab(-12, 3.5, 0.45, 0.8, -0.2, 0.22, tray, 0.08)
    m.extrude([(-6.2, 4.6), (-6.2, 7.7), (-0.6, 7.1), (-0.6, 6.7)], "x", 1.6, 2.2, tray)
    slab(-12, -4.2, -5.6, -0.2, -0.05, 0.34, board, 0.1)

    def cap(x, X, y, Y):
        rise = lambda d, h: [(p, q, drop(q) + h) for p, q in outline((x + (d if x > -12 else 0), y + d, X - d, Y - d))]
        m.loft([rise(0, 0.3), rise(0.14, 0.66)], key)

    for row in range(3):
        for i in range(5):
            x = -11.9 + i * 1.5
            cap(x, x + 1.28, -5.3 + row * 1.22, -4.27 + row * 1.22)
    # The space bar carries on into the other half.
    cap(-12, -8.9, -1.64, -0.6)
    for x in (-8.68, -7.18, -5.9):
        cap(x, x + 1.28 if x < -6 else -4.6, -1.64, -0.6)
    slab(-3.2, 2.6, -5.4, -0.4, -0.05, 0.14, paper)
    slab(-3.0, 2.8, -5.2, -0.2, 0.14, 0.24, paper)
    m.finish()


HIDDEN = "the underside of the tray and its bracket"
MODELS = {
    "reception-desk-right": entry(lambda: half("reception-desk-right", False), "06F28 06F79 06F77 08F54 06F82", HIDDEN),
    "reception-desk-left": entry(lambda: half("reception-desk-left", True), "06F96 06F27 08F57 06F78 08F55 06F83", HIDDEN),
}
