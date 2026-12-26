"""Build city-port.glb and city-terminal.glb with Blender in factory mode, without game art."""

import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_landmarks_parts import Landmark, turn  # noqa: E402
from city_parts import export  # noqa: E402

# The light of the four sides of a tower, from the rear (-Y) by +X and the front to -X.
SIDES = (.86, .83, 1, .97)


class Port(Landmark):
    def box(self, x, X, y, Y, z, Z, sides, cap=None):
        """A block from its two corners. `sides` has an ink for -Y, +X, +Y and -X, or one for all."""
        ring = (x, y), (X, y), (X, Y), (x, Y)
        for i, light in enumerate(SIDES):
            a, b = ring[i], ring[(i + 1) % 4]
            self.quad((*a, z), (*b, z), (*b, Z), (*a, Z), sides[i] if isinstance(sides, list) else sides, light)
        if cap is not None:
            self.quad(*[(*p, Z) for p in ring], cap)

    def slab(self, outline, z, Z, side, cap, below=None, bevel=0):
        """A flat plate over a convex outline that runs from +X towards +Y."""
        cx = sum(p[0] for p in outline) / len(outline)
        cy = sum(p[1] for p in outline) / len(outline)

        def at(p, h, inset=0):
            return p[0] + (cx - p[0]) * inset, p[1] + (cy - p[1]) * inset, h if not callable(h) else h(p)

        for p, q in zip(outline, outline[1:] + outline[:1], strict=True):
            self.quad(at(p, z, bevel), at(q, z, bevel), at(q, Z), at(p, Z), side)
            self.quad((cx, cy, Z if not callable(Z) else Z((cx, cy))), at(p, Z), at(q, Z), at(q, Z), cap)
            if below is not None:
                self.quad((cx, cy, z if not callable(z) else z((cx, cy))), at(q, z, bevel), at(p, z, bevel),
                          at(p, z, bevel), below)

    def blade(self, x, X, edge, floor, inks, side):
        """An upright plate across X. `edge` is its outline from foot to foot, `inks` the paint of each strip."""
        for (y, z), (Y, Z), ink in zip(edge[:-1], edge[1:], inks, strict=True):
            self.quad((x, y, z), (X, y, z), (X, Y, Z), (x, Y, Z), ink)
            for a in (x, X):
                self.quad((a, y, floor), (a, Y, floor), (a, Y, Z), (a, y, z), side)


def vault(steps=12, r=8., z=21, rise=11):
    return [(r * cos(i * pi / steps), z + rise * sin(i * pi / steps)) for i in range(steps + 1)]


# The blue tube on the wall, from its inner side over the crown.
TUBE = (11, 10, 9, 8, 7, 6, 6, 7, 9, 10, 11, 11)
GOLD = (74, 72, 70, 68, 66, 66, 66, 67, 68, 69, 71, 73)


def horn(m, x, s):
    """The two half round golden shells of an exhaust, in the direction s along X."""
    for a, b, r in ((x, x + 12 * s, 16), (x + 12 * s, x + 22 * s, 11)):
        arc = [(r * cos(i * pi / 12), r * sin(i * pi / 12)) for i in range(13)]
        for (y, z), (Y, Z), ink in zip(arc[:-1], arc[1:], GOLD, strict=True):
            m.quad((a, y, z), (b, y, z), (b, Y, Z), (a, Y, Z), ink)
            # A rim as thick as the metal, and the dark throat behind it.
            u, U, v, V = y * .82, Y * .82, z * .82, Z * .82
            m.quad((b, y, z), (b, Y, Z), (b, U, V), (b, u, v), 73)
            m.quad((b, u, v), (b, U, V), (b - 4 * s, U, V), (b - 4 * s, u, v), 74)
            m.quad((b - 4 * s, u, v), (b - 4 * s, U, V), (b - 4 * s, 0, 0), (b - 4 * s, 0, 0), 87)


