"""The steel columns on the green walls of the X-COM base, one storey to a piece.

Sprites 37R44, 37R45, 37R47, 37R48 and 37R51. From the top a column is a copper drum
between two rails (48), a plain length with a small lamp (51) or one that holds a
copper hoop (47). It ends in a grille (45) or in a strut that leans into the room (44)."""

from base_wall_parts import *

USES = NEEDS

# The pale lines of the wall, from one edge of the tile to the other.
LINES = [((0, 16.9), (24, 16.9)), ((0, 7), (24, 7)),
         ((2, 14.2), (0, 11.5)), ((2, 14.2), (4.8, 16.9)), ((6.6, 16.9), (9.6, 20)), ((11.5, 20), (15.6, 16.9)), ((18, 16.9), (22, 13.4)), ((22, 13.4), (24, 11.5)),
         ((24, 11.2), (20.5, 9.4)), ((20.5, 9.4), (18, 7)), ((0, 11.2), (2, 9.2)), ((2, 9.2), (5, 7)), ((7, 7), (12.6, 0)), ((16, 7), (11, 2))]


def green(n, c, r):
    """Mottled green with a net of pale lines, as on the walls beside it."""
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(2.2, 3), 0.45, 0.62), 0.5), c, rgb(0x657565))
    at = n.new("SeparateXYZ", {0: n.pos})
    a, h = n.math("ADD", at.outputs[0], 12.0), at.outputs[2]
    line = 9.0
    for (x, z), (X, Z) in LINES:
        z, Z = z * TALL, Z * TALL
        dx, dz = X - x, Z - z
        size = dx * dx + dz * dz
        u, v = n.math("SUBTRACT", a, x), n.math("SUBTRACT", h, z)
        t = n.math("DIVIDE", n.math("ADD", n.math("MULTIPLY", u, dx), n.math("MULTIPLY", v, dz)), size, clamp=True)
        far = n.math("ADD", n.math("POWER", n.math("ABSOLUTE", n.math("SUBTRACT", u, n.math("MULTIPLY", t, dx))), 2.0),
                     n.math("POWER", n.math("ABSOLUTE", n.math("SUBTRACT", v, n.math("MULTIPLY", t, dz))), 2.0))
        line = n.math("MINIMUM", line, far)
    return n.mix(n.math("MULTIPLY", n.ramp(line, 0.55, 0.12), 0.75), c, rgb(0x718877)), r, None


def cover(k):
    """A sheet of the same wall, over the paint that the shapes in front leave in sight."""
    k.bar(L, R, 0, TOP, 0.2, "wall")


def shaft(k, z, Z=TOP, out=1.0):
    """Two long plates on a dark back, with a groove down the middle."""
    k.bar(9, 20, z, Z, 0.45, "groove")
    k.bar(10.4, 14.3, z, Z, out, "steel", ease=0.25)
    k.bar(15.3, 19.2, z, Z, out, "steel", ease=0.25)


def studs(k, places):
    """Lugs along the foot of the wall, each with a pale tip."""
    for a in places:
        k.bar(a - 0.65, a + 0.65, 0, 6.6, 0.9, "lug", ease=0.3)
        k.bar(a - 0.5, a + 0.5, 3.9, 5.9, 1.05, "tip", foot=0.8, ease=0.1)


def slats(k, rows, out=1.25):
    """Bars across a dark opening, as (bottom, top, ink)."""
    k.bar(9.4, 20, min(r[0] for r in rows), max(r[1] for r in rows), 0.5, "gap")
    for z, Z, ink in rows:
        k.bar(10.2, 19.6, z, Z, out, ink, ease=0.2)


def grille(k, _):
    cover(k)
    shaft(k, 13.8)
    slats(k, [(0, 3, "slat"), (3.6, 6, "slat"), (6.8, 9.2, "slat"), (10, 12.6, "slat"), (13.4, 14.4, "slat")])
    studs(k, (1.4, 4.2, 7, 21.6, 23.3))


def lamp(k, light):
    cover(k)
    shaft(k, 0)
    k.bar(15.6, 19, 14, 18.4, 1.2, "blue", foot=0.4)
    with k.aim((18.2, 1.3, 16.5), (18.2, 3, 16.5)):
        k.turn([(1.15, 0), (1.15, 0.5), (0.8, 0.8)], "blue", 10, true=True)
    with light.aim((18.2, 1.3, 16.5), (18.2, 3, 16.5)):
        light.turn([(0.85, 0.6), (0.6, 1), (0, 1.15)], "bulb", 10, true=True)


