"""Shapes and skins shared by the alien plants and organs of the maps.

Points are given in map units: x and y count 24 to a tile from the corner of
the object's first tile, and heights count 20 to a floor with the floor's top
at 2. Radii and thicknesses are true lengths. Every vertex is held inside the
object's own tiles, because the viewer cuts the maps along their edges."""

from pod_parts import *

TALL = 1.633
USES = ["alien_growth_parts.py", "creature_parts.py", "flesh_parts.py", "pod_parts.py"]


def prop(covers, inferred, **more):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers.split(), "inferred": inferred, **more}


def clamp(v, a, b):
    return max(a, min(b, v))


def smooth_rows(rows, k):
    """Add k - 1 rows between each two, on a smooth line through them."""
    rows = [tuple(r) + (0.0,) * (4 - len(r)) for r in rows]
    keyed = [(i, *r) for i, r in enumerate(rows)]
    return [curve(keyed, i / k) for i in range((len(rows) - 1) * k + 1)]


def radius_at(rows, z):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            return lerp(a[1], b[1], (z - a[0]) / max(1e-9, b[0] - a[0]))
    return rows[0][1] if z < rows[0][0] else rows[-1][1]


def spot(u, v):
    """The ground point that the map's camera shows at pixel u, v of a tile."""
    return (u - 24) / 2 + v - 40, (24 - u) / 2 + v - 40


def lumpy(a, i):
    """A wrinkled outline, so that no trunk looks turned on a lathe."""
    return 1 + 0.05 * sin(3 * a + i * 1.7) + 0.035 * sin(5 * a - i * 2.3)


class Growth(Mesh):
    def __init__(self, name, size=(1, 1, 1)):
        super().__init__(name)
        self.size = size

    def at(self, p):
        w, d, _ = self.size
        return Vector((p[0] - 12 * w, 12 * d - p[1], (p[2] - 2) * TALL))

    def v(self, p, weight=None, mask=None):
        i = super().v(p, weight, mask)
        q, (w, d, h) = self.verts[i], self.size
        e = 0.004
        self.verts[i] = Vector((clamp(q.x, -12 * w + e, 12 * w - e), clamp(q.y, -12 * d + e, 12 * d - e), clamp(q.z, -2 * TALL, (20 * h - 2.01) * TALL)))
        return i

    def skin(self, rings, mat, ends=(True, True), smooth=True):
        """Join rings of map points that run clockwise on the map, seen from
        above, when the rings climb. mat may depend on the band and the side."""
        pick = mat if callable(mat) else lambda b, j: mat
        ids = [[self.v(self.at(p)) for p in ring] for ring in rings]
        n = len(ids[0])
        for b, (lo, hi) in enumerate(zip(ids, ids[1:])):
            for j in range(n):
                k = (j + 1) % n
                self.f((lo[j], lo[k], hi[k], hi[j]), pick(b, j), smooth)
        if ends[0]:
            self.cap(ids[0], pick(0, -1), flip=True)
        if ends[1]:
            self.cap(ids[-1], pick(len(ids) - 2, -1))

    def growth(self, rows, sides, mat, at=(12, 12), lobes=lambda a, i: 1, ends=(True, True), phase=0.0, smooth=1):
        """An upright growth from rows of (height, radius, x, y), foot first."""
        if smooth > 1:
            rows = smooth_rows(rows, smooth)
        rings = []
        for i, (z, r, *off) in enumerate(rows):
            x, y = off if off else (0, 0)
            ring = []
            for j in range(sides):
                a = phase - j * TAU / sides
                q = max(0.0, r) * lobes(a, i / smooth)
                ring.append((at[0] + x + q * cos(a), at[1] + y + q * sin(a), z))
            rings.append(ring)
        self.skin(rings, mat, ends)

    def orb(self, at, r, mat, sides=12, rings=8, high=None):
        self.ball(self.at(at), (r, r, high or r), mat, sides, rings)

    def limb(self, path, sides, mat, fine=1, flat=1.0, ends=(True, True)):
        """A round limb through (x, y, height, radius)."""
        rows = [curve([(i, *p) for i, p in enumerate(path)], k / fine) for k in range((len(path) - 1) * fine + 1)] if fine > 1 else path
        pts = [self.at(p) for p in rows]
        n = len(rows) - 1
        shape = (lambda t, a: math.hypot(cos(a), flat * sin(a))) if flat != 1 else None
        ring = self.tube(pts, lambda t: max(0.01, rows[round(t * n)][3]), mat, sides=sides, caps=False, shape=shape)
        if ends[0]:
            self.cap(ring[0], mat)
        if ends[1]:
            self.cap(ring[-1], mat, flip=True)

    def rib(self, points, outs, wide, high, mat, sink=0.15):
        """A raised cord along map points that lie on a surface. outs gives the
        way out of the surface at each point, in map directions."""
        pts = [self.at(p) for p in points]
        rows = []
        for i, p in enumerate(pts):
            along = pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]
            out = Vector((outs[i][0], -outs[i][1], outs[i][2]))
            side = along.cross(out)
            side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
            w, h = (v[i] if isinstance(v, (list, tuple)) else v for v in (wide, high))
            rows.append([self.v(p + side * s * w + out * o) for s, o in ((1, -sink), (0, h), (-1, -sink))])
        self.grid(rows, mat, flip=True)

    def blade(self, root, tip, wide, mat, lift=0.3, back=None):
        """A folded leaf from root to tip that shows on both sides."""
        a, b = self.at(root), self.at(tip)
        along = b - a
        side = along.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        up = side.cross(along).normalized()
        mid = a.lerp(b, 0.42) + up * lift
        l, r = mid - side * wide - up * lift * 0.8, mid + side * wide - up * lift * 0.8
        for corners in ((a, r, mid), (r, b, mid), (a, mid, l), (mid, b, l)):
            self.f([self.v(p) for p in corners], mat, False)
            self.f([self.v(p) for p in corners[::-1]], back or mat, False)

    def roots(self, rows, count, top, mat, tip=None, at=(12, 12), seed=3, wide=1.0, most=15.0, fork=False, least=0.84):
        """Roots that run down a flared foot and out over the floor. rows is
        the outline of the trunk."""
        rnd = random.Random(seed)
        foot = radius_at(rows, 2)
        for i in range(count):
            a = (i + (rnd.random() - 0.5) * 0.5) * TAU / count
            bend = (rnd.random() - 0.5) * 0.35
            edge = 11.8 / max(abs(cos(a + bend)), abs(sin(a + bend)))
            far, high = min(edge, most) * lerp(least, 0.97, rnd.random()), top * lerp(0.75, 1.1, rnd.random())

            def place(t, turn=0.0):
                z = lerp(high, 2.15, (t / 0.62) ** 0.8) if t < 0.62 else 2.1
                r = radius_at(rows, z) if t < 0.62 else lerp(foot, far, (t - 0.62) / 0.38)
                b, lie = a + bend * t * t + turn, 0.75 if t < 0.62 else 0.0
                return (at[0] + r * cos(b), at[1] + r * sin(b), z), (cos(b) * lie, sin(b) * lie, math.sqrt(1 - lie * lie))

            def line(ts, w, h, m, turn=lambda t: 0.0):
                got = [place(t, turn(t)) for t in ts]
                self.rib([p for p, _ in got], [o for _, o in got], [v * wide for v in w], h, m)
            line((0, 0.25, 0.5, 0.66, 0.84), (0.3, 0.7, 0.95, 1.0, 0.7), (0.3, 0.6, 1.0, 1.1, 0.85), mat)
            line((0.84, 0.93, 1), (0.7, 0.5, 0.04), (0.85, 0.55, 0.02), tip or mat)
            if fork:
                s = -1 if rnd.random() < 0.5 else 1
                line((0.72, 0.84, 0.95), (0.6, 0.45, 0.03), (0.8, 0.5, 0.02), tip or mat, lambda t: s * (t - 0.72) * 0.95)