def wall_x(m, x, ribs=()):
    """A wall along Y with its tube, dark towards the port."""
    arc = [(x + y, z) for y, z in vault()]
    for (a, z), (b, Z), ink in zip(arc[:-1], arc[1:], TUBE[::-1], strict=True):
        m.quad((a, -16, z), (a, 16, z), (b, 16, Z), (b, -16, Z), ink)
    for s in (-1, 1):
        m.quad((x + 7 * s, -16, 0), (x + 7 * s, 16, 0), (x + 7 * s, 16, 21), (x + 7 * s, -16, 21), 87)
        # The shadow under the tube.
        m.quad((x + 7 * s, -16, 21), (x + 7 * s, 16, 21), (x + 8 * s, 16, 21), (x + 8 * s, -16, 21), 241)
    for y in ribs:
        # A golden buttress on the outer side, that bends over the tube and ends on its crown.
        m.box(x + 7, x + 10, y, y + 3, 0, 21, [75, 75, 74, 75])
        inner, outer = vault()[:8], [(a * 1.25, 21 + (z - 21) * 1.2) for a, z in vault()[:8]]
        for (a, z), (b, Z), (c, w), (d, W), ink in zip(outer[:-1], outer[1:], inner[:-1], inner[1:], (74, 73, 73, 72, 72, 71, 71), strict=True):
            m.quad((x + a, y, z), (x + a, y + 3, z), (x + b, y + 3, Z), (x + b, y, Z), ink)
            for v in (y, y + 3):
                m.quad((x + c, v, w), (x + a, v, z), (x + b, v, Z), (x + d, v, W), ink)
        (a, z), (c, w) = outer[-1], inner[-1]
        m.quad((x + c, y, w), (x + c, y + 3, w), (x + a, y + 3, z), (x + a, y, z), 72)


def wall_y(m):
    """A wall along X, of light stone."""
    arc = vault()
    for (a, z), (b, Z), ink in zip(arc[:-1], arc[1:], TUBE, strict=True):
        m.quad((-16, a, z), (16, a, z), (16, b, Z), (-16, b, Z), ink)
    for s in (-1, 1):
        m.quad((-16, 7 * s, 0), (16, 7 * s, 0), (16, 7 * s, 21), (-16, 7 * s, 21), 24)
        m.quad((-16, 7 * s, 21), (16, 7 * s, 21), (16, 8 * s, 21), (-16, 8 * s, 21), 27)


def corner_wall(m, s):
    """The bend of the wall, around the corner at (16 s, 16)."""
    def at(i, r, z):
        a = i * pi / 24
        return s * (16 - r * sin(a)), 16 - r * cos(a), z

    for i in range(12):
        def ring(r, z, R, Z, ink):
            m.quad(at(i, r, z), at(i + 1, r, z), at(i + 1, R, Z), at(i, R, Z), ink)

        arc = [(16 + y, z) for y, z in vault()]
        for (r, z), (R, Z), ink in zip(arc[:-1], arc[1:], TUBE, strict=True):
            ring(r, z, R, Z, ink)
        for r, eave in ((9, 8), (23, 24)):
            ring(r, 0, r, 21, 24)
            ring(r, 21, eave, 21, 27)


def fin():
    m = Port("port-fin")
    # The hall below, with a bevelled lid and two raised slots on each side of the blade.
    m.box(-16, 16, -32, 0, 0, 30, 241)
    m.box(-16, 16, -32, 0, 30, 32, [26, 27, 25, 26], 24)
    for s in (-1, 1):
        for a, b, y, Y, z in ((4, 13, -27, -4, 32), (4, 9, -25, -7, 34)):
            x, X = sorted((a * s, b * s))
            m.box(x, X, y, Y, z, z + 1.2, 147)
            m.box(x, X, y, Y, z + 1.2, z + 2, 25, 21 if z > 33 else 22)
    # The blade sweeps up from its foot, hooks back at the top like a claw.
    edge = [(32, 0), (24, 9.5), (16.5, 20), (9.5, 31.5), (3.5, 43), (-1, 51.5), (-5, 57), (-10, 60.5), (-17, 61),
            (-23.5, 60), (-28.5, 56.5), (-31, 52.5), (-31.6, 47), (-31.6, 0)]
    m.blade(-2.4, 2.4, edge, 0, [23, 23, 23, 22, 22, 22, 21, 20, 20, 21, 24, 26, 241], 241)
    # Two horizontal beaks on the flanks.
    for s in (-1, 1):
        beak = [(2.4, -18), (9, -20.5), (14, -24.5), (15.8, -29), (14.5, -32), (8, -31.8), (2.4, -31)]
        m.slab([(x * s, y) for x, y in beak][::s], lambda p: 45.6 + abs(p[0]) * .1545, lambda p: 47.687 + abs(p[0]) * .1545,
               26, 22, 87, .06)
    # The rear has a gate and louvres, which the original never shows.
    m.quad((-7, -32.1, 0), (7, -32.1, 0), (7, -32.1, 20), (-7, -32.1, 20), 26)
    m.quad((-5.5, -32.2, 0), (5.5, -32.2, 0), (5.5, -32.2, 18.5), (-5.5, -32.2, 18.5), 87)
    for z in (5, 9.6, 14.2):
        m.quad((-5.5, -32.3, z), (5.5, -32.3, z), (5.5, -32.3, z + .8), (-5.5, -32.3, z + .8), 25)
    return m


