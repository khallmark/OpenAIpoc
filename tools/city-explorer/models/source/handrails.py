"""Metal handrails that stand on their own.

The pool rail is a pair of chrome scrolls, sprite 15G1. Its left half lies over the
coping of the tile before it, 15G45, which has it painted on the stone. A thin
cover of the same stone hides that. The ramp rail is the near brass rail of a boarding
ramp, sprites 08L45, 08L47 and 08L46. All sizes are measured on the sprites, whose
floors are 20 steps high."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# One scroll, from its heart outward: x across the edge of the pool, and height.
# The coping ends at x=0 and is 2 steps high. The last point meets the water.
SCROLL = [(0.6, 3.1), (0.3, 4.2), (1.2, 5.1), (2.6, 4.8), (3.3, 3.5), (2.6, 2.3), (0.6, 2.2), (-2.2, 2.5), (-5.0, 2.5), (-7.4, 3.2),
          (-8.5, 5.0), (-7.9, 6.9), (-6.0, 8.2), (-3.4, 9.0), (-0.6, 9.4), (2.4, 9.1), (5.2, 8.0), (7.4, 6.0), (8.3, 3.6), (7.9, 1.4), (7.1, 0.2)]
APART = (7.2, 23.2)


def smooth(points, parts):
    """A soft curve through the points."""
    keys = [(i, *p) for i, p in enumerate(points)]
    return [curve(keys, i / parts) for i in range((len(points) - 1) * parts + 1)]


def stone(n, c, r):
    """Gray stone in flat patches."""
    for scale, low, color in ((0.24, 0.55, 0xB6B6B6), (0.3, 0.57, 0x82828E), (0.42, 0.645, 0xAEAE9A), (0.2, 0.67, 0xDFDFDF)):
        shift = n.new("VectorMath", {0: n.pos, 1: (low * 90, scale * 70, 0)}, operation="ADD").outputs[0]
        c = n.mix(n.ramp(n.noise(scale, 4, shift, 0.6), low, low + 0.012), c, rgb(color))
    return c, r, None


def pool_rail():
    k, f = Plan("rail"), Finish("pool-scroll-rail")
    k.block((-35.98, -11.99, 1.98), (-12.02, 11.99, 2.08), f.new("coping.paint", 0xA2AEAE, 0.6, bevel=0, custom=stone))
    steel = f.new("rail.trim", 0xC7CBC7, 0.25, 0.6)
    path = smooth(SCROLL, 4)
    for y in APART:
        k.tube([(x - 12, y - 12, z) for x, z in path], 0.7, steel, 10)
        for x in (-5.4, -2.0):
            k.lathe([(0, 2.1), (1.15, 2.1), (1.15, 2.25), (0.7, 2.45), (0, 2.45)], steel, (x - 12, y - 12), 12)
    k.done(512, sharp=50)


MODELS = {
    "pool-scroll-rail": entry(pool_rail, "15G1", "flanges on the coping"),
}