# ------------------------------------------------------------------- skins


def tint(h, k):
    """Darken below 1; mix towards white above it."""
    c = [(h >> s) & 255 for s in (16, 8, 0)]
    c = [round(v * k) if k <= 1 else round(v + (255 - v) * (k - 1)) for v in c]
    return c[0] << 16 | c[1] << 8 | c[2]


def hide(name, color, rough=0.45, dark=None, light=None, size=0.45, vein=None, net_size=0.35, net_wide=0.09, net_high=0.8, spots=None, grain=2.2, folds=None, shade=None, depth=0.14, amount=0.6, extra=None):
    """Living skin: soft dark and light blotches, fine beads, and on request a
    net of raised veins, small spots, folds along the height, and a darker
    foot. shade is (height, height, color) in model units: none to full."""
    dark, light = dark if dark is not None else tint(color, 0.62), light if light is not None else tint(color, 1.28)

    def paint(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(size, 0.38, 0.64), dark, amount)
        s.over(s.blot(size * 1.9, 0.50, 0.68), light, amount * 0.8)
        if spots:
            hexa, scale, much = spots
            s.over(s.ramp(s.beads(scale), 0.62, 0.86), hexa, much)
        if shade:
            s.over(s.ramp(s.z, shade[0], shade[1]), shade[2], 0.75)
        bead = s.beads(grain)
        s.over(s.ramp(bead, 0.55, 0.26), dark, 0.22)
        s.raise_(bead, 0.35)
        if folds:
            count, deep = folds
            f = s.folds(s.z, count, 0.5, 0.2)
            s.over(s.ramp(f, 0.35, 0.05), dark, 0.6)
            s.raise_(f, deep)
        if vein is not None:
            cord = net(s, net_size, net_wide, 0.8 / net_size * 0.35)
            halo = net(s, net_size, net_wide * 2.2, 0.8 / net_size * 0.35)
            s.over(halo, dark, 0.45)
            s.over(cord, vein, 0.92)
            s.raise_(cord, net_high)
        if extra:
            extra(s)
        up = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[2]
        s.over(s.ramp(up, -0.1, -0.9), dark, 0.5)
        return s.done(depth)
    material(name, color, rough, custom=paint, bevel=0)
    return name


def lamp(name, color, power=1.1, rough=0.4):
    material(name, color, rough, glow=power, bevel=0)
    return name


def bulb(name):
    """The yellow-green light of these plants. The paint is dark and dull,
    because a bright room adds its own light and turns pale paint white."""
    return lamp(name, 0x8A9E24, 2.5, 1.0)


def finish(mesh, size=512):
    ob = mesh.object()
    bake([ob], size, occlusion=3.0)
    return ob