def dish(tile, s):
    m = Port(f"port-dish-{tile}")
    # A tray with a raised rim, and a dome that carries the dish.
    m.course(0, 0, 14.2, 0, 0, 0, 16, 2.6, [87, 87, 27, 87])
    m.course(0, 0, 16, 2.6, 0, 0, 16, 3.6, [26, 26, 25, 26])

    def ring(r, z):
        return [(*turn(-r, -r, k), z) for k in range(4)]

    for (r, z), (R, Z), ink in (((16, 3.6), (14.2, 3.6), 23), ((14.2, 3.6), (12.8, 1.8), 27)):
        a, b = ring(r, z), ring(R, Z)
        for i in range(4):
            j = (i + 1) % 4
            m.quad(a[i], a[j], b[j], b[i], ink)
    m.quad(*ring(12.8, 1.8), 25)
    dome = [(10.4, 1.8, 24), (9.6, 2.9, 26), (8.6, 2.9, None), (8.2, 4.8, None), (6.8, 6.6, None), (4.4, 7.9, None), (0, 8.5, None)]
    for (r, z, _), (R, Z, ink) in pairwise(dome):
        for i in range(20):
            a, b = i * pi / 10, (i + 1) * pi / 10
            glow = cos((i + .5) * pi / 10 - .75 * pi)
            paint = ink or (84 if glow > .75 and Z > 5 else 85 if glow > .1 else 86 if glow > -.5 else 87)
            m.quad((r * cos(a), r * sin(a), z), (r * cos(b), r * sin(b), z), (R * cos(b), R * sin(b), Z), (R * cos(a), R * sin(a), Z), paint)
    # The dish on its bent arm. Part 497 turns it to the player, 506 holds it out over the rim.
    (cx, cy, cz), (nx, ny, nz) = ((1, -1, 12.2), (.55, .5, .67)) if s > 0 else ((-8.5, -2.5, 13.2), (-.42, .3, .857))
    size = (nx * nx + ny * ny + nz * nz)**.5
    nx, ny, nz = nx / size, ny / size, nz / size
    flat = (nx * nx + ny * ny)**.5
    u, v = (-ny / flat, nx / flat, 0), (-nz * nx / flat, -nz * ny / flat, flat)

    def bowl(i, r, d):
        a = i * pi / 10
        return tuple(c + r * (cos(a) * p + sin(a) * q) + d * n for c, p, q, n in zip((cx, cy, cz), u, v, (nx, ny, nz), strict=True))

    def arm(a, b, r, R, ink):
        for i in range(6):
            p, q = i * pi / 3, (i + 1) * pi / 3
            m.quad((a[0] + r * cos(p), a[1] + r * sin(p), a[2]), (a[0] + r * cos(q), a[1] + r * sin(q), a[2]),
                   (b[0] + R * cos(q), b[1] + R * sin(q), b[2]), (b[0] + R * cos(p), b[1] + R * sin(p), b[2]), ink)

    elbow = (cx * .55, cy * .55, 10.2)
    arm((0, 0, 8.2), elbow, 1.3, 1, 87)
    arm(elbow, bowl(0, 0, -.6), 1, .9, 26)
    for (r, d), (R, E), front in (((0, 0), (3.4, .5), True), ((3.4, .5), (6.6, 2.1), True), ((0, -.6), (3.6, -.1), False),
                                 ((3.6, -.1), (6.6, 2.1), False)):
        for i in range(20):
            shade = sin((i + .5) * pi / 10)
            ink = (16 if shade > -.2 else 18 if shade > -.8 else 20) if front else (19 if shade > .3 else 21 if shade > -.4 else 24)
            m.quad(bowl(i, r, d), bowl(i, R, E), bowl(i + 1, R, E), bowl(i + 1, r, d), ink)
    arm(bowl(0, 0, .1), bowl(0, 0, 4.4), .9, .6, 87)
    tip = bowl(0, 0, 4.4)
    m.quad(*[(tip[0] + a, tip[1] + b, tip[2] + .02) for a, b in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7))], 24)
    return m


