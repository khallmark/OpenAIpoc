"""The fire that still burns where a UFO came down, over a few charred lumps.

The sprite is one rounded orange fire with an amber heart. Its top curls over to the
left into thin magenta wisps."""

import ufo_crew_fittings
from ufo_fitting_parts import *

USES = SHARED


def tongue(flesh, path, radii):
    """A length of fire along a smooth line. Its radii are spread over its length."""
    line = sweep(path, 9)
    flesh.limb(line, [curve([(i / (len(radii) - 1), r) for i, r in enumerate(radii)], j / 9)[0] for j in range(10)], "b")


def lick(flesh, x, y, high, r):
    """A pointed flame. It swells to the right, then its tip bends back to the left."""
    out, back = high * 0.08, high * 0.17
    tongue(flesh, [(x, y, 1.6), (x + out, y - out, high * 0.32), (x + out * 0.8, y - out * 0.8, high * 0.62), (x - back, y + back, high)],
           [r * 0.8, r, r * 0.86, r * 0.52, r * 0.24, 0.24])


def wreckage():
    p = "ufo-burning-wreckage"
    m, coal = ground(p), Flesh(0.9)
    m.xf = m.xf @ Matrix.Translation((-1, -1, 0))  # the sprite's fire stands behind the middle

    def char(n, c, r):
        s = Skin(n, c, r)
        edge = n.cells(0.42, "DISTANCE_TO_EDGE")
        hot = s.mul(s.ramp(edge, 0.16, 0.03), s.blot(0.18, 0.40, 0.55))
        s.over(s.blot(0.5, 0.45, 0.65), 0x4A2A1C, 0.6)
        s.over(hot, 0xF0641C, 0.95)
        s.raise_(s.ramp(edge, 0.0, 0.2), 1.0)
        return s.done(0.7)
    material(f"{p}.dark", 0x1C1614, 0.8, custom=char, bevel=0)
    for x, y, a, b, c in ((3.0, -2.0, 6.6, 6.2, 2.6), (-2.6, 1.6, 4.0, 3.8, 2.0), (6.6, 1.4, 3.0, 2.8, 1.8), (0.4, -6.4, 3.0, 2.6, 1.7)):
        coal.lump((x, y, 1.0), (a, b, c), "b")
    coal.skin(m, f"{p}.dark", 0.6, 150, floor=0.0)

    def flames(name, tone, blend, cell, triangles, licks, wisps=()):
        fire = Flesh(blend)
        for spot in licks:
            lick(fire, *spot)
        for path in wisps:
            tongue(fire, path, (0.5, 1.25, 1.1, 0.75, 0.26))
        fire.skin(m, glow(p, name, tone, 0.35), cell, triangles, floor=0.4 if licks else None)

    flames("flame", 0xEB4D18, 1.3, 0.34, 600, (
        (4.0, -3.0, 21.5, 4.9), (-0.4, -0.2, 17.5, 4.3), (3.8, 2.4, 14.0, 3.7), (3.4, -5.9, 14.5, 3.3), (-3.0, -3.6, 11.0, 2.9),
        (7.6, -0.6, 13.0, 3.3), (-1.8, 3.6, 10.0, 2.7)))
    # The hottest licks stand on the outside, the largest where the sprite shows it.
    flames("amber", 0xF3AA55, 1.2, 0.32, 340, (
        (8.2, -4.6, 15.5, 3.1), (7.0, 3.4, 8.5, 2.1), (1.0, 5.0, 8.0, 1.9), (-4.6, -0.6, 8.5, 2.0), (-0.2, -6.4, 9.0, 2.1), (6.4, -6.8, 9.5, 2.0)))
    flames("violet", 0xA23465, 0.8, 0.24, 300, (), (
        [(3.6, -2.4, 15.0), (3.0, -1.6, 19.0), (-0.4, 1.4, 21.4), (-4.4, 3.6, 23.6), (-8.0, 7.0, 21.8)],
        [(5.4, -3.8, 15.5), (4.4, -2.8, 19.5), (2.6, -1.8, 22.6), (-0.6, 0.6, 24.2), (-3.4, 1.8, 26.0)],
        [(-1.6, 1.0, 12.0), (-2.4, 1.8, 14.6), (-4.8, 3.8, 17.0), (-6.4, 4.6, 19.4), (-8.4, 6.6, 19.8)],
        [(-2.6, 3.4, 5.0), (-4.2, 4.4, 8.0), (-5.0, 5.4, 10.6), (-6.8, 6.0, 12.6), (-6.4, 5.6, 15.4)]))
    finish(m, 256)


MODELS = {"ufo-burning-wreckage": (wreckage, prop("51F25", inferred=["the charred lumps under the flames"]))}
# The first try stands in the file of the consoles, chairs and eggs, whose digest
# covers it. It goes when those are next rebuilt.
ufo_crew_fittings.MODELS.pop("ufo-burning-wreckage", None)
