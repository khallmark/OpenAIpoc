"""Hand-held instruments with rubber grips and green or black housings:
Multi-Tracker (W30), Alien Detector (W40) and Mind Shield (W38)."""

from item_parts import *

USES = ["item_parts.py"]


def concertina(m, look, z0, z1, r, folds, sides=12):
    """Ribbed rubber sleeve with a flared collar at its foot."""
    h = z1 - z0
    rows = [(z0, r * 0.7), (z0 + h * 0.10, r * 1.45), (z0 + h * 0.14, r * 1.45), (z0 + h * 0.26, r * 0.86)]
    for k in range(folds):
        a = z0 + h * lerp(0.26, 0.97, k / folds)
        d = h * 0.71 / folds
        rows += [(a + d * 0.45, r * 1.16), (a + d * 0.62, r * 1.16), (a + d, r * 0.86)]
    m.lathe(rows, look.rubber, axis="z", sides=sides)


def tracker():
    look = Look("multi-tracker")
    m = begin("tracker", 0.0236, (0, 0, 100))
    # Held leaning ahead with the screen towards the reader, as in the sprites.
    m.xf = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.radians(-25), 4, "X") @ m.xf
    m.lathe([(0, 0), (3, 9), (10, 14), (30, 15)], look.new("tip.trim", 0x8A8C90, 0.35, 0.4), axis="z", sides=12, caps=False)
    concertina(m, look, 24, 156, 23, 6)
    # Squared housing, cut on a slope for the screen.
    n = 20
    slope = lambda y: lerp(186, 250, (y + 38) / 76)

    def ring(rx, ry, z=None, lift=0):
        row = []
        for i in range(n):
            a = i * TAU / n
            u, w = cos(a), sin(a)
            s = (u**4 + w**4) ** -0.25 * 0.94
            y = w * s * ry
            row.append((u * s * rx, y, slope(y) + lift if z is None else z))
        return row

    loft(m, look.jade, [ring(24, 24, 150), ring(31, 32, 162), ring(37, 38, 178), ring(38, 39), ring(35, 36, None, 3)], caps=(True, False))
    loft(m, look.steel, [ring(35, 36, None, 3), ring(33, 34, None, 5), ring(30, 31, None, 4)], caps=(False, False))
    loft(m, look.new("screen.visor", 0x0C0E10, 0.28, 0.0), [ring(30.5, 31.5, None, 2), ring(30, 31, None, 4)], caps=(False, True))
    m.lathe([(-36, 13), (-44, 12), (-44, 12), (-44, 7), (-56, 6), (-58, 0)], look.chrome, axis="x", at=(0, 6, 196), sides=12, caps=False)
    strap(m, look.chrome, [(-52, 6, 190), (-52, 9, 240), (-52, 13, 290), (-52, 17, 338)], (0, 1, 0), lambda t: lerp(10, 5, t), 3)
    done(m.object())


def detector():
    look = Look("alien-detector")
    jade, steel = look.jade, look.steel
    m = begin("detector", 0.0082, (0, 80, -65))
    m.box((-60, -80, 0), (60, 72, 260), jade, 12)
    # Two arms splay back to hold the eyepiece.
    for s in (-1, 1):
        a = [(18, 20), (66, 20), (112, 250), (62, 262)]
        outline = [(s * x, y) for x, y in a]
        m.prism(outline if s > 0 else outline[::-1], 126, 238, jade, axis="z", bevel=9)
    m.lathe([(150, 44), (222, 50), (240, 50)], look.black, at=(0, 0, 182), sides=16)
    m.lathe([(236, 48), (258, 42), (274, 26), (280, 0)], look.new("lens.visor", 0x101216, 0.08, 0.2), at=(0, 0, 182), sides=16, caps=False)
    m.box((-30, 60, 236), (30, 150, 262), jade, 6)
    m.prism([(-58, -58), (-128, -84), (-128, -100), (128, -100), (128, -84), (58, -58)], 156, 168, steel, axis="z", bevel=2)
    for z in (236, 140, 56):
        m.prism([(-74, z), (-112, z - 44), (-106, z - 52), (-74, z - 40)], -24, 24, steel, axis="x", bevel=2)
    m.box((-34, -86, 84), (34, -70, 100), look.void, 1)
    path = [(0, 22, 26), (0, 44, -10), (0, 74, -58), (0, 98, -100), (0, 114, -134)]
    m.tube(path[:2], 40, steel, sides=14)
    m.tube([path[1], (0, 60, -34), path[2], (0, 88, -80), path[3], (0, 108, -124)], lambda t: 36 + 3 * sin(t * TAU), look.rubber, sides=14)
    m.tube([(0, 106, -122), (0, 110, -130), (0, 114, -138)], 41, steel, sides=14)
    done(m.object())


