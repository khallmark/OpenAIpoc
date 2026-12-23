"""Guns, rockets, lights and targets of an X-COM base on the Ground maps."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]


def wall_gun(k):
    """A chrome gun on a pillar against a wall, two floors tall. It faces up the y axis."""
    k.block((0, 0, 0), (24, 24, 1), "pad", 0.3, 0)
    k.slab((0.5, 0, 1), (23.5, 1, 39.4), "wall")

    def ring(x, y, z, cut=1.6):
        return [(12 - x, 1, z), (12 + x, 1, z), (12 + x, y - cut, z), (12 + x - cut, y, z), (12 - x + cut, y, z), (12 - x, y - cut, z)]

    k.loft([ring(8, 21, 1), ring(8, 21, 2.2), ring(7.6, 20.4, 2.7), ring(6.6, 18.6, 4), ring(6.2, 17.6, 4.6)], "chrome")
    k.loft([ring(6.2, 17.6, 4.6), ring(5.8, 16.8, 16)], "steel")
    k.loft([ring(6.1, 17.3, 16), ring(6.3, 17.6, 16.4), ring(6.3, 17.6, 20.6), ring(6.1, 17.3, 21)], "cream")
    k.loft([ring(5.2, 15.4, 21), ring(4.6, 14.4, 30)], "steel")
    k.loft([[(9.3 + e, y, 5 + e / TALL), (14.7 - e, y, 5 + e / TALL), (14.7 - e, y, 15.8 - e / TALL), (9.3 + e, y, 15.8 - e / TALL)] for y, e in ((16.2, 0), (18.0, 0), (18.3, 0.35))], "red")
    for s in (-1, 1):
        for i in range(4):
            z = 17.6 + i * 2.6
            k.turned((12 + s * 5.4, 2.6, z), (12 + s * 5.4, 15, z), [(1.25, 0), (1.25, 1.2), (1, 1.5), (1, 11), (0.6, 11.4), (0, 11.4)], "chrome", 7)
        k.hose([(12 + s * 4, 17.4, 4.4), (12 + s * 4.2, 17.9, 5.4), (12 + s * 4, 17.2, 15), (12 + s * 4, 16.6, 16.2)], 0.5, "chrome", 5, (False, False))
        k.turned((12 + s * 5.6, 2, 31), (12 + s * 5.6, 21, 30.2), [(0, 0), (1.15, 0), (1.15, 15.6), (1.5, 15.8), (1.5, 18.4), (1.2, 18.8), (0, 18.8)], "chrome", 9)
    k.block((7.4, 3, 29.4), (16.6, 17, 32), "steel", 0.4)
    # The barrel hangs a little lower at the muzzle.
    back, front = (12, 1.4, 35.3), (12, 23, 34.6)
    shape = [(0, 0), (4.2, 0), (5.2, 0.8), (5.2, 14), (5.9, 14.4), (5.9, 16.4), (5.3, 16.8), (5.3, 19.4), (6, 19.8), (6, 21.5), (4.2, 21.5), (3.7, 17), (1.6, 17), (1.6, 18.4), (0, 18.4)]
    k.turned(back, front, shape, lambda band, side: "bore" if band > 9 else "chrome" if band in (3, 4, 5, 7, 8, 9) else "steel", 18)
    with k.aim(back, front):
        for i in range(10):
            a = (i + 0.5) * TAU / 10
            k.loft([[(5.35 * cos(a) + r * cos(a + j * TAU / 5), 5.35 * sin(a) + r * sin(a + j * TAU / 5), t) for j in range(5)] for t, r in ((1.1, 0.75), (13.9, 0.75))], "chrome")
    for s in (-1, 1):
        x, X = sorted((12 + s * 4.9, 12 + s * 6.3))
        k.block((x, 7, 34), (X, 12, 37), "cream", 0.3)


def rocket(k):
    """A slim rocket in a cradle near one corner of a dark pad."""
    k.block((0, 0, 0), (24, 24, 1), "pad", 0.3, 0)
    x, y = 4, 4

    def fins(rows, ink, w):
        for i in range(4):
            with k.at(x, y, 0, 90 * i):
                k.loft([[(r, -w, z), (R, -w * 0.5, z), (R, w * 0.5, z), (r, w, z)] for r, R, z in rows], ink)

    k.upright((x, y), [(3.3, 1), (3.3, 1.4), (2.9, 1.7), (2.9, 4), (2.75, 4.2)], "white", 20)
    k.upright((x, y), [(2.75, 4.2), (2.75, 12.6)], "red", 20)
    k.upright((x, y), [(2.75, 12.6), (2.9, 12.8), (2.9, 13.4), (2.6, 13.7), (2.5, 15.2), (1.9, 17), (2.1, 17.5), (2.1, 19.4), (1.4, 20.4)], "chrome", 20)
    fins([(1.5, 3.4, 4.6), (1.5, 3.9, 16.6), (1.5, 3.3, 17.4)], "cradle", 0.3)
    k.upright((x, y), [(1.4, 20.4), (1.5, 21), (1.5, 24), (1.42, 24.1), (1.42, 24.5), (1.48, 24.6), (1.25, 30), (1.0, 35.5), (0.75, 37.8), (0.4, 39.1), (0, 39.6)], "white", 20)
    fins([(0.9, 3.9, 21), (0.9, 3.4, 23.6), (0.6, 0.9, 38)], "white", 0.32)


def twin_lamp(k):
    """Two dark lamps in a box on a striped stand. They face up the y axis."""
    k.upright((12, 12), [(8.4, 0), (8.4, 4.6)], "foot", 12)
    k.upright((12, 12), [(8.4, 4.6), (7.7, 4.8), (7.7, 9.8), (8.4, 10)], "dark", 12)
    # Slanted brass stripes wind round the waist.
    for i in range(6):
        with k.joined():
            at = lambda a, z: (12 + 7.95 * cos(a), 12 + 7.95 * sin(a), z)
            for j in range(2):
                b, z = i * TAU / 6 + j * 0.45, 5 + j * 2.35
                k.face([at(b, z), at(b + 0.5, z), at(b + 0.95, z + 2.35), at(b + 0.45, z + 2.35)], (12, 12, z + 1), "brass")
    k.upright((12, 12), [(8.4, 10), (8.4, 10.8), (9.6, 12.2), (9.6, 13)], "brass", 12)
    k.slab((0.2, 5, 13), (23.8, 19, 14.1), "trim")
    rows = [(14.1, 6, 17.8), (18.8, 6, 17.8), (19.6, 7, 16.8)]
    k.loft([[(1, a, z), (23, a, z), (23, b, z), (1, b, z)] for z, a, b in rows], lambda band, side: "lid" if side < 0 or band else "box", (False, True))
    for x in (6.8, 17.2):
        with k.aim((x, 17.8, 16.4), (x, 24, 16.4)):
            k.turn([(3.9, 0), (3.7, 0.4), (3.1, 0.1)], "trim", 10, true=True)
            k.turn([(3.1, 0.1), (0, 0.36)], "lens", 10, true=True)


def buttress(k):
    """It sweeps from a wall down to the floor, with a lit strip along its middle
    and five vanes above. It faces up the y axis."""
    k.slab((0.4, 0, 0), (23.6, 1.2, 19.5), "dark")
    for i in range(5):
        x = 2.8 + i * 4.6
        k.loft([[(x - 1.3, y, z), (x + 1.3, y, z), (x + 1.3, Y, z), (x - 1.3, Y, z)] for y, Y, z in ((1, 2.2, 19.6), (3.4, 4.6, 17.6), (5.6, 6.8, 13.4))], "vane")
    k.slab((5, 1.2, 9.6), (19, 3, 14.6), "brown", ends=(False, True))
    sweep = [(2.6, 11), (3.6, 8.2), (6, 5.5), (9.6, 3.7), (14.4, 2.5), (21, 1.8)]
    with k.joined():
        for (y, z), (Y, Z) in zip(sweep, sweep[1:]):
            k.face([(2, y, z), (22, y, z), (22, Y, Z), (2, Y, Z)], (12, (y + Y) / 2 - 2, (z + Z) / 2 - 2), "dark")
            for x in (2, 22):
                k.face([(x, y, 0), (x, Y, 0), (x, Y, Z), (x, y, z)], (12, y, 1), "dark")
        k.quad(2, 22, 0, 1.8, 21, "dark")

    def strip(x, X, rise, sides, top):
        rows = [(y + rise * (1 - i / 7), z + rise * (0.25 + i / 9)) for i, (y, z) in enumerate(sweep)]
        for low, edge in ((True, sides), (False, top)):
            with k.joined():
                for i in range(1, len(rows)):
                    (y, z), (Y, Z), (v, w), (V, W) = rows[i - 1], rows[i], sweep[i - 1], sweep[i]
                    mid = ((x + X) / 2, (v + V) / 2 - 2, (w + W) / 2 - 2)
                    if low:
                        for e in (x, X):
                            k.face([(e, y, z), (e, Y, Z), (e, V, W), (e, v, w)], mid, edge)
                    else:
                        k.face([(x, y, z), (X, y, z), (X, Y, Z), (x, Y, Z)], mid, edge)
                if low:
                    (y, z), (v, w) = rows[-1], sweep[-1]
                    k.face([(x, y, z), (X, y, z), (X, v, w), (x, v, w)], ((x + X) / 2, y - 4, z - 0.5), edge)

    strip(9, 15, 0.5, "dark", "light")
    # Dark joints cut the lit strip into panels.
    for i in (1, 2, 3, 4):
        (y, z), (Y, Z) = sweep[i], sweep[i + 1]
        a = [lerp(y, Y, t) + 0.56 * (1 - i / 7) for t in (0, 0.9 / (Y - y))]
        b = [lerp(z, Z, t) + 0.56 * (0.25 + i / 9) for t in (0, 0.9 / (Y - y))]
        k.face([(9, a[0], b[0]), (15, a[0], b[0]), (15, a[1], b[1]), (9, a[1], b[1])], (12, y - 2, z - 3), "dark")
    for x in (3.2, 6.2, 16.2, 19.2):
        strip(x, x + 1.6, 1.1, "rib", "rib")
    k.rod((22, 2.6, 2.2), (24, 2.6, 2.2), 1.2, "vane", 6, (False, True))
    k.rod((0, 2.6, 2.2), (2, 2.6, 2.2), 1.2, "vane", 6, (True, False))


def turret_stand(k):
    """What the turret of the model library stands on, one floor lower."""
    c = (12, 12)
    k.upright(c, [(10.4, 0), (10.4, 1.4), (9.4, 3), (6.8, 5.6), (4.6, 9)], "body", 12)
    k.upright(c, [(4.6, 9), (5.2, 9.3), (5.2, 12), (3.4, 13), (3.4, 14.6)], "steel", 10)
    k.upright(c, [(3.4, 14.6), (4.3, 14.9), (4.3, 19.9), (0, 19.9)], "body", 12)
    for i in range(4):
        # Dark red ribs along the axes, blue arms with a drooping tip between them.
        with k.at(12, 12, 0, 90 * i):
            k.loft([[(r - 1.2, -0.6, z), (r, -0.6, z), (r, 0.6, z), (r - 1.2, 0.6, z)] for r, z in ((10.8, 0.2), (10.8, 1.6), (9.8, 3.2), (7.2, 5.9), (5.6, 9.2))], "red", (False, False), False)
            k.loft([[(3.9, -0.45, z), (4.75, -0.45, z), (4.75, 0.45, z), (3.9, 0.45, z)] for z in (15, 19.6)], "red", closed=False)
        with k.at(12, 12, 0, 45 + 90 * i):
            k.loft([[(r, -h, z), (r, h, z), (r, h, Z), (r, -h, Z)] for r, h, z, Z in ((4.6, 1.7, 6.2, 10.6), (8.6, 1.5, 6.4, 8.8), (12.4, 1.2, 5, 7), (14.6, 0.9, 3.4, 4.8))], "arm", (False, True))
            k.loft([[(r - 1.6, -h, z), (r + 0.7, -h, z), (r + 0.7, h, z), (r - 1.6, h, z)] for r, h, z in ((9.9, 1.9, 0.6), (8.6, 1.6, 3.9))], "lamp", (False, True), False)


def target(k):
    """A flat figure to shoot at, on a round foot. It faces the original camera."""
    k.upright((12, 12), [(6.2, 0), (6.2, 0.8), (5.2, 1.5), (2.4, 1.9), (0, 1.9)], "foot", 28)
    half = [(2, 1.6), (2.4, 9), (4.1, 9.4), (4.1, 14.6), (3.2, 15.6), (2.6, 15.9), (2.6, 18.8), (1.7, 19.7)]
    with k.at(12, 12, 0, -45):
        for grow, y, Y, ink in ((0, -0.5, 0.5, "edge"), (-0.35, 0.5, 0.62, "board")):
            for a, b in ((0, 1), (2, 4), (5, 7)):
                row = [(x + grow, z) for x, z in half[a:b + 1]]
                outline = [*row, *[(-x, z) for x, z in reversed(row)]]
                k.loft([[(x, v, z) for x, z in outline] for v in (y, Y)], lambda band, side: "ink" if side < 0 and ink == "edge" else ink)
        for x, z, X, Z in ((-2, 10.2, 2, 14), (-1.1, 11.2, 1.1, 13), (-1.2, 16.5, 1.2, 18.4)):
            for (a, b), (A, B), (c, d), (C, D) in (((x, z), (X, z), (X - 0.5, z + 0.35), (x + 0.5, z + 0.35)), ((X, z), (X, Z), (X - 0.5, Z - 0.35), (X - 0.5, z + 0.35)),
                                                   ((X, Z), (x, Z), (x + 0.5, Z - 0.35), (X - 0.5, Z - 0.35)), ((x, Z), (x, z), (x + 0.5, z + 0.35), (x + 0.5, Z - 0.35))):
                k.face([(p, 0.7, q) for p, q in ((a, b), (A, B), (c, d), (C, D))], (0, 0, z), "ink")


def launch_fin(k):
    """The leaning fins that carry the rocket pads: two pale slabs on either side
    of a red seam, two floors tall and two tiles deep."""
    def wedge(x, X, near, far, ink, z=0, Z=39.9, edge=0.0):
        rows = [(z, edge), (z + edge / TALL, 0), (Z - edge / TALL, 0), (Z, edge)] if edge else [(z, 0), (Z, 0)]
        k.loft([[(x + e, far - h * 0.6 + e, h), (X - e, far - h * 0.6 + e, h), (X - e, near - h * 0.6 - e, h), (x + e, near - h * 0.6 - e, h)] for h, e in rows], ink)

    sides = lambda band, side: "side" if side % 2 and side > 0 else "slab"
    for x, X in ((1, 8.6), (13.4, 21)):
        wedge(x, X, 46, 24.4, sides, 0, 19.4, 0.35)
        wedge(x, X, 46, 24.4, sides, 20.6, edge=0.35)
        wedge(x + 0.3, X - 0.3, 45.6, 24.8, "red", 19.2, 20.8)
    wedge(8.6, 13.4, 44.6, 25.6, "shade", 0, 39.4)
    wedge(9.8, 12.2, 46.8, 24.1, "red")
    # Closes the foot where the maps use it without the rest.
    k.quad(1, 21, 0.8, 19.4, 23.98, "shade")
    k.face([(1, 12.8, 19.38), (21, 12.8, 19.38), (21, 23.98, 19.38), (1, 23.98, 19.38)], (11, 20, 10), "shade")


CHROME = ("trim", 0xA9B4B8, "chrome")
MODELS = library(
    base_wall_gun=prop((1, 2, 7, 8), wall_gun, {
        "pad": ("dark", 0x4A4A4A, "paint"), "wall": ("dark", 0x283030, "paint"), "chrome": CHROME, "steel": ("plate", 0x74808A, "steel"),
        "cream": ("paint", 0xCDBEA8, "satin"), "red": ("paint", 0xC01E10, "satin"), "bore": ("dark", 0x101010, "satin")}, bevel=0.2, crease=46, guesses=["the bore", "both flanks where the wall hides them"]),
    base_rocket=prop((4, 5, 47, 48), rocket, {
        "pad": ("dark", 0x4A4A4A, "paint"), "white": ("paint", 0xB9B8B0, "satin"), "red": ("paint", 0xC41C0E, "satin"), "chrome": CHROME, "cradle": ("plate", 0x76858A, "steel")},
        guesses=["the side away from the sprite"]),
    base_twin_lamp=prop((9, 10), twin_lamp, {
        "foot": ("paint", 0x7A6038, "satin"), "dark": ("dark", 0x2A2618, "paint"), "brass": ("trim", 0xA38A44, "steel"), "trim": ("plate", 0x646664, "steel"),
        "lid": ("dark", 0x2C3636, "paint"), "box": ("plate", 0x7E8885, "steel"), "lens": ("visor", 0x14161A, "lens")}, size=256, crease=40, guesses=["the plain back"]),
    base_wall_buttress=prop((19, 20), buttress, {
        "dark": ("dark", 0x2A2620, "paint"), "vane": ("paint", 0x8C7E58, "satin"), "brown": ("paint", 0x48341F, "paint"), "rib": ("paint", 0x665538, "satin"),
        "light": ("glow", 0xE8BE00, 0.55)}, size=256, guesses=["the back against the wall"]),
    base_turret_stand=prop((229,), turret_stand, {
        "body": ("plate", 0x33463F, "steel"), "steel": ("plate", 0x596064, "steel"), "red": ("paint", 0x5A100A, "satin"), "arm": ("plate", 0x557C92, "steel"),
        "lamp": ("glow", 0x8AAEDB, 0.7)}, guesses=["two of the four arms"]),
    base_firing_target=prop((150,), target, {
        "foot": ("dark", 0x1E1A22, "paint"), "edge": ("paint", 0xC08824, "satin"), "board": ("paint", 0xC7CBC7, "satin"), "ink": ("dark", 0x181818, "paint")}, size=256, guesses=["the plain back"]),
    base_launch_fin=prop((124, 125, 126, 127), launch_fin, {
        "slab": ("paint", 0x929A66, "paint"), "side": ("dark", 0x241F16, "paint"), "shade": ("dark", 0x3A1410, "paint"), "red": ("paint", 0xBE1C10, "satin")},
        (1, 2), guesses=["the far side", "the two plates that close the foot where it stands alone"]),
)
