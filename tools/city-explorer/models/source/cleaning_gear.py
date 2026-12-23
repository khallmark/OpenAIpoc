"""Wet floor signs, mops with their buckets, a hand dryer and a mirror cabinet."""

import household_parts
from household_parts import *

USES = household_parts.USES


def lettering(edge, ink):
    """An orange border and four lines of words that shorten toward the top."""
    def make(n, c, r):
        x, _, z = split(n)[:3]
        a = n.math("ABSOLUTE", x)
        half = n.math("SUBTRACT", 6.75, n.math("MULTIPLY", z, 0.45))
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
        at = lambda u, t, o=0: (u * lerp(6.6, 0.75, t), lerp(-5.5, 0.5, t) + o, lerp(0.35, 13.7, t))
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
        m.tube([(-6.3, -5.2, 0.25), (-6.3, 5.2, 0.25), (-5.5, 6, 0.25), (5.5, 6, 0.25), (6.3, 5.2, 0.25), (6.3, -5.2, 0.25)], 0.23, rod, sides=5, caps=False)
        for s in (-1, 1):
            m.tube([(s * 1.3, 6, 0.25), (s * 0.3, 0.9, 13.0)], 0.2, rod, sides=5, caps=False)
        finish(m.object())
    return build


def mop(name, bucket, collar, metal, water, pole, strand):
    def build():
        look = Home(name)
        tin = look.new("bucket.plate", bucket, 0.32, metal)
        rim = look.new("collar.paint", collar, 0.3, metal)
        m = Mesh("mop")
        # A bucket under a flared wringer collar, open down to the water.
        m.lathe([(0, 2.85, tin), (0.25, 3.05, tin), (4.3, 3.25, tin), (4.3, 3.25, rim), (4.6, 3.5, rim), (5.4, 4.45, rim), (5.9, 4.65, rim), (6.25, 4.5, rim),
                 (6.1, 4.15, rim), (4.9, 3.1, rim), (3.6, 2.9, rim), (3.6, 2.9, look.new("water.visor", water, 0.08, bevel=0))], tin, axis="z", sides=12)
        head, end = Vector((-6.4, -7.2, 1.7)), Vector((6.3, 7.0, 18.0))
        line = lambda t: head.lerp(end, t)
        m.tube([line(0.05), line(1)], 0.38, look.new("pole.paint", pole, 0.55, vary=(0x8A6A40, 1.4, 0.35), bevel=0), sides=6)
        m.tube([line(0), line(0.1)], 0.68, look.new("clamp.paint", 0xE7E3B6, 0.4), sides=8)
        # Damp cotton strands fan out over the floor.
        cotton = look.new("strand.suit", strand, 0.85, vary=(0xB89A7A, 1.6, 0.5), bevel=0)
        for i in range(9):
            a, r = i * TAU / 9 + 0.2, (3.2, 2.5)[i % 2]
            c, s = cos(a), sin(a)
            m.tube([(head.x + c * 0.2, head.y + s * 0.2, 2.1), (head.x + c * r * 0.45, head.y + s * r * 0.45, 1.25), (head.x + c * r, head.y + s * r, 0.42)],
                   lambda t: 0.42 + 0.16 * sin(pi * t), cotton, sides=4)
        finish(m.object())
    return build


def dryer():
    look = Home("hand-dryer")
    white = look.new("enamel.paint", 0xEFEFEF, 0.28)
    dark = look.new("gap.dark", 0x4A4540, 0.6)
    m = Mesh("dryer")
    ring = lambda w, d, r, z: outline(w, d / 2, (0.1, 0.1, r, r), z, 3, (0, -d / 2))
    skin(m, [(ring(3.2, 5.0, 0.8, 0.4), white), (ring(3.8, 5.7, 1.1, 1.3), white), (ring(4.0, 6.0, 1.1, 6.0), white)], close=False)
    m.cap([m.v(p) for p in ring(3.2, 5.0, 0.8, 0.4)], white, flip=True)
    skin(m, [(ring(3.85, 5.85, 1.1, 5.9), dark), (ring(3.85, 5.85, 1.1, 6.7), dark)], close=False)
    # The hood overhangs the front.
    skin(m, [(ring(3.7, 5.6, 1.0, 6.6), white), (ring(4.6, 7.2, 1.6, 6.6), white), (ring(4.6, 7.2, 1.6, 6.6), white), (ring(4.85, 7.5, 1.7, 7.2), white),
             (ring(4.8, 7.4, 1.7, 9.2), white), (ring(4.3, 6.8, 1.7, 10.5), white), (ring(3.3, 5.5, 1.5, 11.2), white)])
    # Warm air leaves through a short chrome mouth underneath.
    m.box((-2.0, -4.4, 0.0), (2.0, -1.4, 0.6), look.chrome, 0)
    m.lathe([(-5.8, 1.35), (-6.15, 1.3), (-6.3, 1.0)], look.chrome, axis="y", at=(-0.9, 0, 3.7), sides=12)
    m.lathe([(-6.25, 0.9), (-6.6, 0.8), (-6.75, 0.4)], look.new("button.paint", 0x2479FF, 0.25), axis="y", at=(-0.9, 0, 3.7), sides=12)
    finish(m.object())


