"""Two upright arcade cabinets: the one with a painted front, and the wide deck
with two screens. The sizes and colours follow the cabinets that
ground/props/machines.js draws for Vanilla."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]


def side(line):
    """A side profile measured on the map: +y is the front there."""
    return [(-y, z * H) for y, z in line]


def panel(m, a, b):
    """The drawing plane on a strip of the profile, and half its height."""
    xf, n = slope(a, b)
    return moved(m, xf), n


def shell(m, line, w, tint):
    """The skin between the two sides, one colour for each strip."""
    for i, k in enumerate(tint):
        (a, b), (c, d) = line[i], line[(i + 1) % len(line)]
        m.f([m.v(p) for p in ((-w, a, b), (w, a, b), (w, c, d), (-w, c, d))], k, False)


def flanks(m, outline, x0, x1, body, edge):
    for s in (-1, 1):
        m.prism(outline, *sorted((s * x0, s * x1)), body, axis="x", bevel=0)
        # Rubber moulding up the front, over the top and down to the back.
        m.tube([(s * (x0 + x1) / 2, y, z) for y, z in outline[1:-1]], 0.56, edge, sides=5)


def outside(m, s, x):
    """Plane on a side seen from outside: x runs right and y up. The front is at -s."""
    return moved(m, Matrix(((0, 0, s, s * x), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


def stick(m, x, dark, red):
    m.lathe([(0.12, 1.15), (0.28, 0.95), (0.3, 0.26), (1.45, 0.22)], dark, axis="z", at=(x, -0.1, 0), sides=8, caps=False)
    m.ball((x, -0.1, 1.95), 0.72, red, sides=8, rings=6)


def button(m, x, y, r, mat):
    m.lathe([(0.12, r * 1.1), (0.45, r * 1.05), (0.68, r * 0.6)], mat, axis="z", at=(x, y, 0), sides=8)


def rear(m, y, w, top, gray, dark, steel):
    """Service door and air slots on the back."""
    with moved(m, turn(180, at=(0, y, 0)) @ Matrix.Rotation(pi / 2, 4, "X")):
        slab(m, (-w, 1.5, 0), (w, top, 0.25), gray)
        for i in range(5):
            quad(m, -0.6 * w, top - 3.6 + 0.6 * i, 0.6 * w, top - 3.28 + 0.6 * i, dark, 0.3)
        slab(m, (w - 1.2, top / 2, 0.25), (w - 0.6, top / 2 + 1.2, 0.5), steel)


def shared(name):
    mat = surface(name)
    return mat, dict(
        dark=mat("dark", "dark", 0x26211F, 0.6, bevel=0.05), gray=mat("door", "plate", 0x515555, 0.5, 0.3, bevel=0.06),
        steel=mat("steel", "trim", 0xB6B6B6, 0.3, 0.75, bevel=0.06), red=mat("red", "paint", 0xCB1C0C, 0.3))


UPRIGHT = side([(-7.4, 0.3), (7, 0.3), (7, 7.7), (8, 8.2), (8, 9), (4.3, 10.4), (3.1, 15), (4.9, 15.5), (4.9, 17.2), (4.2, 17.6), (-6.6, 17.6), (-7.4, 17)])
UPRIGHT_IN = side([(-7, 0.6), (6.5, 0.6), (6.5, 7.8), (7.6, 8.3), (7.6, 8.9), (4, 10.2), (2.8, 14.9), (4.6, 15.5), (4.6, 17.1), (4, 17.3), (-6.5, 17.3), (-7, 17)])


def upright():
    name = "upright-arcade-cabinet"
    mat, c = shared(name)
    dark, gray, steel, red = c["dark"], c["gray"], c["steel"], c["red"]
    body = mat("side", "paint", 0xA6A6A6, 0.38, bevel=0.1)
    edge = mat("edge", "grip", 0xB6B6B6, 0.4, bevel=0)
    teal = mat("hood", "paint", 0x2C828E, 0.4, bevel=0)
    pale = mat("louver", "plate", 0x969696, 0.45, 0.2, bevel=0.05)
    gold = mat("gold", "paint", 0xCBAA2C, 0.4, bevel=0)
    brown = mat("brown", "paint", 0x61513C, 0.5, bevel=0)
    coat = mat("figure", "paint", 0x866138, 0.45, bevel=0)
    pink = mat("pink", "paint", 0xC33892, 0.35, bevel=0)
    yellow = mat("yellow", "paint", 0xE7CF5D, 0.35)
    white = mat("white", "paint", 0xEFEFEF, 0.35)
    glow = {k: mat(f"screen-{n}", "glow", v, glow=g) for k, n, v, g in (
        ("s", "sky", 0x3CC7FF, 1.0), ("w", "cloud", 0xC3DBEB, 1.0), ("t", "sea", 0x65C3AA, 0.9), ("g", "wave", 0x38AA9A, 0.9), ("p", "roof", 0xA2008A, 1.0),
        ("m", "sand", 0xAA9A86, 0.8), ("b", "earth", 0xBE8651, 0.8))}
    sign = {k: mat(f"blink-{n}", "glow", v, glow=1.2) for k, n, v in (("r", "red", 0xE02412), ("y", "amber", 0xE7CF5D), ("o", "orange", 0xEF7D34))}
    m = Mesh(name)
    flanks(m, UPRIGHT, 7.2, 8.1, body, edge)
    shell(m, UPRIGHT_IN, 7.3, [dark, dark, edge, edge, dark, gray, dark, dark, teal, teal, teal, gray])
    slab(m, (-7.6, -6.4, 0), (7.6, 7, 0.98), dark)
    at, n = panel(m, UPRIGHT_IN[1], UPRIGHT_IN[2])
    with at:
        picture(m, 6, n - 0.8, ["gkggkg", "kgkkgk", "ggkkgg"], {"g": gold, "k": brown}, 0.06)
        for x in (-2.9, 2.9):
            disc(m, (x, 0.4), 2.1, coat, 12, 0.1, 2.2)
            disc(m, (x, 1.7), 1.2, pink, 10, 0.14, 1.2)
        rim(m, 7, n - 0.1, 0.9, 0.35, steel)
        # Coin door with two slots.
        slab(m, (-2.3, -5.0, 0), (2.3, -1.2, 0.35), gray)
        for x in (-1, 1):
            slab(m, (x - 0.55, -3.2, 0.35), (x + 0.55, -2.0, 0.6), red)
            slab(m, (x - 0.5, -4.4, 0.35), (x + 0.5, -3.7, 0.5), dark)
    at, n = panel(m, UPRIGHT_IN[4], UPRIGHT_IN[5])
    with at:
        slab(m, (-7, 0.15 - n, 0), (7, n - 0.2, 0.12), dark)
        stick(m, -4.9, dark, pink)
        for i in range(8):
            button(m, -1.9 + 2.2 * (i // 2), -0.75 if i % 2 == 0 else 0.75, 0.6, (yellow, white)[i // 2 % 2])
    at, n = panel(m, UPRIGHT_IN[5], UPRIGHT_IN[6])
    with at:
        quad(m, -6.4, 0.4 - n, 6.4, n - 0.3, dark, 0.1)
        rim(m, 6.6, n - 0.2, 0.9, 0.7, red)
        picture(m, 5.6, n - 1.15, ["ssswss", "stssgs", "pptsgg", "pmttmg", "mmbmmb"], glow, 0.26)
    at, n = panel(m, UPRIGHT_IN[7], UPRIGHT_IN[8])
    with at:
        picture(m, 7, n - 0.15, ["rrrrrrr", "ryoyoyr"], sign, 0.06)
    for s in (-1, 1):
        f = -s
        # A dark kick panel, and speaker slots under the top.
        with outside(m, s, 8.1):
            a, b = sorted((-6.4 * f, 5.8 * f))
            slab(m, (a, 1.4, 0), (b, 11.4, 0.2), dark)
            a, b = sorted((-5.4 * f, 1.4 * f))
            slab(m, (a, 20.6, 0), (b, 25.8, 0.2), pale)
            for i in range(5):
                quad(m, a + 0.6, 21.2 + 0.9 * i, b - 0.6, 21.65 + 0.9 * i, dark, 0.26)
    rear(m, 7.0, 6.2, 25, gray, dark, steel)
    finish(m)


DECK = side([(-6.2, 0.3), (5.4, 0.3), (5.4, 8.3), (6.2, 8.7), (6.2, 9.3), (2.4, 10.7), (1.2, 15), (6, 15.7), (6.5, 16.1), (6.5, 17), (5.8, 17.6), (-5.6, 17.6), (-6.2, 17.2)])
DECK_IN = side([(-5.9, 0.5), (5, 0.5), (5, 8.4), (5.8, 8.8), (5.8, 9.2), (2.1, 10.6), (0.9, 14.9), (5.8, 15.7), (6.3, 16.1), (6.3, 16.9), (5.7, 17.4), (-5.5, 17.4), (-5.9, 17.1)])


def mesh_cloth(wire):
    """Diamond wire over dark speaker cloth, on a panel that faces the front."""
    def paint(n, c, r):
        p = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
        t = [n.math("PINGPONG", n.math("DIVIDE", n.math(op, p["X"], p["Z"]), 2.0), 0.5) for op in ("ADD", "SUBTRACT")]
        k = n.math("MAXIMUM", *[n.ramp(v, 0.36, 0.44) for v in t])
        return n.mix(k, c, rgb(wire)), r, (k, 0.1)
    return paint


def deck():
    name = "twin-screen-arcade-deck"
    mat, c = shared(name)
    dark, gray, steel, red = c["dark"], c["gray"], c["steel"], c["red"]
    body = mat("side", "paint", 0x82CBFF, 0.35, bevel=0.1)
    edge = mat("edge", "paint", 0x309EFF, 0.4, bevel=0)
    top = mat("top", "paint", 0x3CC7FF, 0.4, bevel=0)
    teal = mat("deck", "paint", 0x516979, 0.45, bevel=0.1)
    cloth = mat("cloth", "suit", 0x201818, 0.8, custom=mesh_cloth(0x7C8086), bevel=0)
    bezel = mat("bezel", "paint", 0xAA9A86, 0.45, bevel=0.05)
    pink = mat("pink", "paint", 0xDF75BA, 0.35, bevel=0.06)
    rose = mat("rose", "paint", 0xC7517D, 0.35, bevel=0.06)
    yellow = mat("yellow", "paint", 0xE7CF5D, 0.35, bevel=0.06)
    orange = mat("orange", "paint", 0xEF7D34, 0.35)
    green = mat("green", "paint", 0x18CF18, 0.4, bevel=0)
    blue = mat("blue", "paint", 0x456DCF, 0.4, bevel=0.06)
    glow = {k: mat(f"screen-{n}", "glow", v, glow=g) for k, n, v, g in (
        ("k", "night", 0x241C1C, 0.6), ("o", "lamp", 0xF3AA55, 1.1), ("p", "rose-light", 0xDF75BA, 1.1), ("r", "fire", 0xE02412, 1.2), ("y", "amber", 0xE7CF5D, 1.2),
        ("t", "teal-light", 0x2C828E, 1.0), ("g", "grass", 0x0C9E38, 1.0), ("d", "forest", 0x18714D, 0.9))}
    sign = mat("blink-sign", "glow", 0xA2EFFF, glow=1.1)
    m = Mesh(name)
    flanks(m, DECK, 10.4, 11.4, body, edge)
    shell(m, DECK_IN, 10.5, [dark, dark, edge, edge, teal, dark, edge, edge, edge, top, top, top, teal])
    slab(m, (-10.7, -4.8, 0), (10.7, 5.8, 0.98), dark)
    at, n = panel(m, DECK_IN[1], DECK_IN[2])
    with at:
        quad(m, -9.4, 0.6 - n, 9.4, n - 0.6, cloth, 0.08)
        rim(m, 10.2, n - 0.05, 1.0, 0.45, steel)
    at, n = panel(m, DECK_IN[4], DECK_IN[5])
    with at:
        slab(m, (-10.3, 0.2 - n, 0), (10.3, n - 0.2, 0.12), teal)
        stick(m, -8.6, dark, red)
        for x, inks in ((-4.9, (rose, pink)), (-0.6, (yellow, gray)), (3.7, (pink, blue))):
            quad(m, x - 1.75, -1.3, x + 1.75, 1.3, dark, 0.18)
            for i in range(6):
                a, b = x + (i % 3 - 1) * 1.1, 0.58 if i > 2 else -0.58
                slab(m, (a - 0.42, b - 0.42, 0.18), (a + 0.42, b + 0.42, 0.55), inks[i % 2])
        for i in range(4):
            button(m, 7 + 2 * (i % 2), 0.85 if i > 1 else -0.85, 0.7, (red, orange)[i % 2])
    at, n = panel(m, DECK_IN[5], DECK_IN[6])
    with at:
        for x, rows, frame in ((-5.1, ["kokrkp", "kpkokr", "kokpko", "krkykr"], gray), (5.1, ["ttgttd", "tgddgt", "gdttdg", "tgtrgd", "dtggtt"], bezel)):
            with moved(m, Matrix.Translation((x, 0, 0))):
                quad(m, -5, 0.3 - n, 5, n - 0.3, dark, 0.1)
                rim(m, 5, n - 0.25, 0.8, 0.6, frame)
                picture(m, 4.3, n - 1, rows, glow, 0.26)
    at, n = panel(m, DECK_IN[8], DECK_IN[9])
    with at:
        quad(m, -10.2, 0.1 - n, 10.2, n - 0.1, sign, 0.06)
    for s in (-1, 1):
        with outside(m, s, 11.4):
            a, b = sorted((3.6 * s, -2.8 * s))
            for i, k in enumerate((red, yellow, green, blue)):
                quad(m, a, 25.6 - 0.75 * i, b, 26.1 - 0.75 * i, k, 0.06)
    rear(m, 5.85, 8.6, 25, gray, dark, steel)
    finish(m)


MODELS = {
    "upright-arcade-cabinet": entry(upright, ["03F162", "03F163", "11F197", "33F4"], "back"),
    "twin-screen-arcade-deck": entry(deck, ["03F168", "03F169"], "back"),
}
