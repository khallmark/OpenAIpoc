"""Wet floor signs. The sheet and its stand are 18 units wide, as in the sprites.

build.py reads the scripts by name and the last entry of a name counts, so these
replace the ones in cleaning_gear.py. An edit there would make its other models stale."""

import household_parts
from household_parts import *

USES = household_parts.USES


def lettering(edge, ink):
    """An orange border and four lines of words that shorten toward the top."""
    def make(n, c, r):
        x, _, z = split(n)[:3]
        a = n.math("ABSOLUTE", x)
        half = n.math("SUBTRACT", 9.15, n.math("MULTIPLY", z, 0.61))
        rim = n.math("MAXIMUM", n.ramp(n.math("SUBTRACT", a, half), -0.62, -0.5), n.math("SUBTRACT", 1.0, n.ramp(z, 0.85, 0.97)))
        c = n.mix(rim, c, rgb(edge))
        words = None
        for k, (row, gap) in enumerate(((2.6, 1.4), (5.0, -1.1), (7.4, 0.5), (9.6, 9))):
            line = n.math("MULTIPLY", between(n, z, row - 0.42, row + 0.42), n.math("SUBTRACT", 1.0, n.ramp(n.math("SUBTRACT", a, half), -1.75, -1.65)))
            line = n.math("MULTIPLY", line, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", x, gap)), 0.3, 0.38))
            words = line if words is None else n.math("MAXIMUM", words, line)
        return n.mix(words, c, rgb(ink)), r, None
    return make


def sign(name, yellow, edge, ink, wire):
    def build():
        look = Home(name)
        face = look.new("sheet.paint", yellow, 0.4, custom=lettering(edge, ink), bevel=0, grime=None)
        back = look.new("back.paint", yellow, 0.45, bevel=0)
        steel = look.new("flange.trim", 0xC7CBC7, 0.3, 0.5, bevel=0)
        rod = look.new("wire.trim", wire, 0.35, 0.5, bevel=0)
        m = Mesh("sign")
        # The sheet leans back; u runs across it and t up it.
        at = lambda u, t, o=0: (u * lerp(9.0, 0.85, t), lerp(-5.5, 0.5, t) + o, lerp(0.35, 13.7, t))
        corners = ((-1, 0), (1, 0), (1, 1), (-1, 1))
        front = [m.v(at(*c)) for c in corners]
        rear = [m.v(at(*c, 0.35)) for c in corners]
        m.f(front, face, False)
        m.f(rear[::-1], back, False)
        m.grid([rear, front], back, wrap=True, smooth=False)
        # Both edges fold back into a bright flange.
        for s in (-1, 1):
            a, b, c, e = (at(s, 0, 0.1), at(s, 1, 0.1), at(s, 1, 1.0), at(s, 0, 1.0))
            put = lambda p, o: m.v((p[0] + s * o, p[1], p[2]))
            outer, inner = [put(p, 0.16) for p in (a, e, c, b)], [put(p, -0.02) for p in (a, e, c, b)]
            m.f(outer if s > 0 else outer[::-1], steel, False)
            m.f(inner[::-1] if s > 0 else inner, steel, False)
            m.grid([inner, outer], steel, wrap=True, smooth=False, flip=s < 0)
        # The stand is one loop of wire on the floor, with two legs to the top.
        m.tube([(-8.7, -5.2, 0.25), (-8.7, 5.2, 0.25), (-7.9, 6, 0.25), (7.9, 6, 0.25), (8.7, 5.2, 0.25), (8.7, -5.2, 0.25)], 0.23, rod, sides=5, caps=False)
        for s in (-1, 1):
            m.tube([(s * 1.3, 6, 0.25), (s * 0.3, 0.9, 13.0)], 0.2, rod, sides=5, caps=False)
        finish(m.object())
    return build


MODELS = {
    "wet-floor-sign": prop(sign("wet-floor-sign", 0xEBD718, 0xC78A20, 0x8A5D20, 0x758090), "02F115 10F109", "back of the sheet"),
    "wet-floor-sign-amber": prop(sign("wet-floor-sign-amber", 0xFFDC55, 0xE09A38, 0x8E5A24, 0x4E8088), "35F16", "back of the sheet"),
}
