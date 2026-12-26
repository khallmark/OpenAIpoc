"""The upper half of the loading ramp in the flyer hall, with a red arrow that points up.

Sprites 25F221 to 25F224, two tiles wide and two long. The ramp climbs along y, and
three of these lie side by side. Its lower half has sprites of its own. Each tile is
a closed slab, because the hall loses them one by one."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Heights of the surface at the lower end, between the tiles and at the upper end, as
# the people on it stand. The slab is as thick as its sprite.
RISE, THICK = (10.5, 15.25, 19.999), 1.6
# A hair between the slabs, so that a cut along the tile's edge gives each its own side.
GAP = 0.001
# The arrow, with its brown border: a shaft and a head, around its middle.
MIDDLE, SHAFT, FOOT, NECK, HEAD, TIP, LINE = -0.5, 14.8, -22.2, -0.6, 23, 21.5, 1.9


def arrow(n, c, r):
    at = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
    x, y = n.math("ABSOLUTE", n.math("SUBTRACT", at[0], MIDDLE)), n.math("MULTIPLY", at[1], -1)
    slope = HEAD / (TIP - NECK)
    steep = math.hypot(1, slope)
    least = lambda *v: n.math("MINIMUM", v[0], least(*v[1:])) if len(v) > 1 else v[0]
    # How deep a point lies inside the shaft and inside the head. The shaft runs on into the head.
    shaft = least(n.math("SUBTRACT", SHAFT, x), n.math("SUBTRACT", y, FOOT), n.math("SUBTRACT", NECK + 6, y))
    head = least(n.math("SUBTRACT", y, NECK), n.math("DIVIDE", n.math("SUBTRACT", n.math("MULTIPLY", n.math("SUBTRACT", TIP, y), slope), x), steep))
    deep = n.math("MAXIMUM", shaft, head)
    top = n.ramp(n.new("SeparateXYZ", {"Vector": n.new("NewGeometry").outputs["Normal"]}).outputs[2], 0.5, 0.6)
    worn = n.ramp(n.noise(0.7, 5), 0.42, 0.75)
    border = n.math("MULTIPLY", n.ramp(deep, -0.15, 0.15), top)
    red = n.math("MULTIPLY", n.ramp(deep, LINE - 0.4, LINE + 0.4), top)
    c = n.mix(n.math("MULTIPLY", worn, 0.35), c, rgb(0x495149))
    c = n.mix(border, c, rgb(0x63503A))
    c = n.mix(red, c, n.mix(n.math("MULTIPLY", worn, 0.3), rgb(0x8A3527), rgb(0x763219)))
    # The sides are bare metal.
    c = n.mix(top, rgb(0x868A90), c)
    return c, n.math("ADD", r, n.math("MULTIPLY", worn, 0.1)), None


def ramp():
    k, f = Plan("ramp"), Finish("arrow-ramp-upper", bevel=0)
    ink = f.paint("deck", 0x4E5252, 0.88, custom=arrow)
    for x, X in ((-24, -GAP), (GAP, 24)):
        for j, (y, Y) in enumerate(((-24, -GAP), (GAP, 24))):
            low, high = RISE[j], RISE[j + 1]
            with k.part():
                k.prism([(y, low - THICK), (Y, high - THICK), (Y, high), (y, low)], "x", x, X, ink)
    k.done(512, occlusion=2.0, margin=16)


MODELS = {"arrow-ramp-upper": entry(ramp, "25F221-224", "underside and lower end")}
