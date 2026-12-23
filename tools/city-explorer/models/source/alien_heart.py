"""The heart of the alien sleeping chamber, five by five tiles and three floors
high. A flesh column with a swollen crown stands on ribs; eight pads ring its
foot and eight jointed arms reach out from its middle. The sprites show the
sides that face the map's camera, and pink flesh where a floor cuts the column."""

from alien_growth_parts import *

R = "alien-heart"
C = 60


def arm(m, a, near, far, z, mats):
    """One jointed arm: a pink upper part, a pale elbow and a long claw."""
    pink, bone, white, hook = mats
    c, s = cos(a), sin(a)

    def p(r, h, w, side=0.0):
        return C + r * c - side * s, C + r * s + side * c, z + h, w
    m.limb([p(near, 14.4, 1.2), p(lerp(near, far, 0.25), 15.4, 1.5), p(lerp(near, far, 0.6), 16.6, 1.15), p(far - 2.4, 18.0, 1.3)], 8, pink)
    m.limb([p(far - 2.8, 18.0, 0.9), p(far - 1.4, 18.4, 1.6), p(far, 17.5, 1.7), p(far + 1.0, 14.8, 1.4), p(far + 1.5, 11.0, 1.1)], 8, bone, ends=(True, False))
    m.limb([p(far + 1.5, 11.2, 1.12), p(far + 1.5, 6.6, 0.75), p(far + 1.0, 1.6, 0.08)], 7, white)
    for side in (-1, 0, 1):
        m.limb([p(near + 1.5, 14.6, 0.75, side * 0.6), p(near + 0.9, 13.0, 0.55, side * 1.9), p(near + 0.6, 10.6, 0.08, side * 2.3)], 5, hook)


def square(a):
    """Rounds a circle out towards the corners of its tile."""
    return (abs(cos(a)) ** 5 + abs(sin(a)) ** 5) ** -0.2


def notch(p, flip):
    """Keeps a pad out of the empty tile whose corner it passes."""
    x, y, *rest = (p[1], p[0], *p[2:]) if flip else p
    over = max(0.0, min(x - 23.9, y - 71.9))
    x, y = x - over, y - over
    return (y, x, *rest) if flip else (x, y, *rest)


def pad(m, start, end, z, wide, mats, box=None):
    """A stalk that swells into a thick flat pad lying on the floor."""
    skin, under = mats
    (x, y), (X, Y) = start, end
    rows = ((0.0, 0.14, 13.0), (0.12, 0.20, 9.6), (0.25, 0.36, 7.4), (0.40, 0.66, 6.4), (0.58, 0.94, 6.0), (0.75, 1.0, 5.9), (0.88, 0.84, 5.6), (0.96, 0.52, 5.2), (1.0, 0.08, 4.8))
    long = math.hypot(X - x, Y - y)
    d = ((X - x) / long, (Y - y) / long)
    rings = []
    for t, w, h in rows:
        ring = []
        for j in range(14):
            a = j * TAU / 14
            u = cos(a) * w * wide
            thick = min(w * wide * 0.62, 3.1)
            top = sin(a) * thick / TALL * (1.0 if sin(a) > 0 else 0.9)
            ring.append((x + (X - x) * t - d[1] * u, y + (Y - y) * t + d[0] * u, max(2.05, z - 6 + h + top)))
        rings.append(ring[::-1])
    if box:
        rings = [[(clamp(px, box[0], box[2]), clamp(py, box[1], box[3]), pz) for px, py, pz in ring] for ring in rings]
    m.skin(rings, lambda b, j: skin)


