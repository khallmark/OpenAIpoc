"""Clumps of thin alien stalks and vines. The same few clumps come back in
every alien building with other colors and other tips. Each stalk stands where
the sprite shows its foot or, for vines that reach the ceiling, its cut end."""

from alien_growth_parts import *

# Stalks that end in the room: u and v of the foot, v of the tip, small.
STANDING = {
    "few": [(10, 49, 20), (18, 49, 10), (26, 49, 20), (37, 50, 18), (24, 58, 37)],
    "low": [(8, 49, 30, 1), (15, 55, 41, 1), (19, 49, 22), (21, 58, 46, 1), (26, 50, 27, 1), (31, 56, 37), (35, 49, 38, 1)],
    "tall": [(11, 49, 24), (14, 55, 43, 1), (19, 47, 19), (24, 50, 10), (19, 58, 34), (31, 57, 41, 1), (37, 50, 17)],
    "dense": [(5, 51, 22), (10, 49, 23), (18, 47, 9), (14, 56, 33, 1), (18, 53, 22), (24, 58, 37), (25, 49, 19), (29, 47, 17), (30, 53, 36, 1), (32, 56, 46, 1), (36, 51, 18), (42, 53, 28)],
    "pins": [(10, 49, 28), (18, 49, 14), (19, 51, 28), (25, 49, 23), (35, 50, 27), (23, 58, 41)],
    "stubs": [(10, 49, 33), (18, 49, 24), (23, 58, 35), (36, 50, 32)],
    "shoots": [(10, 49, 35), (21, 50, 24), (19, 58, 33), (14, 55, 46, 1), (29, 56, 46, 1), (35, 50, 31)],
}
# Vines that pass through the ceiling: u and v of the cut end, the height of
# the tassel for those that hang, and the height where a loose end stops.
HANGING = {
    "loose": [(10, 8), (14, 14), (22, 17), (24, 9), (30, 15), (36, 8), (21, 3)],
    "sparse": [(10, 8), (18, 8), (24, 16), (26, 6), (36, 8)],
    "thick": [(10, 8), (14, 5), (16, 14), (18, 8), (20, 4), (24, 16), (26, 6), (30, 5), (30, 11), (32, 15), (36, 8), (40, 10), (6, 10), (40, 13), (22, 10)],
    71: [(10, 8, 12), (18, 8, 15.5), (26, 8, 14.5), (24, 17, 9.5), (36, 9, 8)],
    72: [(6, 10, 14.5), (10, 8, 7), (16, 16, 9.5), (24, 17, 13), (32, 15, 10), (40, 12, 14), (18, 4, 0, 11), (20, 8, 0, 12), (24, 2, 0, 10), (26, 6, 0, 13), (32, 5, 0, 12), (36, 9, 0, 11)],
    73: [(10, 8, 3.9), (14, 14, 9.5), (22, 17, 3.9), (30, 15, 10.5), (36, 8, 3.9), (18, 4, 0, 9), (26, 3, 0, 8), (26, 9, 0, 10)],
    74: [(10, 8, 3.9), (18, 8, 10), (26, 8, 14.5), (24, 17, 9), (36, 9, 3.9)],
    75: [(6, 10, 5), (16, 16, 10.5), (24, 17, 7.5), (32, 15, 4), (40, 12, 6.5), (36, 9, 12), (20, 8, 7.5), (10, 8, 0, 10), (18, 4, 0, 9), (24, 2, 0, 10), (26, 6, 0, 9), (32, 5, 0, 8)],
}


