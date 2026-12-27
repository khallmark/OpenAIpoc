"""Glazed steel door of the Construction Yard, sprite 27L3.

A post with rivets, then a leaf with a window over five upright ribs. It runs along x
and fills its tile, so it meets the walls on both sides and the storey above. Both sides
are alike. The panes are single faces, one for each side, so that they never overlap."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A tile ends below 20, where the next one begins.
HALF, TOP = 12, 19.99
# Half the depth of the frame and of the sheet behind the ribs.
DEEP, SUNK = 1.5, 0.9
# The window, and the panel with the ribs.
LEFT, RIGHT, SILL, HEAD = -4.6, 9.8, 10.6, 18.7
LOW, HIGH = 1.8, 7.6


def door():
    k, f = Plan("door"), Finish("construction-door", bevel=0)
    steel = f.paint("frame", 0x68778C, 0.42, vary=(0x596161, 0.4, 0.4), grime=(0x414141, 0.35))
    post = f.paint("post", 0x516979, 0.42, vary=(0x305D92, 0.4, 0.5), grime=(0x344171, 0.3))
    lip = f.paint("lip", 0x758ECF, 0.35)
    sheet, rib = f.paint("sheet", 0x414141, 0.6), f.paint("rib", 0x717986, 0.4)
    pane = f.glass("pane", 0x82CBFF, 0.45)

    def bar(x, X, z, Z, ink=steel, deep=DEEP):
        k.block((x, -deep, z), (X, deep, Z), ink)

    bar(-HALF, -7, 0, TOP, post)
    bar(-7, LEFT, 0, TOP)
    bar(RIGHT, HALF, 0, TOP)
    bar(LEFT, RIGHT, HEAD, TOP)
    bar(LEFT, RIGHT, HIGH, SILL)
    bar(LEFT, RIGHT, 0, LOW)
    bar(LEFT, RIGHT, LOW, HIGH, sheet, SUNK)
    wide = (RIGHT - LEFT) / 5
    for i in range(5):
        x = LEFT + wide * (i + .5)
        for s in (-1, 1):
            a, b = sorted((s * SUNK, s * 1.35))
            k.block((x - .75, a, LOW), (x + .75, b, HIGH), rib)
    # A bright lip round the window, sloping in to the glass.
    around = lambda e, y: [(LEFT + e, y, SILL + e / TALL), (RIGHT - e, y, SILL + e / TALL), (RIGHT - e, y, HEAD - e / TALL), (LEFT + e, y, HEAD - e / TALL)]
    middle = ((LEFT + RIGHT) / 2, 0, (SILL + HEAD) / 2)
    for s in (-1, 1):
        out, back = around(0, s * DEEP), around(1, s * .15)
        for i in range(4):
            j, mid = (i + 1) % 4, _middle(out[i], out[(i + 1) % 4])
            away = tuple(m + (m - c) for m, c in zip(mid, middle))
            k.face([out[i], out[j], back[j], back[i]], (away[0], 0, away[2]), lip)
        k.face(back, (middle[0], 0, middle[2]), pane)
    k.done(512, occlusion=2.0, margin=4)


def _middle(p, q):
    return tuple((a + b) / 2 for a, b in zip(p, q))


MODELS = {"construction-door": entry(door, "27L3", "far side", "ends")}
