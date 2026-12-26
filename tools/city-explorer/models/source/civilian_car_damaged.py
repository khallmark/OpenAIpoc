"""Civilian car with a split right fin, crushed fender and closed lips."""

import civilian_car as car
from civil_damage_parts import *

R = car.R
USES = ["civilian_car.py", *car.USES, "civil_damage_parts.py"]


class Body(Mesh):
    def lathe(self, profile, mat, **kwargs):
        if mat == car.RED and kwargs["at"][0] < 0:
            return super().lathe([(5.4, 0.21), (5.83, 0.21), (5.86, 0.16), (5.64, 0.15)],
                                 car.DARK, at=(-2.08, 0, 1.02), sides=12)
        return super().lathe(profile, mat, **kwargs)

    def object(self):
        # The impact centres are in blueprint coordinates, before narrowing.
        for v in self.verts:
            v.x *= car.WIDTH
        return super().object()


def skin(m, rows, mat):
    if mat == car.PAINT_:
        for i, f in ((0, -5.9), (-1, 5.98)):
            rows[i] = [(x, f, z) for x, _, z in rows[i]]
    solid(m, rows, mat)


def fin(m, outline, thick, mat, at, lean, bevel):
    if at[0] > 0:
        plate(m, outline, thick, mat, at, lean, bevel)
    elif mat == car.PAINT_:
        plate(m, [(-2.5, -0.1), (-4.5, 0.22), (-4.1, 0), (-4.72, 0.02), (-4.42, -0.48), (-3, -0.35)], 0.22, car.DARK, at, -29, 0.02)
        plate(m, [(-3.7, 0.02), (-4.58, 0.25), (-4.26, 0.07), (-3.7, -0.08)], 0.24, f"{R}.rib.trim", at, -29, 0.015)


def trim(m, path, a, b, mat, sides):
    if a == 0.045:  # Fender creases need large enough rings for solid() to cap.
        a, b = 0.06, 0.04
    elif a == 0.20:
        # Anchor the raised V before wrapping the bumper around the hood.
        m.tube([(0, -5.52, 0.68), (0, -5.52, 0.93)], 0.055, car.DARK, 8)
    rail(m, path, a, b, mat, sides)


def build():
    damaged(car, [((-2.1, -4.9, 1.3), 1.55, (0.28, 0.38, -0.26)),
                  ((1.95, 5.3, 1.2), 1.68, (-0.26, -0.72, 0.08)),
                  ((-0.85, 0.1, 2.25), 1.28, (0.1, 0, -0.5)),
                  ((2.58, -1.9, 0.84), 1.12, (-0.46, 0, 0))],
            mesh=Body, WIDTH=1, solid=skin, plate=fin, rail=trim)


MODELS = {R + ".damaged": (build, {**car.MODELS[R][1], "variantOf": R})}
