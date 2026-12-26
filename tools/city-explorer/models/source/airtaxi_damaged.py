"""Airtaxi with its left jet casing sheared and the opposite fin snapped."""

import airtaxi as taxi
from d10_damage_parts import *

R = taxi.R
USES = ["airtaxi.py", *taxi.USES, "d10_damage_parts.py"]


def pod(m, rows, mat):
    x, f, _ = rows[0][0]
    if x < 2.5 or f != -2.6:
        return solid(m, rows, mat)
    # Fold the split lip back over a recessed, closed turbine face.
    edge = [(x, -5.66 + 0.21 * sin(5*i) + 0.13 * cos(3*i), z)
            for i, (x, _, z) in enumerate(oval(2.7, 0, 0.94, 0.53, 0.62, 16))]
    inner = [(lerp(x, 2.7, 0.22), f + 0.04, lerp(z, 0.94, 0.22)) for x, f, z in edge]
    solid(m, rows[:4] + [edge, inner, oval(2.7, -5.32, 0.94, 0.36, 0.42, 16)],
          lambda i, j: taxi.PAINT_ if i < 4 else R + ".rib.trim" if i == 4 else taxi.DARK)
    for z in (0.74, 0.95, 1.16):
        m.tube([(2.33, 5.36, z), (3.07, 5.36, z)], 0.036, R + ".rib.trim", 6)


def fin(m, outline, thick, mat, at, lean, bevel):
    if at[0] < 0 and abs(lean) < 10:
        outline = [(-3.4, -0.25), (-4.6, 0.12), (-5, 0.24), (-5.1, -0.12),
                   (-5.6, 0.04), (-5.7, -0.22), (-6.6, -0.12), (-7.1, -0.5), (-4, -0.5)]
        bevel = 0.025
    plate(m, outline, thick, mat, at, lean, bevel)


def build():
    damaged(taxi, [((2.65, -5.5, 1.1), 1.45, (-0.23, 0, -0.1)),
                   ((-1.7, -5.8, 2), 1.46, (0.12, 0, -0.26)),
                   ((-2.55, 0.8, 1.45), 1.58, (0.52, 0, -0.14)),
                   ((1.84, 5.64, 1.55), 1.55, (-0.18, 0.33, -0.37))],
            solid=pod, plate=fin)


MODELS = {R + ".damaged": (build, {**taxi.MODELS[R][1], "variantOf": R})}
