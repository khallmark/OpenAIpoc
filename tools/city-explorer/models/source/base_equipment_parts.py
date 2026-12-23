"""Shared parts of the X-COM base equipment that stands on the Ground maps.

Shapes are drawn in map tiles, the way the sprites are measured: x and y run
from the corner of the footprint, 24 to a tile, and z has 20 units to a floor.
The canvas turns that into Blender axes, with true heights and the middle of
the footprint at the origin. Radii and widths are always true lengths."""

from contextlib import contextmanager

from kit import *

TALL = 32.66 / 20  # one map height unit, in the length of the other two


def circle(n, r, at=(0, 0), z=0, turn=0.0):
    return [(at[0] + r * cos(turn + i * TAU / n), at[1] + r * sin(turn + i * TAU / n), z) for i in range(n)]


def unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1
    return [c / n for c in v]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def mean(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


class Canvas(Mesh):
    """A mesh drawn in map units. Every face turns away from a point inside, so
    nothing depends on the order of its corners. Points of one part are shared,
    and edges sharper than `crease` degrees stay hard."""

    def __init__(self, name, tiles=(1, 1), crease=34):
        super().__init__(name)
        self.middle = (12 * tiles[0], 12 * tiles[1])
        self.crease = crease
        self.moves = []
        self.part = {}
        self.held = False

    # Places and turns

    def world(self, p):
        for move in reversed(self.moves):
            p = move(p)
        return Vector((p[0] - self.middle[0], self.middle[1] - p[1], p[2] * TALL))

    @contextmanager
    def within(self, move):
        self.moves.append(move)
        yield
        self.moves.pop()

    def at(self, x, y, z=0, yaw=0):
        """Move the origin there and turn it, in degrees from x to y."""
        c, s = cos(math.radians(yaw)), sin(math.radians(yaw))
        return self.within(lambda p: (x + c * p[0] - s * p[1], y + s * p[0] + c * p[1], z + p[2]))

    def aim(self, a, b):
        """A frame of true lengths whose third axis runs from a to b. The
        second axis points up when the third is level."""
        w = unit([(b[i] - a[i]) * (TALL if i == 2 else 1) for i in range(3)])
        s = unit(cross(w, (0, 1, 0) if abs(w[2]) > 0.95 else (0, 0, 1)))
        u = cross(s, w)
        return self.within(lambda p: tuple(a[i] + (p[0] * s[i] + p[1] * u[i] + p[2] * w[i]) / (TALL if i == 2 else 1) for i in range(3)))

    # Faces

    @contextmanager
    def joined(self):
        """Faces drawn inside belong to one part and share their corners."""
        outer, self.held = self.held, True
        if not outer:
            self.part = {}
        yield
        self.held = outer

    def corner(self, p):
        key = tuple(round(c, 4) for c in p)
        if key not in self.part:
            self.part[key] = self.v(p)
        return self.part[key]

    def face(self, points, inside, ink):
        if not self.held:
            self.part = {}
        p = [self.world(q) for q in points]
        mid = sum(p, Vector()) / len(p)
        n = Vector()
        for a, b in zip(p, p[1:] + p[:1]):
            n += (a - mid).cross(b - mid)
        if n.length < 1e-6:
            return
        ids = [self.corner(q) for q in p]
        self.f(ids if n.dot(mid - self.world(inside)) > 0 else ids[::-1], ink)

    def loft(self, rings, ink, caps=(True, True), closed=True):
        """Join convex rings with equal numbers of points. The ink may depend
        on the band and the side; a cap has side -1."""
        pick = ink if callable(ink) else lambda band, side: ink
        n = len(rings[0])
        with self.joined():
            for i, (a, b) in enumerate(zip(rings, rings[1:])):
                inside = mean([*a, *b])
                for j in range(n if closed else n - 1):
                    k = (j + 1) % n
                    self.face([a[j], a[k], b[k], b[j]], inside, pick(i, j))
            for wanted, end, near, band in ((caps[0], rings[0], rings[1], 0), (caps[1], rings[-1], rings[-2], len(rings) - 2)):
                if wanted:
                    self.face(end, mean(near), pick(band, -1))

    def slab(self, lo, hi, ink, cut=0.0, ends=(True, True)):
        """A box, with its upright edges cut off by `cut`."""
        (x, y, z), (X, Y, Z), c = lo, hi, cut
        ring = lambda h: [(x + c, y, h), (X - c, y, h), (X, y + c, h), (X, Y - c, h), (X - c, Y, h), (x + c, Y, h), (x, Y - c, h), (x, y + c, h)] if c else [(x, y, h), (X, y, h), (X, Y, h), (x, Y, h)]
        self.loft([ring(z), ring(Z)], ink, ends)

    def block(self, lo, hi, ink, edge=0.4, cut=None):
        """A box whose top edges are also cut off."""
        (x, y, z), (X, Y, Z), e = lo, hi, edge
        c = edge if cut is None else cut
        ring = lambda h, i: [(x + c + i, y + i, h), (X - c - i, y + i, h), (X - i, y + c + i, h), (X - i, Y - c - i, h), (X - c - i, Y - i, h), (x + c + i, Y - i, h), (x + i, Y - c - i, h), (x + i, y + c + i, h)]
        self.loft([ring(z, 0), ring(Z - e / TALL, 0), ring(Z, e)], ink)

    def quad(self, x, X, z, Z, y, ink, out=1):
        """An upright panel across the y axis, seen from its `out` side."""
        self.face([(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], ((x + X) / 2, y - out, (z + Z) / 2), ink)

    # Round parts. Profiles are [(radius, height), ...] and may double back:
    # each band faces the side that its direction of travel puts outside.

    def turn(self, profile, ink, sides=12, sweep=(0, TAU), true=False, joined=True):
        pick = ink if callable(ink) else lambda band, side: ink
        a0, a1 = sweep
        tall = 1 if true else TALL
        point = lambda r, z, a: (r * cos(a), r * sin(a), z)
        with self.joined():
            for i, ((r, z), (R, Z)) in enumerate(zip(profile, profile[1:])):
                long = math.hypot(R - r, (Z - z) * tall)
                if long < 1e-6:
                    continue
                for j in range(sides):
                    a, b = lerp(a0, a1, j / sides), lerp(a0, a1, (j + 1) / sides)
                    flat = (r + R) / 2 * cos((b - a) / 2)
                    inside = point(flat - (Z - z) * tall / long * 0.1, (z + Z) / 2 + (R - r) / long * 0.1 / tall, (a + b) / 2)
                    self.face([point(r, z, a), point(r, z, b), point(R, Z, b), point(R, Z, a)], inside, pick(i, j))

    def upright(self, at, profile, ink, sides=12, turn=0.0, sweep=None):
        with self.at(*at):
            self.turn(profile, ink, sides, sweep or (turn, turn + TAU))

    def turned(self, a, b, profile, ink, sides=12, turn=0.0):
        """A profile of (radius, distance from a) along the line to b."""
        with self.aim(a, b):
            self.turn(profile, ink, sides, (turn, turn + TAU), true=True)

    def rod(self, a, b, r, ink, sides=6, caps=(True, True)):
        long = math.sqrt(sum(((b[i] - a[i]) * (TALL if i == 2 else 1)) ** 2 for i in range(3)))
        with self.aim(a, b):
            self.loft([circle(sides, r, z=0), circle(sides, r, z=long)], ink, caps)

    def hose(self, path, radius, ink, sides=8, caps=(True, True)):
        """A round bar through a path of points."""
        real = [Vector((p[0], p[1], p[2] * TALL)) for p in path]
        rings, side = [], None
        for i, p in enumerate(real):
            way = (real[min(i + 1, len(real) - 1)] - real[max(i - 1, 0)]).normalized()
            if side is None:
                side = way.cross(Vector((1, 0, 0)) if abs(way.z) > 0.9 else Vector((0, 0, 1)))
            side = (side - way * side.dot(way)).normalized()
            up = way.cross(side)
            r = radius[i] if isinstance(radius, (list, tuple)) else radius
            ring = [p + (side * cos(j * TAU / sides) + up * sin(j * TAU / sides)) * r for j in range(sides)]
            rings.append([(q.x, q.y, q.z / TALL) for q in ring])
        self.loft(rings, ink, caps)

    def object(self, armature=None):
        ob = super().object(armature)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        limit = math.radians(self.crease)
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(pi) < limit
        bm.to_mesh(ob.data)
        bm.free()
        return ob


# --------------------------------------------------------------- materials


def tint(h, by):
    """Lighter (by > 0) or darker, still as a hex."""
    goal = 255 if by > 0 else 0
    return sum(round(lerp((h >> s) & 255, goal, abs(by))) << s for s in (16, 8, 0))


def brushed(n, c, r):
    """Broad, soft differences in the polish of bare metal."""
    k = n.noise(0.45, 2)
    return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", k, 0.5), 0.24)), None


# rough, metal, how much the edges brighten, how much corners darken
FINISH = {
    "paint": (0.50, 0.10, 0.45, 0.45),
    "satin": (0.36, 0.20, 0.45, 0.45),
    "steel": (0.40, 0.55, 0.55, 0.50),
    "chrome": (0.20, 0.80, 0.30, 0.35),
    "rubber": (0.72, 0.00, 0.20, 0.40),
    "lens": (0.12, 0.10, 0.00, 0.20),
}


def coats(model, look, bevel=0.16):
    """look: {ink: (slot, hex, finish)}, or a number for how strongly it glows.
    Surfaces stay clean: one even color, brighter edges, darker corners."""
    for ink, (slot, color, finish) in look.items():
        name = f"{model}.{ink}.{slot}"
        if slot == "glow":
            material(name, color, glow=finish)
            continue
        rough, metal, edge, corner = FINISH[finish]
        material(name, color, rough, metal, custom=brushed if metal > 0.3 else None,
                 vary=None if metal > 0.3 else (tint(color, 0.10), 0.22, 0.5),
                 wear=(tint(color, 0.45), edge) if edge else None, grime=(tint(color, -0.72), corner), grime_size=1.6, bevel=bevel)


def prop(covers, draw, look, tiles=(1, 1), size=512, guesses=(), crease=34, bevel=0.16):
    """One model: draw(canvas) with the inks of `look`. Returns what MODELS holds."""
    def make(model):
        def build():
            coats(model, look, bevel)
            k = Canvas(model, tiles, crease)
            inks = {ink: f"{model}.{ink}.{slot}" for ink, (slot, *_) in look.items()}
            plain = k.f
            k.f = lambda ids, ink, smooth=True: plain(ids, inks[ink], smooth)
            draw(k)
            bake([k.object()], size, occlusion=2.6)
        return build
    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [f"37F{n}" for n in covers],
                  **({"inferred": list(guesses)} if guesses else {})}


def library(**models):
    """MODELS from prop(...) by name, with underscores for dashes."""
    return {(name := key.replace("_", "-")): (make(name), extras) for key, (make, extras) in models.items()}
