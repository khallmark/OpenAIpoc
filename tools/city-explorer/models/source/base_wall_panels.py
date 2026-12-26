"""Railings, blast doors and equipment panels that stand in place of a wall in
the X-COM base. A wall runs along the x axis of its tile, 3 units deep from
y=0, and the room lies toward +y. Tiles repeat edge to edge and floor on floor,
so whatever reaches an edge ends exactly there."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]
TOP = 19.97  # a hair below the next storey


def bar(k, a, b, w, y, Y, ink):
    """A flat bar of true width w between two points (x, z) of the wall."""
    dx, dz = b[0] - a[0], (b[1] - a[1]) * TALL
    n = math.hypot(dx, dz)
    ox, oz = -dz / n * w / 2, dx / n * w / 2 / TALL
    k.loft([[(x + s * ox, v, z + s * oz) for s, v in ((-1, y), (1, y), (1, Y), (-1, Y))] for x, z in (a, b)], ink)


def plate(k, outline, y, Y, ink):
    """A convex outline of (x, z), from y to Y."""
    k.loft([[(x, v, z) for x, z in outline] for v in (y, Y)], ink)


def corners(k):
    """The top rail with a brass corner piece at each end. What runs into a corner
    piece stops inside it: two ends on the edge of the tile would flicker."""
    k.slab((1, 0.9, 18.9), (23, 2.7, 19.9), "rail")
    for x, X, a, b in ((0, 5.5, 0, 1.9), (18.8, 24, 22.1, 24)):
        k.slab((x, 0.5, 18.75), (X, 3, TOP), "brass")
        k.slab((a, 0.6, 17.2), (b, 2.9, 18.75), "brass")


def post(k, x):
    k.slab((x - 1, 0.6, 0), (x + 1, 2.2, 18.9), "post")
    k.block((x - 1.8, 0.25, 1.7), (x + 1.8, 3, 4.6), "foot", 0.3)


def rungs(k, *starts):
    for z, (a, b) in zip((3.1, 8.5, 13.8), starts):
        k.rod((a, 2.3, z), (b, 2.3, z), 0.62, "rung", 6)


def railing(k):
    corners(k)
    for x in (8.3, 20.3):
        post(k, x)
    rungs(k, (0, 24), (0, 24), (0, 24))


def stiffened(k, outline, edge, strut, feet, posts, starts):
    """A railing whose end is stiffened by a dark web plate and a strut."""
    corners(k)
    plate(k, outline, 0.65, 2, "web")
    for a, b in zip(edge, edge[1:]):
        bar(k, a, b, 0.8, 0.4, 2.5, "rust")
    bar(k, *strut, 1.5, 0.9, 2.4, "strut")
    for x in posts:
        post(k, x)
    for x in feet:
        k.block((x - 1.4, 0.4, 1.7), (x + 1.4, 2.9, 4.4), "foot", 0.3)
    rungs(k, *starts)


def left_end(k):
    stiffened(k, [(0, 1.7), (8.4, 1.7), (3, 18.9), (1, 18.9), (0, 17.2)], [(8.2, 2.2), (3.1, 18.5)], ((7.6, 18.6), (15.4, 3)), (15.4,), (20.3,),
              ((8.3, 24), (6.5, 24), (4.9, 24)))
    k.block((3.2, 0.5, 16.8), (7, 2.8, 18.9), "foot", 0.3)
    for i in range(6):
        k.quad(1.2, 2.2, 2.6 + i * 2.5, 3.8 + i * 2.5, 2.04, "hole")
        if i < 3:
            k.quad(4, 5, 2.6 + i * 2.5, 3.8 + i * 2.5, 2.04, "hole")


def right_end(k):
    stiffened(k, [(18.6, 1.7), (23.5, 1.7), (23.5, 12.3)], [(18.9, 2.2), (23.4, 12.2)], ((21.4, 17.6), (14.2, 3)), (14.2,), (8.3,),
              ((0, 19.4), (0, 21.6), (0, 22.6)))
    k.slab((22.6, 0.6, 0), (24, 2.2, 17.2), "post")
    k.block((19.6, 0.5, 16.8), (23.6, 2.8, 18.9), "foot", 0.3)
    for x, n in ((21, 2), (22, 3)):
        for i in range(n):
            k.quad(x - 0.4, x + 0.4, 2.6 + i * 2.5, 3.8 + i * 2.5, 2.04, "hole")


def truss(k):
    """The side of a ramp: plates between dark belts, over an arched foot."""
    k.slab((0, 0.4, 0.6), (24, 1.7, 15.2), "steel")
    for x, X, Z in ((0.8, 6.8, 19), (9.8, 14, 19), (20, 23, 19), (23, 24, 17)):
        k.slab((x, 0.4, 15.2), (X, 1.7, Z), "steel")
    for a, b in (((6.4, 18.8), (9.4, 15.4)), ((19.4, 15.4), (21, 18.6))):
        bar(k, a, b, 1.2, 0.5, 1.6, "steel")
    k.rod((1, 1.6, 19.3), (23, 1.6, 19.3), 0.75, "rung", 6)
    for x, X, a, b in ((0, 5, 0, 1.7), (18.6, 24, 22.2, 24)):
        k.slab((x, 0.5, 18.75), (X, 3, TOP), "brass")
        k.slab((a, 0.6, 17), (b, 2.9, 18.75), "brass")
    k.slab((11.8, 1.7, 8.4), (13.8, 2.3, 18.9), "post")
    for x, X, z, Z in ((0, 24, 12.2, 14.4), (0, 6.6, 7.2, 9.3), (18, 24, 7.2, 9.3), (0, 3.2, 1.6, 3.8), (20.8, 24, 1.6, 3.8)):
        k.slab((x, 1.7, z), (X, 2.9, Z), "belt")
    plate(k, [(5.6, 0.8), (18.4, 0.8), (16.6, 6.4), (7.4, 6.4)], 1.6, 1.9, "recess")
    path = [(5, 0.6), (7, 6.2), (9.6, 7.6), (14.6, 7.6), (17.2, 6.2), (19.2, 0.6)]
    for a, b in zip(path, path[1:]):
        bar(k, a, b, 2.2, 1.7, 2.8, "arch")


def door(k):
    """A blast door of two tiles by two floors, the same on both sides: ribbed
    plates behind a heavy cross with a round hub."""
    hub = (24.6, 20.4)

    def side(k):
        with k.joined():
            for i in range(19):
                z = 2.2 + i * 1.95
                k.face([(4, 1.5, z), (46, 1.5, z), (46, 2.05, z + 1.35), (4, 2.05, z + 1.35)], (25, 0.4, z + 0.8), "rib")
                k.face([(4, 2.05, z + 1.35), (46, 2.05, z + 1.35), (46, 1.5, z + 1.95), (4, 1.5, z + 1.95)], (25, 0.4, z + 1.6), "rib")
        for x, X, ink in ((0, 5, "dark"), (45, 48, "gray")):
            k.slab((x, 1.4, 0), (X, 2.7, 39.95), ink)
        k.slab((5, 1.4, 0), (45, 2.55, 2.8), "dark")
        k.slab((5, 1.4, 38.4), (45, 2.55, 39.95), "dark")
        arms = (((5.4, 34.8), "dark"), ((43.6, 34.8), "gray"), ((5.4, 5.4), "dark"), ((43.8, 5.4), "dark"))
        for i, (end, ink) in enumerate(arms):
            bar(k, end, hub, 9.4, 1.4, 2.45 + i * 0.01, ink)
        # A lighter spine on the two arms without an arrow.
        for i in (0, 3):
            (x, z), a, b = arms[i][0], 0.02, 0.84
            at = lambda t: (lerp(x, hub[0], t), lerp(z, hub[1], t))
            bar(k, at(a), at(b), 3.6, 2.4, 2.85, "gray")
        # Arrows that point away from the hub.
        for i, a, b in ((1, 0.12, 0.56), (2, -0.02, 0.5)):
            (x, z) = arms[i][0]
            at = lambda t: (lerp(x, hub[0], t), lerp(z, hub[1], t))
            neck = lerp(a, b, 0.42)
            bar(k, at(neck), at(b), 2.7, 2.4, 2.8, "tail")
            tip, base = at(a), at(neck)
            dx, dz = base[0] - tip[0], (base[1] - tip[1]) * TALL
            n = math.hypot(dx, dz)
            wing = lambda s: (base[0] - dz / n * s * 3.1, base[1] + dx / n * s * 3.1 / TALL)
            plate(k, [tip, wing(1), wing(-1)], 2.4, 2.86, "arrow")
        k.turned((hub[0], 1.4, hub[1]), (hub[0], 4, hub[1]), [(7, 0), (7, 1.3), (6.4, 1.5), (4.6, 1.5), (4.2, 1.3), (3.4, 1.5), (0, 1.57)],
                 lambda band, side: "gray" if band < 3 else "hub", 16)

    side(k)
    with k.within(lambda p: (p[0], 3 - p[1], p[2])):
        side(k)


def speckle(name, light, dark):
    """Fine pale and dark chips, as on the painted panels beside this one."""
    n = Existing(bpy.data.materials[name])
    chips = lambda scale, a, b: n.ramp(n.noise(scale, 2), a, b)
    color = n.mix(n.math("MULTIPLY", chips(1.9, 0.56, 0.68), 0.5), PAINT[name]["color"], rgb(dark))
    PAINT[name]["color"] = n.mix(n.math("MULTIPLY", chips(2.6, 0.6, 0.7), 0.6), color, rgb(light))


def cladding(k):
    """A wall plate with two ribbed bands near the top."""
    speckle("base-banded-cladding.slate.plate", 0x84857C, 0x343C40)
    speckle("base-banded-cladding.band.trim", 0xA8A79C, 0x6E726E)
    k.slab((0, 0.2, 0), (24, 2.3, TOP), "slate", ends=(False, True))
    k.slab((0, 2.3, 18.9), (24, 2.7, TOP), "slate")
    for z, Z in ((10.1, 14.2), (14.8, 18.8)):
        ring = lambda x: [(x, 2.3, z), (x, 2.95, z + 0.4), (x, 2.95, Z - 0.4), (x, 2.3, Z)]
        k.loft([ring(0), ring(24)], "band")
        for i in range(8):
            k.quad(2.6 + i * 3, 2.95 + i * 3, z + 0.6, Z - 0.6, 2.97, "seam")
    k.slab((20.4, 2.3, 0), (24, 2.95, 6.2), "band")


def brace(k):
    """A black cross over dark plates, with ribbed plates at both sides and an
    open window between its upper arms."""
    k.slab((0, 0.5, 0.6), (24, 1.4, 16.2), "teal")
    k.slab((0, 0.5, 16.2), (11, 1.4, TOP), "teal")
    k.slab((17, 0.5, 16.2), (24, 1.4, TOP), "teal")
    k.slab((11, 0.7, 19.3), (17, 1.7, TOP), "bronze")
    for a, b in (((10.9, 19.3), (12.4, 16.4)), ((12.2, 16.1), (15.8, 16.1)), ((15.6, 16.4), (17.1, 19.3))):
        bar(k, a, b, 1.3, 0.6, 2.5, "bronze")
    for x in (1.6, 3.4, 5.2, 18.9, 20.7, 22.5):
        k.rod((x, 1.4, 6.4), (x, 1.4, 15.6), 0.85, "rib", 6)
    plate(k, [(2.4, 2), (8.8, 2), (8.8, 8.4), (6.6, 8.4)], 1.4, 2, "slab")
    for i, (a, b) in enumerate((((2.4, 18.3), (21.6, 2.4)), ((21, 18.3), (12.4, 11)), ((4.4, 5.4), (12.4, 11)))):
        bar(k, a, b, 5.6 if i < 2 else 3.2, 1.4, 2.85 - i * 0.1, "black" if i < 2 else "bronze")
    for x, X in ((0, 2.6), (19.4, 24)):
        k.slab((x, 1.4, 1.2), (X, 2.5, 5.4), "black")
    bar(k, (17.4, 9), (20.4, 14.6), 1.8, 1.4, 2.55, "bronze")
    k.slab((0, 1.4, 17.4), (5, 2.6, TOP), "black")
    k.turned((13, 1.3, 4.4), (13, 2.8, 4.4), [(2.5, 0), (2.5, 0.8), (1.7, 1.2), (0.9, 1.2), (0.9, 1.5), (0, 1.5)], lambda band, side: "rib" if band < 3 else "knob", 10)


def alcove(k):
    """A cream frame round a deep store: gold drums and pale slats above, a
    drawer and a striped chest below."""
    k.slab((0, 0.2, 0.6), (24, 0.6, TOP), "olive")
    k.slab((0, 0.6, 0.6), (2.6, 2.6, TOP), "slate")
    k.slab((2.6, 0.6, 12.6), (7.8, 2.9, 18.6), "cream")
    k.slab((2.6, 0.6, 18.6), (10, 2.6, TOP), "slate")
    k.slab((5, 0.6, 6.4), (7.8, 2.8, 12.6), "copper")
    k.slab((2.6, 0.6, 0.6), (5, 2.5, 12.6), "slate")
    k.slab((5, 0.6, 0.6), (7.8, 2.9, 6.4), "cream")
    k.slab((10, 0.6, 18.7), (24, 2.8, TOP), "cream")
    k.quad(8, 15, 7.6, 14, 0.66, "maroon")
    for i in range(3):
        z = 13 + i * 2
        k.rod((10.6, 1.7, z), (17, 1.7, z), 1.25, "gold", 8)
    for i in range(4):
        k.slab((18.4, 0.7, 13.7 + i * 1.32), (24, 2.7, 14.4 + i * 1.32), "cream")
    # A dark cylinder with a collar at its foot.
    k.upright((15.8, 1.7), [(1.25, 5.4), (1.25, 6.4), (0.95, 6.8), (0.95, 11.4), (0, 11.4)], "can", 10)
    k.slab((19.4, 0.6, 5.6), (24, 2.8, 12.6), "gold")
    for z in (9.8, 12.2):
        k.slab((19.4, 2.8, z), (24, 2.93, z + 0.7), "maroon")
    # The chest leans out toward its foot.
    ring = lambda x: [(x, 0.6, 0.6), (x, 2.8, 0.6), (x, 2.8, 2.6), (x, 1.2, 5.6), (x, 0.6, 5.6)]
    k.loft([ring(7.8), ring(24)], "gold")
    for i in range(5):
        x = 13.8 + i * 2.1
        k.face([(x, 2.84, 0.7), (x + 0.95, 2.84, 0.7), (x + 0.95, 2.84, 2.6), (x, 2.84, 2.6)], (x, 1, 1), "maroon")
        k.face([(x, 2.84, 2.6), (x + 0.95, 2.84, 2.6), (x + 0.95, 1.26, 5.6), (x, 1.26, 5.6)], (x, 0.6, 2), "maroon")


LOOK = {
    "rail": ("plate", 0x4C504A, "paint"), "post": ("plate", 0x4B5049, "paint"), "foot": ("plate", 0x4E5A60, "satin"),
    "rung": ("trim", 0x9E9286, "steel"), "brass": ("paint", 0xB4934E, "satin"),
    "web": ("plate", 0x4A5256, "paint"), "rust": ("paint", 0x4A2620, "paint"), "hole": ("dark", 0x181818, "case"), "strut": ("trim", 0x82827C, "steel"),
    "steel": ("plate", 0x464E52, "paint"), "belt": ("dark", 0x222222, "paint"), "recess": ("dark", 0x1C2030, "case"), "arch": ("paint", 0x4A4033, "paint"),
    "dark": ("plate", 0x45483E, "paint"), "gray": ("plate", 0x74746E, "paint"), "rib": ("trim", 0xBCB2A2, "case"), "hub": ("trim", 0xAAA89E, "steel"),
    "arrow": ("paint", 0xEBCF22, "satin"), "tail": ("paint", 0xC08428, "satin"),
    "slate": ("plate", 0x525C60, "paint"), "band": ("trim", 0x8E908A, "case"), "seam": ("dark", 0x747873, "case"),
    "teal": ("dark", 0x1D2424, "paint"), "black": ("dark", 0x141414, "paint"), "bronze": ("paint", 0x463A2F, "paint"), "slab": ("plate", 0x383838, "paint"), "knob": ("paint", 0xCFBAA6, "satin"),
    "olive": ("dark", 0x383A31, "paint"), "cream": ("paint", 0xBDB8A2, "satin"), "copper": ("paint", 0x74522C, "satin"), "maroon": ("paint", 0x3A0E08, "paint"),
    "gold": ("paint", 0xA58046, "satin"), "can": ("dark", 0x44484C, "steel"),
}


def panel(numbers, draw, inks, guesses, tiles=(1, 1), size=256, change=(), **more):
    make, extras = prop((), draw, {**{n: LOOK[n] for n in inks.split()}, **dict(change)}, tiles, size, guesses, **more)
    return make, {**extras, "covers": [f"37R{n}" for n in numbers]}


BACK = ["the side away from the room"]
RAILING = "rail post foot rung brass"
MODELS = library(
    base_railing=panel((90,), railing, RAILING, BACK),
    base_railing_end_left=panel((89,), left_end, RAILING + " web rust hole strut", BACK),
    base_railing_end_right=panel((91,), right_end, RAILING + " web rust hole strut", BACK),
    base_ramp_truss=panel((88,), truss, "steel belt recess arch post rung brass", BACK),
    base_blast_door=panel((74, 75, 76, 77), door, "dark gray rib hub arrow tail", BACK, tiles=(2, 1), size=512),
    base_banded_cladding=panel((62,), cladding, "slate band seam", BACK),
    base_window_brace=panel((83,), brace, "teal black bronze slab knob rib", BACK, change={"rib": ("trim", 0x77756E, "steel")}),
    base_store_alcove=panel((82,), alcove, "slate olive cream copper maroon gold can", BACK),
)
