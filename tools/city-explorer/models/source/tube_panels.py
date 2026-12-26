"""Gold panels of the ring round the atrium of the People Tubes, sprites 35F66 to 35F79.

Twenty-eight panels a storey high stand in a circle, seven to a quarter. Its outer face has
a radius of 120, five tiles, which goes through the corners where the ring crosses from one
tile to the next. Each file is the arc in one tile. Its ends point at the middle of the ring,
so a panel meets the next on its whole end. The inner edge of an end lies up to two units
past the tile. A quarter is the same from both ends: its last three panels are its first
three in a mirror, and four files make the whole ring.

The plan is that of the north-east quarter, whose panels are 35F66 to 35F69 from the north."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The sprites that show the ring from its edge are 2 to 3.5 units thick.
OUTER, THICK, STEPS = 120, 2.45, 4
# A tile ends below 20, where the next one begins.
UP = 19.99


def cladding(tile):
    """Mottled gold. The pattern is laid out along the ring, up the storey and then back
    again from the middle of a quarter, so it runs on over every edge of a tile."""
    east, north = tile

    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        angle = n.math("ARCTAN2", n.math("ADD", y, north), n.math("ADD", x, east))
        way = n.math("MULTIPLY", n.math("SUBTRACT", angle, pi / 4), OUTER)
        along = n.math("ABSOLUTE", way)
        # Around a circle once in a storey, so that the next one goes on.
        turn, reach = n.math("MULTIPLY", z, TAU / (20 * TALL)), 20 * TALL / TAU
        up, out = (n.math("MULTIPLY", n.math(way_round, turn), reach) for way_round in ("SINE", "COSINE"))
        spot = lambda u: n.new("CombineXYZ", {0: u, 1: out, 2: up}).outputs[0]
        # The middle panel would show its two halves as a mirror image, so between its ends
        # it takes a pattern that is not folded.
        folded, plain, inner = spot(along), spot(n.math("ADD", way, 300)), n.math("SUBTRACT", 1.0, n.ramp(along, 9, 13))

        def mottle(shift, *how):
            a, b = (n.noise(*how[:2], n.new("VectorMath", {0: v, 1: (shift, 0, 0)}, operation="ADD").outputs[0], *how[2:]) for v in (folded, plain))
            return n.math("ADD", a, n.math("MULTIPLY", n.math("SUBTRACT", b, a), inner))

        patch, dull, fleck = mottle(0, 0.32, 3, 0.7), mottle(40, 0.45, 3, 0.7), mottle(0, 0.9, 1)
        c = n.mix(n.math("MULTIPLY", n.ramp(dull, 0.50, 0.56), 0.85), c, rgb(0xE39F45))
        c = n.mix(n.math("MULTIPLY", n.ramp(fleck, 0.60, 0.66), 0.75), c, rgb(0xB18B62))
        c = n.mix(n.math("MULTIPLY", n.ramp(patch, 0.55, 0.60), 0.9), c, rgb(0xFFE155))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.ramp(dull, 0.45, 0.6), 0.15)), (patch, 0.12)
    return make


def panel(name, column, row):
    """The arc in one tile, counted in tiles east and north of the ring's middle."""
    lines = lambda n: (n * 24, n * 24 + 24)
    beside = lambda v: math.sqrt(OUTER**2 - v * v) if abs(v) <= OUTER else math.inf
    crossed = [(x, beside(x)) for x in lines(column)] + [(beside(y), y) for y in lines(row)]
    ends = [math.atan2(y, x) for x, y in crossed if lines(column)[0] <= x <= lines(column)[1] and lines(row)[0] <= y <= lines(row)[1]]

    def build():
        k, f = Plan("panel"), Finish(name, bevel=0)
        middle = (column * 24 + 12, row * 24 + 12)
        # The plan's y runs south.
        at = lambda radius, a, z: (radius * cos(a) - middle[0], middle[1] - radius * sin(a), z)
        rings = []
        for i in range(STEPS + 1):
            a = lerp(max(ends), min(ends), i / STEPS)
            rings.append([at(OUTER, a, 0), at(OUTER, a, UP), at(OUTER - THICK, a, UP), at(OUTER - THICK, a, 0)])
        k.loft(rings, f.paint("cladding", 0xFFBC50, 0.42, custom=cladding(middle)))
        k.done(512, occlusion=0.5, margin=4)
    return build


MODELS = {f"tube-panel-{name}": entry(panel(f"tube-panel-{name}", *tile), tags, "outer face in full light") for name, tile, tags in (
    ("side", (0, 4), "35F66 35F72 35F73 35F79"),
    ("near", (1, 4), "35F67 35F71 35F74 35F78"),
    ("bend", (2, 4), "35F68 35F70 35F75 35F77"),
    ("corner", (3, 3), "35F69 35F76"),
)}
