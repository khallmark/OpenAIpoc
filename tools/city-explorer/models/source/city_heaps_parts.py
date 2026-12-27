"""Rubble heaps where a City building fell: broken slabs, brick, bent bars and loose
stones. The voxels decide what is hit. 219 and 221 stay within them. The voxels of 220
and 222 to 225 do not follow their sprites, so those heaps follow the sprite instead,
over their own tile. The sides away from the classic camera are inferred."""

import math
import sys
from itertools import pairwise
from pathlib import Path

import bmesh
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_parts import Part, export

# Inks: front or left side, top, right side, back
GREY = (87, 86, 87, 87)
MID = (86, 86, 87, 87)
PALE = (145, 85, 86, 86)
DUST = (85, 84, 145, 145)
BRICK = (122, 121, 123, 123)
BRIGHT = (121, 120, 122, 123)
RIM, DARK, STEEL = 25, 111, (25, 27)

# Where each sprite has no transparent texel: left, top, right, bottom.
SOLID = {
        219: ((30, 30, 41, 43), (45, 28, 56, 35), (22, 29, 30, 34), (30, 34, 45, 42), (33, 26, 39, 44), (42, 25, 47, 31), (42, 33, 53, 37), (23, 26,
          26, 35), (19, 33, 23, 36), (28, 37, 46, 40), (48, 27, 56, 30), (24, 27, 27, 36), (31, 27, 39, 30), (41, 28, 57, 31)),
        220: ((40, 11, 45, 38), (36, 12, 39, 39), (25, 17, 33, 25), (32, 30, 49, 36), (40, 26, 53, 32), (38, 8, 44, 27), (22, 23, 28, 27), (35, 18,
          46, 27), (30, 33, 46, 37), (25, 17, 45, 22), (33, 24, 48, 27), (20, 25, 25, 28), (24, 19, 30, 26), (36, 28, 54, 32)),
        221: ((11, 23, 20, 36), (30, 22, 34, 40), (11, 26, 34, 31), (23, 38, 30, 45), (37, 29, 43, 37), (14, 25, 21, 39), (8, 30, 25, 34), (30, 35,
          40, 39), (12, 20, 17, 37), (24, 33, 27, 38), (29, 21, 32, 36), (22, 23, 26, 26), (15, 21, 18, 41), (36, 31, 42, 38)),
        222: ((32, 37, 39, 46), (41, 35, 48, 41), (29, 24, 32, 36), (25, 33, 29, 42), (33, 33, 36, 37), (42, 34, 47, 42), (32, 38, 41, 43), (24, 43,
          27, 46), (30, 43, 33, 47), (28, 29, 32, 33), (33, 35, 38, 38)),
        223: ((26, 15, 45, 22), (27, 10, 37, 15), (40, 22, 46, 30), (34, 10, 37, 30), (30, 7, 36, 10), (40, 24, 49, 29), (20, 19, 23, 23), (39, 14,
          45, 26), (17, 22, 20, 25), (30, 29, 33, 32), (38, 28, 42, 31), (24, 18, 45, 21), (47, 26, 50, 30), (31, 14, 38, 23)),
        224: ((6, 18, 20, 27), (9, 10, 14, 31), (17, 22, 23, 33), (1, 24, 7, 31), (11, 30, 18, 35), (23, 30, 27, 34), (7, 14, 15, 18), (0, 26, 14,
          29), (19, 22, 22, 35), (2, 24, 7, 32), (6, 16, 16, 19), (17, 17, 20, 34), (17, 28, 25, 31)),
        225: ((46, 17, 56, 35), (34, 24, 59, 31), (36, 19, 44, 24), (49, 11, 55, 17), (42, 23, 53, 36), (32, 27, 62, 30), (38, 16, 42, 19), (41, 34,
          45, 38), (32, 27, 39, 32), (47, 13, 55, 17), (42, 24, 59, 33)),
}


def rand(*seed):
    x = math.sin(sum((i + 1) * 12.9898 * s for i, s in enumerate(seed)) + 4.1) * 43758.5453
    return x - math.floor(x)


def on(u, v, z=0):
    """The point at height z that the classic camera sees at the texel (u, v)."""
    s, d = 2 * (v - 32 + z), u - 32
    return V(((s + d) / 2, (s - d) / 2, z))


