"""Adding machines: a sloped keyboard, a paper roller, a display bar on two
posts and a crank with a red ball. The red one has a side strip instead."""

from appliance_parts import *

USES = SHARED
W, FRONT = 7.1, 6.6


def till(name, body, cheek, panel, keys, bar, crank=True):
    def build():
        look = Goods(name)
        body_, cheek_ = look.paint("body", body), look.paint("cheek", cheek)
        panel_, keys_, bar_ = look.paint("panel", panel, 0.5), look.paint("keys", keys, 0.4), look.paint("bar", bar)
        gap, post = look.matte("gap", 0x1C2016), look.metal("post", 0xC4C4C8)
        m = start("till")
        side = [(FRONT, BELT), (FRONT, h(1.7)), (FRONT - 0.5, h(2)), (-2.6, h(4.7)), (-3, h(5.4)), (-6, h(5.7)), (-6.5, h(5.3)), (-6.5, BELT)]
        m.prism(side, -W + 0.5, W - 0.5, body_, axis="x", bevel=0)
        for s in (-1, 1):
            proud = [(y + (0.2 if y > 0 else -0.1), z + 0.5 if z > 0 else z) for y, z in side]
            m.prism(proud, min(s * (W - 0.8), s * W), max(s * (W - 0.8), s * W), cheek_, axis="x", bevel=0)
        block(m, (-W + 1, FRONT - 0.3, 0.4), (W - 1, FRONT + 0.14, 2.1), gap)
        # The keyboard lies on the slope between the front and the roller.
        a, b = Vector((0, FRONT - 0.6, h(2))), Vector((0, -2.5, h(4.65)))
        half, tilt = (b - a).length / 2, math.atan2(b.z - a.z, a.y - b.y)
        with moved(m, (a + b) / 2, (-math.degrees(tilt), "X")):
            block(m, (-5.9, -half + 0.4, -0.2), (5.9, half - 0.5, 0.14), panel_)
            for r in range(4):
                y = half - 1.5 - r * (2 * half - 2.8) / 3
                for c in range(5):
                    key(m, -5 + c * 1.35, y, 0.1, 0.5, 0.52, 0.42, keys_)
                key(m, 3.85, y, 0.1, 1.75, 0.45, 0.32, cheek_ if r == 3 else keys_)
        m.lathe([(-W + 0.75, 1.15), (W - 0.75, 1.15)], cheek_, axis="x", at=(0, -3.3, h(5.55)), sides=10, caps=False)
        for x in (-3.4, 3.4):
            m.tube([(x, -5.4, h(5.4)), (x, -5.6, h(7.7))], 0.32, post, sides=5, caps=False)
        slab(m, (-W - 0.2, -6.5, h(7.4)), (W + 0.2, -4.7, h(8.8)), bar_, 0.4, 0.25)
        block(m, (-W + 0.8, -4.8, h(7.7)), (W - 0.8, -4.58, h(8.5)), gap)
        if crank:
            m.lathe([(-W - 1.6, 1.2), (-W + 0.1, 1.45)], cheek_, axis="x", at=(0, 0.2, h(2.9)), sides=10)
            m.tube([(-W - 1.2, 0.2, h(2.9)), (-W - 1.3, -0.9, h(5.2)), (-W - 1.3, -2, h(8.1))], 0.34, post, sides=5, caps=False)
            m.ball((-W - 1.3, -2.1, h(8.5)), 1.05, look.paint("knob", 0xCB1C0C, 0.15), sides=8, rings=6)
        else:
            strap(m, post, [(W + 0.08, 4.8, h(2.5)), (W + 0.08, -2.4, h(4.9)), (W + 0.08, -5.6, h(5.3))], (0, 0.4, 1), 0.7, 0.3)
        finish(m)
    return build


HIDDEN = ("rear", "underside")
MODELS = {
    "lever-till-gold": prop(till("lever-till-gold", 0x967159, 0xC49C5C, 0xE4DFB0, 0xEBEB9A, 0xE7DFA6), "21F184 21F189", *HIDDEN),
    "lever-till-brown": prop(till("lever-till-brown", 0x966949, 0xC49C5C, 0x7A5640, 0xB08A72, 0xCFAA5D), "21F185 21F186 21F188", *HIDDEN),
    "lever-till-gray": prop(till("lever-till-gray", 0xA2AEAE, 0xB6BABA, 0x9AA6A6, 0x84949C, 0xB6BABA), "21F190", *HIDDEN),
    "lever-till-red": prop(till("lever-till-red", 0xA8180C, 0xC81C0C, 0x282020, 0x4A4848, 0xCB1C0C, False), "21F187", "keyboard", *HIDDEN),
}
