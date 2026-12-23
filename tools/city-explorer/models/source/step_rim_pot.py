"""Tall pots whose upper half steps out into a wide hollow bowl. Three sizes,
in black and white."""

from appliance_parts import *

USES = SHARED


def pot(name, size, sides, outside, inside):
    def build():
        look = Goods(name)
        body = look.paint("body", outside, 0.22)
        bowl = look.paint("bowl", inside, 0.4)
        m = start("pot")
        wall = [(BELT, 7.4), *((h(z) * size, r) for z, r in ((7.6, 7.5), (8.9, 9.9), (9.7, 10.4), (14.6, 10.4), (15.1, 10)))]
        well = [(h(z) * size, r) for z, r in ((15.1, 10), (14.9, 9.2), (10.2, 8.8), (8.4, 6.4), (3.8, 5.9), (3.6, 0))]
        m.lathe([(z, r * size) for z, r in wall], body, axis="z", sides=sides, caps=False, flow=1)
        m.lathe([(z, r * size) for z, r in well], bowl, axis="z", sides=sides, caps=False, flow=1)
        m.cap([m.v((7.4 * size * cos(a), 7.4 * size * sin(a), BELT)) for a in [(i + 0.5) * TAU / sides for i in range(sides)]], body, flip=True)
        finish(m, 512 if size == 1 else 256, 50)
    return build


BLACK, WHITE = (0x414143, 0x2C2A2C), (0xEFEFEF, 0xC8CCCC)
MODELS = {
    "step-rim-pot": prop(pot("step-rim-pot", 1, 22, *BLACK), "21F171", "floor of the well"),
    "step-rim-pot-white": prop(pot("step-rim-pot-white", 0.69, 20, *WHITE), "21F172", "floor of the well"),
    "step-rim-pot-white-small": prop(pot("step-rim-pot-white-small", 0.48, 16, *WHITE), "21F173", "floor of the well"),
    "step-rim-pot-small": prop(pot("step-rim-pot-small", 0.48, 16, *BLACK), "21F174", "floor of the well"),
}
