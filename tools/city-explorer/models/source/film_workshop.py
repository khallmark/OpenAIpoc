"""A prop maker's bench with a cluttered white top, and a cot with a ribbed
footboard. They stand in rows end to end. The sprites hide the backs, which are plain."""

from film_parts import *

USES = ["film_parts.py"]


def bench():
    s, pen = Stuff("film-prop-bench"), Pen("film-prop-bench")
    side = s.new("side", "plate", 0x616569, 0.5, 0.2)
    rib = s.new("rib", "plate", 0x8E8E8E, 0.45, 0.2)
    drawer = s.new("drawer", "paint", 0x3A4344, 0.45)
    top = s.new("top", "paint", 0xD8DBD6, 0.35)
    paint = lambda name, color: s.new(name, "paint", color, 0.55)
    box = pen.box
    box((1, 0.05, 2.8), (2, 23.4, 10), side)
    box((1.9, 0.05, 2.8), (22.6, 0.8, 10), side)
    box((1.6, 0.5, 2), (22, 23.3, 3), s.black)
    box((0.02, 0.02, 10), (23.98, 23.98, 10.7), top, 0.12)
    # The end is ribbed, with a dark panel of switches.
    box((1.9, 22.8, 2.8), (22.8, 23.4, 10), side)
    for i in (0, 1, 2, 3, 7):
        box((1.4 + i * 2.75, 23.3, 2.6), (2.9 + i * 2.75, 23.85, 9.6), rib, 0.1)
    box((13, 23.2, 3.6), (20.4, 23.7, 8.4), s.black, 0.1)
    for x in (14.6, 18):
        box((x, 23.6, 5), (x + 1.2, 23.88, 6.2), paint("amber", 0xD08A2A), 0.06)
    # Open shelves and drawers face the room.
    box((2, 0.8, 6), (22.6, 22.8, 6.5), side)
    for y in (0.05, 8, 15.4, 23):
        box((21.6, y, 2.8), (22.8, min(23.38, y + 0.8), 9.98), side)
    for y, Y, z, Z in ((0.9, 7.8, 7.7, 9.8), (8.9, 15.2, 7.7, 9.8), (16.3, 22.8, 3.2, 5.7), (0.9, 7.8, 3.2, 4.3)):
        box((4, y, z), (23.2, Y, Z), drawer, 0.1)
        m, h = (y + Y) / 2, (z + Z) / 2
        pen.rod([(23.1, m - 1.2, h), (23.65, m - 1.1, h), (23.65, m + 1.1, h), (23.1, m + 1.2, h)], 0.16, s.chrome, 3, caps=False)
    for y, Y, z, Z, ink in ((17, 21.6, 6.5, 8.6, rib), (9.4, 12, 3, 5, s.steel), (12.4, 14.8, 3, 4.4, rib), (1.4, 4, 4.3, 5.6, s.steel)):
        box((12, y, z), (21.4, Y, Z), ink)
    # Clutter: a framed picture, paper, a black bag, color swatches and two gauges.
    with pen.at((11, 13, 10.7), 8):
        box((-3.2, -2.6, 0), (3.2, 2.6, 0.35), s.brass, 0.12)
        box((-2.4, -1.8, 0.3), (2.4, 1.8, 0.42), paint("picture", 0x614128))
    with pen.at((15.6, 7.4, 10.7), -12):
        box((-2.4, -3.2, -0.05), (2.4, 3.2, 0.08), s.white)
    pen.loft([[(12.4 + a * 1.1, 2.8 + b * 0.9, 10.68 + z) for a, b in circle(r, 10)] for z, r in ((0, 1.9), (0.7, 2.1), (1.4, 1.4), (1.8, 0.6))], s.leather)
    for i, (name, color) in enumerate((("blue", 0x2861D3), ("teal", 0x38AA9A), ("sky", 0x4D8ADB), ("amber", 0xD08A2A))):
        box((19.2, 2 + i * 1.9, 10.65), (22, 3.6 + i * 1.9, 10.86), paint(name, color))
    for x, y in ((2.6, 8), (3.2, 15.4)):
        pen.rod([(x, y, 10.6), (x, y, 12.6)], 0.25, s.chrome, 6)
        pen.bead((x, y, 13), 0.95, s.chrome, 8, 4)
    pen.turn([(1.1, 10.68), (1.25, 12.2), (1.05, 12.2), (0.9, 11), (0, 10.95)], s.steel, at=(6.4, 20), sides=8)
    finish(pen)


