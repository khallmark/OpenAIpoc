"""A slim stand on four bowed feet, with a wooden grip and a tube that crooks
over at the top. Its hanging end is long on one and short on the other."""

from appliance_parts import *

USES = SHARED


def stand(name, drop):
    def build():
        look = Goods(name)
        tube = look.metal("tube", 0xDADADA, 0.22)
        grip = look.paint("wood", 0xA8662C, 0.42, vary=(0x8A4E1E, 0.8, 0.5))
        m = start("stand")
        for k in range(4):
            a = k * pi / 2 + 0.79
            path = [(r * cos(a), r * sin(a), h(z)) for r, z in ((0, 1.65), (1.5, 1.75), (2.8, 1.2), (3.6, 0.5), (3.8, 0.02))]
            m.tube(path, thick(0.5, 0.48, 0.44, 0.4, 0.5), tube, sides=6)
        m.lathe([(h(1), 0.7), (h(1.4), 1), (h(2.3), 1), (h(2.7), 0.7), (h(17), 0.7)], tube, axis="z", sides=10)
        m.lathe([(h(11.3), 0.7), (h(11.5), 1.3), (h(11.8), 1.4), (h(16.1), 1.4), (h(16.4), 1.25), (h(16.6), 0.7)], grip, axis="z", sides=12)
        path = [(0, 0, h(16.6)), (0, 0.3, h(17.2)), (0, 1.6, h(17.55)), (0, 4.6, h(17.2)), (0, 5.9, h(16.6)), (0, 6.1, h(15.8)),
                (0, 6.1, h(16 - drop)), (0, 5.6, h(15.65 - drop)), (0, 4.9, h(15.7 - drop)), (0, 4.6, h(16.1 - drop))]
        m.tube(path, 0.42, tube, sides=8)
        finish(m, 512)
    return build


MODELS = {
    "crook-stand": prop(stand("crook-stand", 5.4), "21F205", "what the stand is for"),
    "crook-stand-short": prop(stand("crook-stand-short", 1.4), "21F206", "what the stand is for"),
}
