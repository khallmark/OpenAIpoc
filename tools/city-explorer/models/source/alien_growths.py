"""Alien growths on floors and walls. Several stand in two or more tiles and floors.
Where a floor cuts one, the share of each floor is closed. The sprites show
only the sides that face the map's camera, so the far sides repeat them."""

from alien_growth_parts import *

USES = ["alien_growth_parts.py", "creature_parts.py", "flesh_parts.py", "pod_parts.py"]


def shelled_bulb(R):
    m = Growth(R, (2, 2, 2))
    shell = hide(f"{R}.shell.skin", 0x616C48, 0.18, dark=0x323A20, light=0xA8B090, size=0.14, folds=(0.55, 0.35), depth=0.14)
    flesh = hide(f"{R}.flesh.skin", 0xA0604A, 0.30, dark=0x6A2C20, light=0xE0B890, size=0.3, vein=0x8A3426, net_size=0.22, depth=0.25)
    cut = hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.6, depth=0.1)
    at = (24, 24)
    grain = lambda a, i: 1 + 0.012 * sin(9 * a + i * 2.1) + 0.012 * sin(4 * a - i)
    m.growth([(0, 17), (1.6, 19), (3.6, 21), (6, 22.4), (8.4, 22.5), (10.4, 21.2), (12, 18.8), (12.9, 15.6), (13, 13.5)], 32, shell, at=at, lobes=grain, smooth=2, ends=(True, False))
    m.growth([(12.4, 15), (14.5, 15.2), (17, 14.6), (19.98, 14.6)], 28, lambda b, j: cut if j < 0 else flesh, at=at, lobes=lambda a, i: 1 + (0.03 * sin(7 * a + i * 2) if i < 3 else 0), smooth=2, ends=(False, True))
    m.growth([(20.02, 14.6), (22.6, 15.2), (24.4, 15)], 28, flesh, at=at, ends=(False, False))
    m.growth([(23.3, 13.4), (22.6, 16), (22.7, 18), (23.6, 18.9), (26, 18.8), (28.6, 17.4), (31, 15), (33, 11.6), (34.8, 7.4), (35.9, 3.4), (36.3, 0.05)], 32, shell, at=at, lobes=grain, smooth=2, ends=(False, False))
    finish(m, 1024)


# The egg leans back a little, so its rows carry an offset past the first floor.
EGG = [(14.6, 2), (15.2, 7), (16.6, 12), (18.6, 15.8), (21.5, 18.6), (25, 19.8, -0.6, -0.6), (28.6, 20, -1.4, -1.4), (32, 18.9, -2.4, -2.4), (35, 16.2, -3.4, -3.4), (37.2, 12.4, -4.2, -4.2), (38.8, 7.6, -4.8, -4.8), (39.6, 3.4, -5, -5), (39.8, 0.05, -5, -5)]


def stand_skins(R):
    return (hide(f"{R}.egg.skin", 0xB478AC, 0.24, dark=0x6A3666, light=0xFFC8F0, size=0.20, folds=(0.45, 0.8), depth=0.35),
            hide(f"{R}.leg.hide", 0x8C6432, 0.36, dark=0x4C260E, light=0xC09A5C, size=0.3, depth=0.22),
            hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.6, depth=0.1))


def egg_stand(R, whole):
    """A wrinkled egg on legs that swell at the knee. Something else grows on
    the low stand, so that one ends at the ceiling."""
    m = Growth(R, (2, 2, 2 if whole else 1))
    skin, leg, cut = stand_skins(R)
    bumps = lambda a, i: 1 + 0.028 * sin(6 * a + i * 1.9) + 0.022 * sin(11 * a - i * 2.7)
    low = [r for r in EGG if r[0] < 19] + [(19.98, 17.2)]
    m.growth(low, 32, lambda b, j: cut if j < 0 and b > 0 else skin, at=(24, 24), lobes=lambda a, i: bumps(a, i) if i < 4 else 1, ends=(True, True))
    if whole:
        m.growth([(20.02, 17.2)] + [r for r in EGG if r[0] > 20], 32, skin, at=(24, 24), lobes=lambda a, i: bumps(a, i + 3) if i > 0 else 1, smooth=2, ends=(False, False))
    for x, y in ((29, 42), (40.5, 30.5), (40, 18)) if whole else ((18.5, 39.5), (34, 34), (39.5, 18.5)):
        d = math.hypot(x - 24, y - 24)
        u = ((x - 24) / d, (y - 24) / d)
        foot = 0 if whole else 1.6
        line = [(d - 0.6, foot, 3.4), (d + 0.1, 3, 3.1), (d + 0.7, 6, 3.4), (d + 0.8, 8.5, 4.1), (d + 0.3, 11, 3.7), (d - 0.8, 14.4, 3.3), (d - 2, 18, 3.4), (d - 2.4, 19.98, 3.2)]
        m.limb([(24 + u[0] * q, 24 + u[1] * q, z, r) for q, z, r in line], 13, leg)
        if whole:
            m.limb([(24 + u[0] * q, 24 + u[1] * q, z, r) for q, z, r in ((d - 2.4, 20.02, 3.2), (d - 2.8, 22.5, 2.9), (d - 5.0, 26, 1.2))], 13, leg)
    finish(m, 1024)


def wishbone(R):
    """Three legs run together into one trunk."""
    m = Growth(R, (1, 2, 1))
    _, leg, cut = stand_skins(R)
    foot = (10, 30)
    m.growth([(1.6, 7.4), (2.2, 7), (4, 6.2), (7, 5.6)], 16, leg, at=foot, ends=(False, True), lobes=lumpy)
    for x, y in ((5, 42), (16.5, 30.5), (16, 18)):
        p = lambda t, z, r: (lerp(foot[0], x, t), lerp(foot[1], y, t), z, r)
        m.limb([p(0.05, 3, 4.6), p(0.22, 6.5, 4.9), p(0.5, 10.4, 4.4), p(0.78, 14.6, 3.8), p(0.95, 18, 3.5), p(1, 19.98, 3.4)], 13, leg, ends=(False, False))
        m.growth([(19.9, 3.45), (19.98, 3.4)], 13, cut, at=(x, y), ends=(False, True))
    finish(m)


