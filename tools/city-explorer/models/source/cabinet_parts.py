"""Shapes and surfaces shared by the shelves, wardrobes and cabinets.

A prop is written the way the Ground maps place it: x runs along its front, d
from its back at 0 toward the viewer, and h counts the 20 steps of a level. The
map draws hundreds of these, so edges are rounded in the baked normals and faces
that nobody can see are left out."""

from types import SimpleNamespace

from kit import *

STEP = 32.66 / 20  # one height step in model units


def ring(n, r, x=0, z=0):
    """Points of an upright disc, as (x, h)."""
    return [(x + r * cos(i * TAU / n), z + r * sin(i * TAU / n) / STEP) for i in range(n)]


class Prop(Mesh):
    def __init__(self, name="body"):
        super().__init__(name)
        self.frames = []

    # Frames move everything drawn inside them.
    def at(self, x, d, turn, draw):
        """Turn about an upright line. A positive angle swings +x toward the front."""
        c, s = cos(math.radians(turn)), sin(math.radians(turn))
        self.within(lambda p: (x + p[0] * c - p[1] * s, d + p[0] * s + p[1] * c, p[2]), draw)

    def within(self, move, draw):
        self.frames.append(move)
        draw()
        self.frames.pop()

    def world(self, p):
        for move in reversed(self.frames):
            p = move(p)
        return Vector((p[0], -p[1], p[2] * STEP))

    def face(self, points, inside, mat, tone=0.0):
        """A flat face that looks away from the point `inside`."""
        p = [self.world(q) for q in points]
        n = sum((a.cross(b) for a, b in zip(p, p[1:] + p[:1])), Vector())
        if n.length < 1e-7:
            return
        middle = sum(p, Vector()) / len(p)
        if n.dot(middle - self.world(inside)) < 0:
            p.reverse()
        self.f([self.v(q, mask=tone) for q in p], mat, smooth=False)

    def board(self, lo, hi, mat, hide="", tone=0.0):
        """A box without the sides in `hide`: l, r, k (back), f, b (bottom), t."""
        (x, y, z), (X, Y, Z) = lo, hi
        middle = ((x + X) / 2, (y + Y) / 2, (z + Z) / 2)
        for side, points in {
            "l": [(x, y, z), (x, Y, z), (x, Y, Z), (x, y, Z)], "r": [(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)],
            "k": [(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], "f": [(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)],
            "b": [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z)], "t": [(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)],
        }.items():
            if side not in hide:
                self.face(points, middle, mat, tone)

    def loft(self, rings, mat, caps=(True, True), smooth=False, tone=0.0):
        """Join rings that have the same number of points."""
        for a, b in zip(rings, rings[1:]):
            both = [*a, *b]
            inside = tuple(sum(p[i] for p in both) / len(both) for i in range(3))
            if smooth:
                continue
            for j in range(len(a)):
                k = (j + 1) % len(a)
                self.face([a[j], a[k], b[k], b[j]], inside, mat, tone)
        if smooth:
            rows = [[self.v(self.world(p), mask=tone) for p in r] for r in rings]
            axis = [sum((self.verts[i] for i in r), Vector()) / len(r) for r in rows]
            for i in range(len(rows) - 1):
                a, b = rows[i], rows[i + 1]
                for j in range(len(a)):
                    q = [a[j], a[(j + 1) % len(a)], b[(j + 1) % len(a)], b[j]]
                    p = [self.verts[v] for v in q]
                    n = (p[2] - p[0]).cross(p[3] - p[1])
                    out = sum(p, Vector()) / 4 - (axis[i] + axis[i + 1]) / 2
                    self.f(q if n.dot(out) > 0 else q[::-1], mat, True)
        for on, end, near in ((caps[0], rings[0], rings[1]), (caps[1], rings[-1], rings[-2])):
            if on:
                self.face(end, tuple(sum(p[i] for p in near) / len(near) for i in range(3)), mat, tone)

    def slice(self, points, lo, hi, mat, axis="d", hide="", tone=0.0):
        """Extrude an outline: (x, h) along d, (d, h) along x, or (x, d) along h.
        `hide` drops the low (l) or high (h) end."""
        put = {"d": lambda a, b, c: (a, c, b), "x": lambda a, b, c: (c, a, b), "h": lambda a, b, c: (a, b, c)}[axis]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        for (a, b), (c, d) in zip(points, points[1:] + points[:1]):
            # The outline may be hollow, so step inward from the edge itself.
            nx, ny = (d - b, a - c) if area > 0 else (b - d, c - a)
            mid = ((a + c) / 2 - nx * 1e-3, (b + d) / 2 - ny * 1e-3)
            self.face([put(a, b, lo), put(c, d, lo), put(c, d, hi), put(a, b, hi)], put(*mid, (lo + hi) / 2), mat, tone)
        for key, end, other in (("l", lo, hi), ("h", hi, lo)):
            if key not in hide:
                cx, cy = points[0]
                self.face([put(a, b, end) for a, b in points], put(cx, cy, other), mat, tone)

    def casing(self, lo, hi, mat, lining, holes=(), hide=""):
        """A closed case whose front has openings, each (x, z, X, Z, depth)."""
        (x, y, z), (X, Y, Z) = lo, hi
        self.board(lo, hi, mat, "f" + hide)
        middle = ((x + X) / 2, (y + Y) / 2, (z + Z) / 2)
        cuts = lambda a, b, i, j: sorted({a, b, *(h[k] for h in holes for k in (i, j))})
        xs, zs = cuts(x, X, 0, 2), cuts(z, Z, 1, 3)
        for c, d in zip(zs, zs[1:]):
            row = None
            for a, b in zip(xs, xs[1:]):
                u, v = (a + b) / 2, (c + d) / 2
                solid = not any(h[0] < u < h[2] and h[1] < v < h[3] for h in holes)
                if solid and row is not None:
                    row[1] = b
                elif solid:
                    row = [a, b]
                if row and (not solid or b == xs[-1]):
                    self.face([(row[0], Y, c), (row[1], Y, c), (row[1], Y, d), (row[0], Y, d)], middle, mat)
                    row = None
        for a, c, b, d, deep in holes:
            e, m = Y - deep, ((a + b) / 2, Y - deep / 2, (c + d) / 2)
            for points, off in (
                ([(a, e, c), (b, e, c), (b, e, d), (a, e, d)], (0, -deep, 0)),
                ([(a, e, c), (a, Y, c), (a, Y, d), (a, e, d)], (a - b, 0, 0)),
                ([(b, e, c), (b, Y, c), (b, Y, d), (b, e, d)], (b - a, 0, 0)),
                ([(a, e, c), (b, e, c), (b, Y, c), (a, Y, c)], (0, 0, c - d)),
                ([(a, e, d), (b, e, d), (b, Y, d), (a, Y, d)], (0, 0, d - c)),
            ):
                self.face(points, tuple(p + 2 * q for p, q in zip(m, off)), lining)

    def front(self, x, z, X, Z, d, mat, rise=0.45, sunk=0.0, rim=1.2, tone=0.0):
        """A door or drawer front lying on a face at depth d. `sunk` gives it a
        lowered panel."""
        inside = ((x + X) / 2, d - 60, (z + Z) / 2)
        rect = lambda i, y: [(x + i, y, z + i / STEP), (X - i, y, z + i / STEP), (X - i, y, Z - i / STEP), (x + i, y, Z - i / STEP)]
        rings = [rect(0, d), rect(0, d + rise)]
        for a, c, e, f in zip(*rings, *[r[1:] + r[:1] for r in rings]):
            self.face([a, e, f, c], ((x + X) / 2, d + rise / 2, (z + Z) / 2), mat, tone)
        if sunk:
            rings += [rect(rim, d + rise), rect(rim + sunk, d + rise - sunk)]
            for i in (1, 2):
                for j in range(4):
                    k = (j + 1) % 4
                    self.face([rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], inside, mat, tone)
        self.face(rings[-1], inside, mat, tone)

    def patch(self, x, z, X, Z, d, mat, tone=0.0):
        """A single rectangle that looks forward."""
        self.face([(x, d, z), (X, d, z), (X, d, Z), (x, d, Z)], ((x + X) / 2, d - 5, (z + Z) / 2), mat, tone)

    def knob(self, x, d, z, r, mat, sides=8):
        self.loft([[(a, y, b) for a, b in ring(sides, q * r, x, z)] for q, y in ((0.6, d), (1, d + 0.55 * r), (0.62, d + 1.05 * r))], mat, (False, True), True)

    def bar(self, points, r, mat, sides=6, caps=True):
        """A round bar through (x, d, h) points."""
        self.tube([self.world(p) for p in points], r, mat, sides, caps=caps)