def cot():
    s, pen = Stuff("film-cot"), Pen("film-cot")
    side = s.new("side", "plate", 0x616569, 0.45, 0.3)
    rib = s.new("rib", "plate", 0x8E8E8E, 0.4, 0.3)
    wood = s.new("wood", "paint", 0x4A2C1C, 0.5, custom=grain(0x2A160C, 1))
    cloth = s.new("cloth", "suit", 0x6A6E72, 0.9, custom=woven)
    pale = s.new("headboard", "paint", 0xC7CBC7, 0.4)
    for x in (2.4, 21.6):
        for y in (2.6, 18):
            pen.box((x - 1.1, y - 1.1, 2), (x + 1.1, y + 1.1, 4.2), s.black, 0.15)
    for x in (1, 21.6):
        pen.box((x, 1.4, 3.8), (x + 1.4, 21.45, 6), wood, 0.15)
    pen.box((2.2, 1.4, 3.8), (22.2, 2.6, 5.4), wood)
    # A quilted mattress: five padded rolls.
    for i in range(5):
        y = 1.6 + i * 3.7
        ring = lambda z, e: [(2.2 + e, y + e, z), (21.8 - e, y + e, z), (21.8 - e, y + 3.7 - e, z), (2.2 + e, y + 3.7 - e, z)]
        pen.loft([ring(5.1, 0), ring(6.2, 0), ring(6.55, 0.3), ring(6.8, 0.95)], cloth)
    # A pale headboard with a gap below it.
    pen.box((0.4, 0.1, 7.5), (23.6, 1.4, 9.9), pale, 0.2)
    for x in (0.6, 21.8):
        pen.box((x, 0.2, 2), (x + 1.6, 1.2, 7.6), side)
    # The footboard rises to an arch, with an oval mirror and a yellow lamp.
    crest = lambda x: 9.4 + 2.6 * math.exp(-(((x - 8) / 5.5) ** 2))
    n = 12
    for i in range(n):
        x = 0.4 + i * 23.2 / n
        X = x + 23.2 / n
        ring = lambda y, d: [(x + d, y, 2), (X - d, y, 2), (X - d, y, crest(X) - d), (x + d, y, crest(x) - d)]
        pen.loft([ring(21.4, 0), ring(23.3, 0), ring(23.7, 0.35)], rib if i % 2 else side)
    with pen.within(lambda p: (7.8 + p[0], 23.6 + p[2] * TALL, 8.1 + p[1] / TALL)):
        pen.turn([(4, 0), (4, up(0.35)), (3.4, up(0.35)), (3.4, up(0.2)), (0, up(0.2))], lambda band: s.chrome if band < 3 else s.new("mirror", "visor", 0x4A5A62, 0.05, 0.9), sides=20, squash=(0.85, 1))
    pen.turn([(0, 9.95), (1.5, 10), (1.7, 10.2), (1.2, 11.6), (0.6, 12.4), (0, 12.5)], s.glow("lamp", 0xF0B040, 1.2), at=(16, 22), sides=12)
    pen.box((14.4, 20.8, 9.2), (17.6, 23.2, 10), s.black, 0.15)
    finish(pen)


MODELS = {
    "film-prop-bench": prop(bench, 207, inferred=["back"]),
    "film-cot": prop(cot, 206, inferred=["headboard", "underside"]),
}
