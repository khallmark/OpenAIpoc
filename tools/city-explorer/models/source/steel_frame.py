"""The steel frame under the floors of the Power Station, sprite 32F227.

The maps hold 1,577 of them, up to 208 in one sector, side by side and two storeys
high, so the tubes have few faces. Each tile has one thick post at its front corner and
thin ones about six units apart. Tubes run through at four levels, from edge to edge,
so that they go on in the next tile."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Places on both axes, counted from the middle of the tile. The thin posts and the
# tubes are placed as far apart as in the sprite, across the edge of the tile too.
THICK, THIN, TUBES = 10.55, (-8, -1.7, 4.6), (-1, 10.6)
LEVELS = (1, 6, 11, 16)
# A tile ends below 20, where the next one begins.
UP = 19.99


def steel_frame():
    k, f = Plan("frame"), Finish("steel-frame", bevel=0)
    ink = f.paint("steel", 0x4E5250, 0.55, vary=(0x343C39, 0.4, 0.5), grime=(0x1E2624, 0.4))
    line = (*THIN, THICK)
    for x in line:
        for y in line:
            thick = x == y == THICK
            # Thin posts of the outer rows stand back a little, behind the tubes.
            at = (x, y) if thick else (min(x, 10.1), min(y, 10.1))
            k.tube([(*at, 0), (*at, UP)], 1.4 if thick else 1, ink, 8 if thick else 6)
    for z in LEVELS:
        for c in TUBES:
            k.tube([(-12, c, z), (12, c, z)], 0.85, ink, 6)
            k.tube([(c, -12, z), (c, 12, z)], 0.85, ink, 6)
    k.done(512, occlusion=3.0, sharp=65, margin=4)


MODELS = {"steel-frame": entry(steel_frame, "32F227", "far side", "the tubes inside")}
