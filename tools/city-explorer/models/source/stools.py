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


def sled_broken(k):
    """The frame still stands. The torn seat, drawn larger, has slid off it."""
    k.tube(FRAME, 0.42, "chrome", 4)
    m, base = k.m, k.m.xf.copy()
    m.xf = (base @ Matrix.Translation((-3, -2.2, 6.8 * TALL)) @ Matrix.Rotation(math.radians(30), 4, "X")
            @ Matrix.Scale(1.35, 4) @ Matrix.Translation((0, 0, -7 * TALL)))
    # The drum is swept round, short of the tear. Foam shows on both sides of it.
    gap, turn, outline = 0.62, -2.2, [(0.05, 6.2), *DRUM, (1.8, 7.92), (0.05, 7.95)]
    full = TAU - gap
    steps = [0, 0.3, *[0.3 + (full - 0.6) * i / 11 for i in range(1, 11)], full - 0.3, full]
    ring = lambda a: [(r * cos(a), r * sin(a), z) for r, z in outline]

    def ink(band, side):
        if side < 0 or (band in (0, len(steps) - 2) and side in (6, 7)):
            return "foam"
        return "band" if side == 2 else "pad"

    k.skin([ring(gap / 2 + turn + s) for s in steps], ink)
    out = lambda r: (r * cos(turn), r * sin(turn), 6.95)
    k.stick([out(1.0), out(3.5)], 0.9, 0.7 * TALL, "chrome")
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
