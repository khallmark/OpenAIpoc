"""Mind Shield (W38), with the red bar seated against the front panel."""

from hand_devices import concertina
from item_parts import *

USES = ["hand_devices.py", "item_parts.py"]


def shield():
    look = Look("mind-shield")
    chrome, black, red = look.chrome, look.black, look.new("bar.paint", 0xD81A14, 0.3, 0.05, vary=(0xA80C0A, 1.4, 0.5), grime=(0x2A0404, 0.5))
    m = begin("shield", 0.0100, (0, 0, -90))
    # Drum-shaped hull, half a disc from the side.
    arc = [(210 * cos(a), -20 + 280 * sin(a)) for a in [math.radians(d) for d in range(180, 361, 18)]]
    m.prism([*arc, (150, 30), (-150, 30)], -56, 74, look.new("hull.paint", 0x6A0C0C, 0.36, 0.2, vary=(0x3A0404, 1.4, 0.7), grime=(0x0C0202, 0.7), wear=(0xB04040, 0.4)), axis="x", bevel=0)
    m.prism([(y * 0.86, -20 + (z + 20) * 0.9) for y, z in arc] + [(130, 40), (-130, 40)], -66, 84, look.gunmetal, axis="x", bevel=0)
    # Scanner barrel across the top, with eight bright rails and a dark lens.
    with moved(m, (0, -40, 12)):
        m.lathe([(-150, 62), (-146, 68), (96, 68), (96, 68), (100, 76), (138, 76), (146, 70)], black, axis="x", sides=16)
        m.lathe([(144, 66), (150, 58), (150, 58), (162, 40), (166, 0)], look.new("lens.visor", 0x1A1E26, 0.07, 0.3), axis="x", sides=16, caps=False)
        for k in range(8):
            with moved(m, (45 * k + 22, "X"), (0, 0, 74)):
                m.box((-158, -13, -8), (92, 13, 8), chrome, 0)
    # Front panel with two knobs, and the red bar beside it.
    m.box((-86, -258, -190), (76, -150, -42), chrome, 6)
    for x in (-32, 52):
        m.lathe([(-256, 9), (-272, 9)], chrome, at=(x, 0, -112), sides=8)
        m.lathe([(-270, 22), (-272, 25), (-294, 25), (-298, 20)], black, at=(x, 0, -112), sides=10)
    m.lathe([(-52, 26), (-20, 30)], look.gunmetal, axis="z", at=(30, -170, 0), sides=12)
    m.prism([(-138, -262), (-86, -262), (-74, -240), (-86, -200), (-138, -200), (-150, -240)], -320, -58, red, axis="z", bevel=3)
    m.prism([(110, 40), (220, -10), (240, -90), (150, -120)], 60, 100, red, axis="x", bevel=4)
    # Two steering handles rise behind, joined by a hoop.
    for s in (-1, 1):
        m.tube([(s * 40, -150, -262), (s * 80, -40, -290), (s * 130, 60, -262), (s * 180, 150, -190), (s * 212, 200, -110), (s * 222, 214, -40)], 10, chrome, sides=6)
        with moved(m, (s * 222, 216, -50)):
            concertina(m, look, 0, 116, 23, 4, 8)
            m.lathe([(112, 14), (134, 14), (142, 9), (145, 0)], look.new("tip.trim", 0xB8BAC2, 0.3, 0.4), axis="z", sides=10, caps=False)
        m.ball((s * 148, 92, -238), 15, chrome, sides=8, rings=5)
        for k in range(3):
            m.ball((s * 90 if s > 0 else -72, 60 + 45 * k, -40 - 50 * k), 14, black, sides=6, rings=4)
    m.tube([(-148, 92, -238), (-110, 170, -214), (0, 206, -200), (110, 170, -214), (148, 92, -238)], 9, chrome, sides=6, caps=False)
    done(m.object(), (-2.22, 2.16, 0.95))


MODELS = {
    "mind-shield": entry(shield, "MIND_SHIELD", "back of the hull", "far handle, partly cut off by the plate"),
}
