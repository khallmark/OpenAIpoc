"""Factory conveyors: a ribbed belt round two drums, driven from both sides.

Sprites 25F100 to 25F108, 22F40 to 22F42, 22F55 and 27F111. The maps lay belts of
any length and width from single tiles, so the ribs, rollers and lugs repeat within
24 units and the cut faces are flat. Every piece is the same turned by 180 degrees:
the back of a belt is its front, seen from the other side.

The front is +y. What rides on a belt stands at the foot of the next storey, 18
steps above the floor, so the belt ends there in every tileset."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

TOP = 17.999
ROUND = 9.8  # radius of a drum with its belt, in true units
AXLE = TOP - ROUND / TALL
END = E - ROUND  # how far the middle of a drum is from the middle of its tile
PITCH = 4  # from rib to rib
SKIN, RIB = 0.75, 0.32  # belt under the ribs, and how far they stand out
EDGE = 8.5  # where the belt stops beside a drive


def works(n, c, r):
    """The brown machinery that shows where a belt is cut open."""
    big, small, warm = n.noise(0.5, 5, distort=1.5), n.noise(1.1, 4, distort=0.8), n.noise(0.8, 3, distort=2.0)
    c = n.mix(n.ramp(big, 0.42, 0.6), c, rgb(0x61513C))
    c = n.mix(n.math("MULTIPLY", n.ramp(warm, 0.55, 0.68), 0.8), c, rgb(0x4A2614))
    c = n.mix(n.math("MULTIPLY", n.ramp(small, 0.56, 0.68), 0.8), c, rgb(0x857F6A))
    return c, r, (big, 0.3)


class Belt(Finish):
    def __init__(self, model):
        super().__init__(model)
        self.belt = self.new("belt.grip", 0x38383F, 0.78, bevel=0, custom=soft(3.0, 0.02, 0.2))
        self.rib = self.new("rib.grip", 0x494952, 0.68, bevel=0, custom=soft(3.0, 0.02, 0.2))
        self.core = self.dark("core", 0x121213, 0.8, bevel=0)
        self.works = self.new("works.plate", 0x1C1810, 0.6, 0.2, bevel=0, custom=works)
        self.frame = self.dark("frame", 0x2A2C30, 0.5)
        self.teal = self.paint("drive", 0x2BA294, 0.42, bevel=0.1, wear=(0x8FC4BA, 0.5), grime=(0x17474C, 0.55))
        self.lug = self.paint("lug", 0x2A9A98, 0.4, wear=(0x9AD0CA, 0.6), grime=(0x17474C, 0.45))
        self.socket = self.dark("socket", 0x0C1C20, 0.6, bevel=0)
        self.roller = self.steel("roller", 0xA4A4B0, 0.38, 0.3)
        self.wheel = self.steel("wheel", 0xB9BBBB, 0.34, 0.45)
        self.tooth = self.steel("tooth", 0xE2E3E0, 0.3, 0.35)
        self.pit = self.steel("pit", 0x4C4C50, 0.6, 0.4)


def course(end):
    """The belt's inner line from cut to cut, as places with the way out. An end goes
    round its drum, and a middle has two runs."""
    inner = ROUND - RIB - SKIN
    top, low = AXLE + inner / TALL, AXLE - inner / TALL
    if not end:
        return [[((x, z), (0, way)) for x in (-E, E)] for z, way in ((top, 1), (low, -1))]
    turn = [pi / 2 + i * pi / 48 for i in range(49)]
    bow = [((-END + inner * cos(a), AXLE + inner * sin(a) / TALL), (cos(a), sin(a))) for a in turn]
    return [[((E, top), (0, 1)), *bow, ((E, low), (0, -1))]]


def ribbed(k, f, end, lo, hi):
    """Lay the belt along its course. A rib starts one unit from the tile's edge."""
    for line in course(end):
        far = lambda p, q: math.hypot(q[0] - p[0], (q[1] - p[1]) * TALL)
        # Distances along the outside of the belt, where the ribs are.
        steps = [0]
        for (p, a), (q, b) in zip(line, line[1:]):
            turned = math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])
            steps.append(steps[-1] + far(p, q) + abs(turned) * (SKIN + RIB))
        whole = steps[-1]
        ribs = round(whole / PITCH)
        pitch = whole / ribs

        def at(s):
            s = min(max(s, 0), whole)
            i = max(j for j in range(len(steps) - 1) if steps[j] <= s)
            t = (s - steps[i]) / (steps[i + 1] - steps[i])
            (p, a), (q, b) = line[i], line[i + 1]
            n = (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
            size = math.hypot(*n)
            return (lerp(p[0], q[0], t), lerp(p[1], q[1], t)), (n[0] / size, n[1] / size)

        def ring(s, out):
            (x, z), (nx, nz) = at(s)
            X, Z = x + nx * out, z + nz * out / TALL
            return [(X, lo, Z), (X, hi, Z), (x, hi, z), (x, lo, z)]

        rings, inks = [ring(0, SKIN)], []
        for i in range(ribs):
            for s, out, ink in ((0.24, SKIN, f.belt), (0.31, SKIN + RIB, f.rib), (0.69, SKIN + RIB, f.rib), (0.76, SKIN, f.rib), (1, SKIN, f.belt)):
                rings.append(ring((i + s) * pitch, out))
                inks.append(ink)
        k.loft(rings, lambda band, side: inks[band])


def upright(x):
    """Lays the axis of a turned shape along +y, at the height of the axle."""
    return lambda p: (x + p[0], p[2], AXLE + p[1] / TALL)


def core(k, f, end, lo, hi):
    """What fills the belt, so that no light falls through it. Its cut faces show
    machinery, and it is dark behind the rollers of a drive."""
    r = ROUND - RIB - SKIN - 0.15
    k.block((-END if end else -E, lo, AXLE - r / TALL), (E, hi, AXLE + r / TALL),
            lambda band, way: f.core if way < 0 or way == 2 and hi < E else f.works)
    if end:
        half = [(-END + r * cos(a), AXLE + r * sin(a) / TALL) for a in (pi / 2 + i * pi / 12 for i in range(13))]
        k.prism(half, "y", lo, hi, f.works)


def rollers(k, f, spots):
    """Pairs that carry the belt and its return. One on a tile's edge is half a roller."""
    r = 2.9
    for x in spots:
        for z in (AXLE + 5.4 / TALL, AXLE - 5.4 / TALL):
            for size, lo, hi, ink in ((r, EDGE - 0.4, 10.9, f.roller), (1.1, 10.9, 11.15, f.frame)):
                turn = [i * TAU / 12 for i in range(12)]
                if abs(x) == 12:
                    turn = [math.copysign(pi / 2, x) + i * pi / 6 for i in range(7)]
                spot = math.copysign(E, x) if abs(x) == 12 else x
                k.prism([(spot + size * cos(a), z + size * sin(a) / TALL) for a in turn], "y", lo, hi, ink)


def lugs(k, f, spots):
    """Upright teeth across the rail, each with a socket."""
    for x in spots:
        k.prism([(x - 1.9, 6.7), (x + 1.9, 6.7), (x + 1.9, 16.5), (x + 1.2, 17.2), (x - 1.2, 17.2), (x - 1.9, 16.5)], "y", 9.9, 11.55, f.lug)
        k.block((x - 0.75, 11.4, 11.1), (x + 0.75, 11.65, 13.0), f.socket)


def rail(k, f, lo):
    k.block((lo, 9.6, 9.6), (E, 11.35, 14.4), f.teal)


def trestle(k, f, x):
    """A slim foot in the belt's shadow. The sprites show only the shadow."""
    k.block((x - 1.1, 3.4, 0.5), (x + 1.1, 5.6, 6.6), f.frame)
    k.block((x - 2.4, 1.6, 0), (x + 2.4, 7.4, 0.5), f.frame)


def ratchet(k, f):
    """The wheel at the end of a drum: a rim, a sunk ring of teeth and a hub."""
    with k.within(upright(-END)):
        k.lathe([(9.3, EDGE - 0.3), (9.3, EDGE + 0.9), (9.0, EDGE + 1.2), (8.3, EDGE + 1.2), (8.1, EDGE + 0.4), (4.9, EDGE + 0.4), (4.7, EDGE + 1.1), (0, EDGE + 1.1)],
                lambda i: f.pit if i in (3, 4, 5) else f.wheel, sides=32)
        for i in range(20):
            a = (i + 0.5) * TAU / 20
            # Set at a slant, as in a ratchet.
            point = lambda r, turn, w: (r * cos(a + turn) - w * sin(a), r * sin(a + turn) + w * cos(a))
            foot = [point(4.8, 0, -0.42), point(8.2, 0.1, -0.62), point(8.2, 0.1, 0.62), point(4.8, 0, 0.42)]
            k.loft([[(*p, EDGE + 0.35) for p in foot], [(*p, EDGE + 1.0) for p in foot]], f.tooth)


def middle(k, f):
    ribbed(k, f, False, -E, E)
    core(k, f, False, -E, E)


def middle_end(k, f):
    ribbed(k, f, True, -E, E)
    core(k, f, True, -E, E)


def side(k, f):
    ribbed(k, f, False, -E, EDGE)
    core(k, f, False, -E, EDGE - 0.3)
    rollers(k, f, (-12, -4, 4, 12))
    rail(k, f, -E)
    lugs(k, f, (-8, 0, 8))
    trestle(k, f, 0)


def corner(k, f):
    ribbed(k, f, True, -E, EDGE)
    core(k, f, True, -E, EDGE - 0.35)
    ratchet(k, f)
    rollers(k, f, (4.6, 12))
    rail(k, f, 3)
    lugs(k, f, (8,))
    # The blunt plate over the axle, with a cap on the shaft.
    k.prism([(-6.2, 10.7), (-4.8, 9.5), (3.7, 9.5), (3.7, 16.4), (-3.4, 16.4), (-6.2, 13.9)], "y", 9.6, 11.4, f.teal)
    with k.within(upright(-END)):
        k.lathe([(1.7, 11.3), (1.7, 11.6), (1.4, 11.8), (0, 11.8)], f.frame, sides=12)
    trestle(k, f, 0)


def mirrored(draw):
    """The same end on the other side: x turns round, and nothing else."""
    def make(k, f):
        with k.within(lambda p: (-p[0], p[1], p[2])):
            draw(k, f)
    return make


def belt(name, draw, tags):
    def build():
        k = Plan("belt")
        draw(k, Belt(name))
        k.done(512, occlusion=2.5, sharp=32, margin=4)
    return entry(build, tags, "underside", "feet")


MODELS = {name: belt(name, draw, tags) for name, draw, tags in (
    ("factory-belt", middle, "25F104"),
    ("factory-belt-end", middle_end, "25F101 25F107 22F41 22F55"),
    ("factory-belt-side", side, "25F103 25F105"),
    ("factory-belt-corner-left", corner, "25F100 25F108 27F111"),
    ("factory-belt-corner-right", mirrored(corner), "25F102 25F106 22F40 22F42"),
)}
