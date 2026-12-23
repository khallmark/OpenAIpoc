"""Stools of the city's bars, homes, factories and recycling plants."""

from chair_parts import *

USES = ["chair_parts.py"]
UNDER = ["underside"]


def square_pad(k):
    """A square vinyl pad on four wooden legs, tied by rails under the pad."""
    k.pad(oval(20, 3.75, 3.75, 0.3), [(0.9, 4.75), (1, 4.98), (1, 5.6), (0.93, 5.98), (0.7, 6.12)], "pad")
    for x, y in corners(2.3, 2.3):
        k.stick([(x, y, 0), (x, y, 4.8)], 1.05, 1.05, "leg", (True, False))
    for s in (-2.3, 2.3):
        k.stick([(-2.3, s, 4.3), (2.3, s, 4.3)], 0.5, 1.1, "leg", (False, False))
        k.stick([(s, -2.3, 4.3), (s, 2.3, 4.3)], 0.5, 1.1, "leg", (False, False))


def wooden_round(z):
    def draw(k):
        k.turned([(3.95, z - 0.1), (4.25, z + 0.2), (4.25, z + 0.65), (3.9, z + 0.95), (0, z + 1.05)], "seat", 14)
        for i in range(4):
            x, y = 2.35 * cos(i * TAU / 4), 2.35 * sin(i * TAU / 4)
            k.tube([(x, y, 0), (x, y, z)], 0.42, "leg", 5, (True, False))
    return draw


def low_padded(k):
    """A thick pad on a wooden apron and four stout legs."""
    k.turned([(3.55, 4), (3.7, 4.95)], "wood", 12, caps=(True, False))
    k.turned([(3.7, 4.95), (4.2, 5.1), (4.3, 5.55), (4.1, 6.1), (3.4, 6.42), (0, 6.5)], lambda band, i: "rim" if band < 2 else "pad", 14, caps=(False, True))
    for x, y in corners(2.75, 2.75):
        k.stick([(x, y, 0), (x, y, 4.9)], 1, 1, "wood", (True, False))


def pedestal(k):
    """A square top on a steel post with four splayed feet."""
    k.pad(oval(16, 3.6, 3.6, 0.2), [(0.92, 8.1), (1, 8.25), (1, 8.6), (0.94, 8.75)], "seat")
    k.turned([(1, 0.8), (1, 1.6), (0.5, 1.9), (0.55, 7.6), (1.9, 8.1)], "steel", 6, caps=(True, False))
    for i in range(4):
        c, s = cos(i * TAU / 4), sin(i * TAU / 4)
        k.tube([(r * c, r * s, z) for r, z in ((0.5, 1.5), (2.4, 1.15), (4.3, 0.35))], [0.7, 0.62, 0.5], "steel", 4, (False, True))


# The tube rises at the back on both sides and loops forward over the floor.
FRAME = [(-2.9, -1.3, 6.4), (-2.9, -1.3, 0.8), (-2.9, -0.8, 0.35), (-2.9, 1.9, 0.35), (-2.4, 2.5, 0.35)]
FRAME += [(-x, y, z) for x, y, z in reversed(FRAME)]
# Black vinyl over a gilt band.
DRUM = [(3.6, 6.2), (3.85, 6.35), (3.9, 6.8), (4, 6.95), (3.95, 7.4), (3.4, 7.8)]


def sled(k):
    k.tube(FRAME, 0.42, "chrome", 4, (False, False))
    k.turned([*DRUM, (0, 7.9)], lambda band, i: "band" if band == 1 else "pad", 14)


# The torn seat, fitted to the sprite: the angle round the drum, how far the rim
# is pushed in or out there, and the edge of the hole in its middle.
TORN = [(176, 0.96, -1.9, 0.3), (205, 1.03, -0.9, -0.5), (232, 1.06, 0.2, -1.1), (254, 0.86, 0.6, -1.2), (274, 0.8, 1.3, -0.9), (298, 0.92, 2, -0.5),
        (325, 1.16, 2.6, 0), (352, 1.2, 2.9, 0.6), (380, 1.1, 2.8, 1.3), (405, 1, 2.3, 1.9), (432, 1, 1.4, 2.1), (460, 1.02, 0.4, 2), (490, 1.02, -0.5, 1.8), (516, 0.95, -1, 1.6)]