# The light on the lining of a shaft, all round from +X. The sprite shows the rear half, dark on the left.
LINING = (20, 19, 18, 17, 17, 18, 19, 20, 21, 22, 23, 24,
          25, 25, 25, 25, 24, 23, 22, 21, 20, 19, 18, 17, 17, 18, 19, 19, 20, 21, 21, 21)


def shaft():
    def rim(i, r, z):
        a = i * pi / 16
        return r * cos(a), r * sin(a), z

    def lip(i, z):
        a = i * pi / 16
        r = 16 / max(abs(cos(a)), abs(sin(a)))
        return r * cos(a), r * sin(a), z

    m = Port("port-shaft")
    for i, ink in enumerate(LINING):
        m.quad(rim(i, 15.9, 16), rim(i + 1, 15.9, 16), rim(i + 1, 15.9, 0), rim(i, 15.9, 0), ink)
        m.quad(lip(i, 16), lip(i + 1, 16), rim(i + 1, 15.9, 16), rim(i, 15.9, 16), 23)
        m.quad((0, 0, .1), rim(i, 15.9, .1), rim(i + 1, 15.9, .1), rim(i + 1, 15.9, .1), 21)
    # Green guide lights around the rim.
    for i in range(24):
        a = i * pi / 12
        x, y, u, v = 15.6 * cos(a), 15.6 * sin(a), .6 * sin(a), -.6 * cos(a)
        m.quad((x - u, y - v, 14.8), (x + u, y + v, 14.8), (x + u, y + v, 15.9), (x - u, y - v, 15.9), 12)
    return m


def shaft_sides():
    m = Port("port-shaft-sides")

    def lip(i, z):
        a = i * pi / 16
        r = 16 / max(abs(cos(a)), abs(sin(a)))
        return r * cos(a), r * sin(a), z

    # The two rear sides repeat the picture of the front.
    for i in range(32):
        m.quad(lip(i, 0), lip(i + 1, 0), lip(i + 1, 16), lip(i, 16),
               ("tile", lambda x, y, z: (32 + x - y, 32 + abs(x + y) / 2 - z)))
    return m


def front(name, row):
    """A picture of the front, laid where the sprites show it, whatever the depth of the face."""
    return name, lambda x, y, z: (109 + x - y, row + y - z)


CROWN, DOORS = front("crown", 66), front("doors", 24)


def roof_blade(m):
    """The pointed blade that sweeps back from the pier and overhangs the roof."""
    def edge(x, grow, low):
        # The left tip reaches further, under the whole foot of the first board.
        t = x / 60 if x > 0 else -x / 68
        return x, min(17 + grow, 20 - 9 * t - 38 * t ** 3 + grow), 88 + 6 * (1 - t ** 2) - low

    marks = [-68, -64] + [-60 + 5 * i for i in range(25)]
    for grow, low, thick, top in ((6, 5.5, 5, 24), (0, 0, 5.3, 22)):
        for x, X in pairwise(marks):
            a, b = edge(x, grow, low), edge(X, grow, low)
            c, d = (x, -29, a[2]), (X, -29, b[2])

            def down(p, thick=thick):
                return p[0], p[1], max(p[2] - thick, 83.9)

            m.quad(c, d, b, a, top)
            m.quad(down(a), down(b), b, a, 26 if X <= 0 else 241)
            m.quad(down(c), down(d), d, c, 26)
            m.quad(down(c), down(d), down(b), down(a), 241)
    for x in (-68, 60):
        a = edge(x, 0, 0)
        m.quad((x, -29, 84), (x, a[1], 84), a, (x, -29, a[2]), 26)


