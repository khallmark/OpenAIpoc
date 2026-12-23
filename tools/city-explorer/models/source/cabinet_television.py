"""Televisions in wooden cabinets with a glazed horse's head on top."""

from small_room_parts import *


def picture(n, c, r):
    """Blue glass, teal low on the right, with the slanting reflection and the
    bright upper edge of the sprites."""
    x, _, z = split(n)[:3]
    c = n.mix(n.ramp(n.math("SUBTRACT", x, n.math("MULTIPLY", z, 0.9)), -7.0, 1.0), c, rgb(0x1F6272))
    slant = n.math("ADD", x, n.math("MULTIPLY", n.math("SUBTRACT", z, 9.0), 0.75))

    def band(at, half):
        return n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", slant, at)), half * 0.75, half))
    c = n.mix(n.math("MULTIPLY", band(-3.6, 1.7), 0.8), c, rgb(0x7E98DC))
    c = n.mix(n.math("MULTIPLY", band(-0.6, 0.45), 0.65), c, rgb(0x7E98DC))
    return n.mix(n.math("MULTIPLY", n.ramp(z, 12.4, 14.4), 0.7), c, rgb(0xE2ECF6)), r, None


def knight(m, blue, mane, eye):
    """The glazed horse's head; its nose points along -X."""
    m.lathe([(0, 3.1), (0.35, 3.25), (0.75, 3.05), (1.2, 2.3), (1.8, 1.95), (2.2, 2.1)], blue, axis="z", sides=16)
    neck = [(0.3, 1.7, 1.75, 2.05), (0.6, 3.2, 1.45, 1.8), (1.0, 5.0, 1.3, 1.75), (1.05, 6.8, 1.25, 1.75), (0.6, 8.3, 1.15, 1.5), (-0.1, 9.3, 0.8, 0.9)]
    head = [(1.3, 8.7, 0.7, 0.8), (0.5, 8.45, 1.15, 1.45), (-0.8, 7.95, 1.2, 1.5), (-2.0, 7.25, 0.95, 1.15), (-3.0, 6.6, 0.8, 0.88), (-3.7, 6.15, 0.8, 0.85), (-4.15, 5.85, 0.5, 0.5)]
    for part in (neck, head):
        loft(m, blue, oval(part, 12))
    crest = [(-0.7, 9.6, 0.3, 0.3), (0.2, 10.15, 0.5, 0.75), (1.5, 9.75, 0.55, 0.95), (2.6, 8.4, 0.6, 1.1), (3.05, 6.7, 0.6, 1.1), (2.95, 5.0, 0.55, 1.0), (2.45, 3.4, 0.45, 0.8), (1.95, 2.3, 0.25, 0.35)]
    loft(m, mane, oval(crest, 8))
    for s in (-1, 1):
        ear = [[(x * k + 0.15, s * 0.72 + y * k, h) for x, y in ((-0.42, -0.3), (0.42, -0.3), (0.42, 0.3), (-0.42, 0.3))] for h, k in ((9.0, 1.0), (10.0, 0.85), (11.0, 0.12))]
        loft(m, blue, ear, smooth=False)
        m.ball((-1.15, s * 1.08, 8.35), (0.34, 0.2, 0.3), eye, sides=8, rings=5)


def television(name, light, light_dark, dark, dark_dark):
    def build():
        look = Look(name)
        across = lacquer(look, "case.paint", light, custom=grain(light_dark, 0))
        end = lacquer(look, "side.paint", dark, custom=grain(dark_dark, 2))
        silver = look.new("bezel.trim", 0xB9BCC2, 0.3, 0.7, bevel=0.1)
        glass = look.new("screen.visor", 0x4C69AE, 0.1, 0.0, custom=picture, bevel=0)
        blue = look.new("horse.paint", 0x466CB8, 0.16, 0.0, vary=(0x3357A6, 0.5, 0.6), bevel=0.1)
        mane = look.new("mane.paint", 0x5E2A34, 0.3, 0.0, bevel=0.1)
        eye = look.new("eye.dark", 0x0C0D14, 0.12, 0.0, bevel=0)

        m = Mesh("television")
        for x in (-8.6, 8.6):
            for y in (-3.6, 3.6):
                m.lathe([(0, 0.5), (0.25, 0.62), (2.1, 0.95)], end, axis="z", at=(x, y, 0), sides=8)
        # Top and base boards run past the ends; the ends keep a light front edge.
        m.box((-9.95, -4.95, 15.1), (9.95, 4.9, 16.5), across, 0.3)
        m.box((-9.95, -4.95, 2.0), (9.95, 4.9, 3.2), across, 0.25)
        for s in (-1, 1):
            m.box((s * 9.35 - 0.4, -3.9, 3.1), (s * 9.35 + 0.4, 4.75, 15.2), end, 0.1)
            m.box((s * 9.35 - 0.45, -4.8, 3.1), (s * 9.35 + 0.45, -3.8, 15.2), across, 0.15)
        m.box((-9.0, 4.0, 3.1), (9.0, 4.6, 15.2), end, 0.1)
        # The set itself: a silver bezel round a bulging tube.
        with moved(m, (0, -4.05, 9.15), (90, "X")):
            corner = lambda w, h, r: [(sx * (w - r) + r * cos(a), sy * (h - r) + r * sin(a)) for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [(q + i / 3) * pi / 2 for i in range(4)]]
            surround(m, silver, corner(8.95, 6.0, 0.7), corner(8.2, 5.25, 1.3), 0.6, 0.15)
            edge = corner(8.35, 5.4, 1.4)
            rings = [[(x * k, y * k, 0.12 + 0.75 * (1 - k * k)) for x, y in edge] for k in (1, 0.8, 0.5)]
            loft(m, glass, [[(x, y, -0.3) for x, y in edge], *rings], caps=(True, True))
        with moved(m, (-1.0, 0.2, 16.45), (45, "Z")):
            knight(m, blue, mane, eye)
        finish(m)
    return build

HIDDEN = ("back", "left end", "horse's head: the sprite is 12 pixels wide", "underside")
MODELS = {
    "cabinet-television": entry(television("cabinet-television", 0xD9B48C, 0xB98F66, 0x62483A, 0x4C362A), ["14F61"], *HIDDEN),
    "cabinet-television-dark": entry(television("cabinet-television-dark", 0xD2AA5E, 0xAE8440, 0x2C2219, 0x1A130D), ["15F114"], *HIDDEN),
}
