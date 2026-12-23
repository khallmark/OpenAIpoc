"""The four big signs over the shops: Fountain mall (12F26-29), Gun shop
(12F30-33), Electrical (12F34-37) and Glad Rags (12F38-41). The backs are
guesses: plain, with the frame carried round."""

from shop_parts import *

USES = ["shop_parts.py"]

# Strokes on a grid 2 wide and 4 high. Lower case stands 2.7 high.
GLYPHS = {
    "A": [[(0, 0), (0, 3), (1, 4), (2, 3), (2, 0)], [(0.3, 1.6), (1.7, 1.6)]],
    "D": [[(0, 0), (0, 4), (1.2, 4), (2, 3.2), (2, 0.8), (1.2, 0), (0, 0)]],
    "E": [[(2, 4), (0, 4), (0, 0), (2, 0)], [(0.3, 2), (1.6, 2)]],
    "F": [[(2, 4), (0, 4), (0, 0)], [(0.3, 2), (1.6, 2)]],
    "G": [[(2, 3.3), (1.4, 4), (0.5, 4), (0, 3.3), (0, 0.7), (0.5, 0), (2, 0), (2, 1.9), (1.1, 1.9)]],
    "I": [[(0, 0), (0, 4)]],
    "L": [[(0, 4), (0, 0), (1.9, 0)]],
    "M": [[(0, 0), (0, 4), (1, 2), (2, 4), (2, 0)]],
    "N": [[(0, 0), (0, 4), (2, 0), (2, 4)]],
    "O": [[(0.5, 0), (0, 0.7), (0, 3.3), (0.5, 4), (1.5, 4), (2, 3.3), (2, 0.7), (1.5, 0), (0.5, 0)]],
    "R": [[(0, 0), (0, 4), (2, 4), (2, 2.1), (0.3, 2.1)], [(1, 1.8), (2, 0)]],
    "S": [[(2, 4), (0, 4), (0, 2.1), (2, 2.1), (2, 0), (0, 0)]],
    "T": [[(0, 4), (2, 4)], [(1, 3.7), (1, 0)]],
    "U": [[(0, 4), (0, 0.6), (0.6, 0), (1.4, 0), (2, 0.6), (2, 4)]],
    "a": [[(0.1, 2.7), (2, 2.7), (2, 0), (0, 0), (0, 1.5), (1.7, 1.5)]],
    "c": [[(2, 2.7), (0, 2.7), (0, 0), (2, 0)]],
    "e": [[(0.3, 1.4), (2, 1.4), (2, 2.7), (0, 2.7), (0, 0), (2, 0)]],
    "i": [[(0, 0), (0, 2.7)], [(0, 3.5), (0, 4)]],
    "l": [[(0, 0), (0, 4)]],
    "r": [[(0, 0), (0, 2.7), (1.6, 2.7)]],
    "t": [[(0.7, 3.8), (0.7, 0), (1.7, 0)], [(0, 2.7), (1.6, 2.7)]],
}
WIDE = {"I": 0, "i": 0, "l": 0, "r": 1.6, "t": 1.7}


def lettering(text, width, height, t, gap=1.1):
    """Yield (middle, half width, strokes) for each letter of a line of text;
    the strokes run from -half to half and stand on 0."""
    reach = sum(1.6 if c == " " else WIDE.get(c, 2) + gap for c in text) - gap
    scale, up, u = (width - t) / reach, (height - t) / 4, t / 2
    for c in text:
        wide = WIDE.get(c, 2)
        if c == " ":
            u += 1.6 * scale
            continue
        yield u + wide * scale / 2, [[((x - wide / 2) * scale, t / 2 + y * up) for x, y in path] for path in GLYPHS[c]]
        u += (wide + gap) * scale


def write(m, text, at, slope=0.0, width=30, height=6, t=1, gap=1.1, lo=0.0, hi=1.0, face=None, side=None, back=False):
    for middle, paths in lettering(text, width, height, t, gap):
        for path in paths:
            stroke(m, [(at[0] + middle + x, at[1] + y + slope * (middle + x)) for x, y in path], t, lo, hi, face, side, back)


