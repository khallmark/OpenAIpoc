"""Open steel stairs of the plants, sprites 06F150, 08F35 and 19F181: the lower half of a flight.

Eight gratings lie on two stringers, whose lower edge goes on in that of the upper half.
The gratings are as wide as the tile, so that flights side by side make one wide stair."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

STEPS, CLIMB, THICK = 8, 10, 1


def steel(name, top, lip, rail):
    """The lower half of a flight, climbing along x."""
    def build():
        k, f = Plan("stairs"), Finish(name, bevel=0)
        line = lambda x: (x + 12) * CLIMB / 24
        tread = f.new("grating.plate", top[0], .5, .1, vary=(top[1], 1.3, .7))
        front = f.new("lip.plate", lip, .55, .1)
        beam = f.new("stringer.plate", rail, .5, .1, vary=(top[0], .5, .25))
        # The stringers run on in the upper half. They lie under the gratings, which run on
        # in the next flight, and stop at the storey's foot.
        for y, Y in ((-12, -10.8), (10.8, 12)):
            outline = [(-12 + 24 / CLIMB, 0), (12, line(12) - 1), (12, line(12)), (-12, 0)]
            k.prism([(x, z) for x, z in outline], "y", y, Y, beam)
        pitch = 24 / STEPS
        for i in range(STEPS):
            x, z = -12 + pitch * i, CLIMB / STEPS * i + 1
            X = x + 2.15
            lo, hi = [[(x, y, z - THICK), (X, y, z - THICK), (X, y, z), (x, y, z)] for y in (-12, 12)]
            with k.part():
                for j, ink in enumerate((front, front, tread, front)):
                    n = (j + 1) % 4
                    k.face([lo[j], lo[n], hi[n], hi[j]], ((x + X) / 2, 0, z - THICK / 2), ink)
                for end in (lo, hi):
                    k.face(end, ((x + X) / 2, 0, z - THICK / 2), front)
        k.done(512, occlusion=2.0, margin=4)
    return build


MODELS = {name: entry(steel(name, *paint), tag, "far stringer", "underside") for name, tag, *paint in (
    ("steel-stairs-gray", "06F150", (0x9E9A99, 0xBDBDBD), 0x626262, 0x7C7C7C),
    ("steel-stairs-blue", "08F35", (0x768CBC, 0x9CA8C8), 0x435391, 0x3E77B8),
    ("steel-stairs-olive", "19F181", (0x949074, 0xAEAE9E), 0x625346, 0x8A8580),
)}
