"""A salon chair under a glossy blue hood. One bent tube makes the foot and the
post behind the back."""

from appliance_parts import *

USES = SHARED


def chair(name, neck, piping):
    def build():
        look = Goods(name)
        post = look.paint("post", 0x2E6CE0, 0.22)
        plate = look.metal("plate", 0xC7CBC7, 0.2)
        seat = look.new("seat.suit", 0x494951, 0.6)
        roll = look.new("neck.suit", neck, 0.5)
        hood = look.paint("hood", 0x6F9ADC, 0.08)
        inner = look.matte("lining", 0x3A3C40, 0.6)
        motor = look.metal("motor", 0x969696, 0.36)
        m = start("chair")
        m.tube(bend([(0, 4.4, 0.66), (0, 0, 0.66), (0, -4.6, 0.66), (0, -5.9, 3.2), (0, -5.9, h(9)), (0, -5.6, h(10.6)), (0, -4.6, h(12))], 12), 0.66, post, sides=8)
        slab(m, (-3.6, 1.8, 0), (3.6, 5, h(0.9)), plate, 0.9, 0.35, 2)
        slab(m, (-3.2, -6.5, 0), (3.2, -4.5, h(0.7)), plate, 0.6, 0.3)
        m.lathe([(0.9, 1.7), (2.1, 0.9), (h(3.4), 0.85), (h(3.8), 2.4)], plate, axis="z", at=(0, 0.4, 0), sides=10, caps=False)
        stack(m, seat, [(h(3.6), 4.2, 3.8, 1.2), (h(4), 4.75, 4.25, 1.3), (h(4.7), 4.75, 4.25, 1.3), (h(5), 4.1, 3.6, 1)], (0, 0.8), 2)
        m.tube([(-4.3, 5.05, h(3.95)), (4.3, 5.05, h(3.95))], 0.4, look.new("piping.suit", piping, 0.5), sides=6)
        back = [(-2.3, h(4.5), 1), (-3.1, h(6.4), 1), (-3.8, h(8.7), 0.95)]
        loft(m, seat, [[(x * w, y + d, z) for x, d in ((-4.5, -0.9), (4.5, -0.9), (4.7, -0.2), (4.1, 0.6), (-4.1, 0.6), (-4.7, -0.2))] for y, z, w in back])
        m.lathe([(-4.8, 0.8), (-4.3, 1.4), (4.3, 1.4), (4.8, 0.8)], roll, axis="x", at=(0, -3.1, h(8.8)), sides=10)
        m.tube([(0, -5.9, h(7.6)), (0, -3.6, h(7.6))], 0.55, post, sides=6, caps=False)
        # The hood is an egg open below, with a thin wall and its motor behind.
        z, tall = h(13.5), h(4.1)
        egg = lambda s, t: (z + tall * s * sin(t), 4.4 * s * cos(t))
        m.lathe([egg(1, t) for t in (-0.95, -0.5, -0.05, 0.4, 0.8, 1.15)] + [(z + tall, 0)], hood, axis="z", at=(0, -0.6, 0), sides=16, caps=False, flow=1)
        m.lathe([egg(0.92, t) for t in (1.57, 0.8, 0.1, -0.5)] + [egg(0.9, -0.98), egg(1, -0.95)], inner, axis="z", at=(0, -0.6, 0), sides=16, caps=False, flow=1)
        m.lathe([(z + tall - 0.3, 1.1), (z + tall + 0.35, 0.9)], motor, axis="z", at=(0, -0.6, 0), sides=10)
        m.lathe([(-7, 1.9), (-6.4, 2.5), (-3.4, 2.5)], motor, axis="y", at=(0, 0, h(12.6)), sides=12)
        finish(m)
    return build


HIDDEN = ("inside of the hood", "underside")
MODELS = {
    "hood-dryer-chair": prop(chair("hood-dryer-chair", 0x305D92, 0x344171), "21F207 21F208 21F210", *HIDDEN),
    "hood-dryer-chair-teal": prop(chair("hood-dryer-chair-teal", 0x4AB49E, 0x38AA9A), "21F209", *HIDDEN),
}
