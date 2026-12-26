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
        # The shadow under the tube, a foot of steel, and the posts between the panels.
        m.quad((x + 7 * s, -16, 21), (x + 7 * s, 16, 21), (x + 8 * s, 16, 21), (x + 8 * s, -16, 21), 241)
        m.box(*sorted((x + 7 * s, x + 7.9 * s)), -16, 16, 0, 2.2, 26, 25)
        for y in (-16, 0):
            m.box(*sorted((x + 7 * s, x + 7.7 * s)), y, y + 1.6, 2.2, 21, 26)
    for y in ribs:
        ring = [(x + a * 1.05, 21 + (z - 21) * 1.045) for a, z in vault()]
        for (a, z), (b, Z), ink in zip(ring[:-1], ring[1:], (74, 73, 72, 71, 70, 68, 66, 66, 68, 70, 72, 74), strict=True):
            m.quad((a, y, z), (a, y + 2, z), (b, y + 2, Z), (b, y, Z), ink)
        m.quad((x + 7.4, y, 0), (x + 7.4, y + 2, 0), (x + 7.4, y + 2, 21), (x + 7.4, y, 21), 74)


def wall_y(m):
    """A wall along X, of light stone."""
    arc = vault()
    for (a, z), (b, Z), ink in zip(arc[:-1], arc[1:], TUBE, strict=True):
        m.quad((-16, a, z), (16, a, z), (16, b, Z), (-16, b, Z), ink)
    for s in (-1, 1):
        m.quad((-16, 7 * s, 0), (16, 7 * s, 0), (16, 7 * s, 21), (-16, 7 * s, 21), 24)
        m.quad((-16, 7 * s, 21), (16, 7 * s, 21), (16, 8 * s, 21), (-16, 8 * s, 21), 27)
        m.box(-16, 16, *sorted((7 * s, 7.9 * s)), 0, 2.2, 26, 23)
        for x in (-16, 0):
            m.box(x, x + 1.4, *sorted((7 * s, 7.6 * s)), 2.2, 21, 26)
        # A low door in every second panel.
        m.box(5, 11, *sorted((7 * s, 7.5 * s)), 2.2, 14, 25, 23)
        m.quad((6, 7.6 * s, 2.2), (10, 7.6 * s, 2.2), (10, 7.6 * s, 13), (6, 7.6 * s, 13), 241)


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
        for r, foot, eave in ((9, 8.1, 8), (23, 23.9, 24)):
            ring(r, 0, r, 21, 24)
            ring(r, 21, eave, 21, 27)
            ring(foot, 0, foot, 2.2, 26)
            ring(foot, 2.2, r, 2.2, 24)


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


# The light on the lining of a shaft, all round from +X.
LINING = (19, 18, 17, 16, 16, 16, 16, 17, 18, 19, 20, 21, 21, 20, 19, 19,
          19, 18, 17, 16, 16, 16, 16, 17, 18, 19, 20, 21, 21, 20, 19, 19)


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


# The rows of the front's pictures at the foot and the head of a face. The crown of the pier reaches higher.
PICTURE = {("crown", 48): (42, 9), ("doors", 0): (50, 0), ("doors", 20): (29, 0)}


