"""Shared by the tanks, vats, trays, domes, engines and tunnels of the Ground maps.

The maps repeat single tiles of these objects, so textures made with looped()
repeat after one tile and the pieces meet wherever they are cut."""

from kit import *

TILE = 24.0
TALL = 32.66 / 20  # one height step of the Ground grid in natural units


def high(steps):
    """Height above the floor from Ground steps; the floor is two steps thick."""
    return (steps - 2) * TALL


# ------------------------------------------------------------------ surfaces


def looped(n, scale, across=1.0, up=1.0, along=1.0, detail=4, rough=0.55, axis="y"):
    """Noise that repeats after one tile along the axis."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs
    long, wide = (x[1], x[0]) if axis == "y" else (x[0], x[1])
    turn = n.math("MULTIPLY", long, TAU / TILE)
    reach = TILE / TAU * scale * along
    ring = [n.math("MULTIPLY", n.math(f, turn), reach) for f in ("COSINE", "SINE")]
    at = n.new("CombineXYZ", {0: n.math("MULTIPLY", wide, scale * across), 1: n.math("MULTIPLY", x[2], scale * up), 2: ring[0]}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": ring[1], "Scale": 1.0, "Detail": detail, "Roughness": rough}, noise_dimensions="4D").outputs[0]


def coat(name, color, rough, metal, tint=None, edge=None, soot=0.35, bevel=0.25, pattern=None, axis="y", **more):
    """Clean paint or metal: a soft change of tone, brighter edges, and shade in
    the corners. pattern(n, color, rough) adds the marks of one surface."""
    def paint(n, c, r):
        h = None
        tone = looped(n, 0.09, detail=3, axis=axis)
        if tint is not None:
            c = n.mix(n.ramp(tone, 0.36, 0.66), c, rgb(tint))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", looped(n, 0.35, axis=axis), 0.5), 0.16))
        if pattern:
            c, r, h = pattern(n, c, r)
        dirt = n.math("MULTIPLY", n.ramp(n.cavity(3.0), 0.35, 0.95), soot)
        c = n.mix(dirt, c, n.mix(1.0, c, (0.10, 0.10, 0.11), "MULTIPLY"))
        if edge is not None:
            c = n.mix(n.math("MULTIPLY", n.edges(bevel * 1.5), 0.6), c, rgb(edge))
        return c, r, h
    material(name, color, rough, metal, custom=paint, bevel=bevel, **more)
    return name


def axes(n):
    return n.new("SeparateXYZ", {0: n.pos}).outputs


def everywhere(n, scale):
    """Noise that repeats after a tile both ways across the map."""
    x = axes(n)
    p = [n.math("MULTIPLY", n.math(f, n.math("MULTIPLY", v, TAU / TILE)), scale) for v in x[:2] for f in ("COSINE", "SINE")]
    at = n.new("CombineXYZ", {0: p[0], 1: p[1], 2: p[2]}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": p[3], "Scale": 1.0, "Detail": 3}, noise_dimensions="4D").outputs[0]


def prop(covers, *inferred):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}


# ------------------------------------------------------------------ drawing


class Plan(Mesh):
    """A mesh drawn in Ground map steps: x and y from the low corner of the
    footprint and z in 20 steps to a floor. size is the footprint in tiles."""

    def __init__(self, name, size, swap=False):
        super().__init__(name)
        self.size, self.swap = size, swap

    def spot(self, p):
        x, y, z = p
        if self.swap:  # the same object laid across the map instead of down it
            x, y = y, x
        return Vector((x - self.size[0] * TILE / 2, self.size[1] * TILE / 2 - y, high(z)))

    def _away(self, pts, inside):
        """Whether the points already turn counterclockwise seen from outside."""
        a, mid = pts[0], sum(pts, Vector()) / len(pts)
        normal = sum(((q - a).cross(r - a) for q, r in zip(pts[1:], pts[2:])), Vector())
        return normal.dot(mid - self.spot(inside)) >= 0

    def face(self, points, inside, mat, smooth=False):
        """One flat face that looks away from the point inside."""
        pts = [self.spot(p) for p in points]
        ids = [self.v(p) for p in pts]
        self.f(ids if self._away(pts, inside) else ids[::-1], mat, smooth)

    def sheet(self, rows, inside, mat, wrap=False, smooth=True, test=None):
        """A smooth grid that looks away from inside, judged at one quad."""
        pts = [[self.spot(p) for p in row] for row in rows]
        i, j = test or (0, 0)
        quad = [pts[i][j], pts[i][(j + 1) % len(pts[i])], pts[i + 1][(j + 1) % len(pts[i])], pts[i + 1][j]]
        flip = not self._away(quad, inside)
        ids = [[self.v(p) for p in row] for row in pts]
        for k, (a, b) in enumerate(zip(ids, ids[1:])):
            self.grid([a, b], mat(k) if callable(mat) else mat, wrap=wrap, smooth=smooth, flip=flip)

    def slab(self, lo, hi, mat, bevel=0.3):
        a, b = self.spot(lo), self.spot(hi)
        self.box(tuple(map(min, a, b)), tuple(map(max, a, b)), mat, bevel)

    def pipe(self, path, radius, mat, sides=6, caps=True):
        self.tube([self.spot(p) for p in path], radius, mat, sides=sides, caps=caps)
