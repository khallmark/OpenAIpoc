"""Shared Blender helpers for the remastered models.

Scripts author in Blender axes: one unit is one ground voxel (24 per tactical
tile) or one city map unit (32 per city tile), -Y is forward, +X is the
subject's left and +Z is up. The glTF exporter turns that into +Z forward,
+X left, +Y up. Nothing here reads original art.
"""

import hashlib
import json
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector, noise

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "spec.json").read_text())
TAU = math.tau
sin, cos, pi = math.sin, math.cos, math.pi


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.seed = 0
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    scene.render.fps = 24
    random.seed(0)


# ---------------------------------------------------------------- geometry


def smoothstep(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def curve(keys, t):
    """Smoothly interpolate [(t, value...), ...]; values may be tuples."""
    if t <= keys[0][0]:
        return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1:
            # Catmull-Rom through neighbours keeps lofts free of creases.
            i = next(i for i, k in enumerate(keys) if k[0] == t0)
            p = keys[max(0, i - 1)]
            q = keys[min(len(keys) - 1, i + 2)]
            h = t1 - t0
            s = (t - t0) / h
            out = []
            for k in range(len(a)):
                m0 = (b[k] - p[k + 1]) / max(1e-6, t1 - p[0]) * h
                m1 = (q[k + 1] - a[k]) / max(1e-6, q[0] - t0) * h
                out.append(
                    (2 * s**3 - 3 * s**2 + 1) * a[k]
                    + (s**3 - 2 * s**2 + s) * m0
                    + (3 * s**2 - 2 * s**3) * b[k]
                    + (s**3 - s**2) * m1
                )
            return tuple(out)
    return keys[-1][1:]


class Mesh:
    """Accumulates geometry with a material slot and a weight per vertex."""

    def __init__(self, name):
        self.name = name
        self.verts, self.faces, self.mats, self.smooth = [], [], [], []
        self.weights, self.slots = [], []
        self.masks = []
        self.xf = Matrix()
        self.bone = None
        self.mask = 0.0
        self.mirror = False

    def slot(self, name):
        if name not in self.slots:
            self.slots.append(name)
        return self.slots.index(name)

    def v(self, p, weight=None, mask=None):
        self.verts.append(self.xf @ Vector(p))
        self.weights.append(weight if weight is not None else self.bone)
        self.masks.append(self.mask if mask is None else mask)
        return len(self.verts) - 1

    def f(self, ids, mat, smooth=True):
        if len(set(ids)) < 3:
            return
        ids = tuple(dict.fromkeys(ids))
        self.faces.append(ids[::-1] if self.mirror else ids)
        self.mats.append(self.slot(mat))
        self.smooth.append(smooth)

    def grid(self, rows, mat, wrap=False, smooth=True, flip=False):
        for a, b in zip(rows, rows[1:]):
            n = len(a)
            for i in range(n if wrap else n - 1):
                j = (i + 1) % n
                q = (a[i], a[j], b[j], b[i])
                self.f(q[::-1] if flip else q, mat, smooth)

    def cap(self, row, mat, flip=False, smooth=False):
        # Duplicate the rim, so the flat cap keeps a crisp edge.
        ids = [self.v(self.xf.inverted() @ self.verts[i], self.weights[i], self.masks[i]) for i in row]
        self.f(ids[::-1] if flip else ids, mat, smooth)

    def lathe(self, profile, mat, axis="y", at=(0, 0, 0), sides=16, caps=True, power=1, squash=(1, 1), mask=None, flow=None):
        """Revolve [(along, radius), ...]. A repeated station makes a hard edge.

        flow is the direction of travel (+1 or -1) along the outer surface;
        it is read from the first long segment and must be given for discs.
        """
        c = Vector(at)
        rows, prev = [], None
        for k, (h, r, *m) in enumerate(profile):
            row = []
            for i in range(sides):
                a = (i + 0.5) * TAU / sides
                u, w = cos(a), sin(a)
                if power != 1:
                    s = (abs(u) ** (2 / power) + abs(w) ** (2 / power)) ** (-power / 2)
                    u, w = u * s, w * s
                u, w = u * r * squash[0], w * r * squash[1]
                p = {"x": (h, u, w), "y": (u, h, w), "z": (u, w, h)}[axis]
                row.append(self.v(c + Vector(p), mask=mask))
            rows.append((row, m[0] if m else mat, h, r))
        # Orientation depends on the axis and on the direction of travel.
        for a, b in zip(profile, profile[1:]):
            if flow is None and abs(b[0] - a[0]) > 0.5 * abs(b[1] - a[1]):
                flow = b[0] - a[0]
        if flow is None:
            raise ValueError(f"{self.name}: a disc needs flow")
        flip = (axis == "y") != (flow < 0)
        for (a, m, h0, r0), (b, _, h1, r1) in zip(rows, rows[1:]):
            if abs(h0 - h1) < 1e-6 and abs(r0 - r1) < 1e-6:
                continue
            self.grid([a, b], m, wrap=True, flip=flip)
        if caps:
            if rows[0][3] > 1e-3:
                self.cap(rows[0][0], rows[0][1], flip=not flip)
            if rows[-1][3] > 1e-3:
                self.cap(rows[-1][0], rows[-1][1], flip=flip)
        return rows

    def box(self, lo, hi, mat, bevel=0.06, taper=None):
        """Chamfered box. taper(p) may move each corner."""
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        b = min(bevel, (x1 - x0) / 2.01, (y1 - y0) / 2.01, (z1 - z0) / 2.01)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((lerp(x0, x1, v.co.x + 0.5), lerp(y0, y1, v.co.y + 0.5), lerp(z0, z1, v.co.z + 0.5)))
            if taper:
                v.co = Vector(taper(v.co))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES", profile=0.5)
        self.bm(bm, mat, smooth=False)

    def prism(self, outline, lo, hi, mat, axis="x", bevel=0.05):
        """Extrude a 2D outline. axis x maps (a, b) to (y, z); y to (x, z); z to (x, y)."""
        bm = bmesh.new()

        def place(a, b, d):
            return {"x": (d, a, b), "y": (a, d, b), "z": (a, b, d)}[axis]

        lower = [bm.verts.new(place(a, b, lo)) for a, b in outline]
        upper = [bm.verts.new(place(a, b, hi)) for a, b in outline]
        bm.faces.new(lower)
        bm.faces.new(upper)
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bevel:
            sharp = [e for e in bm.edges if e.calc_face_angle(0) > 0.35]
            bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=1, affect="EDGES", profile=0.5, clamp_overlap=True)
        self.bm(bm, mat, smooth=False)

    def bm(self, bm, mat, smooth=True):
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.verts.index_update()
        ids = [self.v(v.co) for v in bm.verts]
        for f in bm.faces:
            self.f([ids[v.index] for v in f.verts], mat, smooth)
        bm.free()

    def ball(self, at, r, mat, sides=14, rings=9, mask=None):
        r = (r, r, r) if isinstance(r, (int, float)) else r
        rows = []
        for j in range(rings + 1):
            t = pi * j / rings
            rows.append([
                self.v((at[0] + r[0] * sin(t) * cos(i * TAU / sides), at[1] + r[1] * sin(t) * sin(i * TAU / sides), at[2] + r[2] * cos(t)), mask=mask)
                for i in range(sides if 0 < j < rings else 1)
            ] * (1 if 0 < j < rings else sides))
        self.grid(rows, mat, wrap=True, flip=True)

    def tube(self, path, radius, mat, sides=10, weight=None, caps=True, mask=None, shape=None):
        """Sweep a circle along points using parallel transport.

        radius, weight and mask may be functions of t in 0..1. shape(t, a)
        scales the radius around the ring.
        """
        pts = [Vector(p) for p in path]
        n = len(pts)
        rows, up = [], None
        fr = radius if callable(radius) else lambda t: radius
        for k, p in enumerate(pts):
            d = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
            if up is None:
                up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))
            up = (up - d * up.dot(d)).normalized()
            side = d.cross(up)
            t = k / (n - 1)
            row = []
            for i in range(sides):
                a = i * TAU / sides
                r = fr(t) * (shape(t, a) if shape else 1)
                row.append(self.v(
                    p + (side * cos(a) + up * sin(a)) * r,
                    weight(t) if callable(weight) else weight,
                    mask(t) if callable(mask) else mask,
                ))
            rows.append(row)
        self.grid(rows, mat, wrap=True, flip=True)
        if caps:
            self.cap(rows[0], mat, flip=False)
            self.cap(rows[-1], mat, flip=True)
        return rows

    def object(self, armature=None):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        for s in self.slots:
            me.materials.append(bpy.data.materials[s])
        me.polygons.foreach_set("material_index", self.mats)
        me.polygons.foreach_set("use_smooth", self.smooth)
        attr = me.attributes.new("mask", "FLOAT", "POINT")
        attr.data.foreach_set("value", self.masks)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY")
        flat = [f for f in bm.faces if f.calc_area() < 1e-7]
        bmesh.ops.delete(bm, geom=flat, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        # Large faces are split in an order that varies between runs.
        bm.verts.index_update()
        for i, f in enumerate(sorted(bm.faces, key=lambda f: sorted(v.index for v in f.verts))):
            f.index = i
        bm.faces.sort()
        bm.to_mesh(me)
        bm.free()
        if armature:
            # Deleting loose vertices above preserves order, so rebuild the
            # weights from positions rather than from stale indices.
            table = {tuple(round(c, 5) for c in v): w for v, w in zip(self.verts, self.weights)}
            if None in table.values():
                raise ValueError(f"{self.name}: vertices without a bone")
            for v in me.vertices:
                w = table[tuple(round(c, 5) for c in v.co)]
                w = {w: 1.0} if isinstance(w, str) else w
                total = sum(w.values())
                for bone, value in sorted(w.items(), key=lambda kv: (-kv[1], kv[0]))[:4]:
                    if value / total > 0.004:
                        g = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)
                        g.add([v.index], value / total, "REPLACE")
            ob.parent = armature
            ob.modifiers.new("rig", "ARMATURE").object = armature
        return ob


