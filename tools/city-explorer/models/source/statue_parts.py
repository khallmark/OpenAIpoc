"""Shared shapes for the statues and figures that stand on the ground maps.

Shapes are given as on the map: x to the right, y towards the viewer of the
sprite and z up, all in true lengths, with the middle of the tile at (0, 0).
Prop turns that into Blender's axes. Old map heights use 20 for a floor, so
they are multiplied by T. z = 0 is the top of the floor slab, which is 2 old units
thick, so a prop ends below 18 of them, and one in a tile without a slab may
start 2 lower."""

from contextlib import contextmanager

from kit import *

T = 1.633
FLOOR = 32.66
SLAB = 2 * T


class Prop(Mesh):
    def __init__(self, name="prop"):
        super().__init__(name)
        self.xf = Matrix.Scale(-1, 4, (0, 1, 0))
        self.mirror = True

    @contextmanager
    def at(self, at=(0, 0, 0), turn=0.0, size=1.0, tilt=0.0):
        keep = self.xf
        self.xf = keep @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(size, 4)
        yield self
        self.xf = keep

    def face(self, points, inside, mat, smooth=False):
        """A flat face that looks away from the point inside."""
        p = [Vector(q) for q in points]
        n = sum(((a - p[0]).cross(b - p[0]) for a, b in zip(p[1:], p[2:])), Vector())
        if n.dot(sum(p, Vector()) / len(p) - Vector(inside)) < 0:
            p.reverse()
        self.f([self.v(q) for q in p], mat, smooth)

    def loft(self, rings, mat, caps=True, tip=None):
        """Skin over closed rings of the same length. mat may depend on the band."""
        pick = mat if callable(mat) else lambda band: mat
        middle = [sum((Vector(p) for p in r), Vector()) / len(r) for r in rings]
        out = 0
        for a, b, ca, cb in zip(rings, rings[1:], middle, middle[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                q = [Vector(a[i]), Vector(a[j]), Vector(b[j]), Vector(b[i])]
                out += (q[2] - q[0]).cross(q[3] - q[1]).dot(sum(q, Vector()) / 4 - (ca + cb) / 2)
        flip = out < 0
        rows = [[self.v(p) for p in r] for r in rings]
        for k, (a, b) in enumerate(zip(rows, rows[1:])):
            self.grid([a, b], pick(k), wrap=True, flip=flip)
        if caps:
            self.cap(rows[0], pick(0), flip=not flip)
            self.cap(rows[-1], pick(len(rows) - 2), flip=flip)

    def turned(self, outline, mat, sides=16, caps=True, at=(0, 0, 0)):
        """Turn [radius, height] on a wheel; bands may have their own material."""
        pick = mat if callable(mat) else lambda band: mat
        self.lathe([(z, r, pick(max(0, i))) for i, (r, z) in enumerate(outline)], pick(0), axis="z", at=at, sides=sides, caps=caps, flow=1)

    def cone(self, a, b, r, mat, sides=6, tip=0.03):
        self.tube([a, b], lambda t: lerp(r, tip, t), mat, sides=sides)


def circle(n, r, z, turn=0.0):
    return [(r * cos(a), r * sin(a), z) for a in (turn + i * TAU / n for i in range(n))]


def square(r, z):
    return [(r, r, z), (-r, r, z), (-r, -r, z), (r, -r, z)]


def crisp(*parts, angle=38):
    """Objects of the parts, with hard edges where faces meet at an angle."""
    out = []
    for m in parts:
        ob = m.object() if isinstance(m, Mesh) else m
        ob.data.set_sharp_from_angle(angle=math.radians(angle))
        out.append(ob)
    return out


def finish(*parts, size=512, angle=38, floors=1, low=0.0, occlusion=2.5):
    """Check that the prop stays on its tile, then bake it."""
    obs = crisp(*parts, angle=angle)
    spots = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
    lo, hi = ([f(p[i] for p in spots) for i in range(3)] for f in (min, max))
    print("LIMITS", " ".join(f"{v:.2f}" for v in lo), "to", " ".join(f"{v:.2f}" for v in hi))
    if max(-lo[0], -lo[1], hi[0], hi[1]) > 12.01 or lo[2] < low - 0.01 or hi[2] > FLOOR * floors - SLAB:
        raise ValueError("The prop leaves its tile")
    bake(obs, size, occlusion=occlusion)


def prop(build, covers, inferred, **more):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": inferred, **more}


def coat(name, *look, **more):
    material(name, *look, **more)
    return name


def stone(name, color, shade, rough=0.62):
    """Clean carved stone: a hint of a second tone and darker hollows."""
    return coat(name, color, rough, vary=(shade, 0.35, 0.18), grime=(shade, 0.55), bevel=0.12, grime_size=1.6)


def metal(name, color, rough=0.28, shade=None):
    return coat(name, color, rough, 1.0, grime=(shade, 0.6) if shade else None, bevel=0.08)


def lacquer(name, color, rough=0.2, shade=None, bevel=0.08):
    return coat(name, color, rough, grime=(shade, 0.45) if shade else None, bevel=bevel)