def terminal():
    m = Port("port-terminal")
    # The body, with a crown at the rear that overhangs it.
    m.box(-92, 92, -31, 28, 0, 87, [27, 241, 27, 26])
    m.box(-92, 92, -32, -31, 63, 87, [26, 241, 27, 26], 23)
    m.quad((-92, -32, 63), (92, -32, 63), (92, -31, 63), (-92, -31, 63), 87)
    # A rim with a sunken roof behind it.
    ring, well = [(-92, -31), (92, -31), (92, 28), (-92, 28)], [(-89, -28), (89, -28), (89, 25), (-89, 25)]
    for i, ink in enumerate((25, 26, 26, 24)):
        j = (i + 1) % 4
        m.quad((*ring[i], 87), (*ring[j], 87), (*well[j], 87), (*well[i], 87), 21)
        m.quad((*well[i], 84), (*well[j], 84), (*well[j], 87), (*well[i], 87), ink)
    m.quad(*[(*p, 84) for p in well], 22)
    roof_blade(m)
    # A dorsal fin near each end, low at the front.
    for s in (-1, 1):
        x, X = sorted((s * 72, s * 79))
        m.blade(x, X, [(16, 84), (12, 87), (2, 99), (-2, 102.5), (-8, 105.5), (-17, 107), (-24, 106), (-29, 103), (-29, 84)], 84,
                [20, 20, 20, 21, 21, 22, 22, 26], 241 if s > 0 else 26)
    # The pier in the middle, over the doorway.
    m.box(-14, 13, 10, 30, 20, 94, [27, 241, 27, 26], 22)
    m.quad((-14, 28, 20), (13, 28, 20), (13, 30, 20), (-14, 30, 20), 241)
    for x, X, y in ((-76, -44, 28.1), (-44, -14, 28.1), (13, 44, 28.1), (44, 76, 28.1), (-14, 13, 30.1)):
        m.quad((x, y, 52), (X, y, 52), (X, y, 87), (x, y, 87), CROWN)
        low = 20 if y > 30 else 0
        m.quad((x, y, low), (X, y, low), (X, y, 52), (x, y, 52), DOORS)
    m.quad((-14, 30.1, 87), (13, 30.1, 87), (13, 30.1, 94), (-14, 30.1, 94), CROWN)
    m.quad((-14, 28.1, 0), (13, 28.1, 0), (13, 28.1, 20), (-14, 28.1, 20), DOORS)
    # Three notches with bright slats on each front corner.
    for s in (-1, 1):
        for z in (4, 36, 64.5):
            m.box(*sorted((s * 86, s * 92.3)), 22, 28.3, z, z + 10, 87, 87)
            for i in range(4):
                h = z + .3 + 2.7 * i
                m.box(*sorted((s * 86, s * 92.7)), 22, 28.7, h, h + 1.3, [23, 24, 20, 23], 20)
    ends(m)
    rear(m)
    # The sign: three golden boards, tall on the left, with a letter on each.
    for i, x in enumerate((-52, -14, 24)):
        face = [(x, 88), (x + 10, 88), (x + 19, 108), (x, 116)]
        for y in (-13, -8):
            m.quad(*[(u, y, v) for u, v in face], 71)
        for (u, v), (U, V), ink in zip(face, face[1:] + face[:1], (74, 75, 67, 72), strict=True):
            m.quad((u, -13, v), (U, -13, V), (U, -8, V), (u, -8, v), ink)
        m.quad((x, -7.9, 97), (x + 14, -7.9, 97), (x + 14, -7.9, 110), (x, -7.9, 111),
               ("letters", lambda u, _, v, i=i, x=x: (14 * i + u - x, 111 - v)))
    return m


