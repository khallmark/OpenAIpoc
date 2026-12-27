"""Build city-white-lab.glb in Blender without game data."""

import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def shell(part, outline, profile, centre):
    # Each course runs all the way round, including the return under the eaves.
    rings = [[(*point, z) for point in outline(inset)] for z, inset, _ in profile]
    for (_, _, paint), (low, high) in zip(profile[1:], pairwise(rings), strict=True):
        for i, (a, b) in enumerate(pairwise(low + low[:1])):
            if a[2] == high[i][2] and (a[0] == b[0] == high[i][0] or a[1] == b[1] == high[i][1]):
                continue  # No ledge at a flush end.
            part.quad(a, b, high[(i + 1) % len(high)], high[i],
                      paint[i] if isinstance(paint, list) else paint)
    for ring, ink in ((rings[0][::-1], 26), (rings[-1], 16)):
        for i in range(0, len(ring), 2):
            part.quad((*centre, ring[0][2]), ring[i], ring[i+1], ring[(i+2) % len(ring)], ink)


def deck():
    part = Part("tile-226")
    back = -16.6  # Meet the inset of the upper hall roof.

    def platform(d):
        r = 16 - d
        return [(-r, back), (r, back), (r, r), (-r, r)]

    # The canopy steps out above the red lintel of the separate entrance (230).
    shell(part, platform, [(0, 2, None), (2.7, 2, [25, 146, 123, 21]),
                           (4.5, 2, [26, 145, 7, 21]), (5, 2, 16), (5, 0, 19),
                           (7, 0, [21, 145, 188, 20])], (0, 0))
    for s in (-1, 1):
        jamb = [(14*s, 14), (14*s, 15), (11*s, 15), (11*s, 14)]
        for (a, b), ink in zip(pairwise(jamb), (25, 188, 21), strict=True):
            part.quad((*a, 0), (*b, 0), (*b, 5), (*a, 5), ink)

    def nose(d):
        r = 8.5 - d
        side = [(r, back + i * (4 - back) / 7) for i in range(7)]
        arc = [(r * cos(i*pi/8), 4 + r * sin(i*pi/8)) for i in range(9)]
        return side + arc + [(-x, y) for x, y in reversed(side)] + [(0, back)]

    # Narrow cobalt panes alternate with wine-coloured mullions. The bright panes
    # on the nose turn deep blue on the shaded flank.
    glass = [11, 159] * 4 + [11, 159, 9, 159, 7, 159, 8, 159] + [9, 159] * 4
    fascia = [145] * 7 + [145, 146, 27, 26, 25, 190, 188, 187] + [187] * 7 + [24, 24]
    shell(part, nose, [(7, .6, None), (8, .6, 26), (12, .6, glass),
                       (12, 0, 25), (16, 0, fascia)], (0, 0))
    return part


def halls():
    part = Part("white-lab-halls")
    # The two wings meet on x=13. Only the taller wing exposes its square end,
    # above the lower roof. Carry the white sills around both curved ends.
    for side, axis, roof in ((1, 29, 26), (-1, -22, 32)):
        def wing(d):
            r = 16 - d
            arc = [(axis + side*r*sin(i*pi/8), -side*r*cos(i*pi/8)) for i in range(9)]
            ring = [(13, -side*r)] + arc + [(13, side*r), (13, 0)]
            # The centre cell (934) fills the entire depth below the rear wall.
            # Keep this straight run flush rather than recessing it behind 934.
            return [(x, -16.05 if y == -r else y) for x, y in ring]

        # Light falls on +Y; the shadow rolls from grey to olive around +X.
        wall = [25, 26, 27, 146, 145, 145, 27, 25, 190, 188, 145, 145]
        glass = [10, 11, 11, 11, 11, 10, 9, 8, 7, 7, 10, 10]
        if side < 0:
            wall = [188, 188, 187, 187, 188, 189, 20, 21, 23, 25, 145, 145]
            glass = [6, 6, 6, 7, 7, 8, 8, 9, 10, 10, 10, 10]
        shell(part, wing, [(0, .5, None), (9, .5, wall), (10.5, .5, glass),
                           (13, 0, wall), (13, .5, 16), (20, .5, wall),
                           (21.5, .5, glass), (roof - 2, 0, wall),
                           (roof - 2, .6, 16), (roof, .6, wall)], (axis, 0))
    return part


if __name__ == "__main__":
    export("city-white-lab.glb", [deck(), halls()])
