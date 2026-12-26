"""The wide belt conveyors of the factories, in pieces of one tile.

Sprites 21F120 to 21F128, which 22F35 to 22F42 repeat 4 steps higher. A belt runs
along x. Its front row carries the drive rail at y = 9 to 12 and its ends wrap round
a wheel. The back row is the front row turned half round, and so is one end of the
middle row, so everything along a joint is even about the middle of the tile.

Goods stand on the storey above and reach down to z = 18 here. That fixes the top of
the belt; the sprites fix its thickness. What is left below is a plinth under the
belts that the sprites stand on the floor, and legs under those of 22F, which show
their shadow on the floor."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

TOP = 17.95
# Eight slats of 4 units go round half a wheel, so that they keep step on the way.
PITCH = 4
R = 8 * PITCH / pi  # a true length, like everything that turns
MID = TOP - R / TALL  # the height of the axle
LOW = MID - R / TALL
EDGE = 9  # where the belt ends in the front row
HUB = -1.75  # the axle of an end piece, so that its belt just reaches the tile's edge


def rust(n, c, r):
    """What the sprites show where a belt is cut: dim, oily machinery."""
    blot = n.ramp(n.noise(0.45, 4, rough=0.7), 0.42, 0.62)
    fleck = n.ramp(n.noise(1.3, 3), 0.56, 0.68)
    c = n.mix(blot, c, rgb(0x60503C))
    c = n.mix(n.math("MULTIPLY", fleck, 0.6), c, rgb(0x787868))
    return c, n.math("SUBTRACT", r, n.math("MULTIPLY", fleck, 0.2)), (blot, 0.12)


class Belt(Finish):
    def __init__(self, model):
        super().__init__(model)
        worn = dict(bevel=0, custom=soft(1.6, 0.02, 0.3))
        self.light = self.new("slat.grip", 0x53565A, 0.62, **worn)
        self.dark_ = self.new("groove.grip", 0x454649, 0.7, **worn)
        self.under = self.new("under.grip", 0x26272A, 0.8, bevel=0)
        self.plain = self.new("panel.plate", 0x383838, 0.6, 0.5, bevel=0)
        self.inner = self.new("works.plate", 0x33261A, 0.75, 0.3, bevel=0, custom=rust)
        self.iron = self.new("girder.plate", 0x6A6250, 0.6, 0.6, vary=(0x402414, 0.8, 0.8))
        self.black = self.dark("recess", 0x121212, bevel=0)
        self.base = self.new("plinth.plate", 0x2E3134, 0.6, 0.4, bevel=0)
        self.leg = self.steel("leg", 0x3C4044, 0.5, 0.7, bevel=0)
        self.teal = self.paint("rail", 0x36A396, 0.4, vary=(0x2C808C, 0.7, 0.6))
        self.roll = self.steel("roller", 0x8E8E98, 0.35, 0.7)
        self.rim = self.steel("wheel", 0xC4C4BE, 0.32, 0.6)
        self.hole = self.dark("hole", 0x16282C, bevel=0)


def skin(k, line, y, Y, inks):
    """Sweep an outline across the belt. It runs with the outside on its right."""
    for (a, b), ink in zip(zip(line, line[1:]), inks):
        dx, dz = b[0] - a[0], (b[1] - a[1]) * TALL
        size = math.hypot(dx, dz)
        x, z = (a[0] + b[0]) / 2 - dz / size * .1, (a[1] + b[1]) / 2 + dx / size * .1 / TALL
        k.face([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], Y, b[1]), (a[0], Y, a[1])], (x, (y + Y) / 2, z), ink)


def slats(f, spot, count):
    """Points and inks of the slats, each between two grooves. The pale band in the
    middle of a slat is the stripe of the sprites."""
    line, inks = [spot(0, .35)], []
    for i in range(count):
        s = i * PITCH
        line += [spot(s + .35, 0), spot(s + 1, 0), spot(s + 3, 0), spot(s + 3.65, 0), spot(s + PITCH, .35)]
        inks += [f.dark_, f.dark_, f.light, f.dark_, f.dark_]
    return line, inks


def cut(k, f, x, y, Y):
    """The open works at a joint, set back behind the edge of the belt."""
    s = math.copysign(1, x)
    back, lo, hi = x - s * .7, LOW + .5, TOP - .75
    frame = lambda v, a, b, c, d: [(v, a, c), (v, b, c), (v, b, d), (v, a, d)]
    outer, inner = frame(x, y, Y, LOW, TOP - .35 / TALL), frame(x, y + .4, Y - .4, lo, hi)
    deep = frame(back, y + .4, Y - .4, lo, hi)
    mid = ((x + back) / 2, (y + Y) / 2, MID)
    for i in range(4):
        j = (i + 1) % 4
        k.face([outer[i], outer[j], inner[j], inner[i]], (x - s, *mid[1:]), f.under)
        # The walls of the recess look towards its middle.
        wall = [inner[i], inner[j], deep[j], deep[i]]
        c = _mean4(wall)
        k.face(wall, [2 * a - b for a, b in zip(c, mid)], f.inner)
    k.face(deep, (back - s, *mid[1:]), f.inner)
    a, b = sorted((x - s * .1, back))
    for z, high in ((MID + 3, .9), (MID - 3.6, .9)):
        k.block((a, y + .4, z), (b, Y - .4, z + high), f.iron)
    for at in (.3, .72):
        v = y + (Y - y) * at
        k.block((a, v - .8, MID - 2.7), (b, v + .8, MID + 3), f.iron)


def _mean4(points):
    return [sum(p[i] for p in points) / 4 for i in range(3)]


def stand(k, f, x, y, Y, foot):
    """A beam under the belt on one post. Beams of neighbouring rows join."""
    k.block((x - 1.1, y, LOW - 1), (x + 1.1, Y, LOW + .1), f.leg)
    k.block((x - .9, foot - .9, .3), (x + .9, foot + .9, LOW - 1), f.leg)
    k.block((x - 1.8, foot - 1.6, 0), (x + 1.8, foot + 1.6, .35), f.leg)


def facing(x, y):
    """Lays the axis of a turned shape along +y, at the height of the axle."""
    return lambda p: (x + p[0], y + p[2] * TALL, MID + p[1] / TALL)


def rail(k, f, lugs, start):
    """The teal drive rail: a band with lugs up and down, each before two rollers."""
    y, Y = 10.4, 11.6
    k.block((start, y, MID - 2.8 / TALL), (E, Y, MID + 2.8 / TALL), f.teal)
    for x in lugs:
        for s in (-1, 1):
            a, b = sorted((MID + s * 2.7 / TALL, MID + s * 6.7 / TALL))
            narrow = lambda z: 1.4 if abs(z - MID) > 3 / TALL else 2.1
            ring = lambda z: [(x - narrow(z), y, z), (x + narrow(z), y, z), (x + narrow(z), Y, z), (x - narrow(z), Y, z)]
            k.loft([ring(a), ring(b)], f.teal)
            z = MID + s * 7 / TALL
            k.tube([(x, EDGE - .1, z), (x, 11, z)], 2.4, f.roll, 10)
        # Slots in the band, half of one at a joint.
        for lo, hi in ((x - 4.0, x - 3.2), (x + 3.2, x + 4.0)):
            if lo > start + 1:
                k.block((max(lo, -E), Y - .1, MID - 1.3 / TALL), (min(hi, E), Y + .06, MID + 1.3 / TALL), f.hole)


def wheel(k, f):
    with k.within(facing(HUB, EDGE)):
        d = lambda v: v / TALL
        k.lathe([(9.7, 0), (9.7, d(1)), (9.2, d(1.3)), (7.0, d(1.3)), (6.6, d(1)), (6.6, 0)], f.rim, sides=28)
        for i in range(12):
            with k.at((0, 0, 0), i * 30):
                k.block((2, -.42, -.05), (6.7, .42, d(.8)), f.rim)
    # The arm that holds the axle, at the end of the rail.
    outline = [(-6.2, -2.4), (-4.8, -4), (1.5, -4), (3, -2.8), (3, 2.8), (1.5, 4.2), (-4.8, 4.2), (-6.2, 2.6)]
    k.prism([(HUB + x, MID + z / TALL) for x, z in outline], "y", 10.4, 11.6, f.teal)
    with k.within(facing(HUB - 1.2, 11.5)):
        k.lathe([(1.7, 0), (1.7, .2), (1.2, .28), (0, .28)], f.roll, sides=12)


def piece(name, tags, front, end=0, legs=False):
    """One tile: `front` carries the rail; `end` is the side with the wheel, or 0."""
    def build():
        k, f = Plan("conveyor"), Belt(name)
        y, Y = -E, EDGE if front else E
        flip = end or -1  # drawn with the wheel at the left
        with k.within(lambda p: (-p[0] * flip, p[1], p[2])):
            straight = lambda s, d: (min(E, max(-E, 12 - s)), TOP - d / TALL)

            def looped(s, d):
                if s <= 12 - HUB:
                    return straight(s, d)
                a = (s - 12 + HUB) / R
                if a > pi:
                    return HUB + (a - pi) * R, MID - (R - d) / TALL
                return HUB - (R - d) * sin(a), MID + (R - d) * cos(a) / TALL

            line, inks = slats(f, looped if end else straight, 12 if end else 6)
            low = (E, LOW) if end else (-E, LOW)
            if end:
                skin(k, [*line, low], y, Y, [*inks, f.under])
            else:
                skin(k, line, y, Y, inks)
                k.face([(-E, y, LOW), (E, y, LOW), (E, Y, LOW), (-E, Y, LOW)], (0, 0, MID), f.under)
            # The sides show only where a row is missing: works, or a plain panel in the middle.
            side = [*line, low] if end else [*line, low, (E, LOW)]
            works = f.inner if front or end else f.plain
            for v, ink in ((y, works), (Y, f.black if front else works)):
                k.face([(a, v, b) for a, b in side], (0, 0, MID), ink)
            for x in ((E,) if end else (-E, E)):
                cut(k, f, x, y, Y)
            if front:
                if end:
                    wheel(k, f)
                rail(k, f, (8,) if end else (-8, 0, 8), 1 if end else -E)
            if legs:
                if front:
                    k.block((4 if end else -E, 8, LOW - 1.2), (E, 9.6, LOW + .1), f.leg)
                stand(k, f, 6 if end else 0, y, 9.6 if front else E, 8.6 if front else 0)
            else:
                k.block((-2 if end else -E, y, 0), (E, 9.6 if front else E, LOW + .1), f.base)
        k.done(512, occlusion=3.0, margin=4)
    return entry(build, tags, "far side", "legs and plinth", "underside")


MODELS = {name: piece(name, *rest) for name, *rest in (
    ("conveyor-belt", "21F124", False),
    ("conveyor-belt-end", "21F121 21F127", False, -1),
    ("conveyor-drive", "21F123 21F125", True),
    ("conveyor-drive-left", "21F120 21F128", True, -1),
    ("conveyor-drive-right", "21F122 21F126", True, 1),
    ("conveyor-belt-legs", "22F38", False, 0, True),
    ("conveyor-drive-legs", "22F37 22F39", True, 0, True),
    ("conveyor-drive-left-legs", "22F35", True, -1, True),
    ("conveyor-drive-right-legs", "22F36", True, 1, True),
)}
