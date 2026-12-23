"""Drawing kit, finishes and small objects shared by the tables of the maps.

Shapes are drawn in the plan of a map: x and y in units of 24 to a tile, z in
steps of 20 to a floor, and the middle of the object at 0, 0. Plan turns that
into Blender's axes. A face is given a point inside the body and turns away
from it, so an outline may run either way.
"""

from contextlib import contextmanager

from kit import *

TALL = 32.66 / 20
# A hair under half a tile, so that a turned piece stays inside its own.
E = 11.999


def _sub(a, b):
    return [x - y for x, y in zip(a, b)]


def _mean(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


def _pick(ink):
    return ink if callable(ink) else lambda *_: ink


class Plan:
    def __init__(self, name):
        self.mesh = Mesh(name)
        self.place = lambda p: p
        self.weld = None

    # -------------------------------------------------------- transforms

    @contextmanager
    def within(self, transform):
        outer = self.place
        self.place = lambda p: outer(transform(p))
        yield self
        self.place = outer

    def at(self, spot, yaw=0, scale=(1, 1, 1)):
        """Scale, turn about z in degrees, then move."""
        x, y, z = (*spot, 0)[:3]
        a, b, c = scale if isinstance(scale, tuple) else (scale,) * 3
        co, si = cos(math.radians(yaw)), sin(math.radians(yaw))
        return self.within(lambda p: (x + co * p[0] * a - si * p[1] * b, y + si * p[0] * a + co * p[1] * b, z + p[2] * c))

    def lean(self, degrees, spot=(0, 0, 0)):
        """Tip about the y axis, so that +x goes down, then move."""
        co, si = cos(math.radians(degrees)), sin(math.radians(degrees))
        x, y, z = spot
        return self.within(lambda p: (x + p[0] * co + p[2] * TALL * si, y + p[1], z + p[2] * co - p[0] * si / TALL))

    # ------------------------------------------------------------- faces

    @contextmanager
    def part(self):
        """Faces drawn inside share their corners, so that they shade as one."""
        outer = self.weld
        if outer is None:
            self.weld = {}
        yield
        self.weld = outer

    def real(self, p):
        x, y, z = self.place(p)
        return Vector((x, -y, z * TALL))

    def face(self, points, inside, ink):
        ps = [self.real(p) for p in points]
        mid = sum(ps, Vector()) / len(ps)
        normal = Vector()
        for a, b in zip(ps, ps[1:] + ps[:1]):
            normal += (a - mid).cross(b - mid)
        if normal.length < 1e-7:
            return
        if normal.dot(mid - self.real(inside)) < 0:
            ps.reverse()
        with self.part():
            ids = []
            for p in ps:
                key = tuple(round(c, 4) for c in p)
                if key not in self.weld:
                    self.weld[key] = self.mesh.v(p)
                ids.append(self.weld[key])
            self.mesh.f(ids, ink)

    def loft(self, rings, ink, caps=True):
        """Join rings with the same number of points. ink(band, side) may choose."""
        pick, n = _pick(ink), len(rings[0])
        with self.part():
            for i, (a, b) in enumerate(zip(rings, rings[1:])):
                inside = _mean([*a, *b])
                for j in range(n):
                    k = (j + 1) % n
                    self.face([a[j], a[k], b[k], b[j]], inside, pick(i, j))
            if caps:
                self.face(rings[0], _mean(rings[1]), pick(0, -1))
                self.face(rings[-1], _mean(rings[-2]), pick(len(rings) - 2, -1))

    def block(self, lo, hi, ink, taper=0):
        """A plain box; taper narrows its foot."""
        (x, y, z), (X, Y, Z) = lo, hi
        ring = lambda h, t: [(x + t, y + t, h), (X - t, y + t, h), (X - t, Y - t, h), (x + t, Y - t, h)]
        self.loft([ring(z, taper), ring(Z, 0)], ink)

    def lathe(self, profile, ink, at=(0, 0), sides=16, squash=(1, 1), phase=0.5):
        """Turn a [(radius, height)] profile. It may double back to hollow a
        bowl: each band faces the side that its direction of travel puts outside."""
        pick = _pick(ink)
        x, y, base = (*at, 0)[:3]

        def point(r, z, j):
            a = (j + phase) * TAU / sides
            return (x + r * squash[0] * cos(a), y + r * squash[1] * sin(a), base + z)

        with self.part():
            for i, ((r, z), (R, Z)) in enumerate(zip(profile, profile[1:])):
                length = math.hypot(R - r, (Z - z) * TALL) or 1
                flat = (r + R) / 2 * cos(pi / sides)
                for j in range(sides):
                    inside = point(flat - (Z - z) * TALL / length * 0.02, (z + Z) / 2 + (R - r) / length * 0.02 / TALL, j + 0.5)
                    self.face([point(r, z, j), point(r, z, j + 1), point(R, Z, j + 1), point(R, Z, j)], inside, pick(i))

    def tube(self, path, radius, ink, sides=8, caps=True):
        """A round bar through points. Radii may vary; they are true lengths."""
        real = [Vector((x, y, z * TALL)) for x, y, z in path]
        side, rings = None, []
        for i, p in enumerate(real):
            way = (real[min(i + 1, len(real) - 1)] - real[max(i - 1, 0)]).normalized()
            if side is None:
                side = way.cross(Vector((1, 0, 0) if abs(way.z) > 0.9 else (0, 0, 1))).normalized()
            else:
                side = (side - way * side.dot(way)).normalized()
            up, r = way.cross(side), radius[i] if isinstance(radius, (list, tuple)) else radius
            ring = [p + (side * cos(j * TAU / sides) + up * sin(j * TAU / sides)) * r for j in range(sides)]
            rings.append([(q.x, q.y, q.z / TALL) for q in ring])
        self.loft(rings, ink, caps)

    def ring(self, radius, wire, ink, sides=24, seg=5):
        """A closed hoop that lies flat."""
        turn = [(i * TAU / seg) for i in range(seg + 1)]
        self.lathe([(radius + wire * cos(t), wire * sin(t) / TALL) for t in turn], ink, sides=sides)

    def prism(self, outline, axis, lo, hi, ink):
        """Push a convex outline along an axis; it lists the other two in order."""
        n = "xyz".index(axis)
        ring = lambda v: [(*p[:n], v, *p[n:]) for p in outline]
        self.loft([ring(lo), ring(hi)], ink)

    # ---------------------------------------------------------- moldings

    def molding(self, outline, steps, ink, joints=(), top=None, bottom=None, hollow=False):
        """Run [(inset, height), ...] round an outline, from the bottom up. The
        edges listed in joints stay on the tile border and meet the next piece.
        A hollow frame comes back to its first step and stays open there."""
        pick, n = _pick(ink), len(outline)
        rings = [inset(outline, e, joints) for e, _ in steps]
        with self.part():
            for s, ((e, z), (F, Z)) in enumerate(zip(steps, steps[1:])):
                up, size = (Z - z) * TALL, math.hypot((Z - z) * TALL, F - e)
                for i in range(n):
                    j = (i + 1) % n
                    p, q = outline[i], outline[j]
                    if i in joints and (hollow or up == 0):
                        continue
                    run = math.hypot(q[0] - p[0], q[1] - p[1])
                    band = [(*rings[s][i], z), (*rings[s][j], z), (*rings[s + 1][j], Z), (*rings[s + 1][i], Z)]
                    m, out = _mean(band), (1, 0) if i in joints else (up / size, (F - e) / size)
                    way = ((q[1] - p[1]) / run, -(q[0] - p[0]) / run)
                    self.face(band, (m[0] - way[0] * out[0] * 0.1, m[1] - way[1] * out[0] * 0.1, m[2] - out[1] * 0.1), pick(s))
            for s, lid, way in ((-1, top, 1), (0, bottom, -1)):
                if lid:
                    self.face([(*p, steps[s][1]) for p in rings[s]], (*rings[s][0], steps[s][1] - way), lid)

    def board(self, lo, hi, heights, ink, corner=0, ease=0.25, edge=None):
        """A table top with an eased edge."""
        z, Z = heights
        self.molding(rect(lo, hi, corner), [(ease, z), (0, z + ease / TALL), (0, Z - ease / TALL), (ease, Z)],
                     edge or ink, top=ink, bottom=edge or ink)

    def done(self, size=512, occlusion=3.0, sharp=38, margin=8):
        """Bake everything into one atlas."""
        ob = self.mesh.object()
        ob.data.set_sharp_from_angle(angle=math.radians(sharp))
        bake([ob], size, occlusion=occlusion, margin=margin)


def inset(poly, by, joints=()):
    """Move every edge of a counterclockwise outline inward, except the joints."""
    n, lines = len(poly), []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % n]
        d = (q[0] - p[0], q[1] - p[1])
        s, e = math.hypot(*d), 0 if i in joints else by
        lines.append(((p[0] - d[1] / s * e, p[1] + d[0] / s * e), d))
    out = []
    for i in range(n):
        (a, u), (b, v) = lines[i - 1], lines[i]
        c = u[0] * v[1] - u[1] * v[0]
        if abs(c) < 1e-9:
            out.append(b)
            continue
        t = ((b[0] - a[0]) * v[1] - (b[1] - a[1]) * v[0]) / c
        out.append((a[0] + u[0] * t, a[1] + u[1] * t))
    return out


