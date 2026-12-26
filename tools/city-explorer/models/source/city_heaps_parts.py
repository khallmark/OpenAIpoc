"""Rubble heaps where a City building fell: broken slabs, brick, bent bars and loose
stones on a low mound. The voxels decide what is hit, and they do not follow the
sprites of 220 and 222 to 225, so those heaps show the sprite's pieces moved inside
the voxels. The sides away from the classic camera are inferred."""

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


def rand(*seed):
    x = math.sin(sum((i + 1) * 12.9898 * s for i, s in enumerate(seed)) + 4.1) * 43758.5453
    return x - math.floor(x)


def on(u, v, z=0):
    """The point at height z that the classic camera sees at the texel (u, v)."""
    s, d = 2 * (v - 32 + z), u - 32
    return V(((s + d) / 2, (s - d) / 2, z))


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
        front, crown, dark, rear = inks
        for i in range(n):
            j = i + 1
            a, b, c, d = at(i, feet[i]), at(j, feet[j]), at(j, ends[j]), at(i, ends[i])
            A, B, C, D = (p + back for p in (a, b, c, d))
            # A stain runs unevenly across the front.
            e, f = (p.lerp(q, .3 + .5 * rand(wide, base.x, k)) for p, q, k in ((a, d, i), (b, c, j)))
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
    h.slab(on(53, 35.6), on(51.5, 27.6, 4.4), 7, 1.6, (.9, 1.05, .95, .7), GREY, turn=-6)
    h.stone((6, 11.4, 0), (7, 5, 3.2), 11, BRIGHT, 20)
    h.stone((.6, 13, 0), (3.4, 3, 1.8), 12, BRICK)
    h.stone((-3.4, 8.6, 0), (3.6, 3, 2.6), 13, DUST)
    h.stone((13, 3.6, 0), (4.4, 4, 2.8), 14, PALE)
    h.stone((13.6, 11.6, 0), (3, 3, 2), 15, MID)
    h.stone((-5, -5, 0), (6, 5, 3.6), 16, GREY)
    h.stone((1, -9, 0), (5, 4.6, 3.4), 17, MID)
    h.stone((-6.6, 1.6, 0), (3.6, 4, 2.6), 18, BRICK)
    h.bar(on(48, 33, 2), on(51, 27, 5.4), on(55.5, 27.4, 6), on(58, 29.6, 4))
    h.bar((-3.4, 1, 2), (-4.4, 0, 5), (-6.6, .4, 5.8))


def toppled_tower(h):
    """220: one tall slab still standing, brick and slabs against its foot."""
    h.stone((0, 8, 0), (31, 13, 2), 21, GREY, 0)
    h.slab((.4, 11.6, 0), (0, 9.8, 12.6), 7.4, 2.2, (.8, .92, 1.02, .97, .84), GREY, taper=.8, turn=24)
    h.slab((-9.6, 11.6, 0), (-10.2, 8, 7), 8, 1.6, (.5, .8, 1.02, .72, .9), MID, turn=20)
    h.slab((9.8, 9.4, 0), (8.6, 5, 6.8), 7, 1.8, (.95, 1.03, .7, .5), BRIGHT, turn=16)
    h.slab((-5.4, 5, 0), (-4.6, 2.8, 7.4), 6, 1.4, (.6, 1, .85), GREY, turn=30)
    h.stone((5.6, 12.6, 0), (5, 4.6, 5), 22, PALE)
    h.stone((12.4, 13, 0), (4.4, 4.4, 3.6), 23, GREY)
    h.stone((1.6, 14, 0), (4.6, 3, 2.8), 24, BRIGHT, 10)
    h.stone((-4.4, 13.4, 0), (4, 3.6, 3.4), 25, BRICK)
    h.stone((-13.6, 11.6, 0), (3.4, 4, 2.6), 26, DUST)
    h.stone((13.2, 5, 0), (4, 5, 4.6), 27, MID)
    h.stone((3, 3.4, 0), (7, 5, 5), 28, GREY)
    h.stone((-12, 3.2, 0), (5, 4.6, 4), 29, BRICK)
    for i, (x, y) in enumerate(((-14.6, 7.6), (14.4, 9), (-7, 15), (7, 15), (14.4, 1.6), (-14.6, 14.8))):
        h.chip((x, y, 0), 1.8 + .3 * (i % 3), 400 + i, (BRICK, GREY, PALE, MID)[i % 4])
    h.bar((4.6, 9, 3), (6, 8, 6.6), (8.6, 9, 7.6), (11, 11.6, 6.6))
    h.bar((-7, 9, 3), (-6, 10, 6.4), (-4.6, 12.4, 7.4))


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
    h.stone((6.6, -8.6, 0), (5, 5, 3.4), 35, BRICK)
    h.stone((-9, -4, 0), (4.4, 5, 3), 36, MID)
    h.bar(on(34, 38, 2), on(36, 33, 4.6), on(40, 33.6, 5.4), on(43, 36, 3.6))
    h.bar(on(20, 31, 3), on(22, 25.4, 6), on(24.6, 25.4, 6.6))