def ends(m):
    # A plate between each end and its tower, above their feet.
    for s in (-1, 1):
        plate = [(92, -4), (120, -4), (120, 1), (104, 22), (92, 22)]
        m.slab([(x * s, y) for x, y in plate][::s], 65, 69, 27, 22, 87, .08)
    # Panels, a door and rows of slots on the end that the original never shows.
    for y in (-22, -4):
        m.quad((-92.2, y, 8), (-92.2, y + 14, 8), (-92.2, y + 14, 58), (-92.2, y, 58), 25)
        for k in range(3):
            m.quad((-92.3, y + 2 + 4 * k, 34), (-92.3, y + 4 + 4 * k, 34), (-92.3, y + 4 + 4 * k, 54), (-92.3, y + 2 + 4 * k, 54), 228)
    m.box(-94, -92, -20, -10, 0, 24, 26, 24)
    m.quad((-94.1, -19, 0), (-94.1, -11, 0), (-94.1, -11, 22), (-94.1, -19, 22), 87)


def rear(m):
    # The original never shows this side. It has the glass and the golden rails of the front, a freight gate and piers.
    for x in (-91.5, -58, -24, 18, 52, 85.5):
        m.course(x + 3, -29, 3.6, 2, x + 3, -29, 3, 63, [25, 26, 26, 25])
    m.box(-17, 17, -32.32, -31, 0, 34, [26, 26, 26, 25], 24)
    m.quad((-14, -32.375, 0), (14, -32.375, 0), (14, -32.375, 30), (-14, -32.375, 30), 87)
    for z in range(4, 30, 4):
        m.quad((-14, -32.43, z), (14, -32.43, z), (14, -32.43, z + 1), (-14, -32.43, z + 1), 25)
    m.box(-15, 15, -32.54, -31.55, 40, 80, [27, 27, 27, 26], 23)
    m.box(-9, 9, -32.87, -32.54, 50, 68, 71, 68)
    for a in (-6, -1.5, 3):
        m.quad((a, -32.925, 53), (a + 3, -32.925, 53), (a + 3, -32.925, 65), (a, -32.925, 65), 74)
    for s in (-1, 1):
        for x, low in ((22.5, 12), (31, 12), (39.5, 12), (48, 16), (62.5, 20), (71, 24), (79.5, 28)):
            a, b = sorted((s * x - 2.4, s * x + 2.4))
            m.quad((a, -31.11, low), (b, -31.11, low), (b, -31.11, 52), (a, -31.11, 52), 87)
            m.quad((a + .7, -31.165, low + .7), (b - .7, -31.165, low + .7), (b - .7, -31.165, 51.3), (a + .7, -31.165, 51.3), 225)
        # The rails climb towards the ends.
        for x, z, X, Z in ((16, 66, 44, 66), (44, 66, 50, 71), (50, 71, 88, 71)):
            for d, ink in ((0, 70), (2.4, 68)):
                m.quad((s * x, -32.6, z + d), (s * X, -32.6, Z + d), (s * X, -32.6, Z + d + 1.8), (s * x, -32.6, z + d + 1.8), ink)
                m.quad((s * x, -32.6, z + d + 1.8), (s * X, -32.6, Z + d + 1.8), (s * X, -32, Z + d + 1.8), (s * x, -32, z + d + 1.8), 66)
                m.quad((s * x, -32.6, z + d), (s * X, -32.6, Z + d), (s * X, -32, Z + d), (s * x, -32, z + d), 74)


