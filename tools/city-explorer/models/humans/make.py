"""Build people in Blender from `people.py`. Run through `studio.py`."""

import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from shape import BODY, HIGH, LEFT, LOW, RIGHT


def srgb(h):
    c = np.array([h >> 16 & 255, h >> 8 & 255, h & 255]) / 255
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1,)


class Nodes:
    """Short names for building a shader."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.bsdf = next(n for n in self.tree.nodes if n.type == "BSDF_PRINCIPLED")

    def new(self, kind, inputs=(), **settings):
        n = self.tree.nodes.new("ShaderNode" + kind)
        for k, v in settings.items():
            setattr(n, k, v)
        for k, v in dict(inputs).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, socket, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.tree.links.new(v, socket)
        else:
            socket.default_value = v

    def math(self, op, *v):
        return self.new("Math", dict(enumerate(v)), operation=op).outputs[0]

    def ramp(self, v, lo, hi, a=0.0, b=1.0):
        return self.new("MapRange", {0: v, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type="SMOOTHSTEP").outputs[0]

    def mix(self, k, a, b, blend="MIX"):
        n = self.new("Mix", data_type="RGBA", blend_type=blend)
        for socket, v in ((0, k), (6, a), (7, b)):
            self.put(n.inputs[socket], v)
        return n.outputs[2]

    def attr(self, name):
        return self.new("Attribute", attribute_name=name).outputs["Vector"]

    def split(self, v):
        return self.new("SeparateXYZ", {0: v}).outputs

    def noise(self, at, scale, detail=3.0):
        return self.new("TexNoise", {"Vector": at, "Scale": scale, "Detail": detail}).outputs[0]

    def surface(self, **v):
        for k, x in v.items():
            self.put(self.bsdf.inputs[k.replace("_", " ").title().replace("Ior", "IOR")], x)
        return self.mat


def to_blender(p):
    p = np.asarray(p)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def add(name, points, faces, material, attributes=(), smooth=2, uv=None):
    """Make one object from points in MakeHuman axes."""
    d = bpy.data.meshes.new(name)
    d.from_pydata(to_blender(points).tolist(), [], [list(map(int, f)) for f in faces])
    for key, v in dict(attributes).items():
        a = d.attributes.new(key, "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", np.asarray(v, "f4").ravel())
    if uv is not None:
        d.uv_layers.new(name="uv").data.foreach_set("uv", np.asarray(uv, "f4").ravel())
    if material:
        d.materials.append(material)
    d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    if smooth:
        s = o.modifiers.new("smooth", "SUBSURF")
        s.levels = s.render_levels = smooth
    return o


def skin(name, tone, stem, relief, cut, scalp=None):
    """`scalp` is the hair colour shown where the hair attribute is 1."""
    n = Nodes(name)
    rest = n.attr("rest")
    x, y, z = n.split(rest)
    at = n.new("CombineXYZ", {0: n.math("DIVIDE", n.math("SUBTRACT", x, LEFT), RIGHT - LEFT), 1: n.math("DIVIDE", n.math("SUBTRACT", y, LOW), HIGH - LOW)}).outputs[0]

    def picture(kind, data):
        im = bpy.data.images.load(f"{stem}-{kind}.png")
        if data:
            im.colorspace_settings.name = "Non-Color"
        return n.new("TexImage", {0: at}, image=im, extension="EXTEND").outputs[0]

    edge = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", x), 0.74, 0.62), n.math("MULTIPLY", n.ramp(y, 6.12, 6.24), n.math("MULTIPLY", n.ramp(y, 7.98, 7.8), n.ramp(z, 0.55, 0.85))))
    base, deep, flush = (srgb(tone[k]) for k in ("base", "deep", "flush"))
    body = n.mix(n.ramp(n.noise(rest, 3.0), 0.40, 0.75, 0, 0.10), base, deep)
    body = n.mix(n.ramp(n.noise(rest, 1.1), 0.45, 0.75, 0, 0.12), body, flush)
    color = n.mix(edge, body, picture("face", False))
    if scalp is not None:
        color = n.mix(n.math("MULTIPLY", n.split(n.attr("scalp"))[0], 0.85), color, tuple(0.6 * v for v in srgb(scalp)[:3]) + (1,))
    rough = n.mix(edge, (tone.get("rough", 0.48),) * 3 + (1,), picture("rough", True))
    where = n.new("CombineXYZ", {0: n.math("DIVIDE", n.math("SUBTRACT", x, BODY[0]), BODY[1] - BODY[0]), 1: n.math("DIVIDE", n.math("SUBTRACT", y, BODY[2]), BODY[3] - BODY[2])}).outputs[0]
    facing = n.split(n.attr("facing"))[2]
    height = 0.5
    for side, lo, hi in (("front", 0.05, 0.45), ("back", -0.05, -0.45)):
        im = bpy.data.images.load(f"{relief}-{side}.png", check_existing=True)
        im.colorspace_settings.name = "Non-Color"
        seen = n.math("MULTIPLY", n.ramp(facing, lo, hi), n.ramp(y, 5.95, 5.6))
        height = n.math("ADD", height, n.math("MULTIPLY", n.math("SUBTRACT", n.new("TexImage", {0: where}, image=im, interpolation="Cubic").outputs[0], 0.5), seen))
    muscle = n.new("Bump", {"Strength": 1.0, "Distance": 0.55 * cut, "Height": height}).outputs[0]
    pores = n.new("Bump", {"Strength": 0.10, "Distance": 0.004, "Height": n.noise(rest, 70, 2), "Normal": muscle}).outputs[0]
    return n.surface(base_color=color, roughness=rough, normal=pores, subsurface_weight=0.18, subsurface_radius=(0.16, 0.06, 0.035), subsurface_scale=0.55, specular_ior_level=0.34)


def eyeball(name, dark, light):
    """`gaze` is the direction on the eyeball with z looking out."""
    n = Nodes(name)
    x, y, z = n.split(n.attr("gaze"))
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
    turn = n.math("ARCTAN2", y, x)
    spokes = n.new("CombineXYZ", {0: n.math("MULTIPLY", n.math("COSINE", turn), 5.0), 1: n.math("MULTIPLY", n.math("SINE", turn), 5.0), 2: n.math("MULTIPLY", r, 3.0)}).outputs[0]
    fibre = n.noise(spokes, 2.4, 4)
    iris = n.mix(n.ramp(fibre, 0.32, 0.68), srgb(dark), srgb(light))
    iris = n.mix(n.ramp(r, 0.30, 0.17), iris, n.mix(0.5, srgb(light), srgb(dark)))
    iris = n.mix(n.ramp(r, 0.36, IRIS), iris, tuple(0.22 * c for c in srgb(dark)[:3]) + (1,))
    white = n.mix(n.ramp(r, 0.55, 0.98), srgb(0xF1ECE8), srgb(0xD9A79C))
    c = n.mix(n.ramp(r, IRIS + 0.012, IRIS - 0.022), white, iris)
    c = n.mix(n.ramp(r, 0.180, 0.155), c, (0.002, 0.002, 0.002, 1))
    return n.surface(base_color=c, roughness=0.22, coat_weight=1.0, coat_roughness=0.02, specular_ior_level=0.5)


IRIS = 0.455


def eye(base, points, side, material):
    """A true sphere with a small cornea, in place of the coarse helper."""
    p = points[base.groups[f"helper-{side}-eye"]]
    a = np.c_[2 * p, np.ones(len(p))]
    fit = np.linalg.lstsq(a, (p**2).sum(1), rcond=None)[0]
    c, r = fit[:3], math.sqrt(fit[3] + (fit[:3] ** 2).sum())
    rows, cols = 40, 48
    dirs = [(0, 0, 1)]
    for i in range(1, rows):
        t = math.pi * 0.62 * (i / (rows - 1)) ** 1.15
        dirs += [(math.sin(t) * math.cos(2 * math.pi * k / cols), math.sin(t) * math.sin(2 * math.pi * k / cols), math.cos(t)) for k in range(cols)]
    d = np.array(dirs)
    q = np.hypot(d[:, 0], d[:, 1])
    bulge = np.where((q < 0.50) & (d[:, 2] > 0), 0.085 * (1 - (q / 0.50) ** 2) ** 2, 0)
    faces = [(0, 1 + k, 1 + (k + 1) % cols) for k in range(cols)]
    faces += [(1 + (i - 1) * cols + k, 1 + i * cols + k, 1 + i * cols + (k + 1) % cols, 1 + (i - 1) * cols + (k + 1) % cols) for i in range(1, rows - 1) for k in range(cols)]
    toe = math.radians(1.5) * (-1 if side == "l" else 1)
    look = np.array(Matrix.Rotation(toe, 3, "Y"))
    return add(f"eye {side}", c + r * (d * (1 + bulge)[:, None]) @ look.T, faces, material, {"gaze": d}, smooth=0)


def lashes(base, points, material, seed=3, long=1.0):
    """Single tapered lashes along the helper strips at each lid."""
    r = np.random.default_rng(seed)
    verts, faces = [], []
    for side in "lr":
        for strip, count, size in (("1", 26, 0.34), ("2", 130, 0.80)):
            ids = base.groups[f"helper-{side}-eyelashes-{strip}"]
            p, rest = points[ids], base.rest[ids]
            eye = points[base.groups[f"helper-{side}-eye"]].mean(0)
            # Roots are the row of the strip nearest to the lid.
            order = np.argsort(np.linalg.norm(p - eye, axis=1))
            roots = p[order[: len(p) // 5]]
            roots = roots[np.argsort(roots[:, 0] * (1 if side == "l" else -1))]
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(roots, axis=0), axis=1))]
            for t in np.sort(r.uniform(0.04, 1, count)):
                at = np.array([np.interp(t * run[-1], run, roots[:, k]) for k in range(3)])
                out = (at - eye) / np.linalg.norm(at - eye)
                sx = 1 if side == "l" else -1
                up = 1 if strip == "2" else -1
                n = size * long * (0.050 + 0.040 * math.sin(math.pi * min(1, t * 0.72 + 0.12))) * r.uniform(0.8, 1.1)
                go = Vector((sx * (0.95 * t - 0.15) + r.normal(0, 0.08), 0.10 * up, 1.0)).normalized()
                lift = Vector((sx * 0.10 * t, up, -0.15))
                pts = [Vector(at) + go * n * s * 0.85 + lift * n * 0.45 * s**1.8 for s in (0, 0.35, 0.7, 1)]
                w = 0.0034 * (0.7 if strip == "1" else 1)
                b = len(verts)
                for q, k in zip(pts, (1, 0.85, 0.5, 0.08)):
                    verts += [q + Vector((w * k, 0, 0)), q - Vector((w * k, 0, 0)), q + Vector((0, w * k, 0))]
                for i in range(3):
                    faces += [(b + 3 * i + j, b + 3 * i + (j + 1) % 3, b + 3 * i + 3 + (j + 1) % 3, b + 3 * i + 3 + j) for j in range(3)]
    return add("lashes", np.array(verts), faces, material, smooth=0)


def straps(base):
    """Where the base layer lies, as fields that are positive on cloth."""
    j = lambda n: base.joint(base.rest, n)
    shoulder, elbow, hip, knee, neck = (j(n) for n in ("l-shoulder", "l-elbow", "l-upper-leg", "l-knee", "neck"))

    def along(p, a, b):
        q = np.array([abs(p[0]), p[1], p[2]]) - a
        return q @ (b - a) / ((b - a) @ (b - a))

    def top(p):
        x, y, z = abs(p[0]), p[1], p[2]
        scoop = 4.72 + 0.22 * min(1, max(0, 0.6 - z)) + 0.42 * (x / 1.1) ** 3
        side = 2.3 - x if y < 3.3 else 1.16 + 0.55 * max(0, 4.75 - y) - x
        panel = min(y - 2.52, scoop - y, side)
        strap = min(x - 0.84, 1.22 - x, 5.9 - y, y - 3.6)
        return max(panel, strap)

    shorts = [lambda p: 3.6 * (0.30 - along(p, hip, knee)), lambda p: 1.02 - p[1], lambda p: 2.7 - abs(p[0])]
    return {"female": [[top], shorts], "male": [shorts]}


def cloth(name, color, trim):
    n = Nodes(name)
    edge = n.split(n.attr("edge"))[0]
    weave = n.new("TexWave", {"Vector": n.attr("rest"), "Scale": 22.0, "Distortion": 0.4}, bands_direction="X").outputs[1]
    c = n.mix(n.ramp(edge, 0.085, 0.070), srgb(color), srgb(trim))
    bump = n.new("Bump", {"Strength": 0.12, "Distance": 0.01, "Height": weave}).outputs[0]
    return n.surface(base_color=c, roughness=0.78, normal=bump, sheen_weight=0.25)


def finer(rest, points, faces, levels):
    """Subdivide a cage smoothly, so a cut across it has an even edge."""
    o = add("cage", points, faces, None, {"rest": rest}, smooth=levels)
    d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    r, q = np.empty(3 * len(d.vertices), "f4"), np.empty(3 * len(d.vertices), "f4")
    d.attributes["rest"].data.foreach_get("vector", r)
    d.vertices.foreach_get("co", q)
    out = [list(f.vertices) for f in d.polygons]
    q = q.reshape(-1, 3).astype(float)
    bpy.data.objects.remove(o)
    return r.reshape(-1, 3).astype(float), np.stack([q[:, 0], q[:, 2], -q[:, 1]], -1), out


def garment(name, base, points, fields, material, lift=0.055):
    """Cut the fitting cage of one body to a garment with even hems.

    Hollows are bridged a little, so cloth spans them instead of sinking in."""
    rest, faces = base.rest, [base.faces[k] for k in base.faces_of("helper-tights")]
    ids = np.unique(np.concatenate(faces))
    edges = np.array([(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])])
    edges = np.concatenate([edges, edges[:, ::-1]])
    n = np.maximum(1, np.bincount(edges[:, 0], minlength=len(points)))
    q = points.copy()

    def normals():
        out = np.zeros_like(q)
        for f in faces:
            c = np.cross(q[f[2]] - q[f[0]], q[f[3]] - q[f[1]]) if len(f) == 4 else np.cross(q[f[1]] - q[f[0]], q[f[2]] - q[f[0]])
            out[f] += c
        return out / np.maximum(1e-9, np.linalg.norm(out, axis=1))[:, None]

    for _ in range(6):
        mean = np.stack([np.bincount(edges[:, 0], q[edges[:, 1], k], len(q)) for k in range(3)], 1) / n[:, None]
        nor = normals()
        move = ((mean - q) * nor).sum(1)
        q[ids] += (nor * np.where(move > 0, move, 0.35 * move)[:, None] * 0.6)[ids]
    q[ids] += normals()[ids] * lift
    rest, q, faces = finer(rest[ids], q[ids], np.searchsorted(ids, np.array(faces)), 2)
    verts, info, seen, out = [], [], {}, []
    for f in faces:
        poly = [(rest[i], q[i]) for i in f]
        for g in fields:
            new = []
            for (r0, p0), (r1, p1) in zip(poly, poly[1:] + poly[:1]):
                a, b = g(r0), g(r1)
                if a >= 0:
                    new.append((r0, p0))
                if (a >= 0) != (b >= 0):
                    t = a / (a - b)
                    new.append((r0 + (r1 - r0) * t, p0 + (p1 - p0) * t))
            poly = new
            if len(poly) < 3:
                break
        ring = []
        for r, p in poly if len(poly) > 2 else ():
            key = tuple(np.round(r, 4))
            if key not in seen:
                seen[key] = len(verts)
                verts.append(p)
                info.append((r, (min(g(r) for g in fields), 0, 0)))
            if seen[key] not in ring:
                ring.append(seen[key])
        if len(ring) > 2:
            out.append(ring)
    o = add(name, np.array(verts), out, material, {"rest": [i[0] for i in info], "edge": [i[1] for i in info]}, smooth=0)
    thick = o.modifiers.new("thick", "SOLIDIFY")
    thick.thickness, thick.offset = 0.035, 1
    return o


def covered(base, pieces, margin=0.14):
    """Faces of the body that lie well under cloth and are left out."""
    under = np.array([any(all(f(r) > margin for f in fields) for fields in pieces) for r in base.rest[:13380]])
    return {k for k in base.faces_of("body") if under[base.faces[k]].all()}
