"""The riveted blocks that the base workshops stack into large engine housings,
with the pipes and lifting gear on their walls. The maps stack them three and
four high and place them by the hundred, so every block is one light tile."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]


def stud(k, x, z, y, out, r, ink):
    """A bolt head with four sides and a flat front, standing on the face at y."""
    ring = lambda r, v: [(x - r, v, z - r / TALL), (x + r, v, z - r / TALL), (x + r, v, z + r / TALL), (x - r, v, z + r / TALL)]
    k.loft([ring(r, y), ring(r * 0.68, out)], ink, (False, True))


def core(k, x=0, X=24):
    """A dark core with a plate on the front, back and top."""
    k.slab((x, 1, 0), (X, 23, 19.3), "core")
    k.quad(2.6, 21.4, 1.6, 18.2, 23.1, "plate")
    k.quad(2.6, 21.4, 1.6, 18.2, 0.9, "plate", -1)
    k.loft([[(x, y, z), (24 - x, y, z), (24 - x, 24 - y, z), (x, 24 - y, z)] for x, y, z in ((1.6, 1.8, 19.3), (1.6, 1.8, 19.7), (2.2, 2.4, 19.95))], "plate", (False, True))


def edges(k, a=1.3, b=22.7):
    for x in (a, b):
        for i in range(5):
            stud(k, x, 2 + i * 4, 23, 23.95, 1.25, "bolt")


def block(louver):
    """Both kinds have a round hatch on top."""
    def draw(k):
        core(k)
        edges(k)

        def bar(z, h, y):
            ring = lambda x: [(x, 23, z - h), (x, y, z - h * 0.3), (x, y, z + h * 0.3), (x, 23, z + h)]
            k.loft([ring(2.6), ring(21.4)], "bar", (False, False), closed=False)

        if louver:
            for i in range(5):
                bar(2.6 + i * 3.75, 1.25, 23.9)
        else:
            bar(1.7, 0.8, 23.9)
            bar(18.2, 0.8, 23.9)
        for r, z, ink in ((5.6, 19.97, "core"), (3.9, 19.985, "bar")):
            k.face(circle(12, r, (12, 12), z), (12, 12, 18), ink)
    return draw


def crest(right):
    """The X-COM crest on the front, and sockets for a pipe rack on one side."""
    def draw(k):
        core(k, *((0, 22.6) if right else (1.4, 24)))
        edges(k, *((1.3, 21.2) if right else (2.8, 22.7)))

        def star(grow, y, ink):
            tips, waist = ((7.2, 8), (-7.2, 8), (-7.2, -8), (7.2, -8)), ((0, 3.2), (-2.7, 0), (0, -3.2), (2.7, 0))
            at = lambda p: (12 + p[0] * grow, y, 9.9 + p[1] * grow * 0.9)
            k.face([at(p) for p in waist], (12, 0, 10), ink)
            # Each arm is bowed on its long edges and cut square at the tip.
            for i, (x, z) in enumerate(tips):
                s, t, odd = math.copysign(1, x), math.copysign(1, z), i % 2
                k.face([at(p) for p in (waist[(i + 3) % 4], (x - (s * 2.6 if odd else 0), z - (0 if odd else t * 2.6)), (x, z), (x - (0 if odd else s * 2.6), z - (t * 2.6 if odd else 0)), waist[i])], (12, 0, 10), ink)

        star(1, 23.3, "crest")
        star(0.62, 23.4, "plate")
        k.slab((7, 8, 19.4), (17, 16, 19.98), "bar", ends=(False, True))
        with k.within((lambda p: (p[1], p[0], p[2])) if right else (lambda p: (24 - p[1], p[0], p[2]))):
            k.quad(2, 22, 0.8, 18.8, 22.7, "plate")
            for x in (4, 20):
                for i in range(5):
                    stud(k, x, 2.2 + i * 3.8, 22.7, 24, 1.7, "bolt")
    return draw


def rack(k):
    """Pipes in two stacks beside a boxed core, running along the x axis."""
    k.slab((0, 8, 1.4), (24, 16, 17), "plate")
    k.slab((0, 9.4, 17), (24, 14.6, 19.4), "bar", ends=(False, True))
    for s in (-1, 1):
        for i in range(5):
            k.rod((0, 12 + s * 8, 2 + i * 3.9), (24, 12 + s * 8, 2 + i * 3.9), 1.98, "brass" if i % 2 else "bar", 8)
        y, Y = sorted((12 + s * 4, 12 + s * 7))
        k.slab((10.6, y, 1), (13.4, Y, 18.6), "core")


def gleam(name):
    """A white, polished band along the upper slope of every rib, as the sprite
    has them. It has to be metal: only a mirror of the ceiling lights gets that
    bright on a map. The rest of a rib stays a dull gray."""
    n = Existing(bpy.data.materials[name])
    height = n.new("SeparateXYZ", {0: n.pos}).outputs["Z"]
    across = n.math("FRACT", n.math("DIVIDE", n.math("SUBTRACT", height, 2.6 * TALL), 3.3 * TALL))
    band = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", across, 0.76)), 0.34, 0.14)
    PAINT[name].update(color=n.mix(band, rgb(0x596161), rgb(0xE2E6EA)), metal=n.math("MULTIPLY", band, 0.7), rough=0.36)


def drum(k):
    """A quarter of the ribbed drum at each corner of a housing."""
    gleam("base-drum-quarter.tube.trim")
    # The first and the last side are half as wide as the others, so that a side
    # runs straight on into the next quarter and light crosses the seam evenly.
    half = pi / 20
    turns = [0, *(half * (1 + 2 * i) for i in range(5)), pi / 2]

    def turn(profile, ink):
        def point(r, z, i):
            r *= cos(half) if i in (0, 6) else 1
            return r * cos(turns[i]), r * sin(turns[i]), z
        with k.joined():
            for (r, z), (R, Z) in zip(profile, profile[1:]):
                for i in range(6):
                    face = [point(r, z, i), point(r, z, i + 1), point(R, Z, i + 1), point(R, Z, i)]
                    x, y, h = mean(face)
                    k.face(face, (x / 2, y / 2, h - 1), ink)

    ribs = [[(23.7, 0), (23.7, 0.9), (22, 2.6)], *([(22, z), (23.6, z + 1.6), (22, z + 3.3)] for z in (2.6 + 3.3 * i for i in range(5)))]
    for rib in ribs:
        turn(rib, "tube")
    turn([(22, 19.1), (21.4, 19.5)], "tube")
    turn([(21.4, 19.5), (0, 19.5)], "plate")
    # The cut sides follow the outline of the ribs, so nothing stands out of the
    # grooves where two quarters meet.
    for move in (lambda p: p, lambda p: (p[1], p[0], p[2])):
        for outline in ([(0, 0), (22, 0), (22, 19.1), (21.4, 19.5), (0, 19.5)], [(22, 0), *ribs[0]], *ribs[1:]):
            k.face([move((r * cos(half), 0, z)) for r, z in outline], move((10, 1, 9)), "core")
    for i in range(3):
        with k.at(0, 0, 0, 18 + 27 * i), k.joined():
            path = [(23.9, 0.4), (23.9, 18.2), (21.4, 19.92), (9, 19.92)]
            for j, ((r, z), (R, Z)) in enumerate(zip(path, path[1:])):
                inside = ((r + R) / 2 - 2, 0, (z + Z) / 2 - 1.5)
                k.face([(r, -0.7, z), (r, 0.7, z), (R, 0.7, Z), (R, -0.7, Z)], inside, "strap")
                for h in (-0.7, 0.7):
                    k.face([(r, h, z), (R, h, Z), (R - (1.6 if j < 2 else 0), h, Z - 0.5), (r - 1.6, h, z - (0.5 if j > 1 else 0))], inside, "strap")


def siding(k):
    """Clapboard at the back edge of a tile, with whatever hangs on it. All of
    these face up the y axis."""
    k.slab((0, 0, 0), (24, 0.9, 19.95), "siding")
    for i in range(4):
        z = i * 4.9
        k.loft([[(x, 0.9, z), (x, 1.9, z), (x, 1, z + 4.6), (x, 0.9, z + 4.6)] for x in (0, 24)], "siding")


RAIL = (12, 15.3)


def tripod(s):
    """It holds one end of the lifting rail, and stands on the side s."""
    def draw(k):
        siding(k)
        y, z = RAIL
        x, end = 12 - s * 8, 12 + s * 12
        k.rod((x, y, z), (end, y, z), 1, "brass", 8)
        k.upright((x, y), [(0, z - 1.25), (1.2, z - 1.0), (1.9, z - 0.3), (1.9, z + 0.3), (1.2, z + 1.0), (0, z + 1.25)], "brass", 12)
        for X, Y in ((x - s * 3, 21.5), (x + s * 13, 21.5), (x - s * 3, 4), (x + s * 13, 4)):
            k.rod((x, y, z - 0.6), (X, Y, 0.5), 0.75, "brass", 7, (False, True))
            k.upright((X, Y), [(0.95, 0.02), (0.95, 0.5), (0.7, 1.0), (0, 1.0)], "chain", 8)
    return draw


def hoist(k):
    """Hooks on the rail carry a striped bumper on chains."""
    siding(k)
    y, z = RAIL
    k.rod((0, y, z), (24, y, z), 0.8, "chain", 6)
    for x in (4, 12, 20):
        k.rod((x, y, z), (x, 1.6, z + 2.6), 0.75, "brass", 6, (False, False))
        k.slab((x - 1.1, y - 1.3, z - 1), (x + 1.1, y + 1.3, z + 0.9), "chain")
        for u in (-1.1, 1.1):
            k.rod((x + u, y, z - 1), (x + u, y, 7), 0.3, "chain", 4, (False, False))
    k.slab((0, y - 0.8, 3.4), (24, y + 0.8, 8), "chain")
    for i in range(4):
        x = 0.4 + i * 6
        for v, inside in ((y + 0.86, 0), (y - 0.86, 24)):
            k.face([(x, v, 3.6), (x + 3, v, 3.6), (x + 5.4, v, 7.8), (x + 2.4, v, 7.8)], (x, inside, 5), "hazard")


def arches(k):
    """Two arched covers from the wall to the floor, with a bright tread on each."""
    siding(k)
    n = 7
    at = lambda r, i, x: (x, 1.4 + r * cos(i * pi / 2 / n), r * 0.66 * sin(i * pi / 2 / n))
    for x, X in ((2.6, 10.4), (13.6, 21.4)):
        for l, r, ink in ((x, x + 1.8, "core"), (x + 1.8, X - 1.8, "chrome"), (X - 1.8, X, "core")):
            with k.joined():
                for i in range(n):
                    k.face([at(18.8, i, l), at(18.8, i, r), at(18.8, i + 1, r), at(18.8, i + 1, l)], ((l + r) / 2, 1.4, 0), ink)
        for u, s in ((x, 1), (X, -1)):
            k.face([at(0, 0, u), *[at(18.8, i, u) for i in range(n + 1)]], (u + s, 4, 2), "core")


def elbow(k):
    """A chrome elbow from a flange on the floor to one on the wall."""
    siding(k)
    k.upright((12, 12.6), [(6.4, 0.02), (6.4, 0.9), (4.6, 1.4), (4.6, 2.2), (0, 2.2)], "core", 14)
    k.turned((12, 1.6, 8.6), (12, 5, 8.6), [(5.6, 0), (5.6, 1.1), (4.4, 1.6), (0, 1.6)], "core", 14)
    path = [(12.6, 1.8)] + [(6.6 + 6 * cos(i * pi / 10), 4.9 + 6 * sin(i * pi / 10) / TALL) for i in range(6)] + [(2.6, 8.6)]
    k.hose([(12, y, z) for y, z in path], 3.3, "chrome", 12, (False, False))


LOOK = {
    "core": ("dark", 0x1E1628, "paint"), "plate": ("plate", 0x666C6A, "case"), "bolt": ("trim", 0xA8A8A4, "steel"), "bar": ("trim", 0x969894, "steel"),
    "crest": ("paint", 0x94140C, "satin"), "brass": ("trim", 0xB09A80, "steel"), "tube": ("trim", 0xAEB4B8, "polish"), "strap": ("paint", 0x62301A, "satin"),
    "siding": ("paint", 0x8E8E8C, "paint"), "chain": ("dark", 0x3C3C44, "steel"), "hazard": ("paint", 0xE0C850, "satin"), "chrome": ("trim", 0xBCC2C8, "chrome"),
}
pick = lambda *names, **more: {**{n: LOOK[n] for n in names}, **more}
GOLD = ("paint", 0xC49C4C, "satin")
BACK = ["the plain back"]
MODELS = library(
    base_hull_block=prop((102, 115), block(False), pick("core", "plate", "bolt", "bar"), size=256, crease=62, guesses=BACK),
    base_hull_louver=prop((103,), block(True), pick("core", "plate", "bolt", "bar"), size=256, crease=62, guesses=BACK),
    base_crest_block_right=prop((110, 111), crest(True), pick("core", "plate", "bolt", "bar", "crest"), size=256, crease=62, guesses=BACK),
    base_crest_block_left=prop((101, 113), crest(False), pick("core", "plate", "bolt", "bar", "crest"), size=256, crease=62, guesses=BACK),
    base_pipe_rack=prop((100, 112), rack, pick("core", "plate", "bar", "brass"), size=256, crease=50),
    base_drum_quarter=prop((104, 116, 122, 123), drum, pick("core", "plate", "tube", "strap"), size=256, bevel=0, guesses=["the plain cut sides"]),
    base_hoist_end_left=prop((105,), tripod(1), pick("siding", "chain", brass=GOLD), size=256, crease=55, guesses=BACK),
    base_hoist_end_right=prop((107,), tripod(-1), pick("siding", "chain", brass=GOLD), size=256, crease=55, guesses=BACK),
    base_hoist_rail=prop((106, 118), hoist, pick("siding", "chain", "hazard", brass=GOLD), size=256, crease=62, guesses=BACK),
    base_arched_cover=prop((108, 120), arches, pick("siding", "core", "chrome"), size=256, guesses=BACK),
    base_wall_elbow=prop((109, 121), elbow, pick("siding", "core", "chrome"), size=256, guesses=BACK),
)
