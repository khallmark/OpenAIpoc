"""Mounds, trunks, columns and lamps that grow out of a skirt of roots, and
the horns and balls that sit on the same roots. The sprites hide the far side
of each; the net of veins and the ring of roots go on round it."""

from alien_growth_parts import *

GREEN = dict(body=(0x5C642C, 0x2A2A12, 0x8A8C44), vein=0xA06C38, root=(0x7A6638, 0x3C3018, 0xA89452))
BROWN = dict(body=(0x545E2C, 0x2A3014, 0x7E8646), vein=0x86532E, root=(0x7A6A3C, 0x3A3218, 0xA89A5C))
AMBER = dict(body=(0x66642E, 0x38351A, 0x948A48), vein=0xA8682E, root=(0xB08A34, 0x6A4A18, 0xE8D070))
PINK = dict(body=(0xB26C9C, 0x7C3E78, 0xE896C8), vein=0xD884BC, root=(0xB870A4, 0x80407C, 0xEC9CCC))
PALE = dict(body=(0x9C9A5C, 0x5E5C2E, 0xDCD890), vein=0xBE9A62, root=(0xA8A464, 0x626032, 0xE4DE98))
BARK = dict(body=(0x8A8850, 0x4E4A28, 0xBCB47E), vein=0xAC7848, root=(0xA0745A, 0x64385A, 0xC49C78))


class Kit:
    """The skins of one trunk, made when a shape first uses them."""

    def __init__(self, R, look, smooth=False):
        self.R, self.look, self.smooth, self.done = R, look, smooth, {}

    def __call__(self, kind):
        if kind not in self.done:
            L, R = self.look, self.R
            b, r = L["body"], L["root"]
            skin = lambda slot, c, rough, **kw: hide(f"{R}.{kind}.{slot}", c[0], rough, dark=c[1], light=c[2], **kw)
            self.done[kind] = {
                "body": lambda: skin("hide", b, 0.36 if self.smooth else 0.46, size=0.35, depth=0.22, **({} if self.smooth else dict(vein=L["vein"], net_size=0.27, net_wide=0.085))),
                "root": lambda: skin("hide", r, 0.44, size=0.5, depth=0.14),
                "tip": lambda: skin("hide", (0x8E3E80, 0x5A2452, 0xBC70A8), 0.40, size=0.5, depth=0.1),
                "cut": lambda: skin("gill", (0xC83C88, 0x982A68, 0xEC7CB6), 0.34, size=0.8, depth=0.12),
                "finial": lambda: skin("skin", (0xA6A268, 0x6A683A, 0xE8E4AC), 0.20, size=0.22, depth=0.06),
                "ball": lambda: skin("skin", (0xDCB640, 0x9C7826, 0xFFF2A4), 0.20, size=0.28, depth=0.08),
                "horn": lambda: skin("skin", (0xBC9458, 0x6E4420, 0xE8CC88), 0.34, size=0.26, depth=0.16),
                "band": lambda: skin("hide", (0x5E6A34, 0x343A18, 0x8C9450), 0.40, size=0.5, depth=0.1),
                "throat": lambda: skin("gill", L.get("throat", (0xD2488E, 0x5E1A3C, 0xF48CC0)), 0.32, size=0.5, depth=0.12, shade=(0, -4, 0x2A0A1C)),
                "deep": lambda: skin("dark", (0x1C1018, 0x0C060A, 0x34202C), 0.6, depth=0.05),
                "cup": lambda: skin("hide", (0x1F8A44, 0x0E4A24, 0x62C060), 0.34, size=0.6, depth=0.08),
                "frame": lambda: skin("hide", (0xA6A878, 0x62683C, 0xDCDCB0), 0.36, size=0.5, depth=0.06),
                "cap": lambda: skin("hide", (0x5A6A30, 0x2E3818, 0x8C9C54), 0.40, size=0.4, depth=0.16, vein=0x9670A0, net_size=0.30, net_wide=0.07),
                "lamp": lambda: lamp(f"{R}.lamp.glow", 0xD4DC34, 0.6),
                "tube": lambda: lamp(f"{R}.tube.glow", 0xE8EAA0, 0.6),
            }[kind]()
        return self.done[kind]


