"""The marble bust of the offices, the Megapol headquarters and the Temple, 06F3.

A classical head on draped shoulders, carved as one skin, on a turned wooden
socle. Heights are true lengths above the socle. The face looks along +y."""

from statue_parts import *

SOCLE = 2.5 * T
# [height, half width, front, back]
BODY = [(0, 4.6, 3.6, 3.3), (1, 6.4, 4.3, 3.8), (2.4, 7.7, 4.7, 4.1), (3.6, 8.1, 4.6, 4.2), (4.6, 7.6, 4.2, 4.2), (5.6, 5.6, 3.6, 4), (6.4, 3.9, 3, 3.7), (7.2, 3.2, 2.7, 3.5),
        (8.2, 3.1, 2.7, 3.6), (9, 3.4, 3.5, 3.9), (9.8, 3.8, 4.3, 4.3), (10.8, 4.1, 4.6, 4.7), (12, 4.4, 4.7, 5.1), (13, 4.7, 4.8, 5.6), (14.3, 4.9, 4.8, 5.9), (15.5, 5, 4.8, 6.1),
        (16.5, 5.1, 4.9, 6.2), (17.9, 5.1, 4.9, 6.3), (19, 5.3, 4.9, 6.5), (20.3, 5.1, 4.6, 6.2), (21.2, 4.6, 4.2, 5.6), (21.9, 3.8, 3.4, 4.6), (22.4, 2.6, 2.4, 3.2), (22.7, 1.3, 1.2, 1.6), (22.8, .2, .2, .2)]
# Rings crowd together at the face.
ROWS = [0, .9, 1.8, 2.7, 3.6, 4.5, 5.3, 6, 6.6, 7.3, 8, 8.6, 9.1, 9.5, 9.9, 10.3, 10.7, 11.05, 11.35, 11.65, 11.95, 12.25, 12.55, 12.85,
        13.15, 13.45, 13.8, 14.15, 14.5, 14.9, 15.3, 15.7, 16.1, 16.5, 16.9, 17.4, 17.9, 18.5, 19.1, 19.7, 20.3, 20.9, 21.5, 22, 22.4, 22.8]
# Forms of the face pushed forward: [across, height, spread across, spread up, depth]. Paired forms mirror.
FACE = [(0, 16.4, 2.6, .5, .5), (1.7, 15.45, .85, .55, -.5), (1.7, 15.35, .5, .3, .3), (2.7, 14.3, 1, .8, .3), (1.5, 12.6, .8, .9, -.2),
        (0, 12.25, .85, .3, .42), (0, 11.85, 1.1, .15, -.1), (0, 11.5, .75, .28, .36), (0, 11, .8, .3, -.2), (0, 10.15, 1.15, .6, .55)]
# The nose: its rise from the face and its width, from below the tip to the root.
NOSE = [(12.3, 0, .8), (12.65, .7, .85), (13.05, 1.75, .8), (13.6, 1.7, .65), (14.6, 1.1, .5), (15.6, .5, .45), (16.4, 0, .45)]
# The hairline: where curls start at each angle from the front, in degrees.
HAIRLINE = [(0, 18.3), (30, 18.1), (55, 17), (75, 16.2), (95, 15.8), (120, 13), (150, 11), (180, 10.4)]
SIDES = 32


def ramp(a, b, v):
    return max(0.0, min(1.0, (v - a) / (b - a)))


def along(table, v):
    """Eased between the rows on either side."""
    i = next((i for i, row in enumerate(table) if row[0] > v), len(table) - 1)
    i = max(1, i)
    a, b = table[i - 1], table[i]
    t = ramp(a[0], b[0], v)
    t = t * t * (3 - 2 * t)
    return [lerp(p, q, t) for p, q in zip(a, b)]


