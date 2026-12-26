"""Side walls of the X-COM Base's stairs, whose top climbs with the flight.

Sprites 37L17, 37L19, 37L26, 37L27, 37L32, 37L33, 37R17, 37R26, 37R28 and 37R29. They
are one wall in two lengths. The upper part starts at half a storey, with a post at its
low end. The lower part starts at the floor. Both climb along +x, and both sides are
finished alike, so half a turn gives the wall that comes down.

The sprites climb from 1 to 11 and from 11 to 21, cut off at 20. Here the lower part
starts at 0 and the upper one ends at 20, so that a run over two storeys has no notch.
The left walls of the original lie in the shade and the right ones in the light. The
full walls beside them keep that paint, so each side has its own colors here."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A tile ends below 20, where the next one begins.
HALF, UP = 12, 19.99
# Half the depth of the frame, which is flush with the full walls, and of the panel.
DEEP, SUNK = 1.5, 1.05
# How far the sloping band reaches down, and where the post at the low end stops.
BAND, POST = 5.6, -4.4
SHADE = dict(stone=0x36362E, fleck=0x514934, edge=0x717169, panel=0x412414, stain=0x301810)
LIGHT = dict(stone=0x75756A, fleck=0xA08C5C, edge=0x969696, panel=0x924134, stain=0x7D3C20)


def slab(k, outline, deep, ink, open_edges=()):
    """A convex piece through the wall. Edges in open_edges lie against another piece."""
    middle = [sum(p[i] for p in outline) / len(outline) for i in (0, 1)]
    inside = (middle[0], 0, middle[1])
    with k.part():
        for y in (-deep, deep):
            k.face([(x, y, z) for x, z in outline], inside, ink)
        for i, (p, q) in enumerate(zip(outline, outline[1:] + outline[:1])):
            if i not in open_edges:
                k.face([(p[0], -deep, p[1]), (q[0], -deep, q[1]), (q[0], deep, q[1]), (p[0], deep, p[1])], inside, ink)


def wall(name, low, high, colors):
    slant = (high - low) / (2 * HALF)
    top = lambda x: low + slant * (x + HALF)
    under = lambda x: top(x) - BAND

    def build():
        k, f = Plan("wall"), Finish(name, bevel=0)
        stone = f.paint("stone", colors["stone"], 0.6, vary=(colors["fleck"], 0.32, 0.4), wear=(colors["edge"], 0.5))
        panel = f.paint("panel", colors["panel"], 0.7, vary=(colors["stain"], 0.5, 0.6), grime=(colors["stain"], 0.4))
        if low:
            slab(k, [(-HALF, under(-HALF)), (HALF, under(HALF)), (HALF, high), (-HALF, low)], DEEP, stone)
            slab(k, [(-HALF, 0), (POST, 0), (POST, under(POST)), (-HALF, under(-HALF))], DEEP, stone, (2,))
            slab(k, [(POST, 0), (HALF, 0), (HALF, under(HALF)), (POST, under(POST))], SUNK, panel, (2, 3))
            # The end of the brace that goes on in the full wall.
            slab(k, [(1.4, 7.4), (HALF, 3), (HALF, 5.8), (3, 9.6)], DEEP, stone)
        else:
            foot = BAND / slant - HALF
            slab(k, [(-HALF, 0), (foot, 0), (HALF, under(HALF)), (HALF, high)], DEEP, stone)
            slab(k, [(foot, 0), (HALF, 0), (HALF, under(HALF))], SUNK, panel, (2,))
        k.done(256, occlusion=2.0, margin=4)
    return build


MODELS = {name: entry(wall(name, *size), tags, "far side", "ends") for name, size, tags in (
    ("base-stair-wall-upper-shade", (11, UP, SHADE), "37L17 37L19 37L32 37L33"),
    ("base-stair-wall-lower-shade", (0, 11, SHADE), "37L26 37L27"),
    ("base-stair-wall-upper-light", (11, UP, LIGHT), "37R28 37R29"),
    ("base-stair-wall-lower-light", (0, 11, LIGHT), "37R17 37R26"),
)}
