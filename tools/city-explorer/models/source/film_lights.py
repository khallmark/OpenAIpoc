"""The studio's lights: a boxy lamp with red barn doors, a round one with amber
doors, and one tile of a truss with a green spotlight. The lamps' sprites are taller
than a storey, so their poles are shorter here. Their backs are inferred."""

from film_parts import *

USES = ["film_parts.py"]


def doors(pen, y, out, sides, outer, inner):
    """Barn doors hinged at `out` from the lens axis: (turn round it, opening, widths, length)."""
    for turn, spread, wide, far, long in sides:
        a, b = math.radians(turn), math.radians(spread)

        def move(p):
            u, v, w = p
            r, f = out + v * sin(b) + w * cos(b), y + v * cos(b) - w * sin(b)
            return r * cos(a) - u * sin(a), f, up(r * sin(a) + u * cos(a))
        with pen.within(move):
            edge = [(-wide, 0), (wide, 0), (far, long), (-far, long)]
            pen.loft([[(*p, w) for p in edge] for w in (0, 0.24)], lambda band, side: outer, caps=(False, True))
            pen.face([(*p, 0) for p in edge], (0, long / 2, 1), inner)


def lens(pen, s, y, r):
    pen.spin([(r + 0.5, y - 0.5), (r + 0.5, y), (r - 0.1, y - 0.3)], s.black, sides=12)
    pen.spin([(r - 0.1, y - 0.3), (0, y + 0.18)], s.glow("lamp", 0xF7DB75, 1.6), sides=12)


def boxy():
    s, pen = Stuff("film-lamp-boxy"), Pen("film-lamp-boxy", center=(0, 0), floor=0)
    red = s.new("door", "paint", 0xC4200E, 0.42)
    lit = s.new("inside", "paint", 0xC05A24, 0.5)
    stand(pen, s.steel, s.rubber, reach=9.2, hub=3.1, top=10.6)
    # A fork holds the head by two knobs.
    pen.rod([(-4.1, 0, 13), (-4.1, 0, 10.8), (4.1, 0, 10.8), (4.1, 0, 13)], 0.42, s.steel, 4, caps=False)
    for x in (-1, 1):
        pen.rod([(x * 3.4, 0, 13), (x * 4.9, 0, 13)], 0.85, s.black, 8)
    with pen.tip((0, 13), -12):
        ring = lambda y, w, h, r: [(a, y, up(b)) for a, b in oblong(w, h, r, 1)]
        pen.loft([ring(-4.4, 2.2, 2.1, 0.8), ring(-3.4, 3.4, 3.3, 0.9), ring(2.2, 3.4, 3.3, 0.6)], s.black)
        for y in (-1.6,):
            pen.rim([ring(y, 3.35, 3.25, 0.8), ring(y, 3.7, 3.6, 0.8), ring(y + 0.6, 3.7, 3.6, 0.8), ring(y + 0.6, 3.35, 3.25, 0.8)], s.iron)
        square = lambda y, w, h: [(a, y, up(b)) for a, b in ((-w, -h), (w, -h), (w, h), (-w, h))]
        pen.rim([square(2, 3.3, 3.2), square(2, 3.9, 3.8), square(2.9, 3.9, 3.8), square(2.9, 2.8, 2.7), square(2.3, 2.8, 2.7)], red)
        lens(pen, s, 2.9, 2.4)
        pen.rod([(-1.2, -4.2, up(1)), (-1.2, -5.4, up(1)), (1.2, -5.4, up(1)), (1.2, -4.2, up(1))], 0.25, s.steel, 4)
        doors(pen, 2.9, 3.6, [(0, 68, 3.2, 2.9, 4.6), (180, 68, 3.2, 2.9, 4.6), (90, 50, 3.1, 3.6, 3.4), (270, 42, 3.1, 2.8, 5)], red, lit)
    finish(pen)


def round_():
    s, pen = Stuff("film-lamp-round"), Pen("film-lamp-round", center=(0, 0), floor=0)
    can = s.new("can", "plate", 0x4A4A4C, 0.42, 0.5)
    amber = s.new("door", "paint", 0xBA6128, 0.45)
    lit = s.new("inside", "paint", 0xD08A2A, 0.5)
    stand(pen, s.steel, s.rubber, reach=8.2, hub=3, top=11.6, turn=40)
    pen.box((-0.8, -0.8, 11.3), (0.8, 0.8, 12.6), s.black, 0.15)
    with pen.tip((0, 13.6), -38):
        pen.spin([(0, -3.9), (2, -3.5), (3.2, -1.7), (3.35, 1.4)], can, sides=12)
        for y in (-0.7,):
            pen.spin([(3.2, y), (3.75, y + 0.1), (3.75, y + 0.5), (3.2, y + 0.6)], s.iron, sides=12)
        ring = lambda y, r: [(a, y, up(b)) for a, b in circle(r, 12)]
        pen.rim([ring(1.3, 3.2), ring(1.3, 3.8), ring(2, 3.8), ring(2, 2.9)], amber)
        lens(pen, s, 2, 2.5)
        doors(pen, 2, 3.4, [(0, 62, 2.5, 3, 4.4), (180, 62, 2.5, 3, 4.4), (90, 55, 2.5, 2.9, 3), (270, 28, 2.5, 2.7, 4.6)], amber, lit)
    finish(pen)


def truss():
    """One room holds 80 of these, so each part has few sides.
    It hangs clear of the walls, which are 2 to 3 units thick."""
    s, pen = Stuff("film-truss-spotlight"), Pen("film-truss-spotlight")
    green = s.new("can", "paint", 0x349251, 0.4)
    for z in (11.7, 5.7):
        pen.rod([(3.4, 0, z), (3.4, 24, z)], 0.65, s.steel, 4, caps=False)
    for y in (6, 18):
        pen.rod([(3.4, y, 5.7), (3.4, y, 11.7)], 0.4, s.iron, 3, caps=False)
    pen.rod([(3.4, 8, 11.7), (6, 7, 7.2)], 0.35, s.steel, 3, caps=False)
    # The can: a pale back, a green barrel and a lit gel, tipped outward.
    ring = lambda z, r: [(6.7 + a + (7.2 - z) * 0.35, 6.8 + b, z) for a, b in circle(r, 6)]
    pen.loft([ring(4.4, 2), ring(8.6, 1.8), ring(9.8, 0.9)], lambda band, side: (s.white if band else s.glow("gel", 0x65C3AA, 1.0)) if side < 0 else s.white if band else green)
    finish(pen, 256)


MODELS = {
    "film-lamp-round": prop(round_, 225, 229, inferred=["back of the can"]),
    "film-lamp-boxy": prop(boxy, 235, 236, inferred=["back of the head"]),
    "film-truss-spotlight": prop(truss, 200),
}
