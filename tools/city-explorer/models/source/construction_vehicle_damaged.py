"""Construction vehicle with a severed right pod and a dead warning bar."""

import construction_vehicle as truck
from civil_damage_parts import *

R = truck.R
USES = ["construction_vehicle.py", *truck.USES, "civil_damage_parts.py"]


class Frame(Mesh):
    def tube(self, path, radius, mat, *args, **kwargs):
        if mat == truck.DARK and path[0][0] < -4:
            return  # No retaining hoops beyond the shortened shoe.
        return super().tube(path, radius, mat, *args, **kwargs)

    def lathe(self, profile, mat, **kwargs):
        if mat in (truck.LAMP, truck.RED):
            kwargs["caps"] = True
            if profile[0][0] == 7.52:  # Seat the lower lamps in the bumper.
                profile[0] = (7.4, profile[0][1])
        return super().lathe(profile, mat, **kwargs)


def pod(m, rows, mat, **kwargs):
    if rows[0][0][0] < -4:
        if mat == truck.PAINT_:
            return broken_pod(m, rows[:7], R)
        rows = rows[:3]  # Chrome shoe under the pod.
    solid(m, rows, mat, **kwargs)


def fin(m, outline, thick, mat, at, lean, bevel):
    if at[0] > 0:
        plate(m, outline, thick, mat, at, lean, bevel)


def spotlight(m, at, r, trim, lens, stem):
    x, f, z = at
    m.tube([(x, -f, 2.45), (x, -f, z)], 0.05, trim, 6)
    lamp(m, (x, f + 0.30, z), r, trim, truck.DARK if x < 0 else lens, 0.52)


def build():
    damaged(truck, [((-4.5, -4.3, 2.6), 1.9, (0.22, 0.14, -0.36)),
                    ((3.7, -5.2, 3.2), 1.6, (-0.44, 0, -0.55)),
                    ((2.55, 0.6, 3.95), 1.85, (-0.28, 0, -0.68)),
                    ((-1.45, 5.3, 2.3), 1.52, (0.4, -0.3, -0.46)),
                    ((0, 7.3, 0.85), 1.1, (0, -0.32, 0.11))],
            mesh=Frame, solid=pod, plate=fin, spot=spotlight,
            lightbar=lambda m, at, half, r, glow, trim: lightbar(m, at, half, r, truck.DARK, trim))


MODELS = {R + ".damaged": (build, {**truck.MODELS[R][1], "variantOf": R})}