def skins(R, purple):
    make = {
        "stem": (lambda n: hide(n, 0xA2729C, 0.42, dark=0x57304F, light=0xD0BEDE, size=0.42, folds=(1.15, 0.5), depth=0.16)) if purple else
                (lambda n: hide(n, 0x80844C, 0.44, dark=0x434A2A, light=0xBCBC7C, size=0.42, folds=(1.15, 0.5), depth=0.16)),
        "cut": lambda n: hide(n, 0xE27AAE if purple else 0xD0509A, 0.35, depth=0.05),
        "candle": lambda n: hide(n, 0xCFA684, 0.38, dark=0xA67858, light=0xF0D8BC, folds=(2.6, 0.5), depth=0.10, amount=0.35),
        "leaf": lambda n: hide(n, 0x9CA24C, 0.42, dark=0x646E2C, light=0xC8C878, size=0.6, depth=0.08),
        "tassel": lambda n: hide(n, 0xA6AA50, 0.40, dark=0x666E2C, light=0xDEDC88, size=0.5, depth=0.10),
        "bud": lambda n: hide(n, 0xD84E92, 0.28, dark=0x8E2260, light=0xFFC6E4, size=0.55, depth=0.06),
        "bead": lambda n: hide(n, 0xD0874E, 0.22, dark=0x9A5226, light=0xF2C08A, size=0.3, depth=0.04),
        "bar": lambda n: hide(n, 0xAA74A6, 0.30, dark=0x744070, light=0xDCB4DA, size=0.35, depth=0.04),
        "cup": lambda n: hide(n, 0x18803E if purple else 0x6E6A34, 0.40, depth=0.08),
        "gloss": lambda n: hide(n, 0x8C8A5C, 0.10, dark=0x4A4A22, light=0xF4F2E4, size=0.22, folds=(0.25, 0.3), depth=0.10, amount=0.8),
    }
    slot = {"stem": "hide", "cut": "gill", "candle": "claw", "leaf": "hide", "tassel": "hide", "bud": "skin", "bead": "skin", "bar": "skin", "cup": "hide", "gloss": "skin"}
    done = {}

    def get(kind):
        if kind not in done:
            name = f"{R}.{kind}.{'glow' if kind == 'orb' else slot[kind]}"
            done[kind] = (lamp(name, 0xCCE63C, 0.6) if purple else lamp(name, 0xF4F2E6)) if kind == "orb" else make[kind](name)
        return done[kind]
    return get