def terminal():
    m = Port("port-terminal")
    # The body, a plinth all round and the crown that overhangs it.
    m.box(-94, 94, -31, 31, 0, 64, [27, 147, 27, 26])
    m.box(-95.5, 95.5, -32, 31.4, 0, 3, 26, 24)
    m.box(-96, 96, -32, 32, 63, 79, [26, 147, 27, 26])
    m.quad((-96, -32, 63), (96, -32, 63), (96, 32, 63), (-96, 32, 63), 87)
    for (x, y), (X, Y), ink in (((-96, -32), (96, -32), 25), ((96, -32), (96, 32), 26), ((96, 32), (-96, 32), 22), ((-96, 32), (-96, -32), 24)):
        m.quad((x, y, 79), (X, Y, 79), (X * .985, Y * .955, 82), (x * .985, y * .955, 82), ink)
    # A rim with a sunken roof behind it.
    m.quad((-94.6, 30.6, 82), (94.6, 30.6, 82), (92, 27, 82), (-92, 27, 82), 22)
    m.quad((-94.6, -30.6, 82), (94.6, -30.6, 82), (92, -28, 82), (-92, -28, 82), 23)
    for s in (-1, 1):
        m.quad((94.6 * s, -30.6, 82), (94.6 * s, 30.6, 82), (92 * s, 27, 82), (92 * s, -28, 82), 23)
        m.quad((92 * s, -28, 80), (92 * s, 27, 80), (92 * s, 27, 82), (92 * s, -28, 82), 26)
    m.quad((-92, 27, 80), (92, 27, 80), (92, 27, 82), (-92, 27, 82), 26)
    m.quad((-92, -28, 80), (92, -28, 80), (92, -28, 82), (-92, -28, 82), 25)
    m.quad((-92, -28, 80), (92, -28, 80), (92, 27, 80), (-92, 27, 80), 23)
    # Three plates like a wing on the roof. Each has pointed tips that sweep up, the top one carries the sign.
    def lens(half, depth, shift, z, Z, lift, inks):
        def edge(i, k):
            t = -1 + i / 12
            return half * t, shift + k * depth * (1 - abs(t) ** 2.4), lift * max(0, abs(t) - .68) ** 2 * 10

        for i in range(24):
            for k in (-1, 1):
                (x, y, h), (X, Y, H) = edge(i, k), edge(i + 1, k)
                m.quad((x, y, z + h), (X, Y, z + H), (X, Y, Z + H), (x, y, Z + h), inks[0] if k > 0 else inks[1])
            (x, y, h), (X, Y, H) = edge(i, -1), edge(i + 1, -1)
            (u, v, _), (U, V, _) = edge(i, 1), edge(i + 1, 1)
            m.quad((x, y, Z + h), (X, Y, Z + H), (U, V, Z + H), (u, v, Z + h), inks[2])
            if inks[3]:
                m.quad((x, y, z + h), (X, Y, z + H), (U, V, z + H), (u, v, z + h), inks[3])

    lens(78, 24, 0, 80, 84, 0, (26, 27, 24, None))
    lens(66, 17, -1, 84, 92, 0, (27, 27, 25, None))
    lens(80, 22, -2, 92, 97, 5, (26, 26, 23, 87))
    # A dorsal fin at each end, low at the front.
    for s in (-1, 1):
        x, X = sorted((s * 80, s * 86))
        m.blade(x, X, [(20, 80), (2, 92), (-12, 98), (-26, 99.5), (-31, 98), (-31, 80)], 80, [20, 20, 21, 22, 26], 147 if s > 0 else 26)
        # Its foot spreads over the roof.
        m.course(s * 83, -6, 7, 80, s * 83, -6, 5, 84, 25, 24)
    # The pictures of the front: the crown, the glass and the door between two piers.
    m.box(-13, 13, 7, 33, 20, 84, [27, 27, 27, 26], 22)
    for (x, X, y, z, Z), name in [((-13, 13, 33.1, 48, 84), "crown"), ((-52, -13, 32.1, 48, 79), "crown"), ((-76, -52, 32.1, 48, 79), "crown"),
                                 ((13, 52, 32.1, 48, 79), "crown"), ((52, 76, 32.1, 48, 79), "crown"), ((-13, 13, 31.2, 0, 20), "doors"),
                                 ((-13, 13, 33.1, 20, 48), "doors"), ((-52, -13, 32.1, 0, 48), "doors"), ((-76, -52, 32.1, 0, 48), "doors"),
                                 ((13, 52, 32.1, 0, 48), "doors"), ((52, 76, 32.1, 0, 48), "doors")]:
        # Each picture has a scale of its own: read off its corners.
        v, V = (50, 29) if Z == 20 else (42, 1) if Z == 84 else PICTURE[name, z]
        m.quad((x, y, z), (X, y, z), (X, y, Z), (x, y, Z),
               (name, lambda a, _, c, z=z, Z=Z, v=v, V=V: (80 + a, v + (V - v) * (c - z) / (Z - z))))
    for x in (-13.2, 13.2):
        m.box(min(x, x * .96), max(x, x * .96), 31, 33.3, 0, 84.6, 26, 23)
    # The notched corner piers.
    for s in (-1, 1):
        m.box(s * 85 - 9.2, s * 85 + 9.2, 13.8, 32.2, 0, 63, [27, 147, 26, 25])
        for z in (5, 9, 13, 33, 37, 41, 53, 57, 61):
            m.box(s * 90 - 5, s * 90 + 5, 23, 33, z, z + 1.4, [23, 24, 20, 23], 20)
            m.quad((s * 90 - 5, 23, z), (s * 90 + 5, 23, z), (s * 90 + 5, 33, z), (s * 90 - 5, 33, z), 87)
    ends(m)
    rear(m)
    # The sign: three golden boards that lean to +X, with a letter on each.
    for i, x in enumerate((-48, -10, 28)):
        a, b, c, d = (x, 97), (x + 12, 97), (x + 20, 119), (x, 119)
        for y in (-2, 2):
            m.quad(*[(u, y, v) for u, v in (a, b, c, d)], 71)
        m.quad((x, -2, 97), (x, 2, 97), (x, 2, 119), (x, -2, 119), 72)
        m.quad((x + 12, -2, 97), (x + 12, 2, 97), (x + 20, 2, 119), (x + 20, -2, 119), 74)
        m.quad((x, -2, 119), (x + 20, -2, 119), (x + 20, 2, 119), (x, 2, 119), 68)
        m.quad((x, 2.1, 101), (x + 14, 2.1, 101), (x + 14, 2.1, 115), (x, 2.1, 115),
               ("letters", lambda u, _, v, i=i, x=x: (14 * i + u - x, 115 - v)))
    return m