def mound(R, look, balls=False, smooth=False):
    M, m = Kit(R, look, smooth), Growth(R)
    rows = [(1.6, 10), (2.2, 9.6), (3.2, 8.6), (4.8, 7.4), (7.2, 6), (9.6, 4.8), (11.8, 3.5)] + ([(12.6, 2.6)] if balls else [(13.2, 2), (13.9, 0.2)])
    m.growth(rows, 12 if balls else 14, M("body"), lobes=lumpy)
    m.roots(rows, 17 if smooth else 11 if balls else 15, 12.4 if smooth else 7.5, M("root"), seed=6 if smooth else 2, wide=0.72 if smooth else 0.85)
    if balls:
        m.orb((12, 12, 12.9), 2.6, M("ball"), 10, 6)
        m.orb((17.6, 12.6, 4.6), 2.0, M("ball"), 8, 5)
    finish(m)


SKIRT = [(1.6, 9.4), (2.2, 9), (3.2, 8.1), (4.8, 6.9), (7, 5.8), (9, 5.1)]


def trunk(R, look, top, smooth=False):
    M, m = Kit(R, look, smooth), Growth(R)
    if top == "cut":
        rows = SKIRT + [(12, 4.6), (14.6, 4.6), (17, 5.2), (19.99, 6.4)]
        m.growth(rows, 16, lambda b, j: M("cut") if j < 0 else M("body"), lobes=lambda a, i: 1 if i > 8 else lumpy(a, i), ends=(False, True))
        m.roots(rows, 13, 9, M("root"), seed=5, fork=True)
        return finish(m)
    neck = SKIRT + [(11, 4.7), (12.4, 4.5)]
    m.growth(neck, 18, M("body"), lobes=lumpy, ends=(False, False))
    m.roots(neck, 13, 8.5, M("root"), seed=5, fork=True)
    if top == "lamp":
        # A glowing ball gripped by the tips of the roots.
        m.orb((12, 12, 15.2), 6.2, M("lamp"), 16, 9, high=7.4)
        m.growth([(10.6, 4.3), (11.4, 5.2), (12.3, 6.1), (12.8, 6.35), (12.9, 5.8)], 18, M("cup"), lobes=lambda a, i: 1 + 0.03 * sin(6 * a), ends=(False, False))
        for i in range(7):
            a = (i + 0.3) * TAU / 7
            o = (cos(a), sin(a), 0)
            line = [(10.2, 4.6), (11.8, 5.9), (13.4, 6.4), (15.3, 6.45), (17.0, 5.9)]
            m.rib([(12 + r * o[0], 12 + r * o[1], z) for z, r in line], [o] * 5, [0.7, 0.7, 0.55, 0.4, 0.05], [0.4, 0.4, 0.35, 0.25, 0.03], M("root"))
    else:
        # A smooth bullet with folded lips under it.
        m.growth([(11.6, 4.8), (12.6, 5.4), (14.4, 5.5), (16.2, 5.0), (17.8, 3.9), (19, 2.3), (19.7, 0.1)], 20, M("finial"), ends=(False, False), smooth=2)
        for z, r in ((11.0, 5.3), (12.2, 5.8)):
            m.growth([(z - 0.6, r - 1.0), (z - 0.25, r), (z + 0.25, r), (z + 0.6, r - 1.0)], 18, M("body"), lobes=lambda a, i, z=z: 1 + 0.035 * sin(4 * a + z), ends=(False, False))
    finish(m)


SHAFTS = {
    "plain": [(0, 6.4), (5, 6), (10, 5.8), (15, 6), (19.99, 6.4)],
    "waist": [(6.6, 5.4), (8.6, 5.15), (10.4, 5), (13, 4.9), (16.5, 5.5), (19.99, 6.4)],
    "funnel": [(0, 6.5), (5, 5.9), (9.5, 5.8), (13, 6.6), (16, 8.3), (18.4, 10.0), (19.4, 10.6)],
    "pod": [(1.7, 2.6), (2.4, 4.9), (4, 6.2), (6.6, 6.6), (9.2, 6.1), (11.4, 6.2), (14.2, 6.6), (16.4, 6.3), (18.2, 5), (19.3, 3), (19.8, 0.1)],
    "hooded": [(1.7, 2.6), (2.4, 4.9), (4, 6.2), (6.6, 6.6), (9.2, 6.1), (13.4, 6)],
}


