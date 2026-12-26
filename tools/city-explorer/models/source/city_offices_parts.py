"""Build city-offices.glb in Blender. One node per matched City tile."""

import math
import sys
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def project(x, y, z):
    return 32 + x - y, 32 + (x + y) / 2 - z


def elevation(k):
    # Flatten recessed windows onto the intact vertical part of the tile.
    def wall(x, y, z):
        u = min(15.5, max(-15.5, turn(x, y, -k)[0]))
        return project(*((16, u) if k % 2 else (-u, 16)), min(15.5, max(1, z)))

    return "tile", wall


# Roofs use the padded composite sheet. Its two visible exposures cover the back too.
FRONT = "sheet", project
BACK = "sheet", lambda x, y, z: project(-x, -y, z)
WALLS = [BACK, FRONT, FRONT, BACK]


class Office(Part):
    def course(self, radius, z, upper, height, sides, cap=None, *, center=(0, 0), peak=None):
        def ring(origin, r, h):
            x, y = origin
            return [(x + a, y + b, h) for a, b in (turn(-r, -r, k) for k in range(4))]

        bottom = ring(center, radius, z)
        top = ring(peak or center, upper, height)
        for i, light in enumerate((.86, .83, 1, .97)):
            j = (i + 1) % 4
            paint = sides[i] if isinstance(sides, list) else sides
            self.quad(bottom[i], bottom[j], top[j], top[i], paint, light)
        if cap is not None:
            self.quad(*top, cap)


def storey(part, tile):
    low, high, width = {
        140: (0, 16, 6), 141: (0, 15, 2), 158: (4, 14, 15),
        901: (4, 14, 13), 907: (0, 10, 15), 908: (6, 16, 15),
    }.get(tile, (2, 14, 14))
    for k in range(4):
        paint = elevation(k)

        def p(u, r, z):
            return *turn(u, -r, k), z

        def face(a, b, z, top, r):
            part.quad(p(a, r, z), p(b, r, z), p(b, r, top), p(a, r, top), paint)

        if low:
            face(-16, 16, 0, low, 16)
        if high < 16:
            face(-16, 16, high, 16, 16)
        face(-width, width, low, high, 14.8)
        for sign in (-1, 1):
            u = sign * width
            face(u, sign * 16, low, high, 16)
            part.quad(p(u, 16, low), p(u, 14.8, low), p(u, 14.8, high), p(u, 16, high),
                      159 if tile >= 898 else 75)
        for z in (low, high):
            if 0 < z < 16:
                part.quad(p(-width, 16, z), p(width, 16, z), p(width, 14.8, z), p(-width, 14.8, z),
                          87 if z == high else paint)
    if tile in (141, 151, 153, 158, 164, 167, 890, 891, 892, 898, 901, 902, 903, 907):
        part.quad((-16, -16, 16), (16, -16, 16), (16, 16, 16), (-16, 16, 16), ("tile", project))


def tiled_roof(part, tile):
    # The red roofs run on over many tiles. Their flat part has the same height in both
    # tiles and reaches the edge, so that no rim or seam shows between neighbours.
    def inside(paint, scale=.86):
        # Keep off the dark outline of the picture.
        sheet, project = paint
        return sheet, lambda x, y, z: project(x*scale, y*scale, z)

    if tile == 896:
        part.course(15, 0, 15, 8.5, WALLS)
        part.course(15, 8.5, 16, 9, 179)
        part.course(16, 9, 16, 10, 178, inside(FRONT))
        return
    part.course(16, 0, 16, 9, WALLS)
    part.course(16, 9, 16, 10, 178)
    for s, paint in ((1, FRONT), (-1, BACK)):
        def p(x, y, z):
            return s*x, s*y, z

        part.quad(p(8, -16, 10), p(16, -16, 10), p(16, 16, 10), p(8, 16, 10), inside(("sheet", project)))
        # A steep roof along the middle, with a glazed gable at each end.
        part.quad(p(0, -16, 24), p(8, -16, 10), p(8, 16, 10), p(0, 16, 24),
                  ("sheet", lambda x, y, z, paint=paint, s=s: paint[1](x + s*2, y*.7, z - 1)), 1.06 if s < 0 else 1)
        part.quad(p(-8, 16, 10), p(8, 16, 10), p(0, 16, 24), p(-8, 16, 10), paint, 1 if s > 0 else .87)


