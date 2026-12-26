"""Airtrans with a buckled cargo fin and burnt-out roof beacon."""

import airtrans as van
from d10_damage_parts import *

R = van.R
USES = ["airtrans.py", *van.USES, "d10_damage_parts.py"]


def cargo(m, rows, mat, smooth=True):
    # The outboard web runs between two rails. Cut down the upper edge
    # between the cab and the landing leg, leaving the lower shelf intact.
    if not smooth and rows[0][0][0] < 0 and rows[0][2][0] < -3:
        for row in rows:
            _, f, z = row[0]
            drop = curve([(-5.95, 0), (-5.24, 0.36), (-4.5, 1.39), (-3.8, 0.92),
                          (-3.1, 1.65), (-2.1, 1.18), (-1.2, 1.42), (-0.5, 0)], f)[0]
            for j in (0, 3):
                x = row[j][0]
                row[j] = (x + 0.19 * drop, f, z - drop)
        edge = [row[0] for row in rows if row[0][1] < 0.55]
        m.tube([(x, -f, z) for x, f, z in edge], 0.07, R + ".rib.trim", 6)
        mat = lambda i, j: van.DARK if j == 3 else van.PAINT_
    solid(m, rows, mat, smooth)


def build():
    # Stop the chrome rail where the bare, folded edge begins.
    class Rails(Mesh):
        def tube(self, path, radius, mat, sides):
            if radius == 0.10 and path[0][0] < 0 and path[0][2] > 0.8:
                path = [p for p in path if p[1] < 0.55]
            super().tube(path, radius, mat, sides)

    damaged(van, [((-3.2, -2.7, 2.4), 2.05, (0.24, 0, -0.12)),
                  ((1.2, -2.35, 4.15), 1.65, (0, 0, -0.48)),
                  ((1.85, 4.85, 2.24), 1.62, (-0.44, 0.18, -0.21)),
                  ((-1.16, 6.76, 0.96), 1.16, (0.14, 0.32, 0)),
                  ((1.73, -0.85, 0.4), 1.6, (0, 0, 0.38))],
            mesh=Rails, solid=cargo, lightbar=lambda m, at, half, r, glow, trim: lightbar(m, at, half, r, van.DARK, trim))


MODELS = {R + ".damaged": (build, {**van.MODELS[R][1], "variantOf": R})}
