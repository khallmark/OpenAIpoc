"""Eleven curios from the prop store. The sprites are 10 to 35 pixels wide, so what each
one stands for is a best reading, and the comment on each says what it is. Each file
keeps the place and the turn its sprite has within the tile."""

from film_parts import *

USES = ["film_parts.py"]
BOTH = (-1, 1)


def arm(pen, knots, mat, count=4, sides=6):
    pen.limb(knots, count, mat, sides)


def soldier(pen, s):
    """A blue tin soldier in a peaked cap, with a gray belt."""
    coat, trousers, sky = s.new("coat", "suit", 0x456DCF, 0.35), s.new("boots", "paint", 0x344171, 0.4), s.new("face", "paint", 0x4D8ADB, 0.4)
    belt = s.new("belt", "plate", 0x515555, 0.4)
    for x in BOTH:
        pen.box((x * 1.7 - 1.3, -1.4, 0), (x * 1.7 + 1.3, 2.6, 1.1), trousers, 0.35)
        pen.rod([(x * 1.6, 0, 0.9), (x * 1.5, 0, 2.6), (x * 1.3, 0, 4.7)], [1.25, 1.3, 1.15], coat, 7)
        arm(pen, [(x * 2.5, 0, 8.9, 0.95), (x * 3.4, 0.2, 7, 0.85), (x * 3.1, 1.3, 5.3, 0.75)], coat)
        pen.bead((x * 3.05, 1.7, 4.8), 0.8, belt, 6, 4)
        pen.box((x * 2.6 - 0.8, -0.8, 9.05), (x * 2.6 + 0.8, 0.8, 9.4), s.brass, 0.12)
    pen.turn([(0, 4.2), (2.5, 4.3), (2.6, 5.4), (2.2, 5.6), (0, 5.62)], belt, sides=12, squash=(1, 0.8))
    pen.turn([(0, 5.5), (2.2, 5.6), (2.6, 7), (2.8, 8.4), (2.1, 9.3), (0, 9.5)], coat, sides=12, squash=(1, 0.75))
    pen.box((-0.5, 1.7, 4.4), (0.5, 2.3, 5.3), s.brass, 0.1)
    for i in range(3):
        pen.bead((0, 2.02 + i * 0.05, 6.4 + i * 0.9), 0.24, s.brass, 6, 4)
    pen.bead((0, 0.1, 10.6), 1.8, sky, 10, 6)
    pen.turn([(1.7, 11), (2.1, 11.1), (2, 11.8), (1.5, 12.2), (0, 12.35)], coat, sides=14)
    pen.turn([(0, 11), (1.7, 11), (1.8, 11.05)], coat, sides=14)
    pen.loft([[(-1.6, 1.1, z), (1.6, 1.1, z), (1.1, 3, z - 0.2), (-1.1, 3, z - 0.2)] for z in (11, 11.2)], belt)
    pen.rod([(0, 0, 12.2), (0, 0, 13)], 0.25, belt, 6)


def hovercraft(pen, s):
    """A model hovercraft: a blue hull on a gray skirt, with a fan behind."""
    skirt, hull, cabin = s.new("skirt", "plate", 0x515555, 0.6), s.new("hull", "paint", 0x456DCF, 0.3), s.new("cabin", "paint", 0x4D8ADB, 0.3)
    glass = s.new("glass", "visor", 0x34344D, 0.08)

    def deck(l, w, z, shift=0):
        return [(shift + l * math.copysign(abs(a) ** 0.7, a), w * math.copysign(abs(b) ** 0.7, b), z) for a, b in circle(1, 20)]
    pen.loft([deck(7.4, 2.9, 0), deck(7.9, 3.4, 0.5), deck(7.8, 3.3, 1.2), deck(7.2, 2.8, 1.7)], skirt)
    pen.loft([deck(7, 2.6, 1.65), deck(6.9, 2.5, 2.2), deck(6.2, 2, 2.6)], hull)
    pen.loft([deck(4.4, 1.9, 2.55, -1.2), deck(4, 1.7, 3.4, -1.3), deck(3.1, 1.2, 3.9, -1.5)], lambda band, side: glass if band == 0 and side >= 0 else cabin)
    pen.box((4, -1.7, 2.5), (4.5, 1.7, 4), skirt, 0.15)
    loop = lambda r, x: [(x, a, 3.3 + up(b)) for a, b in circle(r, 14)]
    pen.rim([loop(1.35, 5), loop(1.6, 5), loop(1.6, 5.8), loop(1.35, 5.8)], hull)
    pen.rod([(4.4, 0, 3.3), (5.6, 0, 3.3)], 0.35, s.iron, 6)
    for i in range(4):
        with pen.within(lambda p, a=i * pi / 2: (5.4 + p[0], p[1] * cos(a) - p[2] * sin(a), 3.3 + up(p[1] * sin(a) + p[2] * cos(a)))):
            pen.loft([[(-0.08, 0.2, -0.2), (0.08, 0.2, -0.2), (0.08, 0.2, 0.2), (-0.08, 0.2, 0.2)], [(-0.08, 1.25, -0.25), (0.08, 1.25, -0.25), (0.08, 1.25, 0.25), (-0.08, 1.25, 0.25)]], s.steel)


