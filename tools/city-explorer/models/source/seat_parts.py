"""Shapes and materials shared by the sofas, armchairs and benches of the maps.

A seat is drawn in map measures: x along its length, y towards its front and z
up, with 24 units to a tile and 20 to a floor. Seat turns them into Blender's
axes. The colours are the game palette's, read from the sprites by eye.
"""

from contextlib import contextmanager

from kit import *

TALL = 32.66 / 20
SIDES = (-1, 1)


# ----------------------------------------------------------------- outlines


def rounded(lo, hi, r, steps=1):
    """A (y, z) rectangle with cut corners. r is a true length."""
    (y, z), (Y, Z), out = lo, hi, []
    for a, b, q, up in ((Y - r, z, -1, 1), (Y - r, Z, 0, -1), (y + r, Z, 1, -1), (y + r, z, 2, 1)):
        for i in range(steps + 1):
            t = (q + i / steps) * pi / 2
            out.append((a + r * cos(t), b + (up * r + r * sin(t)) / TALL))
    return out


def leaned(outline, rake, start=0.0):
    return [(y + (z - start) * rake, z) for y, z in outline]


def inset(outline, by):
    """The same convex outline, every edge moved inwards by a true length."""
    p = [Vector((y, z * TALL)) for y, z in outline]
    turn = sum(p[i - 1].cross(p[i]) for i in range(len(p)))
    lines = []
    for i, a in enumerate(p):
        d = (p[(i + 1) % len(p)] - a).normalized()
        lines.append((a + Vector((-d.y, d.x)) * by * (1 if turn > 0 else -1), d))
    out = []
    for i, (a, d) in enumerate(lines):
        b, e = lines[i - 1]
        q = a + d * ((b - a).cross(e) / d.cross(e))
        out.append((q.x, q.y / TALL))
    return out


def bend(path, steps=3):
    """Round the corners of a path. A corner's fourth number is where its arc starts."""
    real = [(Vector((p[0], p[1], p[2] * TALL)), *p[3:]) for p in path]
    out = [real[0][0]]
    for a, b, c in zip(real, real[1:], real[2:]):
        ends = [b[0] + (p[0] - b[0]).normalized() * min(b[1], (p[0] - b[0]).length / 2) for p in (a, c)]
        for j in range(steps + 1):
            t = j / steps
            out.append((1 - t) ** 2 * ends[0] + 2 * t * (1 - t) * b[0] + t * t * ends[1])
    out.append(real[-1][0])
    return [(p.x, p.y, p.z / TALL) for p in out]


def mean(points):
    return tuple(sum(p[i] for p in points) / len(points) for i in range(3))


# -------------------------------------------------------------------- shapes


