"""Columns that carry the storeys of the Corporate HQ, the Park and the Astrodome.

A column is one foot and any number of shafts above it. Each fills its storey from 0 to
TOP, so a stack closes, and the foot goes through the floor slab to the storey below.
Sections were measured on the sprites, where a unit across is a pixel and a step up two.

A shaft stands on itself, so its paint repeats after one storey: use looped() and never
noise(), and no wear or grime, whose noise doesn't repeat. The shade of the corners would
fade at both open ends, so PLAIN bakes none and the paint darkens the hollows instead.
Foot and shaft share their paints, so they also agree where they meet. No part has a
bottom, which nobody sees."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A tile ends below 20, where the next one begins.
TOP = 19.9999
STOREY = 20 * TALL
PLAIN = 0.01


# ----------------------------------------------------------------- paint


def spot(n):
    """x, y and the height in map steps."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    return x, y, n.math("DIVIDE", z, TALL)


def distance(n):
    x, y, _ = spot(n)
    return n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))


def looped(n, scale, rise, detail=3):
    """Noise that is the same at the foot and the top of a storey. scale is across and
    rise along the column, both in features per unit."""
    x, y, z = spot(n)
    turn = n.math("MULTIPLY", z, TAU / 20)
    far = rise * STOREY / TAU
    ring = [n.math("MULTIPLY", n.math(way, turn), far) for way in ("COSINE", "SINE")]
    at = n.new("CombineXYZ", {0: n.math("MULTIPLY", x, scale), 1: n.math("MULTIPLY", y, scale), 2: ring[0]}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": ring[1], "Scale": 1.0, "Detail": detail}, noise_dimensions="4D").outputs[0]


def blend(n, c, hexa, mask, amount=1.0):
    return n.mix(n.math("MULTIPLY", mask, amount), c, rgb(hexa))


def below(n, low, high, ragged=0.0):
    """1 under a height and 0 above another. ragged moves the edge up and down."""
    z = spot(n)[2]
    if ragged:
        z = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", looped(n, 0.55, 0.05), 0.5), ragged))
    return n.math("SUBTRACT", 1.0, n.ramp(z, low, high))


def brass(foot):
    def make(n, c, r):
        c = blend(n, c, 0x7E7440, n.math("SUBTRACT", 1.0, n.ramp(distance(n), 8.75, 9.75)), 0.65)
        c = blend(n, c, 0xBA9669, n.ramp(looped(n, 0.6, 0.05), 0.45, 0.7), 0.35)
        if foot:
            c = blend(n, c, 0x4A3D22, below(n, 6.5, 13.5, 5), 0.75)
        return c, r, None
    return make


def veins(dark, amount, foot=None):
    """Polished marble. foot is the color that climbs from the floor."""
    def make(n, c, r):
        c = blend(n, c, dark, n.ramp(looped(n, 0.5, 0.05, 5), 0.42, 0.66), amount)
        if foot:
            c = blend(n, c, foot, below(n, 6, 10.5, 8), 0.9)
        return c, r, None
    return make


def sandstone(n, c, r):
    c = blend(n, c, 0xA59781, n.ramp(looped(n, 0.3, 0.12, 4), 0.4, 0.65), 0.6)
    grit = looped(n, 1.6, 1.2, 2)
    c = blend(n, c, 0xC28E80, n.ramp(grit, 0.64, 0.74), 0.4)
    return c, r, (grit, 0.05)


def streaks(dark, amount):
    def make(n, c, r):
        return blend(n, c, dark, n.ramp(looped(n, 0.8, 0.08), 0.42, 0.68), amount), r, None
    return make


# Three tiles fill a side and eight rows a storey, so rows go on in the next one.
WIDE, HIGH = 4.0, STOREY / 8


def tiles(joint, lid=False):
    def make(n, c, r):
        x, y, z = spot(n)
        if lid:
            across, up, high = x, n.math("ADD", y, 2.0), WIDE
        else:
            normal = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[0]
            side = n.math("GREATER_THAN", n.math("ABSOLUTE", normal), 0.5)
            across = n.math("ADD", n.math("MULTIPLY", y, side), n.math("MULTIPLY", x, n.math("SUBTRACT", 1.0, side)))
            up, high = n.math("MULTIPLY", z, TALL), HIGH
        cells = [n.math("ADD", n.math("DIVIDE", n.math("ADD", across, 2.0), WIDE), 20.0), n.math("ADD", n.math("DIVIDE", up, high), 20.0)]
        # Distance to the nearest joint, in units.
        gaps = [n.math("MULTIPLY", n.math("SUBTRACT", 0.5, n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", q), 0.5))), size) for q, size in zip(cells, (WIDE, high))]
        face = n.ramp(n.math("MINIMUM", *gaps), 0.16, 0.42)
        tone = n.new("TexWhiteNoise", {"Vector": n.new("CombineXYZ", {0: n.math("FLOOR", cells[0]), 1: n.math("FLOOR", cells[1])}).outputs[0]}, noise_dimensions="2D").outputs[0]
        c = blend(n, c, 0xCFCFCC, tone, 0.6)
        gap = n.math("SUBTRACT", 1.0, face)
        return blend(n, c, joint, gap), n.math("ADD", r, n.math("MULTIPLY", gap, 0.5)), (face, 0.12)
    return make


# ---------------------------------------------------------------- shapes


def around(points):
    """An outline from (degrees, radius)."""
    return [(r * cos(math.radians(a)), r * sin(math.radians(a))) for a, r in points]


def shaft(k, outline, ink, lid, heights=(0, TOP), grow=lambda z: 1):
    """A column with the same outline all the way up, or scaled by grow, and a lid."""
    rings = [[(x * grow(z), y * grow(z), z) for x, y in outline] for z in heights]
    k.loft(rings, ink, caps=False)
    k.face(rings[-1], (0, 0, 0), lid)


# Twelve hollows between narrow edges, with an edge on every axis.
FLUTED = around([(30 * i + a, r) for i in range(12) for a, r in ((-2.5, 9.9), (2.5, 9.9), (8, 9.05), (15, 8.7), (22, 9.05))])


def brass_column(foot):
    def build():
        name = "brass-column-foot" if foot else "brass-column"
        k, f = Plan("column"), Finish(name, bevel=0)
        metal = f.brass("shaft", 0xE2D67E, custom=brass(foot))
        lid = f.paint("lid", 0x857A45, 0.6)
        shaft(k, FLUTED, metal, lid, (5.8, TOP) if foot else (0, TOP))
        if foot:
            ring = f.wood("ring", 0x8A5C2A, "z", 0.5, 0.4)
            k.lathe([(11.95, 0), (11.95, 5), (11.5, 5.8), (10, 6.3), (8.6, 6.3)], ring, sides=24)
        k.done(512, occlusion=PLAIN, margin=4)
    return build


# Four broad lobes between narrow ribs, which stand on the axes.
RIBBED = around([(90 * i + a, r) for i in range(4) for a, r in ((-4.5, 6.05), (4.5, 6.05), (9, 5.5), (17, 5.85), (31, 6), (45, 6), (59, 6), (73, 5.85), (81, 5.5))])


def ribbed_column(name, stone, rib, foot, lid):
    """stone is a color with its veins. foot is the color that climbs from the floor."""
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        body = f.glaze("stone", stone[0], custom=veins(*stone[1:], foot))
        edge = f.new("rib.trim", rib[0], rib[1], rib[2], custom=veins(rib[3], 0.5, foot))
        ink = lambda band, side: edge if side % 9 in (0, 1, 8) else body
        flare = lambda z: 1.09 if z < 5 else 1
        shaft(k, RIBBED, ink, f.paint("lid", lid, 0.5), (0, 4.6, 6.8, TOP) if foot else (0, TOP), flare if foot else lambda z: 1)
        k.done(512, occlusion=PLAIN, margin=4)
    return build


def tiled_pillar(name, joint):
    def build():
        k, f = Plan("pillar"), Finish(name, bevel=0)
        # The middle ring keeps the shade of the floor near the floor.
        shaft(k, corners(6, 6), f.glaze("tile", 0xE9E9E7, custom=tiles(joint)), f.glaze("lid", 0xE9E9E7, custom=tiles(joint, True)), (0, 7, TOP))
        k.done(512, occlusion=PLAIN, margin=4)
    return build


def arch(k, ink, turn, left, right, spring, peak, out):
    """A panel with a round head, raised from the side of the pier that a turn brings to +x."""
    middle, half = (left + right) / 2, (right - left) / 2
    line = [(left, 0), (right, 0)] + [(middle + half * cos(a), spring + (peak - spring) * sin(a)) for a in (i * pi / 6 for i in range(7))]
    with k.at((0, 0, 0), turn), k.part():
        inside = (0, middle, spring / 2)
        k.face([(out, y, z) for y, z in line], inside, ink)
        for (y, z), (Y, Z) in zip(line[1:], line[2:] + line[:1]):
            k.face([(out, y, z), (out, Y, Z), (5.6, Y, Z), (5.6, y, z)], inside, ink)


def sandstone_pier(foot):
    def build():
        name = "sandstone-pier-foot" if foot else "park-sandstone-pier"
        k, f = Plan("pier"), Finish(name, bevel=0)
        stone = f.new("stone.plate", 0xBCA58D, 0.8, custom=sandstone)
        rings = [[(x, y, z) for x, y in rect((-5.75, -5.75), (5.75, 5.75), cut)] for z, cut in (((0, 0.7), (7, 0.7), (15, 0.35), (TOP, 0.35)) if foot else ((0, 0.35), (TOP, 0.35)))]
        k.loft(rings, stone, caps=False)
        k.face(rings[-1], (0, 0, 0), stone)
        if foot:
            # The sprite shows two sides, with the lower arch towards the outer corner on
            # both. The far sides mirror them.
            for turn, way in ((0, 1), (90, -1), (180, 1), (270, -1)):
                for left, right, spring, peak, out in ((-4.25, 3.6, 10.4, 15.2, 6.1), (-4.9, 0.7, 5.8, 9.9, 6.45)):
                    arch(k, stone, turn, *sorted((left * way, right * way)), spring, peak, out)
        k.done(512, occlusion=2.5, margin=4)
    return build


def steel_cluster(foot):
    """Four steel rods and four copper slats round a core. At the foot the rods stand in
    sleeves before a drum."""
    def build():
        name = "steel-cluster-foot" if foot else "steel-cluster"
        k, f = Plan("cluster"), Finish(name, bevel=0)
        steel = f.steel("rod", 0x64727A, 0.42, 0.5, custom=streaks(0x4A565C, 0.6))
        slat = f.paint("slat", 0xC08A55, 0.4, custom=streaks(0x8A5A34, 0.5))
        bright, deep = f.paint("core", 0xC26A30, 0.42, custom=streaks(0xA65C48, 0.6)), f.paint("stripe", 0x86402A, 0.45, custom=streaks(0x6A3020, 0.6))
        start = 11 if foot else 0
        ring = lambda r, z, sides: [(r * cos((i + 0.5) * TAU / sides), r * sin((i + 0.5) * TAU / sides), z) for i in range(sides)]
        core = [ring(5, z, 12) for z in (start, TOP)]
        k.loft(core, lambda _, side: deep if side % 2 else bright, caps=False)
        k.face(core[-1], (0, 0, 0), bright)

        def bar(ink, at, along, across, low, high, cut, lid=0):
            """An upright bar with cut corners, at a distance from the middle. lid bevels its top."""
            layers = [(low, 0), (high, 0)] + ([(high + lid * 0.6, lid)] if lid else [])
            rings = [[(x, y, z) for x, y in rect((at - along + e, -across + e), (at + along - e, across - e), cut)] for z, e in layers]
            with k.part():
                k.loft(rings, ink, caps=False)
                k.face(rings[-1], (at, 0, 0), ink)

        for turn in range(4):
            with k.at((0, 0, 0), 45 + 90 * turn):
                bar(steel, 9.9, 1.4, 2.1, start, TOP, 0.6)
                if foot:
                    bar(steel, 10.6, 2.1, 3.5, 0, 11.7, 0.9, 0.5)
            with k.at((0, 0, 0), 90 * turn):
                bar(slat, 8.4, 0.7, 1, 0, TOP, 0)
        if foot:
            k.lathe([(8.4, 0), (8.4, 11.2), (8, 11.6), (4.6, 11.6)], lambda band: bright, sides=16)
        k.done(512, occlusion=2.0, margin=4)
    return build


MODELS = {
    "brass-column-foot": entry(brass_column(True), "07F31", "far side"),
    "brass-column": entry(brass_column(False), "07F32", "far side"),
    "green-marble-column": entry(ribbed_column("green-marble-column", (0x9CBCA6, 0x7F9486, 0.7), (0xB9C2BA, 0.3, 0.0, 0x8A968E), 0xB4B6B2, 0x61554A), "07F89", "far side"),
    "black-marble-column-foot": entry(ribbed_column("black-marble-column-foot", (0x1B1B1D, 0x0C0C0E, 0.6), (0x9A8458, 0.35, 0.6, 0x61513C), 0x84602C, 0x5E4C38), "07F91", "far side"),
    "black-marble-column": entry(ribbed_column("black-marble-column", (0x1B1B1D, 0x0C0C0E, 0.6), (0x9A8458, 0.35, 0.6, 0x61513C), None, 0x1B1B1D), "07F92", "far side"),
    "tiled-pillar": entry(tiled_pillar("tiled-pillar", 0xA2A4A4), "07F125 07F126", "far side"),
    "tiled-pillar-ivory": entry(tiled_pillar("tiled-pillar-ivory", 0xB4AE88), "10F176", "far side"),
    "steel-cluster-foot": entry(steel_cluster(True), "11F48", "far side"),
    "steel-cluster": entry(steel_cluster(False), "11F49", "far side"),
    "sandstone-pier-foot": entry(sandstone_pier(True), "11F59", "far side"),
    "park-sandstone-pier": entry(sandstone_pier(False), "11F60", "far side"),
}
