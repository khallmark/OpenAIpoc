"""The larger alien growths. Several stand in two or more tiles and floors.
Where a floor cuts one, the share of each floor is closed. The sprites show
only the sides that face the map's camera, so the far sides repeat them."""

from alien_growth_parts import *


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
    glow = lamp(f"{R}.window.glow", 0xDCE840, 0.6)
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