def worm(R):
    """A ribbed worm rooted to the floor. It arches over to a forked snout, and
    a cord runs up its back on pegs. It faces along the x axis."""
    m = Growth(R, (2, 1, 1))
    skin = hide(f"{R}.body.skin", 0xA8705A, 0.32, dark=0x6A3426, light=0xE0B898, size=0.35, depth=0.16)
    crease = hide(f"{R}.crease.gill", 0x7A302E, 0.36, dark=0x4A181C, light=0xA85850, depth=0.1)
    pale = hide(f"{R}.snout.skin", 0xBC7E98, 0.26, dark=0x7C4460, light=0xF0C0D0, depth=0.08)
    dark = hide(f"{R}.mouth.dark", 0x2A1016, 0.6, depth=0.05)
    cord = hide(f"{R}.cord.vein", 0xC89A58, 0.32, dark=0x7E6A34, light=0xF0D498, size=0.7, depth=0.06)
    peg = hide(f"{R}.peg.claw", 0xC29A64, 0.34, dark=0x7E5C34, light=0xEACB9C, depth=0.06)
    spine = [(9.5, 1.6, 6.1), (9.4, 4.6, 5.7), (10.2, 7.6, 5.5), (12.2, 10.3, 5.3), (15.4, 12.4, 5), (19.2, 13.5, 4.6), (23, 13.7, 4.1), (26.6, 13.2, 3.5)]
    path = []
    for i in range(len(spine) - 1):
        for t, s in ((0, 0.86), (0.28, 1.07), (0.72, 1.07)):
            x, z, r = (lerp(a, b, t) for a, b in zip(spine[i], spine[i + 1]))
            path.append((x, 12, z, r * s))
    m.limb(path, 11, skin, ends=(False, True))
    for i in range(13):
        c, d, far = cos(i * TAU / 13), sin(i * TAU / 13), 8.9 if i % 2 else 7.9
        m.limb([(9.5 + r * c, 12 + r * d, z, w) for r, z, w in ((4.6, 6.6, 0.9), (5.4, 4.4, 1.2), (6.6, 2.8, 1.0), (far, 2.1, 0.1))], 5, skin, ends=(False, False))
    m.orb((29, 12, 13), 3.8, pale, 14, 8, high=3.6)
    m.limb([(31.4, 12, 12.6, 2.5), (33.4, 12, 12.3, 2.0), (34.6, 12, 12.1, 2.1)], 11, pale)
    for s in (-1, 1):
        m.limb([(34, 12 + s * 0.9, 12.2, 1.2), (36.4, 12 + s * 1.9, 12.2, 1.1), (38.8, 12 + s * 2.1, 11.9, 0.9), (41, 12 + s * 1.7, 11.4, 0.1)], 8, pale)
    m.orb((35.2, 12, 12.1), 1.7, dark, 9, 6)
    m.limb([(x, 12, z, 0.75) for x, z in ((1.4, 1.8), (1.5, 6), (2.6, 10.5), (5.4, 14.8), (9.6, 17.9), (14.6, 19.3), (19.6, 19.3), (24, 18), (27.6, 15.9), (29.4, 14.2))], 5, cord, ends=(False, False))
    for x, z, X, Z in ((5.2, 6.4, 2, 8.4), (7.4, 11, 4.4, 13.3), (11.6, 14.4, 9.4, 17.3), (17.4, 16, 16.8, 18.9), (23.2, 15.6, 23, 17.9)):
        m.limb([(lerp(x, X, t), 12, lerp(z, Z, t), r) for t, r in ((-0.4, 1.8), (0.35, 1.35), (1.0, 1.15))], 8, peg)
    finish(m)


def goblet(R, tall):
    """A pocked grey ball on a cream stem, turned so that its hollow faces up."""
    m = Growth(R, (1, 1, 2 if tall else 1))
    cream = hide(f"{R}.stem.claw", 0xEACBA4, 0.34, dark=0xA87050, light=0xFFF4DC, size=0.3, depth=0.1, shade=(3 if not tall else 14, 14 if not tall else 34, 0x6E3020))
    moon = hide(f"{R}.moon.plate", 0x9C9C9C, 0.55, dark=0x5A5A5C, light=0xDEDEDC, size=0.5, spots=(0x4E4E50, 0.42, 0.6), depth=0.25)
    hollow = hide(f"{R}.hollow.dark", 0x6A625E, 0.7, dark=0x443E3C, depth=0.1)
    rows = [(1.6, 7), (2.3, 7.2), (3.8, 6.6), (5.6, 5.4), (7.8, 3.9), (10.6, 2.6), (14, 1.8), (19, 1.4), (23, 1.6), (25, 2.8)] if tall else [(1.6, 4.4), (2.2, 4.6), (3.2, 4.1), (4.4, 3.1), (6, 2), (8, 1.3), (10, 1.2), (11.4, 1.9)]
    m.growth(rows, 16, cream, ends=(False, True), smooth=2 if not tall else 1, lobes=lambda a, i: 1 + 0.04 * cos(6 * a) * (i < 5))
    r, z = (11.7, 31.4) if tall else (8.0, 14.9)
    m.xf = Matrix.Translation(m.at((12, 12, z))) @ Vector((0.55, 0.20, 0.81)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    line = [(-r * cos(t), r * sin(t)) for t in (0, 0.3, 0.6, 0.95, 1.3, 1.65, 2.0, 2.35, 2.72)]
    m.lathe([(a, max(0.01, b)) for a, b in line], moon, axis="z", sides=20, caps=False)
    a, b = line[-1]
    m.lathe([(a, b), (a - 0.01 * r, b * 0.86), (a - 0.12 * r, b * 0.5), (a - 0.15 * r, 0.01)], hollow, axis="z", sides=20, caps=False, flow=1)
    m.xf = Matrix()
    finish(m)


def pod(R):
    """A bullet-shaped pod with lit windows on a scalloped foot."""
    m = Growth(R)
    skin = hide(f"{R}.pod.skin", 0xB48E5C, 0.24, dark=0x7A5030, light=0xE8D0A0, size=0.16, depth=0.06)
    gilt = hide(f"{R}.cap.skin", 0xCDB040, 0.16, dark=0x9A7830, light=0xF8EC9C, size=0.2, depth=0.05)
    rim = hide(f"{R}.rim.hide", 0x149C3C, 0.34, depth=0.05)
    dark = hide(f"{R}.gap.dark", 0x1E1810, 0.6, depth=0.04)
    glow = bulb(f"{R}.window.glow")
    m.growth([(1.6, 9.2), (2.4, 9.8), (3.6, 9.2), (4.7, 8.2)], 20, skin, lobes=lambda a, i: 1 + (0.05 * cos(12 * a) if i < 2 else 0), ends=(False, False))
    m.growth([(4.4, 8.0), (5, 9.6), (6, 11), (8.5, 11.7), (13, 11.7), (15, 11.0), (16.4, 9.6), (17.4, 8.1)], 20, skin, ends=(False, False))
    m.growth([(17.4, 8.1), (18.4, 6.0), (19.1, 3.6), (19.5, 0.05)], 20, gilt, ends=(False, False))
    for i in range(8):
        a = (i + 0.5) * TAU / 8
        for mat, wide, high, out in ((rim, 2.9, 5.6, 0.28), (glow, 2.0, 4.8, 0.6)):
            ring = lambda k, o: [(12 + (11.55 + o) * cos(a) - sin(a) * wide * k * cos(t), 12 + (11.55 + o) * sin(a) + cos(a) * wide * k * cos(t), 9.8 + high * k * sin(t)) for t in (-j * TAU / 9 for j in range(9))]
            m.skin([ring(1, -0.8), ring(0.94, out), ring(0.4, out + 0.15)], mat, ends=(False, True))
        b = i * TAU / 8
        m.orb((12 + 8.4 * cos(b), 12 + 8.4 * sin(b), 4.2), 1.3, dark, 6, 3)
    finish(m)


def egg_skins(R):
    return (hide(f"{R}.egg.skin", 0xAE765E, 0.28, dark=0x7A463A, light=0xDCB08C, size=0.4, spots=(0xE8C0A8, 0.75, 0.55), depth=0.10, grain=1.4),
            hide(f"{R}.cup.hide", 0x62682C, 0.32, dark=0x33381A, light=0xACAE70, size=0.28, depth=0.14))


def cup(R, big):
    """A speckled egg in a cup of thick lobes. It fills its square tile, so it
    is fuller toward the corners."""
    full = lambda a: (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** -0.25
    m = Growth(R)
    egg, green = egg_skins(R)
    s, h = (1, lambda z: z) if big else (0.86, lambda z: z * 0.93)
    m.growth([(h(z), r * s) for z, r in ((7, 9.2), (10, 10.2), (13, 9.6), (15.8, 7.6), (18, 4.7), (19.3, 2.0), (19.7, 0.05))], 24, egg, lobes=lambda a, i: full(a), ends=(False, False), smooth=2)
    lobe = lambda a, i: full(a) + (0.10 * abs(sin(2.5 * a + 0.4)) if i > 2 else 0) + (0.03 * sin(5 * a) if i > 5 else 0)
    m.growth([(h(z), r * s) for z, r in ((0.4, 4), (1.4, 5.0), (2.4, 6.2), (4, 8.6), (6.4, 10.4), (8.8, 10.7), (10.8, 10.1), (11.8, 9.3), (11.0, 8.2))], 30, green, lobes=lobe, ends=(True, False))
    for i in range(5):
        # Each lobe folds over the edge at its own height.
        a = (i + 0.35) * TAU / 5
        r, z = 9.3 * s * full(a), h(8.8 + (i % 2) * 1.2)
        m.xf = Matrix.Translation(m.at((12 + r * cos(a), 12 + r * sin(a), z))) @ Matrix.Rotation(-a, 4, "Z")
        m.ball((0, 0, 0), (1.9 * s, 4.0 * s, 3.7 * s), green, 12, 8)
        m.xf = Matrix()
    finish(m)


def barrel(R):
    """A tall barrel of the same egg that comes through the ceiling."""
    m = Growth(R, (1, 1, 2))
    egg, green = egg_skins(R)
    cut = hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.6, depth=0.1)
    lobes = lambda a, i: 1 + 0.012 * sin(5 * a + i)
    m.growth([(1.6, 8.4), (4, 10), (8, 11.2), (12, 11.4), (16, 10.6), (19.98, 8.9)], 26, lambda b, j: cut if j < 0 else egg, lobes=lobes, smooth=2, ends=(False, True))
    m.growth([(20.02, 8.9), (22.6, 6.6), (24.2, 3.8), (25, 0.05)], 26, egg, lobes=lambda a, i: lobes(a, 5), smooth=2, ends=(False, False))
    for i in range(9):
        a = i * TAU / 9
        m.orb((12 + 9.2 * cos(a), 12 + 9.2 * sin(a), 2.9 + (i % 3) * 0.3), 2.6, green, 10, 7, high=2.6 + (i % 3) * 0.6)
    finish(m)


def bell(R):
    m = Growth(R)
    _, green = egg_skins(R)
    cut = hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.6, depth=0.1)
    m.growth([(1.6, 10.6), (2.3, 11.6), (3.2, 11.6), (4.4, 10.5), (6.4, 8.6), (9.4, 7.0), (13, 6.0), (17, 5.6), (19.99, 5.7)], 22, lambda b, j: cut if j < 0 else green, lobes=lambda a, i: 1 if i > 7 else 1 + 0.025 * sin(4 * a + i), ends=(False, True))
    finish(m)