def lone_post(h):
    """222: a thin post in a clump of brick, with grey blocks at both ends."""
    h.stone((6, 1, 0), (19, 9, 1.6), 41, (123, 87, 87, 87), 0)
    h.slab((.3, .8, 0), (-.1, .2, 7), 2.4, 1.3, (.94, 1.02), GREY, taper=.7, turn=32)
    h.slab((8.6, 5, 0), (6.6, .6, 4), 6.6, 1.6, (.8, 1, .9, 1.02, .7), BRIGHT, rim=DARK, turn=26)
    h.stone((13, 1.4, 0), (5.4, 6, 4.2), 42, PALE, 8)
    h.stone((-1.6, 3.8, 0), (4, 3.4, 3.2), 43, GREY, 30)
    h.stone((3.2, 3.8, 0), (3.6, 3.4, 2.8), 44, BRICK, 15)
    h.stone((4.6, -2, 0), (5, 3.4, 3.4), 45, BRIGHT, 10)
    h.stone((9.6, -2, 0), (4, 3.4, 3), 46, GREY, 80)
    h.stone((-1.6, -1.6, 0), (4, 4, 3.8), 47, BRICK, 50)
    h.stone((12, 5, 0), (2.6, 2, 1.8), 48, BRICK, 20)
    for i, (x, y) in enumerate(((-3, 1), (14.8, 5), (10, 5.2), (14.6, -3), (7, -3), (0, 5.2))):
        h.chip((x, y, 0), 1.6 + .3 * (i % 3), 420 + i, (BRICK, GREY, MID, PALE)[i % 4])
    h.bar((3.4, 5.6, .8), (6, 5.7, 1.6), (9.6, 5.5, .9), wide=.7)
    h.bar((2.4, 1, 3), (3.6, .4, 5), (4.6, 1.6, 4), wide=.6)


def broken_wall(h):
    """223: a broad piece of wall with a pale block at its right."""
    h.mound([11, 8.6, 10.6, 8, 11, 9.4, 7.6, 10.4, 8, 9.6, 7.4, 10], 2.8, 5)
    h.slab((.8, 1.8, 0), (-.6, -.2, 6.7), 8, 2, (.7, .9, 1.02, .98, .8), GREY, taper=.7, turn=20)
    h.slab((7, -3.4, 0), (5.6, -4.4, 5.2), 5, 2, (.8, 1, .88), PALE, turn=26)
    h.slab((-4.6, 8.4, 0), (-6, 5.4, 4.6), 3.8, 1.3, (.6, 1.02, .8), BRIGHT, rim=86, turn=-12)
    h.slab((6, 5.4, 0), (5, 3.6, 4.4), 4.6, 1.4, (1, .8, .5), MID, turn=16)
    h.stone((.6, 8.8, 0), (4, 3.6, 2.6), 51, GREY)
    h.stone((9, 2.6, 0), (3.4, 3.6, 2.8), 52, DUST)
    h.stone((-8.4, 1.6, 0), (4.4, 4, 3.4), 53, GREY)
    h.stone((-5, -6.4, 0), (6, 5, 4.4), 54, MID)
    h.stone((2.4, -8.6, 0), (4.6, 3.6, 3.2), 55, GREY)
    h.bar((2.4, 5, 2), (3.4, 5.4, 4.4), (5.6, 4.6, 5.2), (8, 3.8, 4.4))
    h.bar((-3, 4, 2.4), (-4, 4.4, 4.8), (-6, 3, 5.2))


