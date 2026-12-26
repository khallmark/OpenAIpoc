"""The tall glowing stalk of the alien chambers. The maps stack it storey on
storey: a root that spreads along the wall, lengths with two collars, and a
length that ends in a lit dome. Every length starts and ends with the same
outline, so a stack has no joints.

The middle of the stalk is the middle of the model. The room lies toward higher
x, and the collars reach along the wall, toward higher y. This is how it stands
at a left wall. The right wall has the mirror image."""

from alien_growth_parts import *

SIDES = 24
PHASE = TAU / SIDES / 2
RADIUS = 4.1
TOP = 19.99
LOW, HIGH = 2.5, 10.6  # the undersides of the two collars
# Base, dark and light tones by tileset. The light goes from the edge of a lit
# strip to its middle.
LOOKS = {
    "amber": dict(collar=(0x5E3420, 0x3C100C, 0x86603E), dish=(0x94683E, 0x64401F, 0xBE9A66), rib=(0x8A5C34, 0x5C2A1A, 0xB88E58),
                  light=(0xB88C48, 0xECD884, 0xFFF9B8)),
    "green": dict(collar=(0x5E2C52, 0x3C1828, 0x865274), dish=(0x34803E, 0x0E5434, 0x7CA448), rib=(0x168A4C, 0x086040, 0x4CA850),
                  light=(0x62A83C, 0xC8E064, 0xF4F7A0)),
    "olive": dict(collar=(0x50542A, 0x2C3018, 0x7A7646), dish=(0x827E54, 0x54562E, 0xB0A884), rib=(0x7C7C3E, 0x50522A, 0xA8A070),
                  light=(0x98985C, 0xDED8A8, 0xFCF8D2)),
}


def skins(R, look):
    c = LOOKS[look]
    coat = lambda part, slot, rough, **kw: hide(f"{R}.{part}.{slot}", c[part][0], rough, dark=c[part][1], light=c[part][2], **kw)
    return {
        "collar": coat("collar", "hide", 0.42, size=0.4, folds=(0.8, 0.4), depth=0.14),
        "dish": coat("dish", "skin", 0.34, size=0.5, depth=0.08),
        "rib": coat("rib", "hide", 0.38, size=0.4, folds=(1.1, 0.35), depth=0.10),
        "light": [lamp(f"{R}.{n}.glow", h, 0.55, 0.7) for n, h in zip(("edge", "strip", "core"), c["light"])],
    }


def lit(mat, j, dim=0):
    """The skin of side j. A seam runs up each side of the stalk along the wall's
    diagonal, where the sprites are green, and the light grows away from it. dim
    draws the seams together at the ends of a lit length."""
    k = (j - 3) % 12  # The seams are at 135 and 315 degrees.
    k = min(k, 12 - k) - 1 - dim
    return mat["rib"] if k < 1 else mat["light"][min(k, 3) - 1]


ridge = lambda a, i: 1.0 + 0.05 * max(0.0, -sin(2 * a)) ** 6


def shaft(m, mat, rows, dims=(), ends=(False, False)):
    """A lit length. dims says by band how far the ribs close over the light."""
    pick = lambda b, j: mat["light"][2] if j < 0 else lit(mat, j, dims[b] if b < len(dims) else 0)
    m.growth(rows, SIDES, pick, lobes=ridge, ends=ends, phase=PHASE)


def collar(m, mat, z, size=1.0, reach=0.44, lip="collar", slope=0.7, foot=False):
    """A thick lip with a dish in it, that reaches further along the wall. slope
    is how far the dish climbs the stalk. With a foot it flares up from the very
    bottom, where it meets the length below or stands on the floor."""
    rows = [(z - 1.3, 3.9, 0), (z - 0.2, 5.2, 0.6), (z + 0.5, 6.2, 1), (z + 1.2, 6.6, 1), (z + 1.8, 6.35, 1), (z + 2.0, 5.7, 0.8), (z + 2.0 + slope * 0.35, 4.9, 0.3), (z + 2.0 + slope, 4.0, 0)]
    if foot:
        rows[:2] = [(0, RADIUS, 0), (1.3, 4.5, 0.1), (z - 0.2, 5.4, 0.6)]
    dish = len(rows) - 4
    lobes = lambda a, i: 1 + rows[round(i)][2] * (reach * max(0.0, sin(a)) ** 2 + 0.03 * sin(3 * a + 1) + 0.02 * sin(5 * a))
    m.growth([(h, r * size) for h, r, _ in rows], SIDES, lambda b, j: mat["dish"] if b >= dish else mat[lip], lobes=lobes, ends=(foot, False), phase=PHASE)


def length(R, look, cap=False):
    mat = skins(R, look)
    m = Growth(R)
    shaft(m, mat, [(LOW + 0.5, 3.9), (LOW + 3.2, 4.15), (LOW + 5.4, 4.2), (HIGH - 1.7, 4.1), (HIGH - 0.8, 4.0), (HIGH + 0.5, 3.8)], (0, 0, 0, 1, 2))
    if cap:
        shaft(m, mat, [(HIGH + 0.5, 4.3), (12.8, 4.45), (13.7, 4.1), (14.5, 3.1), (15.0, 1.8), (15.2, 0.2)], (0, -3, -4, -4, -4), ends=(False, True))
    else:
        shaft(m, mat, [(HIGH + 0.5, 4.6), (12.6, 4.75), (14.0, 4.45), (16, 4.2), (TOP, RADIUS)], ends=(False, True))
    collar(m, mat, LOW, foot=True)
    collar(m, mat, HIGH, slope=1.2 if cap else 0.7)
    finish(m)