def knob(R, size):
    """Glossy knobs: a low foot, or a ball on a waisted stem."""
    m = Growth(R)
    gloss = hide(f"{R}.gloss.skin", 0x74703A, 0.10, dark=0x3A3818, light=0xBAB67C, size=0.18, depth=0.04, amount=0.5)
    foot = [(1.6, 7.6), (2.2, 8.0), (2.9, 7.7), (3.7, 6.2)]
    lobes = lambda a, i: 1 + 0.03 * cos(3 * a)
    if not size:
        m.growth(foot + [(4.6, 4.7), (6.0, 4.0), (7.3, 2.8), (8.1, 0.05)], 20, gloss, lobes=lobes, ends=(False, False))
    else:
        r, z, h = (8.6, 13.1, 6.6) if size == 2 else (7.2, 12.4, 5.5)
        m.growth(foot + [(4.8, 4.4), (6.4, 3.4), (z - h + 0.8, 2.6)], 20, gloss, lobes=lobes, ends=(False, False))
        m.orb((12, 12, z), r, gloss, 20, 11, high=h * TALL)
    finish(m)


def dome(R):
    """The great dome, five tiles across. Its edge stays inside the 21 tiles
    that carry it, so it is a little flat toward the corners."""
    m = Growth(R, (5, 5, 1))
    skin = hide(f"{R}.dome.hide", 0x808A30, 0.34, dark=0x4A541C, light=0xBCC05A, size=0.10, vein=0xC8702C, net_size=0.085, net_wide=0.13, net_high=1.6, depth=0.5, grain=1.0)
    edge = hide(f"{R}.edge.gill", 0xC44880, 0.34, dark=0x7A2A50, light=0xF088B4, size=0.25, depth=0.2)
    rows = [(1.6, 55.5), (2.6, 57.6), (4.4, 58.4), (6.6, 57), (9, 53), (11.4, 46.5), (13.6, 37.5), (15.4, 26.5), (16.6, 14.5), (17.1, 0.05)]
    n = 64
    rings = []
    for i, (z, r, *_) in enumerate(smooth_rows(rows, 2)):
        ring = []
        for j in range(n):
            a = -j * TAU / n
            hold = min(r, 35.9 / min(max(1e-6, abs(cos(a))), max(1e-6, abs(sin(a))))) if r > 36 else r
            swell = 0.35 * sin(9 * a + i) * sin(i * 0.9 + 3 * a) if 4 < i < 17 else 0
            ring.append((60 + hold * cos(a), 60 + hold * sin(a), z + swell))
        rings.append(ring)
    m.skin(rings, lambda b, j: edge if b < 2 else skin, ends=(False, False))
    finish(m, 1024)


def crust(R, form):
    """Pale crusted blocks and a stump, on a fringe of stubby feet."""
    m = Growth(R)
    pale = hide(f"{R}.crust.plate", 0xD6D2CC, 0.62, dark=0xA8A098, light=0xF8F6F2, size=0.5, vein=0x9A8E84, net_size=0.28, net_wide=0.028, net_high=-0.5, depth=0.18, amount=0.4)
    horn = hide(f"{R}.foot.claw", 0xCFBE9C, 0.5, dark=0x8E8060, depth=0.08)
    rnd = random.Random(form)
    if form == "stump":
        rows = [(1.6, 10.6), (2.6, 9.8), (4, 8.9), (7, 8.6), (9.4, 8.9), (10.6, 8.2), (11, 6.6)]
        m.growth(rows, 27, pale, lobes=lambda a, i: 1 + (0.09 if i < 3 else 0.03) * cos(9 * a) + 0.02 * sin(4 * a))
        dark = hide(f"{R}.hollow.dark", 0x3A332C, 0.7, depth=0.05)
        m.growth([(10.9, 3.2), (11.12, 2.6), (11.14, 0.05)], 12, dark, at=(10, 10), lobes=lambda a, i: 1 + 0.35 * cos(2 * a + 0.8), ends=(False, False))
        return finish(m)
    high = 13.6 if form == "high" else 9.6
    square = lambda a, i: min(1.28, 1 / max(abs(cos(a)), abs(sin(a)))) * (1 + 0.012 * sin(5 * a + i * 2))
    m.growth([(1.8, 10.6), (3, 11.2), (5, 11.4), (high - 1.4, 11.2), (high - 0.4, 10.5), (high, 9.2)], 20, pale, lobes=square, phase=0.157, ends=(False, True))
    for i in range(11):
        a = (i + 0.5 + (rnd.random() - 0.5) * 0.4) * TAU / 11
        r = 10.9 * square(a, 1)
        x, y, w = 12 + r * cos(a), 12 + r * sin(a), lerp(0.6, 1.0, rnd.random())
        m.limb([(x - cos(a) * 0.5, y - sin(a) * 0.5, 4.4, 0.8 * w), (x + cos(a) * 0.2, y + sin(a) * 0.2, 2.8, 0.65 * w), (x + cos(a) * 0.5, y + sin(a) * 0.5, 2.03, 0.15)], 4, pale if i % 3 else horn, ends=(False, False))
    finish(m)


