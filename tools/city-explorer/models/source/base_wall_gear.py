"""Single fittings on the walls of the X-COM base: the ribbed steel guard round the
workshop floor, twin tube lamps on a rail, and the fins beside a machine housing.

Sprites 37R14, 37R15, 37R22 and 37R35."""

from base_wall_parts import *

USES = NEEDS

RAIL, REACH = 14.3, 2.0  # height of the guard's top rail, and how far it stands out


def guard(k, line, ribs, end):
    """A bulging sheet under a round rail. line is the rail's course as (along,
    height); the sheet stops at `end`."""
    k.hose([(a, REACH, h) for a, h in line], 1.15, "rail", 8)

    def under(a):
        for (x, z), (X, Z) in zip(line, line[1:]):
            if a <= X:
                return lerp(z, Z, (a - x) / (X - x))
        return line[-1][1]

    cuts = sorted({L, end, *[a for a, _ in line[1:-1] if a < end], *[lerp(L, end, i / 4) for i in range(1, 4)]})
    rings = []
    for a in cuts:
        top = max(under(a) + 0.2, 2.6)
        rings.append([(a, d, lerp(1.2, top, t)) for d, t in ((0, 0), (1.9, 0), (1.7, 0.35), (1.1, 0.75), (0.9, 1), (0, 1))])
    k.loft(rings, "sheet")
    for foot, head in ribs:
        top = under(head) - 0.4
        path = [(lerp(foot, head, t), d, lerp(2.2, top, t)) for t, d in ((0, 2.3), (0.35, 2.1), (0.75, 1.5), (1, 1.4))]
        k.hose(path, [1.2, 1.0, 0.8, 0.9], "rib", 6)
    k.hose([(L, REACH, 2.3), (end, REACH, 2.3)], 0.85, "rib", 8)


RIBS = [(3.3, 6), (11.3, 14), (19.3, 22)]


def guard_middle(k, _):
    guard(k, [(L, RAIL), (12, RAIL), (R, RAIL)], RIBS, R)
    for a in (4, 19.4):
        k.hose([(a, REACH, RAIL + 0.4), (a + 1, 1.3, RAIL + 2.4), (a + 2, 0.6, 19.6)], [0.95, 0.7, 0.15], "rib", 6)


def guard_right(k, _):
    """The rail bends down to the floor."""
    course = [(L, RAIL), (4.5, RAIL), (7.4, 14.2), (10.2, 13.7), (12.7, 12.5), (15, 10.7), (17.3, 8.3), (19.6, 5.7), (21.6, 3.6), (22.7, 1.9)]
    guard(k, course, [*RIBS[:1], (10.2, 12.2), (16, 16.6)], 21.2)


def twin_lamps(k, light):
    """Two upright tubes, white above and below the rail that holds them."""
    k.bar(4.7, 19.2, 8.6, 18, 0.25, "back")
    k.bar(L, R, 11.2, 15.6, 0.8, "strap")
    for a in (9.4, 16):
        k.bar(a - 1, a + 1, 12.8, 14.8, 2, "band", foot=0.6)
        with k.at(a, 2.4):
            k.turn([(0, 9.9), (1.7, 9.9), (2.1, 10.2), (2.1, 10.5)], "band", 12)
            k.turn([(2.05, 12.6), (2.3, 12.7), (2.3, 14), (2.05, 14.1)], "band", 12)
            k.turn([(2.05, 16.1), (2.35, 16.2), (2.35, 17.3), (1.8, 17.9), (0, 18.1)], "cap", 12)
        with light.at(a, 2.4):
            for z, Z in ((10.4, 12.7), (14, 16.2)):
                light.turn([(2.02, z), (2.02, Z)], lambda band, j: "tube" if j in (1, 2, 3, 4) else "tube-side", 12)


def fins(k, _):
    """Steel fins that grow shorter downwards, before a recess with two pipes."""
    k.panel([(11, 0), (R, 0), (R, 14.9), (11, 14.9)], 0.2, "recess")
    for a, A, z, Z, out in ((2.6, 23.6, 14.8, 16.4, 1.6), (4.8, 21.2, 12.3, 14, 1.4), (6.9, 18.4, 9.8, 11.5, 1.2), (9.6, 15.8, 6.9, 8.4, 1)):
        mid = (z + Z) / 2
        k.panel([(a, mid), (a + 1.6, z), (A - 1, z), (A, mid), (A - 1, Z), (a + 1.6, Z)], out, "fin", ease=0.35)
    for a, H in ((18.3, 9), (22.2, 12.2)):
        shape = [(0, 1.4), (1.5, 1.4), (1.5, H - 0.6), (1.1, H), (0, H)]
        with k.at(a, 0.2), k.joined():
            k.turn(shape, "pipe", 8, (0, pi))
            k.face([*[(r, 0, z) for r, z in shape], *[(-r, 0, z) for r, z in shape[-2:0:-1]]], (0, 1, H / 2), "pipe")


GUARD = {"rail": ("trim", 0xA3B0B4, "chrome"), "rib": ("plate", 0xA0AFB6, "steel"), "sheet": ("plate", 0x67757B, "steel")}
MODELS = library(
    base_guard_middle=fitting("37R14", guard_middle, GUARD, guesses=["the top of the sheet behind the rail"]),
    base_guard_end_right=fitting("37R15", guard_right, GUARD, guesses=["the top of the sheet behind the rail"]),
    base_twin_tube_lamps=fitting("37R22", twin_lamps, {
        "back": ("paint", 0x8A3E30, "case"), "strap": ("plate", 0x8E8A82, "case"), "band": ("trim", 0x9A9A98, "satin"),
        "cap": ("dark", 0x5C5C5C, "satin"), "tube": ("glow", 0xFAFAFC, 1), "tube-side": ("glow", 0xC9CDD0, 1)}, guesses=["the brackets"]),
    base_wall_fins=fitting("37R35", fins, {"recess": ("dark", 0x1C2526, "case"), "fin": ("plate", 0x3F4D50, "steel"), "pipe": ("plate", 0x434248, "steel")}, guesses=["how far the fins stand out"]),
)