def silver(n, c, r):
    """Two soft slanting reflections."""
    x, _, z = split(n)[:3]
    d = n.math("FRACT", n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", z, 0.8), x), 0.105))
    k = n.math("MAXIMUM", between(n, d, 0.25, 0.5, 0.03), between(n, d, 0.6, 0.67, 0.03))
    return n.mix(n.math("MULTIPLY", k, 0.55), c, rgb(0xD4E2EA)), r, None


def cabinet(name, cap, glass):
    def build():
        look = Home(name)
        white = look.new("case.paint", 0xEFEFEF, 0.3)
        blue = look.new("cap.paint", cap, 0.3)
        w, d, h = 3.6, 2.6, 16.4
        m = Mesh("cabinet")
        m.box((0.75 - w, -d + 0.7, 1.2), (w - 0.75, 0, h - 1.2), white, 0)
        for s in (-1, 1):
            m.box((min(s * w, s * (w - 0.75)), -d, 1.2), (max(s * w, s * (w - 0.75)), 0, h - 1.2), white, 0)
        for z in (0, h - 1.7):
            m.box((-w - 0.4, -d - 0.5, z), (w + 0.4, 0, z + 1.7), blue, 0.4)
        pane(m, look.new("mirror.visor", glass, 0.06, 0.1, custom=silver, bevel=0, grime=None), -w + 0.75, w - 0.75, 4.7, h - 1.7, -d + 0.62)
        m.box((-w + 0.6, -d - 0.1, 4.0), (w - 0.6, -d + 0.8, 4.5), look.chrome, 0)
        # Three bottles stand on the bottom shelf.
        for x, r, tall, color in ((-1.9, 0.5, 1.9, cap), (-0.3, 0.62, 1.3, 0xBA6128), (1.5, 0.48, 2.1, 0x8A5D20)):
            m.lathe([(1.7, r), (1.7 + tall * 0.72, r), (1.7 + tall * 0.84, r * 0.45), (1.7 + tall, r * 0.45)],
                    look.new(f"bottle{color:x}.paint", color, 0.2, bevel=0), axis="z", at=(x, -d + 0.1, 0), sides=6)
        finish(m.object())
    return build


MODELS = {
    "wet-floor-sign": prop(sign("wet-floor-sign", 0xEBD718, 0xC78A20, 0x8A5D20, 0x758090), "02F115 10F109", "back of the sheet"),
    "wet-floor-sign-amber": prop(sign("wet-floor-sign-amber", 0xFFDC55, 0xE09A38, 0x8E5A24, 0x4E8088), "35F16", "back of the sheet"),
    "mop-and-bucket": prop(mop("mop-and-bucket", 0xB6B6B6, 0xC2C5C8, 0.6, 0x5A6468, 0xBA9669, 0xDBC7B6), "11F57 19F49 28F89 33F107", "water in the bucket"),
    "mop-and-red-bucket": prop(mop("mop-and-red-bucket", 0xDBB68E, 0x9E180C, 0.0, 0xA08468, 0xE0CE88, 0xEFEFEF), "04F39", "water in the bucket"),
    "hand-dryer": prop(dryer, "11F58", "the object itself, a guess from a small sprite", "air outlet"),
    "mirror-cabinet": prop(cabinet("mirror-cabinet", 0x456DCF, 0x6A93A8), "07F81", "the object itself, a guess from a small sprite"),
    "mirror-cabinet-pale": prop(cabinet("mirror-cabinet-pale", 0x758ECF, 0x8A9AA2), "25F28", "the object itself, a guess from a small sprite"),
}