def tusk(R, high, lumps):
    """A grey tusk on a buttressed base. It bends over on the floor above."""
    m = Growth(R, (1, 1, 2))
    bone = hide(f"{R}.bone.claw", 0x92918A, 0.46, dark=0x4E4E4A, light=0xD8D6CC, size=0.4, folds=(0.7, 0.4), depth=0.14)
    top = 39 if high else 35
    m.growth([(1.6, 7.4), (2.4, 6.2), (4, 4.9), (6.5, 3.6), (9.5, 2.6), (13, 2.1), (16.4, 2), (17.4, 3.2), (18.8, 3.7), (19.98, 3.2)], 12, bone, lobes=lambda a, i: 1 + (0.16 if i < 4 else 0.06 if i < 7 else 0.03) * cos(4 * a + 0.5), ends=(False, True))
    m.limb([(12, 12, 20, 3.2), (12, 12.05, 21, 2.4), (12, 12.3, 23, 1.95), (12, 13.1, 26, 1.6), (12, 14.6, lerp(26, top, 0.4), 1.25), (12, 17, lerp(26, top, 0.7), 0.85), (12, 20, lerp(26, top, 0.9), 0.5), (12, 22.8, top, 0.05)], 8, bone, ends=(False, False))
    for i in range(4):
        a, far = math.radians(i * 90 - 7), 11 if lumps else 9.6
        m.limb([(12 + r * cos(a), 12 + r * sin(a), z, w) for r, z, w in ((2, 10, 1), (4.6, 5.4, 1.3), (7.6, 2.9, 1.3), (far - 0.4, 2.2, 0.5))], 6, bone, ends=(False, True))
    if lumps:
        stone = hide(f"{R}.lump.plate", 0x7E827E, 0.5, depth=0.1)
        for x, y, z, r in ((20, 14, 3, 1.9), (21.8, 11, 2.8, 1.3), (17, 19.6, 3, 1.7), (4, 17, 3.2, 2), (13.4, 20.6, 2.9, 1.5), (18.4, 9, 5.4, 1.2), (5.4, 6.4, 2.9, 1.5)):
            m.orb((clamp(x, r, 24 - r), clamp(y, r, 24 - r), z), r, stone, 8, 5)
    finish(m)


def eye(R):
    """A great eye on a segmented stalk, looking along the x axis."""
    m = Growth(R)
    stalk = hide(f"{R}.stalk.hide", 0x1C7048, 0.36, dark=0x0C3420, light=0x54B07C, size=0.6, depth=0.08)
    joint = hide(f"{R}.joint.dark", 0x141A16, 0.5, depth=0.04)
    ball = hide(f"{R}.eye.skin", 0xA878A4, 0.16, dark=0x6E4476, light=0xDCC0E4, size=0.2, depth=0.05)
    rim = hide(f"{R}.rim.gill", 0xB82C86, 0.24, depth=0.05)
    iris = hide(f"{R}.iris.gill", 0xE874C4, 0.12, dark=0xC04A9C, light=0xFFC4EC, size=0.25, depth=0.03)
    lobe = hide(f"{R}.lobe.gill", 0xC8407E, 0.18, dark=0x84204E, light=0xF490BC, size=0.4, depth=0.05)
    rows = [p for i, r in enumerate((5.2, 4.9, 4.6, 4.5, 4.6)) for p in ((1.6 + i * 1.65, r * 0.8), (1.95 + i * 1.65, r), (2.85 + i * 1.65, r * 0.94))]
    m.growth(rows, 10, lambda b, j: joint if b % 3 == 2 else stalk, ends=(False, True))
    m.orb((12, 12, 14.6), 7.5, ball, 14, 9, high=8.4)
    base = m.at((12, 12, 14.9))
    m.lathe([(5.4, 5.0), (6.0, 5.7), (6.6, 5.6), (6.9, 4.9)], rim, axis="x", at=base, sides=16, caps=False, flow=1)
    m.lathe([(6.2, 5.2), (7.4, 4.75), (8.6, 3.3), (9.35, 0.05)], iris, axis="x", at=base, sides=16, caps=False, flow=1)
    for s in (-1, 1):
        for x, y, h, r in ((1.2, 7.4, -2.6, 2.6), (2.6, 6.6, -3.8, 1.9)):
            m.orb((12 + x, 12 + s * y, 14.6 + h), r, lobe, 8, 5)
    finish(m)


def arm(R, a, b):
    """A jointed arm in its own tile, from where it starts to where it bends
    down, with a claw and two hooks at its root."""
    m = Growth(R)
    pink = hide(f"{R}.arm.gill", 0xCE86B4, 0.30, dark=0x8E4C7C, light=0xF8CCE8, size=0.5, depth=0.1)
    bone = hide(f"{R}.elbow.claw", 0xCFC684, 0.34, dark=0x948A40, light=0xF6EDC8, size=0.4, depth=0.08)
    white = hide(f"{R}.tip.claw", 0xF0EEE4, 0.28, dark=0xC8C2A8, light=0xFFFFFF, size=0.4, depth=0.05)
    hook = hide(f"{R}.hook.claw", 0x3C343C, 0.35, depth=0.05)
    n = math.hypot(b[0] - a[0], b[1] - a[1])
    u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    p = lambda t, z, r: (lerp(a[0], b[0], t), lerp(a[1], b[1], t), z, r)
    q = lambda o, z, r: (b[0] + u[0] * o, b[1] + u[1] * o, z, r)
    m.limb([p(0.10, 17.0, 1.3), p(0.18, 17.6, 1.6), p(0.5, 18.0, 1.25), p(0.82, 18.3, 1.25), p(0.93, 18.6, 1.4)], 8, pink)
    m.limb([p(0.88, 18.1, 1.0), p(0.95, 18.4, 1.6), q(0.6, 17.4, 1.65), q(1.5, 14.5, 1.35), q(2, 10, 1.05)], 9, bone, ends=(True, False))
    m.limb([q(2, 10.2, 1.07), q(2, 5.8, 0.72), q(1.6, 2.2, 0.06)], 8, white)
    # A pale claw hangs from its root between two dark hooks.
    m.limb([p(0.16, 17.6, 1.2), p(0.09, 16.6, 1.5), p(0.05, 14.0, 1.3), p(0.04, 11.0, 0.8), p(0.06, 8.4, 0.06)], 8, white)
    for s in (-1, 1):
        side = lambda t, o, z, r: (lerp(a[0], b[0], t) - u[1] * s * o, lerp(a[1], b[1], t) + u[0] * s * o, z, r)
        m.limb([(clamp(x, r, 24 - r), clamp(y, r, 24 - r), z, r) for x, y, z, r in (side(0.14, 0.4, 17.4, 0.8), side(0.05, 1.7, 17.6, 0.6), side(0.02, 2.4, 16.2, 0.08))], 6, hook)
    finish(m)