def tall(points):
    """Points whose heights are map steps, as true lengths."""
    return [(u, z * T) for u, z in points]


def fountain(m):
    """A neon V behind a name board, with a fountain in it. The board's letters
    are too small to read; the first is an F."""
    neon, brass, blue, sky = ink(96, "glaze"), ink(117, "gold"), ink(199, "lacquer"), ink(98)
    jet, drop = ink(161, "gold"), ink(216, "lacquer")
    with stood(m, -24, -12), framed(m, wall((1, 0), (0, 1))):
        plate(m, tall([(9.5, 36), (25, 7.5), (27, 7.5), (42.5, 36)]), 8.6, 10.8, sky)
        stroke(m, tall([(9.4, 34.6), (26, 5.2), (42.6, 34.6)]), 2.7, 8.2, 12.2, neon, brass, True)
        stroke(m, tall([(12.2, 35), (26, 10.8), (39.8, 35)]), 0.8, 10.8, 11.5, blue)
        for e, z, Z, mat in ((0, 35.4, 36.6, blue), (1, 36.6, 38.2, sky), (0.3, 38.2, 39.7, blue)):
            plate(m, tall([(8.6 + e, z), (43.4 - e, z), (43.4 - e, Z), (8.6 + e, Z)]), 7.6 + e, 12.6 - e, mat)
        # The jet and its falling arcs.
        stroke(m, tall([(26, 22), (26, 34)]), 1.3, 10.8, 11.8, jet, drop)
        for s in (-1, 1):
            stroke(m, tall([(26 + s * 0.8, 33.4), (26 + s * 3.6, 33), (26 + s * 6, 30.6), (26 + s * 6.9, 27.2), (26 + s * 6.2, 24.6)]), 1, 10.8, 11.6, jet, drop)
            stroke(m, tall([(26 + s * 0.8, 30.6), (26 + s * 2.2, 30.2), (26 + s * 3.2, 28.2), (26 + s * 3.4, 25.6)]), 0.8, 10.8, 11.6, jet, drop)
        board = [(6.4, 15.7), (43.6, 15.7), (47, 21.5), (3, 21.5)]
        plate(m, tall(board), 7.4, 13, brass)
        inner = tall([(7.3, 16.2), (42.7, 16.2), (45.7, 21), (4.3, 21)])
        m.f([m.v((u, v, 13.1)) for u, v in inner], ink(105, "lacquer"), False)
        stroke(m, [*inner, inner[0]], 0.8, 13, 13.8, neon, brass)
        write(m, "FOUNTAINS", (8.4, 16.9 * T), width=33.2, height=5.4, t=0.85, lo=13.1, hi=13.7, face=ink(110), side=blue)


def gun(m):
    """A dished disc behind two lines of steel letters."""
    rim, red, disc, back = ink(173), ink(216, "lacquer"), ink(207, "lacquer"), ink(66)
    steel, bronze = ink(24, "lacquer"), ink(117, "wood")
    with stood(m, -12, -24), framed(m, wall((0, -1), (1, 0), (0, 48, 0))):
        with framed(m, Matrix.Translation((24, 20.3 * T, 0))):
            turned(m, [(0, 6.4), (19.6, 6.4), (21.6, 7), (22.2, 8.4), (21.8, 10), (20.4, 10.8), (19.4, 10.4), (18.4, 9.7), (17.6, 9.5), (0, 9.5)],
                   lambda i: back if i == 0 else rim if i < 5 else red if i < 7 else disc, 36)
        stroke(m, tall([(8.5, 31.4), (15, 33), (24, 33.6), (33, 33), (39.5, 31.4)]), 1, 9.5, 10.3, ink(199, "lacquer"))
        for text, z in (("GUNS GUNS", 23.2), ("MORE GUNS", 10.4)):
            # Struts hold each line clear of the disc.
            for u in (12, 24, 36):
                plate(m, tall([(u - 0.6, z + 1.4), (u + 0.6, z + 1.4), (u + 0.6, z + 3.4), (u - 0.6, z + 3.4)]), 9.4, 12.8, back, back=False)
            write(m, text, (0.6, z * T), 0.055, 46.8, 10.4, 1.5, 0.9, 12.6, 14.8, steel, bronze, True)