# --------------------------------------------------------------- materials


def rgb(h):
    """sRGB hex to linear."""
    c = [((h >> s) & 255) / 255 for s in (16, 8, 0)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


class Nodes:
    """Tiny wrapper that makes procedural node graphs readable."""

    def __init__(self, mat):
        self.t = mat.node_tree
        self.t.nodes.clear()

    def new(self, kind, inputs=None, **props):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.set(n.inputs[k], v)
        return n

    def set(self, socket, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, socket)
        elif socket.type == "RGBA" and not isinstance(v, (int, float)):
            socket.default_value = (*v[:3], 1)
        else:
            socket.default_value = v

    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.new("Math", operation=op, use_clamp=clamp)
        for s, v in zip(n.inputs, (a, b, c)):
            if v is not None:
                self.set(s, v)
        return n.outputs[0]

    def mix(self, t, a, b, mode="MIX"):
        n = self.new("Mix", data_type="RGBA", blend_type=mode, clamp_factor=True)
        for i, v in ((0, t), (6, a), (7, b)):
            self.set(n.inputs[i], v)
        return n.outputs[2]

    def ramp(self, x, a, b):
        n = self.new("MapRange", {"Value": x, "From Min": a, "From Max": b}, interpolation_type="SMOOTHSTEP")
        return n.outputs[0]

    @property
    def pos(self):
        # Bake in the rest pose: object coordinates are world coordinates.
        return self.new("NewGeometry").outputs["Position"]

    def scaled(self, v):
        return self.new("VectorMath", {0: self.pos, 1: v}, operation="MULTIPLY").outputs[0]

    def noise(self, scale, detail=4, vector=None, rough=0.55, distort=0.0):
        return self.new("TexNoise", {"Vector": vector or self.pos, "Scale": scale, "Detail": detail,
                                     "Roughness": rough, "Distortion": distort}).outputs[0]

    def cells(self, scale, feature="F1", vector=None, out="Distance", jitter=1.0):
        return self.new("TexVoronoi", {"Vector": vector or self.pos, "Scale": scale, "Randomness": jitter},
                        feature=feature).outputs[out]

    def attr(self, name="mask"):
        return self.new("Attribute", attribute_name=name).outputs["Fac"]

    def edges(self, radius):
        """1 along convex and concave creases, from the rounded normal."""
        soft = self.new("Bevel", {"Radius": radius}, samples=6).outputs[0]
        hard = self.new("NewGeometry").outputs["Normal"]
        d = self.new("VectorMath", {0: soft, 1: hard}, operation="DOT_PRODUCT").outputs["Value"]
        return self.ramp(self.math("SUBTRACT", 1.0, d), 0.01, 0.16)

    def cavity(self, distance):
        ao = self.new("AmbientOcclusion", {"Distance": distance}, samples=8, only_local=False).outputs["AO"]
        return self.math("SUBTRACT", 1.0, ao, clamp=True)


PAINT = {}


def material(name, color, rough=0.5, metal=0.0, vary=None, wear=None, grime=None, bump=None,
             glow=0.0, alpha=1.0, bevel=0.05, custom=None, scratch=0.0, grime_size=1.2):
    """Author one named slot. Every input is a constant or a procedural node.

    vary: (hex, noise scale, amount). wear: (hex, amount) on creases.
    grime: (hex, amount) in cavities. bump: [(height socket fn, distance)].
    custom(n, color, rough, height) may return replacements for all three.
    """
    slot = name.split(".")[-1]
    if slot not in SPEC["slots"]:
        raise ValueError(f"{name}: unknown material slot {slot}")
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n = Nodes(mat)
    c, r, h, m = rgb(color), rough, None, metal
    if vary:
        k = n.ramp(n.noise(vary[1], 5), 0.35, 0.68)
        c = n.mix(n.math("MULTIPLY", k, vary[2]), c, rgb(vary[0]))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(vary[1] * 2.7, 4), 0.5), 0.22))
    if custom:
        c, r, h = custom(n, c, r)
    if scratch:
        s = n.noise(1.0, 3, n.scaled((9, 1.2, 9)), 0.7)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.35, 0.7), scratch), c, n.mix(1.0, c, (0.62, 0.62, 0.62), "MULTIPLY"))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.3))
    if grime:
        g = n.ramp(n.math("ADD", n.cavity(grime_size), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.7), 0.5), 0.35)), 0.3, 0.85)
        g = n.math("MULTIPLY", g, grime[1])
        c = n.mix(g, c, rgb(grime[0]))
        r = n.math("ADD", r, n.math("MULTIPLY", g, 0.25))
    if wear:
        w = n.math("MULTIPLY", n.edges(bevel * 1.6), n.ramp(n.noise(3.1, 4), 0.38, 0.62))
        w = n.math("MULTIPLY", w, wear[1])
        c = n.mix(w, c, rgb(wear[0]))
    soft = n.new("Bevel", {"Radius": bevel}, samples=6).outputs[0] if bevel else None
    normal = soft
    if h is not None:
        socket, distance = h
        node = n.new("Bump", {"Height": socket, "Distance": distance, "Strength": 1.0})
        if soft:
            n.set(node.inputs["Normal"], soft)
        normal = node.outputs[0]
    PAINT[name] = dict(color=c, rough=r, metal=m, normal=normal, glow=glow, alpha=alpha, hex=color)
    return mat


