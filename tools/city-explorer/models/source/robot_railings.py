"""Railings of the Robot Factory: the deck railing with a handrail in hazard stripes.

Sprites 23L11 to 23L17, 23L57 and 23R12 to 23R18, which the maps place 863 times. Their
lattice is that of the police railings, pixel for pixel, so railings.py builds the shape
here too, and only the paint of the handrail differs.

The stripes are two units wide, so that six pairs fill a tile. Yellow lies across both
ends, where it goes on in the next tile, whichever way round the model stands."""

from railings import UP, railing
from tabletop_parts import *

USES = ["railings.py", "tabletop_parts.py"]


def striped(name, *size):
    plain = railing(name, *size)

    def hazard(n, color, rough):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
        # The cosine is 1 in the middle of a yellow stripe and -1 in the middle of a red one.
        red = n.ramp(n.math("COSINE", n.math("MULTIPLY", x, TAU / 4)), 0.08, -0.08)
        return n.mix(red, color, rgb(0xC41C0E)), rough, None

    def build():
        # A paint is made once, so the railing takes this one for its handrail.
        Finish(name, bevel=0).paint("handrail", 0xCFA92B, 0.34, custom=hazard, vary=(0xBA9669, 0.35, 0.35), grime=(0x4A3A18, 0.35))
        plain()
    return build


MODELS = {name: entry(striped(name, *size), tags, "far side", "how the bars cross") for name, size, tags in (
    ("robot-railing", (0,), "23L11 23R12"),
    ("robot-railing-stairs", (5, 10, 0, UP), "23L15 23L16 23R16 23R18"),
    ("robot-railing-stairs-below", (15, 10, 0, UP), "23L17 23R15 23R17"),
    ("robot-railing-stairs-above", (-5, 10, 0, UP), "23L12 23L13 23L57 23R13 23R14"),
)}
