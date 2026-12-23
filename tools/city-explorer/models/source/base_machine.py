"""The great machine in the middle of an X-COM base (37F168 to 37F191): a drum
on four posts over an open ring, on a platform with a round nozzle at each end
and jointed yellow arms at its sides. It covers a cross of tiles, 4 by 6 and two
floors tall. The maps also use its front nozzle and one of its arms alone."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]


def nozzle(k):
    """Two tiles wide, facing up the y axis: a round bore between two saddles."""
    outer = [(0.6, 13.4), (4.6, 13.7), (8.6, 12.8), (12, 10.2), (14.2, 6.2), (15.2, 0)]
    inner = [(0.6, 9.4), (4, 9.6), (6.8, 8.6), (9.2, 6.6), (10.6, 4), (11.2, 0)]
    # More stations along the same curve, so that the shoulders look round.
    fine = lambda row: [curve([(i, *p) for i, p in enumerate(row)], t / 2) for t in range(2 * len(row) - 1)]
    outer, inner = fine(outer), fine(inner)
    rim = 1.1
    drop = lambda p: (p[0] - (0.7 if p[0] > 8 else 0), max(0, p[1] - 0.55))
    for x, X in ((1, 14.6), (33.4, 47)):
        rings = []
        for a, b in zip(outer, inner):
            d = drop(a)
            rings.append([(x, *d), (x + rim, *a), (X - rim, *a), (X, *d), (X, *b), (x, *b)])
        k.loft(rings, lambda band, side: "shell" if side in (0, 1, 2) else "side" if side in (3, 5, -1) else "under")
    # Cheeks and the block that holds the bore.
    for x, X in ((14.6, 16), (32, 33.4)):
        k.loft([[(u, 0.8, 0), (u, 14, 0), (u, 12, 9.6), (u, 8, 12), (u, 0.8, 12.8)] for u in (x, X)], "under")
    front = [(0.8, 0.4), (14.8, 0.4), (14.8, 9.6), (12.6, 12.6), (9, 13.4), (0.8, 13.4)]
    k.loft([[(u, y, z) for y, z in front] for u in (16, 32)], "face")
    a, b = (24, 14.8, 5.9), (24, 20, 5.9)
    k.turned(a, b, [(7.2, 0), (7, 0.9), (6.2, 1.1)], "face", 28)
    k.turned(a, b, [(6.2, 1.1), (6.0, 1.45), (5.5, 1.35), (5.3, 0.3)], "gilt", 28)
    k.turned(a, b, [(5.3, 0.3), (4.7, 0.12), (0, 0.05)], "bore", 28)
    k.turned(a, b, [(3.6, 0), (3.3, 0.7), (2.5, 1.15), (1.3, 1.45), (0, 1.55)], "lens", 18)
    for x in (17.6, 30.4):
        for z in (1.8, 10.2):
            k.turned((x, 14.8, z), (x, 20, z), [(0.6, 0), (0.6, 0.25), (0.35, 0.42), (0, 0.42)], "edge", 6)


def arm(k, sides=14):
    """One jointed arm. It stands on (16, 6) and reaches down the x axis."""
    joints = [(16, 6, 2), (20.2, 6, 9), (15, 6, 14), (8.6, 6, 12.6), (6.2, 6, 8.2)]
    for i, ((x, _, z), (X, _, Z)) in enumerate(zip(joints, joints[1:])):
        w = 1.7 if i < 2 else 1.35
        with k.aim((x, 6, z), (X, 6, Z)):
            long = math.hypot(X - x, (Z - z) * TALL)
            ring = lambda t, s: [(a * w * s, b * w * s, long * t) for a, b in ((1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6), (-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6))]
            k.loft([ring(0.1, 0.72), ring(0.28, 1), ring(0.72, 1), ring(0.9, 0.72)], "arm" if i % 2 == 0 else "gold")
            # A piston along the outside of the two long links.
            if i < 2:
                side = 1 if i else -1
                k.rod((side * 1.0, w * 0.72, long * 0.16), (side * 1.0, w * 0.72, long * 0.84), 0.42, "piston", 6)
    for i, (x, _, z) in enumerate(joints[:-1]):
        r = 1.75 if i < 3 else 1.45
        k.turned((x, 3.8, z), (x, 8.2, z), [(0, 0), (r * 0.8, 0), (r, 0.35), (r, 4.05), (r * 0.8, 4.4), (0, 4.4)], "joint", sides)
        for y, d in ((3.8, -1), (8.2, 1)):
            k.turned((x, y, z), (x, y + d, z), [(r * 0.5, 0), (r * 0.42, 0.2), (0, 0.2)], "piston", sides // 2)
    k.upright((16, 6), [(2.9, 0), (2.9, 0.7), (2.4, 1.0), (1.6, 2.2)], "joint", sides)
    # Wrist and two fingers.
    k.upright((6.2, 6), [(0, 7.3), (1.5, 7.3), (1.5, 8.6), (0, 8.6)], "piston", sides - 2)
    for s in (-1, 1):
        rows = [(6.2 + s * 0.9, 7.6, 0.75), (6.2 + s * 1.7, 6.3, 0.7), (6.2 + s * 1.5, 5.2, 0.5), (6.2 + s * 0.7, 4.4, 0.25)]
        k.loft([[(x - r, 6 - 1.0, z), (x + r, 6 - 1.0, z), (x + r, 6 + 1.0, z), (x - r, 6 + 1.0, z)] for x, z, r in rows], "arm")


def machine(k):
    cx, cy = 48, 72
    # The platform: a cut diamond with a round lobe at each tip.
    deck = lambda c, z: [(cx + x * c, cy + y * c, z) for x, y in ((36, 8), (8, 36), (-8, 36), (-36, 8), (-36, -8), (-8, -36), (8, -36), (36, -8))]
    k.loft([deck(0.97, 11.8), deck(1, 12.2), deck(1, 13.8), deck(0.985, 14.1)], lambda band, side: "edge" if band < 2 and side >= 0 else "deck")
    for i in range(4):
        with k.at(cx, cy, 0, 90 * i):
            k.upright((36, 0), [(0, 11.8), (8.4, 11.8), (9, 12.2), (9, 14), (8.6, 14.4), (0, 14.4)], lambda band, side: "edge" if band < 3 else "deck", 24)
            # The posts stand between the lobes.
            k.upright((16.2, 16.2), [(3.4, 14), (3.4, 14.8), (2.7, 15.2), (2.7, 19.6), (1.6, 20)], "foot", 14)
            k.upright((16.2, 16.2), [(1.5, 20), (1.5, 33.6)], "post", 12)
            k.upright((16.2, 16.2), [(0.9, 33.4), (2.0, 33.9), (2.8, 34.8), (2.8, 35.5), (2.0, 36.4), (1.0, 36.8), (0, 36.9)], "bronze", 14)
    ring = [(27.6, 14.1), (27.4, 15), (23.4, 15.8), (22, 17), (21.8, 21.4), (20.8, 21.9), (19.6, 21.4), (19.6, 16.2), (0, 16.2)]
    k.upright((cx, cy), ring, lambda band, side: "plate" if band < 2 else "ring" if band < 6 else "inner", 36)
    # Clamps round the foot of the ring.
    for i in range(12):
        with k.at(cx, cy, 0, 15 + 30 * i):
            k.loft([[(21.6, -1.1, z), (R, -1.1, z), (R, 1.1, z), (21.6, 1.1, z)] for R, z in ((25.2, 15.4), (24.2, 17.0), (22.6, 19.4))], "edge")
    # What shows between the ring and the drum: a core, leads and small blocks.
    k.upright((cx, cy), [(12, 16.2), (11.4, 18), (8, 19), (8, 23.8)], "inner", 18)
    for i in range(12):
        a = (i + 0.35) * TAU / 12
        at = lambda r, b, z: (cx + r * cos(a + b), cy + r * sin(a + b), z)
        k.hose([at(8, 0, 22.4), at(11.5, 0.06, 22), at(14.6, 0.16, 19.8), at(17.6, 0.24, 16.4)], 0.7, "lead" if i % 3 else "copper", 6, (False, False))
        if i % 2:
            k.loft([[at(13.4 + n, -0.14, z), at(17.6 - n, -0.11, z), at(17.6 - n, 0.11, z), at(13.4 + n, 0.14, z)] for z, n in ((16.2, 0), (18.4, 0), (18.9, 0.5))], "plate")
    # The drum, with ridges on its lid and a yellow core in its well.
    drum = [(0, 23.8), (18.6, 23.8), (20.4, 24.6), (20.4, 35.6), (20.8, 36), (20.8, 37), (20, 38.2), (17.6, 39), (17, 38.5), (14.6, 38.8), (14, 38.2), (11.8, 38.4), (11, 37.4), (10.4, 30.4), (0, 30.4)]
    k.upright((cx, cy), drum, lambda band, side: "drum" if band < 3 else "lid" if band < 12 else "well", 36)
    for i in range(8):
        with k.at(cx, cy, 0, 22.5 + 45 * i):
            sweep = [math.radians(-13.5 + 4.5 * j) for j in range(7)]
            at = lambda r, z: [(r * cos(a), r * sin(a), z) for a in sweep]
            with k.joined():
                rows = [at(20.3, 26.2), at(20.95, 26.5), at(20.95, 34.2), at(20.3, 34.5)]
                for a, b in zip(rows, rows[1:]):
                    for j in range(6):
                        k.face([a[j], a[j + 1], b[j + 1], b[j]], (10, 0, 30), "panel")
                for j in (0, 6):
                    k.face([r[j] for r in rows], (20, 0, 30), "panel")
    k.upright((cx, cy), [(9.8, 30.4), (9.6, 31.0), (3.4, 31.2), (3.4, 36.6), (2.6, 37.2), (0, 37.2)], "gold", 24)

    # Below the platform: a pillar, two copper pipes and jacks under the lobes.
    k.loft([[(cx + r * cos(pi / 8 + i * TAU / 8), cy + r * sin(pi / 8 + i * TAU / 8), z) for i in range(8)] for r, z in ((17, 0), (17, 1.6), (14.6, 2.4), (14.6, 11.9))], "foot", (False, False))
    for s in (-1, 1):
        k.upright((cx + s * 17, cy + s * 24), [(3.2, 0), (3.2, 1.6), (2.3, 2), (2.3, 11.9)], "copper", 14)
        for x, y in ((33, -5), (33, 5), (41, 0)):
            k.rod((cx + s * x, cy + y, 3), (cx + s * x, cy + y, 12), 0.85, "post", 8, (False, False))
            k.upright((cx + s * x, cy + y), [(2.1, 0), (2.1, 3.4), (1.6, 3.8), (0, 3.8)], "foot", 12)

    # A neck to each nozzle, and the nozzles.
    for s in (-1, 1):
        with k.within(lambda p, s=s: (cx + s * p[0], cy + s * p[1], p[2])):
            k.loft([[(-15, y, 8.6), (15, y, 8.6), (15, y, 11.8), (13.4, y, 13.4), (-13.4, y, 13.4), (-15, y, 11.8)] for y in (26, 49.4)], "deck")
            k.slab((-9, 17, 0), (9, 49.2, 8.6), "foot")
            k.hose([(13.4, 33, 13), (13.4, 33, 16.2), (13.4, 33.5, 17.2), (13.4, 34.8, 17.7), (13.4, 41.2, 17.7), (13.4, 42.5, 17.2), (13.4, 43, 16.2), (13.4, 43, 13)], 0.9, "copper", 8, (False, False))
            # A round grating on the lobe.
            k.upright((0, 36), [(6.8, 14.4), (6.8, 14.9), (6.2, 15.2), (5.9, 15.2), (5.9, 14.7), (0, 14.7)], lambda band, side: "plate" if band < 4 else "inner", 24)
            for i in range(9):
                with k.at(0, 36, 0, 40 * i):
                    k.loft([[(1.2, -w * 0.35, z), (5.9, -w, z), (5.9, w, z), (1.2, w * 0.35, z)] for w, z in ((0.8, 14.7), (0.62, 15.15))], "plate", (False, True))
            k.upright((0, 36), [(1.7, 14.7), (1.5, 15.3), (0, 15.4)], "plate", 12)
    with k.within(lambda p: (72 - p[0], 23.4 - p[1], p[2])):
        nozzle(k)
    with k.at(24, 120):
        nozzle(k)

    # Two arms on each side lobe.
    for place in (lambda p: (72 + p[0], 72 - p[1], 14.4 + p[2]), lambda p: (72 + p[0], 72 + p[1], 14.4 + p[2]),
                  lambda p: (24 - p[0], 72 + p[1], 14.4 + p[2]), lambda p: (24 - p[0], 72 - p[1], 14.4 + p[2])):
        with k.within(place):
            with k.within(lambda p: (p[0], p[1], p[2] * 1.12)):
                arm(k, 10)


LOOK = {
    "shell": ("plate", 0x4C6070, "steel"), "side": ("dark", 0x2A3436, "paint"), "under": ("dark", 0x1C1F22, "paint"),
    "face": ("plate", 0x7C8E94, "steel"), "gilt": ("trim", 0xB08A3C, "chrome"), "bore": ("dark", 0x101214, "satin"),
    "lens": ("visor", 0x9AA2A8, "chrome"), "edge": ("plate", 0x626C70, "steel"), "deck": ("plate", 0x55707C, "steel"),
    "foot": ("dark", 0x2C3638, "paint"), "post": ("trim", 0x5E7F98, "chrome"), "bronze": ("trim", 0x8C6840, "chrome"),
    "plate": ("plate", 0x65756A, "steel"), "ring": ("plate", 0x74887C, "steel"), "inner": ("dark", 0x23241F, "paint"),
    "lead": ("dark", 0x1C2C8C, "satin"), "copper": ("trim", 0x7D4426, "steel"), "drum": ("plate", 0x4A4648, "steel"),
    "lid": ("paint", 0x324640, "satin"), "well": ("dark", 0x3A3E3C, "paint"), "panel": ("plate", 0x57545A, "steel"),
    "arm": ("paint", 0xD0A824, "satin"), "gold": ("paint", 0xC98F1C, "satin"), "joint": ("paint", 0xA88A24, "satin"),
    "piston": ("dark", 0x3A3A40, "steel"),
}
pick = lambda *names: {n: LOOK[n] for n in names}

MODELS = library(
    base_great_machine=prop(range(168, 192), machine, LOOK, (4, 6), 1024, bevel=0.22, guesses=[
        "the far nozzle, which mirrors the near one", "the fourth arm", "the wiring and blocks under the drum", "the pillar and pipes below the platform", "everything seen from behind"]),
    base_machine_nozzle=prop((182, 183), nozzle, pick("shell", "side", "under", "face", "gilt", "bore", "lens", "edge"), (2, 1), guesses=["the plain back"]),
    base_machine_arm=prop((191,), arm, pick("arm", "gold", "joint", "piston"), guesses=["pistons", "the side away from the sprite"]),
)
