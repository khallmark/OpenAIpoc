"""Arcade cabinet with a rolled hood. The sizes come from the finished cabinet in
ground/props/enhanced/arcade.js. The People Tubes paint theirs blue all over."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]


def side(line):
    """A side profile measured on the map: +y is the front there."""
    return [(-y, z * H) for y, z in line]


OUTLINE = side([(-7.6, 0.2), (7, 0.2), (7.2, 7.4), (6.4, 8.4), (2.4, 9.9), (1.2, 10.8), (1.2, 13.3), (3.4, 14), (4, 14.6), (4, 16.3), (3.4, 17), (-6.8, 17), (-7.6, 16.3)])
INNER = side([(-7.2, 0.4), (6.2, 0.4), (6.4, 7.3), (5.7, 8.1), (1.7, 9.5), (0.3, 9.9), (-1.6, 14.2), (1.5, 14.4), (3.3, 14.6), (3.3, 15.9), (2.6, 16.5), (-6.8, 16.5), (-7.2, 16.2)])


def cabinet(name, blue=False):
    def build():
        mat = surface(name)
        body = mat("side", "paint", 0x6A86CC, 0.35, bevel=0.1)
        edge = mat("edge", "grip", 0x4D8ADB if blue else 0x8AAEDB, 0.4, bevel=0)
        deck = mat("deck", "paint", 0x59829A, 0.4, bevel=0.1)
        dark = mat("dark", "dark", 0x26211F, 0.6, bevel=0.05)
        roof = mat("roof", "paint", 0x3449CB if blue else 0x866138, 0.5, bevel=0)
        brown = mat("brown", "paint", 0x3449CB if blue else 0x794930, 0.5, bevel=0)
        hood = mat("hood", "paint", 0xC7CBC7, 0.3)
        steel = mat("steel", "trim", 0xB6B6B6, 0.3, 0.75, bevel=0.06)
        gray = mat("door", "plate", 0x515555, 0.5, 0.3, bevel=0.06)
        gold = mat("letter", "paint", 0xC78A20, 0.4, bevel=0)
        yellow = mat("yellow", "paint", 0xE7CF5D, 0.35)
        red = mat("red", "paint", 0xCB1C0C, 0.3)
        green = mat("green", "paint", 0x12A82E, 0.4, bevel=0)
        cyan = mat("cyan", "paint", 0x71DBFF, 0.3)
        glow = {k: mat(f"screen-{n}", "glow", c, glow=g) for k, n, c, g in (("w", "sky", 0x71DBFF, 1.1), ("k", "night", 0x0C1879, 0.8), ("r", "fire", 0xE02412, 1.2),
                                                                 ("y", "amber", 0xE7CF5D, 1.2), ("g", "grass", 0x0C9E38, 1.0))}
        plate = {"o": mat("blink-orange", "glow", 0xEF7D34, glow=1.2), "y": mat("blink-amber", "glow", 0xE7CF5D, glow=1.2)}
        m = Mesh(name)
        m.xf = Matrix.Scale(0.95, 4)
        for s in (-1, 1):
            x0, x1 = sorted((s * 5.9, s * 7.0))
            m.prism(OUTLINE, x0, x1, body, axis="x", bevel=0)
            # Rubber molding up the front, over the top and down to the back.
            m.tube([(s * 6.5, y, z) for y, z in OUTLINE[1:]], 0.62, edge, sides=6)
        tint = [dark, dark, body, edge, deck, dark, dark, dark, edge, edge, roof, roof, gray]
        for i, k in enumerate(tint):
            (a, b), (c, d) = INNER[i], INNER[(i + 1) % len(INNER)]
            m.f([m.v(p) for p in ((-6, a, b), (6, a, b), (6, c, d), (-6, c, d))], k, False)
        slab(m, (-6.3, -6, 0), (6.3, 7.2, 0.8), dark)
        xf, n = slope(INNER[1], INNER[2])
        with moved(m, xf):
            picture(m, 4.5, n - 1, ["bobbob", "bryyrb", "boryob", "brorrb", "rrbbrr"], {"b": deck, "o": gold, "y": yellow, "r": red}, 0.06)
            rim(m, 5.7, n - 0.2, 1.1, 0.4, edge)
            # Coin door with two slots.
            slab(m, (-2.3, -5.1, 0), (2.3, -1.3, 0.35), gray)
            for x in (-1, 1):
                slab(m, (x - 0.55, -3.3, 0.35), (x + 0.55, -2.1, 0.6), red)
                slab(m, (x - 0.5, -4.5, 0.35), (x + 0.5, -3.8, 0.5), dark)
        xf, n = slope(INNER[3], INNER[4])
        with moved(m, xf):
            slab(m, (-5.8, 0.2 - n, 0), (5.8, n - 0.1, 0.14), deck)
            m.lathe([(0.14, 1.2), (0.3, 1.0), (0.32, 0.26), (1.5, 0.22)], dark, axis="z", at=(-3.5, 0, 0), sides=10)
            m.ball((-3.5, 0, 2.0), 0.72, red, sides=10, rings=7)
            for i in range(6):
                m.lathe([(0.14, 0.74), (0.5, 0.7), (0.72, 0.4)], (cyan, red, yellow)[i // 2], axis="z", at=(0.1 + 2 * (i // 2), 1 if i % 2 else -1, 0), sides=10)
        xf, n = slope(INNER[5], INNER[6])
        with moved(m, xf):
            quad(m, -5.8, 0.2 - n, 5.8, n - 0.2, dark, 0.1)
            rim(m, 5.8, n - 0.1, 1.0, 0.8, steel)
            picture(m, 4.8, n - 1, ["kkwkkk", "kwkkrk", "kkkykk", "gkkkkg", "ggkggg"], glow, 0.3)
        # Rolled hood with a lit name plate, between two padded bars.
        arc = [(-2.7 - 1.8 * cos((i / 8 - 0.5) * pi), 25.5 + 2.2 * sin((i / 8 - 0.5) * pi)) for i in range(9)]
        rows = [[m.v((x, y, z)) for x in (-5.9, 5.9)] for y, z in [(-1.2, 23.3), *arc, (-1.2, 27.7)]]
        m.grid(rows, hood)
        with moved(m, slope((-4.53, 24.8), (-4.53, 26.2))[0]):
            picture(m, 5, 0.68, ["oooyooo", "yoyoyoy"], plate, 0.06)
        for y, z in ((-2.5, 27.6), (6.6, 27.4)):
            m.lathe([(-7.35, 0.75), (-7.15, 0.95), (7.15, 0.95), (7.35, 0.75)], edge, axis="x", at=(0, y, z), sides=10)
        with moved(m, Matrix.Translation((0, 2, 16.5 * H))):
            if not blue:
                picture(m, 5.7, 4, ["bnbnnb", "nkbkkn", "nbnnbn"], {"n": brown, "k": dark}, 0.06)
        for s in (-1, 1):
            f = -s
            # Seen from outside: x runs right and y up.
            with moved(m, Matrix(((0, 0, s, s * 7.0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                disc(m, (f * -3.9, 21.4), 2.2, gold, 18, 0.05, 1.12)
                disc(m, (f * -3.9, 21.4), 1.85, yellow, 18, 0.1, 1.12)
                for x in (-4.6, -3.2):
                    quad(m, f * x - 0.25, 21.7, f * x + 0.25, 22.6, dark, 0.15)
                quad(m, f * -3.9 - 0.8, 20.2, f * -3.9 + 0.8, 20.55, red, 0.15)
                for y, widths in ((13.2, (1.5, 1.1, 1.5, 1.3, 1.1)), (10.1, (1.2, 1.6, 1.1, 1.5))):
                    u = -(sum(widths) + 0.45 * (len(widths) - 1)) / 2
                    for w in widths:
                        t = 0.35 if w > 1.2 else 0
                        m.f([m.v((a, b, 0.05)) for a, b in ((u - 0.1, y), (u + w, y + t), (u + w - t, y + 2.3), (u + 0.1, y + 2.3 - t))], gold, False)
                        u += w + 0.45
                disc(m, (f * 2.4, 5), 1.8, green, 16, 0.05, 1.1)
        # Service door and air slots on the back.
        with moved(m, turn(180, at=(0, 7.2, 0)) @ Matrix.Rotation(pi / 2, 4, "X")):
            slab(m, (-5.2, 1.5, 0), (5.2, 24, 0.25), gray)
            for i in range(5):
                quad(m, -3.1, 20.4 + 0.6 * i, 3.1, 20.72 + 0.6 * i, dark, 0.3)
            slab(m, (4.0, 12, 0.25), (4.6, 13.2, 0.5), steel)
        finish(m, 512)
    return build


MODELS = {
    "hooded-arcade-cabinet": entry(cabinet("hooded-arcade-cabinet"), ["05F157", "08F186", "08F187", "10F206", "10F207", "28F166", "28F167"], "back"),
    "blue-arcade-cabinet": entry(cabinet("blue-arcade-cabinet", True), ["35F186", "35F187"], "back"),
}
