"""Filter coffee makers: a rear tower, a filter housing over the jug and a dark
cap. One stands straight, the taller one leans back."""

from appliance_parts import *

USES = SHARED


def maker(name, slanted):
    def build():
        look = Goods(name)
        shell = look.paint("shell", 0xE6E8EA, 0.3)
        front = look.paint("front", 0xD0D2D8, 0.34)
        trim = look.metal("trim", 0xC7CBC7)
        dark = look.matte("cap", 0x343434, 0.5)
        glass = look.lens("sight", 0x120E0E)
        m = start("maker")
        block(m, (-5.2, -7.8, BELT), (5.2, 7.8, 0.1), dark)
        slab(m, (-5.4, -8.1, 0), (5.4, 8.1, 1.3), trim, 0.8, 0.3)
        slab(m, (-4.9, -7.6, 1.2), (4.9, 7.6, 1.7), dark, 0.6, 0.15)
        w, low, top = 4.5, h(4.4), h(11.7 if slanted else 9)
        with leaning(m, 0.5 / TALL if slanted else 0, h(1)), moved(m, (0, 2.6 if slanted else 0, 0)):
            slab(m, (-w + 0.6, -6.8, 1.5), (w - 0.6, -0.6, top), shell, 0.9, 0.2)
            slab(m, (-w, -1, low), (w, 5.8, top), shell, 1.1, 0.2)
            for s in (-1, 1):
                side = lambda y, z, Y, Z, x, mat: block(m, (min(s * (w - 0.2), s * (w + x)), y, z), (max(s * (w - 0.2), s * (w + x)), Y, Z), mat)
                side(0.1, low + 0.9, 4.7, top - 0.7, 0.14, trim)
                side(0.7, low + 1.6, 4.1, top - 1.4, 0.24, glass)
            block(m, (-w + 1.3, 5.6, low + 0.9), (w - 1.3, 6.1, top - 0.7), front)
            m.lathe([(low - 1, 0.8), (low + 0.1, 1.6)], dark, axis="z", at=(0, 3.2, 0), sides=8)
            stack(m, dark, [(top, w + 0.15, 6.6, 1.2), (top + 0.7, w + 0.15, 6.6, 1.2), (top + 1.2, w - 0.6, 5.8, 1.1), (top + 1.5, w - 2.2, 4.2, 0.9)], (0, -0.5))
        y = 5 if slanted else 3.6
        jug = look.paint("jug", 0xF0F0F0, 0.12)
        m.lathe([(1.65, 2.5), (1.95, 2.5)], trim, axis="z", at=(0, y, 0), sides=12, flow=1)
        m.lathe([(1.9, 1.5), (3.1, 2.45), (4.5, 2.45), (6.1, 1.4), (6.8, 1.6), (6.8, 0)], jug, axis="z", at=(0, y, 0), sides=12, caps=False)
        m.tube([(1.5, y + 0.8, 6.2), (2.7, y + 1.7, 5.9), (2.9, y + 1.8, 4.2), (2, y + 1.2, 3.1)], 0.28, dark, sides=4, caps=False)
        block(m, (3.4, 6.3, 1.6), (4.3, 7, 2.2), look.glow("lamp", 0x18CF18, 0.6))
        finish(m)
    return build


HIDDEN = ("rear of the tower", "underside")
MODELS = {
    "coffee-maker": prop(maker("coffee-maker", False), "21F191 21F192 21F193 21F194 30F160", *HIDDEN),
    "coffee-maker-slanted": prop(maker("coffee-maker-slanted", True), "21F195 21F196 21F197 21F198 30F158 30F159", *HIDDEN),
}
