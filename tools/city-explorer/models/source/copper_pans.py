"""Three copper pans stacked by size. The lower two have steel handles, the open
top one a loop."""

from appliance_parts import *

USES = SHARED


def build():
    look = Goods("copper-pans")
    copper = look.new("copper.trim", 0xB4785A, 0.26, 0.4)
    lining = look.new("lining.trim", 0x8E6048, 0.4, 0.3)
    steel = look.metal("handle", 0xB6B6B6, 0.24)
    m = start("pans")

    def pan(r, z, top):
        z, top = h(z), h(top)
        m.lathe([(z, 0), (z, r - 0.4), (z + 0.45, r), (top - 0.6, r), (top - 0.35, r + 0.28), (top, r + 0.28), (top, r - 0.25)], copper, axis="z", sides=28, caps=False, flow=1)
        m.lathe([(top, r - 0.25), (top - (0.5 if r > 3.5 else h(3)), r - 0.3), (top - (0.5 if r > 3.5 else h(3)), 0)], lining, axis="z", sides=28, caps=False, flow=1)

    pan(4.9, 0, 4.6)
    pan(4.1, 4.4, 8.9)
    pan(3.1, 8.7, 12.5)
    for r, z, reach in ((4.9, 3.8, 12.6), (4.1, 8.1, 9.6)):
        block(m, (r - 0.2, -0.9, h(z) - 0.55), (r + 0.8, 0.9, h(z) + 0.55), steel, 0.1)
        m.tube([(r + 0.5, 0, h(z)), (reach - 1.5, 0, h(z) + 0.2), (reach - 0.3, 0, h(z) + 0.2), (reach, 0, h(z) + 0.2)], thick(0.45, 0.45, 0.6, 0.35), steel, sides=8)
    m.tube(bend([(2.9, 0, h(11.8)), (4.6, 0, h(11.9)), (5.5, 0, h(11.1)), (5.5, 0, h(10.4)), (4.6, 0, h(9.6)), (2.9, 0, h(9.6))], 10), 0.45, steel, sides=8, caps=False)
    finish(m)


MODELS = {"copper-pans": prop(build, "21F215", "inside of the top pan", "far sides")}