def _emit(n, value):
    out = n.new("OutputMaterial")
    e = n.new("Emission", {"Strength": 1.0})
    if isinstance(value, (int, float)):
        value = (value,) * 3
    n.set(e.inputs["Color"], value)
    n.set(out.inputs["Surface"], e.outputs[0])
    out.is_active_output = True
    return out


class Existing(Nodes):
    def __init__(self, mat):
        self.t = mat.node_tree


def bake(objects, size, occlusion=2.5, margin=6):
    """Unwrap all objects into one atlas and bake the authored graphs."""
    used = sorted({s.material.name for o in objects for s in o.material_slots})
    for o in bpy.context.scene.objects:
        o.select_set(o in objects)
    bpy.context.view_layer.objects.active = objects[0]
    for o in objects:
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.2,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin / size)
    bpy.ops.object.mode_set(mode="OBJECT")

    images = {}

    def run(key, kind, value):
        img = bpy.data.images.new(f"{objects[0].name}-{key}", size, size, alpha=False)
        img.colorspace_settings.name = "sRGB" if key == "color" else "Non-Color"
        temp = []
        for name in used:
            mat = bpy.data.materials[name]
            n = Existing(mat)
            tex = n.new("TexImage", image=img)
            mat.node_tree.nodes.active = tex
            temp.append((mat, value(n, PAINT[name]), tex))
        bpy.ops.object.bake(type=kind, margin=margin, use_clear=True,
                            **({"normal_space": "TANGENT"} if kind == "NORMAL" else {}))
        for mat, out, tex in temp:
            mat.node_tree.nodes.remove(out)
            mat.node_tree.nodes.remove(tex)
        images[key] = img

    run("color", "EMIT", lambda n, p: _emit(n, p["color"]))

    def orm(n, p):
        ao = n.new("AmbientOcclusion", {"Distance": occlusion}, samples=16).outputs["AO"]
        both = n.new("CombineColor", {"Red": ao, "Green": p["rough"], "Blue": p["metal"]})
        return _emit(n, both.outputs[0])

    run("orm", "EMIT", orm)

    def shaded(n, p):
        out = n.new("OutputMaterial")
        b = n.new("BsdfDiffuse")
        if p["normal"]:
            n.set(b.inputs["Normal"], p["normal"])
        n.set(out.inputs["Surface"], b.outputs[0])
        out.is_active_output = True
        return out

    run("normal", "NORMAL", shaded)

    for name in used:
        publish(bpy.data.materials[name], PAINT[name], images)
    return images