def little_roof(part, tile):
    if tile == 160:
        part.course(16, 0, 16, 3, WALLS, FRONT)
        for k in range(4):
            def p(x, y, z):
                return *turn(x, y, k), z

            part.quad(p(-16, -16, 3), p(16, -16, 3), p(15, -15, 4), p(-15, -15, 4), 107)
            part.quad(p(-15, -15, 4), p(15, -15, 4), p(14, -14, 3), p(-14, -14, 3), 108)
    elif tile in (896, 897):
        tiled_roof(part, tile)
    else:
        half = {
            144: [(0, 24), (4, 22.8), (8, 19.5), (10, 16), (11, 12), (12, 8), (16, 8)],
            145: [(0, 16), (2, 15), (2.5, 9.5), (13, 4), (16, 4)],
        }[tile]
        profile = [(-x, z) for x, z in half[:0:-1]] + half
        for (x, z), (u, h) in pairwise(profile):
            part.quad((x, -16, z), (u, -16, h), (u, 16, h), (x, 16, z),
                      BACK if x < 0 else FRONT, 1.06 if x < 0 else 1)
            for y in (-16, 16):
                part.quad((x, y, 0), (u, y, 0), (u, y, h), (x, y, z),
                          FRONT if y > 0 else BACK, 1 if y > 0 else .87)
        for x, z in (profile[0], profile[-1]):
            part.quad((x, -16, 0), (x, 16, 0), (x, 16, z), (x, -16, z),
                      FRONT if x > 0 else BACK, 1 if x > 0 else 1.08)


def corner_bays(part, tile):
    part.course(16, 0, 16, 4, WALLS, 122)
    part.course(13, 4, 13, 13, WALLS, 121)
    for k in range(4):
        center = turn(10, 10, k)
        bay = "sheet", lambda x, y, z: project(*turn(x, y, -k), z)
        part.course(5.7, 4, 5.7, 10, bay, center=center)
        part.course(5.7, 10, 4.7, 13, bay, center=center)
        part.course(4.7, 13, 3, 14.5, bay, 121, center=center)