def shaft(R, look, form, lights=None):
    M, m = Kit(R, look), Growth(R)
    rows, last = SHAFTS[form], len(SHAFTS[form]) - 1
    cut = form in ("plain", "waist")
    m.growth(rows, 14 if lights == "tubes" else 18, lambda b, j: M("cut") if j < 0 and b > 0 else M("body"), smooth=2, ends=(form in ("pod", "hooded"), cut),
             lobes=lambda a, i: 1 if i in (0, last) else 1 + 0.03 * sin(3 * a + i * 1.9) + 0.02 * sin(7 * a - i))
    ring = lambda i, n, r: (12 + r * cos(TAU / 8 + i * TAU / n), 12 + r * sin(TAU / 8 + i * TAU / n))
    if form == "funnel":
        # The rim bursts into flat pink spikes.
        rnd = random.Random(77)
        n = 26
        far = [min(14.6, 11.95 / max(abs(cos(i * TAU / n)), abs(sin(i * TAU / n)))) * lerp(0.9, 1, rnd.random()) for i in range(n)]
        reach_ = lambda a: far[round(a * n / TAU) % n]
        star = lambda a, i: (reach_(a) if round(a * 2 * n / TAU) % 2 == 0 else 10.2) if 0.5 < i < 1.5 else 10.4 if i < 0.5 else 9.4 if i < 2.5 else 1
        m.growth([(18.9, 1), (19.55, 1), (19.97, 1), (19.99, 0.05)], 2 * n, lambda b, j: M("cut") if b else M("body"), lobes=star, ends=(False, False))
    if lights == "tubes":
        for i in range(5):
            x, y = ring(i, 5, 5.7)
            m.limb([(x, y, z, r) for z, r in ((4.4, 0.4), (5.2, 1.7), (7, 2.2), (15.4, 2.2), (17.2, 1.7), (18, 0.4))], 5, M("frame"), ends=(False, False))
            x, y = ring(i, 5, 7.0)
            m.limb([(x, y, z, r) for z, r in ((5.4, 0.2), (6.2, 1.1), (7.4, 1.5), (15, 1.5), (16.2, 1.1), (17, 0.2))], 5, M("tube"), ends=(False, False))
    if lights == "foot":
        # The trunk hangs from the ceiling and ends in a glowing bulb.
        m.orb((12, 12, 5.0), 4.9, M("lamp"), 18, 11)
        m.growth([(5.4, 4.7), (5.6, 5.25), (6.8, 5.5), (8.0, 5.3)], 18, M("cup"), ends=(False, False), lobes=lambda a, i: 1 + (0.03 * cos(9 * a) if i < 2 else 0))
        for i in range(9):
            a = i * TAU / 9
            o = (cos(a), sin(a), 0)
            m.rib([(12 + r * o[0], 12 + r * o[1], z) for z, r in ((6.2, 5.2), (5.0, 5.0), (3.8, 4.55))], [o] * 3, [0.9, 0.6, 0.05], [0.3, 0.25, 0.02], M("cup"))
    if lights == "bands":
        for z in (6.4, 14.6) if form == "pod" else (6.4,):
            for d in (-1, 1):
                line = [(z + d * 1.35 - 0.45, 6.2), (z + d * 1.35 - 0.2, 7.2), (z + d * 1.35 + 0.2, 7.2), (z + d * 1.35 + 0.45, 6.2)]
                m.growth(line, 20, M("frame"), ends=(False, False))
            for i in range(7):
                x, y = ring(i, 7, 5.5)
                m.orb((x, y, z), 2.05, M("tube"), 8, 5)
    if form == "hooded":
        # A thick cap that droops to either side, over one eye of light.
        m.growth([(12.4, 5.8), (12.9, 7.3), (14.6, 7.8), (16.6, 6.9), (18.3, 4.8), (19.3, 2.6), (19.7, 0.1)], 20, M("cap"), ends=(True, False))
        for s in (-1, 1):
            d = s * math.sqrt(0.5)
            m.limb([(12 + d * q, 12 - d * q, z, r) for q, z, r in ((4, 16, 3.6), (7.4, 15.8, 3.5), (10, 14.8, 3.2), (11.8, 13.2, 2.9), (12.8, 11.2, 2.7))], 12, M("cap"), fine=2, ends=(False, False))
            m.limb([(12 + d * q, 12 - d * q, z, r) for q, z, r in ((12.55, 11.9, 2.75), (12.85, 11.0, 3.0), (13.0, 10.5, 2.3))], 12, M("frame"))
        x, y = ring(0, 1, 5.9)
        m.orb((x, y, 12.0), 2.9, M("frame"), 14, 8)
        x, y = ring(0, 1, 7.0)
        m.orb((x, y, 12.0), 2.3, M("tube"), 12, 8)
    finish(m)