# ------------------------------------------------------------------ patterns


def wood(dark, along="x", depth=0.035, figure=0.8):
    """Grain that runs along one axis: x, d or h."""
    def paint(n, c, r):
        stretch = {"x": (0.09, 1.1, 1.1), "d": (1.1, 0.09, 1.1), "h": (1.1, 1.1, 0.09)}[along]
        s = n.noise(1.0, 5, n.scaled(stretch), 0.62, 0.5)
        pore = n.noise(1.0, 2, n.scaled([v * 5 for v in stretch]), 0.6)
        if along == "x":
            # The ends would show no grain, so theirs runs from back to front.
            end = n.math("GREATER_THAN", n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["True Normal"]}).outputs[0]), 0.7)
            s = n.math("ADD", n.math("MULTIPLY", s, n.math("SUBTRACT", 1.0, end)), n.math("MULTIPLY", n.noise(1.0, 5, n.scaled((1.1, 0.09, 1.1)), 0.62, 0.5), end))
        tone = n.mix(n.math("MULTIPLY", n.ramp(s, 0.36, 0.66), figure), c, rgb(dark))
        tone = n.mix(n.math("MULTIPLY", n.ramp(pore, 0.52, 0.72), 0.4), tone, rgb(dark))
        return tone, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.25)), (s, depth)
    return paint