def drum(part):
    # A round brick storey around a square one, with a gold ledge around its head.
    # The corners stand out between the slit windows. The x faces are olive, as in the other storeys.
    part.course(16, 0, 16, 15.8, [179, 75, 179, 75])

    def point(i, r, z):
        return r * math.cos(i * math.pi / 12), r * math.sin(i * math.pi / 12), z

    for i in range(24):
        light = .87 + .13 * math.sin((i + .5) * math.pi / 12)
        part.quad(point(i, 18, 0), point(i + 1, 18, 0), point(i + 1, 18.5, 12.5), point(i, 18.5, 12.5),
                  75 if (i + 3) // 6 % 2 == 0 else 179, light)
        for (r, z), (R, Z), ink in (((18.5, 12.5), (20, 14), 73), ((20, 14), (20, 15.5), 71),
                                    ((20, 15.5), (19, 16), 69)):
            part.quad(point(i, r, z), point(i + 1, r, z), point(i + 1, R, Z), point(i, R, Z), ink, light)
        part.quad((0, 0, 16), point(i, 19, 16), point(i + 1, 19, 16), (0, 0, 16), 71)
        if i % 3 == 1:
            for lo, hi, z, h, r, ink in ((.2, .8, 2.5, 11, 18.7, 147), (.35, .65, 3, 10.5, 18.9, 9)):
                part.quad(point(i + lo, r, z), point(i + hi, r, z), point(i + hi, r, h),
                          point(i + lo, r, h), ink)


def round_storey(part):
    # The green storey bulges past the tile: a window on each axis, two red columns on each diagonal.
    def point(i, r, z):
        return r * math.cos(i * math.pi / 18), r * math.sin(i * math.pi / 18), z

    glass = ((11, 11, 10, 11), (9, 8, 7, 6), (9, 8, 7, 6), (11, 11, 10, 11))
    for i in range(36):
        step = (i + 2) % 9
        k = (i + 2) // 9 % 4
        light = .87 + .13 * math.sin((i + .5) * math.pi / 18)
        ink = glass[k][step] if step < 4 else 179 if step in (5, 7) else 111 if step == 6 else 107
        for (r, z), (R, Z), paint in (((22, 0), (22, 3.5), 107), ((22, 3.5), (21, 3.5), 105),
                                      ((21, 3.5), (21, 12.5), ink), ((21, 12.5), (22, 12.5), 109),
                                      ((22, 12.5), (22, 16), 106)):
            part.quad(point(i, r, z), point(i + 1, r, z), point(i + 1, R, Z), point(i, R, Z), paint, light)
        part.quad((0, 0, 16), point(i, 22, 16), point(i + 1, 22, 16), (0, 0, 16), 106)


def corner_office(part, tile):
    if tile == 143:
        return drum(part)
    if tile == 161:
        return round_storey(part)
    # Each side of the pink storey bulges past the tile between the square corners.
    half = [(0, 20.5), (4.5, 19.5), (8.5, 18), (12, 16.3), (16, 16)]
    side = [(-u, r) for u, r in half[:0:-1]] + half

    def inside(paint):
        # Keep off the clear edge of the picture.
        sheet, project = paint
        return sheet, lambda x, y, z: project(x*.93, y*.93, min(15, max(1.5, z)))

    for k in range(4):
        def p(u, r, z):
            return *turn(u, -r, k), z

        for a, b in pairwise(side):
            part.quad(p(*a, 0), p(*b, 0), p(*b, 16), p(*a, 16), inside(WALLS[k]))
            part.quad((0, 0, 16), p(*a, 16), p(*b, 16), (0, 0, 16), inside(FRONT))


def office_base(part, tile):
    top = 9 if tile == 162 else 16
    part.course(11, 0, 11, top - .2, [229, 229, 225, 225], 75)
    for k in range(4):
        part.course(4, 0, 4, top, [74, 75, 178, 179], 72, center=turn(12, 12, k))
    if tile == 162:
        part.course(16, 9, 16, 16, [elevation(k) for k in range(4)], 71)


def trestle(part, tile):
    foot = [159, 123, 93, 94]
    if tile == 904:
        # Three posts on each side, in front of a pink wall.
        part.course(10, 0, 10, 15, [159, 159, 93, 94])
        for x in (-12.5, 0, 12.5):
            for y in (-12.5, 0, 12.5):
                if x or y:
                    part.course(3, 0, 3.4, 15, [123, 123, 176, 119], center=(x, y))
        part.course(16, 15, 16, 16, 159, 95)
        return
    for x in (-9, 0, 9):
        for y in (-9, 0, 9):
            # The ribs of 905 run on along each side; 906 has glass between its corners.
            if not (x and y or tile == 905 and (x or y)):
                continue
            for d in (-1, 1):
                part.course(2.6, 0, 2, 15, foot, center=(x + 4*d, y), peak=(x + d, y))
                part.course(2.6, 0, 2, 15, foot, center=(x, y + 4*d), peak=(x, y + d))
            part.course(3.5, 14, 4, 16, foot, 119, center=(x, y))
    if tile == 906:
        part.course(7, 0, 7, 15.8, [229, 229, 225, 225], 147)


def storefront(part, tile):
    h = 8 if tile < 137 else 16
    part.course(13, 0, 13, h, [11, 11, 7, 7])
    if h == 8:
        part.course(14, 8, 16, 10, [122, 122, 119, 119])
        part.course(16, 10, 16, 16, [146, 75, 72, 146], 86)
    else:
        part.course(14, 0, 14, 2, [27, 27, 24, 24], 23)
    for k in range(4):
        part.course(2, 0, 2, h, [27, 27, 25, 25], center=turn(14, 14, k))

        def p(u, z):
            return *turn(u, -13.1, k), z

        for u in (-9, -3, 3, 9):
            part.quad(p(u - .6, 0), p(u + .6, 0), p(u + .6, h), p(u - .6, h), 173 if k == 2 else 122)


def piers(part, tile):
    # Red brick legs, each with a green band.
    brick = [179, 179, 178, 178]
    top = 15 if tile == 146 else 16
    if tile in (156, 157):
        # The two open-ended runs form an L behind the corner piers.
        for x, end, y, back in ((-16, 16, -16, -9), (-16, -9, -9, 16)):
            part.quad((x, y, 0), (end, y, 0), (end, y, 16), (x, y, 16), 179)
            part.quad((x, y, 16), (end, y, 16), (end, back, 16), (x, back, 16), 178)
            for a in (x, end):
                part.quad((a, y, 0), (a, back, 0), (a, back, 16), (a, y, 16), 75 if a == -9 else 179)
            part.quad((x, back, 16), (end, back, 16), (end, back, 0), (x, back, 0), 123)
    else:
        if tile == 147:
            # Round steps lead up to the glass.
            for r, z in ((16, 1.3), (14, 2.6), (12, 4)):
                for i in range(24):
                    (x, y), (u, v) = [(r*math.cos(j*math.pi/12), r*math.sin(j*math.pi/12)) for j in (i, i + 1)]
                    part.quad((x, y, 0), (u, v, 0), (u, v, z), (x, y, z), 73)
                    part.quad((0, 0, z), (x, y, z), (u, v, z), (0, 0, z), 70)
        part.course(6, 4 if tile == 147 else 0, 6, top, [228, 228, 224, 225], 82)
    for k in range(4):
        center = turn(13, 13, k)
        part.course(2.6, 0, 2.6, 13, brick, center=center)
        part.course(2.6, 13, 3, top, brick, 178, center=center)
        part.course(2.8, 6, 2.8, 7.5, [107, 107, 105, 105], 105, center=center)
    if tile == 146:
        part.course(16, top, 16, 16, 83, 84)


# Each row is a quarter turn at a time, first the curved then the straight
# section at each height. Bake the exposure of each panel in map orientation.
GALLERIES = (
    (911, 909, 925, 913), (912, 910, 924, 926),
    (916, 914, 928, 918), (917, 915, 927, 929),
    (921, 919, 931, 923), (922, 920, 930, 932),
)


def gallery(part, tile):
    row = next(i for i, tiles in enumerate(GALLERIES) if tile in tiles)
    k = GALLERIES[row].index(tile)
    corner, cap, plinth = row % 2 == 0, row < 2, row >= 4
    steps = 24 if corner else 3
    if cap:
        # The glass swells twice between the ridge and the belt.
        profile = [(0, 15), (6, 15), (9, 14.2), (12, 12.3), (14, 10), (15.5, 8.2), (17, 7.8),
                   (20, 7.8), (23, 7), (25.5, 5), (27, 2.5)]
        lit = (225, 224, 225, 225, 226, 226, 225, 224, 225, 226, 226)
        shade = (225, 225, 226, 227, 228, 229, 227, 225, 227, 228, 229)
    elif plinth:
        profile = [(0, 16), (30, 16), (30, 14), (27, 13), (20, 3), (19, 2)]
    else:
        profile = [(0, 16), (22, 16), (25, 15.6), (26.5, 14.4), (27, 12), (27, 2)]
        lit, shade = (225, 226, 226, 225, 226), (225, 226, 227, 228, 229)
    profile.append((19 if plinth else 27, 0))

    def point(i, pair):
        r, z = pair
        if corner:
            a = i * math.pi / (2 * steps)
            x, y = r * math.cos(a) - 16, r * math.sin(a) - 16
        else:
            x, y = r - 16, (-16, -14, 14, 16)[i]
        return *(snap(v) for v in turn(x, y, k)), z

    def snap(v):
        # A vault vertex can land just below a packed half-step. Keep it
        # on that side when choosing between the two nearest reader values.
        n = round(v * 65536)
        if n % 512 == 256 and n > v * 65536:
            n -= 1
        return n / 65536

    # Pane lighting relies on profile order within each strip, then the two ends.
    for i in range(steps):
        angle = ((i + .5) / steps if corner else 0) * math.pi / 2 + k * math.pi / 2
        dark = min(1, max(0, .5 + .55 * (math.cos(angle) - math.sin(angle))))

        def band(lo, hi):
            return math.floor(lo + (hi - lo) * dark + .5)

        frame = i in (0, steps - 1)
        for j, (p, q) in enumerate(pairwise(profile)):
            if plinth:
                ink = 67 if j == 0 else band(225, 229) if j == 3 and not frame else band(67, 70)
            elif q[1] == 0:
                ink = band(70, 74)
            elif frame:
                ink = band(68, 69)
            else:
                ink = band(lit[j], shade[j])
            part.quad(point(i, p), point(i + 1, p), point(i + 1, q), point(i, q), ink)
    # An end takes the light of the side of the map that it faces: +X is dark and +Y is gold.
    ends = [75 if k % 2 else 69] * 2
    if corner:
        ends[1] = 69 if k % 2 else 75
    for i in (0, steps):
        for p, q in pairwise(profile):
            part.quad(point(i, p), point(i, q), point(i, (q[0], 0)), point(i, (p[0], 0)),
                      ends[1 if i else 0])

    # The gold frame: a rib over each end, and a belt around the foot of each storey.
    def beam(end, r, t, z):
        x, y = (r - 16, t - 16) if not end else (t - 16, r - 16) if corner else (r - 16, 16 - t)
        return *(snap(v) for v in turn(x, y, k)), z

    if cap:
        rib = [(0, 16), (14, 16), (16, 13), (17, 10), (24, 9.5), (28.5, 6.5), (30.5, 3), (32, 0)]
    elif plinth:
        rib = [(30.4, 16), (30.4, 13), (24, 0), (17, 0)]
    else:
        rib = [(24, 16), (31, 16), (32, 15), (32, 0)]
    for end in (0, 1):
        for (r, z), (R, Z) in pairwise(rib):
            ink = 74 if plinth else 67 if abs(Z - z) < abs(R - r) else 69
            part.quad(beam(end, r, 0, z), beam(end, r, 2.4, z), beam(end, R, 2.4, Z), beam(end, R, 0, Z), ink)
            for t in (0, 2.4):
                foot = [(17, Z), (17, z)] if plinth else [(R, 0), (r, 0)]
                part.quad(beam(end, r, t, z), beam(end, R, t, Z), *(beam(end, a, t, b) for a, b in foot),
                          ends[end] if not t else 73 if plinth else 71)
    if not plinth:
        n = 12 if corner else 1

        def around(i, r, z):
            if not corner:
                return beam(0, r, 32 * i, z)
            a = i * math.pi / (2 * n)
            return *(snap(v) for v in turn(r * math.cos(a) - 16, r * math.sin(a) - 16, k)), z

        for i in range(n):
            for (r, z), (R, Z), ink in (((26, 2.6), (31.6, 2.6), 67), ((31.6, 2.6), (31.6, .8), 70),
                                        ((31.6, .8), (31, 0), 73), ((31, 0), (26, 0), 73)):
                part.quad(around(i, r, z), around(i + 1, r, z), around(i + 1, R, Z), around(i, R, Z), ink)
    if cap and not corner:
        # The rail along the ridge.
        for (r, z), (R, Z), ink in (((0, 16), (2, 16), 67), ((2, 16), (2, 14.8), 70)):
            part.quad(beam(0, r, 0, z), beam(0, r, 32, z), beam(0, R, 32, Z), beam(0, R, 0, Z), ink)
    if not corner:
        # The wall behind, which shows where nothing adjoins the gallery.
        part.quad(beam(0, 0, 32, 0), beam(0, 0, 0, 0), beam(0, 0, 0, 16), beam(0, 0, 32, 16), 69 if k % 2 else 75)


def offices():
    for build, tiles in (
        (storey, (140, 141, 148, 149, 150, 151, 153, 154, 158, 164, 165, 166, 167,
                  890, 891, 892, 893, 894, 895, 898, 901, 902, 903, 907, 908)),
        (little_roof, (144, 145, 160, 896, 897)),
        (corner_bays, (900,)),
        (corner_office, (143, 161, 899)),
        (office_base, (155, 162, 163, 168)),
        (trestle, (904, 905, 906)),
        (storefront, range(134, 140)),
        (piers, (146, 147, 156, 157)),
        (gallery, range(909, 933)),
    ):
        for tile in tiles:
            part = Office(f"office-{tile}")
            build(part, tile)
            yield part


if __name__ == "__main__":
    export("city-offices.glb", offices())
