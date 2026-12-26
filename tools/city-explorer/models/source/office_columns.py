"""The columns of the Offices, two of which also stand in the Temple of Sirius.

06F24, 06F25: a round marble shaft on a gilt cushion.
06F31, 06F32: a fluted bronze shaft on a block of dark stone.
06F39, 06F40: a turned gilt column whose two halves take turns up a stack.
06F75, 06F76: a square sandstone pier with an arched niche in each side. Its foot
is the same stone, so one model serves both.

The maps stack them up to four high. Every part therefore fills its storey from 0 to
20, ends on the ring that the next one starts with, and has paint that repeats over
one storey. A shaft has a lid for a view cut off above it, but nothing closes its foot,
which always stands on something. z = 0 is the bottom of the floor slab, whose top
hides the first two steps."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

STOREY = 20
# A hair under the storey, so that a part stays inside its own. The maps make a model
# taller by 4 parts in a million, and a wider gap would show single pixels of the lid.
TOP = 19.9999


def looped(n, scale, detail=3, rough=0.55, distort=0.0, shift=0.0, stretch=1.0):
    """Noise that is the same at the top and the foot of a storey: the height runs
    round a circle in two of its four directions. stretch draws it out upwards."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    turn = n.math("MULTIPLY", z, TAU / (STOREY * TALL))
    r = STOREY * TALL / TAU / stretch
    at = n.new("CombineXYZ", {0: n.math("ADD", x, shift), 1: y, 2: n.math("MULTIPLY", n.math("COSINE", turn), r)}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": n.math("MULTIPLY", n.math("SINE", turn), r), "Scale": scale, "Detail": detail,
                              "Roughness": rough, "Distortion": distort}, noise_dimensions="4D").outputs[0]


def marble(n, c, r):
    """White clouds between blue-black veins."""
    v = looped(n, 0.42, 2, 0.5, 0.5, stretch=1.6)
    c = rgb(0x0E1220)
    for low, high, color in ((0.42, 0.46, 0x24406E), (0.465, 0.495, 0x7F8B92), (0.50, 0.56, 0xD6D7D9)):
        c = n.mix(n.ramp(v, low, high), c, rgb(color))
    return c, r, None


def patina(n, c, r):
    """Bronze gone brown and olive, black at the bottom of the flutes."""
    x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
    out = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
    c = n.mix(n.math("MULTIPLY", n.ramp(looped(n, 0.35), 0.40, 0.60), 0.85), c, rgb(0xB0A07A))
    c = n.mix(n.math("MULTIPLY", n.ramp(looped(n, 0.9, shift=40), 0.5, 0.7), 0.7), c, rgb(0xF2B86C))
    c = n.mix(n.math("MULTIPLY", n.ramp(out, 9.6, 6.8), 0.8), c, rgb(0x443022))
    return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", looped(n, 1.2), 0.5), 0.3)), None