def publish(mat, p, images):
    """Replace the authoring graph with the plain glTF material."""
    mat.use_backface_culling = True
    n = Nodes(mat)
    b = n.new("BsdfPrincipled")
    out = n.new("OutputMaterial")
    n.set(out.inputs["Surface"], b.outputs[0])
    if p["glow"]:
        b.inputs["Base Color"].default_value = (*rgb(p["hex"]), 1)
        b.inputs["Emission Color"].default_value = (*rgb(p["hex"]), 1)
        b.inputs["Emission Strength"].default_value = p["glow"]
        b.inputs["Roughness"].default_value = 0.4
        return
    color = n.new("TexImage", image=images["color"])
    orm = n.new("TexImage", image=images["orm"])
    nor = n.new("TexImage", image=images["normal"])
    split = n.new("SeparateColor", {"Color": orm.outputs[0]})
    n.set(b.inputs["Base Color"], color.outputs[0])
    n.set(b.inputs["Roughness"], split.outputs["Green"])
    n.set(b.inputs["Metallic"], split.outputs["Blue"])
    n.set(b.inputs["Normal"], n.new("NormalMap", {"Color": nor.outputs[0]}).outputs[0])
    group = bpy.data.node_groups.get("glTF Material Output")
    if not group:
        group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        group.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    g = n.t.nodes.new("ShaderNodeGroup")
    g.node_tree = group
    n.set(g.inputs["Occlusion"], split.outputs["Red"])
    if p["alpha"] < 1:
        b.inputs["Alpha"].default_value = p["alpha"]
        mat.surface_render_method = "BLENDED"


