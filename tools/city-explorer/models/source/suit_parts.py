"""Armour shapes shared by the Marsec and Disruptor suits: plates cut to any
outline, closed hoops round a limb, rings and hoses. The skeleton and the
undersuit stay in humanoid_parts.py."""

from mathutils.geometry import delaunay_2d_cdt

from humanoid_parts import *


def facing(keys, back=False):
    """The front (or back) of a torso, addressed by x instead of an angle."""
    skin = torso(keys)

    def fn(x, z, d=0.0):
        a = min(0.985, abs(x) / curve(keys, z)[0]) ** 2.35
        u = math.degrees(math.atan((a / (1 - a)) ** (1 / 2.35)))
        u = 180 - u if back else u
        return skin(math.copysign(u, x), z, d)
    return fn


def _inside(p, poly):
    hit = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            hit = not hit
    return hit


def _distance(p, poly):
    best = math.inf
    for a, b in zip(poly, poly[1:] + poly[:1]):
        d = b - a
        t = min(1, max(0, (p - a).dot(d) / max(1e-9, d.dot(d))))
        best = min(best, (p - a - d * t).length)
    return best


class Armour(Suit):
    def cut(self, fn, outline, mat, thick=0.3, scale=(1, 1), step=0.7, edge=0.09, dome=0.0, under=-0.12, closed=False, smooth=True):
        """Plate with a chamfered border, cut from the surface fn(u, v, d).

        outline is a polygon in (u, v); scale turns u and v into units. dome
        lifts the middle. closed adds a back, for a plate that stands free.
        """
        poly = [Vector((u * scale[0], v * scale[1])) for u, v in outline]
        if sum(a.cross(b) for a, b in zip(poly, poly[1:] + poly[:1])) < 0:
            poly.reverse()
        rim = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            n = max(1, math.ceil((b - a).length / step))
            rim += [a.lerp(b, i / n) for i in range(n)]
        # An inner line parallel to the rim makes the chamfer.
        inner = []
        for a, b, c in zip(rim[-1:] + rim[:-1], rim, rim[1:] + rim[:1]):
            n0, n1 = (Vector((-(q - p).y, (q - p).x)).normalized() for p, q in ((a, b), (b, c)))
            m = (n0 + n1).normalized() if (n0 + n1).length > 1e-3 else n0
            p = b + m * edge / max(0.45, m.dot(n0))
            if _inside(p, rim) and _distance(p, rim) > edge * 0.6:
                inner.append(p)
        lo, hi = (Vector((f(p.x for p in rim), f(p.y for p in rim))) for f in (min, max))
        for j in range(1, math.ceil((hi.y - lo.y) / step)):
            for i in range(1, math.ceil((hi.x - lo.x) / step)):
                p = Vector((lo.x + i * step, lo.y + j * step))
                if _inside(p, rim) and _distance(p, rim) > edge + step * 0.4:
                    inner.append(p)
        n = len(rim)
        flat, _, tris, source, _, _ = delaunay_2d_cdt(rim + inner, [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-5)
        tris = [t for t in tris if _inside(sum((flat[i] for i in t), Vector((0, 0))) / 3, rim)]
        far = max((_distance(p, rim) for p in inner), default=1) or 1
        border = {i for i, s in enumerate(source) if any(k < n for k in s)}
        point = lambda p, d: Vector(fn(p.x / scale[0], p.y / scale[1], d))
        o = sum(rim, Vector((0, 0))) / n
        flip = (point(o + Vector((0.02, 0)), 0) - point(o, 0)).cross(point(o + Vector((0, 0.02)), 0) - point(o, 0)).dot(point(o, 0.1) - point(o, 0)) < 0
        way = -1 if flip else 1
        lift = lambda i: thick * 0.5 if i in border else thick + dome * smoothstep(0, far, _distance(flat[i], rim))
        top = [self.v(point(p, lift(i))) for i, p in enumerate(flat)]
        for t in tris:
            self.f([top[i] for i in t][::way], mat, smooth)
        if closed:
            low = [self.v(point(p, under)) for p in flat]
            for t in tris:
                self.f([low[i] for i in t][::-way], mat, smooth)
        a = [self.v(point(p, under)) for p in rim]
        b = [self.v(point(p, thick * 0.5)) for p in rim]
        self.grid([a, b], mat, wrap=True, flip=flip)

    def hoop(self, outer, inner, mat, us=(0, 360, 24), smooth=True):
        """Closed band. outer and inner are lists of functions of an angle,
        both running from the same end; the band is solid between them."""
        k = us[2]
        around_ = us[1] - us[0] >= 360
        lines = [*outer, *inner[::-1]]
        pts = [[Vector(f(lerp(us[0], us[1], i / (k if around_ else k - 1)))) for i in range(k)] for f in lines]
        # The sign of the enclosed volume tells which way is out.
        volume = 0
        for a, b in zip(pts, pts[1:] + pts[:1]):
            for i in range(k if around_ else k - 1):
                j = (i + 1) % k
                volume += a[i].dot(a[j].cross(b[j])) + a[i].dot(b[j].cross(b[i]))
        rows = [[self.v(p) for p in row] for row in pts]
        self.grid([*rows, rows[0]], mat, wrap=around_, flip=volume < 0, smooth=smooth)
        if not around_:
            for i, f in ((0, volume < 0), (k - 1, volume > 0)):
                self.cap([row[i] for row in rows], mat, flip=not f)

    def band(self, fn, lo, hi, mat, thick=0.25, under=-0.1, us=(0, 360, 24), edge=0.12):
        """Chamfered hoop on a surface. lo and hi may depend on the angle."""
        lo_, hi_ = (f if callable(f) else (lambda u, f=f: f) for f in (lo, hi))
        at = lambda t, d: lambda u: fn(u, lerp(lo_(u), hi_(u), t), d)
        self.hoop([at(0, thick * 0.5), at(edge, thick), at(0.5, thick * 1.08), at(1 - edge, thick), at(1, thick * 0.5)], [at(0, under), at(1, under)], mat, us)

    def ring(self, at, axis, r, tube, mat, sides=16, n=5, squash=1.0):
        """Torus. tube may be a function of the angle, which gives a crescent."""
        q = Vector(axis).to_track_quat("Z", "Y").to_matrix()
        size = tube if callable(tube) else lambda a: tube
        line = lambda k: lambda u: Vector(at) + q @ Vector((
            (r + size(u) * cos(k * TAU / n)) * cos(math.radians(u)), (r + size(u) * cos(k * TAU / n)) * sin(math.radians(u)) * squash, size(u) * sin(k * TAU / n)))
        self.hoop([line(k) for k in range(n)], [], mat, (0, 360, sides))

    def hose(self, points, r, mat, n=10, sides=6, weight=None):
        """Smooth pipe through a few points."""
        keys = [(i / (len(points) - 1), *p) for i, p in enumerate(points)]
        self.tube([curve(keys, k / n) for k in range(n + 1)], r, mat, sides=sides, weight=weight)

    def can(self, at, axis, profile, mat, sides=16, trim=None):
        """Lathe along any direction, starting at a point. trim maps a profile
        index to another material."""
        q = Vector(axis).to_track_quat("Z", "Y").to_matrix().to_4x4()
        old, self.xf = self.xf, self.xf @ Matrix.Translation(at) @ q
        self.lathe([(h, r, (trim or {}).get(i, mat)) for i, (h, r) in enumerate(profile)], mat, axis="z", sides=sides, flow=1)
        self.xf = old
