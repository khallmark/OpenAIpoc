"""One continuous skin over round limbs, for creatures whose legs, arms and
trunk grow out of the body. Shapes are given as swept limbs and swollen
lumps, each tied to a bone; they flow into each other and share one surface."""

import numpy as np

from kit import *


class Flesh:
    def __init__(self, blend=1.0):
        self.blend = blend
        self.shapes = []  # (kind, data, bone, blend)
        self.cuts = []

    def lump(self, at, r, bone, blend=None):
        self.shapes.append(("lump", (np.array(at, float), np.array(r, float)), bone, self.blend if blend is None else blend))

    def limb(self, path, radii, bones, blend=None):
        """Sweep a sphere along a path. bones names one bone per path segment."""
        k = self.blend if blend is None else blend
        for a, b, ra, rb, bone in zip(path, path[1:], radii, radii[1:], [bones] * (len(path) - 1) if isinstance(bones, str) else bones):
            self.shapes.append(("limb", (np.array(a, float), np.array(b, float), ra, rb), bone, k))

    def cut(self, at, r, blend=0.3):
        """Press an ellipsoid hollow into the skin."""
        self.cuts.append(((np.array(at, float), np.array(r, float)), blend))

    @staticmethod
    def _far(kind, d, p):
        if kind == "lump":
            c, r = d
            q = (p - c) / r
            n = np.sqrt((q * q).sum(-1))
            return (n - 1) * n / np.maximum(np.sqrt(((q / r) ** 2).sum(-1)), 1e-6)
        a, b, ra, rb = d
        ab = b - a
        t = np.clip(((p - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
        return np.sqrt(((p - a - t[..., None] * ab) ** 2).sum(-1)) - (ra + (rb - ra) * t)

    def field(self, p):
        """Signed distance, negative inside."""
        out = None
        for kind, d, _, k in self.shapes:
            e = self._far(kind, d, p)
            if out is None:
                out = e
            else:
                h = np.clip(0.5 + 0.5 * (out - e) / k, 0, 1)
                out = out + (e - out) * h - k * h * (1 - h)
        for d, k in self.cuts:
            e = -self._far("lump", d, p)
            h = np.clip(0.5 - 0.5 * (out - e) / k, 0, 1)
            out = out + (e - out) * h + k * h * (1 - h)
        return out

    def normal(self, p, e=0.02):
        g = np.stack([self.field(p + np.eye(3)[i] * e) - self.field(p - np.eye(3)[i] * e) for i in range(3)], -1)
        return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)

    def on(self, at, toward):
        """The point and the normal where a ray from at first leaves the skin."""
        at, d = np.array(at, float), np.array(Vector(toward).normalized())
        for step in range(4000):
            if self.field((at + d * step * 0.02)[None])[0] > 0:
                p = at + d * step * 0.02
                return Vector(p), Vector(self.normal(p[None])[0])
        raise ValueError("The ray never leaves the skin")

    def weights(self, p, soft):
        """Bones share a vertex when their shapes are about equally near."""
        d = np.stack([self._far(kind, data, p) for kind, data, _, _ in self.shapes], -1)
        w = np.exp(-(d - d.min(-1, keepdims=True)) / soft)
        out = []
        for row in w:
            sums = {}
            for (_, _, bone, _), v in zip(self.shapes, row):
                sums[bone] = sums.get(bone, 0) + float(v)
            top = sorted(sums.items(), key=lambda kv: (-kv[1], kv[0]))[:4]
            total = sum(v for _, v in top)
            out.append({b: v / total for b, v in top if v / total > 0.01})
        return out

    def skin(self, m, mat, cell, triangles, soft=0.35, floor=None, inside=None):
        """Add the surface to Mesh m. cell is the sampling step; the result is
        reduced to the given number of triangles. inside is the material of
        the pressed hollows."""
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for kind, d, *_ in self.shapes:
            if kind == "lump":
                lo, hi = np.minimum(lo, d[0] - d[1]), np.maximum(hi, d[0] + d[1])
            else:
                for c, r in ((d[0], d[2]), (d[1], d[3])):
                    lo, hi = np.minimum(lo, c - r), np.maximum(hi, c + r)
        lo, hi = lo - 2.5 * cell - self.blend * 0.3, hi + 2.5 * cell + self.blend * 0.3
        n = np.ceil((hi - lo) / cell).astype(int) + 1
        ax = [lo[i] + cell * np.arange(n[i]) for i in range(3)]
        F = np.empty(n)
        for i, x in enumerate(ax[0]):
            y, z = np.meshgrid(ax[1], ax[2], indexing="ij")
            F[i] = self.field(np.stack([np.full_like(y, x), y, z], -1))
        inner = F < 0
        # Surface nets: one vertex in every cell the surface crosses.
        total, count = np.zeros((*(n - 1), 3)), np.zeros(n - 1)
        corner = lambda o: tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))
        for axis in range(3):
            u, v = [i for i in range(3) if i != axis]
            for du in (0, 1):
                for dv in (0, 1):
                    o = [0, 0, 0]
                    o[u], o[v] = du, dv
                    q = list(o)
                    q[axis] = 1
                    f0, f1 = F[corner(o)], F[corner(q)]
                    hit = (f0 < 0) != (f1 < 0)
                    t = np.where(hit, f0 / np.where(hit, f0 - f1, 1), 0)
                    for i in range(3):
                        total[..., i] += hit * (t if i == axis else o[i])
                    count += hit
        live = count > 0
        ids = np.full(n - 1, -1)
        ids[live] = np.arange(live.sum())
        verts = lo + cell * (np.argwhere(live) + total[live] / count[live][:, None])
        quads = []
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            a, b = [slice(None)] * 3, [slice(None)] * 3
            a[axis], b[axis] = slice(0, -1), slice(1, None)
            change = inner[tuple(a)] != inner[tuple(b)]
            at = np.argwhere(change)
            at = at[(at[:, u] > 0) & (at[:, v] > 0) & (at[:, u] < n[u] - 1) & (at[:, v] < n[v] - 1)]
            ring = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
                c = at.copy()
                c[:, u] -= du
                c[:, v] -= dv
                ring.append(ids[tuple(c.T)])
            ring = np.stack(ring, -1)
            out = inner[tuple(at.T)]
            quads += [ring[out], ring[~out][:, ::-1]]
        quads = np.concatenate(quads)
        quads = quads[np.lexsort(quads.T[::-1])]
        me = bpy.data.meshes.new("skin")
        me.from_pydata(verts.tolist(), [], quads.tolist())
        ob = bpy.data.objects.new("skin", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.modifiers.new("tri", "TRIANGULATE")
        less = ob.modifiers.new("less", "DECIMATE")
        less.ratio = min(1, triangles / (2 * len(quads)))
        bpy.context.view_layer.update()
        done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        p = np.array([tuple(v.co) for v in done.vertices])
        faces = [tuple(f.vertices) for f in done.polygons]
        bpy.data.objects.remove(ob)
        # Pull every vertex back on to the exact surface.
        for _ in range(3):
            p = p - self.normal(p) * np.clip(self.field(p), -cell, cell)[:, None] * 0.9
        if floor is not None:
            p[:, 2] = np.maximum(p[:, 2], floor)
        ids = [m.v(q, w) for q, w in zip(p.tolist(), self.weights(p, soft))]
        mid = np.array([p[list(f)].mean(0) for f in faces])
        hollow = np.zeros(len(faces), bool)
        for d, _ in self.cuts:
            hollow |= self._far("lump", d, mid) < 0.02 + 0.1 * cell
        for f, h in zip(faces, hollow):
            m.f([ids[i] for i in f], inside if h and inside else mat)


def sweep(points, count):
    """Even points on a smooth line through the given ones."""
    keyed = [(k, *p) for k, p in enumerate(points)]
    fine = [Vector(curve(keyed, k * (len(points) - 1) / 80)) for k in range(81)]
    length = [0]
    for a, b in zip(fine, fine[1:]):
        length.append(length[-1] + (b - a).length)
    out = []
    for k in range(count + 1):
        want, j = length[-1] * k / count, 0
        while j < 79 and length[j + 1] < want:
            j += 1
        out.append(fine[j].lerp(fine[j + 1], (want - length[j]) / max(1e-6, length[j + 1] - length[j])))
    return out


def chain(bones, name, parent, line, joints):
    """Add joints along a line to a bone table; return the bone of each segment."""
    n = len(line) - 1
    for j in range(joints):
        bones[f"{name}_{j + 1}"] = (parent if j == 0 else f"{name}_{j}", tuple(line[round(j * n / joints)]), tuple(line[round((j + 1) * n / joints)]))
    return [f"{name}_{min(joints, int((k + 0.5) * joints / n) + 1)}" for k in range(n)]


def horn(m, path, r, mat, sides=8, flat=1.0):
    """A closed, tapered claw or tooth through a few points."""
    line = sweep(path, 6)
    m.tube(line, lambda t: max(0.02 * r, r * (1 - t) ** 0.62 * (1 + 0.25 * t)), mat, sides=sides, shape=lambda t, a: 1 - (1 - flat) * abs(sin(a)))


def turn_to(rest, want):
    """The smallest rotation from one direction to another."""
    return Vector(rest).normalized().rotation_difference(Vector(want).normalized()).to_matrix()


def reach(bones, upper, lower, target, bend, move=(0, 0, 0)):
    """Pose entries that put the tip of a two-bone limb on target, with its
    joint towards bend. move is the shift of the hips in the same pose."""
    hip, knee, tip = Vector(bones[upper][1]), Vector(bones[lower][1]), Vector(bones[lower][2])
    a, b = (knee - hip).length, (tip - knee).length
    root = hip + Vector(move)
    d = Vector(target) - root
    far = min(max(d.length, abs(a - b) + 1e-3), a + b - 1e-3)
    d.normalize()
    side = Vector(bend) - d * d.dot(Vector(bend))
    side.normalize()
    x = (a * a - b * b + far * far) / (2 * far)
    joint = root + d * x + side * math.sqrt(max(0, a * a - x * x))
    end = root + d * far
    first = turn_to(knee - hip, joint - root)
    second = turn_to(tip - knee, end - joint)
    return {upper: (first,), lower: (first.inverted() @ second,)}
