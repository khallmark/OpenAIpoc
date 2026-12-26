"""Ladders and wall bars that the maps paint on their wall sprites.

Sprites 03L34 to 03L35, 03R33 to 03R34, 04L34 to 04L37, 04R36 to 04R37, 05R18 to
05R19, 10L35 to 10L36, 10R34 to 10R35, 12L9, 15L2, 15R1 and 15R43.

Everything is drawn where it stands in the tile of a left wall: x is the distance
into the room, y runs along the wall and z is in steps of 20 to a floor. The wall's
face is at x = 3. Right walls use the same drawing with x and y exchanged.

The wooden ladders and the pool ladder bring a thin panel that hides the ladder
painted on the wall behind them. Its boards meet those of the next wall. The steel
ladders stand free, so the maps draw them in place of the wall sprite."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

FACE, TOP = 3, 19.999
# The front of the panel, where the painted boards of a wall have their joints.
FRONT, JOINTS = FACE + 0.1, (0, 6.6, 13.4, 19.7, 24)
RUNGS = [2.6 + 4 * i for i in range(5)]
BARS = [3.2 + 4 * i for i in range(5)]


def tile():
    k = Plan("ladder")
    k.place = lambda p: (p[0] - 12, p[1] - 12, p[2])
    return k


def where(n):
    """The place of a point in the tile, along the wall and up, from Blender's axes."""
    at = n.new("SeparateXYZ", {0: n.pos})
    return n.math("SUBTRACT", 12.0, at.outputs[1]), n.math("DIVIDE", at.outputs[2], TALL)


def shadows(n, along, up, spots, soft=0.25):
    """1 in the shade of bars that stand off the wall. The sprites paint it."""
    total = None
    for y, Y, z, Z in spots:
        inside = None
        for value, lo, hi in ((along, y, Y), (up, z, Z)):
            for edge in (n.ramp(value, lo - soft, lo + soft), n.math("SUBTRACT", 1.0, n.ramp(value, hi - soft, hi + soft))):
                inside = edge if inside is None else n.math("MULTIPLY", inside, edge)
        total = inside if total is None else n.math("MAXIMUM", total, inside)
    return total


def shaded(n, c, along, up, spots, look):
    dark = n.math("MULTIPLY", shadows(n, along, up, spots), 0.9)
    return n.mix(dark, c, n.mix(1.0, c, look.shade, "MULTIPLY"))