class Seat(Mesh):
    """A mesh drawn in map measures. Each face is told a point behind it, so
    that it always faces out. Faces that lie on the floor are left out."""

    def __init__(self, size=512):
        super().__init__("seat")
        self.size, self.moves, self.known = size, [], {}

    @contextmanager
    def within(self, move):
        self.moves.append(move)
        yield
        self.moves.pop()

    def put(self, p):
        for move in reversed(self.moves):
            p = move(p)
        return Vector((p[0], -p[1], p[2] * TALL))

    def corner(self, p, mat):
        key = (mat, *(round(c, 4) for c in p))
        if key not in self.known:
            self.known[key] = self.v(p)
        return self.known[key]

    def face(self, points, inside, mat):
        p = [self.put(q) for q in points]
        p = [q for i, q in enumerate(p) if (q - p[i - 1]).length > 1e-4]
        if len(p) < 3 or max(q.z for q in p) < 0.02:
            return
        middle = sum(p, Vector()) / len(p)
        normal = sum(((q - middle).cross(p[(i + 1) % len(p)] - middle) for i, q in enumerate(p)), Vector())
        if normal.length < 1e-6:
            return
        ids = [self.corner(q, mat) for q in p]
        self.f(ids if inside is None or normal.dot(middle - self.put(inside)) > 0 else ids[::-1], mat)

    def loft(self, rings, mat, caps=(True, True), wrap=True):
        """Join rings of points. All sides turn the same way, as the larger part
        of them needs to, so a sharp bend cannot turn one inside out."""
        quads, vote = [], 0
        for a, b in zip(rings, rings[1:]):
            inside = self.put(mean([*a, *b]))
            for j in range(len(a) if wrap else len(a) - 1):
                k = (j + 1) % len(a)
                quads.append([a[j], a[k], b[k], b[j]])
                p = [self.put(q) for q in quads[-1]]
                vote += (p[2] - p[0]).cross(p[3] - p[1]).dot(sum(p, Vector()) / 4 - inside)
        for q in quads:
            self.face(q if vote > 0 else q[::-1], None, mat)
        for want, end, near in ((caps[0], rings[0], rings[1]), (caps[1], rings[-1], rings[-2])):
            if want:
                self.face(end, mean(near), mat)

    def push(self, outline, x, X, mat, caps=(True, True), axis="x"):
        """Push an outline of the other two axes along x, y or z."""
        at = {"x": lambda a, b, v: (v, a, b), "y": lambda a, b, v: (a, v, b), "z": lambda a, b, v: (a, b, v)}[axis]
        turn = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, [*outline[1:], outline[0]]))
        for a, b in zip(outline, [*outline[1:], outline[0]]):
            # Just inside this side, so that the outline may have notches.
            d = Vector((a[1] - b[1], b[0] - a[0])).normalized() * math.copysign(0.05, turn)
            inside = at((a[0] + b[0]) / 2 + d.x, (a[1] + b[1]) / 2 + d.y, (x + X) / 2)
            self.face([at(*a, x), at(*b, x), at(*b, X), at(*a, X)], inside, mat)
        for want, v, other in ((caps[0], x, X), (caps[1], X, x)):
            if want:
                self.face([at(*p, v) for p in outline], at(*outline[0], other), mat)

    def slab(self, outline, x, X, mat, ease=0.6, caps=(True, True)):
        """A cushion: its ends are eased, unless another section carries on there."""
        small, rings = inset(outline, ease), []
        rings += [(x, small), (x + ease, outline)] if caps[0] else [(x, outline)]
        rings += [(X - ease, outline), (X, small)] if caps[1] else [(X, outline)]
        self.loft([[(v, *p) for p in o] for v, o in rings], mat, caps)

    def block(self, lo, hi, mat, ease=0.0):
        (x, y, z), (X, Y, Z) = lo, hi
        ring = lambda h, e: [(x + e, y + e, h), (X - e, y + e, h), (X - e, Y - e, h), (x + e, Y - e, h)]
        rings = [ring(z, 0), ring(Z, 0)]
        if ease:
            rings = [ring(z, 0), ring(Z - ease / TALL, 0), ring(Z, ease)]
        self.loft(rings, mat)

    def rod(self, path, r, mat, sides=5, caps=(True, True), phase=0.0):
        """A round bar. Bars that start along x begin with the same corners, so
        the bars of neighbouring sections meet."""
        real = [Vector((x, y, z * TALL)) for x, y, z in path]
        side, rings = Vector((0, 1, 0)), []
        for i, p in enumerate(real):
            way = (real[min(i + 1, len(real) - 1)] - real[max(i - 1, 0)]).normalized()
            if not i and abs(way.y) > 0.9:
                side = Vector((1, 0, 0))
            side = (side - way * side.dot(way)).normalized()
            up, s = way.cross(side), r[i] if isinstance(r, (list, tuple)) else r
            ring = [p + (side * cos(a) + up * sin(a)) * s for a in ((j + phase) * TAU / sides for j in range(sides))]
            rings.append([(q.x, q.y, q.z / TALL) for q in ring])
        self.loft(rings, mat, caps)

    def roll(self, path, r, mat, sides=6):
        """A stuffed roll with rounded ends."""
        def end(a, b, by):
            a, b = (Vector((p[0], p[1], p[2] * TALL)) for p in (a, b))
            q = a + (a - b).normalized() * by * r
            return (q.x, q.y, q.z / TALL)
        self.rod([end(path[0], path[1], 0.55), *path, end(path[-1], path[-2], 0.55)], [r * 0.6, *[r] * len(path), r * 0.6], mat, sides, phase=0.5)

    def quilt(self, profile, core, marks, mat, ease=0.6, sink=1.0, caps=(True, True), corner=None):
        """A row of cushions as one skin. profile is the open (y, z) line of the
        sides that show, core a point inside it, marks the x of each seam and
        corner the hidden corner that closes the ends."""
        corner = corner or (profile[-1][0], profile[0][1])
        low = [*(lerp(p[0], core[0], sink * 0.2) for p in profile[:-1]), profile[-1][0]]
        small = [(y, lerp(p[1], core[1], sink * 0.2)) for y, p in zip(low, profile)]
        rings = [(marks[0], small if caps[0] else profile)]
        for i, (x, X) in enumerate(zip(marks, marks[1:])):
            rings += [(x + ease, profile)] if i or caps[0] else []
            rings += [(X - ease, profile), (X, small)] if i < len(marks) - 2 or caps[1] else [(X, profile)]
        rings = [[(x, *p) for p in o] for x, o in rings]
        for a, b in zip(rings, rings[1:]):
            for j in range(len(profile) - 1):
                self.face([a[j], a[j + 1], b[j + 1], b[j]], ((a[j][0] + b[j][0]) / 2, *core), mat)
        for want, end, x in ((caps[0], rings[0], marks[-1]), (caps[1], rings[-1], marks[0])):
            if want:
                self.face([*end, (end[0][0], *corner)], (x, *core), mat)

    def finish(self, soft=80, hard=35):
        """Cloth, leather and rods are shaded round; the rest keeps its edges."""
        ob = self.object()
        me = ob.data
        limit = [math.radians({"suit": soft, "trim": 100}.get(m.name.split(".")[-1], hard)) for m in me.materials]
        bm = bmesh.new()
        bm.from_mesh(me)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > limit[e.link_faces[0].material_index]:
                e.smooth = False
        bm.to_mesh(me)
        bm.free()
        bake([ob], self.size)


