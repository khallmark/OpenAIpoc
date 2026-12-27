"""Carpeted ramps of the shopping mall: a runner with a border on each side, over a
solid block with painted panels.

Sprites 12F50 to 12F57. A ramp climbs a storey over two tiles, and each half is closed
by itself, because the other one can break. Both are plain wedges: the maps hold them in
rows, and people walk on their top, which is the plane that the maps always had.

The ramp climbs along x. Its foot is at z = 0, the bottom of the storey. The original
paints every side that faces right in one flat black. That is its shadow, so all sides
here have the blue of the panels that it shows in the light."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Width of the border, and of the line between it and the runner.
BORDER, LINE = 3.9, 0.9
# A tile ends below 20, where the next one begins.
UP = 19.99


def runner(shift, border, line, patches, stretch):
    """The colors of the carpet. The upper half goes on where the lower one ends."""
    def make(n, c, r):
        at = n.new("VectorMath", {0: n.pos, 1: (shift, 0, 0)}, operation="ADD").outputs[0]
        spread = n.new("VectorMath", {0: at, 1: stretch}, operation="MULTIPLY").outputs[0]
        for i, (color, low, high, amount) in enumerate(patches):
            moved = n.new("VectorMath", {0: spread, 1: (17.3 * i, 5.1 * i, 9.7 * i)}, operation="ADD").outputs[0]
            c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.0, 3, moved), low, high), amount), c, rgb(color))
        inward = n.math("SUBTRACT", 12.0, n.math("ABSOLUTE", n.new("SeparateXYZ", {0: at}).outputs[1]))
        c = n.mix(n.math("LESS_THAN", inward, BORDER), c, rgb(line))
        c = n.mix(n.math("LESS_THAN", inward, BORDER - LINE), c, rgb(border))
        pile = n.noise(5.0, 2, at)
        c = n.mix(n.math("MULTIPLY", n.ramp(pile, 0.35, 0.7), 0.14), c, n.mix(1.0, c, (0.6, 0.6, 0.6), "MULTIPLY"))
        return c, r, (pile, 0.02)
    return make


def flecks(n, c, r):
    """Pale chips in the paint of the high end, as on 12F54."""
    chips = n.ramp(n.noise(0.55, 2, n.scaled((1, 1, 0.6))), 0.66, 0.69)
    return n.mix(n.math("MULTIPLY", chips, 0.6), c, rgb(0x82CBFF)), r, None


def ramp(name, low, high, shift, **look):
    def build():
        k, f = Plan("ramp"), Finish(name, bevel=0)
        carpet = f.new("carpet.suit", look["base"], 0.92, custom=runner(shift, look["border"], look["line"], look["patches"], look["stretch"]))
        panel = f.paint("panel", 0x456DCF, 0.5, vary=(0x3E62BC, 0.12, 0.6))
        end = f.paint("end", 0x456DCF, 0.5, custom=flecks) if look["chips"] and shift else panel
        near, far = [[(x, -E, 0), (x, E, 0), (x, E, z), (x, -E, z)] for x, z in ((-E, low), (E, high))]
        middle = (0, 0, low / 2)
        with k.part():
            k.face([near[2], near[3], far[3], far[2]], middle, carpet)
            k.face(near, middle, carpet)
            k.face(far, middle, end)
            for i, j in ((0, 3), (1, 2)):
                k.face([near[i], far[i], far[j], near[j]], middle, panel)
            k.face([near[0], near[1], far[1], far[0]], middle, panel)
        k.done(512, occlusion=2.0)
    return build


GOLD = dict(base=0xD9D272, border=0x8AAEDB, line=0x4D8ADB, chips=False, stretch=(0.16, 0.22, 0.16),
            patches=((0xE6F07C, 0.5, 0.56, 0.9), (0xD9B03A, 0.55, 0.59, 0.9)))
BROWN = dict(base=0xBE8651, border=0x4D8ADB, line=0x59829A, chips=True, stretch=(0.3, 0.6, 0.3),
             patches=((0xA67961, 0.5, 0.58, 0.85), (0xBA9669, 0.6, 0.66, 0.8), (0xC78A20, 0.63, 0.68, 0.85)))
MODELS = {f"mall-ramp-{color}-{half}": entry(ramp(f"mall-ramp-{color}-{half}", *size, **look), tags[half], "sides away from the original camera")
          for color, look, tags in (("gold", GOLD, {"lower": "12F50", "upper": "12F51"}),
                                    ("brown", BROWN, {"lower": "12F52 12F55 12F57", "upper": "12F53 12F54 12F56"}))
          for half, size in (("lower", (2, 12, 0)), ("upper", (12, UP, 24)))}