def shield():
    look = Look("mind-shield")
    chrome, black, red = look.chrome, look.black, look.new("bar.paint", 0xD81A14, 0.3, 0.05, vary=(0xA80C0A, 1.4, 0.5), grime=(0x2A0404, 0.5))
    m = begin("shield", 0.0100, (0, 0, -90))
    # Drum-shaped hull, half a disc from the side.
    arc = [(210 * cos(a), -20 + 280 * sin(a)) for a in [math.radians(d) for d in range(180, 361, 18)]]
    m.prism([*arc, (150, 30), (-150, 30)], -56, 74, look.new("hull.paint", 0x6A0C0C, 0.36, 0.2, vary=(0x3A0404, 1.4, 0.7), grime=(0x0C0202, 0.7), wear=(0xB04040, 0.4)), axis="x", bevel=0)
    m.prism([(y * 0.86, -20 + (z + 20) * 0.9) for y, z in arc] + [(130, 40), (-130, 40)], -66, 84, look.gunmetal, axis="x", bevel=0)
    # Scanner barrel across the top, with eight bright rails and a dark lens.
    with moved(m, (0, -40, 12)):
        m.lathe([(-150, 62), (-146, 68), (96, 68), (96, 68), (100, 76), (138, 76), (146, 70)], black, axis="x", sides=16)
        m.lathe([(144, 66), (150, 58), (150, 58), (162, 40), (166, 0)], look.new("lens.visor", 0x1A1E26, 0.07, 0.3), axis="x", sides=16, caps=False)
        for k in range(8):
            with moved(m, (45 * k + 22, "X"), (0, 0, 74)):
                m.box((-158, -13, -8), (92, 13, 8), chrome, 0)
    # Front panel with two knobs, and the red bar beside it.
    m.box((-70, -258, -190), (76, -150, -42), chrome, 6)
    for x in (-32, 52):
        m.lathe([(-256, 9), (-272, 9)], chrome, at=(x, 0, -112), sides=8)
        m.lathe([(-270, 22), (-272, 25), (-294, 25), (-298, 20)], black, at=(x, 0, -112), sides=10)
    m.lathe([(-52, 26), (-20, 30)], look.gunmetal, axis="z", at=(30, -170, 0), sides=12)
    m.prism([(-138, -262), (-86, -262), (-74, -240), (-86, -200), (-138, -200), (-150, -240)], -320, -58, red, axis="z", bevel=3)
    m.prism([(110, 40), (220, -10), (240, -90), (150, -120)], 60, 100, red, axis="x", bevel=4)
    # Two steering handles rise behind, joined by a hoop.
    for s in (-1, 1):
        m.tube([(s * 40, -150, -262), (s * 80, -40, -290), (s * 130, 60, -262), (s * 180, 150, -190), (s * 212, 200, -110), (s * 222, 214, -40)], 10, chrome, sides=6)
        with moved(m, (s * 222, 216, -50)):
            concertina(m, look, 0, 116, 23, 4, 8)
            m.lathe([(112, 14), (134, 14), (142, 9), (145, 0)], look.new("tip.trim", 0xB8BAC2, 0.3, 0.4), axis="z", sides=10, caps=False)
        m.ball((s * 148, 92, -238), 15, chrome, sides=8, rings=5)
        for k in range(3):
            m.ball((s * 90 if s > 0 else -72, 60 + 45 * k, -40 - 50 * k), 14, black, sides=6, rings=4)
    m.tube([(-148, 92, -238), (-110, 170, -214), (0, 206, -200), (110, 170, -214), (148, 92, -238)], 9, chrome, sides=6, caps=False)
    done(m.object(), (-2.22, 2.16, 0.95))


MODELS = {
    "multi-tracker": entry(tracker, "MULTI-TRACKER", "back of the housing"),
    "alien-detector": entry(detector, "ALIEN_DETECTOR", "far arm", "underside"),
    "mind-shield": entry(shield, "MIND_SHIELD", "back of the hull", "far handle, partly cut off by the plate"),
}