def ends(m):
    # A plate between each end and its tower, on a strut that leans on the tower's foot.
    for s in (-1, 1):
        plate = [(96, -4), (120, -4), (120, 3), (106, 25), (97, 25)]
        m.slab([(x * s, y) for x, y in plate][::s], 65, 69, 27, 22, 87, .08)
        for y, z, Y, Z, ink in ((-2, 26, 14, 65, 147), (-2, 40, 8, 65, 147)):
            m.quad((s * 108, y, z), (s * 117, y, z), (s * 117, Y, Z), (s * 108, Y, Z), ink)
        for x, ink in ((108, 27), (117, 241)):
            m.quad((s * x, -2, 26), (s * x, 14, 65), (s * x, 8, 65), (s * x, -2, 40), ink)
        # Panels, a door and a row of slots on the bare end.
        x = 94.3 * s
        for y in (-22, -4):
            m.quad((x, y, 8), (x, y + 14, 8), (x, y + 14, 58), (x, y, 58), 241 if s > 0 else 25)
            for k in range(3 if s < 0 else 0):
                m.quad((x * 1.001, y + 2 + 4 * k, 34), (x * 1.001, y + 4 + 4 * k, 34), (x * 1.001, y + 4 + 4 * k, 54),
                       (x * 1.001, y + 2 + 4 * k, 54), 228)
        m.box(*sorted((94 * s, 96 * s)), -20, -10, 3, 24, 26, 24)
        m.quad((96.1 * s, -19, 3), (96.1 * s, -11, 3), (96.1 * s, -11, 22), (96.1 * s, -19, 22), 87)


def rear(m):
    # The original never shows this side. It has the glass and the golden rails of the front, a freight gate and piers.
    for x in (-92, -58, -24, 18, 52, 86):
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
    m.course(0, -16, 15, 0, 0, -16, 14.4, 24, [147, 241, 27, 147], 24)
    m.course(0, -16, 14.4, 24, 0, -16, 13, 27, [26, 27, 22, 26])
    m.box(-13, 13, -29, -3, 27, top - 2, [147, 241, 26, 147])
    for z in (44, 60) if low else (50, 73):
        # Thin joints between the storeys.
        m.box(-13.2, 13.2, -29.2, -2.8, z, z + .9, [87, 87, 27, 87], 24)
    if not low:
        for k in range(4):
            def pane(u, z, out):
                x, y = turn(u, -13 - out, k)
                return x, y - 16, z

            glass, sill = (11 if k % 2 else 8), 87
            m.quad(pane(-6, 84.5, .1), pane(6, 84.5, .1), pane(12, 110, .1), pane(-12, 110, .1), sill)
            m.quad(pane(-5, 86, .25), pane(5, 86, .25), pane(11, 109.5, .25), pane(-11, 109.5, .25), glass)
            m.quad(pane(-4, 88, .35), pane(-1, 88, .35), pane(-1.5, 109, .35), pane(-9.5, 109, .35), 10 if k % 2 else 7)
    m.course(0, -16, 13.4, top - 4, 0, -16, 16, top - .5, [147, 241, 27, 147])
    m.course(0, -16, 16, top - .5, 0, -16, 16, top, 25, 24)
    # A service door behind, and louvres above it.
    m.quad((-5, -31.1, 0), (5, -31.1, 0), (5, -31, 17), (-5, -31, 17), 241)
    for z in range(32, 42, 3):
        m.quad((-7, -29.3, z), (7, -29.3, z), (7, -29.3, z + 1.2), (-7, -29.3, z + 1.2), 25)
    return m


def wing(tile, outline, spine):
    """A landing stage on the tower's side, with a fin that curves up at its outer end."""
    m = Port(f"port-wing-{tile}")
    m.slab(outline, 0, 1.4, 27, 26, 87, .1)
    m.slab(outline, 1.4, 4, 26, 23)
    n = len(spine) - 1
    for i, ((x, y), (X, Y)) in enumerate(pairwise(spine)):
        def at(x, y, t, side):
            # The fin leans outwards and rises to its tip.
            w = 1.6 * (1 - .6 * t)
            return x + side[0] * w, y + side[1] * w

        t, T = i / n, (i + 1) / n
        z, Z = 4 + 11 * t ** 1.6, 4 + 11 * T ** 1.6
        length = ((X - x) ** 2 + (Y - y) ** 2) ** .5
        nx, ny = (Y - y) / length, (x - X) / length
        a, b = at(x, y, t, (nx, ny)), at(X, Y, T, (nx, ny))
        c, d = at(x, y, t, (-nx, -ny)), at(X, Y, T, (-nx, -ny))
        m.quad((*a, 4), (*b, 4), (*b, Z), (*a, z), 25)
        m.quad((*c, 4), (*d, 4), (*d, Z), (*c, z), 147)
        m.quad((*a, z), (*b, Z), (*d, Z), (*c, z), 21)
        if i == n - 1:
            m.quad((*b, 4), (*d, 4), (*d, Z), (*b, Z), 26)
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
    wall_x(m, 0, (-16, 0))
    horn(m, -7, -1)
    yield m
    m = Port("port-wall-494")
    wall_x(m, 0, (-16, 0))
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
               [(-8, 4), (-10, 1), (-11, -3), (-10.5, -7), (-9, -10), (-6, -11)])


if __name__ == "__main__":
    export("city-port.glb", port())
    export("city-terminal.glb", parts())
