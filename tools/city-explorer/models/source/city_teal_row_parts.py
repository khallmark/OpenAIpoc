"""Build city-teal-row.glb with Blender in factory mode."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def block(part, x, y, w, d, low, high, sides, cap=None, underside=None):
    corners = [(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)]
    bottom = [(*p, low) for p in corners]
    top = [(*p, high) for p in corners]
    for i, ink in enumerate(sides):
        if ink is None:
            continue
        j = (i + 1) % 4
        part.quad(bottom[i], bottom[j], top[j], top[i], ink)
    if cap is not None:
        part.quad(*top, cap)
    if underside is not None:
        part.quad(*reversed(bottom), underside)


BRICK = (123, 75, 179, 75)
BELT = (109, 87, 107, 147)


def piers(tile):
    part = Part(f"tile-{tile}")
    belt = 4 if tile == 157 else 9
    for x in (-12, 12):
        for y in (-12, 12):
            block(part, x, y, 4, 4, 0, belt, BRICK, underside=87)
            block(part, x, y, 4, 4, belt, belt + 2, BELT)
            block(part, x, y, 4, 4, belt + 2, 16, BRICK, 69 if tile == 156 else 84)
    # Carry the two rear runs over openings rather than filling the entire arcade.
    block(part, 0, -12, 8, 4, 11, 16, (123, None, 75, None), 84, 87)
    block(part, -12, 0, 4, 8, 11, 16, (None, 123, None, 179), 84, 87)
    return part


def lobby():
    part = Part("tile-155")
    # The two exposures have different reflections. Repeat each on the opposite wall.
    def glass(x, y, z):
        u = x if y > 0 else -x
        return 18.5 + u, 35 + u / 2 - .78 * z

    def shade(x, y, z):
        u = y if x > 0 else -y
        return 46 - u, 35 + u / 2 - .78 * z

    for x in (-12, 12):
        for y in (-12, 12):
            block(part, x, y, 4, 4, 0, 16, BRICK, 147, 87)
    block(part, 0, 0, 13, 13, 0, 4, BRICK, underside=87)
    block(part, 0, 0, 13, 13, 4, 16, (("tile", glass), ("tile", shade)) * 2, 147)
    return part


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def bays():
    part = Part("tile-161")
    # Keep the middle 16 units of each side flush with adjoining flats. Wrap the
    # paired copper ribs of the near corner around each quarter-circle by angle.
    ring = []
    for k in range(4):
        def window(x, y, z):
            u = turn(x, y, -k)[1]
            if k % 2:
                return 13 - u, 43 - .4 * u - .9 * z
            return 51 - u, 43 + .4 * u - .9 * z

        def ribs(x, y, z):
            u, v = turn(x, y, -k)
            arc = math.atan2(v - 8, u - 8) * 4 / math.pi - 1
            return 32 - 10 * arc, 47.5 - 3 * abs(arc) - z * .93

        a = turn(16, -8, k)
        for i in range(6):
            angle = i * math.pi / 10
            b = turn(8 + 8 * math.cos(angle), 8 + 8 * math.sin(angle), k)
            part.quad((*a, 0), (*b, 0), (*b, 16), (*a, 16), ("tile", ribs if i else window))
            ring.append(a)
            a = b
    for z, ink in ((0, 109), (16, 106)):
        edge = [(*p, z) for p in ring]
        if not z:
            edge.reverse()
        for i in range(1, len(edge) - 2, 2):
            part.quad(edge[0], *edge[i:i + 3], ink)
    return part


def roof():
    part = Part("tile-160")
    # A continuous square eave also seats on the square, non-bay flats.
    block(part, 0, 0, 16, 16, 0, 3, (108, 147, 108, 147), underside=109)
    for k in range(4):
        def edge(r, z):
            return [(*turn(x, -r, k), z) for x in (-r, r)]

        part.quad(*edge(16, 3), *reversed(edge(15, 4)), 104)
        part.quad(*edge(15, 4), *reversed(edge(13, 2)), 147 if k % 2 == 0 else 107)
    # Stay inside the gold diamond, clear of the shadow cast by the rim.
    deck = "tile", lambda x, y, z: (32 + .88 * (x - y), 28 + .44 * (x + y))
    part.quad((-13, -13, 2), (13, -13, 2), (13, 13, 2), (-13, 13, 2), deck)
    return part


if __name__ == "__main__":
    export("city-teal-row.glb", [lobby(), piers(156), piers(157), roof(), bays()])