def through(table, v):
    """A smooth curve through the rows."""
    n = len(table) - 1
    i = next((i for i, row in enumerate(table) if row[0] > v), n)
    i = max(1, i)
    a, b, c, d = (table[max(0, min(n, j))] for j in (i - 2, i - 1, i, i + 1))
    t = ramp(b[0], c[0], v)
    return [x + t / 2 * (c[k] - a[k] + t * (2 * a[k] - 5 * x + 4 * c[k] - d[k] + t * (3 * x - a[k] - 3 * c[k] + d[k]))) for k, x in enumerate(b)]


def ring(h):
    _, w, front, back = through(BODY, h)
    shape = lerp(1, .82, ramp(7, 9, h))
    _, rise, width = along(NOSE, h)
    out = []
    for j in range(SIDES):
        u = j / SIDES * TAU
        a = u - .45 * sin(u)
        c, s = cos(a), sin(a)
        deg = math.degrees(abs(a - TAU if a > pi else a))
        x = w * math.copysign(abs(s) ** shape, s)
        y = (front if c > 0 else back) * math.copysign(abs(c) ** shape, c)
        ahead = max(0, c) ** 2
        push = ahead * (sum(d * math.exp(-(((abs(x) - x0) / sx) ** 2) - ((h - h0) / sh) ** 2) for x0, h0, sx, sh, d in FACE) + rise * math.exp(-((x / width) ** 2)))
        # Thick hair in curly locks, down to a wavy hairline.
        start = along(HAIRLINE, deg)[1] + .35 * sin(a * 9)
        push += ramp(start - .3, start + .3, h) * (.3 + .3 * sin(a * 8 + h * 1.3) * sin(h * 2 - a * 3.5))
        # Folds of a cloak run across the chest and over the shoulders, ending in a rolled edge round the neck.
        slant = x * .75 - (h - 3) * .9
        cloth = (1 - ramp(5.4, 6.4, h)) * lerp(.5, 1, ramp(-.3, .3, c))
        push += cloth * (.18 * sin(2.3 * slant) + .4 * math.exp(-(((slant + 1.6) / .5) ** 2))) + .3 * math.exp(-(((h - 6.1) / .35) ** 2))
        r = math.hypot(x, y) or 1
        out.append((x * (1 + push / r), y * (1 + push / r), SOCLE + h))
    return out


def veined(n, c, r):
    """Grey clouds and a few thin darker veins."""
    cloud = n.noise(0.22, 4, None, 0.6, 1.2)
    c = n.mix(n.math("MULTIPLY", n.ramp(cloud, 0.4, 0.75), 0.5), c, rgb(0x868A8C))
    vein = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(0.13, 3, None, 0.5, 2.5), 0.5))
    c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(vein, 0.0, 0.02)), 0.45), c, rgb(0x6E7274))
    return c, r, None


def bust():
    R = "marble-bust"
    marble = coat(f"{R}.marble.plate", 0xB2B2AE, 0.3, grime=(0x44484A, 0.7), bevel=0.1, custom=veined, grime_size=1.3)
    wood = coat(f"{R}.socle.paint", 0x9A6A40, 0.3, vary=(0x5A3418, 0.5, 0.6), wear=(0xD0A060, 0.5), grime=(0x3A2010, 0.5), bevel=0.12)
    m = Prop()
    # A turned socle: a plinth, a torus, a cavetto and a small cap.
    m.turned([(r, z * T) for r, z in ((9.4, 0), (9.5, .3), (9.25, .55), (8.75, .68), (8.55, .95), (7.6, 1.25), (6.5, 1.7), (5.7, 2), (5.8, 2.2), (6.15, 2.32), (6.05, 2.5))], wood, 28)
    m.loft([ring(h) for h in ROWS], marble)
    # Ears, half hidden by the hair.
    for side in (-1, 1):
        m.lathe([(SOCLE + h, r) for r, h in ((0, 13.2), (.55, 13.45), (.8, 14.2), (.72, 15), (.4, 15.6), (0, 15.8))], marble, axis="z", at=(side * 4.95, -.5, 0), squash=(.42, 1), sides=10, flow=1)
    finish(m, angle=75)


USES = ["statue_parts.py"]
MODELS = {
    "marble-bust": prop(bust, ["06F3"], ["back"]),
}
