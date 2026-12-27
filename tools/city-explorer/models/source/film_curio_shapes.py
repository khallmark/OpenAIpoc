"""Five curios of the prop store with the size and proportions of their sprites.
They replace the first versions in film_curios.py, which keeps the other six."""

import film_curios
from film_curios import BOTH, arm
from film_parts import *

USES = ["film_curios.py", "film_parts.py"]


def satellite(pen, s):
    """A model satellite: a body in gold foil between two broad blue solar panels, with a dish in front."""
    foil = s.new("foil", "trim", 0xCBAA2C, 0.28, 0.9, custom=lambda n, c, r: (c, r, (n.noise(2.2, 4), 0.1)))
    cell, dish = s.new("cell", "visor", 0x758ECF, 0.15, 0.3), s.new("dish", "plate", 0xEFEFEF, 0.35)
    with pen.at((0, 0, 2.2)):
        pen.box((-4.6, -1.9, -1.5), (3.6, 1.9, 1.5), foil, 0.5)
        for y in BOTH:
            pen.rod([(0, y * 1.6, 0), (0, y * 2.8, 0)], 0.7, foil, 6)
            a, b = sorted((y * 2.6, y * 11))
            pen.box((-6.6, a, -0.9), (6.6, b, 0.5), foil, 0.3)
            for i in range(3):
                for j in range(2):
                    a, b = sorted((y * (3 + j * 3.9), y * (6.7 + j * 3.9)))
                    pen.box((-6.2 + i * 4.2, a, 0.45), (-2.2 + i * 4.2, b, 0.65), cell)
            for x in BOTH:
                pen.rod([(x * 5, y * 7, -2.2), (x * 5, y * 7, -0.8)], 0.6, foil, 6)
        # The dish looks along +x, away from the body.
        with pen.within(lambda p: (3.4 + p[2] * TALL, p[1], 0.2 - up(p[0]))):
            pen.turn([(0, 0), (0.4, 0.05), (0.4, up(0.8)), (1.6, up(1.1)), (2.8, up(2.1)), (2.6, up(2.2)), (1.4, up(1.4)), (0, up(1.15))], dish, sides=14)
            pen.rod([(0, 0, up(1.1)), (0, 0, up(2.6))], 0.18, s.steel, 5)
            pen.bead((0, 0, up(2.6)), 0.4, s.steel, 6, 4)


def airliner(pen, s):
    """A white airliner over a long wooden plank. The plank follows the tile, and the plane is turned from it."""
    wood, white = s.new("wood", "paint", 0x7E4A2E, 0.45, custom=grain(0x4A2A18)), s.new("skin", "paint", 0xEFEFEF, 0.25)
    pale, glass = s.new("engine", "trim", 0xBEBEBE, 0.3, 0.6), s.new("glass", "visor", 0x34344D, 0.08)
    pen.box((-3, -1.3, 0), (10.1, 2.1, 0.7), wood, 0.25)
    pen.rod([(0.4, 0.2, 0.6), (0, 0, 1.8)], [0.6, 0.45], wood, 6)
    with pen.at((0, 0, 1.9), -20), pen.within(lambda p: (p[0], p[1], p[2] - p[0] * 0.05)):
        ring = lambda x, r, h=0: [(x, a, h + up(b)) for a, b in circle(r, 12)]
        pen.loft([ring(-10.6, 0.15, -0.1), ring(-10.3, 0.5, -0.05), ring(-9.6, 0.88), ring(-8.4, 1.15), ring(4.5, 1.15), ring(8, 0.7, 0.25), ring(10, 0.2, 0.45)], white)
        foil = lambda a, b, y, z, t: [(a, y, z), (a + (b - a) * 0.3, y, z - t / 2), (b, y, z), (a + (b - a) * 0.3, y, z + t / 2)]
        for y in BOTH:
            pen.loft([foil(-3.6, 1, y * 0.7, -0.2, 0.36), foil(-1, 2.2, y * 5, 0.05, 0.24), foil(1.8, 3.4, y * 9.8, 0.4, 0.12)], white)
            pen.loft([foil(6.8, 9.2, y * 0.3, 0.35, 0.2), foil(8.8, 10, y * 3.8, 0.5, 0.1)], white)
            pen.rod([(-2.6, y * 4, -0.4), (-2.3, y * 4, -0.4), (0.4, y * 4, -0.4)], [0.48, 0.58, 0.36], pale, 8)
            pen.box((-1.6, y * 4 - 0.1, -0.3), (0.2, y * 4 + 0.1, 0.1), white)
        fin = lambda a, b, z, t: [(a, 0, z), (a + (b - a) * 0.3, -t, z), (b, 0, z), (a + (b - a) * 0.3, t, z)]
        pen.loft([fin(6.2, 9.6, 0.4, 0.2), fin(9, 10.6, 3.1, 0.1)], white)
        pen.box((-9.75, -0.55, 0.22), (-9, 0.55, 0.5), glass, 0.1)