STUMP = [(1.6, 8.6), (2.3, 7.7), (3.4, 6.5), (5.4, 5.4), (8, 4.8), (11, 4.5)]


def stump(m, M, high, seed=4, at=(12, 12)):
    """Bark on purple roots, sawn off at a height."""
    rows = [r for r in STUMP if r[0] < high] + [(high, 4.7)]
    m.growth(rows, 15, lambda b, j: M("cut") if j < 0 else M("body"), at=at, lobes=lumpy, ends=(False, True), smooth=1)
    m.roots(rows, 15, 7, M("root"), tip=M("tip"), at=at, seed=seed)


def column(R, look, whole):
    M, m = Kit(R, look), Growth(R)
    if whole:
        stump(m, M, 19.99)
    else:
        m.growth([(0, 5), (5, 4.8), (10, 4.6), (15, 4.7), (19.99, 5)], 16, lambda b, j: M("cut") if j < 0 else M("body"), smooth=2, ends=(False, True), lobes=lambda a, i: 1 if i in (0, 4) else lumpy(a, i))
    finish(m)


def horn_(R, look):
    """An open horn that runs down the y axis and shows its throat there."""
    M, m = Kit(R, look), Growth(R)
    stump(m, M, 10.6, 9)
    loop = lambda y, z, r: [(12 + r * cos(j * TAU / 12), 12 + y, z + r * sin(j * TAU / 12) / TALL) for j in range(12)]
    path = [(-11.7, 14.6, 2.8), (-10.8, 14.8, 5), (-8, 14.9, 6.3), (-5, 14.4, 6.2), (-2.4, 13.8, 5.4), (0, 13.3, 5.3), (3, 12.9, 5.7), (6, 13.1, 6.4), (9, 13.8, 7.3), (12, 14.2, 8)]
    m.skin([loop(*p) for p in path], M("horn"), ends=(True, False))
    # The mouth meets the first ring of an alien tube in the next tile.
    m.skin([loop(12, 14.2, 8), loop(12, 14.2, 7.1)], M("horn"), ends=(False, False), smooth=False)
    m.skin([loop(12, 14.2, 7.1), loop(7.5, 13.3, 5.8), loop(4, 12.8, 3.8), loop(2, 13, 1.4)], lambda b, j: M("deep") if j < 0 or b == 2 else M("throat"), ends=(False, True))
    for y, z, r in ((-6.6, 14.7, 6.4), (-3.6, 14.1, 5.9), (-1.2, 13.5, 5.45)):
        turn = [i * TAU / 14 for i in range(15)]
        m.rib([(12 + r * cos(a), 12 + y + 0.5 * sin(3 * a), z + r * sin(a) / TALL) for a in turn], [(cos(a), 0, sin(a)) for a in turn], 0.5, 0.35, M("horn"))
    finish(m)


HEAPS = {
    "pile": [(11.6, 11.6, 16, 5.2), (7, 16.2, 10, 5.4), (18.4, 14.2, 7.4, 5.3), (14.2, 19.2, 4.9, 4.4), (15.8, 8.2, 10.8, 4.8), (7.6, 20.4, 4.8, 3), (3, 20.8, 4.6, 1.9), (7.6, 8.8, 8.6, 4.8), (19.6, 20, 4.4, 2.4)],
    "stems": [(9.6, 14, 17, 4.7), (14.8, 9.2, 15.6, 4), (20, 13.6, 7.6, 5), (7.4, 18.2, 7.6, 3), (14.8, 19.2, 4.7, 2.6), (12.6, 8.4, 10.6, 1.6)],
}