def masonry(n, c, r):
    """Dark stone in staggered courses, sooty at the foot, with chalk run down from the top."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    along = n.math("ADD", x, y)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.4, 4), 0.38, 0.62), 0.75), c, rgb(0x7D7A76))
    brick = n.new("TexBrick", {"Vector": n.new("CombineXYZ", {0: along, 1: z}).outputs[0], "Scale": 1.0, "Mortar Size": 0.22,
                               "Mortar Smooth": 1.0, "Brick Width": 8.0, "Row Height": 6.4}, offset=0.5).outputs["Fac"]
    c = n.mix(n.math("MULTIPLY", brick, 0.75), c, rgb(0x2C2C2A))
    streak = n.ramp(n.noise(1.0, 2, n.new("CombineXYZ", {0: n.math("MULTIPLY", along, 0.55), 1: n.math("MULTIPLY", z, 0.05), 2: n.math("MULTIPLY", n.math("SUBTRACT", x, y), 0.55)}).outputs[0]), 0.56, 0.66)
    run = n.math("MULTIPLY", n.ramp(z, 4, 12), n.ramp(z, 24, 17))
    c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", streak, run), 0.75), c, rgb(0x98A49C))
    return n.mix(n.math("MULTIPLY", n.ramp(z, 15, 3), 0.6), c, rgb(0x343434)), r, None


def sandstone(n, c, r):
    c = n.mix(n.math("MULTIPLY", n.ramp(looped(n, 0.25), 0.4, 0.65), 0.55), c, rgb(0xA68A71))
    return c, r, (looped(n, 3.0, 2), 0.05)


def lid(k, ring, ink):
    """The top of a part. On metal its ink is darker than the sides, because the light
    from above falls full on it and single pixels of it can show between two storeys."""
    k.face(ring, (0, 0, 0), ink)


def disc(radius, sides, z=TOP):
    return [(radius * cos((j + 0.5) * TAU / sides), radius * sin((j + 0.5) * TAU / sides), z) for j in range(sides)]


# ---------------------------------------------------------------- marble

ROUND, GIRTH = 20, 5.7


def marble_column(name, foot):
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        stone = f.new("marble.plate", 0xC8CACC, 0.22, custom=marble)
        k.lathe([(GIRTH, 5 if foot else 0), (GIRTH, TOP)], stone, sides=ROUND)
        lid(k, disc(GIRTH, ROUND), stone)
        if foot:
            # Two rolls with a groove between them, and a top that swells up to the shaft.
            gold = f.new("gilt.trim", 0xD2A94E, 0.32, 0.7, vary=(0xA67C3A, 0.4, 0.6), grime=(0x3A2C18, 0.85))

            def ring(half, z):
                c = 1.7 - (9.7 - half) * 0.2
                turns = [(q * pi / 2 + t * pi / 4) for q in range(4) for t in range(3)]
                mid = [(sx * (half - c), sy * (half - c)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                return [(mid[i // 3][0] + c * cos(a), mid[i // 3][1] + c * sin(a), z) for i, a in enumerate(turns)]
            steps = ((8.6, 0), (8.6, 1.7), (9.5, 2.1), (9.75, 2.7), (9.5, 3.3), (8.9, 3.65), (9.5, 4.0), (9.75, 4.6), (9.4, 5.2), (8.4, 5.6), (3.9, 6.6))
            k.loft([ring(*s) for s in steps], gold, caps=False)
        k.done(512, occlusion=2.5, margin=16, sharp=60)
    return build


# ---------------------------------------------------------------- bronze

# Distance from the middle of a rib in 128ths of a turn, and the radius there.
RIB = ((-4, 7.7), (-3, 9.6), (-2, 10.2), (0, 10.42), (2, 10.2), (3, 9.6), (4, 7.7), (8, 6.65))


def fluted_column(name, foot):
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        bronze = f.new("bronze.trim", 0xDC9A62, 0.45, 0.5, custom=patina)
        ring = lambda z: [(r * cos(a), r * sin(a), z) for a, r in (((i * 16 + 8 + j) * TAU / 128, r) for i in range(8) for j, r in RIB)]
        low = 16 if foot else 0
        with k.part():
            for a, b, c, d in zip(ring(low), ring(low)[1:] + ring(low)[:1], ring(TOP)[1:] + ring(TOP)[:1], ring(TOP)):
                k.face([a, b, c, d], (0, 0, (low + TOP) / 2), bronze)
        lid(k, ring(TOP), f.new("cut.plate", 0x664B36, 0.6))
        if foot:
            # The block stops a hair inside its tile, behind the face of a wall that shares it.
            stone = f.new("stone.plate", 0x504F4E, 0.5, custom=masonry)
            edge = f.new("edge.plate", 0xA9ABAB, 0.3, vary=(0x747676, 0.5, 0.5))
            half = 11.95
            square = lambda h, z: [(h, h, z), (-h, h, z), (-h, -h, z), (h, -h, z)]
            k.loft([square(half, 0), square(half, 14.6)], stone, caps=False)
            k.loft([square(half, 14.6), square(half, 15.5), square(half - 0.8, 16)], edge, caps=False)
            lid(k, square(half - 0.8, 16), f.new("top.plate", 0x3C3C3A, 0.4, vary=(0x55534F, 0.4, 0.6)))
            k.lathe([(11, 16), (11, 16.35), (10.6, 16.6), (6, 16.6)], bronze, sides=24)
        k.done(512, occlusion=2.5, margin=16, sharp=50)
    return build


# ------------------------------------------------------------------ gilt

LOWER = ((11.5, 0), (12, 0.5), (12, 3.2), (11.4, 3.8), (11.2, 4.6), (9.9, 5.1), (9.9, 6.4), (9.2, 6.9), (9.9, 7.5), (9.9, 11),
         (9.1, 12), (7.1, 13), (6.9, 14), (5.1, 15.4), (5, 18), (7, 18.9), (7, TOP))
UPPER = ((7, 0), (7, 1.9), (5, 2.7), (5, 7.2), (6.9, 8.4), (7.2, 9.3), (9.1, 10.6), (9.9, 11.6), (9.9, 13.4), (9.3, 13.9), (9.9, 14.4),
         (9.9, 17.2), (11.2, 18.2), (12, 18.9), (12, 19.5), (11.5, TOP))


def gilt_column(name, outline):
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        gold = f.new("gilt.trim", 0xF4C662, 0.36, 0.65, vary=(0xA87E50, 0.4, 0.8), grime=(0x36281A, 1.0), grime_size=2.2)
        k.lathe(outline, gold, sides=24)
        lid(k, disc(outline[-1][0], 24), f.new("cut.plate", 0x6E5C3E, 0.6))
        k.done(512, occlusion=2.5, margin=16, sharp=42)
    return build


# ------------------------------------------------------------- sandstone


SILL = 3


def arch(half, spring, points=8):
    """The outline of a niche from the foot of one jamb over the arch to the other."""
    bow = [(-half * cos(i * pi / points), spring + half * sin(i * pi / points) / TALL) for i in range(points + 1)]
    return [(-half, 0), (-half, SILL), *bow, (half, SILL), (half, 0)]


def pier():
    """The niches run out into the face at their feet, so that the pier is a plain
    square where two storeys meet. Its top edge has the same corners as its foot, or
    single pixels would show through between two storeys."""
    k, f = Plan("column"), Finish("office-square-column", bevel=0)
    stone = f.new("stone.plate", 0xBCA48B, 0.8, custom=sandstone, grime=(0x4E3C2C, 0.8), grime_size=1.8)
    half, outer, inner = 5.75, arch(3.6, 13.4), arch(2.1, 9.8)
    left = [(-half, 0), (-half, SILL), (-half, 13.4), (-half, TOP), (-3.6, TOP), (-2.1, TOP)]
    box = [*left, (0, TOP), *[(-x, z) for x, z in left[::-1]]]
    rim = []
    at = lambda p, deep: (p[0], half - deep * min(1, p[1] / SILL), p[1])

    def wall(hole, frame, deep):
        """The flat part between a niche and the outline round it."""
        for quad in zip(hole, hole[1:], frame[1:], frame):
            k.face([at(p, deep) for p in quad], (0, 0, 10), stone)

    def reveal(line, front, back):
        spring = line[2][1]
        for a, b in zip(line, line[1:]):
            x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            k.face([at(a, front), at(b, front), at(b, back), at(a, back)], (x * 1.3, half - (front + back) / 2, z + max(0, z - spring) * 0.3), stone)

    for side in range(4):
        with k.at((0, 0, 0), side * 90), k.part():
            wall(outer, box, 0)
            reveal(outer, 0, 0.8)
            wall(inner, outer, 0.8)
            reveal(inner, 0.8, 1.6)
            k.face([at(p, 1.6) for p in inner[1:-1]], (0, 0, 10), stone)
            k.face([at(p, 1.6) for p in (*inner[:2], *inner[-2:], (0, 0))], (0, 0, 10), stone)
            rim += [k.place(at(p, 0)) for p in box[-4:2:-1]]
    lid(k, rim, stone)
    k.done(512, occlusion=2.0, margin=16, sharp=35)


MODELS = {
    "office-marble-column-foot": entry(marble_column("office-marble-column-foot", True), "06F24", "back"),
    "office-marble-column": entry(marble_column("office-marble-column", False), "06F25", "back"),
    "office-fluted-column-foot": entry(fluted_column("office-fluted-column-foot", True), "06F31", "back"),
    "office-fluted-column": entry(fluted_column("office-fluted-column", False), "06F32", "back"),
    "office-gilt-column-lower": entry(gilt_column("office-gilt-column-lower", LOWER), "06F39", "back"),
    "office-gilt-column-upper": entry(gilt_column("office-gilt-column-upper", UPPER), "06F40", "back"),
    "office-square-column": entry(pier, "06F75 06F76", "back", "right half of the niches"),
}