# ----------------------------------------------------------------- materials


def named(name, *args, **more):
    return material(name, *args, **more).name


def shade(color, by):
    return sum(min(255, round(((color >> s) & 255) * by)) << s for s in (16, 8, 0))


# A section must not vary: its shade would jump where the next one begins.
def cloth(name, color, custom=None, section=False):
    return named(f"{name}.suit", color, 0.88, vary=None if section else (shade(color, 0.94), 0.35, 0.3), bevel=0.3, custom=custom)


def leather(name, color, custom=None, section=False):
    return named(f"{name}.suit", color, 0.42, vary=None if section else (shade(color, 0.94), 0.3, 0.3), bevel=0.35, custom=custom)


def grained(axis):
    """Quiet wood grain along one Blender axis."""
    def make(n, c, r):
        stretch = {"x": (0.12, 1.5, 1.5), "y": (1.5, 0.12, 1.5), "z": (1.5, 1.5, 0.12)}[axis]
        k = n.ramp(n.noise(1.3, 4, n.scaled(stretch), 0.6), 0.36, 0.66)
        return n.mix(n.math("MULTIPLY", k, 0.55), c, n.mix(1.0, c, (0.5, 0.46, 0.42), "MULTIPLY")), r, (k, 0.02)
    return make


def wood(name, color, axis="x"):
    return named(f"{name}.paint", color, 0.5, bevel=0.16, custom=grained(axis))


def metal(name, color, rough=0.28, shine=1.0):
    return named(f"{name}.trim", color, rough, shine, bevel=0)


def flat(name, color, slot="dark", rough=0.8, bevel=0.1):
    return named(f"{name}.{slot}", color, rough, bevel=bevel)


def spot(n):
    """Position in map measures: x, y towards the front, and height."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    return x, n.math("MULTIPLY", y, -1.0), n.math("DIVIDE", z, TALL)


def groove(n, v, width):
    """1 in the middle of a line where v passes a whole number, 0 beyond width."""
    d = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("ADD", v, 0.5)), 0.5))
    return n.math("SUBTRACT", 1.0, n.ramp(d, width * 0.35, width))


def entry(build, *covers, guessed=()):
    return build, {
        "kind": "prop", "space": "ground", "status": "pilot", "covers": list(covers),
        "inferred": ["underside", *guessed],
    }
