"""A pen, finishes and small modules shared by the film studio props.

The pen draws in the maps' own units: a tile is 24 x 24, x and y run along the
map, and a floor is 20 high with its surface at 2. The kit's units are the same
across the floor and TALL times larger upwards, and the map's y is Blender's -y.
"""

from contextlib import contextmanager

from kit import *

TALL = 1.633
FLOOR = 2.0


def up(v):
    """A true length as a height on the map."""
    return v / TALL


def circle(r, n, phase=0.0):
    return [(r * cos((i + phase) * TAU / n), r * sin((i + phase) * TAU / n)) for i in range(n)]


def oblong(w, d, r, n=2):
    """A rounded rectangle about the origin, n steps to a corner."""
    out = []
    for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            t = (q + i / n) * pi / 2
            out.append((a * (w - r) + r * cos(t), b * (d - r) + r * sin(t)))
    return out


def middle(points):
    return tuple(sum(p[i] for p in points) / len(points) for i in range(3))


class Pen:
    """Draws one mesh. Faces turn away from a point inside, so no winding is needed."""

    def __init__(self, name, center=(12, 12), floor=FLOOR):
        self.mesh = Mesh(name)
        self.center, self.floor = center, floor
        self.moves, self.weld = [], {}

    # ---- placing
    @contextmanager
    def within(self, move):
        self.moves.append(move)
        yield self
        self.moves.pop()

    def at(self, at, yaw=0.0):
        """Turn about z in degrees, then move."""
        a = math.radians(yaw)
        x, y, z = (*at, 0)[:3]
        return self.within(lambda p: (x + cos(a) * p[0] - sin(a) * p[1], y + sin(a) * p[0] + cos(a) * p[1], z + p[2]))

    def tip(self, at, lean):
        """Lean about the x axis through (y, z), in degrees. Positive lifts the front, +y."""
        a = math.radians(lean)
        y, z = at
        return self.within(lambda p: (p[0], y + p[1] * cos(a) - p[2] * TALL * sin(a), z + (p[1] * sin(a) + p[2] * TALL * cos(a)) / TALL))

    def put(self, p):
        for move in reversed(self.moves):
            p = move(p)
        return Vector((p[0] - self.center[0], self.center[1] - p[1], (p[2] - self.floor) * TALL))

    # ---- drawing
    def part(self):
        """Corners are shared inside a part and apart between two parts."""
        self.weld = {}

    def corner(self, q):
        key = tuple(round(c, 5) for c in q)
        if key not in self.weld:
            self.weld[key] = self.mesh.v(q)
        return self.weld[key]

    def face(self, points, inside, mat):
        q = [self.put(p) for p in points]
        m = sum(q, Vector()) / len(q)
        normal = sum(((a - m).cross(b - m) for a, b in zip(q, q[1:] + q[:1])), Vector())
        if normal.length < 1e-7:
            return
        if normal.dot(m - self.put(inside)) < 0:
            q.reverse()
        self.mesh.f([self.corner(p) for p in q], mat)

    def loft(self, rings, mat, caps=True):
        """Join rings of equal length. mat may be a function of (band, side)."""
        self.part()
        pick = mat if callable(mat) else lambda band, side: mat
        n, last = len(rings[0]), len(rings) - 1
        if caps is True:
            return self.shell(rings, pick)
        for i in range(last):
            inside = middle([*rings[i], *rings[i + 1]])
            for j in range(n):
                k = (j + 1) % n
                self.face([rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], inside, pick(i, j))
        if caps:
            low, high = (caps, caps) if isinstance(caps, bool) else caps
            if low:
                self.face(rings[0], middle(rings[1]), pick(0, -1))
            if high:
                self.face(rings[last], middle(rings[last - 1]), pick(last - 1, -1))

    def shell(self, rings, pick):
        """A closed loft. Its volume says which side is out, so thin twisted ones hold together."""
        n, last = len(rings[0]), len(rings) - 1
        faces = [([rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]], pick(i, j)) for i in range(last) for j in range(n)]
        faces += [(rings[0][::-1], pick(0, -1)), (rings[last], pick(last - 1, -1))]
        faces = [([self.put(p) for p in points], mat) for points, mat in faces]
        heart = faces[0][0][0]
        volume = 0.0
        for q, _ in faces:
            m = sum(q, Vector()) / len(q) - heart
            volume += sum(m.dot((a - heart).cross(b - heart)) for a, b in zip(q, q[1:] + q[:1]))
        for q, mat in faces:
            m = sum(q, Vector()) / len(q)
            if sum(((a - m).cross(b - m) for a, b in zip(q, q[1:] + q[:1])), Vector()).length < 1e-7:
                continue
            self.mesh.f([self.corner(p) for p in (q if volume > 0 else q[::-1])], mat)

    def box(self, lo, hi, mat, bevel=0.0):
        (x, y, z), (X, Y, Z) = lo, hi
        c = min(bevel, (X - x) / 2.2, (Y - y) / 2.2, (Z - z) * TALL / 2.2)
        if c <= 0:
            return self.loft([[(x, y, h), (X, y, h), (X, Y, h), (x, Y, h)] for h in (z, Z)], mat)
        ring = lambda h, e: [(a, b, h) for a, b in ((x + c, y + e), (X - c, y + e), (X - e, y + c), (X - e, Y - c), (X - c, Y - e), (x + c, Y - e), (x + e, Y - c), (x + e, y + c))]
        self.loft([ring(z, c), ring(z + up(c), 0), ring(Z - up(c), 0), ring(Z, c)], mat)

    def soft(self, lo, hi, mat, r=0.5, e=0.12, n=2):
        """A box with round corners in plan and a small bevel above and below."""
        (x, y, z), (X, Y, Z) = lo, hi
        ring = lambda h, i: [((x + X) / 2 + a, (y + Y) / 2 + b, h) for a, b in oblong((X - x) / 2 - i, (Y - y) / 2 - i, max(r - i, 0.03), n)]
        self.loft([ring(z, e), ring(z + up(e), 0), ring(Z - up(e), 0), ring(Z, e)], mat)

    def turn(self, profile, mat, at=(0, 0), sides=16, squash=(1, 1), phase=0.5):
        """Revolve [(radius, height), ...] about z. It may double back to hollow a bowl."""
        self.part()
        pick = mat if callable(mat) else lambda band: mat
        point = lambda r, z, j: (at[0] + r * squash[0] * cos((j + phase) * TAU / sides), at[1] + r * squash[1] * sin((j + phase) * TAU / sides), z)
        for i, ((r, z), (R, Z)) in enumerate(zip(profile, profile[1:])):
            length = math.hypot(R - r, (Z - z) * TALL) or 1
            flat = (r + R) / 2 * cos(pi / sides)
            for j in range(sides):
                inside = point(flat - (Z - z) * TALL / length * 0.02, (z + Z) / 2 + (R - r) / length * 0.02 / TALL, j + 0.5)
                self.face([point(r, z, j), point(r, z, j + 1), point(R, Z, j + 1), point(R, Z, j)], inside, pick(i))

    def spin(self, profile, mat, at=(0, 0, 0), sides=16, squash=(1, 1), phase=0.5):
        """Revolve [(radius, y), ...] about the y axis, for lenses and drums."""
        with self.within(lambda p: (at[0] + p[0], at[1] + p[2] * TALL, at[2] + up(p[1]))):
            self.turn([(r, up(y)) for r, y in profile], mat, sides=sides, squash=squash, phase=phase)

    def rod(self, path, radius, mat, sides=6, caps=True):
        """A bar through a path. One radius, or one for each point."""
        real = [Vector((x, y, z * TALL)) for x, y, z in path]
        rings, side = [], None
        for i, p in enumerate(real):
            way = (real[min(i + 1, len(real) - 1)] - real[max(i - 1, 0)]).normalized()
            if side is None:
                side = way.cross(Vector((1, 0, 0)) if abs(way.z) > 0.9 else Vector((0, 0, 1))).normalized()
            side = (side - way * side.dot(way)).normalized()
            over = way.cross(side)
            r = radius[i] if isinstance(radius, (list, tuple)) else radius
            ring = []
            for j in range(sides):
                a = (j + 0.5) * TAU / sides
                q = p + (side * cos(a) + over * sin(a)) * r
                ring.append((q.x, q.y, q.z / TALL))
            rings.append(ring)
        self.loft(rings, mat, caps)

    def hoop(self, points, radius, mat, sides=4):
        """A closed ring of wire through points."""
        real = [Vector((x, y, z * TALL)) for x, y, z in points]
        n, heart = len(real), sum((Vector((x, y, z * TALL)) for x, y, z in points), Vector()) / len(points)
        rings = []
        for i, p in enumerate(real):
            way = (real[(i + 1) % n] - real[i - 1]).normalized()
            out = p - heart
            out = (out - way * out.dot(way)).normalized()
            over = way.cross(out)
            rings.append([tuple(q) for q in ((p + (out * cos(a) + over * sin(a)) * radius) for a in ((j + 0.5) * TAU / sides for j in range(sides)))])
        self.part()
        rings = [[(x, y, z / TALL) for x, y, z in r] for r in rings]
        for i in range(n):
            a, b = rings[i], rings[(i + 1) % n]
            inside = middle(a + b)
            for j in range(sides):
                k = (j + 1) % sides
                self.face([a[j], a[k], b[k], b[j]], inside, mat)

    def rim(self, loops, mat):
        """Join closed loops into a frame with a hole. The loops go round its section."""
        self.part()
        pick = mat if callable(mat) else lambda band: mat
        n = len(loops[0])
        rounds = loops if loops[0] == loops[-1] else [*loops, loops[0]]
        for j in range(n):
            i = (j + 1) % n
            for b in range(len(rounds) - 1):
                a0, a1, b1, b0 = rounds[b][j], rounds[b][i], rounds[b + 1][i], rounds[b + 1][j]
                # The section is wound the same way at every corner, so its own area says which side is in.
                self._wall([a0, a1, b1, b0], loops, j, i, pick(b))

    def _wall(self, quad, loops, j, i, mat):
        ring = [(Vector(self.put(l[j])) + Vector(self.put(l[i]))) / 2 for l in loops]
        a, b = (self.put(quad[0]) + self.put(quad[1])) / 2, (self.put(quad[2]) + self.put(quad[3])) / 2
        along = self.put(quad[1]) - self.put(quad[0])
        heart = sum(ring, Vector()) / len(ring)
        area = sum(((p - heart).cross(q - heart) for p, q in zip(ring, ring[1:] + ring[:1])), Vector())
        out = (b - a).cross(area)
        q = [self.put(p) for p in quad]
        m = sum(q, Vector()) / 4
        normal = sum(((p - m).cross(r - m) for p, r in zip(q, q[1:] + q[:1])), Vector())
        if normal.length < 1e-7 or along.length < 1e-7:
            return
        if normal.dot(out) < 0:
            q.reverse()
        self.mesh.f([self.corner(p) for p in q], mat)

    def bead(self, at, r, mat, sides=10, rows=6):
        """A ball. Its radii run along x, y and z as true lengths."""
        a, b, c = (r, r, r) if isinstance(r, (int, float)) else r
        x, y, z = at
        rings = []
        for i in range(rows + 1):
            t = pi * (i / rows - 0.5)
            rings.append([(x + a * cos(t) * cos(u), y + b * cos(t) * sin(u), z + up(c * sin(t))) for u in (j * TAU / sides for j in range(sides))])
        self.loft(rings, mat, caps=False)

    def limb(self, knots, count, mat, sides=10):
        """One smooth limb through [x, y, height, radius], closed over the ends like a ball."""
        keys = [(i, *k) for i, k in enumerate(knots)]
        fine = [curve(keys, i * (len(knots) - 1) / 96) for i in range(97)]
        run = [0.0]
        for p, q in zip(fine, fine[1:]):
            run.append(run[-1] + math.hypot(q[0] - p[0], q[1] - p[1], (q[2] - p[2]) * TALL) + abs(q[3] - p[3]) * 1.5)
        path = []
        for n in range(count):
            want = run[-1] * n / (count - 1)
            i = next((i for i in range(1, len(run)) if run[i] >= want - 1e-9), len(run) - 1)
            t = (want - run[i - 1]) / ((run[i] - run[i - 1]) or 1)
            path.append(tuple(lerp(a, b, t) for a, b in zip(fine[i - 1], fine[i])))
        ends = []
        for p, q in ((path[0], path[1]), (path[-1], path[-2])):
            d = Vector((p[0] - q[0], p[1] - q[1], (p[2] - q[2]) * TALL)).normalized()
            ends.append([(p[0] + d.x * p[3] * sin(a), p[1] + d.y * p[3] * sin(a), p[2] + up(d.z * p[3] * sin(a)), p[3] * cos(a)) for a in (0.6, 1.15)])
        path = [*ends[0][::-1], *path, *ends[1]]
        self.rod([p[:3] for p in path], [max(p[3], 0.02) for p in path], mat, sides)

    def slab(self, outline, lo, hi, mat, bevel=0.0):
        """Raise a convex outline between two heights."""
        if not bevel:
            return self.loft([[(*p, h) for p in outline] for h in (lo, hi)], mat)
        c = middle([(*p, 0) for p in outline])
        inward = lambda p: (p[0] + (c[0] - p[0]) * bevel, p[1] + (c[1] - p[1]) * bevel)
        inner = [inward(p) for p in outline]
        self.loft([[(*p, lo) for p in outline], [(*p, hi - up(0.12)) for p in outline], [(*p, hi) for p in inner]], mat)

    def object(self, sharp=38):
        ob = self.mesh.object()
        ob.data.set_sharp_from_angle(angle=math.radians(sharp))
        return ob