def satellite(pen, s):
    """A model satellite: a body in gold foil between two blue solar panels."""
    foil = s.new("foil", "trim", 0xCBAA2C, 0.28, 0.9, custom=lambda n, c, r: (c, r, (n.noise(2.2, 4), 0.1)))
    cell, dish = s.new("cell", "visor", 0x758ECF, 0.15, 0.3), s.new("dish", "plate", 0xEFEFEF, 0.35)
    with pen.at((0, 0, 1.9)):
        pen.turn([(0, -1.3), (2.2, -1.3), (2.5, -0.9), (2.5, 1), (2.2, 1.4), (0, 1.4)], foil, sides=8)
        for y in BOTH:
            pen.rod([(0, y * 2, 0.2), (0, y * 4.1, 0.2)], 0.35, foil, 6)
            a, b = sorted((y * 4, y * 11))
            pen.box((-4, a, 0), (4, b, 0.35), foil)
            for i in range(2):
                for j in range(3):
                    a, b = sorted((y * (4.3 + j * 2.2), y * (6.2 + j * 2.2)))
                    pen.box((-3.7 + i * 3.8, a, 0.3), (-0.1 + i * 3.8, b, 0.5), cell)
        pen.turn([(0, 1.3), (0.3, 1.4), (0.3, 1.8), (1.1, 2), (2, 2.7), (1.85, 2.75), (0.9, 2.2), (0, 2.08)], dish, sides=14)
        pen.rod([(0, 0, 2.05), (0, 0, 3.3)], 0.14, s.steel, 5)
        pen.bead((0, 0, 3.3), 0.3, s.steel, 6, 4)
    for x in (-1.6, 1.6):
        pen.rod([(x, 0, 0), (x, 0, 0.9)], 0.35, s.steel, 6)


def airliner(pen, s):
    """A white airliner on a wooden stand."""
    wood, white = s.new("wood", "paint", 0x966949, 0.45, custom=grain(0x5A3A24)), s.new("skin", "paint", 0xEFEFEF, 0.25)
    pale, glass = s.new("engine", "trim", 0xBEBEBE, 0.3, 0.6), s.new("glass", "visor", 0x34344D, 0.08)
    pen.box((-1, -2, 0), (7, 2, 0.6), wood, 0.25)
    pen.rod([(3.4, 0, 0.5), (1, 0, 3.2)], [0.5, 0.35], wood, 6)
    with pen.within(lambda p: (p[0], p[1], 3.6 + p[2] - p[0] * 0.05)):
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
    """A yellow star with a face, on two feet."""
    yellow, shoe = s.new("star", "paint", 0xE7CF5D, 0.35), s.new("shoe", "paint", 0xC78A20, 0.4)
    tip = lambda i, e: ((1.5 if i % 2 else 3) - e) if e else (1.5 if i % 2 else 3)
    ring = lambda y, k: [(tip(i, 0) * k * cos(pi / 2 + i * pi / 5), y, 3.1 + up(tip(i, 0) * k * sin(pi / 2 + i * pi / 5))) for i in range(10)]
    pen.loft([ring(-1.05, 0.12), ring(-0.3, 0.92), ring(0, 1), ring(0.3, 0.92), ring(1.05, 0.12)], yellow)
    for x in BOTH:
        pen.rod([(x * 1.1, 0, 2), (x * 1.2, 0, 0.5)], 0.42, yellow, 8)
        pen.soft((x * 1.2 - 0.62, -0.6, 0), (x * 1.2 + 0.62, 1.2, 0.6), shoe, 0.45, 0.15)
        pen.bead((x * 0.55, 0.82, 3.45), 0.26, s.black, 6, 4)
    pen.rod([(-0.6, 0.86, 2.95), (0, 1.02, 2.72), (0.6, 0.86, 2.95)], 0.09, s.black, 4)


