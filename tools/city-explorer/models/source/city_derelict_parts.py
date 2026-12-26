"""Build city-derelict.glb with Blender in factory mode. No sprite data is needed."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def shaft():
    # CITY 177 shares its L-shaped collision mask with the clean shaft. Revolve the fluted
    # inner lining and extend the four lips to the pavement.
    part = Part("shaft-177")
    radius = 14

    def ring(i, r, z):
        a = i * math.pi / 16
        return r * math.cos(a), r * math.sin(a), z

    def corner(i, z):
        a = i * math.pi / 16
        return ring(i, 16 / max(abs(math.cos(a)), abs(math.sin(a))), z)

    lining = "tile", lambda x, y, z: (32 + (x - y) * 1.04, 8 + (16 - z) * .77)
    stone = "tile", lambda x, y, z: (32 + x - y, 32 + abs(x + y) / 2 - z)
    lip = "ground", lambda x, y, z: (32 + x - y, 16 + (x + y) / 2)
    for i in range(32):
        j = i + 1
        part.quad(corner(i, 0), corner(j, 0), corner(j, 16), corner(i, 16), stone)
        part.quad(corner(i, 16), corner(j, 16), ring(j, radius, 16), ring(i, radius, 16), lip)
        part.quad(ring(i, radius, 16), ring(j, radius, 16), ring(j, radius - .5, 15),
                  ring(i, radius - .5, 15), 145)
        part.quad(ring(i, radius - .5, 15), ring(j, radius - .5, 15), ring(j, radius - 1, 0),
                  ring(i, radius - 1, 0), lining)
        if i % 2 == 0:
            part.quad((0, 0, .1), ring(i, radius - 1, .1), ring(j, radius - 1, .1),
                      ring(j + 1, radius - 1, .1), 87)
    return part


def scaffold():
    part = Part("scaffold-211")

    def beam(x, y, w, X, Y, cap=None):
        lower, upper = ([(a + i * w, b + j * w, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        for a, b, z in ((x, y, 0), (X, Y, 16)))
        for i, (ink, light) in enumerate(zip((147, 145, 143, 144), (.86, .83, 1, .97), strict=True)):
            j = (i + 1) % 4
            part.quad(lower[i], lower[j], upper[j], upper[i], ink, light)
        if cap:
            part.quad(*upper, cap)

    # The corner posts remain continuous across a stack. The crossing braces meet halfway
    # along each face, not in the centre of the volume.
    for k in range(4):
        def at(u, v, z):
            return *turn(u, v, k), z

        post = turn(11, 11, k)
        beam(*post, .78, *post, 144)
        for edge in (-11, 11):
            beam(*turn(edge, 11, k), .32, *turn(0, 11, k))
        for v in (10.65, 11.35):
            part.quad(at(-11, v, 15.2), at(11, v, 15.2), at(11, v, 16), at(-11, v, 16), 145)
        part.quad(at(-11, 10.65, 16), at(11, 10.65, 16), at(11, 11.35, 16), at(-11, 11.35, 16), 144)
    return part


if __name__ == "__main__":
    export("city-derelict.glb", [shaft(), scaffold()])
