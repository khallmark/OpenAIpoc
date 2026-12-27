"""Alien Escort with a torn skirt and a burst sac."""

import alien_escort as base
from kit import Mesh, math, smoothstep
from saucer_damage_parts import damaged_recipe, damaged_shell
from saucer_parts import vein

USES = ["alien_escort.py", *base.USES, "saucer_damage_parts.py"]
dark, pale = f"{base.R}.gill", f"{base.R}.claw"


class Escort(Mesh):
    def ball(self, at, r, mat, **kwargs):
        center = self.xf.translation
        if mat == f"{base.R}.sac.gill" and (center - self.hull(118, 0.74)).length < 0.01:
            return
        if mat == pale and any((center - self.hull(d, v)).length < 0.01
                               for d, v in [(-90, 0.86), (97, 0.52), (81, 0.54)]):
            mat = dark
        super().ball(at, r, mat, **kwargs)


def finish(m):
    hull = m.hull
    # Pull the rolled edge and belly in together to keep the full rim thickness.
    for d in (-100, -94, -88, -82):
        vein(m, hull, [(d - 3, 0.69), (d, 0.84), (d + 1, 0.98)], 0.28, pale, tip=0.65)
    for p in m.verts:
        a = math.degrees(math.atan2(p.x, -p.y))
        bite = max(depth * (1 - smoothstep(0, width, abs(a - d)))
                   for d, width, depth in [(-99, 12, 4.3), (-89, 11, 6.2), (-80, 8, 3.5)])
        p.x += bite * max(0, -p.x - 8) / 12
    for path in [[(128, 0.92), (118, 0.74), (122, 0.62), (110, 0.41)],
                 [(118, 0.74), (101, 0.67), (94, 0.54)]]:
        vein(m, hull, path, 0.56, dark, tip=0.12, jag=1.4)
    damaged_shell(m, [(hull(-90, 0.72), 5.7, 0.75), (hull(118, 0.74), 4.8, 1.6),
                      (hull(-35, 0.34), 4.4, 1.7), (hull(27, 0.74), 3.6, 1.2),
                      (hull(178, 0.5), 3.3, 0.9)])


MODELS = damaged_recipe(base, Escort, finish)
