"""Alien Battleship: a pitted lens with a row of pale teeth round its rim, a
green eye in a red star on top and folded red petals below. Follows the 11UFO-F
plate and the city sprites; one shape was fitted to both outlines. The eyes and
the star show that the sprite is turned 43 degrees, not 31."""

from saucer_parts import *

R = "alien-battleship"
USES = ["saucer_parts.py"]
RINGS = [(0, 14.45), (2.99, 14.4), (9.57, 13.6), (17.68, 11.8), (24.26, 9.53), (29.34, 6.71), (33.45, 3.36), (35.28, 1.74), (35.22, -1.68), (33.4, -2.97), (30.66, -4.9), (25.59, -7.45), (19.72, -10.71), (14.68, -13.2), (7.88, -16.55), (1.97, -20.62), (0, -20.76)]
LOBES = (0.0213, -0.0394, 0.0071, -0.0082)
K = 1 / 16  # places below count the rings of the fit


def petal(d, v):
    """1 on a ridge between petals, 0 in the hollow of one."""
    ridge = abs(cos(math.radians(3 * d + 6 * sin(math.radians(2 * d)))))
    return 1 - (1 - ridge**2.6) * smoothstep(10.2, 12.2, v / K) * smoothstep(15.4, 14, v / K)


def build():
    c = COLOURS[R]
    top, fold, red, dark, pale, gem = (f"{R}.{k}" for k in ("hide", "gill", "vein", "slit.gill", "claw", "visor"))

    def pitted(n):
        """Fine cracks, with pits stretched along the rim."""
        line, h = crackle(n, 0.34, 0.045, 0.7)
        pits = n.math("SUBTRACT", 1.0, n.ramp(n.cells(1.0, vector=n.scaled((0.6, 0.6, 1.6))), 0.20, 0.34))
        pits = n.math("MULTIPLY", pits, n.ramp(n.noise(0.16, 3), 0.42, 0.56))
        return n.math("MAXIMUM", line, pits), n.math("SUBTRACT", h, pits)

    hide(top, c["hide"], relief=pitted, depth=0.45, rough=0.36, size=2.0)
    gill(fold, c["petal"], 26)
    worm(red, c["vein"], 2.0)
    hole(dark)
    claw(pale)
    glaze(gem, c["gem"], 0.6)
    hull = turned(RINGS, LOBES, lambda d, v: 1 - 0.22 * (1 - petal(d, v)))
    m = Mesh(R)
    skin(m, hull, [(top, 0, 7 * K, 20), (top, 7 * K, 8 * K, 2), (top, 8 * K, 10.4 * K, 6), (fold, 10.4 * K, 1, 18)], sides=84, mask=petal)
    for k in range(76):
        m.xf = frame(hull, k * 360 / 76, 7.5 * K)
        m.prism([(-0.52, -1.35), (0.52, -1.35), (0.52, 1.35), (-0.52, 1.35)], -0.4, 0.16, pale, axis="z", bevel=0)
    m.xf = Matrix()

    # Green eye in the middle of the star.
    m.ball((0, 0, 14.2), (4.6, 4.6, 0.95), red, sides=24, rings=8)
    m.ball((0, 0, 14.8), (2.3, 2.3, 1.1), gem, sides=20, rings=10)
    for size, path in (
        (0.80, [(-18, 1.2), (-22, 2.1), (-28, 2.75), (-33, 3.35), (-44, 3.8)]),
        (0.70, [(6, 1.2), (11, 2.0), (23, 2.7), (26, 3.7), (29, 4.7)]),
        (0.70, [(60, 1.2), (72, 2.0), (76, 3.0), (72, 4.4), (68, 5.0)]),
        (0.75, [(-85, 1.2), (-90, 2.1), (-96, 3.0), (-92, 3.9)]),
        (0.75, [(-155, 1.2), (-162, 2.1), (-156, 3.1), (-164, 4.0)]),
        (0.70, [(140, 1.2), (146, 2.2), (138, 3.2), (144, 4.3)]),
        (0.40, [(-44, 3.8), (-30, 4.1), (-16, 4.25), (-9, 4.55), (2, 5.1)]),
        (0.36, [(-44, 3.8), (-52, 4.4), (-50, 5.2)]),
        (0.34, [(-7, 2.4), (-10, 3.1), (-10, 4.0), (-16, 4.25)]),
        (0.32, [(26, 3.7), (40, 4.0), (48, 4.8)]),
        (0.36, [(-92, 3.9), (-80, 4.5), (-84, 5.3)]),
        (0.36, [(-164, 4.0), (-176, 4.6), (-172, 5.4)]),
        (0.34, [(144, 4.3), (130, 4.8), (126, 5.6)]),
    ):
        vein(m, hull, [(d, v * K) for d, v in path], size, red, tip=0.4, jag=0.7)
    # Eyes in groups of two and three. The plate fixes the first four groups.
    for d, v, size, turn in ((-39, 5.45, 1.3, 35), (-34, 5.45, 1.05, 35), (-29.5, 5.45, 0.95, 25), (-6, 3.75, 0.7, 0), (-8, 4.05, 0.7, 0), (-3.5, 4.03, 0.7, 0),
                             (28, 3.0, 0.65, 0), (34, 3.05, 0.65, 0), (62, 5.4, 1.2, -35), (67, 5.4, 1.0, -35),
                             (112, 5.4, 1.1, 20), (117, 5.4, 1.0, 20), (172, 4.0, 0.7, 0), (177, 4.0, 0.7, 0), (-128, 5.4, 1.2, 30), (-123, 5.4, 1.0, 30)):
        eye(m, hull, d, v * K, size, pale, turn, ring=dark)
    slits(m, hull, -34, 4.75 * K, 1.6, dark, 3, 90)
    slits(m, hull, 150, 5.2 * K, 1.6, dark, 3, 90)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_BATTLESHIP"], "facing": 43,
                      "inferred": ["petals and eyes on the far side", "how deep the petals fold"]})}