def heap(R, look, form, lit=False):
    M, m = Kit(R, look), Growth(R)
    rows = [(1.6, 9.2), (2.6, 8.2), (4.4, 6.2), (6.6, 4.2), (8.6, 2.4), (10, 0.8)]
    m.growth(rows, 9, M("root"), lobes=lumpy)
    m.roots(rows, 9, 6, M("root"), seed=21)
    for x, y, z, r in HEAPS[form]:
        x, y, z = clamp(x, r, 24 - r), clamp(y, r, 24 - r), min(z, 19.9 - r / TALL)
        m.orb((x, y, z), r, M("lamp" if lit else "ball"), 9 if r > 3 else 7, 6 if r > 3 else 4)
        h = r / TALL
        if form == "stems" and z > 8.5:
            m.limb([(12, 12, 3, 2.2), (lerp(12, x, 0.35), lerp(12, y, 0.35), z * 0.5, 1.5), (x, y, z - h * 0.7, 1.9)], 8, M("root"), fine=2, ends=(False, False))
        if lit:
            m.growth([(z - 1.1 * h, r * 0.25), (z - 0.8 * h, r * 0.74), (z - 0.35 * h, r * 1.05), (z - 0.3 * h, r * 0.9)], 10, M("cup"), at=(x, y), ends=(True, False))
    finish(m)


GUESS = ["the far side"]
DIM = dict(BARK, throat=(0x5A2444, 0x24101E, 0x8A4870))
TABLE = {
    "alien-amber-mound": ("40F61", mound, dict(look=AMBER, balls=True)),
    "alien-root-mound": ("41F61 42F61", mound, dict(look=GREEN)),
    "alien-pink-mound": ("43F61", mound, dict(look=PINK, smooth=True)),
    "alien-pale-mound": ("46F61", mound, dict(look=PALE, smooth=True)),
    "alien-root-lamp": ("41F140", trunk, dict(look=GREEN, top="lamp")),
    "alien-bullet-trunk": ("42F62", trunk, dict(look=GREEN, top="finial")),
    "alien-pink-bullet-trunk": ("43F62", trunk, dict(look=PINK, top="finial", smooth=True)),
    "alien-pale-bullet-trunk": ("46F62", trunk, dict(look=PALE, top="finial")),
    "alien-cut-trunk": ("42F139", trunk, dict(look=GREEN, top="cut")),
    "alien-brown-cut-trunk": ("47F70", trunk, dict(look=BROWN, top="cut")),
    "alien-column": ("41F142", shaft, dict(look=GREEN, form="plain")),
    "alien-tube-column": ("41F143", shaft, dict(look=GREEN, form="plain", lights="tubes")),
    "alien-spiked-column": ("41F145", shaft, dict(look=GREEN, form="funnel")),
    "alien-hanging-lamp": ("41F146", shaft, dict(look=GREEN, form="waist", lights="foot")),
    "alien-brown-column": ("47F74", shaft, dict(look=BROWN, form="plain")),
    "alien-brown-tube-column": ("47F72", shaft, dict(look=BROWN, form="plain", lights="tubes")),
    "alien-brown-spiked-column": ("47F75", shaft, dict(look=BROWN, form="funnel")),
    "alien-lantern-pod": ("47F71", shaft, dict(look=BROWN, form="pod", lights="bands")),
    "alien-hooded-lantern": ("47F73", shaft, dict(look=BROWN, form="hooded", lights="bands")),
    "alien-bark-stump": ("39F212", column, dict(look=BARK, whole=True)),
    "alien-bark-column": ("39F214", column, dict(look=BARK, whole=False)),
    "alien-horn": ("39F210", horn_, dict(look=BARK)),
    "alien-dim-horn": ("39F215", horn_, dict(look=DIM)),
    "alien-ball-heap": ("40F62", heap, dict(look=AMBER, form="pile")),
    "alien-glow-heap": ("47F61", heap, dict(look=GREEN, form="pile", lit=True)),
    "alien-glow-stems": ("47F80", heap, dict(look=GREEN, form="stems", lit=True)),
}
MODELS = {R: (lambda R=R, f=f, kw=kw: f(R, **kw), prop(tags, GUESS)) for R, (tags, f, kw) in TABLE.items()}