def planks(look, spots):
    """Upright boards with the joints of the painted walls, and darker flecks."""
    def make(n, c, r):
        along, up = where(n)
        seam = None
        for y in JOINTS:
            near = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", along, y)), 0.1, 0.65)
            seam = near if seam is None else n.math("MINIMUM", seam, near)
        fine = n.noise(1.0, 4, n.scaled((1.5, 1.5, 0.12)), 0.6, 0.35)
        fleck = n.ramp(n.noise(1.0, 3, n.scaled((1.3, 1.3, 0.3)), 0.6, 0.8), 0.54, 0.66)
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.36, 0.66), 0.3), c, n.mix(1.0, c, (0.62, 0.55, 0.48), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", fleck, 0.6), c, rgb(look.knot))
        c = n.mix(n.math("SUBTRACT", 1.0, seam), c, rgb(look.joint))
        c = shaded(n, c, along, up, spots, look)
        return c, n.math("ADD", r, n.math("MULTIPLY", fine, 0.12)), (seam, 0.06)
    return make


def panel(k, ink, skirting=None):
    k.block((FACE, 0.001, 0), (FRONT, 23.999, TOP), ink)
    if skirting:
        k.block((FACE, 0.001, 0), (FRONT + 0.3, 23.999, 3.5), skirting)


def bar(k, y, Y, x, z, wide, high, ink):
    """A rung with eased edges. Its ends are inside the rails."""
    w, h, c = wide / 2, high / 2, 0.3
    outline = [(-w, -h + h * c), (-w + w * c, -h), (w - w * c, -h), (w, -h + h * c),
               (w, h - h * c), (w - w * c, h), (-w + w * c, h), (-w, h - h * c)]
    k.loft([[(x + a, at, z + b) for a, b in outline] for at in (y, Y)], ink, caps=False)


def rail(k, y, x, X, wide, ink, z=0, Z=TOP):
    k.board((x, y - wide / 2), (X, y + wide / 2), (z, Z), ink, ease=0.18)


# ------------------------------------------------------------ wooden ladders


class Look:
    """The colors of one wall and its ladder, and what the ladder's shadow leaves of them."""

    def __init__(self, wall, joint, knot, wood, blue, shade=(0.27, 0.18, 0.13)):
        self.wall, self.joint, self.knot, self.wood, self.blue, self.shade = wall, joint, knot, wood, blue, shade


HALL_LEFT = Look(0xB27F5A, 0x956143, 0x925D40, 0x9F6F4D, 0x4872D9)
HALL_RIGHT = Look(0xF6C680, 0xD09B6A, 0xE09E60, 0xAA7551, 0x85C8F9)
WARD_LEFT = Look(0xAE7350, 0x996144, 0x945739, 0x9D5F46, 0x3D6DB0)
WARD_RIGHT = Look(0xF6C96A, 0xDEA35E, 0xE09E60, 0xAA6E54, 0x5695DF)
SCHOOL_LEFT = Look(0xA4724A, 0x8B6342, 0x936B3E, 0xAA6F51, 0x4266A4, (0.55, 0.16, 0.42))
SCHOOL_RIGHT = Look(0xD79457, 0xC28058, 0xD7812C, 0xDBB463, 0x758AC9)


def wooden(name, look, foot, rails, x, depth, wide, rungs, high, cast, post=None):
    """Two rails and their rungs, held off the wall by blocks. `cast` is how far their
    shadows fall along the wall and down. `post` adds an upright in the lowest storey,
    which leaves the second rung out on its far side."""
    X, (a, b) = x + depth, rails

    def build():
        k, f = tile(), Finish(name)
        over, down = cast
        spots = [(y - wide / 2 + over, y + wide / 2 + over, -1, 21) for y in rails]
        spots += [(a, b + over, z - high * 0.6 - down, z + high * 0.6 - down) for z in rungs]
        boards = f.new("boards.paint", look.wall, 0.5, bevel=0, custom=planks(look, spots))
        paint = None
        if foot:
            def blue(n, c, r):
                along, up = where(n)
                return shaded(n, c, along, up, spots, look), r, None
            paint = f.new("skirting.paint", look.blue, 0.45, bevel=0, custom=blue)
        panel(k, boards, paint)
        upright, cross = f.wood("rail", look.wood, "z", 0.4), f.wood("rung", look.wood, "y", 0.4)
        for y in rails:
            rail(k, y, x, X, wide, upright)
            for z in (4.6, 14.6) if x - FRONT > 0.3 else ():
                k.block((FRONT, y - wide * 0.3, z), (x + 0.1, y + wide * 0.3, z + 1.2), upright)
        for i, z in enumerate(rungs):
            ends = [a, b]
            if post and i == 1:
                ends[post[1]] = post[0]
            bar(k, *ends, x + depth / 2, z, depth * 0.8, high, cross)
        if post:
            rail(k, post[0], x + 0.05, X - 0.05, wide * 0.8, upright, rungs[0], rungs[2])
        k.done(512, margin=4)
    return build


def ladder(name, look, foot, rails):
    return wooden(name, look, foot, rails, 4.2, 1.3, 1.9, RUNGS, 1.05, (1.4, 1.9))


def bars(name, look, foot, rails, post):
    return wooden(name, look, foot, rails, FRONT, 1.1, 1.3, BARS, 0.85, (0.9, 0.95), post if foot else None)


# ------------------------------------------------------------- steel ladders


def pool(name):
    """Treads over a dark niche in the wall of the swimming pool, between two rails
    that go on into the curved grips of the storey above."""
    def build():
        k, f = tile(), Finish(name)

        def concrete(n, c, r):
            h = n.math("ADD", n.math("MULTIPLY", n.noise(0.35, 3), 0.4), n.math("MULTIPLY", n.noise(2.6, 3), 0.6))
            return n.mix(n.math("MULTIPLY", n.ramp(h, 0.38, 0.62), 0.55), c, rgb(0x4C4F4E)), r, (h, 0.04)
        panel(k, f.new("concrete.paint", 0x737675, 0.85, bevel=0, custom=concrete))
        k.block((FACE, 5.2, 6), (FRONT + 0.1, 21.8, 16.6), f.dark("niche", 0x2C2C27, 0.85))
        pipe, plate = f.chrome("pipe", 0xDCD0CB, 0.3), f.steel("tread", 0x767A7A, 0.45, 0.5)
        for y in (21.5, 5.5):
            k.tube([(FRONT, y, 6.2), (3.9, y, 6.25), (4.35, y, 6.7), (4.4, y, 7.4), (4.4, y, TOP)], 0.62, pipe, 8)
        for i in range(5):
            z = 6.8 + 2.35 * i
            k.block((FRONT, 5.6, z), (5.4, 21.4, z + 0.45), plate)
        k.done(512, margin=4)
    return build


STEPS = [2.6 + 10 / 3 * i for i in range(6)]


def tank_ladder(name):
    """An open ladder of plate steel. Each tread slopes down towards the front."""
    def build():
        k, f = tile(), Finish(name)
        side, tread, lip = f.steel("rail", 0x8E958E, 0.45, 0.45), f.steel("tread", 0x687474, 0.5, 0.45), f.steel("lip", 0xA2A5A5, 0.4, 0.5)
        for y in (22, 8.3):
            rail(k, y, 0.3, 2.5, 1.7, side)
        for z in STEPS:
            slope = [(0.45, z + 0.5), (2.3, z - 0.2), (2.3, z + 0.02), (0.45, z + 0.72)]
            k.loft([[(a, y, b) for a, b in slope] for y in (9, 21.3)], tread, caps=False)
            k.block((2.25, 9, z - 0.42), (2.6, 21.3, z + 0.08), lip)
        k.done(256, margin=3)
    return build


def backed_ladder(name):
    """The shopping mall's ladder: treads before a black sheet, under a pale beam."""
    def build():
        k, f = tile(), Finish(name)
        side, dark = f.steel("rail", 0x9EA69E, 0.42, 0.5), f.steel("tread", 0x666B6B, 0.45, 0.5)
        for y in (21.2, 7.8):
            rail(k, y, 0.3, 2.4, 2, side)
        k.block((1.0, 8.6, 0), (1.3, 20.4, 18.4), f.dark("sheet", 0x181818, 0.7))
        k.block((0.7, 8.6, 18.1), (2.2, 20.4, 19.8), side)
        for z in STEPS[:5]:
            k.block((1.2, 8, z), (5, 21, z + 0.45), dark)
        k.done(256, margin=3)
    return build


SIDES = ("back, against the wall", "blocks that hold the rails")
WOOD_LEFT, WOOD_RIGHT = (2.5, 19.3), (2.8, 18.6)
BARS_LEFT, BARS_RIGHT = (7.3, 22.9), (2.7, 18.9)
MODELS = {}
for name, look, rails, upper, lower in (
    ("wall-ladder-brown", HALL_LEFT, WOOD_LEFT, "10L35", "10L36"),
    ("wall-ladder-pale", HALL_RIGHT, WOOD_RIGHT, "10R35", "10R34 15R43"),
    ("wall-ladder-red", WARD_LEFT, WOOD_LEFT, "03L34", "03L35"),
    ("wall-ladder-gold", WARD_RIGHT, WOOD_RIGHT, "03R34 05R19", "03R33 05R18"),
):
    MODELS[name] = entry(ladder(name, look, False, rails), upper, *SIDES)
    MODELS[f"{name}-foot"] = entry(ladder(f"{name}-foot", look, True, rails), lower, *SIDES)
for name, look, rails, upper, lower, post in (
    ("wall-bars-brown", SCHOOL_LEFT, BARS_LEFT, "04L35", "04L34", (19.2, 1)),
    ("wall-bars-gold", SCHOOL_RIGHT, BARS_RIGHT, "04R37", "04R36", (9, 0)),
):
    MODELS[name] = entry(bars(name, look, False, rails, post), upper, SIDES[0])
    MODELS[f"{name}-foot"] = entry(bars(f"{name}-foot", look, True, rails, post), lower, SIDES[0])
MODELS["pool-ladder"] = entry(pool("pool-ladder"), "04L37", "ends of the rails")
MODELS["tank-ladder"] = entry(tank_ladder("tank-ladder"), "15L2 15R1", "back")
MODELS["backed-ladder"] = entry(backed_ladder("backed-ladder"), "12L9", "back")
