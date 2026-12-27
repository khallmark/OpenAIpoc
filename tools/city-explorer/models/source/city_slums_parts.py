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


def deck(part, z, *solids, bare=None):
    """The slab of a flat roof. A piece of floor that a solid hides in the sprite takes the
    paint of the nearest piece that shows, or of the one around `bare`. A solid is given by the corners of its outline."""
    part.course(16, 0, 16, z, [elevation(k) for k in range(4)])

    def shows(x, y):
        # A little wider than the piece itself, for the ragged edges of the art.
        spots = [project(x + i, y + j, z) for i in (-2.5, 0, 2.5) for j in (-2.5, 0, 2.5)]
        for solid in solids:
            edges = [(project(*a), project(*b)) for a, b in zip(solid, solid[1:] + solid[:1])]
            for u, v in spots:
                turns = [(b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0]) for a, b in edges]
                if min(turns) > 0 or max(turns) < 0:
                    return False
        return True

    cells = [(x, y) for x in range(-14, 16, 4) for y in range(-14, 16, 4)]
    clear = [c for c in cells if shows(*c)]
    inner = [c for c in clear if max(map(abs, c)) < 14]
    for x, y in cells:
        a, b = (x, y) if (x, y) in clear else bare or min(inner, key=lambda c: ((c[0] - x) ** 2 + (c[1] - y) ** 2, c))
        paint = "tile", lambda i, j, h, a=a - x, b=b - y: project(i + a, j + b, h)
        part.quad((x - 2, y - 2, z), (x + 2, y - 2, z), (x + 2, y + 2, z), (x - 2, y + 2, z), paint)


def hut():
    # The hut fills the back quarter of the roof. Its own roof falls away from the camera.
    part = SlumPart("service-roof-205")
    z = 3.5
    roof = [(-12, -14, 11.5), (3, -14, 14), (3, 3, 15.5), (-12, 3, 13)]
    under = [(x, y, h - .8) for x, y, h in roof]
    deck(part, z, [roof[0], roof[1], (1, -13, z), (1, 1, z), (-10.3, 1, z), roof[3]])

    def wall(x, y, h):
        # The eaves hide the top of the walls.
        return project(x, y, z + (h - z) * .8)

    ring = [(-10.3, -13, 11.2), (1, -13, 13), (1, 1, 14.4), (-10.3, 1, 12.6)]
    for i, (paint, light) in enumerate(((147, .86), (("tile", wall), 1), (("tile", wall), 1), (27, .97))):
        a, b = ring[i], ring[(i + 1) % 4]
        part.quad((*a[:2], z), (*b[:2], z), b, a, paint, light)
    for i, ink in enumerate((147, 147, 27, 27)):
        j = (i + 1) % 4
        part.quad(under[i], under[j], roof[j], roof[i], ink)
    part.quad(*under, 87)
    part.quad(*roof, front)
    return part


def shed():
    # A lean-to under one corrugated sheet. The sheet is broken away at the top.
    part = SlumPart("service-roof-207")
    z = 1.5

    def sheet(s, t):
        low = -4.2 + 16.4 * s, 9.5, 6 + 1.9 * s
        high = -5.2 + 16.2 * s, -3.5, 17.5 + 1.9 * s
        return tuple(a + (b - a) * t for a, b in zip(low, high))

    def top(x, y):
        t = (9.5 - y) / 13
        return x, y, sheet((x + 4.2 + t) / (16.4 - .2 * t), t)[2] - .1

    def wall(x, y, h):
        return project(x, y, z + (h - z) * .85)

    left, right, back, near = -3.3, 10.5, -.6, 8.5
    deck(part, z, [sheet(0, 0), sheet(0, 1), sheet(1, 1), (right, back, z), (right, near, z), (left, near, z)])
    ring = [(left, back), (right, back), (right, near), (left, near)]
    for i, (paint, light) in enumerate(((147, .86), (("tile", wall), 1), (("tile", wall), 1), (87, .97))):
        a, b = ring[i], ring[(i + 1) % 4]
        part.quad((*a, z), (*b, z), top(*b), top(*a), paint, light)
    for s, e, t in ((0, .54, 1), (.54, .76, .78), (.76, 1, 1)):
        part.quad(sheet(s, 0), sheet(e, 0), sheet(e, t), sheet(s, t), front)
    return part


