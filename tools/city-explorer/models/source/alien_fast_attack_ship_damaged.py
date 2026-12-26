"""Alien Fast Attack Ship with a shattered crown and split ridge."""

from math import atan2, degrees

import alien_fast_attack_ship as base
from kit import Mesh, TAU, cos, sin
from saucer_damage_parts import damaged_recipe, damaged_shell
from saucer_parts import vein

USES = ["alien_fast_attack_ship.py", *base.USES, "saucer_damage_parts.py"]
dark, pale = f"{base.R}.socket.gill", f"{base.R}.claw"


class FastAttack(Mesh):
    def grid(self, rows, mat, **kwargs):
        if mat == f"{base.R}.shell.claw":
            self.summit = max(p.z for p in self.verts)
            # Break across the flutes, folding the jagged lip into a dark cup.
            rows = rows[:3]
            lip, inside = [], []
            sides = len(rows[-1])
            for i in range(sides):
                a = i * TAU / sides
                z = 1.35 + 0.48 * sin(3 * a) + 0.26 * sin(11 * a) + 0.17 * cos(16 * a)
                r = 3.4 - 0.66 * z + 0.21 * cos(16 * a)
                lip.append(self.v((r * cos(a), r * sin(a), z), mask=0.5 + 0.5 * cos(16 * a)))
                inside.append(self.v(((r - 0.43) * cos(a), (r - 0.43) * sin(a), z - 0.12)))
            super().grid([rows[-1], lip], mat, wrap=True)
            super().grid([lip, inside], pale, wrap=True, smooth=False)
            super().grid([inside, [self.v((0, 0, 0.42))] * sides], dark, wrap=True)
            self.cap(rows[0], mat, flip=True)
        super().grid(rows, mat, **kwargs)

    def ball(self, at, r, mat, **kwargs):
        # The crown beads encircle the local axis; eyes sit at their frame origin.
        if mat == pale and at[2] != 0:
            x, y, z = at
            angle = degrees(atan2(y, x)) % 360
            if angle < 110:
                return
            if angle < 190:
                mat = dark
            at = (x * 3.36 / 3.75, y * 3.36 / 3.75, z)
        super().ball(at, r, mat, **kwargs)


def finish(m):
    hull = m.hull
    # A deep split crosses the pale ridge, exposing short transverse ribs.
    for d, v in [(66, 0.54), (74, 0.58), (82, 0.6), (91, 0.57), (99, 0.61)]:
        vein(m, hull, [(d + 3, v - 0.09), (d, v), (d - 2, v + 0.08)], 0.34, pale, tip=0.38)
    for path in [[(55, 0.48), (74, 0.58), (85, 0.55), (103, 0.66), (130, 0.6)],
                 [(86, 0.55), (93, 0.42), (77, 0.3)],
                 [(-109, 0.76), (-125, 0.57), (-116, 0.42), (-144, 0.26)]]:
        vein(m, hull, path, 0.57, dark, tip=0.18, jag=1.3)
    damaged_shell(m, [(hull(80, 0.57), 6.7, 3.4), (hull(-121, 0.57), 5.3, 2.5),
                      (hull(-4, 0.7), 4.7, 2), (hull(166, 0.79), 3.8, 1.45),
                      (hull(-120, 0.09), 5.6, 0.8)], m.summit)


MODELS = damaged_recipe(base, FastAttack, finish)
