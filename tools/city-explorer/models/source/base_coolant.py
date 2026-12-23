"""The cooling plant of an X-COM base: a wound tank, floor pipes, a sunken fan
and a pump. The maps use some of their tiles alone."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]


def tank(k):
    """Two floors tall and two tiles square. Windings and tire-like rings take
    turns round it, and a bent pipe covers each seam."""
    wound, ringed = [(18.8, 0), (18.8, 1.5), (17.4, 1.9)], [(17, 0)]
    for i in range(9):
        wound += [(18.4, 3.1 + i * 2.4), (17.4, 4.3 + i * 2.4)]
    for i in range(7):
        ringed += [(18.6, 0.7 + i * 3.45), (18.6, 2.6 + i * 3.45), (17, 3.3 + i * 3.45)]
    with k.at(24, 24):
        for i in range(4):
            turn = pi / 4 + i * pi / 2
            k.turn([*(ringed if i % 2 else wound), (18, 24.6)], (lambda band, side: "ring") if i % 2 else (lambda band, side: "rim" if band < 2 else "coil"), 7, (turn, turn + pi / 2))
        k.turn([(18, 24.6), (17.4, 27), (16.4, 28.4), (14.6, 29.4), (10, 30.8), (7.4, 31)], "dome", 28)
        k.turn([(7.4, 30.6), (7.4, 33.4), (6.2, 34.4), (0, 34.4)], "hub", 20)
        # A yellow label on the rings.
        k.turn([(18.2, 17.4), (19.1, 17.6), (19.1, 20.9), (18.2, 21.1)], "label", 3, (-pi / 2 * 0.16, pi / 2 * 0.24))
        for i in range(4):
            with k.at(0, 0, 0, 45 + 90 * i):
                path = [(5, 31.4, 2.2), (20.2, 31.4, 2.2), (22.6, 31.0, 2.2), (24.6, 29.7, 2.2), (25.8, 27.6, 2.2), (26, 25.2, 2.2), (26, 23.9, 2.2), (26, 23.5, 2.8)]
                for z in (22, 19.6):
                    path += [(26, z + 0.3, 2.8), (26, z, 2.35), (26, z - 0.5, 2.35), (26, z - 0.8, 2.8)]
                path += [(26, 17, 2.8), (26, 16.6, 2.2), (25.2, 14.5, 2.2), (22.8, 13.1, 2.2), (17.6, 12.9, 2.2)]
                k.hose([(x, 0, z) for x, z, _ in path], [r for *_, r in path], "pipe", 9, (False, False))
                # The head of the pipe stands up beside the hub.
                k.upright((4.4, 0), [(2.3, 32), (2.3, 37.6), (1.9, 38.8), (1.1, 39.5), (0, 39.7)], "pipe", 10)


H, R = 3.1, 2.2  # height of the floor pipes above the ground, and their radius


def corner(k):
    """From a flange at the low x edge, turning to the high y edge."""
    k.hose([(0.4, 3.6, H), (11.6, 3.6, H), (14.2, 4.2, H), (16.4, 6.4, H), (17, 9, H), (17, 23.6, H)], R, "pipe", 10, (False, False))
    k.turned((0, 3.6, H), (3, 3.6, H), [(0, 0.02), (3.5, 0.02), (3.5, 1.3), (2.9, 1.5), (2.9, 2.6), (2.2, 2.8)], "flange", 14)
    k.turned((17, 21.6, H), (17, 24, H), [(2.2, 0), (2.8, 0.2), (2.8, 2.38), (0, 2.38)], "flange", 14)


def turn(k):
    """From the low y edge, turning to the high x edge."""
    k.hose([(3.4, 0.4, H), (3.4, 2.4, H), (4.1, 4.8, H), (5.8, 6.4, H), (8.2, 7, H), (23.6, 7, H)], R, "pipe", 10, (False, False))
    k.turned((3.4, 0, H), (3.4, 2, H), [(0, 0.02), (2.8, 0.02), (2.8, 1.6), (2.2, 1.8)], "flange", 14)
    k.turned((22, 7, H), (24, 7, H), [(2.2, 0), (2.8, 0.2), (2.8, 1.98), (0, 1.98)], "flange", 14)


def junction(k):
    """Both pipes run into a box that feeds the fan."""
    k.hose([(0.02, 7, H), (5.6, 7, H), (8.2, 8, H), (13, 12.4, H)], R, "pipe", 10, (True, False))
    k.hose([(17, 0.02, H), (17, 12, H)], R, "pipe", 10, (True, False))
    k.turned((17, 7, H), (17, 9.8, H), [(2.2, 0), (3.2, 0.2), (3.2, 2.8)], "flange", 14)
    k.loft([[(8 + c, 9.6 + c, z), (21.4 - c, 9.6 + c, z), (21.4 - c, 23.98, z), (8 + c, 23.98, z)] for z, c in ((0, 0), (4.6, 0), (6.4, 1.6))], "box")
    k.loft([[(7, y, 0), (22.4, y, 0), (22.4, y, 5.2), (20, y, 7), (9.4, y, 7), (7, y, 5.2)] for y in (21, 23.9)], "flange")
    for x in (11.5, 17.9):
        k.upright((x, 16), [(1.5, 6.3), (1.5, 7), (0.9, 7.3), (0, 7.3)], "flange", 6)


def fan(k):
    """Sunk in a ring, two tiles square and ankle high."""
    k.loft([[(c, c, z), (48 - c, c, z), (48 - c, 48 - c, z), (c, 48 - c, z)] for c, z in ((1, 0), (1, 0.9), (2.2, 1.4))], lambda band, side: "edge" if band == 0 and side >= 0 else "plate", (True, False))
    ring = [(19.6, 1.3), (18.6, 3.4), (17, 4.7), (14.6, 4.9), (13.6, 4.4), (13.2, 1.7), (0, 1.7)]
    # The plate round the ring, up to its foot.
    with k.at(24, 24):
        for i in range(4):
            with k.at(0, 0, 0, 90 * i), k.joined():
                a = [math.radians(-45 + 11.25 * j) for j in range(9)]
                for u, v in zip(a, a[1:]):
                    k.face([(19.4 * cos(u), 19.4 * sin(u), 1.4), (19.4 * cos(v), 19.4 * sin(v), 1.4), (21.8, 21.8 * math.tan(v), 1.4), (21.8, 21.8 * math.tan(u), 1.4)], (20, 0, 0), "plate")
        k.turn(ring, lambda band, side: "pit" if band > 4 else "ring", 32)
        k.turn([(3.4, 1.7), (3.1, 3.6), (1.8, 4.3), (0, 4.4)], "blade", 16)
        for i in range(10):
            with k.at(0, 0, 0, 36 * i):
                k.loft([[(2.6, -0.9, 3.4 + t), (12.7, -1.9, 3.4 + t), (12.7, 1.3, 2.4 + t), (2.6, 0.7, 2.6 + t)] for t in (0, 0.22)], "blade")
        for i in range(4):
            with k.at(0, 0, 0, 90 * i):
                # A pair of clamps on each side, and a stop in each corner.
                for s in (-1, 1):
                    k.loft([[(x, s * 7 - 3.2, 1), (x, s * 7 + 3.2, 1), (x, s * 7 + 2.6, z), (x, s * 7 - 2.6, z)] for x, z in ((16.4, 5), (18.6, 5), (20.4, 3.9), (22.2, 1.6))], "clamp")
                k.block((15.6, 15.6, 1), (21, 21, 4.3), "clamp", 0.9)
    # Closes the near corner tile, which the maps also use alone.
    row = [(24, 0.05), (46.8, 0.05), (46.8, 1.2), (43.6, 1.4), (41, 4.7), (38.6, 4.9), (37.2, 1.7), (24, 1.7)]
    for move in (lambda p: p, swap):
        k.face([move((24.02, y, z)) for y, z in row], move((30, 34, 2)), "pit")


swap = lambda p: (p[1], p[0], p[2])


def pump(k):
    """On a bench, two tiles long: a hooded motor and a blue grille on one tile,
    a barred radiator and an outlet on the other."""
    def spine(y, Y, rows, ink):
        mid = sum(x for x, _ in rows) / len(rows)
        with k.joined():
            for (x, z), (X, Z) in zip(rows, rows[1:]):
                k.face([(x, y, z), (X, y, Z), (X, Y, Z), (x, Y, z)], (mid, (y + Y) / 2, 9), ink)

    # The bench, with an apron and four different feet.
    k.slab((1, 2, 5.4), (46.8, 18.6, 7.6), "side")
    k.block((13, 1.6, 7.6), (46.8, 19.2, 9.3), "deck", 0.7)
    # Closes the bench where the maps use only its second tile.
    k.face([(24.02, 2, 5.5), (24.02, 18.6, 5.5), (24.02, 18.6, 8.8), (24.02, 2, 8.8)], (30, 10, 7), "side")
    k.block((1.2, 18.4, 0.02), (4.6, 22.8, 8.8), "steel", 0.5)
    k.slab((1.2, 2, 0.02), (4.6, 5, 5.4), "steel")
    k.loft([[(x, y - 4, z), (X, y - 4, z), (X, Y, z), (x, Y, z)] for x, X, y, Y, z in ((17, 22.6, 18, 23.4, 0), (17, 22.6, 18, 23.4, 1.8), (18.4, 21.2, 17.6, 18.8, 5.4))], "steel")
    k.block((43.6, 1.6, 0.02), (47.4, 11.4, 8.2), "steel", 0.5)
    # The motor hood arches over and steps down to the bench.
    hood = [(1.2, 7.6), (1.2, 15.4), (1.5, 17.0), (2.5, 18.3), (4.2, 19.2), (7, 19.2), (8.5, 18.4), (9.5, 17.0), (10, 15), (10.4, 13.4), (12.8, 13), (14.6, 11.8), (15.8, 9.8), (16.2, 7.6)]
    spine(1.4, 8.8, hood, "hood")
    for y, d in ((1.4, 1), (8.8, -1)):
        k.face([(x, y, z) for x, z in [hood[0], *hood[1:9], (10.4, 7.6)]], (5, y + d, 12), "hood")
        k.face([(x, y, z) for x, z in [(10.2, 7.6), *hood[9:]]], (13, y + d, 10), "hood")
    for x, z, X, Z in ((10.6, 13.7, 13, 13.3), (13.4, 13, 15, 11.9), (15.2, 11.5, 16.3, 9.6)):
        k.loft([[(x, y, z - 1.4), (X, y, Z - 1.4), (X, y, Z), (x, y, z)] for y in (1, 9.2)], "dark")
    k.loft([[(3 + e, y, 10 + e), (8.4 - e, y, 10 + e), (8.4 - e, y, 15.4 - e), (3 + e, y, 16 - e)] for y, e in ((8.7, 0), (9.05, 0), (9.2, 0.25))], "steel", (False, True))
    k.block((1.4, 9.6, 7.6), (13, 18.2, 9.4), "steel", 0.3)
    for i in range(6):
        k.slab((2 + i * 1.8, 10.2, 9.3), (3.1 + i * 1.8, 17.6, 9.95), "grille", ends=(False, True))
    # The radiator: an arch round four bright bars.
    arch = lambda r: [(37 + r, 9.2), *[(37 + r * cos(a), 14.3 + r * 0.62 * sin(a)) for a in (i * pi / 10 for i in range(11))], (37 - r, 9.2)]
    outer, inner = arch(8.4), arch(6)
    with k.joined():
        for p, q, P, Q in zip(outer, outer[1:], inner, inner[1:]):
            mid = ((p[0] + Q[0]) / 2, 4, (p[1] + Q[1]) / 2)
            put = lambda c, y: (c[0], y, c[1])
            k.face([put(p, 1.8), put(q, 1.8), put(q, 6.6), put(p, 6.6)], mid, "hood")
            k.face([put(P, 1.8), put(Q, 1.8), put(Q, 6.6), put(P, 6.6)], mid, "dark")
            for y in (1.8, 6.6):
                k.face([put(p, y), put(q, y), put(Q, y), put(P, y)], mid, "hood")
    for y in (2.6, 5.0):
        k.face([(x, y, z) for x, z in inner], (37, 3.8, 12), "dark")
    for i in range(4):
        k.rod((32.7 + i * 2.87, 5.7, 9.2), (32.7 + i * 2.87, 5.7, 17.4 if i % 3 else 16.0), 0.75, "bar", 8, (False, False))
    # The outlet turns down to the floor between two clamps.
    k.upright((36, 20), [(3.8, 0.02), (3.8, 1), (3.2, 1.3), (3.2, 6.6), (3.8, 7), (3.8, 9), (2.6, 9.7), (0, 9.7)], "pipe", 18)
    k.hose([(36, 20, 8.6), (36, 17, 9.8), (36, 14, 10.3), (36, 8, 10.1), (36, 5, 10)], 2, "pipe", 10, (False, False))
    for s in (-1, 1):
        k.loft([[(36 + s * 3.8, y, z - 3), (36 + s * 6.4, y, z - 3), (36 + s * 6.4, y, z), (36 + s * 3.8, y, z)] for y, z in ((17, 10.2), (21, 10), (23.4, 7.4))], "steel")


def wound(color):
    return {"rim": ("paint", 0xB8A898, "satin"), "coil": ("paint", color, "satin"), "ring": ("dark", 0x25262E, "rubber"), "dome": ("plate", 0x5A5856, "steel"),
            "hub": ("dark", 0x22242E, "rubber"), "label": ("paint", 0xCBAA2C, "satin"), "pipe": ("plate", 0x728078, "steel")}


PIPES = {"pipe": ("plate", 0x969A9A, "steel"), "flange": ("plate", 0xB0B2B0, "steel")}
TANK = ["both sides away from the sprite repeat the ones it shows", "the tank's underside"]
MODELS = library(
    base_coolant_tank=prop(range(156, 164), tank, wound(0x56302E), (2, 2), 1024, bevel=0.2, guesses=TANK),
    base_coolant_tank_brown=prop(range(164, 168), tank, wound(0x4A3020), (2, 2), 1024, bevel=0.2, guesses=TANK),
    base_floor_pipe_corner=prop((196,), corner, PIPES, size=256),
    base_floor_pipe_turn=prop((197,), turn, PIPES, size=256),
    base_floor_pipe_junction=prop((198,), junction, {**PIPES, "box": ("plate", 0x7C8080, "steel")}, size=256),
    base_floor_fan=prop((199, 200, 201, 202), fan, {
        "edge": ("paint", 0x551C14, "satin"), "plate": ("plate", 0x565A5A, "steel"), "ring": ("plate", 0x565B5E, "steel"), "pit": ("dark", 0x2C2828, "paint"),
        "blade": ("plate", 0x798686, "steel"), "clamp": ("plate", 0x848A8E, "steel")}, (2, 2), 512, guesses=["the two plates that close the near corner where it stands alone"]),
    base_coolant_pump=prop((194, 195), pump, {
        "side": ("dark", 0x453428, "paint"), "deck": ("paint", 0x928669, "satin"), "steel": ("plate", 0x798686, "steel"), "hood": ("plate", 0x616A6E, "steel"),
        "dark": ("dark", 0x2C2828, "paint"), "grille": ("paint", 0x59829A, "satin"), "bar": ("trim", 0xA9B4B4, "chrome"), "pipe": ("plate", 0x969696, "steel")},
        (2, 1), 512, guesses=["the plain back of the motor and the radiator"]),
)