def barrels(tile):
    # Two low barrels side by side. They run along Y in part 201 and along X in part 202.
    part = SlumPart(f"service-roof-{tile}")
    k = tile == 202
    profile = [(-16, 1), (-12, 3), (-10, 4.4), (-8, 5), (-6, 4.4), (-4, 3), (0, .7),
               (4, 3), (6, 4.4), (8, 5), (10, 4.4), (12, 3), (16, 1)]

    def at(a, b, z):
        return (b, a, z) if k else (a, b, z)

    def quad(*points, paint):
        # Turning the part mirrors it, so the corners go the other way round.
        part.quad(*(points[::-1] if k else points), paint)

    def far(x, y, z):
        # The slope behind each ridge is seen edge on. It takes the paint of the one in front.
        a, b = (y, x) if k else (x, y)
        return project(*at((16 if a > 0 or a == 0 and side > 0 else -16) - a, b, z))

    def end(x, y, z):
        return project(abs(x), y, z) if k else project(x, abs(y), z)

    for (a, z), (b, h) in zip(profile, profile[1:]):
        side = a + b
        paint = front if z > h else ("tile", far)
        quad(at(a, -16, z), at(b, -16, h), at(b, 16, h), at(a, 16, z), paint=paint)
        for e in (-16, 16):
            quad(at(a, e, 0), at(b, e, 0), at(b, e, h), at(a, e, z), paint=("tile", end))
    for e in (-16, 16):
        z = 1
        quad(at(e, -16, 0), at(e, 16, 0), at(e, 16, z), at(e, -16, z), paint=195)
    if k:
        # A chimney on each ridge.
        for y in (-8, 8):
            part.course(.9, 4.5, .9, 11, [117, 117, 94, 94], -.5, y, 141)
    return part


def cowls():
    part = SlumPart("louvers-206")
    z, y, thick = 3.5, 11.7, 3.3
    # The back and the throat of a bent pipe, from the foot to the mouth.
    outer = [(10.7, z), (10.7, 16.2), (9.7, 19.7), (7.7, 21), (4.7, 20.7), (2.7, 18.2), (1.9, 15.5)]
    inner = [(6.7, z), (6.5, 11), (6.2, 12.2), (5.5, 13), (4.7, 13.2), (3.4, 13.1), (2, 12.9)]
    rows = 0, 10, 20
    deck(part, z, *([(x, y - d, h) for x, h in outer + inner[::-1][:1] + inner[:1]] for d in rows), bare=(12, -4))
    for d in rows:
        # The front one stands clear in the sprite.
        def clear(x, b, h):
            return project(x, max(b + d, y - thick), h)

        def flank(x, _, h):
            return project(x, y, h)

        for i, ((a, b), (c, e)) in enumerate(zip(zip(outer, inner), zip(outer[1:], inner[1:]))):
            for v, light in ((y - d, 1), (y - d - thick, .86)):
                part.quad(*((x, v, h) for x, h in (b, a, c, e)), ("tile", flank), light)
            for (p, q, paint) in ((a, c, ("tile", clear) if i < 3 else 27), (b, e, 147)):
                part.quad((p[0], y - d, p[1]), (p[0], y - d - thick, p[1]),
                          (q[0], y - d - thick, q[1]), (q[0], y - d, q[1]), paint)
        (a, h), (b, e) = outer[-1], inner[-1]
        part.quad((b, y - d - thick, e), (b, y - d, e), (a, y - d, h), (a, y - d - thick, h), 87)
    return part


def banded_tower(tile):
    part = Part(f"banded-tower-{tile}")
    # The cap has one band and a gravel roof. Intermediate floors have two bands.
    height, roof = (8, front) if tile == 195 else (16, 84)

    def wall(k):
        # The round corners fall inside the square of the tile, and so does their paint. The
        # upper band takes that of the lower one, clear of the demolition art.
        def paint(x, y, z):
            a, b = turn(x, y, -k)
            return project(*((-b, a) if k % 2 else (-a, -b)), min(6.5, max(.5, z - 8 * (z > 8))))

        return "tile", paint

    center = (0, 0, height)
    for k in range(4):
        def point(i, r, z):
            if i < 0:
                return *turn(-6, -r, k), z
            angle = i * math.pi / 12
            x, y = 6 + (r - 6) * math.sin(angle), 6 + (r - 6) * math.cos(angle)
            # At either tangent the bevel ties the wall and roof normals. Round
            # the inner arc outwards on the readers' grid so clad keeps the wall UVs.
            if r == 15 and i == 1:
                y = math.ceil(y * 65536) / 65536
            if r == 15 and i == 5:
                x = math.ceil(x * 65536) / 65536
            return *turn(x, -y, k), z

        for i in range(-1, 6):
            # Each half of a corner belongs to the side it faces. One pair of sides is in the shade.
            side = k + (i > 2)
            # Only the intermediate floors have dark grooves there.
            shade = (159, 159, 159) if tile == 195 else (159, 86, 111)
            band, sill, head = shade if side % 2 else (84, 83, 86)
            levels = [(0, 15, None), (1, 15, 87), (2, 16, band), (6, 16, wall(side)), (7, 15, sill), (8, 15, head)]
            for z in range(0, height, 8):
                for (a, r, _), (b, R, paint) in zip(levels, levels[1:]):
                    part.quad(point(i, r, z + a), point(i + 1, r, z + a),
                              point(i + 1, R, z + b), point(i, R, z + b), paint)
            part.quad(center, point(i, 15, height), point(i + 1, 15, height), center, roof)
    return part


if __name__ == "__main__":
    parts = [fortress(t) for t in (197, 198, 199, 200, 203, 204, 208)]
    parts.extend((barrels(201), barrels(202), hut(), shed(), cowls()))
    parts.extend(banded_tower(t) for t in (195, 196))
    export("city-slums.glb", parts)