# --------------------------------------------------------------- finishes


def xyz(n):
    return n.new("SeparateXYZ", {0: n.pos}).outputs


def facing(n):
    """How far the surface faces x, y and up, each 0 to 1."""
    return [n.math("ABSOLUTE", v) for v in n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs]


def inside(n, v, lo, hi):
    """1 where lo < v < hi."""
    return n.math("MULTIPLY", n.math("GREATER_THAN", v, lo), n.math("LESS_THAN", v, hi))


def grain(dark, axis=0, scale=1.0):
    """Straight, quiet wood grain along one axis."""
    def make(n, c, r):
        stretch = [2.6 * scale] * 3
        stretch[axis] = 0.12 * scale
        h = n.noise(1.0, 3, n.scaled(stretch), 0.55)
        return n.mix(n.math("MULTIPLY", n.ramp(h, 0.42, 0.7), 0.55), c, rgb(dark)), r, (h, 0.015)
    return make


def woven(n, c, r):
    return c, r, (n.noise(9.0, 2), 0.02)


# name: (slot, colour, roughness, metal, options). Wear and dirt stay faint.
FINISH = {
    "steel": ("trim", 0xC7CBC7, 0.30, 1.0, dict(vary=(0xA6A8AC, 0.8, 0.35))),
    "chrome": ("trim", 0xD8DCE0, 0.16, 1.0, {}),
    "white": ("paint", 0xEFEFEF, 0.42, 0.0, {}),
    "brass": ("trim", 0xC9A24C, 0.26, 1.0, {}),
    "iron": ("dark", 0x2A2A2E, 0.45, 0.6, {}),
    "rubber": ("grip", 0x1E1C1C, 0.75, 0.0, {}),
    "black": ("dark", 0x161416, 0.38, 0.1, {}),
    "leather": ("grip", 0x241E1E, 0.55, 0.0, dict(custom=lambda n, c, r: (c, r, (n.noise(6.0, 3), 0.02)))),
}


