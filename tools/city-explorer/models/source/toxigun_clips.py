"""Toxigun clips A, B and C, plates W34 to W36: one body with a glowing phial and
a dart barrel, and three kinds of claw. Drawn in pixels of the top view: the
first number runs from the front edge to the rear, the last one up."""

from item_parts import *

USES = ["item_parts.py"]
UNIT, MIDDLE = 0.0074, (0, 107, 20)


def body(m, look, phial):
    steel = look.chrome
    # Wedge with a round hump across it; the cheeks lean in.
    hump = [(107 + 44 * cos(a), 58 + 44 * sin(a)) for a in [math.radians(d) for d in (14, 40, 66)]]
    fore = [(107 + 44 * cos(a), 58 + 44 * sin(a)) for a in [math.radians(d) for d in (114, 136, 156)]]
    low = [(0, 0), (214, 0), (214, 9), *hump[:1], (134, 82), (80, 82), *fore[-1:], (0, 34)]
    wide = lambda z: lerp(110, 86, min(1, max(0, z) / 100))
    loft(m, steel, [[(s * wide(z), y, z) for y, z in low] for s in (-1, 1)], smooth=False)
    for lo, hi in ((-88, -64), (64, 88)):
        m.lathe([(lo, 47), (hi, 47)], steel, axis="x", at=(0, 107, 58), sides=20)
    m.lathe([(-70, 38), (-22, 38)], look.glow("hot", phial[0], 0.7), axis="x", at=(0, 107, 62), sides=14, caps=False)
    m.lathe([(-22, 38), (22, 38)], look.glow("warm", phial[1], 0.7), axis="x", at=(0, 107, 62), sides=14, caps=False)
    m.lathe([(22, 38), (70, 38)], look.glow("deep", phial[2], 0.75), axis="x", at=(0, 107, 62), sides=14, caps=False)
    # Dart barrel, nose down.
    with moved(m, (0, 82, -19), (11, "X")):
        m.lathe([(98, 14), (98, 21), (-60, 21)], look.gunmetal, sides=14)
        m.lathe([(-52, 22), (-54, 26), (-80, 26), (-82, 23)], steel, sides=16)
        m.lathe([(-80, 24), (-84, 27), (-98, 27), (-100, 25), (-100, 20)], look.black, sides=16, caps=False)
        m.lathe([(-100, 20), (-72, 18), (-72, 0)], look.void, sides=16, caps=False, flow=-1)
    for s in (-1, 1):
        m.lathe([(s * 92, 30), (s * 104, 17), (s * 122, 12), (s * 138, 17), (s * 150, 30)], steel, axis="x", at=(0, 96, 48), sides=12, caps=False)


def pod(m, look):
    m.lathe([(142, 0), (136, 8), (118, 16), (80, 24), (30, 28), (-20, 28), (-70, 24), (-110, 16), (-130, 8), (-136, 0)], look.chrome, sides=14, caps=False, squash=(1, 1.2))


def horn(m, look):
    m.lathe([(100, 0), (96, 13), (84, 25), (64, 33), (40, 35), (22, 34), (14, 32), (14, 32), (10, 30), (-128, 0)], look.chrome, sides=14, caps=False)


def talon(m, look):
    m.lathe([(112, 18), (112, 24), (106, 27), (92, 27), (88, 25), (84, 27), (78, 27)], look.chrome, sides=14)
    m.lathe([(80, 24), (64, 33), (34, 39), (0, 38), (-30, 31), (-46, 27), (-46, 27), (-48, 24)], look.chrome, sides=14, caps=False)
    path = [(0, -44, 0), (0, -66, -1), (0, -92, -5), (0, -118, -12), (0, -140, -22)]
    m.tube(path, lambda t: 26 * (1 - t) ** 0.8 + 1.5, look.chrome, sides=12)


def clip(model, claw, phial):
    def make():
        look = Look(model)
        m = begin("clip", UNIT, MIDDLE)
        body(m, look, phial)
        for s in (-1, 1):
            with moved(m, (s * 164, 96, 44), (-6 * s, "Z"), (21, "X")):
                claw(m, look)
        done(m.object())
    return make


GUESS = "rear edge of the body"
MODELS = {
    "toxigun-a-clip": entry(clip("toxigun-a-clip", pod, (0xFF5A50, 0xFF3A2C, 0xFF1C10)), "TOXIGUN_A-CLIP", GUESS),
    "toxigun-b-clip": entry(clip("toxigun-b-clip", horn, (0x58E07C, 0x34DA48, 0x18D020)), "TOXIGUN_B-CLIP", GUESS),
    "toxigun-c-clip": entry(clip("toxigun-c-clip", talon, (0x6C80FF, 0x4858FA, 0x2830F0)), "TOXIGUN_C-CLIP", GUESS),
}