def heart():
    mats = {
        "flesh": hide(f"{R}.flesh.skin", 0xC02A7C, 0.32, dark=0x5A0E30, light=0xEE66B4, size=0.30, net_size=0.30, vein=0x8A1450, net_wide=0.10, net_high=0.9, spots=(0x3A0820, 0.42, 0.75), depth=0.35),
        "crown": hide(f"{R}.crown.skin", 0xD42E92, 0.26, dark=0x8E1454, light=0xFF9AD6, size=0.24, depth=0.25),
        "lip": hide(f"{R}.lip.hide", 0x8A2A1C, 0.40, dark=0x4C120C, light=0xC85A30, size=0.6, depth=0.25),
        "cut": hide(f"{R}.cut.gill", 0xF07CC0, 0.38, dark=0xC03A88, light=0xFFC0E4, size=0.35, vein=0x9A1E60, net_size=0.35, net_wide=0.06, net_high=0.4, depth=0.15),
        "root": hide(f"{R}.root.hide", 0xA8A26A, 0.36, dark=0x3A3618, light=0xE6E0B4, size=0.35, folds=(0.8, 0.5), depth=0.22, shade=(7, 0, 0x5A5A28)),
        "dark": hide(f"{R}.dark.hide", 0x2A0C16, 0.55, dark=0x100408, light=0x5C1830, size=0.4, depth=0.25),
        "pad": hide(f"{R}.pad.skin", 0xA8644A, 0.40, dark=0x7A3426, light=0xE4C08C, size=0.42, spots=(0xE6CC9A, 0.55, 0.6), grain=1.6, depth=0.22, amount=0.7),
        "pink": hide(f"{R}.arm.gill", 0xE27AC4, 0.30, dark=0x9C3C84, light=0xFFC4EC, size=0.5, depth=0.1),
        "bone": hide(f"{R}.elbow.claw", 0xD8C488, 0.34, dark=0x9A8440, light=0xF6EDC8, size=0.4, depth=0.08),
        "white": hide(f"{R}.tip.claw", 0xF0EEE4, 0.28, dark=0xC8C2A8, light=0xFFFFFF, size=0.4, depth=0.05),
        "hook": hide(f"{R}.hook.claw", 0x3C343C, 0.35, depth=0.05),
    }
    M = mats
    m = Growth(R, (5, 5, 3))
    at = (C, C)
    # Each floor's share is closed, so a cut between floors shows flesh.
    m.growth([(1.6, 15.0), (2.4, 14.6), (4, 12.6), (6, 10.2), (8.5, 8.4), (14, 7.8), (19.9, 7.8)], 26, lambda b, j: M["cut"] if j < 0 and b > 0 else M["dark"], at=at, lobes=lambda a, i: 1 + 0.05 * cos(8 * a + i), smooth=2, ends=(False, True))
    m.growth([(20, 7.8), (26, 8.2), (28.4, 8.8), (29.4, 10.6), (31.4, 11.5), (35, 11.5), (38, 11.2), (39.94, 11.2)], 30, lambda b, j: M["cut"] if j < 0 else M["dark"] if b < 4 else M["flesh"], at=at,
             lobes=lambda a, i: square(a) ** min(1, i / 4) * (1 + (0.035 * sin(5 * a + i * 1.8) + 0.025 * sin(8 * a - i * 2.1)) * (1 if i > 1.5 and i < 6.5 else 0)), smooth=2, ends=(False, True))
    m.growth([(39.95, 11.2), (43, 11.2), (47, 11.3), (49.6, 11.4)], 30, M["flesh"], at=at, lobes=lambda a, i: square(a) * (1 + (0.03 * sin(5 * a + i * 1.8) + 0.02 * sin(8 * a - i * 2.1)) * (1 if i > 0.4 else 0)), smooth=2, ends=(False, False))
    m.growth([(49.0, 10.6), (49.2, 11.7), (50.4, 11.95), (51.8, 11.95), (52.6, 11.4)], 30, M["lip"], at=at, lobes=lambda a, i: square(a), ends=(False, False))
    # The crown is pleated from its rim to a dimple at the top.
    m.growth([(51.4, 11.5), (53.2, 11.9), (55.2, 11.4), (56.9, 9.8), (58.2, 7.2), (58.9, 4.0), (59.1, 0.05)], 42, M["crown"], at=at,
             lobes=lambda a, i: square(a) * (1 + 0.05 * cos(14 * a) * min(1, i) * (1 if i < 5 else 0)), ends=(False, False))
    # Thick roots carry the column, with thinner ones between them.
    for i in range(4):
        a = i * TAU / 4
        c, s = cos(a), sin(a)

        def p(r, z, w, side=0.0):
            return C + r * c - side * s, C + r * s + side * c, z, w
        m.limb([p(12.6, 1.9, 3.0), p(11.2, 6, 2.5), p(10.0, 12, 2.5), p(9.4, 18, 2.4), p(9.2, 24, 2.2), p(9.4, 30.5, 1.6)], 9, M["root"], ends=(False, False))
        for side in (-5.6, 5.6):
            m.limb([p(15.6, 1.8, 1.9, side * 1.12), p(14.6, 5, 1.35, side), p(13.6, 12, 1.25, side * 0.92), p(12.2, 20, 1.15, side * 0.8), p(9.6, 27.5, 0.7, side * 0.6)], 7, M["root"], ends=(False, True))
        for d in (-0.2, 0.2):
            b = a + TAU / 8 + d
            q = lambda r, z, w: (C + r * cos(b), C + r * sin(b), z, w)
            m.limb([q(13.4, 1.8, 1.5), q(11.0, 6, 1.15), q(9.6, 14, 1.1), q(9.4, 24, 1.1), q(10.0, 31.5, 0.9)], 6, M["root"], ends=(False, False))
    P = (M["pad"], M["root"])
    pad(m, (72, 60), (116, 60), 6.2, 6.6, P)
    pad(m, (60, 72), (60, 116), 6.2, 6.6, P)
    pad(m, (68, 68), (93, 93), 6.2, 8.2, P, (48.1, 48.1, 95.9, 95.9))
    pad(m, (52, 52), (8, 8), 6.2, 8.4, P)
    for flip in (False, True):
        for a, b, w in (((48, 57), (3.5, 55), 6.4), ((50, 69), (4.5, 88.5), 6.4)):
            m.at = lambda p, flip=flip: Growth.at(m, notch(p, flip))
            pad(m, a[::-1] if flip else a, b[::-1] if flip else b, 6.2, w, P)
    del m.at
    A = (M["pink"], M["bone"], M["white"], M["hook"])
    for i in range(4):
        arm(m, i * TAU / 4, 9.5, 32.5, 20, A)
        arm(m, (i + 0.5) * TAU / 4, 9.0, 46.0, 20, A)
    finish(m, 1024)


MODELS = {R: (heart, prop("43F180 43F181 43F182 43F183 43F184 43F185 43F186 43F187 43F188 43F189 43F190 43F191 43F204 43F205 43F206 43F207 43F208 43F209 43F210 43F211 43F212 43F213 43F214 43F215",
                          ["the far side repeats the near one", "the dark middle of the column behind its roots"]))}