def rect(lo, hi, c=0):
    (x, y), (X, Y) = lo, hi
    if not c:
        return [(x, y), (X, y), (X, Y), (x, Y)]
    return [(x + c, y), (X - c, y), (X, y + c), (X, Y - c), (X - c, Y), (x + c, Y), (x, Y - c), (x, y + c)]


def corners(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


def oval(half, long, n, square=2):
    """Half an oval in a tile, from the joint at y=-12 round the end and back."""
    p = lambda v: math.copysign(abs(v) ** (2 / square), v)
    return [(half * p(cos(i * pi / n)), -12 + long * p(sin(i * pi / n)) if 0 < i < n else -E) for i in range(n + 1)]


# --------------------------------------------------------------- finishes


def grain(axis, amount, scale=1.0):
    """Soft wood grain along one of Blender's axes."""
    def make(n, c, r):
        v = [0.10 * scale, 1.5 * scale, 1.5 * scale]
        k = "xyz".index(axis)
        v[0], v[k] = v[k], v[0]
        s = n.noise(1.0, 4, n.scaled(tuple(v)), 0.6, 0.35)
        t = n.math("MULTIPLY", n.ramp(s, 0.36, 0.66), amount)
        return n.mix(t, c, n.mix(1.0, c, (0.50, 0.44, 0.38), "MULTIPLY")), n.math("ADD", r, n.math("MULTIPLY", t, 0.15)), (s, 0.03)
    return make


def soft(scale, depth, amount=0.12):
    """The even nap of felt, leather or linen."""
    def make(n, c, r):
        h = n.noise(scale, 2)
        return n.mix(n.math("MULTIPLY", n.ramp(h, 0.35, 0.7), amount), c, n.mix(1.0, c, (0.6, 0.6, 0.6), "MULTIPLY")), r, (h, depth)
    return make


def veined(hexa, amount=0.5):
    def make(n, c, r):
        h = n.noise(0.22, 5, distort=1.6)
        line = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", h, 0.5)), 0.0, 0.035))
        return n.mix(n.math("MULTIPLY", line, amount), c, rgb(hexa)), r, None
    return make


class Finish:
    """Materials of one model. A call returns the name; the same name is made
    once. Pieces that meet a neighbour pass bevel=0, or a groove would show."""

    def __init__(self, model, bevel=0.12):
        self.model, self.bevel = model, bevel

    def new(self, name, color, rough, metal=0.0, **more):
        full = f"{self.model}.{name}"
        if full not in PAINT:
            material(full, color, rough, metal, **{"bevel": self.bevel, "grime_size": 1.5, **more})
        return full

    def wood(self, name, color, axis="x", amount=0.55, rough=0.42, **more):
        return self.new(f"{name}.paint", color, rough, custom=grain(axis, amount), **more)

    def paint(self, name, color, rough=0.36, **more):
        return self.new(f"{name}.paint", color, rough, **more)

    def glaze(self, name, color, **more):
        return self.new(f"{name}.paint", color, 0.16, **more)

    def paper(self, name, color=0xEFEFEA, **more):
        return self.new(f"{name}.paint", color, 0.85, **more)

    def leather(self, name, color, **more):
        return self.new(f"{name}.suit", color, 0.52, custom=soft(5.0, 0.02), **more)

    def felt(self, name, color, **more):
        return self.new(f"{name}.suit", color, 0.92, custom=soft(7.0, 0.015), **more)

    def steel(self, name="steel", color=0x9A9DA2, rough=0.36, metal=0.9, **more):
        return self.new(f"{name}.plate", color, rough, metal, **more)

    def chrome(self, name="chrome", color=0xC8CCD2, rough=0.2, **more):
        return self.new(f"{name}.trim", color, rough, 1.0, **more)

    def brass(self, name="brass", color=0xC9A24C, **more):
        return self.new(f"{name}.trim", color, 0.28, 1.0, **more)

    def dark(self, name="dark", color=0x1C1D20, rough=0.55, **more):
        return self.new(f"{name}.dark", color, rough, **more)

    def pane(self, name, color, **more):
        """Solid shining glass, where the original hides what is behind it."""
        return self.new(f"{name}.visor", color, 0.1, **{"bevel": 0, **more})

    def glass(self, name, color, alpha, **more):
        return self.new(f"{name}.glass", color, 0.08, alpha=alpha, **{"bevel": 0, **more})


# ---------------------------------------------------- things on the tables
# Each stands on z=0 around the origin and faces +y.


def book(k, f, name, color, size=(4.6, 5.4, 0.7)):
    w, d, h = size[0] / 2, size[1] / 2, size[2]
    cover, page = f.leather(name, color), f.paper("page")
    k.block((-w + 0.1, -d + 0.2, 0.1), (w - 0.25, d - 0.2, h - 0.1), page)
    for z in (0, h - 0.12):
        k.block((-w, -d, z), (w, d, z + 0.12), cover)
    k.block((-w - 0.14, -d, 0), (-w + 0.1, d, h), cover)


def folder(k, f, name, color, w=2.6, d=3.4):
    """A flat folder with a sheet showing."""
    cover = f.leather(name, color)
    k.block((-w, -d, 0), (w, d, 0.12), cover)
    k.block((-w + 0.25, -d + 0.2, 0.12), (w - 0.15, d - 0.25, 0.3), f.paper("page"))
    k.block((-w, -d, 0.3), (w, d, 0.42), cover)


def fan(k, f):
    """Desk fan: a square foot, a stalk and a round cage before the motor."""
    pale, dark, steel, chrome = f.paint("fan-foot", 0xD7D7DB), f.dark("fan-motor", 0x3A3C40), f.steel("fan-blade", 0x83868C), f.chrome("fan-cage")
    k.molding(rect((-2.9, -2.7), (2.9, 2.9), 0.6), [(0, 0), (0, 0.45), (0.4, 0.8), (0.9, 1.05)], pale, top=pale)
    k.tube([(0, 0, 1), (0, -0.4, 3.2), (0, -0.7, 4.8)], [0.75, 0.55, 0.5], dark, 7)
    hub = 6.4

    def upright(p):
        # A shape turned about z now faces +y at the height of the hub.
        return (p[0], p[2] * TALL, hub + p[1] / TALL)

    with k.within(upright):
        k.lathe([(0, -2.1), (0.8, -2.0), (1.35, -1.5), (1.5, -0.6), (1.2, -0.25), (0, -0.25)], dark, sides=12)
        for z, r in ((0.78, 4.1), (0.2, 4.5), (-0.38, 4.1)):
            with k.at((0, 0, z)):
                if r > 4.2:
                    # The rim of the cage is a broad pale band.
                    k.lathe([(4.35, -0.5), (4.65, -0.5), (4.75, -0.1), (4.65, 0.35), (4.35, 0.35), (4.35, -0.5)], pale, sides=20)
                else:
                    k.ring(r, 0.13, chrome, 20, 3)
        with k.at((0, 0, 0.98)):
            k.ring(2.3, 0.1, chrome, 14, 3)
        for i in range(8):
            a = (i + 0.5) * TAU / 8
            at = lambda r, z: (r * cos(a), r * sin(a), z)
            k.tube([at(0.8, 1.05), at(2.4, 0.98), at(4.1, 0.75), at(4.5, 0.2), at(4.1, -0.38), at(1.3, -0.5)], 0.1, chrome, 3, caps=False)
        k.lathe([(1.0, 0.9), (1.0, 1.05), (0.7, 1.25), (0, 1.3)], f.paint("fan-badge", 0xC8703A), sides=9)
        k.lathe([(0.65, -0.3), (0.65, 0.9)], dark, sides=7)
        for i in range(4):
            with k.at((0, 0, 0), i * 90):
                flat = [(0.4, -0.45), (1.8, -1.0), (3.4, -0.9), (3.8, 0.2), (3.0, 1.5), (1.4, 1.1), (0.4, 0.4)]
                pitch = lambda x, y, z: (x, y, 0.12 + y * 0.2 + z)
                k.loft([[pitch(x, y, 0) for x, y in flat], [pitch(x, y, 0.07) for x, y in flat]], steel)


def telephone(k, f, body, receiver, dial=0xEFEFEA, tag="phone"):
    """A squat telephone with its handset across the top."""
    shell, hand = f.glaze(f"{tag}-body", body), f.glaze(f"{tag}-handset", receiver)
    k.molding(rect((-2.6, -2.5), (2.6, 3.0), 1.1), [(0, 0), (0, 0.45), (0.35, 0.8), (0.95, 1.5), (1.35, 2.9), (1.65, 3.1)], shell, top=shell)
    # The dial leans back on the front of the body.
    with k.within(lambda p: (p[0], 2.4 - p[1] * 0.35 + p[2] * 0.87, 1.68 + p[1] * 0.55 + p[2] * 0.1)):
        disc, hole = f.glaze(f"{tag}-dial", dial), f.dark(f"{tag}-holes", 0x35363A)
        k.lathe([(1.5, 0), (1.5, 0.28), (1.3, 0.4), (0.5, 0.4)], disc, sides=20)
        k.lathe([(0.5, 0.4), (0.45, 0.5), (0, 0.52)], hand, sides=10)
        for i in range(10):
            a = (i + 1) * TAU / 12
            k.lathe([(0.15, 0.41), (0, 0.42)], hole, (0.92 * cos(a), 0.92 * sin(a)), sides=6)
    for s in (-1, 1):
        k.block((s * 1.15 - 0.3, -0.75, 3), (s * 1.15 + 0.3, 0.95, 3.75), shell)
    k.tube([(-3.3, 0.1, 2.8), (-3.2, 0.1, 3.4), (-2.6, 0.1, 4.0), (-1.7, 0.1, 4.35), (0, 0.1, 4.5), (1.7, 0.1, 4.35), (2.6, 0.1, 4.0), (3.2, 0.1, 3.4), (3.3, 0.1, 2.8)],
           [0.86, 0.86, 0.66, 0.5, 0.46, 0.5, 0.66, 0.86, 0.86], hand, 10)


def picture_frame(k, f, w=2.3, h=5.2, lean=0.42):
    """A framed picture on a strut."""
    wood, picture = f.wood("frame", 0xCFAA5D, "z"), f.new("picture.visor", 0x35362E, 0.2, bevel=0, vary=(0x6A5E46, 0.45, 0.8))
    with k.within(lambda p: (p[0], p[1] - p[2] * lean, p[2])):
        k.block((-w + 0.4, -0.2, 0.3), (w - 0.4, 0.05, h - 0.3), picture)
        for s in (-1, 1):
            a, b = sorted((s * w, s * (w - 0.6)))
            k.block((a, -0.25, 0), (b, 0.25, h), wood)
        for z in (0, h - 0.4):
            k.block((-w + 0.6, -0.25, z), (w - 0.6, 0.25, z + 0.4), wood)
    back = -h * lean * 0.7 - 0.2
    ring = lambda y, z: [(-0.5, y, z), (0.5, y, z), (0.5, y - 0.25, z), (-0.5, y - 0.25, z)]
    k.loft([ring(back - 1.9, 0), ring(back, h * 0.7)], wood)


def coffee_maker(k, f, body, trim):
    """A tower at the back, a head over a steel flask, one foot."""
    shell, edge, dark, steel = f.paint("machine", body, 0.3), f.paint("machine-trim", trim, 0.3), f.dark("machine-dark", 0x1C1D20), f.chrome("flask")
    foot = [(-2.9, -5.5), (2.9, -5.5), (2.9, 3.4), (2.4, 4.8), (1.2, 5.5), (-1.2, 5.5), (-2.4, 4.8), (-2.9, 3.4)]
    k.molding(foot, [(0, 0), (0, 0.9), (0.3, 1.15)], edge, top=edge)
    k.board((-2.6, -5.2), (2.6, -0.9), (1.1, 9.4), shell, ease=0.4)
    # The head slopes down to the front over the flask.
    k.prism([(-5.2, 7.6), (2.8, 7.3), (4.2, 7.6), (4.2, 8.2), (0.6, 9.9), (-4.8, 9.9)], "x", -2.8, 2.8, edge)
    for x, y in ((-1.2, -3.4), (1.2, -3.4), (0, -1.3)):
        k.lathe([(0.62, 9.85), (0.62, 10.1), (0.45, 10.2), (0, 10.2)], dark, (x, y), 10)
    k.lathe([(2.0, 1.15), (2.0, 1.3), (0, 1.32)], dark, (0, 2.4), 16)
    k.lathe([(1.85, 1.32), (2.15, 1.6), (2.15, 5.6), (1.7, 6.4), (1.3, 6.65), (1.3, 7)], steel, (0, 2.4), 20)
    k.lathe([(1.35, 6.8), (1.35, 7.1), (0.4, 7.2), (0, 7.2)], dark, (0, 2.4), 14)
    k.tube([(2.0, 2.6, 5.5), (2.8, 2.8, 5.6), (3.25, 2.95, 5.1), (3.25, 2.95, 3.0), (2.8, 2.8, 2.5), (2.0, 2.6, 2.4)], 0.32, dark, 8)


def kettle(k, f):
    enamel, dark = f.glaze("enamel", 0x4D69A6), f.dark("kettle-handle")
    k.lathe([(0, 0), (3.1, 0), (3.35, 0.25), (3.3, 1), (2.95, 2.6), (2.5, 4.1), (2.05, 5.2), (1.95, 5.6)], enamel, sides=24)
    k.lathe([(2.05, 5.5), (2.05, 5.7), (1.6, 6.1), (0.7, 6.4), (0.35, 6.5)], enamel, sides=20)
    k.lathe([(0.35, 6.45), (0.6, 6.75), (0.5, 7.0), (0, 7.1)], dark, sides=10)
    k.tube([(-2.5, 0, 2.0), (-3.3, 0, 2.7), (-3.9, 0, 3.7), (-4.7, 0, 4.7)], [0.85, 0.7, 0.55, 0.42], enamel, 10)
    k.tube([(1.75, 0, 5.2), (2.35, 0, 6.3), (2.1, 0, 7.5), (1.2, 0, 8.4), (0, 0, 8.7), (-1.2, 0, 8.4), (-2.1, 0, 7.5), (-2.35, 0, 6.3), (-1.75, 0, 5.2)], 0.24, dark, 6)


def pot(k, ink, r, h, at, inner=None):
    """A copper pot, open at the top."""
    k.lathe([(0, 0.02), (r * 0.93, 0.02), (r, 0.25), (r, h - 0.2), (r + 0.18, h - 0.1), (r + 0.18, h), (r - 0.2, h), (r - 0.3, h - 0.2), (r - 0.3, 0.4), (0, 0.4)],
            lambda i: inner if inner and i > 6 else ink, at, 24)


def printer(k, f):
    shell, dark, tray = f.paint("printer", 0xD7D7DB, 0.45), f.dark("printer-slot", 0x33353A), f.paint("printer-tray", 0x6D7274, 0.5)
    k.molding(rect((-5.6, -7.2), (5.6, 5.8), 0.8), [(0.5, 0), (0.2, 0.25), (0, 0.6), (0, 2.1), (0.3, 2.4)], shell, top=shell)
    k.molding(rect((-5.2, -7), (5.2, 3.6), 1), [(0, 3.1), (0, 4.3), (0.5, 5.1), (1.5, 5.5)], shell, top=shell, bottom=shell)
    # A dark slot runs between the halves, with paper lying in the front tray.
    k.block((-4.9, -6.7, 2.3), (4.9, 3.1, 3.2), dark)
    k.block((-3.9, 3.4, 2.38), (3.9, 7.4, 2.6), tray)
    k.block((-3.2, 2.6, 2.62), (3.2, 6.9, 2.8), f.paper("page"))
    with k.within(lambda p: (p[0], -4.6 - p[2] * 1.25 + p[1], 4.9 + p[2] * 0.75)):
        k.block((-3.8, -0.2, 0), (3.8, 0.15, 3.1), f.paint("printer-lid", 0x566052, 0.5))
    for i, ink in enumerate((f.paint("printer-key", 0x4E8A5A), tray, tray)):
        k.block((2.2 + i * 0.9, 4.3, 2.38), (2.8 + i * 0.9, 4.9, 2.62), ink)


def letter_rack(k, f):
    """Letters standing in a rack on a leather blotter, with a desk pen."""
    k.block((-5.2, -4.6, 0), (5.2, 4.6, 0.22), f.leather("blotter", 0xA68A71))
    rack, page, card, dark = f.paint("rack", 0x305D92, 0.45), f.paper("page"), f.paper("card", 0x7E97A8), f.dark("pen", 0x1C1D20, 0.25)
    with k.at((-2.3, 0.6, 0.22), 0, (1.2, 1.3, 1.2)):
        k.block((-2.7, -2.6, 0), (2.7, 2.4, 0.35), rack)
        k.block((-2.7, 2.1, 0.35), (2.7, 2.4, 1.9), rack)
        for i, ink in enumerate((page, rack, page, card, page, rack)):
            with k.within(lambda p: (p[0], p[1] - p[2] * 0.12, p[2])):
                k.block((-2.4, 1.5 - i * 0.72, 0.35), (2.4, 1.75 - i * 0.72, 3.9 + (i % 3) * 0.35), ink)
    k.lathe([(1, 0.2), (0.95, 0.45), (0.8, 0.7), (0.35, 0.85), (0, 0.85)], dark, (3, -1.6), 14)
    k.tube([(3, -1.6, 0.8), (3.5, -1.1, 3.8)], [0.28, 0.16], dark, 8)


def roast(k, f, at, yaw=0, meat=0xB57C2C):
    """A carved roast on an oval dish."""
    flesh = f.new("meat.suit", meat, 0.4, vary=(0x6E4216, 0.9, 0.45))
    with k.at(at, yaw):
        # The meat hides the middle of the dish, which is left open.
        k.lathe([(2.0, 0.02), (3.0, 0.28), (1.8, 0.15)], f.glaze("plate", 0xE4E4E0), sides=12, squash=(1, 0.74))
        rows = [[(2.7 * s * cos(a), 1.95 * s * sin(a), z) for a in (i * TAU / 9 for i in range(9))] for s, z in ((0.74, 0.1), (0.82, 0.65), (0.66, 1.2), (0.3, 1.5))]
        k.loft(rows, flesh, caps=False)
        k.face(rows[-1], (0, 0, 0), flesh)
        leaf = f.new("garnish.suit", 0x8A9A3A, 0.6)
        for x, y in ((-2.1, 0.5), (2.1, -0.5), (0.4, 1.55), (-0.5, -1.5)):
            k.lathe([(0.46, 0.2), (0, 0.8)], leaf, (x, y), 5)


def plate(k, f, x, y, r=1.8):
    k.lathe([(r * 0.6, 0.02), (r, 0.28), (r * 0.6, 0.12), (0, 0.12)], f.glaze("plate", 0xE4E4E0), (x, y), 14)


def goblet(k, ink, x, y, sides=8):
    k.lathe([(0.7, 0.04), (0.14, 0.25), (0.14, 1.1), (0.55, 1.5), (0.62, 2.4), (0.5, 2.4), (0, 1.35)], ink, (x, y), sides)


def entry(build, covers, *inferred):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers.split(),
                   **({"inferred": list(inferred)} if inferred else {})}