def clump(R, form, tip=None, purple=False, orbs=(), extra=None):
    mat = skins(R, purple)
    m = Growth(R)
    rnd = random.Random(R)
    wander = lambda k: (rnd.random() - 0.5) * 2 * k

    def stem(at, low, high, r, step=5.0, cut=False, foot=True):
        top = 19.99 if cut else high
        n = max(2, round((top - low) / step))
        sway = min(1.5, (top - low) * 0.09)
        rows = [(low, r * (1.7 if foot else 0.35), 0, 0)]
        for i in range(1, n + 1):
            end = i == n
            rows.append((lerp(low, top, i / n), r * (1.35 if cut else 0.75) if end else r * (0.78 if i % 2 else 1.32), wander(0.1 if end else sway), wander(0.1 if end else sway)))
        m.growth(rows, 5, lambda b, j: mat("cut") if j < 0 else mat("stem"), at=at, ends=(False, cut), phase=rnd.random() * 2)

    def glow(at, z, r):
        x, y = (clamp(c, r, 24 - r) for c in at)
        m.orb((x, y, z), r, mat("orb"), 10, 7)
        h = r / TALL
        m.growth([(z - 1.12 * h, r * 0.2), (z - 0.75 * h, r * 0.78), (z - 0.25 * h, r * 1.08), (z - 0.2 * h, r * 0.9)], 9, mat("cup"), at=(x, y), ends=(True, False))

    if form in STANDING:
        for u, v, top, *small in STANDING[form]:
            at = tuple(clamp(c, 2.6, 21.4) for c in spot(u, v - 1))
            z = min(19.7, (v - top) / 2)
            s = 0.72 if small else 1.0
            low = z
            if tip == "candle":
                h, turn = 2.6 if small else 5.0, rnd.random() * 2
                low = z - h
                m.growth([(z - h - 0.2, 1.0 * s), (z - 0.55, 1.15 * s), (z, 0.45 * s)], 5, mat("candle"), at=at, ends=(False, True))
                star = lambda a, i: (1 + 0.42 * cos(3 * a + turn)) if 0.5 < i < 1.5 else 1
                m.growth([(low - 1.6, 0.9 * s), (low - 0.9, 3.8 * s), (low + 0.25, 1.1 * s)], 6, mat("leaf"), at=at, lobes=star, ends=(False, False), phase=-turn / 3)
            elif tip == "pin":
                m.growth([(1.6, 1.5), (z - 2.0, 1.45)], 9, mat("bar"), at=at, ends=(False, False))
                m.orb((*at, z - 1.25), 2.1, mat("bead"), 12, 8)
                continue
            elif tip == "bud":
                low = z - 3.8 * s
                m.growth([(low - 0.2, 0.6 * s), (z - 2.6 * s, 1.4 * s), (z - 1.3 * s, 1.1 * s), (z, 0.05)], 7, mat("bud"), at=at, ends=(False, False))
            elif tip == "orb":
                r = 1.9 if small else 3.0
                glow(at, z - r / TALL, r)
                low = z - 1.9 * r / TALL
            else:
                m.growth([(z - 2.2, 0.8), (z - 1.2, 1.2), (z - 0.3, 0.85), (z, 0.1)], 6, mat("stem"), at=at, ends=(False, False))
                low = z - 2.0
            stem(at, 1.6, max(3.0, low), 0.95 if small else 1.3)
    else:
        ends = HANGING[form]
        for e in ends:
            u, v, tassel, stop, *_ = (*e, 0, 0)
            at = tuple(clamp(c, 2.6, 21.4) for c in spot(u, 40 + v))
            low = 9.0 if extra == "bulb" else tassel + 1.4 if tassel else stop or 1.6
            if tip == "pin":
                m.growth([(low, 1.45), (19.2, 1.45), (19.5, 1.9), (19.99, 1.9)], 9, lambda b, j: mat("cut") if j < 0 else mat("bar"), at=at, ends=(False, True))
            else:
                stem(at, low, 20, 1.3, cut=True, foot=low < 2)
            if tassel:
                # A drooping flower with a fringe.
                x, y = (clamp(c, 3, 21) for c in at)
                t = tassel
                m.growth([(t - 0.7, 1.6), (t - 0.4, 2.8), (t + 0.6, 2.4), (t + 1.8, 0.7)], 8, mat("tassel"), at=(x, y), ends=(True, False))
                for i in range(7):
                    a = i * TAU / 7 + rnd.random() * 0.5
                    c = (x + 2.1 * cos(a), y + 2.1 * sin(a))
                    m.growth([(max(2.02, t - 0.8 - lerp(1.4, 3.6, rnd.random())), 0.05), (t - 0.3, 0.75)], 3, mat("tassel"), at=c, ends=(False, False), phase=a)
        for u, v, r in orbs:
            e, z = min(((e, 20 - (v - e[1]) / 2) for e in ends if 3.5 < 20 - (v - e[1]) / 2 < 17.5), key=lambda q: abs(q[0][0] - u))
            at = (clamp(c, 2.6, 21.4) for c in spot(e[0], 40 + e[1]))
            glow([c + (0.5 if c < 12 else 1.0) for c in at], z, r)
    if extra == "stump":
        lobes = lambda a, i: 1 + 0.09 * sin(5 * a + 1) + 0.05 * sin(11 * a)
        m.growth([(1.6, 10.7), (2.4, 10.3), (3.6, 8.2), (6, 6.2), (10, 4.8), (15, 4.1), (19.99, 3.9)], 18, lambda b, j: mat("cut") if j < 0 else mat("leaf") if b < 2 else mat("stem"), at=(13, 13), lobes=lobes, ends=(False, True))
    if extra == "bulb":
        rows = [(1.7, 2.2), (2.5, 4.6), (4.6, 6.8), (7.4, 7.1), (10.2, 5.7), (12.2, 3.6), (13, 0.6)]
        m.growth(rows, 18, mat("gloss"), lobes=lambda a, i: 1 + 0.05 * cos(6 * a), ends=(True, True))
        for i in range(6):
            a = (i + 0.5) * TAU / 6
            m.limb([(12 + r * cos(a), 12 + r * sin(a), z, w) for z, r, w in ((2.6, 4.9, 0.3), (4.6, 7.0, 0.6), (7.4, 7.3, 0.8), (10.2, 6.0, 0.8), (12.4, 5.6, 0.6), (14.6, 6.4, 0.1))], 5, mat("stem"), ends=(False, False))
    finish(m)


