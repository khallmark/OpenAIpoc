"""Railings of the Sewage Works and the slums: the deck railing in rusty brown.

Sprites 19L21 to 19L27 and 19R22 to 19R28. They have the outlines and the brass
handrail of 02L8 to 02L14 and 02R7 to 02R13, and only the blue of the lattice
differs, so the shapes come from railings.py."""

from railings import *

USES = ["railings.py", "tabletop_parts.py"]


def rusty(name, *size):
    def build():
        # A material is made once for each name, so these stay when the railing asks for its blue.
        f = Finish(name, bevel=0)
        worn = dict(vary=(0x7C6250, 0.35, 0.45), grime=(0x4A392C, 0.45))
        f.paint("frame", 0x9C907B, 0.5, **worn)
        f.paint("lattice", 0x94846C, 0.55, **worn)
        railing(name, *size)()
    return build


MODELS = {name: entry(rusty(name, *size), tags, "far side", "how the bars cross") for name, size, tags in (
    ("sewer-railing", (0,), "19L21 19R22"),
    ("sewer-railing-stairs", (5, 10, 0, UP), "19L25 19L22 19R25 19R27"),
    ("sewer-railing-stairs-below", (15, 10, 0, UP), "19L24 19L23 19R24 19R26"),
    ("sewer-railing-stairs-above", (-5, 10, 0, UP), "19L26 19L27 19R28 19R23"),
)}
