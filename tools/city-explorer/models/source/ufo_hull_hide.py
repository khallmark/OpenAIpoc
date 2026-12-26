"""Blocks of living hull that the maps stack into the Transporter, Bomber and Escort.

Sprites 54F22, 54F23, 54F45, 54F47, 54F55 and 54F57 are olive, 55F45 and 55F53 to 55F56
dark teal, 55F11 bright green and 56F3 purple. A block fills its tile, so that a run of
them closes, and stands 15 to 20 steps high. Two halves, cut corner to corner, turn the
olive hull through 45 degrees.

The spots repeat every tile across, along and up. They run on from one block into the
next, whatever its height, and round every edge. The sprites have light and shade painted
in; here all four sides are alike and the viewer lights them."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
STOREY = 20 * TALL
# A tile ends below 20, where the next one begins.
UP = 19.995


def looped(n, scale, seed, detail=2, distort=0.0):
    """Noise that repeats every tile across and along, and every storey up. Near the far
    end of each way it fades into the same noise one step back."""
    xyz = n.new("SeparateXYZ", {0: n.pos}).outputs
    spots, power = [((), 1.0)], 1.0
    for way, (start, end) in enumerate(((-HALF, HALF), (-HALF, HALF), (0, STOREY))):
        fade = n.ramp(xyz[way], end - 8, end)
        rest = n.math("SUBTRACT", 1.0, fade)
        spots = [((*back, step), n.math("MULTIPLY", share, part)) for back, share in spots
                 for step, part in ((0, rest), (end - start, fade))]
        power = n.math("MULTIPLY", power, n.math("ADD", n.math("MULTIPLY", fade, fade), n.math("MULTIPLY", rest, rest)))
    total = 0.0
    for back, share in spots:
        at = n.new("VectorMath", {0: n.pos, 1: tuple(seed * 31.7 - b for b in back)}, operation="ADD").outputs[0]
        total = n.math("MULTIPLY_ADD", n.math("SUBTRACT", n.noise(scale, detail, at, 0.5, distort), 0.5), share, total)
    # A mean of several noises is flatter than one, so spread it again.
    return n.math("ADD", n.math("DIVIDE", total, n.math("SQRT", power)), 0.5)


def hide(tones, marks, pale=0.0):
    """Spots in a few flat tones with soft rims. tones: [(share of the noise, color)] from
    the ground up. marks: [(color, scale, from, seed)] for the small ones over
    them. Black ones are cracks, which only the flanks have."""
    def make(n, c, r):
        up = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[2]
        # The backs of the blocks are lighter than their flanks in every sprite.
        lift = n.math("MULTIPLY", n.ramp(up, 0.2, 0.9), 0.035 + pale)
        blot = n.math("ADD", looped(n, 0.16, 1, 2, 0.5), lift)
        c = rgb(tones[0][1])
        for edge, color in tones[1:]:
            c = n.mix(n.ramp(blot, edge - 0.012, edge + 0.012), c, rgb(color))
        for color, scale, start, seed in marks:
            spot = looped(n, scale, seed, 1)
            there = n.ramp(n.math("ADD", spot, pale), start, start + 0.02)
            if color == CRACK:
                there = n.math("MULTIPLY", there, n.math("SUBTRACT", 1.0, n.ramp(up, 0.2, 0.9)))
            c = n.mix(there, c, rgb(color))
        grain = looped(n, 1.3, 9, 1)
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.42, 0.68), 0.08), c, n.mix(1.0, c, (0.6, 0.6, 0.6), "MULTIPLY"))
        height = n.math("ADD", blot, n.math("MULTIPLY", grain, 0.1))
        return c, n.math("ADD", r, n.math("MULTIPLY", grain, 0.2)), (height, 1.5)
    return make


CRACK = 0x140820
OLIVE = ([(0, 0x8E7928), (0.505, 0x8A9E24), (0.62, 0x86AA51)], [(0x757945, 0.55, 0.64, 4), (0xBA9669, 0.6, 0.70, 5)])
PALE = ([(0, 0x8E7928), (0.49, 0x8A9E24), (0.565, 0x86AA51), (0.69, 0xAEAE9A)], [(0x757945, 0.55, 0.64, 4), (0xBA9669, 0.6, 0.70, 5)])
TEAL = ([(0, 0x303028), (0.415, 0x413838), (0.44, 0x185151), (0.535, 0x18714D), (0.575, 0x08824D)], [])
DIM = ([(0, 0x303028), (0.44, 0x413838), (0.465, 0x185151), (0.60, 0x18714D), (0.68, 0x08824D)], [])
GREEN = ([(0, 0x18714D), (0.36, 0x08824D), (0.45, 0x008A30), (0.50, 0x0C9E38), (0.56, 0x18AE10), (0.64, 0x86AA51)], [(0xCFAA5D, 0.6, 0.71, 5)])
PURPLE = ([(0, 0x492838), (0.42, 0x5D2C34), (0.475, 0x5D3049), (0.57, 0x713C61)], [(CRACK, 0.22, 0.61, 4)])


def block(name, skin, top, plan=None):
    def build():
        k, f = Plan("hull"), Finish(name, bevel=0)
        ink = f.new("skin.hide", skin[0][0][1], 0.78, custom=hide(*skin))
        # The edges stay square: a bevel would cut a groove between every two blocks.
        k.molding(plan or corners(HALF, HALF), [(0, 0), (0, top)], ink, top=ink, bottom=ink)
        k.done(256, occlusion=0.5, sharp=60, margin=4)
    return build


# Seen from above, with x across and y down the map.
NEAR = [(-HALF, -HALF), (HALF, HALF), (-HALF, HALF)]
FAR = [(-HALF, -HALF), (HALF, -HALF), (HALF, HALF)]
MODELS = {name: entry(block(name, *shape), tags, "far sides", "underside") for name, tags, *shape in (
    ("ufo-hull-olive", "54F45", OLIVE, UP),
    ("ufo-hull-olive-pale", "54F55", PALE, UP),
    ("ufo-hull-olive-roof", "54F47", OLIVE, 17),
    ("ufo-hull-olive-roof-pale", "54F57", PALE, 17),
    ("ufo-hull-olive-near-half", "54F23", OLIVE, UP, NEAR),
    ("ufo-hull-olive-far-half", "54F22", OLIVE, UP, FAR),
    ("ufo-hull-teal", "55F53", TEAL, UP),
    ("ufo-hull-teal-roof-19", "55F54", TEAL, 19),
    ("ufo-hull-teal-roof-17", "55F55", TEAL, 17),
    ("ufo-hull-teal-roof-15", "55F56", TEAL, 15),
    ("ufo-hull-teal-roof-dim", "55F45", DIM, 17),
    ("ufo-hull-green", "55F11", GREEN, UP),
    ("ufo-hull-purple", "56F3", PURPLE, 17),
)}
