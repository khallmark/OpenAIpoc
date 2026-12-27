"""The lower half of the People Tubes' ramp that climbs away from the camera, sprite 35F28.

35F27 goes on from it. Its model, `tube-ramp-far-upper`, has the same deck, bands and
sides, so the two halves read as one ramp. Units stand on the plane from the top of the
floor slab, 2 steps up, to 12.

The deck lies off the middle, between a blue band 5 units wide and one of 3."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
FOOT, HEAD = 2, 12
# The deck folds this far over the edge where the halves meet. The core under it would
# show there as a dark line.
FOLD = 0.6


def line(n, value, lo, hi, soft=0.12):
    """1 between two values and 0 outside."""
    return n.math("MULTIPLY", n.ramp(value, lo - soft, lo + soft), n.math("SUBTRACT", 1.0, n.ramp(value, hi - soft, hi + soft)))


def mottle(n, c, dark, light, amount, size):
    """Blotches of two more shades, too small to show where a tile ends."""
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.62 / size, 2), 0.5, 0.6), amount), c, rgb(light))
    return n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.85 / size, 2), 0.55, 0.65), amount), c, rgb(dark))


def deck(n, c, r):
    # Distance from the edge with the broad band. Blender's y runs against the maps'.
    far = n.math("ADD", n.new("SeparateXYZ", {0: n.pos}).outputs[1], HALF)
    c = mottle(n, c, 0x7C5426, 0xAE7C52, 0.65, 1.2)
    bands = n.math("SUBTRACT", 1.0, line(n, far, 5, 21))
    glint = n.math("MAXIMUM", line(n, far, 1, 3), line(n, far, 22, 23))
    blue = n.mix(n.math("MULTIPLY", glint, 0.75), rgb(0x284C8A), rgb(0x325A9C))
    blue = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.7, 2), 0.5, 0.62), 0.35), blue, rgb(0x325A9C))
    seam = n.math("MAXIMUM", line(n, far, 4.8, 5.1), line(n, far, 20.9, 21.2))
    c = n.mix(n.math("MULTIPLY", seam, 0.45), n.mix(bands, c, blue), rgb(0x2C3A58))
    return c, n.math("SUBTRACT", r, n.math("MULTIPLY", bands, 0.25)), (n.math("SUBTRACT", 1.0, seam), 0.08)


def panels(n, c, r):
    """Upright panels, three to a tile, with a soft joint between them."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
    at = n.math("FRACT", n.math("DIVIDE", n.math("ADD", x, 48), 8))
    joint = n.math("SUBTRACT", 1.0, n.ramp(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", at, 0.5)), 8), 0.1, 1.3))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.9, 3), 0.42, 0.7), 0.25), c, rgb(0x080F2C))
    return n.mix(n.math("MULTIPLY", joint, 0.5), c, rgb(0x080F2C)), r, (n.math("SUBTRACT", 1.0, joint), 0.12)


def ramp():
    k, f = Plan("ramp"), Finish("tube-ramp-far-lower", bevel=0)
    top = f.paint("deck", 0x9C6A3A, 0.8, custom=deck)
    side = f.paint("side", 0x111C38, 0.45, custom=panels)
    # Only seen when the upper half is shot away.
    core = f.paint("core", 0x4A4436, 0.85, custom=lambda n, c, r: (mottle(n, c, 0x1E130B, 0x6F6450, 0.9, 0.7), r, None))
    e, inside, under = HALF, (0, 0, 1), HEAD - FOLD
    k.face([(-e, -e, FOOT), (e, -e, HEAD), (e, e, HEAD), (-e, e, FOOT)], inside, top)
    k.face([(e, -e, HEAD), (e, e, HEAD), (e, e, under), (e, -e, under)], inside, top)
    for y in (-e, e):
        k.face([(-e, y, 0), (e, y, 0), (e, y, under), (e, y, HEAD), (-e, y, FOOT)], inside, side)
    k.face([(-e, -e, 0), (-e, e, 0), (-e, e, FOOT), (-e, -e, FOOT)], inside, side)
    k.face([(e, -e, 0), (e, e, 0), (e, e, under), (e, -e, under)], inside, core)
    k.face([(-e, -e, 0), (e, -e, 0), (e, e, 0), (-e, e, 0)], inside, core)
    k.done(256, occlusion=2.0, margin=4)


MODELS = {"tube-ramp-far-lower": entry(ramp, "35F28", "underside", "far side")}
