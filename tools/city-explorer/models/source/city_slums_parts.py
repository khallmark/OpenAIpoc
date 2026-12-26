"""Build city-slums.glb with Blender in factory mode. No sprite data is needed."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def elevation(k):
    # Flatten the wall against the intact exposure, clear of the demolition art.
    def project(x, y, z):
        u = min(15.5, max(-15.5, turn(x, y, -k)[0]))
        x, y = (16, u) if k % 2 else (-u, 16)
        return 32 + x - y, 32 + (x + y) / 2 - min(15.5, max(1, z))

    return "tile", project


class SlumPart(Part):
    def course(self, r, z, top, height, sides, x=0, y=0, cap=None):
        def ring(w, h):
            return [(x + a, y + b, h) for a, b in (turn(-w, -w, k) for k in range(4))]

        lower, upper = ring(r, z), ring(top, height)
        for i, light in enumerate((.86, .83, 1, .97)):
            j = (i + 1) % 4
            paint = sides[i] if isinstance(sides, list) else sides
            self.quad(lower[i], lower[j], upper[j], upper[i], paint, light)
        if cap is not None:
            self.quad(*upper, cap)


def fortress(tile):
    part = SlumPart(f"fortress-{tile}")
    course = part.course
    walls = [elevation(k) for k in range(4)]

    if tile in (203, 208):
        # The gate has a walk between its corner piers in place of a centre support.
        gate = tile == 208
        base, beam = (10, 11) if gate else (9, 12)
        course(base, 0, base, beam, 244 if gate else 147)
        for k in range(4):
            course(3.5, 0, 3.5, beam, walls, *turn(12.5, -12.5, k))
            if not gate:
                course(3, 0, 3, beam, walls, *turn(0, -13, k))

            def at(u, r, h):
                return *turn(u, -r, k), h

            if gate:
                part.quad(at(-9, 10, 3), at(9, 10, 3), at(9, 16, 3), at(-9, 16, 3), 86)
            part.quad(at(-16, 16, beam), at(16, 16, beam), at(16, 16, 16), at(-16, 16, 16), walls[k])
            part.quad(at(-16, 16, beam), at(16, 16, beam), at(9, 9, beam), at(-9, 9, beam), 87)
    elif tile == 204:
        # The two courses have recessed glass behind the ribs and sloping sills.
        for z in (0, 8):
            course(16, z, 16, z + 1, 87)
            course(16, z + 1, 16, z + 3, walls)
            course(16, z + 3, 15, z + 4, [147, 146, 85, 147], cap=86)
            course(14, z + 4, 14, z + 8, 111)
            for k in range(4):
                def p(u, r, h):
                    return *turn(u, -r, k), z + h

                if not z:
                    part.quad(p(-16, 16, 8), p(16, 16, 8), p(14, 14, 8), p(-14, 14, 8), 87)
                for i in range(-12, 13, 4):
                    a, b = (-15 if i == -12 else i - 1), (15 if i == 12 else i + 1)
                    part.quad(p(a, 15, 4), p(b, 15, 4), p(b, 15, 8), p(a, 15, 8), 147 if k % 2 else 27)
                    for u in (a, b):
                        if abs(u) < 15:
                            part.quad(p(u, 14, 4), p(u, 15, 4), p(u, 15, 8), p(u, 14, 8), 87)
    else:
        for z in (0, 8):
            course(16, z, 15.35, z + .8, walls)
            course(15.35, z + .8, 15.35, z + 7.4, walls)
            course(15.35, z + 7.4, 16, z + 8, walls)
    part.quad((-16, -16, 16), (16, -16, 16), (16, 16, 16), (-16, 16, 16), 86)
    return part


def project(x, y, z):
    return 32 + x - y, 32 + (x + y) / 2 - z


front = "tile", project
back = "tile", lambda x, y, z: project(-x, -y, z)


def service_roof(tile):
    part = SlumPart(f"service-roof-{tile}")
    part.course(16, 0, 16, 3, 85, cap=front)
    walls = [147, 87, 27, 146]
    if tile == 205:
        part.course(9, 3, 9, 13, walls)
        part.course(9, 13, 12, 15, 26, cap=front)
        for y in (-9.1, 9.1):
            part.quad((-4, y, 6), (4, y, 6), (4, y, 10), (-4, y, 10), 107)
    elif tile == 207:
        part.course(9, 3, 9, 9, walls)
        for s in (-1, 1):
            part.quad((0, -12, 16), (0, 12, 16), (s * 12, 12, 8), (s * 12, -12, 8),
                      front if s > 0 else back)
            for y in (-9, 9):
                part.quad((0, y, 9), (s * 9, y, 9), (s * 9, y, 10), (0, y, 16), 146)
    else:
        # The two barrel roofs turn a quarter turn, exchanging the visible half.
        def point(s, j):
            angle = j * math.pi / 10
            return *turn(s, 6 * math.cos(angle), 202 - tile), 3 + 5 * math.sin(angle)

        for j in range(10):
            paint = front if (j < 5) == (tile == 202) else back
            part.quad(point(-10, j), point(10, j), point(10, j + 1), point(-10, j + 1), paint)
            for s in (-10, 10):
                center = (*turn(s, 0, 202 - tile), 3)
                part.quad(center, point(s, j), point(s, j + 1), center, 86)
    return part


def louvers():
    part = SlumPart("louvers-206")
    part.course(16, 0, 16, 3, [back, front, front, back], cap=front)
    # All three cowls belong to the same roof.
    profile = [(-10, 3), (-10, 10), (-9, 14), (-7, 16), (-4, 16), (0, 14), (3, 10), (4, 7), (4, 3)]
    inks = [87, 85, 84, 193, 194, 195, 146, 147]
    for y in (-10, 0, 10):
        for (x, z), (X, Z), ink in zip(profile[:-1], profile[1:], inks, strict=True):
            part.quad((x, y - 2, z), (x, y + 2, z), (X, y + 2, Z), (X, y - 2, Z), ink)
            for d in (-2, 2):
                part.quad((x, y + d, 3), (X, y + d, 3), (X, y + d, Z), (x, y + d, z),
                          85 if d > 0 else 87)
    return part


def banded_tower(tile):
    part = Part(f"banded-tower-{tile}")
    # The cap has one band and a gravel roof. Intermediate floors have two bands.
    height, roof = (8, front) if tile == 195 else (16, 84)
    center = (0, 0, height)
    for k in range(4):
        def point(i, r, z):
            if i < 0:
                return *turn(-9, -r, k), z
            angle = i * math.pi / 12
            x, y = 9 + (r - 9) * math.sin(angle), 9 + (r - 9) * math.cos(angle)
            # At either tangent the bevel ties the wall and roof normals. Round
            # the inner arc outwards on the readers' grid so clad keeps the wall UVs.
            if r == 15 and i == 1:
                y = math.ceil(y * 65536) / 65536
            if r == 15 and i == 5:
                x = math.ceil(x * 65536) / 65536
            return *turn(x, -y, k), z

        levels = [(0, 15, None), (1, 15, 87), (2, 16, 84), (6, 16, elevation(k)),
                  (7, 15, 83), (8, 15, 85)]
        for i in range(-1, 6):
            for z in range(0, height, 8):
                for (a, r, _), (b, R, paint) in zip(levels, levels[1:]):
                    part.quad(point(i, r, z + a), point(i + 1, r, z + a),
                              point(i + 1, R, z + b), point(i, R, z + b), paint)
            part.quad(center, point(i, 15, height), point(i + 1, 15, height), center, roof)
    return part


if __name__ == "__main__":
    parts = [fortress(t) for t in (197, 198, 199, 200, 203, 204, 208)]
    parts.extend(service_roof(t) for t in (201, 202, 205, 207))
    parts.append(louvers())
    parts.extend(banded_tower(t) for t in (195, 196))
    export("city-slums.glb", parts)
