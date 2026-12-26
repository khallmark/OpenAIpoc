"""The paved streets, parts 14 to 30 and 43 to 51. Cars ride on them, so keep every surface.

The junctions 43 to 47 are as narrow as the bridges they join. The approaches 48 to 51
are that narrow at one end and as wide as a street at the other.

straight, tee and crossing are pictures of road, with u along it from 0 to 32 and v
across it from -16 to 16. girder is the ribbed trim, with u in ribs and v down it.

  blender -b -t 2 --factory-startup --python-exit-code 1 -P source/city_streets_parts.py
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_parts import Part, export  # noqa: E402

TOP, DEPTH = 2, 2
# Quarter turns of the tees and of the bends, whose curve starts around (-16, -16).
TEES = {26: 0, 27: 1, 28: 2, 29: 3, 43: 0, 44: 1, 45: 2, 46: 3}
BENDS = {22: 0, 23: 2, 24: 1, 25: 3}
HALF, EDGE = 11, 16  # From the middle to the side of a bridge and of a street
# Each approach is wide at one end of its road: along x or y, towards + or -. Its sprite places
# the two slants, on the - and + side of the road, by where they leave the narrow deck.
APPROACHES = {48: ("x", -1, (-2, -6)), 49: ("y", -1, (-2, -6)),
              50: ("x", 1, (-2, 2)), 51: ("y", 1, (-2, 2))}
STEEL = 86


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def mapped(name, *places):
    """Paint the four corners of one face with these places in the picture."""
    corner = iter(places)
    return name, lambda *_: next(corner)


def bend(part, k):
    """Sweep the straight road round a corner and fan its outer sidewalk to the square edge."""
    def quad(points, *places):
        part.quad(*((*turn(x, y, k), TOP) for x, y in points), mapped("straight", *places))

    def arc(i, r):
        a = i * math.pi / 48
        return r * math.cos(a) - 16, r * math.sin(a) - 16

    def edge(i):
        return (16, 32 * i / 12 - 16) if i <= 12 else (16 - 32 * (i - 12) / 12, 16)

    for i in range(24):
        j = i + 1
        quad((arc(i, 0), arc(i, 5), arc(j, 5), arc(j, 0)),
             (4, -16), (i / 3, -11), (j / 3, -11), (4, -16))
        for r, s in ((5, 14), (14, 18), (18, 27)):
            quad((arc(i, r), arc(i, s), arc(j, s), arc(j, r)),
                 (i, r - 16), (i, s - 16), (j, s - 16), (j, r - 16))
        u = (i % 12) * 8 / 3
        v = u + 8 / 3
        quad((arc(i, 27), edge(i), edge(j), arc(j, 27)), (u, 11), (u, 16), (v, 16), (v, 11))


def girder(part, b, a):
    """The ribbed side of a deck between two corners of its top, with a rib every 4 units."""
    (x, y), (X, Y), length = a, b, math.dist(a, b)
    # The ribs run on from tile to tile, except round the slant of an approach.
    u = 0 if x != X and y != Y else (16 + (x * (X - x) + y * (Y - y)) / length) / 4
    v = u + length / 4
    part.quad((*a, TOP), (*b, TOP), (*b, TOP - DEPTH), (*a, TOP - DEPTH),
              mapped("girder", (u, 0), (v, 0), (v, 1), (u, 1)))


def slab(part, corners, paint):
    """A piece of a deck with its underside. Corners go round like those of a top."""
    part.quad(*((x, y, TOP) for x, y in corners), paint)
    part.quad(*((x, y, TOP - DEPTH) for x, y in corners[::-1]), STEEL, .87)


def junction(part, picture, k):
    """Bands as wide as a bridge that cross, with the corners between them left open."""
    def paint(x, y, z):
        along, across = turn(x, y, k)
        return along + 16, across

    arms = [0, 2, 3] + [1] * (picture == "crossing")  # Towards +x, -x, -y and +y before the turn
    for i in range(4):
        a, b, c, d = (turn(*p, i - k) for p in ((HALF, -HALF), (EDGE, -HALF), (EDGE, HALF), (HALF, HALF)))
        if i in arms:
            slab(part, (a, b, c, d), (picture, paint))
            for p, q in ((a, b), (b, c), (c, d)):
                girder(part, p, q)
        else:
            girder(part, a, d)
    slab(part, ((-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)), (picture, paint))


def approach(part, axis, wide, starts):
    """A bridge that widens to a street, with a slant of 45 degrees on each side."""
    def point(s, w):
        return (s, w) if axis == "x" else (w, s)

    def paint(x, y, z):
        return (x + 16, y) if axis == "x" else (16 - y, x)

    def ring(*corners):
        """The corners in the order of a top."""
        around = [point(*c) for c in corners]
        area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(around, around[1:] + around[:1]))
        return around if area > 0 else around[::-1]

    cuts = sorted({-EDGE, EDGE, *starts})
    for s, e in zip(cuts, cuts[1:]):
        slab(part, ring((s, -HALF), (e, -HALF), (e, HALF), (s, HALF)), ("straight", paint))
    for side, start in zip((-1, 1), starts):
        inner, outer, tip = side * HALF, side * EDGE, start + wide * (EDGE - HALF)
        # Every corner of the deck is a corner of the walk too, so no seam can open between them.
        kerb = [s for s in cuts if (s - start) * wide >= 0][::wide]    # From the slant to the wide end
        for s, e in zip(kerb, kerb[1:-1]):
            slab(part, ring((s, inner), (e, inner), (tip, outer), (tip, outer)), ("straight", paint))
        slab(part, ring((kerb[-2], inner), (tip, outer), (wide * EDGE, outer), (wide * EDGE, inner)), ("straight", paint))
        bare = [s for s in cuts if (s - start) * wide <= 0]
        edges = [((s, inner), (e, inner)) for s, e in zip(bare, bare[1:])]
        edges += [((start, inner), (tip, outer)), ((tip, outer), (wide * EDGE, outer)),
                  ((wide * EDGE, outer), (wide * EDGE, inner))]
        for a, b in edges:
            a, b = point(*a), point(*b)
            # Go round the middle of the deck the same way as its top.
            if a[0] * b[1] - a[1] * b[0] < 0:
                a, b = b, a
            girder(part, a, b)
    for s in (-EDGE, EDGE):
        a, b = point(s, -HALF), point(s, HALF)
        girder(part, *((a, b) if a[0] * b[1] - a[1] * b[0] > 0 else (b, a)))


def street(tile):
    part = Part(f"scenery-{tile}")
    if tile in APPROACHES:
        approach(part, *APPROACHES[tile])
        return part
    if tile >= 43:
        junction(part, "tee" if tile in TEES else "crossing", TEES.get(tile, 0))
        return part
    if tile in BENDS:
        bend(part, BENDS[tile])
    else:
        picture = "tee" if tile in TEES else "crossing" if tile == 30 else "straight"
        k = TEES.get(tile, 0 if tile == 30 else tile % 2)

        def road(x, y, z):
            along, across = turn(x, y, k)
            return along + 16, across

        part.quad((-16, -16, TOP), (16, -16, TOP), (16, 16, TOP), (-16, 16, TOP), (picture, road))
    # The code turned a bend together with its sides, so start them at the same corner.
    for i in range(4):
        a, b = (turn(x, -16, i + BENDS.get(tile, 0)) for x in (-16, 16))
        if tile == 19:
            girder(part, a, b)
        else:
            part.quad((*a, TOP), (*b, TOP), (*b, TOP - DEPTH), (*a, TOP - DEPTH), 26)
    if tile in (18, 19):
        for i in (-1, 1):
            for j in (-1, 1):
                strut(part, i, j, tile == 19)
    return part


def strut(part, i, j, turned):
    """A ribbed leg that leans outwards across the road. On street 18 its top is the foot of
    crosshead 949 in city_supports_parts.py. Its foot stays on the sidewalk, inside the tile."""
    low, high, r, s, rib, lean = 6, 10, 7.3, 8.7, 10.9, 6
    ring = [(low, low), (high, low), (high, r), (rib, r), (rib, s), (high, s),
            (high, high), (s, high), (s, rib), (r, rib), (r, high), (low, high)]

    def place(x, y, z):
        # Between the foot and the top the leg leans along y, or along x when it is turned.
        if z == TOP:
            y = min(y + lean, EDGE)
        return (j * y, i * x, z) if turned else (i * x, j * y, z)

    # Each mirror image, and the exchange of the axes, turns the corners the other way round.
    back = (i * j < 0) != turned
    if back:
        ring.reverse()
    for (x, y), (X, Y) in zip(ring, ring[1:] + ring[:1]):
        a, b, c, d = place(x, y, TOP), place(X, Y, TOP), place(X, Y, 16), place(x, y, 16)
        across, along = c[1] - d[1], d[0] - c[0]    # Where the face looks
        bright = along > 0 or across < 0
        light = (1 if along > 0 else .86) if along else (.87 if across > 0 else .97)
        if rib in (x, y) and rib in (X, Y):
            ink = 78 if bright else 85
        elif rib in (x, y, X, Y):
            ink = 80 if bright else 84
        else:
            ink = 80 if bright else 83
        part.quad(a, b, c, d, ink, light)
    for x, X, y, Y in ((low, high, low, high), (high, rib, r, s), (r, s, high, rib)):
        corners = [place(*c, 16) for c in ((x, y), (X, y), (X, Y), (x, Y))]
        part.quad(*corners[::-1 if back else 1], 77)


export("city-streets.glb", [street(tile) for tile in (*range(14, 31), *range(43, 52))])
