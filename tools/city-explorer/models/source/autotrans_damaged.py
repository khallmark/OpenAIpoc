"""Autotrans with a buckled cargo roof and sheared left blister."""

import autotrans as van
from civil_damage_parts import *

R = van.R
USES = ["autotrans.py", *van.USES, "civil_damage_parts.py"]


class Blisters(Mesh):
    def lathe(self, profile, mat, **kwargs):
        if mat == van.RED and kwargs["at"][0] > 0:
            return  # The tail lamps went with the blister.
        kwargs["caps"] = True
        return super().lathe(profile, mat, **kwargs)


def cargo(m, rows, mat, smooth=True):
    if mat == van.PAINT_:
        # Subdivide the box between its bevels to carry the roof dents.
        front, back = rows[1], rows[-2]
        rows[3:-3] = [[(x, lerp(a[1], b[1], i / 16), z)
                       for (x, _, z), a, b in zip(rows[2], front, back)] for i in range(1, 16)]
        for row in rows:
            mid = len(row) // 2
            _, f, z = row[mid]
            if row[0] == row[1]:
                # Fan the roof into the shoulder on the two sloping end walls.
                row[mid - 1:mid + 2] = [row[mid - 2]] * 11
            else:
                k = row[mid - 1][0] / 2.44
                row[mid:mid + 1] = [(x * k, f, z) for x in (1.9, 1.4, 0.9, 0.45, 0, -0.45, -0.9, -1.4, -1.9)]
    elif rows[0][0][0] > 3:
        return broken_pod(m, rows[:7], R)
    solid(m, rows, mat, smooth=smooth)


def build():
    damaged(van, [((3.4, -4.85, 1.8), 1.85, (-0.26, 0.18, -0.22)),
                  ((-1.35, -2.8, 4), 1.95, (0.2, 0, -0.96)),
                  ((2.3, 0.4, 3.8), 1.45, (-0.45, 0, -0.58)),
                  ((-2, 7.1, 1.4), 1.5, (0.2, -0.62, 0)),
                  ((-3.9, 0, 1.3), 1.35, (0.58, 0, 0))], mesh=Blisters, solid=cargo)


MODELS = {R + ".damaged": (build, {**van.MODELS[R][1], "variantOf": R})}