def spire(h):
    """224: a sharp spire, a second slab at its right and a pale block at its left."""
    h.mound([9, 11, 8.4, 10.6, 8, 11, 9.4, 7.6, 10, 8, 9.6, 7.6], 2, 6)
    h.slab((-.2, 1.2, 0), (-.4, .4, 8.8), 6, 1.8, (.5, .8, 1.02, .66), GREY, taper=.45, turn=24)
    h.slab((4.6, -1.4, 0), (4, -3, 5.6), 4.6, 1.6, (.7, 1.02, .86, .5), MID, turn=22)
    h.slab((-4.2, 8, 0), (-5, 5.2, 3.2), 5, 1.8, (.8, 1, .9), (84, 120, 85, 85), rim=86, turn=10)
    h.stone((3.4, 6.8, 0), (5, 4, 3), 61, PALE)
    h.stone((8.4, 2, 0), (3.6, 3.6, 2.6), 62, GREY)
    h.stone((7.4, -5, 0), (4, 4, 2.8), 63, DUST)
    h.stone((-1.6, -5, 0), (5.6, 4.6, 5), 64, GREY)
    h.stone((-7.6, -2, 0), (4, 5, 2.8), 65, MID)
    h.stone((.4, 9.8, 0), (2.6, 2.4, 1.6), 66, BRICK)
    h.bar((1.6, 2.6, 2.6), (2.4, 3.4, 5), (4, 3.4, 5.6), (5.6, 4, 4.6))
    h.bar((-3.4, 1, 2.4), (-4.6, .8, 5), (-6, 1.6, 5.4))


def twin_slabs(h):
    """225: a tall slab and a lower shard with its steel showing, wide debris around."""
    h.mound([14, 11, 14.6, 10.6, 13, 10, 13.6, 9.6, 12, 9.4, 13, 10.6], 2.8, 7)
    h.slab((2, .2, 0), (1, -.8, 7.8), 5.6, 1.8, (.8, .94, 1.02, .9), GREY, taper=.8, turn=22)
    h.slab((-3, 4.8, 0), (-3.4, 3.4, 5.8), 5, 1.6, (.5, 1.02, .8, .62), (27, 86, 87, 87), turn=20)
    h.slab((4.4, 7.8, 0), (3.4, 5.2, 4.4), 6, 1.8, (.6, .95, 1.03, .7), MID, turn=14)
    h.slab((8.8, -1.4, 0), (7.4, -2.6, 4.4), 4.6, 1.6, (1, .8, .55), GREY, turn=18)
    h.stone((9, 4.4, 0), (4, 4, 3.4), 71, PALE)
    h.stone((10.4, -6, 0), (3.6, 3.4, 2.4), 72, BRICK)
    h.stone((13, -2.4, 0), (2.4, 2.4, 1.6), 73, BRIGHT)
    h.stone((-7.6, 8, 0), (3.4, 3, 2.2), 74, BRICK)
    h.stone((-2, 12.4, 0), (3, 2.6, 1.8), 75, DUST)
    h.stone((7, 11, 0), (3.4, 3, 2), 76, GREY)
    h.stone((-6.6, -4.4, 0), (6.4, 6, 4.6), 77, GREY)
    h.stone((2, -9, 0), (6, 4.4, 3.6), 78, MID)
    h.stone((-11.6, 1, 0), (3.4, 4, 2), 79, GREY)
    h.bar((-5, 5, 2.6), (-6, 4.6, 4.6), (-8, 5.4, 3.8), (-9.4, 7, 2))
    h.bar((6, 3, 3), (6.6, 2, 5.4), (7.4, 1.6, 4.2))


HEAPS = {219: brick_ramp, 220: toppled_tower, 221: slab_field, 222: lone_post,
         223: broken_wall, 224: spire, 225: twin_slabs}
heaps = []
for tile, build in HEAPS.items():
    heap = Heap(tile)
    build(heap)
    heaps.append(heap.part())
    print(heaps[-1].name, len(heaps[-1].faces), "quads")
export("city-heaps.glb", heaps)