def crate(pen, s):
    """A plain brown wooden box with a lid."""
    wood, lid = s.new("wood", "paint", 0x966949, 0.55, custom=grain(0x5A3A24)), s.new("lid", "paint", 0x8A5E40, 0.5, custom=grain(0x5A3A24))
    pen.box((-4.8, -4.6, 0), (4.8, 4.6, 6.4), wood, 0.25)
    pen.box((-5, -4.8, 6.45), (5, 4.8, 7.9), lid, 0.35)
    pen.box((-0.8, 4.55, 5.5), (0.8, 5, 7), s.brass, 0.1)
    for x in BOTH:
        pen.box((x * 3.2 - 0.5, -4.95, 5.6), (x * 3.2 + 0.5, -4.6, 7.2), s.brass, 0.08)


def slipper(pen, s):
    """A big blue slipper with a pink pompom and a brown sole."""
    sole, blue, sky = s.new("sole", "grip", 0x966949, 0.7), s.new("felt", "suit", 0x456DCF, 0.85, custom=woven), s.new("piping", "suit", 0x4D8ADB, 0.8)
    lining, pink = s.new("lining", "suit", 0x344171, 0.9, custom=woven), s.new("pompom", "suit", 0xDF75BA, 0.95, custom=lambda n, c, r: (c, r, (n.noise(3.5, 3), 0.25)))
    half = ((-8.4, 0.9), (-7.8, 2.4), (-6.4, 3.7), (-3, 4.4), (1, 3.8), (5, 3.3), (7.4, 2.6), (8.3, 0.9))
    plan = [*half, *((x, -y) for x, y in reversed(half))]
    ring = lambda z, e: [(x * (1 - e), y * (1 - e), z) for x, y in plan]
    pen.loft([ring(0, 0.04), ring(0.25, 0), ring(0.85, 0), ring(1.1, 0.03)], sole)
    pen.loft([ring(1.05, 0.12), ring(1.35, 0.14)], lining)
    # The toe is one closed shell, thick at its open edge.
    arch = lambda x, w, h: [(x, w * cos(pi * i / 10), 1 + h * sin(pi * i / 10)) for i in range(11)]
    pen.loft([arch(-8.2, 1, 0.3), arch(-7.7, 2.3, 1.1), arch(-6.4, 3.6, 2), arch(-4, 4.25, 2.8), arch(-1.4, 4.2, 3.25), arch(0.8, 3.8, 3.4)], lambda band, side: lining if band == 4 and side < 0 else blue)
    pen.rod(arch(0.8, 3.8, 3.4), 0.42, sky, 4)
    # The low back runs round the heel in one band.
    run = ((0.7, 3.75, 2.6), (3, 3.45, 1.8), (5.4, 3.1, 1.6), (7.2, 2.3, 1.9), (7.9, 0.9, 2.1))
    path = [*run, *((x, -y, h) for x, y, h in reversed(run))]
    section = lambda x, y, h: [(x, y, 0.95), (x * 0.93, y * 0.87, 0.95), (x * 0.93, y * 0.87, 1 + h), (x, y, 1 + h)]
    pen.loft([section(*p) for p in path], blue)
    pen.rod([(x * 0.965, y * 0.935, 1 + h) for x, y, h in path], 0.32, sky, 4)
    pen.bead((-1.6, 0, 5), 1.75, pink, 10, 6)