def hoop(k, _):
    """Half a ring of copper pipe round the column, held by a steel boss."""
    cover(k)
    shaft(k, 0)
    mid, r, z = 13.6, 8.5, 12
    k.hose([(mid + r, 0, z), *[(mid + r * cos(t), 0.3 + r * sin(t), z) for t in (i * pi / 14 for i in range(15))], (mid - r, 0, z)], 1.7, "copper", 8)
    for a in (mid - r, mid + r):
        k.bar(a - 1.85, a + 1.85, z - 1.4, z + 1.4, 0.6, "groove")
    # The boss, and two arms from it to the pipe.
    k.loft([[(a, d, h) for a, h in ((11, 9.8), (18.4, 9.8), (18.4, 15), (11, 15))] for d in (0.4, 2)]
           + [[(a, 3.2, h) for a, h in ((12, 10.6), (17.4, 10.6), (17.4, 14), (12, 14))]], "blue")
    for s in (-1, 1):
        k.rod((mid + 1 + s * 1.8, 2.6, z), (mid + s * 3.4, 0.2 + r * 0.92, z), 0.75, "blue", 6)


def drum(k, _):
    """Two pale rails along the wall, bent round a copper drum."""
    cover(k)
    k.bar(L, R, 19.6, TOP, 0.35, "steel")
    mid, half, deep = 14.4, 4.7, 3.3
    turn = lambda by, h, n=10: [(mid - half * by * cos(i * pi / n), deep * by * sin(i * pi / n), h) for i in range(n + 1)]
    for z, Z in ((17.8, 19.5), (11.1, 12.8)):
        k.bar(L, 10.2, z, Z, 0.9, "rail", ease=0.25)
        k.bar(18.6, R, z, Z, 0.9, "rail", ease=0.25)
        k.loft([turn(1.04, z), turn(1.14, z + 0.25), turn(1.14, Z - 0.25), turn(1.04, Z)], "rail")
    k.loft([turn(0.96, 12.7), turn(1, 13.4), turn(1, 17.2), turn(0.96, 17.9)], lambda band, j: "gold" if j in (5, 6) else "copper")
    shaft(k, 19.3)
    slats(k, [(0, 3.9, "slat"), (4.8, 7.3, "copper"), (8.2, 11.3, "copper")])


def strut(k, _):
    """A leg that leans out from under the column. Its sides are black."""
    cover(k)
    at = lambda z: 1 + (TOP - z) * 0.31
    side = lambda a, d0, z, Z, more: [(a, d0, z), (a, at(z) + more, z), (a, at(Z) + more, Z), (a, d0, Z)]
    k.loft([side(a, 0, 0, TOP, -0.4) for a in (9, 20)], "black")
    for a, A in ((9.2, 14), (15.2, 19.8)):
        k.loft([[(a, at(z) - 0.5, z), (A, at(z) - 0.5, z), (A, at(z), z), (a, at(z), z)] for z in (0, TOP)], "steel")
    studs(k, (21.4, 23.3))


GREEN = {"wall": ("paint", 0x586C5F, green)}
STEEL = {"steel": ("plate", 0x485A65, "steel"), "groove": ("dark", 0x1E2424, "case")}
BLUE = {"blue": ("plate", 0x4A6270, "steel")}
STUDS = {"lug": ("dark", 0x2C3438, "paint"), "tip": ("trim", 0xB0A79C, "case")}
SLATS = {"slat": ("plate", 0x87887E, "case"), "gap": ("dark", 0x101414, "case")}
COPPER = {"copper": ("trim", 0x8C4522, "chrome")}
GUESS = ["how far the parts stand out from the wall"]
MODELS = library(
    base_column_strut=fitting("37R44", strut, {**GREEN, **STUDS, "steel": STEEL["steel"], "black": ("dark", 0x0C0D0E, "case")}, guesses=[*GUESS, "the left side of the strut"]),
    base_column_grille=fitting("37R45", grille, {**GREEN, **STEEL, **SLATS, **STUDS}, guesses=GUESS),
    base_column_hoop=fitting("37R47", hoop, {**GREEN, **STEEL, **BLUE, **COPPER}, guesses=["the ends of the hoop"]),
    base_column_drum=fitting("37R48", drum, {**GREEN, **STEEL, **SLATS, **COPPER, "gold": ("trim", 0xD2A850, "chrome"), "rail": ("paint", 0xE0DCC2, "satin")}, guesses=GUESS),
    base_column_lamp=fitting("37R51", lamp, {**GREEN, **STEEL, **BLUE, "bulb": ("glow", 0xF2F8FF, 1)}, guesses=GUESS),
)
