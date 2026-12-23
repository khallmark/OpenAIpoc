"""Shapes and finishes shared by the garden props.

The parts are measured in Ground cells: 24 to a tile, 20 to a storey, y towards
the bottom of the map. Garden turns those into Blender units, so a height here is
the height the map uses."""

from item_parts import split
from kit import *

T = 32.66 / 20


def point(x, y, z):
    return Vector((x, -y, z * T))


class Garden(Mesh):
    """A mesh drawn in Ground cells. Every face is told where the inside is."""

    def g(self, p, mask=None):
        return self.v(point(*p), mask=mask)

    def face(self, points, inside, mat, smooth=False):
        """One flat face turned away from a point inside."""
        q = [point(*p) for p in points]
        n = sum((a.cross(b) for a, b in zip(q, q[1:] + q[:1])), Vector())
        ids = [self.g(p) for p in points]
        self.f(ids if n.dot(q[0] - point(*inside)) > 0 else ids[::-1], mat, smooth)

    def leaf(self, root, left, tip, right, inside, mat):
        """Two faces folded over the line from root to tip, both facing out."""
        q = [point(*p) for p in (root, left, tip, right)]
        n = (q[2] - q[0]).cross(q[3] - q[1])
        out = n.dot(q[0] + q[1] + q[2] + q[3] - 4 * point(*inside)) < 0
        for corners, masks in (((root, left, tip), (0, .5, 1)), ((root, tip, right), (0, 1, .5))):
            ids = [self.g(p, k) for p, k in zip(corners, masks)]
            self.f(ids[::-1] if out else ids, mat, False)

    def loft(self, rings, mat, smooth=False, caps=(True, True)):
        """Skin closed rings of points, whichever way they run."""
        rows = [[self.g(p) for p in r] for r in rings]
        q = [[self.verts[i] for i in r] for r in rows]
        mid = sum((v for r in q for v in r), Vector()) / sum(map(len, q))
        size = lambda a, b, c: (a - mid).dot((b - mid).cross(c - mid))
        total = 0
        for a, b in zip(q, q[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                total += size(a[i], a[j], b[j]) + size(a[i], b[j], b[i])
        flip = total < 0
        name = mat if callable(mat) else lambda i, j: mat
        for k, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                f = (a[i], a[j], b[j], b[i])
                self.f(f[::-1] if flip else f, name(k, i), smooth)
        if caps[0]:
            self.cap(rows[0], name(0, 0), flip=not flip)
        if caps[1]:
            self.cap(rows[-1], name(len(rows) - 2, 0), flip=flip)

    def turned(self, profile, mat, at=(0, 0), sides=12, smooth=True):
        """Revolve [(radius, height), ...] about an upright."""
        self.lathe([(z * T, r) for r, z in profile], mat, axis="z", at=(at[0], -at[1], 0), sides=sides, flow=1)

    def rod(self, path, radii, mat, sides=6, caps=True):
        """A round bar through points; radii is one number or one per point."""
        last = len(path) - 1
        fr = radii if isinstance(radii, (int, float)) else lambda t: radii[round(t * last)]
        return self.tube([point(*p) for p in path], fr, mat, sides=sides, caps=caps)

    def block(self, lo, hi, mat, bevel=0.2):
        a, b = point(*lo), point(*hi)
        self.box((a.x, b.y, a.z), (b.x, a.y, b.z), mat, bevel)


def finish(meshes, size, occlusion=5.0):
    """Bake a finished prop into one atlas."""
    bake([m.object() for m in (meshes if isinstance(meshes, list) else [meshes])], size, occlusion=occlusion)


def prop(build, covers, **more):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, **more}


# --------------------------------------------------------------- finishes


def weathered(light, dark, scale=0.35):
    """Clean dressed stone: a slow drift between two tones and a fine grain."""
    def make(n, c, r):
        c = n.mix(n.ramp(n.noise(scale, 1), 0.2, 0.8), rgb(dark), rgb(light))
        fine = n.noise(3.2, 4)
        return n.mix(n.math("MULTIPLY", fine, 0.12), c, n.mix(1.0, c, (0.7, 0.7, 0.7), "MULTIPLY")), r, (fine, 0.05)
    return make


def planked(dark, axis, pitch):
    """Boards beside each other across one axis, the grain running along them."""
    def make(n, c, r):
        at = n.math("MULTIPLY", split(n)[axis], pitch)
        gap = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", at), 0.5))
        seam = n.ramp(gap, 0.44, 0.49)
        stretch = [2.2, 2.2, 2.2]
        stretch[1 - axis] = 0.22
        grain = n.noise(1.0, 4, n.scaled(tuple(stretch)))
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.42, 0.7), 0.45), c, rgb(dark))
        # Each board has its own tone.
        tone = n.new("TexWhiteNoise", {"W": n.math("FLOOR", at)}, noise_dimensions="1D").outputs[0]
        c = n.mix(n.math("MULTIPLY", tone, 0.28), c, rgb(dark))
        return n.mix(seam, c, rgb(0x3A2C20)), r, (n.math("MULTIPLY", seam, -1.0), 0.12)
    return make


def leafy(shades, flecks=None, scale=1.15):
    """Foliage. The mask runs from the root of a leaf to its tip; without one,
    small overlapping cells read as leaves."""
    dark, mid, light = map(rgb, shades)
    def make(n, c, r):
        cell = n.new("TexVoronoi", {"Vector": n.scaled((1, 1, 1.5)), "Scale": scale}, feature="F1")
        tone = n.new("SeparateColor", {"Color": cell.outputs["Color"]}).outputs
        c = n.mix(n.ramp(tone[0], 0.1, 0.55), dark, mid)
        c = n.mix(n.ramp(tone[1], 0.6, 0.9), c, light)
        if flecks:
            c = n.mix(n.ramp(tone[2], flecks[1], flecks[1] + 0.03), c, rgb(flecks[0]))
        edge = n.ramp(cell.outputs["Distance"], 0.35, 0.75)
        c = n.mix(n.math("MULTIPLY", edge, 0.5), c, n.mix(1.0, c, (0.35, 0.38, 0.35), "MULTIPLY"))
        # Leaves darken towards the bush.
        root = n.math("SUBTRACT", 1.0, n.ramp(n.attr(), 0.0, 0.6))
        c = n.mix(n.math("MULTIPLY", root, 0.45), c, n.mix(1.0, c, (0.3, 0.33, 0.3), "MULTIPLY"))
        return c, r, (n.math("MULTIPLY", cell.outputs["Distance"], -1.0), 0.18)
    return make
