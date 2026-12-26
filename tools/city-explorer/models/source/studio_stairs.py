"""Broad painted stairs of the film studio, sprites 50F3 to 50F10: crimson boxes with
teal treads. One flight climbs a storey over two tiles and stands two to six wide, so
each half is one closed tile. The four ways it faces are turns of the same two files.

Drawn climbing towards -y. The art has five steps of two to a tile, the first level
with the floor and the last one step below the next floor. The map's collision blocks
squeeze in a sixth, which would leave a dip where the halves meet.

The sprites leave the faces between the halves raw. They show once the other half is
shot away. The far end is only drawn for the two ways that turn it to the camera, and
is painted there, so it is painted here for all four."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF, STEPS, RUN, RISE = 12, 5, 4.8, 2
# How far a tread stands out over its riser, and how thick its edge is.
NOSE, EDGE = 0.3, 0.35
# A tile ends below 20, where the next one begins.
UP = 19.99


def stairs(name, base):
    """base: height at which this half begins to climb."""
    def build():
        k, f = Plan("stairs"), Finish(name, bevel=0)
        box = f.paint("box", 0xA22C5C, 0.6, vary=(0x7E2249, 0.4, 0.4), grime=(0x3A1826, 0.35))
        tread = f.paint("tread", 0x3F8C70, 0.7, vary=(0x377C68, 0.35, 0.5), grime=(0x1F4A42, 0.3))
        raw = f.paint("raw", 0x7A5A48, 0.9, vary=(0x33231C, 0.9, 0.7))
        # u runs uphill from the lower edge of the tile.
        at = lambda x, u, z: (x, HALF - u, min(z, UP))

        def flat(points, away, ink):
            """A face that turns away from a point inside the stairs."""
            k.face([at(*p) for p in points], at(*away), ink)

        def across(u, z, U, Z, away, ink):
            flat([(-HALF, u, z), (HALF, u, z), (HALF, U, Z), (-HALF, U, Z)], (0, *away), ink)

        with k.part():
            if base:
                across(0, 0, 0, base, (1, 1), raw)
                # The top tread of the lower half goes on under the first nosing.
                across(0, base, NOSE, base, (0, base - 1), tread)
            for i in range(STEPS):
                u, end, low = i * RUN, (i + 1) * RUN, base + i * RISE
                top, lip = low + RISE, low + RISE - EDGE
                back = end if i == STEPS - 1 else end + NOSE
                across(u + NOSE, low, u + NOSE, lip, (u + NOSE + 1, low), box)
                across(u, lip, u + NOSE, lip, (u, lip + 1), tread)
                across(u, lip, u, top, (u + 1, top), tread)
                across(u, top, back, top, (u, top - 1), tread)
                for x in (-HALF, HALF):
                    # The flank in upright strips, and the end of the tread on it.
                    flat([(x, u + NOSE, 0), (x, back, 0), (x, back, lip), (x, u + NOSE, lip)], (0, u + 2, 1), box)
                    flat([(x, u, lip), (x, back, lip), (x, back, top), (x, u, top)], (0, u + 2, top), tread)
            if base:
                for x in (-HALF, HALF):
                    flat([(x, 0, 0), (x, NOSE, 0), (x, NOSE, base), (x, 0, base)], (0, 0, 1), box)
            high = base + STEPS * RISE
            across(24, 0, 24, high - EDGE, (23, 1), box if base else raw)
            across(24, high - EDGE, 24, high, (23, high - 1), tread)
        k.done(256, occlusion=0.8, margin=4)
    return build


MODELS = {
    "studio-stairs-lower": entry(stairs("studio-stairs-lower", 0), "50F3 50F5 50F8 50F10"),
    "studio-stairs-upper": entry(stairs("studio-stairs-upper", 10), "50F4 50F6 50F7 50F9", "far end of 50F4 and 50F6"),
}
