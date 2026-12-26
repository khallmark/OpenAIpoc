"""The steel truss under the floors of the city's buildings.

Sprite 04F184, on nine tilesets. The maps hold 53,447 of them, up to 3,190 in one sector,
side by side and on top of each other, so a tile has few triangles.

A storey has four square frames, six steps apart. Bars cross each frame from corner to
corner, a thin post stands in every corner, and on all four sides a brace falls by one
frame towards +x or +y. Two tiles that meet show the same frames, posts and braces on both
sides of their joint, so a run goes on in every direction.

A piece leaves out what another one covers, and all undersides: no view of the maps looks up."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A frame is two units wide and two steps high, a post one unit square.
WIDE, HIGH, POST = 2, 2, 1
# The tops of the frames. The lowest lies just clear of the floor, which is two steps
# thick, and the highest just below the top of a wall on the same tile. Its sides go on to
# LID, where the next storey begins. A crossing bar lies a little lower than its frame,
# and the second a little lower than the first, so that no two tops share a plane.
TOPS = (2.24, 8, 14, 19.9)
LID = 19.99
STEP = .08
# Half the width of a crossing bar, measured along x, and its height.
SLIM, THIN = 1, 1
# How far a brace falls over a tile, its height, and its depth. It stays behind the inner
# side of the posts.
FALL, BRACE, DEEP = 6, 1, .9
# The outer sides stand this far inside the tile. A wall on the same edge has its own outer
# side there, and the two would flicker. The tops reach the edge, so that a run has no gaps.
SIDE = E - .05


def frame(k, top, ink, lid):
    # The lowest reaches down to the storey below.
    foot = 0 if top == TOPS[0] else top - HIGH
    ring = lambda half, z: [(x, y, z) for x, y in corners(half, half)]
    inner = E - WIDE
    for i in range(4):
        j = (i + 1) % 4
        outside, inside = ring(E, foot), ring(inner, foot)
        middle = [(p + q) / 2 for p, q in zip(outside[i], inside[j])][:2] + [(foot + top) / 2]
        high = LID if top == TOPS[-1] else top
        side = lambda half: [ring(half, foot)[i], ring(half, foot)[j], ring(half, high)[j], ring(half, high)[i]]
        k.face(side(SIDE), middle, ink)
        k.face(side(inner), middle, ink)
        k.face([ring(E, top)[i], ring(E, top)[j], ring(inner, top)[j], ring(inner, top)[i]], middle, lid)


def cross(k, top, ink):
    """Two bars from corner to corner of a frame. They end inside it."""
    end = E - WIDE + .5
    for way, high in ((-1, top - STEP), (1, top - 2 * STEP)):
        a, b = (-end, -end * way), (end, end * way)
        # Moving along x by SLIM keeps the ends on the lines of the frame.
        at = lambda p, s, z: (p[0] + s * SLIM / 2, p[1] - s * way * SLIM / 2, z)
        middle, low = (0, 0, high - THIN / 2), max(0, high - THIN)
        for s in (-1, 1):
            k.face([at(a, s, low), at(b, s, low), at(b, s, high), at(a, s, high)], middle, ink)
        k.face([at(a, -1, high), at(b, -1, high), at(b, 1, high), at(a, 1, high)], middle, ink)


def posts(k, ink):
    """Between the frames. The two inner sides run through, as the frames cover them."""
    for x, y in corners(1, 1):
        o, i = SIDE, E - POST
        middle = (x * (E - POST / 2), y * (E - POST / 2), 10)
        for low, high in zip(TOPS, TOPS[1:]):
            z, Z = low, high - HIGH
            k.face([(x * o, y * o, z), (x * i, y * o, z), (x * i, y * o, Z), (x * o, y * o, Z)], middle, ink)
            k.face([(x * o, y * o, z), (x * o, y * i, z), (x * o, y * i, Z), (x * o, y * o, Z)], middle, ink)
        z, Z = TOPS[0] - .1, TOPS[-1] - HIGH + .1
        k.face([(x * i, y * o, z), (x * i, y * i, z), (x * i, y * i, Z), (x * i, y * o, Z)], middle, ink)
        k.face([(x * o, y * i, z), (x * i, y * i, z), (x * i, y * i, Z), (x * o, y * i, Z)], middle, ink)


def braces(k, ink, lid):
    """Each falls from below one frame to the top of the next lower one."""
    slope = FALL / 24
    for swap in (False, True):
        for s in (-1, 1):
            turn = lambda x, y, z: (y, x, z) if swap else (x, y, z)
            for low, high in zip(TOPS, TOPS[1:]):
                roof, floor = high - HIGH, low
                # Along the tile: where the brace leaves the frame above and enters the one below.
                upper = lambda x: roof + BRACE - slope * (x + 12)
                reach = lambda z, lift: (roof + lift - z) / slope - 12
                start = -E + POST
                out, back = s * SIDE, s * (E - DEEP)
                middle = turn(0, s * (E - DEEP / 2), upper(0) - BRACE / 2)
                a, b, c, d = reach(roof, BRACE), reach(floor, BRACE), reach(floor, 0), start
                # The outer side stops at the post, and the inner one runs into it.
                k.face([turn(d, out, roof), turn(a, out, roof), turn(b, out, floor), turn(c, out, floor), turn(d, out, upper(d) - BRACE)], middle, ink)
                k.face([turn(-12 + .1, back, roof), turn(a, back, roof), turn(b, back, floor), turn(c, back, floor)], middle, ink)
                k.face([turn(a, out, roof), turn(b, out, floor), turn(b, back, floor), turn(a, back, roof)], middle, lid)


def truss():
    k, f = Plan("truss"), Finish("foundation-truss", bevel=0)
    # The sprite shows grey sides under olive tops. Its darker right side is only shade.
    side = f.steel("side", 0x42433C, 0.6, 0.25, vary=(0x373A2C, 0.3, 0.6), grime=(0x1A1C10, 0.45))
    top = f.steel("top", 0x3E4A20, 0.6, 0.25, vary=(0x484C3A, 0.3, 0.45), grime=(0x1E240C, 0.4))
    for high in TOPS:
        frame(k, high, side, top)
        cross(k, high, top)
    posts(k, side)
    braces(k, side, top)
    k.done(256, occlusion=2.5, margin=3)


MODELS = {"foundation-truss": entry(truss, "04F184", "far sides", "undersides are open")}