GUESS = ["the far side"]
TABLE = {
    "alien-shelled-bulb": ("39F139 39F140 39F141 39F142 39F143 39F144 39F145 39F146", shelled_bulb, {}),
    "alien-egg-stand": ("42F223 42F224 42F225 42F226 42F227 42F228", egg_stand, dict(whole=True)),
    "alien-low-egg-stand": ("42F217 42F218 42F219", egg_stand, dict(whole=False)),
    "alien-wishbone-trunk": ("42F229 42F230", wishbone, {}),
    "alien-cord-worm": ("42F151 42F152 42F153 42F154 42F147 42F148 42F149 42F150", worm, {}),
    "alien-moon-goblet": ("40F155 40F156", goblet, dict(tall=True)),
    "alien-small-moon-goblet": ("40F157", goblet, dict(tall=False)),
    "alien-window-pod": ("39F208 40F208", pod, {}),
    "alien-cupped-egg": ("44F135", cup, dict(big=False)),
    "alien-large-cupped-egg": ("44F179", cup, dict(big=True)),
    "alien-barrel-egg": ("44F177 44F178", barrel, {}),
    "alien-bell-stump": ("44F137", bell, {}),
    "alien-gloss-foot": ("44F206", knob, dict(size=0)),
    "alien-gloss-knob": ("44F204", knob, dict(size=1)),
    "alien-large-gloss-knob": ("44F205", knob, dict(size=2)),
    "alien-great-dome": (" ".join(f"44F{n}" for n in range(138, 159)), dome, {}),
    "alien-crust-stump": ("45F180", crust, dict(form="stump")),
    "alien-crust-block": ("45F181", crust, dict(form="low")),
    "alien-tall-crust-block": ("45F182", crust, dict(form="high")),
    "alien-lumpy-tusk": ("46F147 46F148 46F152 46F153", tusk, dict(high=False, lumps=True)),
    "alien-tall-tusk": ("46F149 46F150 46F151 46F154", tusk, dict(high=True, lumps=False)),
    "alien-stalked-eye": ("46F155 46F156 46F157 46F158", eye, {}),
    "alien-jointed-arm": ("45F208 45F210", arm, dict(a=(24, 21), b=(5.4, 21))),
    "alien-jointed-arm-left": ("45F209 45F211", arm, dict(a=(21, 24), b=(21, 5.4))),
    "alien-corner-arm": ("45F212 45F213 45F214 45F215", arm, dict(a=(24, 24), b=(5.6, 5.6))),
}
MODELS = {R: (lambda R=R, f=f, kw=kw: f(R, **kw), prop(tags, GUESS)) for R, (tags, f, kw) in TABLE.items()}


# ------------------------------------------------------- living wall edges
# These grow from the storey's own zero. Draw an L wall with x running out
# into the room and y along the wall. Reflect the mesh for the R wall.

class WallGrowth(Growth):
    def __init__(self, name, right):
        super().__init__(name)
        if right:
            self.xf = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
            self.mirror = True

    def at(self, p):
        return Vector((p[0] - 12, 12 - p[1], p[2] * TALL))

    def v(self, p, weight=None, mask=None):
        # A wall has the whole storey, including the two steps of floor.
        i = Mesh.v(self, p, weight, mask)
        q = self.verts[i]
        self.verts[i] = Vector((clamp(q.x, -12, 12), clamp(q.y, -12, 12), clamp(q.z, 0, 19.998 * TALL)))
        return i


# Crevices, hide, ribs and the waxy glint on them. The R sprites are much
# paler, especially on the ridges. Sets 44 and 45 differ in their highlights.
HIDES = {
    "red": (0x591810, 0xA74130, 0xD18E73, 0xFFF6BF),
    "gold": (0x47222A, 0x86502B, 0xDBAC57, 0xFFF2B2),
    "brown": (0x531C18, 0x875025, 0xB18A56, 0xFBE6A4),
    "wine": (0x310D10, 0x702523, 0xAF7844, 0xFFE990),
    "pink": (0x522343, 0x8D4B79, 0xBE94C7, 0xFFFAFF),
    "lime": (0x2F371B, 0x657332, 0xB2AE58, 0xFFF396),
    "olive": (0x30371A, 0x687338, 0xAAA574, 0xF6EEC4),
}


def wall_finish(m):
    ob = m.object()
    ob.data.set_sharp_from_angle(angle=math.radians(66))
    bake([ob], 256, occlusion=2.1, margin=3)


# Positions, heights and reach of the flutes between the two common ends.
# The artists shifted the peaks when they drew the opposite wall.
THORNS = {
    "R9": [(1, 12, 11), (4, 7, 7), (8, 10, 10), (10, 8, 8), (12, 12.6, 11),
           (13.5, 9, 8), (15, 14.4, 12), (17, 13.8, 10), (21, 8.5, 8)],
    "L9": [(1, 10, 9), (4, 10.5, 11), (7, 13, 9), (11, 12, 12), (15, 13.8, 10),
           (17, 13.4, 13), (20, 11.5, 10), (23.6, 17.8, 11)],
    "R11": [(2, 9, 8), (6, 12, 8), (8, 13, 10), (10.5, 18.6, 8), (13, 15.8, 9),
            (16, 11.6, 8), (20, 15, 10), (23.5, 16.5, 8)],
    "L11": [(1, 12, 8), (3.8, 17.4, 10), (6, 13, 9), (9, 9.6, 8), (11, 13, 11),
            (13, 12, 8), (15.4, 16.4, 9), (17, 13, 8), (19, 16.5, 10), (23, 15, 8)],
    "R12": [(1.5, 12.6, 17), (3, 9.8, 11), (6, 12, 16), (8, 10, 12), (10, 13, 17),
            (13, 8, 12), (16, 13, 16), (19, 10, 12), (22, 12, 14)],
    "L12": [(1, 11.4, 17.5), (3, 7.5, 11), (7, 13.7, 15), (10, 10, 11),
            (14.5, 15.5, 16), (17, 13, 12), (19, 15, 15), (21, 12, 11), (23, 17.6, 13)],
    "R10": [(2, 11.5, 10), (4, 10, 8), (6, 13, 11), (10, 11.8, 10), (12, 8, 7),
            (15, 12.4, 10), (18, 8, 8), (21, 9, 10), (23, 13, 9)],
    "L10": [(1, 13.4, 10), (5, 11, 8), (8, 14.2, 11), (12, 12, 8), (15, 14.8, 10),
            (18, 9.6, 8), (20, 10.5, 10), (22, 15, 9)],
}