# --------------------------------------------------------- nodes and export


def socket(name, at, parent=None, aim=None, bone=None, up=(0, 0, 1)):
    """An attachment point. aim is its forward (glTF +Z) and up its glTF +Y."""
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.5
    bpy.context.scene.collection.objects.link(ob)
    m = Matrix.Translation(at)
    if aim:
        # Blender -Y becomes glTF +Z.
        y = -Vector(aim).normalized()
        z = (Vector(up) - y * y.dot(Vector(up))).normalized()
        m = m @ Matrix((y.cross(z), y, z)).transposed().to_4x4()
    if bone:
        ob.parent = parent
        ob.parent_type = "BONE"
        ob.parent_bone = bone
        bpy.context.view_layer.update()
        ob.matrix_world = m
    else:
        ob.parent = parent
        ob.matrix_world = m
    return ob


def place(ob, name, at=(0, 0, 0), turn=0.0, axis="Z"):
    """Another copy of a finished module. glTF stores it as a second node on
    the same mesh, so the copy costs no geometry and no texture."""
    copy = bpy.data.objects.new(name, ob.data)
    bpy.context.scene.collection.objects.link(copy)
    copy.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, axis)
    return copy


def rig(name, bones):
    """Build an armature from {bone: (parent, head, tail)}."""
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for b, (parent, head, tail) in bones.items():
        e = arm.data.edit_bones.new(b)
        e.head, e.tail = head, tail
        # One roll rule keeps every suit's bones identical.
        e.align_roll((0, -1, 0) if abs((Vector(tail) - Vector(head)).normalized().y) < 0.9 else (0, 0, 1))
        if parent:
            e.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in arm.pose.bones:
        p.rotation_mode = "QUATERNION"
    return arm


