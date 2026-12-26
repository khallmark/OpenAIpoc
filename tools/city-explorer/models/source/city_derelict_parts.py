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
    # CITY 177 shares its L-shaped collision mask with the clean shaft. Extend the four lips
    # to the pavement.
    part = Part("shaft-177")
    radius = 15.3

    def ring(i, r, z):
        a = i * math.pi / 16
        return r * math.cos(a), r * math.sin(a), z

    def corner(i, z):
        a = i * math.pi / 16
        return ring(i, 16 / max(abs(math.cos(a)), abs(math.sin(a))), z)

    def flutes(x, y, z):
        # The sprite shows the half of the wall that is far from its camera. Wrap that round by
        # angle, so that the flutes keep their width, and mirror it on the near half. The
        # chosen rows and columns are clear of the lip.
        angle = (math.degrees(math.atan2(y, x)) - 225 + 540) % 360 - 180
        across = angle if abs(angle) <= 90 else math.copysign(180, angle) - angle
        return 32 + 19.4 * across / 90, 11.4 + (15 - z) * .62

    lining = "tile", flutes
    # The two hidden sides are the two in the sprite, turned half round.
    stone, rear = (("tile", lambda x, y, z, s=s: (32 + s * (x - y), 32 + s * (x + y) / 2 - z)) for s in (1, -1))
    lip = "ground", lambda x, y, z: (32 + x - y, 16 + (x + y) / 2)
    for i in range(32):
        j = i + 1
        part.quad(corner(i, 0), corner(j, 0), corner(j, 16), corner(i, 16), rear if 12 <= i < 28 else stone)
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
    # The original is lit from the left. Its posts are bright on the left and slate on the right.
    post, brace = (147, 147, 143, 144), (145,) * 4
    shade = .86, .83, 1, .97

    def beam(low, high, w, inks, cap=None):
        lower, upper = ([(x + i * w, y + j * w, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        for x, y, z in (low, high))
        for i, ink in enumerate(inks):
            j = (i + 1) % 4
            part.quad(lower[i], lower[j], upper[j], upper[i], ink, shade[i])
        if cap:
            part.quad(*upper, cap)

    # The corner posts remain continuous across a stack. On each face two braces rise from the
    # feet of the posts and cross the top rail in its middle. Shorter ones hold them to the heads
    # of the posts.
    for k in range(4):
        def at(u, v, z):
            return *turn(u, v, k), z

        beam(at(11, 11, 0), at(11, 11, 16), .78, post, 144)
        for s in (-1, 1):
            beam(at(s * 11, 11, 0), at(0, 11, 18.4), .32, brace, 145)
            beam(at(s * 5.8, 11, 8.7), at(s * 11, 11, 16), .32, brace)
        for v, side in ((10.65, k), (11.35, k + 2)):
            part.quad(at(-11, v, 15.2), at(11, v, 15.2), at(11, v, 16), at(-11, v, 16), 144, shade[side % 4])
        for z, light in ((16, 1), (15.2, .8)):
            part.quad(at(-11, 10.65, z), at(11, 10.65, z), at(11, 11.35, z), at(-11, 11.35, z), 144, light)
    return part


if __name__ == "__main__":
    export("city-derelict.glb", [shaft(), scaffold()])