def tower(low):
    m = Port("port-tower-low" if low else "port-tower")
    top = 80 if low else 112
    m.course(0, -16, 14, 0, 0, -16, 14, 27, [27, 241, 27, 26])
    m.course(0, -16, 14, 27, 0, -16, 12.5, 28.5, [26, 239, 22, 26])
    m.course(0, -16, 12.5, 28.5, 0, -16, 12.5, top, [27, 241, 26, 26], 24)
    if not low:
        for k in range(4):
            def pane(u, z, out):
                x, y = turn(u, -12.5 - out, k)
                return x, y - 16, z

            glass, edge = (11, 10) if k % 2 else (7, 9)
            m.quad(pane(-4, 84.5, .1), pane(4, 84.5, .1), pane(10.5, 110, .1), pane(-10.5, 110, .1), edge)
            m.quad(pane(-3.2, 85.5, .2), pane(3.2, 85.5, .2), pane(9.3, 109, .2), pane(-9.3, 109, .2), glass)
    # A service door behind, and louvres above it.
    m.quad((-5, -30.1, 0), (5, -30.1, 0), (5, -30.1, 17), (-5, -30.1, 17), 241)
    for z in range(32, 42, 3):
        m.quad((-7, -28.6, z), (7, -28.6, z), (7, -28.6, z + 1.2), (-7, -28.6, z + 1.2), 25)
    return m


def wing(tile, outline, spine, inks=(27, 26, 26, 23, 25, 21)):
    """A landing stage on the tower's side, with a fin that curves up at its outer end."""
    m = Port(f"port-wing-{tile}")
    low, ledge, side, top, cheek, crest = inks
    m.slab(outline, 0, 1.4, low, ledge, 87, .1)
    m.slab(outline, 1.4, 4, side, top)
    n = len(spine) - 1

    def normal(i):
        """Across the spine at one of its points, so that neighbouring pieces share their corners."""
        (x, y), (X, Y) = spine[max(0, i - 1)], spine[min(n, i + 1)]
        length = ((X - x) ** 2 + (Y - y) ** 2) ** .5
        return (Y - y) / length, (x - X) / length

    for i, ((x, y), (X, Y)) in enumerate(pairwise(spine)):
        def at(x, y, t, side):
            # The fin leans outwards and rises to its tip.
            w = 1.6 * (1 - .6 * t)
            return x + side[0] * w, y + side[1] * w

        t, T = i / n, (i + 1) / n
        z, Z = 4 + 11 * t ** 1.6, 4 + 11 * T ** 1.6
        (nx, ny), (mx, my) = normal(i), normal(i + 1)
        a, b = at(x, y, t, (nx, ny)), at(X, Y, T, (mx, my))
        c, d = at(x, y, t, (-nx, -ny)), at(X, Y, T, (-mx, -my))
        m.quad((*a, 4), (*b, 4), (*b, Z), (*a, z), cheek)
        m.quad((*c, 4), (*d, 4), (*d, Z), (*c, z), 241)
        m.quad((*a, z), (*b, Z), (*d, Z), (*c, z), crest)
        if i == n - 1:
            m.quad((*b, 4), (*d, 4), (*d, Z), (*b, Z), side)
    return m


def port():
    yield fin()
    yield dish(497, 1)
    yield dish(506, -1)
    m = Port("port-wall-484")
    wall_x(m, -16)
    horn(m, -9, 1)
    yield m
    m = Port("port-wall-486")
    wall_x(m, 0)
    yield m
    m = Port("port-wall-487")
    corner_wall(m, 1)
    yield m
    m = Port("port-wall-488")
    wall_y(m)
    yield m
    m = Port("port-wall-492")
    wall_x(m, 0, (-14, 2))
    horn(m, -7, -1)
    yield m
    m = Port("port-wall-494")
    wall_x(m, 0, (-14, 2))
    yield m
    m = Port("port-wall-495")
    corner_wall(m, -1)
    yield m
    yield shaft()


def parts():
    yield shaft_sides()
    yield terminal()
    yield tower(False)
    yield tower(True)
    yield wing(498, [(16, -15.5), (19.4, -12.8), (19.4, 10.4), (-3.3, .8), (-3.3, -13.7)],
               [(6, -1), (4, -4), (3, -8), (4, -11), (7, -13), (11.8, -14)])
    yield wing(509, [(3.5, -7.5), (3.5, 7), (-16, 15.6), (-19.4, 12.8), (-19.4, -12.8), (-16, -15.6)],
               [(-8, 4), (-10, 1), (-11, -3), (-10.5, -7), (-9, -10), (-6, -11)],
               (241, 241, 241, 240, 240, 27))


if __name__ == "__main__":
    export("city-port.glb", port())
    export("city-terminal.glb", parts())