def electrical(m):
    """A slab with a drum through it. The drum's dial holds radio valves over a
    red glow."""
    steel, pink, blue, bronze, dark = ink(102, "steel"), ink(186, "lacquer"), ink(199, "lacquer"), ink(117, "wood"), ink(66)
    valve, bulb = ink(171, "steel"), ink(110)
    with stood(m, -24, -12):
        with framed(m, wall((1, 0), (0, 1))):
            slab = tall([(7, 1.4), (42, 1.4), (42, 36.6), (7, 36.6)])
            inner = tall([(7.6, 1.9), (41.4, 1.9), (41.4, 36.1), (7.6, 36.1)])
            skin(m, [[(u, v, d) for u, v in o] for o, d in ((inner, 7.6), (slab, 7.6), (slab, 13.4), (inner, 13.4))], blue, smooth=False, caps=(False, False))
            m.f([m.v((u, v, 13.4)) for u, v in inner], pink, False)
            m.f([m.v((u, v, 7.6)) for u, v in inner[::-1]], pink, False)
            with framed(m, Matrix.Translation((31, 25.6 * T, 0))):
                turned(m, [(0, 4.4), (13.6, 4.4), (14.6, 5.4), (14.6, 16.4), (15.4, 16.8), (15.4, 18.2), (14.2, 18.6), (13.6, 17.6), (13.6, 16.6), (0, 16.6)],
                       lambda i: dark if i in (0, 8) else ink(216, "lacquer") if i == 1 else bronze if i == 2 else blue, 32)
                # The glow is a low segment of the dial.
                m.f([m.v((13.5 * cos(a), 13.5 * sin(a), 16.75)) for a in [math.radians(207 + i * 14) for i in range(10)]], ink(216, "glaze"), False)
            write(m, "Electrical", (8.8, 3.4 * T), 0.24, 32.4, 12.4, 1.25, 1.2, 13.5, 15.1, ink(96), ink(140, "lacquer"))
        # A rounded pillar on one side and a sloping hood along the top.
        pillar = [(1, 8), (3, 7), (8, 7.4), (8, 13.6), (6, 14.4), (2.4, 14), (1, 12)]
        skin(m, [[(x, y, z) for x, y in pillar] for z in (1.2, 37)], steel, smooth=False)
        skin(m, [oblong(1 + e, 7 + e, 42.6 - e, 14.2 - e, 36.9 + z) for e, z in ((0, 0), (-0.7, 0.7), (-0.7, 1.5), (2, 2.7))], steel, smooth=False)
        cx, cz = 31, 25.6
        for x, z, Z, r in ((-10.6, -3.4, 2.4, 1.2), (-7.2, -4.6, 5.4, 1.5), (-3.4, -5.4, 3, 1.3), (0, -5.6, 6.6, 1.5), (3.6, -5.4, 2.6, 1.2)):
            turned(m, [(0, cz + z), (r, cz + z), (r, cz + Z - 0.7), (r * 0.6, cz + Z), (0, cz + Z + 0.2)], valve, 8, at=(cx + x, 17.4))
        with stood(m, cx + 7.2, 17.4):
            turned(m, [(0, cz - 4.8), (1, cz - 4.8), (1, cz - 0.6), (1.5, cz + 0.4), (2.9, cz + 2.4), (3.1, cz + 3.8), (2.3, cz + 5.4), (0, cz + 6.1)], lambda i: valve if i < 3 else bulb, 10)


def bow(y):
    """How far the shelf of the Glad Rags sign reaches out along its length."""
    return 3 + 17.5 * sin(pi * min(1, max(0, (y - 1) / 73))) ** 0.8


