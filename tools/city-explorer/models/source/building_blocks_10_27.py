"""The heaps of pale aggregate on the Construction site, sprite 27F30: a block that fills
its tile and storey.

Blocks stand side by side and on top of each other. So their sides lie exactly on the
edges of the tile, and their picture repeats with the tile: what leaves at one edge comes
back in at the opposite one. Nothing is darker at an edge.

The sprite's right side is dark olive, with chips like those of the white left side. That
is shade and not another material, so all four sides are white here."""

from contextlib import contextmanager

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A tile ends below 20, where the next one begins.
HALF, STOREY, UP = 12, 20, 19.99


@contextmanager
def tiled():
    """Noise made inside repeats with the tile and with the storey. Two copies, a tile
    apart, fade into each other along every axis, at the same strength everywhere."""
    plain = Nodes.noise

    def noise(n, scale, detail=4, vector=None, rough=0.55, distort=0.0):
        if vector:
            raise ValueError("only noise over the plain position can repeat")
        at = n.new("SeparateXYZ", {0: n.pos}).outputs
        copies, power = [((), 1.0)], 1.0
        for axis, low, size in ((0, -HALF, 2 * HALF), (1, -HALF, 2 * HALF), (2, 0, STOREY * TALL)):
            t = n.ramp(at[axis], low, low + size)
            s = n.math("SUBTRACT", 1.0, t)
            copies = [((*shift, move), n.math("MULTIPLY", w, k)) for shift, w in copies for move, k in ((0, s), (-size, t))]
            power = n.math("MULTIPLY", power, n.math("ADD", n.math("MULTIPLY", s, s), n.math("MULTIPLY", t, t)))
        total = 0.0
        for shift, w in copies:
            place = n.new("VectorMath", {0: n.pos, 1: shift}, operation="ADD").outputs[0]
            total = n.math("ADD", total, n.math("MULTIPLY", w, n.math("SUBTRACT", plain(n, scale, detail, place, rough, distort), 0.5)))
        return n.math("ADD", 0.5, n.math("DIVIDE", total, n.math("SQRT", power)))

    Nodes.noise = noise
    try:
        yield
    finally:
        Nodes.noise = plain


def chips(ground, chip, light, tan=None):
    """Pale chips in gray, and a few tan ones."""
    def make(n, c, r):
        broad, fine = n.noise(0.3, 3), n.noise(0.68, 2)
        c = n.mix(n.ramp(broad, 0.42, 0.54), rgb(ground), c)
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.51, 0.56), 0.9), c, rgb(chip))
        c = n.mix(n.ramp(fine, 0.62, 0.66), c, rgb(light))
        if tan:
            c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.42, 1), 0.60, 0.64), 0.9), c, rgb(tan))
        return c, r, (fine, 0.25)
    return make


def aggregate():
    k, f = Plan("block"), Finish("aggregate-block", bevel=0)
    with tiled():
        top = f.paint("top", 0x778691, 0.8, custom=chips(0x69748A, 0x8E9A9C, 0xB4BAB6, 0xC4AC94))
        side = f.paint("side", 0xE0E0D8, 0.8, custom=chips(0xB7C0BE, 0xF4F2EA, 0xFFFEFA))
    k.prism(corners(HALF, HALF), "z", 0, UP, lambda _, edge: top if edge < 0 else side)
    # The blocks touch, so shade in the corners would show as a line at each tile.
    k.done(512, occlusion=0.01)


MODELS = {"aggregate-block": entry(aggregate, "27F30", "far sides")}