def planks(other, dark, width, across="d", along="x", start=0.0):
    """Boards laid side by side, in two woods, with a dark gap between them."""
    def paint(n, c, r):
        axis = {"x": 0, "d": 1, "h": 2}[across]
        t = n.math("DIVIDE", n.math("SUBTRACT", n.new("SeparateXYZ", {0: n.pos}).outputs[axis], start), width)
        which = n.math("FLOOR", t)
        odd = n.math("GREATER_THAN", n.math("FRACT", n.math("MULTIPLY", which, 0.5)), 0.25)
        chance = n.new("TexWhiteNoise", {"W": which}, noise_dimensions="1D").outputs[0]
        tone, rough, (s, _) = wood(dark, along)(n, n.mix(odd, c, rgb(other)), r)
        tone = n.mix(n.math("MULTIPLY", chance, 0.35), tone, rgb(dark))
        u = n.math("FRACT", t)
        gap = n.ramp(n.math("MULTIPLY", n.math("MINIMUM", u, n.math("SUBTRACT", 1.0, u)), width), 0.05, 0.2)
        return n.mix(gap, n.mix(0.8, tone, (0, 0, 0)), tone), rough, (n.math("ADD", gap, n.math("MULTIPLY", s, 0.2)), 0.12)
    return paint


def marble(vein, cloud, size=0.09):
    def paint(n, c, r):
        s = n.noise(size, 6, rough=0.58, distort=0.7)
        line = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", s, 0.5)), 0.0, 0.022))
        tone = n.mix(n.math("MULTIPLY", n.ramp(n.noise(size * 1.8, 4), 0.35, 0.7), 0.5), c, rgb(cloud))
        return n.mix(n.math("MULTIPLY", line, 0.5), tone, rgb(vein)), r, None
    return paint


def chipped(bare, amount=0.5, size=0.2, streak=0x5A3A22):
    """Paint or enamel knocked off in a few patches, with faint stains."""
    def paint(n, c, r):
        s = n.noise(size, 6, rough=0.66)
        k = n.ramp(s, 0.69 - amount * 0.12, 0.71 - amount * 0.12)
        run = n.math("MULTIPLY", n.ramp(n.noise(1.0, 4, n.scaled((0.7, 0.7, 0.07))), 0.5, 0.75), 0.4 * amount)
        tone = n.mix(k, n.mix(run, c, rgb(streak)), rgb(bare))
        return tone, n.math("ADD", r, n.math("MULTIPLY", k, 0.35)), (n.math("SUBTRACT", 1.0, k), 0.05)
    return paint


def pieces(*colors):
    """One surface for many small things: a face's tone picks its color."""
    def paint(n, c, r):
        for i, color in enumerate(colors):
            c = n.mix(n.math("GREATER_THAN", n.attr(), i + 0.5), c, rgb(color))
        return n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.5, 3), 0.4, 0.7), 0.25), c, n.mix(1.0, c, (0.5, 0.5, 0.5), "MULTIPLY")), r, None
    return paint


class Coats(SimpleNamespace):
    """The surfaces of one model, by short names."""

    def __init__(self, prop):
        super().__init__(prop=prop)

    def own(self, name, slot, *look, **more):
        """`slot` is one of spec.json's; the short name keeps two of one slot apart."""
        full = f"{self.prop}.{name}.{slot}"
        material(full, *look, **{"bevel": 0.16, **more})
        setattr(self, name, full)

    def timber(self, name, color, dark, along="x", rough=0.55, **more):
        self.own(name, "paint", color, rough, 0.0, custom=wood(dark, along), **{"grime": (0x1E140C, 0.4), "grime_size": 1.5, **more})

    def paintwork(self, name, color, dark, rough=0.4, **more):
        self.own(name, "paint", color, rough, 0.0, **{"vary": (dark, 0.12, 0.2), "grime": (dark, 0.35), "grime_size": 1.5, **more})

    def steel(self, name, color=0xB6B9BD, rough=0.32, metal=0.9, **more):
        self.own(name, "trim", color, rough, metal, **{"bevel": 0.08, **more})

    def hollow(self, name, color):
        """The unlit inside of a cabinet."""
        self.own(name, "dark", color, 0.85, 0.0, vary=(0x0C0B0A, 0.4, 0.5), bevel=0)


def prop(draw, covers, guesses, mirror=False, size=512):
    """An entry for MODELS. draw(p, coats, name) fills one Prop and may return more.
    `mirror` swaps left and right, because the sprites of some designs do."""
    def build():
        name = build.model
        p = Prop()
        if mirror:
            p.frames.append(lambda q: (-q[0], q[1], q[2]))
        extra = draw(p, Coats(name), name) or []
        parts = [p, *extra]
        # The middle of the footprint is the origin.
        points = [v for q in parts for v in q.verts]
        shift = Vector((*[-(min(v[i] for v in points) + max(v[i] for v in points)) / 2 for i in (0, 1)], 0))
        for v in points:
            v += shift
        bake([q.object() for q in parts], size, occlusion=4.0, margin=4)
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": guesses}


def models(entries):
    for name, (build, _) in entries.items():
        build.model = name
    return entries