def star(pen, s):
    """A plump yellow star with a face, on two short legs."""
    yellow, shoe = s.new("star", "paint", 0xE8C41C, 0.4), s.new("shoe", "paint", 0xC78A20, 0.4)
    tip = lambda i: 2.3 if i % 2 else 3.9
    ring = lambda y, k: [(tip(i) * k * cos(pi / 2 + i * pi / 5), y, 3.6 + up(tip(i) * k * sin(pi / 2 + i * pi / 5))) for i in range(10)]
    pen.loft([ring(-1.5, 0.2), ring(-0.5, 0.92), ring(0, 1), ring(0.5, 0.92), ring(1.5, 0.2)], yellow)
    for x in BOTH:
        pen.rod([(x * 1.5, 0, 2.2), (x * 1.6, 0, 0.5)], 0.75, yellow, 8)
        pen.soft((x * 1.6 - 0.85, -0.8, 0), (x * 1.6 + 0.85, 1.5, 0.7), shoe, 0.55, 0.15)
        pen.bead((x * 0.75, 1.15, 4.05), 0.36, s.black, 6, 4)
    pen.rod([(-0.85, 1.2, 3.35), (0, 1.42, 3.05), (0.85, 1.2, 3.35)], 0.13, s.black, 4)


def bear(pen, s):
    """A stout seated blue bear with big gray ears, one arm held out."""
    plush = lambda n, c, r: (c, r, (n.noise(3.0, 3), 0.12))
    fur = s.new("fur", "hide", 0x456DCF, 0.9, custom=plush)
    pale, gray = s.new("muzzle", "hide", 0x4D8ADB, 0.9, custom=plush), s.new("ear", "hide", 0x515555, 0.9, custom=plush)
    pen.turn([(0, 0), (3.7, 0.1), (4.5, 1.4), (4.7, 3.2), (4.3, 5.2), (3.2, 6.8), (0, 7.4)], fur, at=(0, -0.8), sides=14, squash=(1, 0.88))
    pen.bead((0, 0.2, 9), (4.1, 3.7, 3.7), fur, 14, 8)
    pen.bead((0, 3.2, 8.3), (2.1, 1.6, 1.5), pale, 8, 5)
    pen.bead((0, 4.7, 8.6), 0.6, s.black, 6, 4)
    for x in BOTH:
        pen.bead((x * 3.7, -0.3, 10.9), (2.3, 1.2, 2.3), gray, 10, 6)
        pen.bead((x * 1.6, 3.35, 9.7), 0.48, s.black, 6, 4)
        arm(pen, [(x * 2.4, 0.6, 1.4, 2.2), (x * 3.5, 3.6, 1.15, 1.9), (x * 3.8, 5.8, 1.2, 1.6)], gray, 4, 8)
        pen.bead((x * 3.8, 6.6, 1.35), (1.7, 1, 2.1), pale, 8, 5)
    arm(pen, [(-3.4, 0.4, 5.9, 1.6), (-5.4, 3, 4.9, 1.35), (-5.7, 7.4, 5, 1.4)], pale, 4, 7)
    arm(pen, [(3.4, 0, 5.9, 1.6), (5.3, 0.9, 4.2, 1.35), (4.9, 3, 3, 1.2)], fur, 4, 7)


def wig(pen, s):
    """A sandy wig on a straight round block, as wide as a head."""
    skin = s.new("stand", "paint", 0xCFAA5D, 0.45)
    hair = s.new("hair", "suit", 0xBA9669, 0.7, custom=lambda n, c, r: (n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.0, 2, n.scaled([5, 5, 0.5])), 0.4, 0.65), 0.4), c, rgb(0x6A4E30)), r, (n.noise(1.0, 2, n.scaled([6, 6, 0.5])), 0.08)))
    pen.turn([(0, 0), (3.5, 0), (3.6, 0.2), (3.5, 3), (3.6, 6), (3.3, 8), (0, 9)], skin, sides=16)
    pen.bead((0, 0, 8.1), (4.3, 4.3, 3.3), hair, 14, 6)
    for i in range(14):
        a = i * TAU / 14 + 0.2
        c, d = cos(a), sin(a)
        low = 7 if d > 0.6 else 4.7 + (i % 3) * 0.5
        pen.rod([(c * 0.5, d * 0.5, 9.9), (c * 2.7, d * 2.7, 9.2), (c * 4.1, d * 4.1, 7.6), (c * 4.4, d * 4.4, low + 0.4), (c * 4.5, d * 4.5, low - 0.3)], [0.6, 1.2, 1.2, 0.95, 0.2], hair, 6)


SHAPES = (
    (241, "satellite", satellite, 0, (14, 12.8)), (242, "airliner", airliner, 0, (13.1, 14.3)), (243, "star", star, -45, (14.5, 14.8)),
    (246, "bear", bear, -10, (12, 12.5)), (247, "wig", wig, -45, (13, 15.5)))
MODELS = {f"film-curio-{name}": prop(film_curios.curio(f"film-curio-{name}", draw, yaw, at), tag, inferred=film_curios.HIDDEN) for tag, name, draw, yaw, at in SHAPES}
# build.py reads this file first, so each curio is built once.
for name in MODELS:
    film_curios.MODELS.pop(name)