def speckle(tile, points):
    """The sprite's own texels for a face. It takes those it covers in the classic view,
    or the nearest patch without a hole."""
    uv = [(32 + p.x - p.y, 32 + (p.x + p.y) / 2 - p.z) for p in points]
    (l, r), (t, b) = ((min(a), max(a)) for a in zip(*uv))

    def fit(patch):
        cost, moves = 0, []
        for low, high, a, z in ((l, r, patch[0] + .1, patch[2] - .1), (t, b, patch[1] + .1, patch[3] - .1)):
            size = high - low
            k = min(1, (z - a) / max(size, .01))
            start = min(max(low, a), z - size * k)
            cost += abs(start - low) + 3 * size * (1 - k)
            moves.append((low, k, start))
        return cost, moves
    _, ((l, k, a), (t, m, c)) = min((fit(patch) for patch in SOLID[tile]), key=lambda f: f[0])
    return "tile", lambda x, y, z: (a + (32 + x - y - l) * k, c + (32 + (x + y) / 2 - z - t) * m)


class Heap:
    def __init__(self, tile):
        self.tile, self.faces, self.solids = tile, [], []

    def solid(self, faces, joints=()):
        """Add one convex piece, given as (corners, ink) facing out. Joints close the
        piece for the test of what it hides, but are not drawn."""
        planes = []
        for points, _ in [*faces, *joints]:
            n = (points[1] - points[0]).cross(points[2] - points[0])
            if n.length > 1e-6:
                n.normalize()
                planes.append((n, n.dot(points[0])))
        self.solids.append(lambda p: all(n.dot(p) < d - .02 for n, d in planes))
        self.faces += [(p, ink, len(self.solids) - 1) for p, ink in faces]

    def mound(self, outline, height, seed, inks=(87, 86, 87, 145, 86, 87, 87)):
        """Low ground of small debris. outline gives its reach every 360/n degrees."""
        n = len(outline)
        ring = lambda k, z, s: [V((r * k * math.cos(a), r * k * math.sin(a), z * (1 - s * rand(seed, i, k)) if z else 0))
                                for i, r in enumerate(outline) for a in [(i + .5 * rand(seed, i)) * math.tau / n]]
        low, mid, top = ring(1, 0, 0), ring(.72, height * .5, .5), ring(.34, height, .4)
        middle = sum(top, V((0, 0, 0))) / n
        faces = []
        for i in range(n):
            j = (i + 1) % n
            for a, b in ((low, mid), (mid, top)):
                ink = inks[int(rand(seed, i, len(faces)) * len(inks))]
                faces += [([a[i], a[j], b[j]], ink), ([a[i], b[j], b[i]], ink)]
            faces.append(([top[i], top[j], middle], inks[i % len(inks)]))

        def under(p):
            for (a, b, c), _ in faces:
                area = (b - a).xy.cross((c - a).xy)
                s, t = (p - a).xy.cross((c - a).xy) / area, (b - a).xy.cross((p - a).xy) / area
                if s >= 0 and t >= 0 and s + t <= 1:
                    return p.z < a.z + s * (b.z - a.z) + t * (c.z - a.z) - .02
            return False
        self.solids.append(under)
        self.faces += [(p, ink, len(self.solids) - 1) for p, ink in faces]
        # Chips lie on the slopes, sunk in a little.
        for i in range(n):
            a, k = (i + rand(seed, i, 5)) * math.tau / n, .5 + .4 * rand(seed, i, 6)
            x, y = outline[i] * k * math.cos(a), outline[i] * k * math.sin(a)
            z = 0
            while under(V((x, y, z))):
                z += .1
            size = 1.5 + 1.3 * rand(seed, i, 7)
            self.chip((x, y, max(0, z - .3)), size, seed * 20 + i, (GREY, PALE, BRICK, MID, DUST, GREY)[i % 6])

    def chip(self, at, size, seed, inks):
        """A small wedge of concrete or brick."""
        a = math.tau * rand(seed)
        turned = lambda x, y, z: V(at) + V((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)) * size
        low = [turned(x, y, 0) for x, y in ((-.6, -.4), (.6, -.5), (.5, .4), (-.5, .5))]
        high = [turned(x, y, z) for x, y, z in ((-.4, -.3, .3), (.4, -.3, .7), (.3, .3, .6), (-.4, .3, .25))]
        faces = [([low[i], low[j], high[j], high[i]], inks[0]) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]
        self.solid(faces + [(high[:3], inks[1]), ([high[0], high[2], high[3]], inks[1])], [(low[::-1], 0)])

    def slab(self, base, top, wide, thick, ends, inks=GREY, rim=RIM, turn=0, taper=1, feet=None):
        """A broken slab from base to top. ends are the lengths of its strips, so its
        upper edge is ragged. rim is the broken edge that catches the light."""
        base, top = V(base), V(top)
        a = math.radians(turn - 45)
        across, up = V((math.cos(a), math.sin(a), 0)), top - base
        back = across.cross(up).normalized() * thick
        n = len(ends) - 1
        feet = feet or [0] * (n + 1)
        side = lambda i, h: across * wide * (i / n - .5) * (1 + (taper - 1) * h)
        at = lambda i, h: base + up * h + side(i, h)
        self.strips([(at(i, feet[i]), at(i, ends[i])) for i in range(n + 1)], back, inks, rim, (wide, base.x))

    def panel(self, tops, plane, back, inks=GREY, rim=RIM, lean=.15):
        """A broken slab standing on the ground, with its upper edge at the texels tops,
        from left to right. plane gives x + y along its foot, for each u."""
        ends = []
        for u, v in tops:
            s = plane(u) if callable(plane) else plane
            z = (32 + s / 2 - v) / (1 + lean / 2)
            ends.append((on(u, 32 + s / 2), on(u, v, z)))
        self.strips(ends, V((*back, 0)), inks, rim, tops[0])

    def strips(self, ends, back, inks, rim, key):
        """Join (foot, top) pairs into a slab. back is its thickness."""
        front, crown, dark, rear = inks
        n = len(ends) - 1
        for i in range(n):
            j = i + 1
            (a, d), (b, c) = ends[i], ends[j]
            A, B, C, D = (p + back for p in (a, b, c, d))
            # A stain runs unevenly across the front.
            e, f = (p.lerp(q, .3 + .5 * rand(*key, k)) for p, q, k in ((a, d, i), (b, c, j)))
            faces = [([d, c, f, e], crown), ([e, f, b, a], front), ([C, D, A, B], rear),
                     ([D, C, c, d], crown), ([B, A, a, b], DARK)]
            left, right = ([A, D, d, a], dark), ([c, C, B, b], rim)
            faces += [left] * (i == 0) + [right] * (j == n)
            self.solid(faces, (left, right))

    def stone(self, at, size, seed, inks=GREY, turn=None):
        """An angular block: a box with uneven, cut corners."""
        x, y, z = at
        a = math.radians(turn if turn is not None else 360 * rand(seed))
        points = []
        for i in range(8):
            p = [(1 if i >> k & 1 else -1) * size[k] / 2 * (1 - .42 * rand(seed, i, k)) for k in range(3)]
            points.append(V((x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), z + size[2] / 2 + p[2])))
        bm = bmesh.new()
        vertices = [bm.verts.new(p) for p in points]
        bmesh.ops.convex_hull(bm, input=vertices)
        bmesh.ops.dissolve_limit(bm, angle_limit=.12, verts=bm.verts, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        faces = []
        for face in bm.faces:
            n = face.normal
            ink = inks[1] if n.z > .55 else inks[0] if n.y >= abs(n.x) or n.x < -.5 else inks[2] if n.x > 0 else inks[3]
            faces.append(([v.co.copy() for v in face.verts], ink))
        bm.free()
        self.solid(faces)

    def bar(self, *path, wide=.65, inks=STEEL):
        """A bent reinforcing bar with a square section and mitred bends."""
        path = [V(p) for p in path]
        rings = []
        for i, p in enumerate(path):
            along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = along.cross(V((0, 0, 1)) if abs(along.z) < .9 else V((1, -1, 0))).normalized() * wide / 2
            if i and side.dot(rings[-1][1] - rings[-1][0]) < 0:  # Keep the section from turning over
                side = -side
            rise = side.cross(along).normalized() * wide / 2
            rings.append([p - side - rise, p + side - rise, p + side + rise, p - side + rise])
        for a, b in pairwise(rings):
            for i in range(4):
                j = (i + 1) % 4
                self.faces.append(([a[j], a[i], b[i], b[j]], inks[i % 2], None))
        self.faces += [(rings[0], inks[1], None), (rings[-1][::-1], inks[1], None)]

    def part(self):
        part = Part(f"scenery-{self.tile}")
        for points, ink, own in self.faces:
            points = above(points)
            if len(points) < 3:
                continue
            middle = sum(points, V((0, 0, 0))) / len(points)
            n = sum(((points[i] - points[0]).cross(points[i + 1] - points[0]) for i in range(1, len(points) - 1)), V((0, 0, 0)))
            if n.length < .02:
                continue
            n.normalize()
            if n.z < -.99 and middle.z < .01:  # Lies on the ground
                continue
            # Leave out what another piece hides.
            tests = [middle] + [p.lerp(middle, k) for p in points for k in (.03, .5)]
            tests += [p.lerp(q, .5).lerp(middle, .03) for p, q in zip(points, points[1:] + points[:1])]
            if any(all(inside(p) for p in tests) for i, inside in enumerate(self.solids) if i != own):
                continue
            wall = .915 - .07 * n.x + .07 * n.y
            light = round(wall + (1.02 - wall) * n.z if n.z > 0 else wall + .1 * n.z, 3)
            # The back of a piece repeats its front. Texels would streak on a face seen edge-on.
            if own is not None and n.z > -.5 and abs(n.x + n.y + n.z) > .3:
                ink = speckle(self.tile, points)
                light = round((1 + light) / 2, 3)  # The sprite is shaded already
            for i in range(1, len(points) - 1, 2):
                last = points[min(i + 2, len(points) - 1)]
                part.quad(*(tuple(p) for p in (points[0], points[i], points[i + 1], last)), ink, light)
        return part


def above(points):
    """Cut a face off at the ground."""
    kept = []
    for p, q in zip(points, points[1:] + points[:1]):
        if p.z >= 0:
            kept.append(p)
        if (p.z < 0) != (q.z < 0) and abs(p.z - q.z) > 1e-9:
            kept.append(p.lerp(q, p.z / (p.z - q.z)))
    return [p for p, q in zip(kept, kept[1:] + kept[:1]) if (p - q).length > 1e-4]


def brick_ramp(h):
    """219: a long brick slab slid towards the camera, between grey slabs."""
    h.mound([14, 14, 13, 12, 9, 8, 8, 8, 9, 11, 13, 14], 3.4, 1)
    h.slab(on(35, 42), on(34, 26.6, 6.6), 8.6, 2, (.8, 1, .88, 1.02, .7), BRIGHT, turn=8, feet=(.12, .03, 0, .05, .2))
    h.slab(on(26, 37), on(24.5, 25.4, 6.6), 4.6, 1.5, (.9, 1.02, .6), GREY, taper=.7, turn=14)
    h.slab(on(43, 37), on(43.5, 24, 6.6), 6.5, 1.8, (.55, .8, 1.03, .7), MID, taper=.75, turn=22)
    h.slab(on(52.4, 35.4), on(51.5, 27.6, 4.4), 6.4, 1.6, (.9, 1.05, .95, .7), GREY, turn=-6)
    h.stone((6, 11.4, 0), (7, 5, 3.2), 11, BRIGHT, 20)
    h.stone((.6, 13, 0), (3.4, 3, 1.8), 12, BRICK)
    h.stone((-3.4, 8.6, 0), (3.6, 3, 2.6), 13, DUST)
    h.stone((13, 3.6, 0), (4.4, 4, 2.8), 14, PALE)
    h.stone((13.6, 11.6, 0), (3, 3, 2), 15, MID)
    h.stone((-2, -3, 0), (5, 4, 2.2), 16, GREY)
    h.stone((1, -9, 0), (5, 4.6, 3.4), 17, MID)
    h.stone((-6.6, 1.6, 0), (3.6, 4, 2.6), 18, BRICK)
    h.bar(on(48, 33, 2), on(51, 27, 5.4), on(55.5, 27.4, 6), on(58, 29.6, 4))
    h.bar((-3.4, 1, 1.4), (-5, 1.6, 3.6), (-7, 2.4, 4.4))


def toppled_tower(h):
    """220: one tall slab still standing, brick and slabs in front of it."""
    h.panel([(36, 12), (37, 9.6), (38.4, 8.4), (41, 8.6), (43, 7.4)], -16, (0, -1.6), GREY, lean=.04)
    h.panel([(32, 17.6), (34, 16.4), (37, 17), (40, 17.6), (44, 16.4)], -9, (0, -2.4), GREY)
    h.panel([(23.6, 19.4), (25, 17.4), (28, 16.8), (30, 17.4)], -11, (0, -1.8), MID)
    h.panel([(17, 26), (19.6, 24.4), (22, 22.6), (25, 21)], -8, (0, -2), MID)
    h.panel([(42, 25), (43.6, 20), (45, 19), (46.6, 21), (48.4, 24)], -3, (-1, -1.6), BRICK)
    h.panel([(46, 26), (49, 27), (52, 25.4), (53.4, 26.4)], 0, (0, -2), BRIGHT)
    h.panel([(34, 28.6), (37, 27.6), (40, 28.8), (43, 26.4), (47, 27.6)], 5, (0, -2), MID)
    h.panel([(30, 35), (33, 34), (36, 34.6), (39, 34), (43, 35), (45, 36)], 11, (0, -1.6), BRIGHT)
    h.panel([(28, 33.4), (30, 32.6), (32, 30), (34.4, 31)], 6, (0, -1.6), GREY)
    h.stone(on(48.4, 33.6), (4, 4, 3.4), 23, GREY)
    h.stone(on(38, 39), (2, 2, 2), 24, PALE)
    h.stone(on(18.6, 28), (2.6, 2.6, 2), 26, DUST)
    h.stone((-6, -1, 0), (6, 6, 3), 28, GREY)
    h.stone((2, -9, 0), (7, 5, 4), 29, MID)
    for i, (u, v) in enumerate(((24.6, 29.6), (24.6, 32.6), (52, 32), (36, 38.4), (33, 38))):
        h.chip(on(u, v), 1.7, 400 + i, (GREY, BRICK)[i % 2])
    h.bar(on(31, 24, 2), on(30.4, 21, 4), on(30.6, 17.6, 7))
    h.bar(on(32, 35, 1), on(33, 32, 2.4), on(35, 30.6, 3.4))


def slab_field(h):
    """221: five slabs tipped different ways over the whole tile."""
    h.mound([11, 13, 14, 14, 14, 13, 11, 8, 7, 7, 8, 9], 3, 3)
    h.slab(on(17.6, 31), on(17, 21, 6.6), 7.4, 1.4, (1.02, .9, .94, .6), PALE, taper=.9, turn=12)
    h.slab(on(17, 37.6), on(15.6, 29.4, 3.8), 6.4, 1.8, (.8, 1, 1.04, .9), BRICK, rim=87, taper=1.2)
    h.slab(on(31, 34), on(31, 21.6, 6.6), 6, 1.6, (.8, 1.03, .92, .7), DUST, rim=86, turn=20)
    h.slab(on(25, 33), on(24, 23, 6.2), 4.4, 1.5, (.95, 1, .6), GREY)
    h.slab(on(27, 43), on(26.6, 33.4, 4.4), 6.4, 1.8, (.7, .97, 1.02, .6), MID, turn=14)
    h.slab(on(41, 37), on(41, 28.6, 5), 6, 1.6, (.75, .95, 1.03, .8), GREY, turn=26)
    h.stone((11, 7, 0), (6, 5, 3.4), 31, MID)
    h.stone((12.6, -1.4, 0), (3.6, 3, 2.4), 32, GREY)
    h.stone((-4.6, 12.6, 0), (4, 3.6, 2.6), 33, BRICK)
    h.stone((-2.4, -6.6, 0), (6, 5, 3.4), 34, GREY)
    h.panel([(7.4, 32), (8.4, 30), (10, 28.6), (13, 28)], 5, (0, -2), MID)
    h.stone((-9, -4, 0), (4.4, 5, 3), 36, MID)
    h.bar(on(34, 38, 2), on(36, 33, 4.6), on(40, 33.6, 5.4), on(43, 36, 3.6))
    h.bar(on(20, 31, 3), on(22, 25.4, 6), on(24.6, 25.4, 6.6))


def lone_post(h):
    """222: a thin post behind a clump of brick, with grey blocks at both ends."""
    h.panel([(28.6, 23.6), (30.4, 21.6)], 2, (0, -1.3), GREY, lean=.03)
    h.panel([(27.6, 31.4), (29, 29), (31, 30.4)], 6, (0, -1.6), BRICK)
    h.panel([(24.8, 34.4), (26.4, 33.4), (30, 33)], 13, (0, -2), GREY)
    h.panel([(23.4, 40), (25, 38.6), (28, 39)], lambda u: u - 1, (0, -2), BRICK, lean=.05)
    h.panel([(32, 35), (33, 32.4), (34.6, 32.6), (37, 34.4), (39, 35.4), (41, 38)], 12, (0, -2.4), BRICK)
    h.panel([(30, 40.6), (32, 38.4), (35, 38), (39, 39.4)], 24, (0, -2.6), BRIGHT)
    h.panel([(44, 36.4), (45.6, 35), (49, 35.4), (51.4, 36.6)], lambda u: 63 - u, (-3, 0), PALE, lean=.05)
    h.stone(on(21.6, 40.6), (2.6, 2.4, 2), 43, GREY)
    h.stone(on(31, 45), (3, 3, 3), 44, BRIGHT, 10)
    h.stone(on(41, 41), (3.4, 3.4, 3), 45, BRICK, 20)
    h.stone((3, 0, 0), (6, 6, 3.4), 46, GREY, 15)
    h.stone((9, -1, 0), (5, 5, 3.6), 47, MID, 40)
    h.chip(on(25.4, 42.6), 1.8, 420, BRICK)
    h.chip(on(36, 44), 1.8, 421, GREY)
    h.bar(on(32.6, 45, .5), on(35, 45, .8), on(37, 44.4, .5))
    h.bar(on(31, 37, 3), on(31.6, 34, 5), on(33, 32.6, 6))


def broken_wall(h):
    """223: a broad piece of wall with a pale block in front at its right."""
    h.panel([(25, 16), (26.4, 12), (28.4, 9), (30.4, 7.4), (33, 6.8), (36, 8)], -21, (0, -1.8), GREY, lean=.02)
    h.panel([(37, 18), (39.6, 17), (43, 15.4), (46, 14.6), (48.6, 15)], -12, (0, -1.4), PALE, lean=.04)
    h.panel([(33.6, 21), (35, 19.4), (37.6, 20.4)], -2, (0, -1.6), GREY)
    h.panel([(17, 23), (18.6, 21), (21, 20.4)], -14, (0, -1.8), BRIGHT, rim=86)
    h.panel([(39.4, 25), (42, 23), (46, 22.6), (49, 25)], -6, (0, -2), MID)
    h.panel([(38, 28.6), (40, 27.6), (44, 27), (47, 26), (50.4, 26.6)], -3, (0, -1.6), DUST)
    h.panel([(29.6, 29), (31, 28), (33, 29.6)], 2, (0, -1.4), GREY)
    h.stone(on(24.4, 22.4), (4, 4, 3), 51, GREY)
    h.stone(on(22, 30), (1.8, 1.8, 1.8), 52, PALE)
    h.stone(on(50, 30.4), (3, 3, 2.6), 53, GREY)
    h.stone((-1, -5, 0), (7, 6, 4.4), 54, MID)
    h.stone((5, -3, 0), (6, 5, 5), 55, GREY)
    for i, (u, v) in enumerate(((29.4, 25), (45, 32), (42, 32.6), (31, 33), (18, 25))):
        h.chip(on(u, v), 1.6, 440 + i, (GREY, MID, BRICK)[i % 3])
    h.bar(on(39, 24, 3), on(38.6, 20, 6), on(39.6, 16.6, 8))
    h.bar(on(48, 29, 1.4), on(50.6, 27.6, 3), on(52.4, 28.6, 2))


def spire(h):
    """224: a sharp spire at the back edge, a second slab and a pale block."""
    h.panel([(6.6, 16.4), (7.6, 14), (9, 11), (10.4, 9.6), (13, 10.6), (14.6, 14), (16, 16.6)], lambda u: 3 - u, (-1.2, 0), GREY, lean=0)
    h.panel([(14, 20), (16, 18), (18.6, 17.6), (20.6, 18.4), (22, 22)], -5, (0, -1.6), MID)
    h.panel([(1.2, 25.4), (3, 24.6), (5.6, 24)], -.6, (0, -1.8), DUST, rim=86, lean=.05)
    h.panel([(5.6, 23.4), (9, 22.6), (13, 23), (16, 24)], -3, (0, -1.6), GREY, lean=.1)
    h.panel([(9, 29), (11, 27.6), (14, 28)], 4, (0, -1.8), PALE)
    h.panel([(14, 31.4), (16, 30.6), (19, 30), (21.6, 31)], 3, (0, -1.6), DUST)
    h.panel([(20, 29.6), (22, 27.4), (24, 28.8), (25.6, 31)], 1, (0, -1.4), GREY)
    h.stone(on(12.6, 35.4), (2.8, 2.8, 2.4), 61, GREY)
    h.stone(on(25.6, 33.6), (3, 3, 2), 62, MID)
    h.stone((-12, 1, 0), (5, 5, 5), 64, GREY)
    h.stone((-7, 7, 0), (5, 5, 3.6), 65, MID)
    for i, (u, v) in enumerate(((7, 34), (17.6, 36), (21.4, 35), (26, 35), (28, 32.4))):
        h.chip(on(u, v), 1.6, 460 + i, (GREY, MID, BRICK)[i % 3])
    h.bar(on(15, 27, 2.4), on(14.6, 23, 5), on(16, 19.6, 7))
    h.bar(on(23, 32, 1.4), on(25, 30, 2.6), on(27, 31, 1.6))


def twin_slabs(h):
    """225: a tall slab at the back edge, a lower shard with its steel showing, a bank of debris."""
    h.panel([(46.6, 15.6), (47.4, 13), (49, 11.6), (51.6, 10.8), (54, 10.6)], lambda u: u - 61, (0, -1.4), GREY, lean=0)
    h.panel([(36, 20), (37.6, 17.6), (40, 14.6), (42, 16.8), (44, 18.6)], -9, (0, -1.6), (27, 86, 87, 87))
    h.panel([(34, 25), (37, 24.4), (41, 24.8), (45, 24)], 1, (0, -2), MID)
    h.panel([(45, 25), (48, 23), (52, 22.6), (56, 23.6)], 2, (-1, -1.6), GREY)
    h.panel([(56, 26), (58.6, 24.6), (61, 26.6), (62.4, 28.6)], -1.4, (-1.8, 0), BRICK, lean=.05)
    h.panel([(39.6, 32), (42, 31), (46, 31.6)], 11, (0, -2), MID)
    h.panel([(46, 32), (49, 30.4), (53, 31), (55, 32)], 6, (0, -1.8), DUST)
    h.panel([(32.6, 31), (34, 29.4), (37, 30)], 4, (0, -1.4), GREY)
    h.stone(on(28, 31), (3, 3, 2.4), 71, BRICK)
    h.stone(on(57.4, 32.4), (3, 3, 2.6), 72, PALE)
    h.stone((2, -8, 0), (7, 6, 5), 77, GREY)
    h.stone((6, 0, 0), (7, 6, 4.4), 78, MID)
    for i, (u, v) in enumerate(((31, 32), (36, 35), (52, 37), (60, 32), (26.6, 30.4))):
        h.chip(on(u, v), 1.6, 480 + i, (GREY, MID, BRICK)[i % 3])
    h.bar(on(36, 29, 2), on(37.4, 25.6, 4), on(36.6, 21.6, 7))
    h.bar(on(57, 31, 1.6), on(58.6, 28, 3.4), on(60.6, 27, 3.6))


HEAPS = {219: brick_ramp, 220: toppled_tower, 221: slab_field, 222: lone_post,
         223: broken_wall, 224: spire, 225: twin_slabs}
heaps = []
for tile, build in HEAPS.items():
    heap = Heap(tile)
    build(heap)
    heaps.append(heap.part())
    print(heaps[-1].name, len(heaps[-1].faces), "quads")
export("city-heaps.glb", heaps)
