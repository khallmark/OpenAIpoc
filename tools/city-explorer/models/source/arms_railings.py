"""Railings of the Arms Factory: a red and yellow handrail over a grey lattice.

Sprites 22L10, 22L11, 22L14 to 22L16, 22L48 and 22R11 to 22R17. They are the deck
railings of railings.py in other paint, and share its shape, so both meet at the same
corners and heights."""

from railings import UP, railing
from tabletop_parts import *

USES = ["railings.py", "tabletop_parts.py"]


def warning(n, c, r):
    """Stripes two units wide, six pairs to a tile. A tile begins and ends in the middle
    of a red one, so they go on in the next tile whichever way that one is turned."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
    yellow = n.math("GREATER_THAN", n.math("FLOORED_MODULO", n.math("ADD", x, 1.0), 4.0), 2.0)
    return n.mix(yellow, c, rgb(0xD2AC2A)), r, None


def painted(name, *size):
    shape = railing(name, *size)

    def build():
        # The shape asks for its paints by these names, and takes the ones made here.
        f = Finish(name, bevel=0)
        dusty = dict(vary=(0xA2A3A6, 0.45, 0.45), grime=(0x414244, 0.4))
        f.paint("handrail", 0xB81E10, 0.38, custom=warning, grime=(0x3A1A10, 0.3))
        f.paint("frame", 0x8A8B8E, 0.45, **dusty)
        f.paint("lattice", 0x808184, 0.48, **dusty)
        shape()
    return build


MODELS = {name: entry(painted(name, *size), tags, "far side", "how the bars cross") for name, size, tags in (
    ("arms-railing", (0,), "22L10 22R11"),
    ("arms-railing-stairs", (5, 10, 0, UP), "22L14 22L15 22R15 22R17"),
    # The same railing a storey further up, below the floor and above it.
    ("arms-railing-stairs-below", (15, 10, 0, UP), "22L16 22R14 22R16"),
    ("arms-railing-stairs-above", (-5, 10, 0, UP), "22L11 22L48 22R12 22R13"),
)}