def bear(pen, s):
    """A seated blue bear with gray ears, one arm held out."""
    plush = lambda n, c, r: (c, r, (n.noise(3.0, 3), 0.12))
    fur = s.new("fur", "hide", 0x456DCF, 0.9, custom=plush)
    pale, gray = s.new("muzzle", "hide", 0x4D8ADB, 0.9, custom=plush), s.new("ear", "hide", 0x515555, 0.9, custom=plush)
    pen.turn([(0, 0), (2.6, 0.1), (3.2, 1.4), (3.3, 3.2), (2.8, 5.2), (1.9, 6.6), (0, 7)], fur, at=(0, -0.4), sides=12, squash=(1, 0.92))
    pen.bead((0, 0.6, 8.4), (2.8, 2.6, 2.7), fur, 12, 7)
    pen.bead((0, 2.7, 7.9), (1.5, 1.2, 1.1), pale, 8, 5)
    pen.bead((0, 3.8, 8.1), 0.45, s.black, 6, 4)
    for x in BOTH:
        pen.bead((x * 2.4, 0, 9.9), (1.4, 0.8, 1.4), gray, 8, 5)
        pen.bead((x * 1.1, 2.75, 9), 0.35, s.black, 6, 4)
        arm(pen, [(x * 1.8, 0.6, 1.2, 1.7), (x * 2.6, 3.4, 0.95, 1.4), (x * 2.9, 5.6, 1, 1.2)], gray, 4, 8)
        pen.bead((x * 2.9, 6.2, 1.2), (1.3, 0.8, 1.6), pale, 8, 5)
    arm(pen, [(-2.2, 0.2, 5.8, 1.2), (-4, 2, 4.6, 1), (-4.4, 5, 4.4, 1.05)], pale, 4, 7)
    arm(pen, [(2.2, 0, 5.8, 1.2), (3.9, 0.8, 4, 1), (3.6, 2.6, 2.8, 0.9)], fur, 4, 7)


def wig(pen, s):
    """A sandy wig on a smooth stand."""
    skin = s.new("stand", "paint", 0xCFAA5D, 0.45)
    hair = s.new("hair", "suit", 0xBA9669, 0.7, custom=lambda n, c, r: (n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.0, 2, n.scaled([5, 5, 0.5])), 0.4, 0.65), 0.4), c, rgb(0x6A4E30)), r, (n.noise(1.0, 2, n.scaled([6, 6, 0.5])), 0.08)))
    pen.turn([(0, 0), (2.7, 0), (2.7, 0.4), (2.1, 0.8), (1.6, 2.2), (1.7, 3.6), (2.2, 4.6), (2.7, 6.2), (2.6, 7.6), (1.8, 8.7), (0, 9)], skin, sides=16)
    pen.bead((0, 0, 8.3), (2.95, 2.95, 2.5), hair, 12, 6)
    for i in range(11):
        a = i * TAU / 11 + 0.2
        c, d = cos(a), sin(a)
        low = 6.9 if d > 0.6 else 4.4 + (i % 3) * 0.5
        pen.rod([(c * 0.4, d * 0.4, 9.8), (c * 2, d * 2, 9.1), (c * 3.05, d * 3.05, 7.4), (c * 3.4, d * 3.4, low + 0.4), (c * 3.5, d * 3.5, low - 0.3)], [0.5, 1.05, 1.05, 0.8, 0.15], hair, 6)


def insect(pen, s):
    """A model insect: a green body, blue eyes and thin brown legs."""
    green, eye, leg = s.new("body", "hide", 0x2C7A18, 0.25), s.new("eye", "visor", 0x4D8ADB, 0.1), s.new("leg", "dark", 0x3A2014, 0.45)
    leaf = s.new("wing", "visor", 0x18714D, 0.2)
    for a, r in (((0, 3.3, 1.75), (0.75, 0.75, 0.7)), ((0, 1.6, 1.8), (0.9, 1.15, 0.95)), ((0, -2, 1.55), (0.85, 2.7, 0.8))):
        pen.bead(a, r, green, 10, 6)
    for x in BOTH:
        pen.bead((x * 0.55, 3.7, 2), 0.45, eye, 8, 5)
        for y, Y in ((2.3, 4.6), (1.4, 1), (0.6, -3)):
            pen.rod([(x * 0.5, y, 1.7), (x * 2.4, (y + Y) / 2, 2.8), (x * 4, Y, 0.12), (x * 4.6, Y * 1.03, 0.08)], [0.2, 0.17, 0.12, 0.07], leg, 5)
        pen.rod([(x * 0.3, 3.8, 2.2), (x * 0.9, 5.2, 3), (x * 1.3, 6.3, 2.9)], [0.12, 0.09, 0.05], leg, 4)
        wing = lambda z: [(x * a, b, z + c) for a, b, c in ((0.15, 1.5, 2.35), (1.1, 0.6, 2.5), (1.9, -1.6, 2.45), (1.7, -3.9, 2.15), (0.9, -4.8, 2.05), (0.25, -3.4, 2.15))]
        pen.loft([wing(0), wing(0.08)], leaf)