GUESS = ["the far side of the clump"]
TABLE = {
    "alien-candles-few": ("41F63 45F63", dict(form="few", tip="candle")),
    "alien-candles-low": ("41F64 42F64 45F64", dict(form="low", tip="candle")),
    "alien-candles-tall": ("41F66 42F66 45F66", dict(form="tall", tip="candle")),
    "alien-candles-dense": ("41F69 42F69", dict(form="dense", tip="candle")),
    "alien-vines-loose": ("41F65 42F65", dict(form="loose")),
    "alien-vines-sparse": ("41F67 42F67", dict(form="sparse")),
    "alien-vines-thick": ("41F68 42F68", dict(form="thick")),
    "alien-purple-vines-loose": ("39F65 46F65", dict(form="loose", purple=True)),
    "alien-purple-vines-sparse": ("46F67", dict(form="sparse", purple=True)),
    "alien-purple-vines-thick": ("46F68", dict(form="thick", purple=True)),
    "alien-tassels-short": ("42F71", dict(form=71)),
    "alien-tassels-crowded": ("41F72 42F72", dict(form=72)),
    "alien-tassels-long": ("41F73 42F73", dict(form=73)),
    "alien-tassels-sparse": ("42F74", dict(form=74)),
    "alien-tassels-dense": ("41F75 42F75", dict(form=75)),
    "alien-bead-pins": ("43F63", dict(form="pins", tip="pin", purple=True)),
    "alien-pin-bars": ("43F67", dict(form="sparse", tip="pin", purple=True)),
    "alien-shoots-few": ("44F63", dict(form="stubs")),
    "alien-shoots-many": ("44F66", dict(form="shoots")),
    "alien-buds-few": ("46F63", dict(form="few", tip="bud", purple=True)),
    "alien-buds-low": ("46F64", dict(form="low", tip="bud", purple=True)),
    "alien-buds-tall": ("46F66", dict(form="tall", tip="bud", purple=True)),
    "alien-buds-dense": ("46F69", dict(form="dense", tip="bud", purple=True)),
    "alien-glow-stalks-low": ("47F64", dict(form="low", tip="orb", purple=True)),
    "alien-glow-stalks-tall": ("47F66", dict(form="tall", tip="orb", purple=True)),
    "alien-glow-stalks-dense": ("47F69", dict(form="dense", tip="orb", purple=True)),
    "alien-lamp-vines-thick": ("44F69", dict(form="thick", orbs=((11, 31, 2.1), (27, 22, 2.1), (24, 42, 1.6)))),
    "alien-lamp-vines-sparse": ("44F70", dict(form="sparse", orbs=((18, 37, 2.1),))),
    "alien-glow-vines-loose": ("47F65", dict(form="loose", purple=True, orbs=((10, 19, 2.2), (14, 38, 2.2), (31, 30, 2.2), (28, 43, 3.3)))),
    "alien-glow-vines-sparse": ("47F67", dict(form="sparse", purple=True, orbs=((18, 30, 3), (26, 18, 1.8), (27, 41, 2)))),
    "alien-glow-vines-thick": ("47F68", dict(form="thick", purple=True, orbs=((7, 20, 1.7), (26, 22, 2.4), (17, 46, 2.6), (24, 43, 1.8), (31, 39, 2.8)))),
    "alien-stump-vines": ("44F72", dict(form="loose", extra="stump")),
    "alien-bulb-vines": ("44F73", dict(form="sparse", extra="bulb")),
}
MODELS = {R: (lambda R=R, kw=kw: clump(R, **kw), prop(tags, GUESS)) for R, (tags, kw) in TABLE.items()}
