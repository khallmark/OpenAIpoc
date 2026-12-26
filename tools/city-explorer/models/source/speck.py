"""The nosing at the head of a flight of stairs in the Construction Factory.

Sprite 27F232. It carries the edge of the deck three units out over the top step, and is
as thick as the deck: 24 long, 3 deep and 2 steps high. The deck goes on behind it and at
one end, so the block is square and fills its outline. The bright edge is paint.

The other sprites of this family, 01F182, 35F23, 37F51 and 46F172, are a single pixel
without a mask. They show no object, so they have no model."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

LONG, DEEP, HIGH = 12, 1.5, 2


def worn(n, c, r):
    """Scuffs along the tread, in the greys and the light blue of the sprite, and a bright
    line at the edge over the stairs."""
    streaks = n.noise(1.0, 4, n.scaled((0.55, 2.2, 2.2)), 0.6)
    c = n.mix(n.math("MULTIPLY", n.ramp(streaks, 0.45, 0.62), 0.5), c, rgb(0x5674B4))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.9, 3), 0.6, 0.72), 0.6), c, rgb(0xA2AEAE))
    front = n.math("MULTIPLY", n.new("SeparateXYZ", {0: n.pos}).outputs[1], -1.0)
    c = n.mix(n.math("MULTIPLY", n.ramp(front, 0.95, 1.1), 0.8), c, rgb(0x566FA2))
    return c, n.math("ADD", r, n.math("MULTIPLY", streaks, 0.12)), None


def nosing():
    k, f = Plan("nosing"), Finish("stair-head-nosing", bevel=0)
    tread = f.paint("tread", 0x7B828E, 0.45, custom=worn)
    side = f.paint("side", 0x455687, 0.5, vary=(0x5A6F9C, 0.4, 0.5))
    # The second edge of the section is the top, once round from the front.
    ring = lambda x: [(x, y, z) for y, z in ((DEEP, 0), (DEEP, HIGH), (-DEEP, HIGH), (-DEEP, 0))]
    k.loft([ring(-LONG), ring(LONG)], lambda band, j: tread if j == 1 else side)
    k.done(256, occlusion=2.0, margin=4)


MODELS = {"stair-head-nosing": entry(nosing, "27F232", "back, underside and both ends")}
