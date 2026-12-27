"""Stairs in the halls of the Offices and of Corporate HQ.

Sprites 06F160 to 06F167, 07F3, 07F7 and 07F8: stone steps with a red edge on
a solid block. A flight climbs a storey over two tiles, eight steps of six by 2.5. The first
step lies a hair over the floor, and the last one a step below the next floor. The back and
the wall under the first upper step are veined stone in the Offices and plain in the HQ.
At the left end of a flight in the Offices a wall takes up five units of the tile."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

FLOOR = 2  # the top of the floor slab
# A step of the hall stairs: its depth and rise, and how thick and deep its red edge is.
DEEP, RISE, EDGE, LIP = 6, 2.5, .6, .35
# Upright faces turn this far around the corner. If the dark side began right at the corner, it
# would show as a hair along every joint between two tiles of a flight.
TURN = .5


def breccia(n, c, r):
    """Dark stone with olive clouds, black seams and a few pale chips."""
    cloud, seam, chip = n.noise(.28, 4, distort=1.8), n.noise(.42, 3, distort=2.6), n.noise(1.1, 2)
    c = n.mix(n.math("MULTIPLY", n.ramp(cloud, .46, .62), .8), c, rgb(0x696130))
    c = n.mix(n.math("MULTIPLY", n.ramp(seam, .52, .62), .85), c, rgb(0x181512))
    c = n.mix(n.math("MULTIPLY", n.ramp(chip, .62, .72), .6), c, rgb(0x967159))
    return c, r, None


def hall(name, upper, wall, width=24):
    """Climbs toward -y. Both sides stand on the border of the tile."""
    def build():
        k, f = Plan("stairs"), Finish(name, bevel=0)
        tread = f.new("tread.paint", 0xC49E70, .42, vary=(0xA08E66, .3, .6))
        riser = f.new("riser.paint", 0xE2AF62, .4, vary=(0xEEC698, .45, .5))
        edge = f.new("edge.paint", 0x92281C, .5, vary=(0x65381C, .4, .5))
        side = f.new("side.paint", 0x2C241A, .5, vary=(0x1C1810, .2, .5))
        back = f.new("back.paint", 0x5A4A3C, .38, custom=breccia) if wall == "veined" else \
            f.new("back.paint", 0xEBC49E, .6, vary=(0xDDB590, .15, .4))
        x = width / 2
        base = (10 if upper else 0) + 2.25
        line = [(12, FLOOR)]
        faces = []

        def to(y, z, ink):
            faces.append((line[-1], (y, z), ink))
            line.append((y, z))

        if upper:
            to(12, base - RISE, back)
        for i in range(4):
            y, z = 12 - DEEP * i, base + RISE * i
            if i or upper:
                to(y - LIP, z - RISE, tread)
                to(y - LIP, z - EDGE, riser)
                to(y, z - EDGE, edge)
            to(y, z, edge)
            to(y - .45, z, edge)
        to(-12, line[-1][1], tread)
        to(-12, FLOOR, back)
        with k.part():
            for (y, z), (Y, Z), ink in faces:
                # The outline runs up the front and over the top, so the inside is on its left.
                k.face([(-x, y, z), (x, y, z), (x, Y, Z), (-x, Y, Z)], (0, (y + Y) / 2 - (Z - z), (z + Z) / 2 + (Y - y)), ink)
                if y == Y:
                    Y -= math.copysign(TURN, Z - z)
                    for s in (-x, x):
                        k.face([(s, y, z), (s, Y, z), (s, Y, Z), (s, y, Z)], (0, 0, 5), ink)
            for s in (-x, x):
                k.face([(s, y + (TURN if y == -12 else -TURN), z) for y, z in line], (0, 0, 5), side)
        # The part inside the floor, for the few places without one.
        ring = lambda z: [(a, b, z) for a, b in ((-x, -12), (x, -12), (x, 12), (-x, 12))]
        k.loft([ring(0), ring(FLOOR)], lambda band, j: side if j in (1, 3) or upper else riser)
        k.done(512, occlusion=2.5, margin=4)
    return build


UNSEEN = ("the side toward -x", "how the back goes on")
MODELS = {name: entry(hall(name, *how), tags, *UNSEEN) for name, how, tags in (
    ("hall-stairs-low", (0, "veined"), "06F162 06F167"),
    ("hall-stairs-high", (1, "veined"), "06F163 06F166"),
    ("hall-stairs-low-end", (0, "veined", 19), "06F160 06F164"),
    ("hall-stairs-high-end", (1, "veined", 19), "06F161 06F165"),
    ("hall-stairs-plain-low", (0, "plain"), "07F8"),
    ("hall-stairs-plain-high", (1, "plain"), "07F3 07F7"),
)}
