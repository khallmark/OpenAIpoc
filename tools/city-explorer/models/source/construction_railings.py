"""Railings of the construction site: the deck railing in bare gray steel.

Sprites 27L32, 27L36 to 27L38 and 27R33 to 27R38. They have the outlines of the blue
and gilt railings in railings.py, so the shapes come from there. The maps hold 3,096."""

import railings
from tabletop_parts import *

USES = ["railings.py", "tabletop_parts.py"]


def steel(name, *size):
    def build():
        # A finish that is already there keeps its look when the railing asks for it.
        f = Finish(name, bevel=0)
        dull = dict(vary=(0x747373, 0.45, 0.45), grime=(0x4A4A4A, 0.45))
        f.paint("handrail", 0x828282, 0.42, vary=(0x6E6E6E, 0.35, 0.35), grime=(0x404040, 0.35))
        f.paint("frame", 0x949292, 0.5, **dull)
        f.paint("lattice", 0x979493, 0.5, **dull)
        railings.railing(name, *size)()
    return build


MODELS = {name: entry(steel(name, *size), tags, "far side", "how the bars cross") for name, size, tags in (
    ("construction-railing", (0,), "27L32 27R33"),
    ("construction-railing-stairs", (5, 10, 0, railings.UP), "27L36 27R36 27R37"),
    ("construction-railing-stairs-below", (15, 10, 0, railings.UP), "27L37 27R35 27R38"),
    ("construction-railing-stairs-above", (-5, 10, 0, railings.UP), "27L38 27R34"),
)}