def clip(arm, name, keys, loop=True):
    """Key [(seconds, pose)]. A pose maps a bone to degrees (x, y, z) about the
    model axes, applied on top of its parent; "move" shifts the hips."""
    action = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = action
    fps = bpy.context.scene.render.fps
    last = {}
    for t, pose in keys:
        for p in arm.pose.bones:
            rest = p.bone.matrix_local.to_3x3()
            turn = pose.get(p.name, (0, 0, 0))
            r = Euler([math.radians(a) for a in turn]).to_matrix() if len(turn) == 3 else Matrix(turn[0])
            q = (rest.inverted() @ r @ rest).to_quaternion()
            if p.name in last and last[p.name].dot(q) < 0:
                q.negate()
            last[p.name] = q
            p.rotation_quaternion = q
            p.keyframe_insert("rotation_quaternion", frame=1 + t * fps)
            if p.name == "hips":
                p.location = rest.inverted() @ Vector(pose.get("move", (0, 0, 0)))
                p.keyframe_insert("location", frame=1 + t * fps)
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, action).name = name
    arm.animation_data.action = None
    for p in arm.pose.bones:
        p.matrix_basis = Matrix()
    return action


def digest(*paths):
    """Hash the scripts a model is built from, and the names they rely on."""
    names = [str(SPEC["format"]), *sorted(SPEC["slots"]), *(b for r in sorted(SPEC["rigs"]) for b in SPEC["rigs"][r])]
    h = hashlib.sha256("\n".join(names).encode())
    for p in sorted({Path(__file__), *map(Path, paths)}, key=lambda p: p.name):
        h.update(p.name.encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def export(name, extras, sources):
    scene = bpy.context.scene
    for k in list(scene.keys()):
        del scene[k]
    paths = [ROOT / "source" / s for s in sources]
    scene["openapoc"] = {
        "format": SPEC["format"], "id": name, "blender": bpy.app.version_string,
        "sources": sorted(["kit.py", *sources]), "digest": digest(*paths), **extras,
    }
    scene.name = name
    path = ROOT / "glb" / f"{name}.glb"
    path.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", export_yup=True, export_extras=True,
        export_apply=False, export_image_format="JPEG", export_jpeg_quality=90,
        export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
        export_optimize_animation_size=True, export_skins=True, export_def_bones=False,
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_cameras=False, export_lights=False, export_copyright="Authored for OpenApoc. No original game art.",
    )
    drawn = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH")
    stored = sum(len(d.polygons) for d in {o.data for o in scene.objects if o.type == "MESH"})
    print(f"BUILT {name}: {drawn} triangles ({stored} stored), {path.stat().st_size / 1024:.0f} KiB")
