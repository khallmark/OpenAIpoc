"""Shapes and cloth shared by the beds. The head of every bed is at +Y.

Beds stand many to a map section, so edges stay square here and the bake
rounds them: a material's bevel is painted into its normal map."""

import kit
from kit import *


def dome(w, low, high, n=11, a=0.6, b=0.8):
    """Outline of a blanket across a bed, from one hem to the other: [(x, z)]."""
    out = []
    for i in range(n):
        c = -cos(pi * i / (n - 1))
        out.append((w * math.copysign(abs(c) ** a, c), low + (high - low) * max(0.0, sin(pi * i / (n - 1))) ** b))
    return out


def bow(w, low, high):
    """Height of a bowed head or foot board at x."""
    return lambda x: low + (high - low) * math.sqrt(max(0.0, 1 - (x / w) ** 2))


class Bed(Mesh):
    def slab(self, lo, hi, mat):
        (x, y, z), (X, Y, Z) = lo, hi
        self.prism([(x, y), (X, y), (X, Y), (x, Y)], z, Z, mat, axis="z", bevel=0)

    def sheet(self, rows, mat, out=lambda p: Vector((0, 0, 1)), wrap=False, smooth=True):
        """Skin rows of points. out(p) says which side is seen."""
        n, facing = len(rows[0]), 0
        for a, b in zip(rows, rows[1:]):
            for i in range(n if wrap else n - 1):
                j = (i + 1) % n
                p, q, r, s = (Vector(v) for v in (a[i], a[j], b[j], b[i]))
                facing += (r - p).cross(s - q).dot(out((p + r) / 2))
        self.grid([[self.v(p) for p in row] for row in rows], mat, wrap=wrap, smooth=smooth, flip=facing < 0)

    def flat(self, ring, mat, out):
        """One flat face, such as the closed end of a blanket."""
        p = [Vector(v) for v in ring]
        area = sum((a.cross(b) for a, b in zip(p, p[1:] + p[:1])), Vector())
        ids = [self.v(v) for v in p]
        self.f(ids if area.dot(Vector(out)) > 0 else ids[::-1], mat, False)

    def bar(self, x, y, z, top, r, mat, sides=6):
        """An upright whose ends sit inside something else."""
        ring = lambda h: [(x + r * cos((i + 0.5) * TAU / sides), y + r * sin((i + 0.5) * TAU / sides), h) for i in range(sides)]
        self.sheet([ring(z), ring(top)], mat, lambda p: p - Vector((x, y, p.z)), wrap=True, smooth=sides > 4)

    def pillow(self, at, size, mat, tilt=0, sides=12):
        """A plump pillow of half sizes (a, b, c), its head end raised by tilt."""
        a, b, c = size
        turn, at = Matrix.Rotation(math.radians(tilt), 3, "X"), Vector(at)
        bend = lambda v: math.copysign(abs(v) ** 0.5, v)
        rows = []
        for k, h in ((0, 1), (0.68, 0.8), (1, 0), (0.68, -0.8), (0, -1)):
            rows.append([at + turn @ Vector((a * k * bend(cos((i + 0.5) * TAU / sides)), b * k * bend(sin((i + 0.5) * TAU / sides)), c * h)) for i in range(sides)])
        self.sheet(rows, mat, lambda p: p - at, wrap=True)

    def bent_rail(self, w, low, high, y, r, mat, n=9, sides=6):
        """The bent rail over a head or foot board."""
        self.tube([(-w * cos(pi * i / (n - 1)), y, low + (high - low) * sin(pi * i / (n - 1))) for i in range(n)], r, mat, sides=sides, caps=False)


# -------------------------------------------------------------- materials


def material(name, *look, **more):
    """Author a slot and return its name, which is what a mesh asks for."""
    kit.material(name, *look, **more)
    return name


def folds(shade=0.1, hang=None, size=6.0, seed=0.0, deep=1.3):
    """Soft, broad folds with no pattern. Past |x| = hang the cloth falls in
    upright folds instead."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
        at = n.new("CombineXYZ", {0: n.math("DIVIDE", x, size), 1: n.math("DIVIDE", y, size * 0.7), 2: n.math("ADD", n.math("DIVIDE", z, size), seed)}).outputs[0]
        h = n.noise(1.0, 1, at, 0.4, 0.5)
        if hang is not None:
            down = n.new("CombineXYZ", {0: seed + 3.0, 1: n.math("DIVIDE", y, size * 0.26), 2: n.math("DIVIDE", z, size * 3)}).outputs[0]
            h = n.new("Mix", {0: n.ramp(n.math("ABSOLUTE", x), hang - 0.8, hang + 0.8), 2: h, 3: n.noise(1.0, 1, down, 0.4)}).outputs[0]
        low = n.math("SUBTRACT", 1.0, n.ramp(h, 0.32, 0.6))
        return n.mix(n.math("MULTIPLY", low, shade), c, n.mix(1.0, c, (0.35, 0.35, 0.42), "MULTIPLY")), r, (h, deep)
    return make


def fabric(name, color, bevel=0, **look):
    """Cloth. Give a bevel only to square mattresses and folded bundles: near a
    contact it paints the other part's slope as a dark mark."""
    return material(name, color, rough=0.93, bevel=bevel, custom=folds(**look))


def wood(name, color, dark, along="z", rough=0.5, much=0.55, bevel=0.14):
    """Planed wood with fine grain along one axis."""
    def grain(n, c, r):
        s = n.noise(1.0, 3, n.scaled([0.13 if a == along else 1.9 for a in "xyz"]), 0.5, 0.4)
        return n.mix(n.math("MULTIPLY", n.ramp(s, 0.45, 0.72), much), c, rgb(dark)), r, (s, 0.03)
    return material(name, color, rough=rough, bevel=bevel, custom=grain)


def finish(mesh, size=1024):
    bake([mesh.object()], size)


def extras(covers, *inferred):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}