def glad_rags(m):
    """Letters that grow along the edge of a curved shelf, and a dummy's head
    in a tilted hat."""
    blue, pink, neon, bronze = ink(199, "lacquer"), ink(186, "lacquer"), ink(96), ink(117, "wood")
    head, hair, hat = ink(103, "lacquer"), ink(88, "stone"), ink(98, "cloth")
    with stood(m, -12, -48):
        rim = [(bow(1 + i * 73 / 18), 1 + i * 73 / 18) for i in range(19)]
        ring = lambda e, z: [*((max(0.4, x - e), 37.5 + (y - 37.5) * (1 - e / 37), z) for x, y in rim), (0.4, 73.5 - e, z), (0.4, 1.5 + e, z)]
        skin(m, [ring(1.4, 0.3), ring(0, 0.9), ring(0, 2.7), ring(0.7, 3.2)], blue, smooth=False, caps=(True, False))
        m.f([m.v(p) for p in ring(0.7, 3.2)], pink, False)
        # Letters sit at even steps along the curve.
        path = [69.5 - i * 0.25 for i in range(267)]
        run = [0]
        for a, b in zip(path, path[1:]):
            run.append(run[-1] + math.hypot(a - b, bow(a) - bow(b)))
        for middle, paths in lettering("GLAD RAGS", run[-1], 14, 1.5, 1.3):
            y = path[next(i for i, r in enumerate(run) if r >= middle)]
            a, size = math.atan2(bow(y + 1) - bow(y - 1), 2), 1 + 0.42 * middle / run[-1]
            with framed(m, wall((-sin(a), -cos(a)), (cos(a), -sin(a)), (bow(y) - 3.4, y, 3.2))):
                for p in paths:
                    stroke(m, [(u, 0.75 + (v - 0.75) * size) for u, v in p], 1.5, 0, 1.7, neon, bronze, True)
        turned(m, [(2.6, 3.2), (2.3, 4), (1.8, 5.4), (1.7, 10.6)], blue, 12, at=(7.2, 38))
        with stood(m, 7.7, 38, 13.5):
            # Faces the street, chin down, with goggles.
            m.ball((0, 0, 0), (5.2, 5.8, 3.9), head, sides=16, rings=10)
            m.ball((3.7, -0.1, -0.9), (2, 0.8, 0.8), head, sides=8, rings=5)
            m.ball((1.6, 0, -2.4), (3.1, 3.2, 1.7), head, sides=12, rings=6)
            for s in (-1, 1):
                m.ball((4.35, s * 2.3, 0.7), (1.0, 1.85, 1.15), ink(207, "glaze"), sides=10, rings=6)
                m.ball((-0.4, s * 5.3, -0.8), (1.7, 0.9, 1.5), hair, sides=8, rings=5)
            m.ball((-2.6, 0, -1.2), (3.4, 4.7, 2.7), hair, sides=12, rings=6)
            tilt = Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0.06, -0.12, 1, 2.3), (0, 0, 0, 1)))
            with framed(m, tilt), framed(m, Matrix.Diagonal((0.86, 1, 1, 1))):
                turned(m, [(0, 0.05), (7, 0), (8.6, 0.1), (8.7, 0.4), (7, 0.65), (5, 1), (4.6, 2), (4, 3), (2.6, 3.6), (0, 3.7)], lambda i: ink(105, "cloth") if i == 5 else hat, 20)


def sign(build, name, covers, size, floors, *inferred):
    def make():
        m = begin(name, size=size)
        build(m)
        finished(m, floors=floors)

    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": ["back", *inferred]}


MODELS = {name: sign(build, name, covers, size, floors, *inferred) for name, build, covers, size, floors, *inferred in (
    ("fountain-mall-sign", fountain, ["12F28", "12F29", "12F27", "12F26"], (48, 24), 2, "the name after its first letter"),
    ("gun-shop-sign", gun, ["12F33", "12F32", "12F31", "12F30"], (24, 48), 2),
    ("electrical-shop-sign", electrical, ["12F36", "12F37", "12F34", "12F35"], (48, 24), 2),
    ("glad-rags-sign", glad_rags, ["12F41", "12F40", "12F39", "12F38"], (24, 96), 1),
)}
