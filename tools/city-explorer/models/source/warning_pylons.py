"""Warning pylons. Their pipes swing out as far as the sprites show, 10.3 units
from the middle, and stand clear of a wall on the tile.

build.py reads the scripts by name and the last entry of a name counts, so these
replace the ones in machine_cabinets.py. An edit there would make its other models stale."""

from functools import partial

from machine_prop_parts import *

USES = ["machine_prop_parts.py"]


def pylon(p, sign, mark):
    """A dark post with a sign under a sloped hood, a lit panel and bent pipes."""
    M = surfaces(p, body=("black", 0x34383A), hood=("enamel", 0x59829A), sign=("enamel", sign), mark=("plastic", mark),
                 metal=("steel", 0x9AA6AE), pipe=("chrome", 0xC4CCD4), pane=("lens", 0x4E7488), lamp=("light", 0xC82414, 0.8))
    m = Mesh(p)
    block(m, (-5.4, -6, 0), (5.4, 8, 9.2), M.body)
    block(m, (-4.9, -4.8, 9), (4.9, 7.6, 18.8), M.body)
    m.prism([(7.6, 18.2), (-4.9, 18.2), (-6, 19), (-6, 26.4), (7.6, 26.8)], -5.4, 5.4, M.body, bevel=0.3)
    # The hood is a bent sheet over the head.
    m.prism([(7.9, 26.6), (-6.3, 26.2), (-6.3, 26.9), (-5, 28.2), (6, 29.4), (7.9, 28.4)], -5.8, 5.8, M.hood, bevel=0.3)
    with on(m, "front", 6):
        plate(m, -4.8, 19.4, 4.8, 25.9, 0.3, M.sign)
        m.prism([(2.4, 25.4), (-1.8, 22.3), (-0.1, 22.4), (-2.4, 19.9), (1.9, 23.1), (0.2, 23.0)], 0.25, 0.42, M.mark, axis="z", bevel=0)
    with on(m, "front", 4.8):
        plate(m, -1.4, 9.9, 1.2, 17.2, 0.6, M.metal)
        plate(m, 1.9, 12, 3.0, 17.6, 0.4, M.pane)
        plate(m, -3.6, 15.4, -1.9, 17, 0.4, M.metal)
    with on(m, "front", 6):
        plate(m, -5.1, 1.2, 5.1, 8.2, 1.1, M.metal)
        plate(m, -3.9, 2.2, 0.4, 7.2, 1.3, M.pane)
        patch(m, 1.1, 2.4, 3.9, 7.0, 1.3, M.lamp)
    for s in (-1, 1):
        for y in (4.4, -1.6):
            m.tube([(s * 4.6, y, 9.8), (s * 7.4, y, 9.6), (s * 8.7, y, 8.4), (s * 9.3, y, 6.2), (s * 9.3, y, 0.7)], 1.0, M.pipe, sides=5, caps=False)
            m.lathe([(0, 1.3), (0.7, 1.25), (0.8, 1.1)], M.body, axis="z", at=(s * 9.3, y, 0), sides=6, caps=False)
        block(m, (min(s * 4.8, s * 5.3), 2, 10.4), (max(s * 4.8, s * 5.3), 5.8, 17.6), M.metal)
    done(m)


POST = "back and far side"
MODELS = {
    "warning-pylon": (partial(pylon, "warning-pylon", 0xCBAA2C, 0x141414), prop(["02F104", "02F105", "28F74", "30F177"], POST)),
    "warning-pylon-red": (partial(pylon, "warning-pylon-red", 0x8E8651, 0x9E180C), prop(["01F15"], POST)),
}
