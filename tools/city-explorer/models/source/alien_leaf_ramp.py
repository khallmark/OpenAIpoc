"""A giant leaf that people walk up. It lies on a root stump at the height of
the next floor and droops over three more tiles to the ground. Other maps mix
the stump with other middle tiles, so each tile is a model whose ends meet."""

from alien_trunks import BARK, Kit, stump
from alien_growth_parts import *

# Distance from the stump's end, height of the surface, half width.
LINE = [(0, 17.6, 10.2), (1.2, 18.8, 11.2), (3.5, 19.35, 11.7), (8, 19.45, 11.8), (16, 19.4, 11.8), (24, 18.8, 11.8), (32, 16.1, 11.6), (40, 12.8, 11.5), (48, 9.7, 11.5), (56, 6.9, 11.6), (64, 4.6, 11.7),
        (72, 3.5, 11.2), (80, 3.3, 10), (86, 3.2, 8.2), (91, 3, 5.6), (94.5, 2.7, 2.6), (95.8, 2.4, 0.5)]
ACROSS = [1, 0.9, 0.68, 0.36, 0.09, 0, -0.09, -0.36, -0.68, -0.9, -1]


def surface(s, j):
    h, w = curve(LINE, s)
    edge = abs(j)
    ridge = 0.45 if j == 0 else 0.12 * math.exp(-((edge - 0.36) / 0.1) ** 2)
    return s, 12 + w * j, h - 1.7 * edge ** 2.6 * (w / 11.8) + ridge - 0.12 * sin(s * 0.8 + j * 2) * edge


def leaf(R, tile, lip=None):
    start = tile * 24

    def veins(s):
        # A pale midrib and side veins that sweep towards the tip.
        across = s.n.math("ABSOLUTE", s.y)
        s.over(s.ramp(across, 0.9, 0.2), 0xC8B848, 0.85)
        along = s.add(s.add(s.x, start), s.mul(across, -0.9))
        wave = s.n.math("ABSOLUTE", s.n.math("SINE", s.mul(along, TAU / 11)))
        line = s.mul(s.ramp(wave, 0.16, 0.03), s.ramp(across, 11.0, 7.0))
        s.over(line, 0xB4A83E, 0.7)
        s.raise_(line, 1.2)
        s.over(s.ramp(across, 10.2, 11.8), 0x4C5420, 0.6)
    top = hide(f"{R}.leaf.hide", 0x6C8826, 0.55, dark=0x405A18, light=0xACB23C, size=0.16, depth=0.12, grain=1.4, extra=veins)
    under = hide(f"{R}.under.hide", 0x35391A, 0.55, dark=0x1C2010, light=0x565A2C, size=0.3, depth=0.1)
    edge = hide(f"{R}.lip.hide", 0xA8905A, 0.42, depth=0.08) if lip else top
    m = Growth(R)
    steps = [s for s in (0, 1.2, 3.5, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76, 80, 84, 88, 91, 94.5, 95.8) if start <= s <= start + 24]
    n = len(ACROSS)
    rings = []
    for s in steps:
        ring = [surface(s, j) for j in ACROSS]
        w = curve(LINE, s)[1]
        ring += [(x, y, z - (0.45 if j == 0 else 0) - 1.1 * (1 - abs(j) ** 3) * w / 11.8) for j in ACROSS[-2:0:-1] for x, y, z in [surface(s, j)]]
        rings.append([(x - start, y, max(2.03, z)) for x, y, z in ring][::-1])
    total = len(rings[0])

    def paint(b, j):
        if j < 0:
            return under
        k = (total - 2 - j) % total
        return under if k >= n - 1 else edge if tile == 0 and b < 2 else top
    m.skin(rings, paint)
    if tile == 0:
        stump(m, Kit(R, BARK), 17.9)
    finish(m)


GUESS = ["the underside", "the side away from the map's camera"]
TABLE = {
    "alien-leaf-ramp-top": ("42F119 42F123 42F130 42F134 51F154 53F145 53F149 53F156 53F160 54F160 55F152 56F152 57F125 57F129", dict(tile=0)),
    "alien-leaf-ramp-pale-top": ("39F119 39F123 39F130 39F134", dict(tile=0, lip=True)),
    "alien-leaf-ramp-upper": ("39F120 39F124 39F129 39F133 51F153", dict(tile=1)),
    "alien-leaf-ramp-lower": ("39F121 39F125 39F128 39F132 42F125 51F152", dict(tile=2)),
    "alien-leaf-ramp-tip": ("39F122 39F126 39F127 39F131 42F131 51F151", dict(tile=3)),
}
MODELS = {R: (lambda R=R, kw=kw: leaf(R, **kw), prop(tags, GUESS)) for R, (tags, kw) in TABLE.items()}
USES = [*USES, "alien_trunks.py"]