def thorns(name, form, tone):
    right = form[0] == "R"
    m = WallGrowth(name, right)
    dark, body, rib, glint = HIDES[tone]

    def streaks(s):
        crest = s.n.attr()
        s.over(s.ramp(crest, 0.12, 0.72), rib, 0.98 if right else 0.42)
        shine = s.mul(s.ramp(crest, 0.24 if right else 0.52, 0.84), s.blot(0.5, 0.29 if right else 0.44, 0.57))
        s.over(shine, glint, 1.0 if right or form == "L11" else 0.75)
        s.over(s.ramp(crest, 0.46, 0), dark, 0.86)

    mat = hide(f"{name}.hide", body, 0.32, dark=dark, light=rib, size=0.65, depth=0.13, extra=streaks)
    peaks = [(0, 11.5, 9), *THORNS[form], (24, 11.5, 9)]
    rows = []
    for i, ((a, h, r), (b, H, R)) in enumerate(zip(peaks, peaks[1:])):
        # The blade stands nearly vertical, then rolls out into a long toe.
        for t in (0, 0.28, 0.6, 0.83, 1):
            if i and not t:
                continue
            y = lerp(a, b, t)
            furrow = sin(pi * t) ** 2
            rise = lerp(h, H, t) - 2.0 * furrow
            foot = lerp(r, R, t) - 1.9 * furrow
            edge = y == 0 or y == 24
            base = 1.7
            profile = [(0, base, 0.18), (foot, base, 0.42), (foot * 0.94, base + 0.55, 0.85)]
            for u in (0.16, 0.29, 0.45, 0.63, 0.82, 0.96, 1):
                slope = (1 - u) ** (1.7 if form.endswith("12") and not edge else 2.1)
                bulge = sin(pi * u) * (1.4 - furrow + (0 if edge else 0.52 * sin(y * 1.5 + u * 6)))
                x = 0.3 + (foot - 0.3) * slope + bulge
                profile.append((x, lerp(base, rise, u), 0.26 if edge else (1 - furrow) * (1.1 - 0.55 * u)))
            profile.append((0, rise - 0.28, 0.18))
            # The far face folds inward behind each cleft. Let it flatten
            # again at both ends so any two patches share a cross section.
            for u in (0.78, 0.52, 0.27):
                fold = 0 if edge else furrow * sin(pi * u) * (1.45 - u)
                profile.append((fold, lerp(base, rise, u), 0.12 + 0.4 * furrow))
            rows.append([m.v(m.at((x, y, z)), mask=shine) for x, z, shine in profile])
    m.grid(rows, mat, wrap=True)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)
    wall_finish(m)


def snail(name, tone):
    """A tall curled lip, a pearl tucked against it and a fleshy trailing foot."""
    m = WallGrowth(name, False)
    dark, body, rim, pale = HIDES[tone]
    if tone == "gold":
        body, rim = 0x978833, 0xD1B064
    skin = hide(f"{name}.hide", body, 0.39, dark=dark, light=rim, size=0.32, depth=0.07)
    wax = hide(f"{name}.lip.skin", rim, 0.24, dark=body, light=pale, size=0.3, depth=0.045)
    pearl = hide(f"{name}.pearl.skin", 0xDCB986, 0.19, dark=rim, light=pale, depth=0.03)
    m.limb([(1.3, 23.7, 2.1, 1.3), (2, 20, 2.05, 2.2), (2.7, 15, 2.6, 2.8),
            (3.2, 12, 3.6, 3.3), (3.8, 7, 3.4, 3.1), (5.6, 3.2, 2.6, 3.3)], 10, skin, fine=2)
    m.limb([(4.6, 3.7, 2.5, 2.8), (5.7, 2.8, 4.2, 4.1), (5, 2.6, 8, 3.4),
            (3.4, 3.8, 11, 3.1), (1.9, 4.4, 13.1, 2.1), (0.75, 2.9, 15, 0.85),
            (0.85, 2.4, 16.6, 1.28), (0.36, 0.9, 19.98, 0.34)], 11, skin, fine=2)
    m.limb([(7.9, 3, 3.4, 2.2), (8, 3.3, 5.6, 1.7), (6.9, 4, 9, 1.65),
            (4.7, 5.1, 11.8, 1.9), (2, 5.2, 13.1, 1.4)], 8, wax, fine=2)
    m.limb([(3.4, 4.6, 11.8, 1.5), (4.1, 6, 9, 1.4), (4, 7.4, 5.7, 1.85),
            (3.1, 8.8, 4.1, 1.4)], 8, skin, fine=2)
    m.ball(m.at((3.1, 11.1, 8.4)), (3.1, 4.3, 5.2), wax, 11, 7)
    m.ball(m.at((5, 11.8, 9.6)), (1.72, 2.7, 3), pearl, 10, 6)
    m.ball(m.at((7, 3.25, 2.25)), (3, 3.1, 2.8), wax, 10, 6)
    m.limb([(2, 22, 2.9, 0.45), (3.5, 17, 3.6, 0.9), (4.8, 13, 4.4, 1.5),
            (4.4, 11.3, 4.3, 0.7)], 7, wax)
    wall_finish(m)


def register_wall(build, family, tone, forms, tileset):
    for form in forms.split():
        name = f"alien-{family}-{tone}-{form.lower()}"
        tags = tileset + form
        MODELS[name] = (lambda name=name, form=form: build(name, form, tone), prop(tags, GUESS))


for tone, tileset, forms in (
    ("olive", "45", "R9 L11 R12 L10 L12 L9 R11 R10"),
    ("pink", "43", "R9 R10 R12 L11 R11 L10 L9 L12"),
    ("gold", "40", "L12 L10 R11 L9 R12 L11 R10 R9"),
    ("wine", "42", "L10 L9 R9 R12 L11 R11"),
    ("lime", "44", "L9 R12 L11 R9 L10 R10 R11"),
    ("red", "39", "L12 L10 L11"),
):
    register_wall(thorns, "thorns", tone, forms, tileset)

for tone, tags in (
    ("olive", "45L19 45R19 47L19"), ("brown", "41L19 41R19"), ("lime", "44L19 44R19"),
    ("pink", "43L19 43R19"), ("gold", "40L19 40R19"), ("red", "39L19 39R19"),
):
    name = f"alien-snail-{tone}"
    MODELS[name] = (lambda name=name, tone=tone: snail(name, tone), prop(tags, GUESS))