# The mound of the root: height, how far it reaches into the room and along the wall.
MOUND = [(1.7, 9.0, 11.9), (4, 8.5, 11.9), (6.5, 7.0, 11.9), (8.6, 5.5, 11.6), (10.2, 4.7, 9.6), (11.4, 4.0, 5.0)]


def on_mound(z, a, out=0.0):
    _, x, y = next(((z, *(lerp(p, q, (z - lo[0]) / (hi[0] - lo[0])) for p, q in zip(lo[1:], hi[1:]))) for lo, hi in zip(MOUND, MOUND[1:]) if z <= hi[0]), MOUND[-1])
    c, s = cos(a), sin(a)
    k = (abs(c) ** 2.8 + abs(s) ** 2.8) ** (-1 / 2.8)
    return 12 + (x + out if c > 0 else 3.2) * c * k, 12 + (y + out) * s * k, z


def root(R, pale):
    """A length of stalk that bends out through a mound of fibres."""
    mat = skins(R, "green")
    bark = hide(f"{R}.bark.hide", 0x84507C if pale else 0x683658, 0.5, dark=0x54284A if pale else 0x401C34, light=0xB088AC if pale else 0x8E5480, size=0.5, folds=(1.4, 0.4), depth=0.16)
    fibre = hide(f"{R}.fibre.vein", 0xC4C0CC if pale else 0x83588A, 0.42, dark=0x86649A if pale else 0x5C3056, light=0xF6F6F8 if pale else 0xB4A4C0, size=0.55, folds=(0.9, 0.3), depth=0.10)
    mat["pale"] = hide(f"{R}.lip.hide", 0x8E749C, 0.4, dark=0x54304A, light=0xBCB4C4, size=0.4, depth=0.1)
    m = Growth(R)
    rnd = random.Random(7)
    n = 40
    m.skin([[on_mound(z, -(j + 0.5) * TAU / n, 0.25 * sin(j * 2.6)) for j in range(n)] for z, *_ in MOUND], bark, ends=(True, True))
    # Fibres run down the mound from the stalk. Every third one is dark.
    count = 38
    for i in range(count):
        a = (i + 0.5 + (rnd.random() - 0.5) * 0.5) * TAU / count
        drift, foot, wide = (rnd.random() - 0.5) * 0.2, 1.9 + rnd.random() * 1.2, 0.8 + rnd.random() * 0.5
        points = [on_mound(lerp(11.2, foot, t / 6), a + drift * t / 6 + 0.03 * sin(t * 2 + i), 0.1) for t in range(7)]
        m.rib(points, [(cos(a) * 0.8, sin(a) * 0.8, 0.6)] * 7, [w * wide * (1.35 if pale else 1.0) for w in (0.35, 0.65, 0.85, 0.95, 0.85, 0.6, 0.15)], [0.3, 0.55, 0.75, 0.75, 0.65, 0.45, 0.05], fibre if i % 3 else mat["collar"], sink=0.3)
    # The stalk leaves its lip and bends through the bark toward the room.
    shaft(m, mat, [(10.2, 4.0), (12.6, 4.35), (15.5, 4.25), (TOP, RADIUS)], (1, 0, 0), ends=(False, True))
    collar(m, mat, 9.9, size=0.92, reach=0.6, lip="pale")
    bend = [(14.4, 14.4, 11.0, 3.3), (16.1, 13.6, 8.6, 3.8), (17.7, 11.8, 6.2, 3.4), (18.6, 10.2, 3.9, 3.4), (19.0, 9.0, 1.8, 2.4)]

    def stem(share, out, skin, sides):
        """A layer of the stem, let out of the one below toward the room."""
        path = [(x + 0.98 * (r + 0.3 - share * r + out), y + 0.2 * (r + 0.3 - share * r + out), z, share * r) for x, y, z, r in bend]
        m.limb(path, sides, skin, fine=3, ends=(True, True))
    stem(1.1, 0.0, mat["rib"], 14)
    stem(0.84, 0.3, mat["light"][0], 14)
    stem(0.7, 0.5, mat["light"][1], 12)
    stem(0.48, 0.62, mat["light"][2], 10)
    finish(m)


GUESS = ["the side away from the room", "what the floor and the storey above hide"]


def post(look, cap, tags):
    name = f"alien-glow-post-{'cap-' if cap else ''}{look}"
    return name, (lambda: length(name, look, cap), prop(tags, GUESS))


MODELS = dict([
    post("amber", False, "42L21"), post("green", False, "43L21 43R21"), post("olive", False, "46L21 46R21"),
    post("amber", True, "42L20"), post("green", True, "43L20 43R20"),
])
MODELS["alien-glow-post-root-left"] = lambda: root("alien-glow-post-root-left", False), prop("43L22", GUESS)
MODELS["alien-glow-post-root-right"] = lambda: root("alien-glow-post-root-right", True), prop("43R22", GUESS)
