"""A counter-top machine: a motor block with four knobs, and one or two steel
cylinders ahead of it on a plate with a round nose."""

from appliance_parts import *

USES = SHARED


def mixer(name, color, twin):
    def build():
        look = Goods(name)
        body = look.paint("body", color, 0.4)
        dark = look.matte("knob", 0x2A2A2A, 0.5)
        steel = look.new("cylinder.trim", 0xB8BEBE, 0.26, 0.6)
        m = start("mixer")
        nose = lambda w, z: [(x, y, z) for x, y in [(-w, -10), (w, -10), *((w * cos(i * pi / 8), 4.8 + w * sin(i * pi / 8)) for i in range(9))]]
        loft(m, body, [nose(4.7, BELT), nose(4.7, h(0.7)), nose(4.3, h(1))])
        stack(m, body, [(h(0.9), 3.9, 5.65, 0.9), (h(7.3), 3.9, 5.65, 0.9), (h(8), 3.3, 5.05, 0.7)], (0, -3.85), 2)
        block(m, (-2.4, 1.5, h(1)), (2.4, 2.6, h(6.4)), dark)
        for x in (-1.9, 1.9):
            for y in (-7, -1.6):
                m.lathe([(h(7.95), 1.15), (h(8.45), 1.05)], dark, axis="z", at=(x, y, 0), sides=10)
        for x in (-2.05, 2.05) if twin else (0,):
            r = 1.95 if twin else 2.7
            m.lathe([(h(0.95), r + 0.3), (h(1.4), r + 0.25), (h(1.45), r), (h(6.4), r)], steel, axis="z", at=(x, 5, 0), sides=14, caps=False)
            m.lathe([(h(6.4), r + 0.12), (h(6.75), r + 0.05), (h(7.2), r * 0.7), (h(7.5), 0)], dark, axis="z", at=(x, 5, 0), sides=14, caps=False)
        finish(m)
    return build


MODELS = {
    "cylinder-mixer": prop(mixer("cylinder-mixer", 0xB4875A, False), "21F179 21F180", "rear of the block", "what the machine is"),
    "cylinder-mixer-twin": prop(mixer("cylinder-mixer-twin", 0x717171, True), "21F175", "rear of the block", "what the machine is"),
}