# The open walls share a thick selvage and a thin fringe. Paths run along
# the wall, up it and give a radius in true lengths. At each joint the strand meets
# its neighbour square on, even beside the other weave.
SELVAGE = [
    [(2, 20, 1.1), (2, 18.5, 1.8), (4, 16, 2), (3.3, 14.5, 1.7), (4, 12, 2),
     (4.7, 10, 1.5), (3.1, 8, 2.1), (3.6, 6, 1.6), (2, 3, 1.4), (2, 0, 1.1)],
    [(6, 20, 0.85), (6, 18, 1.45), (9, 16.8, 1.7), (8.1, 14.7, 1.6), (8, 13.8, 1.75)],
    [(0, 17.7, 0.53), (1.8, 19, 1.1), (6, 18, 1.8), (10, 18.9, 1.6), (11, 20, 0.9)],
    [(14, 20, 0.72), (13.8, 18, 1.75), (11.8, 18.3, 1.7), (10, 19.1, 1.3)],
    [(0, 15.4, 0.55), (2, 16, 1.45), (4, 16, 2), (8.8, 16.8, 1.5), (12, 18.2, 1.25)],
    [(0, 13.9, 0.64), (2, 12, 1.6), (4, 12, 1.4), (8, 14, 2), (12.4, 14.6, 1.55)],
    [(0, 10.5, 0.68), (2, 9, 1.9), (5.8, 10, 1.9), (8, 13.9, 1.4)],
    [(0, 8.65, 0.58), (1.5, 6, 1.4), (5, 8, 1.9), (7, 9.8, 1.8)],
    [(0, 5.5, 0.58), (2, 3, 1.6), (4.7, 2.3, 1.45), (7.7, 4, 1.7)],
    [(2, 1, 1.2), (6, 1.2, 1.3), (6, 0, 0.85)],
]
ROUND_WEB = [
    [(13.8, 18, 1.3), (15, 16.9, 1.55), (15.7, 15.4, 1.5), (12, 14.6, 1.7),
     (9.6, 12.1, 1.25), (7, 10, 1.9), (5.5, 9.4, 1.9)],
    [(15.6, 15.8, 1.4), (17.4, 14.4, 1.4), (17.7, 12.1, 1.45), (15, 10, 1.3),
     (11.3, 8.5, 1.8), (7.2, 9.9, 1.7)],
    [(11.3, 8.5, 1.5), (10, 5, 1.75), (8, 4, 1.8), (8, 2, 1.2), (6, 1, 1.45)],
    [(3, 3, 1.4), (7.8, 4.3, 1.7), (12, 5.6, 1.7), (16, 6.5, 1.8),
     (17.4, 5, 1.45), (16.8, 3.1, 1.25), (14, 1.9, 1.15), (14, 0, 0.72)],
    [(11, 0, 0.9), (10, 2.3, 0.85), (8.2, 3, 1.1)],
    [(14, 18, 1.45), (15, 18.2, 1.3), (19, 20, 0.55)],
    [(15.5, 16.2, 1.4), (19, 18, 0.9), (22, 19.4, 0.5)],
    [(24, 17.7, 0.53), (22, 19, 0.72), (18, 17, 1.1), (15.5, 16, 1.4)],
    [(24, 15.4, 0.55), (22, 16, 0.88), (17.3, 14, 1.3)],
    [(24, 13.9, 0.64), (22, 13.3, 0.8), (18, 12.2, 1.3)],
    [(24, 10.5, 0.68), (22, 10, 0.85), (18, 8.2, 1.1), (16, 6, 1.6)],
    [(24, 8.65, 0.58), (22, 7.65, 0.75), (18, 5.2, 1.3), (16.5, 4.8, 1.35)],
    [(24, 5.5, 0.58), (22, 5, 0.7), (19.2, 3.5, 1.1), (16.7, 3, 1.2)],
    [(19, 0, 0.55), (19.5, 2, 0.85), (19, 4, 1.2)],
]
CROSS_WEB = [
    [(13.8, 18, 1.5), (10.5, 16.3, 1.5), (8, 14, 1.4), (10.5, 13.3, 1.45),
     (14, 13.9, 1.8), (17, 14.6, 1.6), (20.3, 16, 1.3)],
    [(6, 10, 1.7), (11, 12.7, 1.4), (12.5, 10, 1.25), (16, 10.3, 1.65),
     (19, 11.7, 1.5), (19, 14.8, 1.45)],
    [(6, 9, 1.8), (10, 8.6, 1.6), (12.6, 10, 1.55)],
    [(4, 5.8, 1.5), (8, 5.5, 1.65), (10, 8.7, 1.4), (14, 7, 1.55),
     (17.4, 7, 1.6), (19.8, 10.2, 1.65), (19, 12, 1.6)],
    [(11, 0, 0.9), (10.1, 1.6, 1.1), (7.4, 3.6, 1.1), (6, 5.4, 1.3)],
    [(14, 0, 0.72), (14, 2, 1.5), (14, 3.5, 1.4), (15, 5, 1.25), (17, 7, 1.35)],
    [(24, 17.7, 0.53), (20.2, 18.4, 0.8), (16, 18, 1.66), (13.8, 18, 1.5)],
    [(19, 20, 0.55), (19, 18.3, 0.92)],
    [(24, 15.4, 0.55), (22, 16, 1), (18, 16, 1.3), (16, 18, 1.4)],
    [(24, 13.9, 0.64), (22, 13.3, 1), (18.5, 12, 1.6)],
    [(24, 10.5, 0.68), (22, 10, 1), (18, 10, 1.5)],
    [(24, 8.65, 0.58), (22, 7.8, 0.9), (17, 7, 1.4)],
    [(24, 5.5, 0.58), (21, 4.8, 1), (17.8, 4.4, 1.8), (14, 4.6, 1.4)],
    [(19, 0, 0.55), (17.5, 2.8, 1.1), (14, 2, 1.5)],
]


def lattice(name, form, tone):
    m = WallGrowth(name, form[0] == "R")
    mat = hide(f"{name}.hide", 0x94603D if tone == "brown" else 0x805E4C, 0.45,
               dark=0x3D1313, light=0xB99463, size=0.6, depth=0.11, amount=0.8)
    # A flattened hexagonal section keeps light on the narrowest threads.
    for path in SELVAGE + (CROSS_WEB if form == "R28" else ROUND_WEB):
        rings = []
        for i, (y, z, r) in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            angle = math.atan2((b[1] - a[1]) * TALL, b[0] - a[0])
            if y == 0 or y == 24:
                angle = 0 if b[0] > a[0] else pi
            elif z == 0 or z == 20:
                angle = pi / 2 if b[1] > a[1] else -pi / 2
            ring = []
            for j in range(6):
                t = j * TAU / 6
                w = r * sin(t)
                ring.append((0.73 + min(0.7, r * 0.61) * cos(t), y - w * sin(angle), z + w * cos(angle) / TALL))
            rings.append(ring)
        m.skin(rings, mat)
    wall_finish(m)


register_wall(lattice, "lattice", "brown", "R29 R28", "41")
register_wall(lattice, "lattice", "wine", "L28", "42")


def fringe(name, form, tone):
    """A wall ending in an arch, with a fan of roots at the sill."""
    right = form == "R8"
    m = WallGrowth(name, right)
    dark, body, rib, glint = HIDES[tone]

    def bloom(s):
        low = s.ramp(s.z, 17, 4)
        s.over(s.mul(low, s.blot(0.45, 0.32, 0.67)), rib, 0.9)
        s.over(s.mul(low, s.ramp(s.n.attr(), 0.15, 0.86)), glint, 0.94 if right else 0.42)

    mat = hide(f"{name}.hide", body if right else 0x485124, 0.58, dark=dark, light=rib,
               size=0.72, grain=1.2, depth=0.21, amount=0.8, extra=bloom)
    arch = [(0, 20), (6, 20), (11, 18.9), (15, 17), (19, 14), (22, 12), (24, 7.5)]
    rows = []
    for i in range(49):
        y = i / 2
        high, = curve(arch, y)
        wave = (0.5 + 0.5 * cos(y * 1.72 + 0.6 * sin(y * 0.91))) ** 1.4
        foot = 7.4 + 4.6 * wave + 0.7 * sin(y * 3.7)
        spread = smoothstep(0, 5, y)
        foot = lerp(8.9 if right else 7.4, foot, spread)
        base = 2.05 if right else 0.85
        profile = [(0, base, 0), (foot, base, 0.2), (foot * 0.94, base + 0.65, wave)]
        for t in (0.15, 0.28, 0.41, 0.57, 0.74, 0.9, 1):
            z = lerp(base, high, t)
            x = 1.15 + 0.56 * sin(1.3 * y + 5 * t) + (foot - 1.6) * (1 - t) ** 4
            x = lerp(0.4 + (foot - 0.4) * (1 - t) ** 8, x, spread)
            profile.append((x, z, wave))
        profile.append((0, high, 0.1))
        for t in (0.7, 0.45, 0.23):
            profile.append((0.42 * wave * spread, lerp(base, high, t), 0.2))
        rows.append([m.v(m.at((x, y, z)), mask=k) for x, z, k in profile])
    m.grid(rows, mat, wrap=True)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)
    wall_finish(m)