class Stuff:
    """Materials of one model, created when first named and called <model>.<name>.<slot>."""

    def __init__(self, model):
        self.model, self.made = model, {}

    def __getattr__(self, name):
        slot, color, rough, metal, more = FINISH[name]
        return self.new(name, slot, color, rough, metal, **more)

    def new(self, name, slot, color, rough=0.45, metal=0.0, **more):
        if name not in self.made:
            self.made[name] = f"{self.model}.{name}.{slot}"
            material(self.made[name], color, rough, metal, **{"bevel": 0.06, **more})
        return self.made[name]

    def glow(self, name, color, strength):
        return self.new(name, "glow", color, 0.4, glow=strength)


def stand(pen, metal, tyre, reach, hub, top, turn=0, sides=7):
    """A steel pole on four splayed legs with castors, for the lamps and the wind machine."""
    for i in range(4):
        with pen.at((0, 0), turn + i * 90):
            pen.rod([(0, 0, hub), (reach * 0.55, 0, hub - 0.45), (reach, 0, 1.2)], [0.7, 0.6, 0.45], metal, 4)
            pen.rod([(reach, -0.45, 0.62), (reach, 0.45, 0.62)], 1.0, tyre, 6)
    pen.turn([(0, hub - 0.62), (1, hub - 0.6), (1.1, hub + 0.4), (0.5, hub + 0.72)], metal, sides=sides)
    pen.rod([(0, 0, hub), (0, 0, top)], 0.6, metal, sides)


def finish(pen, size=512, occlusion=2.5, sharp=38):
    bake([pen.object(sharp)], size, occlusion)


def prop(build, *covers, inferred=()):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [f"50F{c}" for c in covers], "inferred": list(inferred)}
