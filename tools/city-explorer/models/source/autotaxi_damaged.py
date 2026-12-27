"""Autotaxi after a front corner impact: stove-in grille and broken lamp."""

import autotaxi as car
from d10_damage_parts import *

R = car.R
USES = ["autotaxi.py", *car.USES, "d10_damage_parts.py"]


def headlight(m, at, r, rim, lens, back):
    x, f, z = at
    if x > 0:
        return lamp(m, at, r, rim, lens, back)
    # Split bezel around a black backing cup. Two bent contacts remain.
    edge = [(u, f + 0.12 + 0.09 * sin(i * 4), h)
            for i, (u, _, h) in enumerate(oval(x, f, z, r, r, 16))]
    solid(m, [oval(x, f - back, z, r, r, 16), edge,
              [(lerp(u, x, 0.2), v, lerp(h, z, 0.2)) for u, v, h in edge],
              oval(x, f - 0.02, z, 0.34, 0.34, 16)],
          lambda i, j: (rim, R + ".rib.trim", car.DARK)[i])
    for s in (-1, 1):
        m.tube([(x + s * 0.27, -f + 0.09, z - 0.24), (x + s * 0.12, -f - 0.10, z + 0.03)], 0.045, R + ".rib.trim", 6)


def bumper(m, path, a, b, mat, sides):
    if a == 0.10 and path[0][0] < 0:
        return
    rail(m, path, a, b, mat, sides)


def build():
    damaged(car, [((-2.02, 5.95, 0.92), 1.86, (0.22, 0.79, 0.06)),
                  ((1.23, 0.97, 2.93), 1.28, (-0.09, 0, -0.44)),
                  ((2.62, -2.38, 0.96), 1.2, (-0.38, 0, 0)),
                  ((-0.64, -4.63, 1.5), 1.29, (0, 0, -0.38))],
            lamp=headlight, rail=bumper)


MODELS = {R + ".damaged": (build, {**car.MODELS[R][1], "variantOf": R})}
