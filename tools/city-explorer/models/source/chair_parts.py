"""Shapes and finishes shared by the chairs, the stools and the port cart.

Measurements are in Ground map units, as read from the sprites: x to the right,
y ahead and z up, where one step of z is as long as 1.633 steps of x. Pen turns
them into Blender axes with true heights. The counts stay low because a map
draws up to a hundred of these at once; baked normals round the edges."""

from kit import *

TALL = 1.633
SIZE = 512


def tone(color, k):
    """The same colour, darker (k < 1) or lighter."""
    return sum(min(255, round((color >> s & 255) * k)) << s for s in (16, 8, 0))


# finish: (roughness, metal, noise size, noise amount, edge wear)
FINISH = {
    "wood": (0.55, 0.0, 0.9, 0.45, 0.35),
    "paint": (0.38, 0.0, 0.5, 0.25, 0.25),
    "plastic": (0.32, 0.0, 0.4, 0.2, 0.2),
    "leather": (0.42, 0.0, 0.6, 0.3, 0.2),
    "fabric": (0.85, 0.0, 0.6, 0.25, 0.0),
    "foam": (0.95, 0.0, 1.6, 0.4, 0.0),
    "chrome": (0.2, 1.0, 0.4, 0.2, 0.0),
    "gilt": (0.28, 1.0, 0.5, 0.25, 0.0),
    "steel": (0.35, 0.8, 0.5, 0.25, 0.2),
}


def finish(name, kind, color, **more):
    rough, metal, size, amount, wear = FINISH[kind]
    material(name, color, rough, metal, **{
        "vary": (tone(color, 0.8), size, amount), "grime": (tone(color, 0.35), 0.45), "grime_size": 0.9, "bevel": 0.14,
        **({"wear": (tone(color, 1.25), wear)} if wear else {}), **more})
    return name


def oval(n, a, b, power=1.0):
    """Points of a superellipse: power 1 is round, small powers are nearly square."""
    out = []
    for i in range(n):
        t = (i + 0.5) * TAU / n
        out.append(tuple(r * math.copysign(abs(v) ** power, v) for r, v in ((a, cos(t)), (b, sin(t)))))
    return out


class Pen:
    """Draws into one mesh in map units. An ink is a key of the model's look."""

    def __init__(self, mesh, inks):
        self.m, self.inks = mesh, inks

    def p(self, q):
        return Vector((q[0], -q[1], q[2] * TALL))

    def skin(self, rings, ink, smooth=True, caps=(True, True)):
        """Join rings of points. A ring of equal points becomes one tip.
        ink and smooth may be functions of (band, side)."""
        return self._skin([[self.p(q) for q in r] for r in rings], ink, smooth, caps)

    def _skin(self, rings, ink, smooth, caps):
        m, n = self.m, len(rings[0])
        pick = ink if callable(ink) else lambda band, side: ink
        soft = smooth if callable(smooth) else lambda band, side: smooth
        middle = sum((q for r in rings for q in r), Vector()) / (n * len(rings))
        size = lambda *t: (t[0] - middle).dot((t[1] - middle).cross(t[2] - middle))
        volume = 0
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                volume += size(a[i], a[j], b[j]) + size(a[i], b[j], b[i])
        for i in range(1, n - 1):
            volume += size(rings[0][0], rings[0][i + 1], rings[0][i]) + size(rings[-1][0], rings[-1][i], rings[-1][i + 1])
        turn = volume < 0
        rows, tips = [], []
        for r in rings:
            tips.append(all((q - r[0]).length < 1e-6 for q in r))
            rows.append([m.v(r[0])] * n if tips[-1] else [m.v(q) for q in r])
        for band, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(n):
                j = (i + 1) % n
                q = (a[i], a[j], b[j], b[i])
                m.f(q[::-1] if turn else q, self.inks[pick(band, i)], soft(band, i))
        for row, band, end, tip in ((rows[0], 0, True, tips[0]), (rows[-1], len(rows) - 2, False, tips[-1])):
            if caps[0 if end else 1] and not tip:
                m.cap(row, self.inks[pick(band, -1)], flip=end != turn)

    def stick(self, path, wide, deep, ink, caps=(True, True)):
        """A squared bar. wide runs level across it and deep the other way; an
        upright bar is wide along x. Leave out ends that other parts hide."""
        pts = [self.p(q) for q in path]
        way = (pts[-1] - pts[0]).normalized()
        side = (Vector((0, 1, 0)) if abs(way.z) > 0.8 else Vector((0, 0, 1))).cross(way).normalized()
        up = way.cross(side)
        self._skin([[q + side * (a * wide / 2) + up * (b * deep / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for q in pts], ink, False, caps)

    def tube(self, path, radius, ink, sides=4, caps=(True, True)):
        """A round bar. radius is one number or one for each point."""
        pts, side, rings = [self.p(q) for q in path], None, []
        for i, q in enumerate(pts):
            back = (q - pts[i - 1]).normalized() if i else None
            on = (pts[i + 1] - q).normalized() if i + 1 < len(pts) else None
            way = ((back or on) + (on or back)).normalized()
            if side is None:
                side = way.cross(Vector((1, 0, 0) if abs(way.z) > 0.9 else (0, 0, 1)))
            side = (side - way * side.dot(way)).normalized()
            up, r = way.cross(side), radius[i] if isinstance(radius, (list, tuple)) else radius
            # A mitred bend keeps the bar equally thick on both sides of it.
            bend = min(1.4, 1 / max(0.3, way.dot(back))) if back and on else 1
            out = (on - back) if back and on else Vector()
            out = out.normalized() if out.length > 1e-4 else Vector()
            ring = []
            for j in range(sides):
                a = (j + 0.5) * TAU / sides
                v = (side * cos(a) + up * sin(a)) * r
                ring.append(q + v + out * (v.dot(out) * (bend - 1)))
            rings.append(ring)
        self._skin(rings, ink, True, caps)

    def turned(self, profile, ink, sides, at=(0, 0), caps=(True, True)):
        """Revolve [(radius, z), ...]. ink may be a function of (band, side)."""
        self.skin([[(at[0] + r * cos(a), at[1] + r * sin(a), z) for a in [(i + 0.5) * TAU / sides for i in range(sides)]]
                   for r, z in profile], ink, caps=caps)

    def pad(self, rim, rings, ink, at=(0, 0)):
        """A cushion: the rim at each [size, z], flat on the last or closed by a tip at size 0."""
        self.skin([[(at[0] + x * s, at[1] + y * s, z) for x, y in rim] for s, z in rings], ink)

    def sheet(self, points, ahead, ink):
        """One flat face that can only be seen from the side `ahead` points to."""
        pts = [self.p(q) for q in points]
        normal = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
        ids = [self.m.v(q) for q in pts]
        self.m.f(ids if normal.dot(self.p(ahead)) > 0 else ids[::-1], self.inks[ink], False)


def model(name, draw, look, covers, inferred, scale=1.0):
    """A finished entry for MODELS. look: {ink: (slot, finish, colour, options)}."""
    def build():
        mesh = Mesh(name)
        mesh.xf = Matrix.Scale(scale, 4)
        inks = {}
        for ink, (slot, kind, color, *more) in look.items():
            inks[ink] = finish(f"{name}.{ink}.{slot}", kind, color, **(more[0] if more else {}))
        draw(Pen(mesh, inks))
        bake([mesh.object()], SIZE, occlusion=2.0)
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers.split(), "inferred": inferred}


SIDES = (-1, 1)


def corners(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]