# Its frame is bent: the posts lean together where the seat was fixed.
BENT = [(0.4, 0.7, 6.75), (-2.9, -3.1, 4.6), (-3.3, -3.7, 3.6), (-3.3, -3.7, 0.7), (-3.6, -3, 0.35), (-4.7, 1.5, 0.35), (1, 1.8, 0.35), (1.5, 1.1, 0.35), (2, -1.4, 0.7), (2, -1.4, 5), (1.6, -1.2, 5.6), (0.4, 0.7, 6.75)]


def sled_broken(k):
    """The frame still stands. The seat, drawn larger, has tipped off its mount
    and is split from the rim to a hole in the middle."""
    k.tube(BENT, 0.42, "chrome", 4, (False, False))
    m, base = k.m, k.m.xf.copy()
    m.xf = (base @ Matrix.Translation((-5.16, -1.29, 6.59 * TALL)) @ Matrix.Rotation(math.radians(-25.3), 4, "Y")
            @ Matrix.Rotation(math.radians(34.2), 4, "X") @ Matrix.Scale(1.484, 4) @ Matrix.Translation((0, 0, -7 * TALL)))
    # The drum is swept round the hole from one side of the split to the other.
    rings = []
    for turn, push, x, y in TORN:
        c, s = cos(math.radians(turn)), sin(math.radians(turn))
        rings.append([(x, y, 6.2), *[(r * push * c, r * push * s, z) for r, z in DRUM], (x, y, 7.9)])

    def ink(band, side):
        # Stuffing shows in the split, along the upper lip and where the cover left the rim.
        if side < 0 or (side == 7 and band < 3) or (side == 2 and band in (4, 6)):
            return "foam"
        return "band" if side == 2 else "pad"

    k.skin(rings, ink, lambda band, side: side != 7)
    # Through the hole: the dark base, and the steel plate that held the seat.
    k.sheet([(x, y, 6.6) for _, _, x, y in TORN], (0, 0, 1), "pad")
    k.stick([(-1.7, 1.3, 7.7), (2.2, 2, 7.75)], 0.7, 0.5, "chrome")
    k.stick([(1.1, -0.7, 7.2), (2.7, 0.4, 7.2)], 0.5, 0.5, "chrome")
    m.xf = base


WOOD = "paint"
RED = {"pad": ("suit", "leather", 0x9E180C), "leg": (WOOD, "wood", 0x8A654D)}
DULL = {"pad": ("suit", "leather", 0x651818), "leg": (WOOD, "wood", 0x71593C)}
ROUND = {"seat": ("paint", "paint", 0x59829A), "leg": (WOOD, "wood", 0x866138)}
STEEL = {"steel": ("trim", "chrome", 0xB6B6B6)}
SLED = {"pad": ("suit", "leather", 0x202020), "band": ("trim", "gilt", 0xCBAA2C), "chrome": ("plate", "chrome", 0xA6A6A6)}

MODELS = {
    "square-pad-stool": model("square-pad-stool", square_pad, RED, "03F199", UNDER),
    "square-pad-stool-dull": model("square-pad-stool-dull", square_pad, DULL, "33F202", UNDER),
    "wooden-round-stool": model("wooden-round-stool", wooden_round(6.4), ROUND, "04F56 21F144 33F194", []),
    "wooden-round-stool-large": model("wooden-round-stool-large", wooden_round(3.8), ROUND, "33F195", [], 1.85),
    "low-padded-stool": model("low-padded-stool", low_padded, {
        "pad": ("suit", "fabric", 0xA682BA), "rim": ("suit", "fabric", 0xA26D82), "wood": (WOOD, "wood", 0x924134)}, "33F208", UNDER),
    "pedestal-stool": model("pedestal-stool", pedestal, {"seat": ("paint", "plastic", 0x59829A), **STEEL}, "04F58", UNDER),
    "pedestal-stool-teal": model("pedestal-stool-teal", pedestal, {"seat": ("paint", "plastic", 0x38AA9A), **STEEL}, "08F224", UNDER),
    "sled-stool": model("sled-stool", sled, SLED, "08F222", UNDER),
    "sled-stool-broken": model("sled-stool-broken", sled_broken, {**SLED, "foam": ("suit", "foam", 0x866138)}, "33F193",
                               ["underside", "shape of the tear"], 1.3),
}