register_wall(fringe, "fringe", "olive", "L7 R8", "46")
register_wall(fringe, "fringe", "lime", "L7", "44")


# Each sac hangs through the floor. Its two halves use the very same
# equator. Heights are relative to the joint, width is along the wall.
SACS = {
    "L": [(-12.5, 11, 1, 0.55), (-11, 10, 5.4, 3), (-8, 11, 8.5, 3.6), (-4, 14, 10, 4),
          (0, 13.5, 10.5, 1.35), (3, 13.7, 10.3, 4), (6, 12, 11.8, 4.5), (9, 12, 10.5, 4),
          (12, 14, 7, 2.9), (14, 17, 3, 1.6), (15.5, 18, 0.6, 0.4)],
    "R": [(-18.5, 19, 2, 1.3), (-17.5, 16, 6.8, 3), (-16, 15.6, 8.2, 3.8), (-12, 16, 8, 3.9),
          (-8, 16.5, 7.5, 4.2), (-4, 15, 8.6, 3.5), (0, 12, 8, 1.1), (2, 12, 8.4, 4),
          (4, 12, 8.7, 4.2), (7, 14, 6.5, 3.1), (11, 14, 7.6, 3.4), (14, 11, 6, 3.2), (16, 8, 4.8, 2), (17, 6, 1, 0.6)],
}


def sac(name, form, tone):
    right, upper = form[0] == "R", form.endswith("24")
    m = WallGrowth(name, right)
    dark, body, rib, glint = HIDES[tone]

    def glaze(s):
        s.over(s.ramp(s.n.attr(), 0.1, 0.71), rib, 0.88)
        s.over(s.ramp(s.n.attr(), 0.6, 1), glint, 0.92 if right or upper else 0.52)

    mat = hide(f"{name}.hide", body, 0.34, dark=dark, light=rib, size=0.65, depth=0.18, extra=glaze)
    keys = SACS[form[0]]
    low, high = (0, keys[-1][0]) if upper else (keys[0][0], 0)
    rows = []
    for i in range(round(2 * low), round(2 * high) + 1):
        z = i / 2
        y, wide, deep = curve(keys, z)
        row = []
        for j in range(16):
            a = -TAU * j / 16
            bulge = 0.5 + 0.5 * cos(z * 2.5 + 1.3 * sin(a) + 0.4 * sin(3 * a))
            x = deep * (0.85 + 0.15 * bulge) * (1 + cos(a)) / 2
            along = y + wide * (0.95 + 0.05 * bulge) * sin(a)
            k = max(0, cos(a + 0.1)) ** 3 * (0.25 + 0.75 * bulge)
            row.append(m.v(m.at((x, along, z if upper else z + 20)), mask=k))
        rows.append(row)
    m.grid(rows, mat, wrap=True)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)
    # Short hooks peeling off the sides of the upper lip.
    if upper:
        if right:
            m.limb([(2, 9, 15, 2), (1.6, 4, 14, 1.6), (1, 3.7, 12, 1.85), (1, 3.2, 7, 0.48)], 7, mat)
        else:
            for y, z, reach in ((17, 14, 22), (18, 12, 24), (20, 9, 24), (19, 6, 24)):
                m.limb([(1.5, y, z, 1.5), (1.1, reach - 1.5, z + 0.6, 1.1), (0.6, reach, z + 2, 0.18)], 6, mat)
    wall_finish(m)


def bud(name, form, tone):
    right = form == "R23"
    m = WallGrowth(name, right)
    dark, body, rib, glint = HIDES[tone]
    hide_mat = hide(f"{name}.hide", 0x591923, 0.52, dark=dark, light=body, size=0.62, depth=0.18)
    red = hide(f"{name}.wart.hide", body, 0.35, dark=dark, light=rib, depth=0.1)
    gold = hide(f"{name}.knob.skin", rib, 0.18, dark=body, light=glint, depth=0.05)
    if right:
        # The two knobs of alien_wall_growths.warts, here in wine-red
        # crust. The small warts sit around the perimeter of each lobe.
        lobes = [(14.5, 14.25, 6.3), (15.2, 11.6, 6.8), (19.9, 7.5, 5.5), (11.3, 7.6, 4.9)]
        for i, (y, z, r) in enumerate(lobes):
            m.ball(m.at((1.8, y, z)), (1.8, r, r), hide_mat, 9, 5)
            for j in range(7):
                a = (j + 0.3 * i) * TAU / 7
                m.orb((1.65 + sin(4 * a), y + r * cos(a), z + r * sin(a) / TALL), 1.55 + 0.35 * sin(5 * a), red, 6, 4)
        for y, z, r in ((15, 14.6, 3.3), (20, 8.1, 2.7)):
            m.orb((4.45, y, z), r, gold, 10, 6)
    else:
        # An eye held by a loop of sinew. Below it, the cord branches.
        m.ball(m.at((2.2, 10.6, 16.9)), (2.2, 5.8, 4.9), red, 12, 7)
        m.ball(m.at((4.3, 11.8, 18)), (1.9, 3.3, 2.5), gold, 10, 6)
        m.limb([(1.5, 10, 16, 2), (1.7, 15, 16, 1.85), (1.4, 17, 13.5, 1.7),
                (1.4, 15, 11, 1.3), (1, 9, 9.3, 1.1), (1, 4, 10.2, 1.25),
                (1, 2.5, 13.5, 1.1), (1.5, 5, 16, 1.7)], 7, hide_mat, fine=2)
        m.limb([(1, 6, 16, 1.8), (1, 4, 19, 1.2), (0.5, 1, 19.9, 0.35)], 7, hide_mat)
        m.limb([(1.2, 9, 9.4, 1), (1.5, 10, 7, 1.2), (1.5, 11, 5.7, 2)], 7, hide_mat)
        for j, (y, z) in enumerate(((3, 4), (3, 7), (6, 1.5), (9, 2), (15, 4),
                                    (16, 8), (21, 8), (12, 3), (5, 6))):
            m.limb([(2, 11, 5.6, 1.8), (2.2, (11 + y) / 2, (6 + z) / 2 + sin(j), 1.5),
                    (1.4, y, z, 0.4)], 6, red if j % 3 == 0 else hide_mat)
        m.orb((3, 11, 5.8), 2.4, red, 9, 5)
    wall_finish(m)


register_wall(sac, "sac", "wine", "L24 L25 R24 R25", "42")
register_wall(bud, "bud", "wine", "L23 R23", "42")