def puppet(pen, s):
    """A jester puppet with a red coat, a yellow face and a stick in one hand."""
    red, navy = s.new("coat", "suit", 0xCB1C0C, 0.7), s.new("motley", "suit", 0x344171, 0.7)
    face, gold = s.new("face", "paint", 0xE7CF5D, 0.45), s.new("bell", "trim", 0xC78A20, 0.3, 0.6)
    pen.turn([(0, 1.2), (1.9, 1.3), (1.6, 2.4), (1.1, 3.4), (0, 3.6)], red, sides=12)
    pen.turn([(0, 3.3), (1.45, 3.25), (0.9, 3.6), (0, 3.65)], gold, sides=10)
    pen.bead((0, 0.2, 4.2), 1.05, face, 10, 6)
    pen.bead((0, -0.05, 4.5), (1.12, 1.05, 0.95), navy, 10, 5)
    for x in BOTH:
        pen.rod([(x * 0.7, 0, 1.5), (x * 0.9, 0.3, 0.3)], 0.4, navy, 7)
        pen.soft((x * 0.9 - 0.45, -0.25, 0), (x * 0.9 + 0.45, 1.5, 0.45), navy, 0.3, 0.1)
        arm(pen, [(x * 0.3, -0.1, 4.8, 0.75), (x * 1.3, -0.2, 5.4, 0.5), (x * 2.2, -0.1, 5, 0.22)], navy, 5, 6)
        pen.bead((x * 2.3, -0.1, 4.85), 0.32, gold, 8, 5)
        pen.bead((x * 0.38, 1.17, 4.3), 0.15, s.black, 6, 4)
    arm(pen, [(1.1, 0, 3.1, 0.45), (2.1, 0.6, 2.9, 0.4), (2.7, 1, 3.5, 0.35)], navy, 3, 6)
    arm(pen, [(-1.1, 0, 3.1, 0.45), (-1.9, 0.8, 2.3, 0.4), (-1.7, 1.6, 1.7, 0.35)], navy, 3, 6)
    pen.rod([(2.6, 1, 2.6), (2.9, 1.1, 5.6)], 0.16, gold, 5)
    pen.bead((2.9, 1.1, 5.75), 0.42, gold, 8, 5)
    for i in range(2):
        pen.bead((0, 1.62 - i * 0.25, 2 + i * 0.7), 0.2, gold, 6, 4)


def curio(name, draw, yaw, at):
    def build():
        pen = Pen(name)
        with pen.at((*at, FLOOR), yaw):
            draw(pen, Stuff(name))
        finish(pen, 256)
    return build


HIDDEN = ["what it depicts", "back"]
MODELS = {
    f"film-curio-{name}": prop(curio(f"film-curio-{name}", draw, yaw, at), tag, inferred=HIDDEN)
    for tag, name, draw, yaw, at in (
        (239, "soldier", soldier, -45, (19.2, 19.2)), (240, "hovercraft", hovercraft, 10, (12, 16.6)), (241, "satellite", satellite, 0, (12, 12)),
        (242, "airliner", airliner, 8, (12, 12.4)), (243, "star", star, -45, (12, 12)), (244, "box", crate, -23, (17, 17)),
        (245, "slipper", slipper, 12, (13.5, 12)), (246, "bear", bear, -10, (12, 11)), (247, "wig", wig, -45, (12, 12)),
        (248, "insect", insect, 20, (12, 12)), (249, "puppet", puppet, -20, (12, 12)))
}
