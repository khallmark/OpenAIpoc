"""Shared by the creatures: motion that is solved for every frame, and helpers
to paint living skin.

A clip is a function of time. It returns loose numbers such as a body height
or the place of a foot; a solver turns those into bones. Feet are given in the
world, so they stay planted while the body moves over them."""

import heapq

from mathutils import Quaternion

import numpy as np

from kit import *

EASE = {
    "s": lambda x: x * x * (3 - 2 * x),  # start and stop softly
    "i": lambda x: x * x,  # fall: gathers speed
    "o": lambda x: 1 - (1 - x) ** 2.4,  # thrown: spends its speed
    "l": lambda x: x,
    "b": lambda x: 1 - math.exp(-5.5 * x) * cos(8.5 * x) * (1 - x),  # overshoots, then settles
}


def track(keys, lag=None, base=None):
    """Interpolate [(seconds, ease, {name: value}), ...]. A name that a key
    leaves out passes smoothly over it. lag delays single names, so loose
    parts follow the body. Returns a function of the time."""
    table = {k: [(keys[0][0], "l", v)] for k, v in (base or {}).items()}
    for t, ease, values in keys:
        for k, v in values.items():
            row = table.setdefault(k, [])
            if row and row[-1][0] >= t:
                row.pop()
            row.append((t, ease, v))

    def mix(a, b, x):
        return tuple(lerp(p, q, x) for p, q in zip(a, b)) if isinstance(a, tuple) else lerp(a, b, x)

    def at(t):
        out = {}
        for k, row in table.items():
            u = t - (lag or {}).get(k, 0)
            value = row[-1][2] if u >= row[-1][0] else row[0][2]
            for (t0, _, a), (t1, ease, b) in zip(row, row[1:]):
                if t0 <= u < t1:
                    value = mix(a, b, EASE[ease]((u - t0) / (t1 - t0)))
            out[k] = value
        return out
    return at


def rotation(turn):
    if isinstance(turn, Quaternion):
        return turn.to_matrix()
    if isinstance(turn, Matrix):
        return turn.to_3x3()
    return Euler([math.radians(a) for a in turn]).to_matrix()


def carry(bones, name, turn=(0, 0, 0), move=(0, 0, 0), parent=None):
    """Where a posed bone takes points of the rest pose."""
    head = Vector(bones[name][1])
    m = Matrix.Translation(head + Vector(move)) @ rotation(turn).to_4x4() @ Matrix.Translation(-head)
    return parent @ m if parent else m


def turn_to(rest, want):
    """The smallest rotation from one direction to another."""
    return Vector(rest).normalized().rotation_difference(Vector(want).normalized())


def reach(bones, upper, lower, target, bend, body=None):
    """Turns that put the tip of a two-bone limb on a point of the world, with
    the joint towards bend. body says where the parent of the limb now is."""
    back = body.inverted() if body else Matrix()
    hip, knee, tip = Vector(bones[upper][1]), Vector(bones[lower][1]), Vector(bones[lower][2])
    a, b = (knee - hip).length, (tip - knee).length
    d = back @ Vector(target) - hip
    far = min(max(d.length, abs(a - b) + 1e-3), a + b - 1e-3)
    d.normalize()
    side = back.to_3x3() @ Vector(bend)
    side = (side - d * d.dot(side)).normalized()
    x = (a * a - b * b + far * far) / (2 * far)
    joint = hip + d * x + side * math.sqrt(max(0, a * a - x * x))
    first = turn_to(knee - hip, joint - hip)
    second = turn_to(tip - knee, hip + d * far - joint)
    return {upper: first, lower: first.inverted() @ second}


def sunk(arm):
    """Returns a function that tells how far the skin, as now posed, dips
    below the ground. It is worked out here because reading it back from the
    scene would first replace the pose by the keys already set."""
    parts, order = [], [b.name for b in arm.data.bones]
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or not any(k.type == "ARMATURE" and k.object == arm for k in ob.modifiers):
            continue
        names = {g.index: order.index(g.name) for g in ob.vertex_groups if g.name in order}
        p, w = np.ones((len(ob.data.vertices), 4)), np.zeros((len(ob.data.vertices), len(order)))
        for v in ob.data.vertices:
            p[v.index, :3] = v.co
            for g in v.groups:
                if g.group in names:
                    w[v.index, names[g.group]] += g.weight
        parts.append((p, w / np.maximum(w.sum(1, keepdims=True), 1e-9)))

    def low():
        at = {}
        for b in arm.data.bones:  # parents come before their children
            q = arm.pose.bones[b.name]
            rest = b.matrix_local if not b.parent else b.parent.matrix_local.inverted() @ b.matrix_local
            at[b.name] = (at[b.parent.name] if b.parent else Matrix()) @ rest @ Matrix.LocRotScale(q.location, q.rotation_quaternion, q.scale)
        rows = np.array([(at[n] @ arm.data.bones[n].matrix_local.inverted())[2][:] for n in order])
        return max(0.0, -min(float(((p @ rows.T) * w).sum(1).min()) for p, w in parts)) if parts else 0.0
    return low


def act(arm, name, seconds, pose, loop=False):
    """Bake a clip. pose(x) takes the phase 0 to 1 of a loop, or the seconds of
    a single action, and maps a bone to a turn or to a dict of turn, move and
    size. All three are given along the model axes. Whatever would sink into
    the ground lifts the whole body until it rests on it."""
    action = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = action
    fps = bpy.context.scene.render.fps
    n = max(1, round(seconds * fps))
    last, low = {}, sunk(arm)
    for i in range(n + 1):
        now = pose((i % n) / n if loop else i / fps)
        for p in arm.pose.bones:
            v = now.get(p.name, {})
            v = v if isinstance(v, dict) else {"turn": v}
            rest = p.bone.matrix_local.to_3x3()
            q = (rest.inverted() @ rotation(v.get("turn", (0, 0, 0))) @ rest).to_quaternion()
            if p.name in last and last[p.name].dot(q) < 0:
                q.negate()
            last[p.name] = q
            p.rotation_quaternion = q
            p.location = rest.inverted() @ Vector(v.get("move", (0, 0, 0)))
            size = Vector(v.get("size", (1, 1, 1)))
            p.scale = [sum(rest[r][c] ** 2 * size[r] for r in range(3)) for c in range(3)]
        root = arm.pose.bones["root"]
        root.location += root.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, low()))
        for p in arm.pose.bones:
            for path in ("location", "rotation_quaternion", "scale"):
                p.keyframe_insert(path, frame=i)
    track_ = arm.animation_data.nla_tracks.new()
    track_.name = name
    track_.strips.new(name, 0, action).name = name
    arm.animation_data.action = None
    for p in arm.pose.bones:
        p.matrix_basis = Matrix()


def hold(arm, name, pose):
    """A still pose, stored as the shortest possible clip."""
    act(arm, name, 1 / 24, lambda _: pose)


class Skin:
    """Layers for the custom function of material()."""

    def __init__(self, n, color, rough):
        self.n, self.c, self.r, self.h = n, color, rough, 0.0
        self.x, self.y, self.z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]

    def mul(self, *v):
        out = v[0]
        for k in v[1:]:
            out = self.n.math("MULTIPLY", out, k)
        return out

    def add(self, a, b):
        return self.n.math("ADD", a, b)

    def inv(self, a):
        return self.n.math("SUBTRACT", 1.0, a)

    def ramp(self, v, a, b):
        """0 at a and 1 at b, either way round."""
        return self.n.ramp(v, a, b) if a < b else self.inv(self.n.ramp(v, b, a))

    def blot(self, scale, lo, hi, rough=0.62, distort=0.0):
        return self.n.ramp(self.n.noise(scale, 5, rough=rough, distort=distort), lo, hi)

    def over(self, k, color, amount=1.0):
        self.c = self.n.mix(self.mul(k, amount), self.c, rgb(color) if isinstance(color, int) else color)

    def raise_(self, height, amount=1.0):
        self.h = self.add(self.h, self.mul(height, amount))

    def gloss(self, k, amount):
        self.r = self.add(self.r, self.mul(k, amount))

    def beads(self, scale, vector=None):
        """Rounded scales: 1 on top of each, 0 in the gaps."""
        return self.inv(self.n.cells(scale, vector=vector))

    def folds(self, value, count, wobble=1.5, scale=0.7, sharp=1.0):
        """Wrinkles that repeat along a value and wander a little."""
        w = self.n.math("SINE", self.add(self.mul(value, count), self.mul(self.n.noise(scale, 3), wobble * 6.0)))
        w = self.add(self.mul(w, 0.5), 0.5)
        return self.n.math("POWER", w, sharp) if sharp != 1 else w

    def near(self, points, inner, outer):
        """1 close to any of the points, 0 beyond outer."""
        out = None
        for p in points:
            d = self.n.new("VectorMath", {0: self.n.pos, 1: tuple(p)}, operation="DISTANCE").outputs["Value"]
            out = d if out is None else self.n.math("MINIMUM", out, d)
        return self.ramp(out, outer, inner)

    def aged(self, scale, shade, light, low=0.60, high=0.45):
        """Paint the light into the hide, as the game's plates do: gaps between
        the scales and undersides in shadow, warm tops on what faces up. scale
        comes from beads(). Colours painted after it stay as they are."""
        up = self.n.new("SeparateXYZ", {0: self.n.new("NewGeometry").outputs["Normal"]}).outputs[2]
        self.over(self.ramp(up, 0.25, -0.80), shade, low)
        self.over(self.ramp(scale, 0.58, 0.28), shade, 0.30)
        top = self.add(0.45, self.mul(self.ramp(scale, 0.50, 0.85), 0.55))
        self.over(self.mul(self.ramp(up, 0.05, 0.95), top, self.blot(0.6, 0.30, 0.66)), light, high)

    def scales(self, size, shade, light, dark=0.70, lit=0.45, where=None, depth=0.5, stretch=None):
        """The plates' tight hide: small scales of two sizes with a dark line
        round each, broken by fine creases. Paint it last, so that it shows
        through every colour. size is the number of scales in a unit; stretch
        above 1 along an axis flattens them into wrinkles across that axis."""
        n = self.n
        drift = n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": 1.1, "Detail": 2.0}).outputs[1], 1: (3.0 / size,) * 3}, operation="MULTIPLY").outputs[0]
        at = n.new("VectorMath", {0: n.pos, 1: drift}, operation="ADD").outputs[0]
        if stretch:
            at = n.new("VectorMath", {0: at, 1: stretch}, operation="MULTIPLY").outputs[0]
        big, small = n.cells(size * 0.55, "DISTANCE_TO_EDGE", at), n.cells(size, "DISTANCE_TO_EDGE", at)
        mix = self.blot(0.07 * size, 0.42, 0.58)
        gap = n.math("MAXIMUM", self.mul(self.ramp(big, 0.10, 0.02), mix), self.mul(self.ramp(small, 0.15, 0.03), self.inv(self.mul(mix, 0.6))))
        line = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(size * 0.16, 4, vector=at, rough=0.6), 0.5))
        gap = n.math("MAXIMUM", gap, self.ramp(line, 0.022, 0.004))
        top = self.mul(self.ramp(small, 0.14, 0.36), self.blot(0.12 * size, 0.34, 0.62))
        if where is not None:
            gap, top = self.mul(gap, where), self.mul(top, where)
        self.c = n.mix(1.0, self.c, (1.28, 1.28, 1.28), "MULTIPLY")  # makes up for the dark lines
        self.over(gap, shade, dark)
        self.c = n.mix(self.mul(top, lit), self.c, rgb(light), "SOFT_LIGHT")
        self.raise_(gap, -depth)
        self.raise_(top, depth * 0.5)
        self.gloss(gap, 0.25)
        self.gloss(top, -0.06)

    def done(self, depth):
        return self.c, self.r, (self.h, depth)


# --------------------------------------------------------------- unwrapping


def charts(me, bend):
    """Seams that cut a creature into few, broad patches. The kit's projection
    splits a lumpy hide into hundreds of single faces, and the border round
    each one uses up the texture. Here every face starts alone and the two
    neighbours that stay flattest and roundest together are joined, until no
    pair can be. bend gives, for each face, how much of its patch must face
    one way: 1 is flat and 0.64 is half a pipe. A limb keeps its own patches,
    since it faces away from the body it grows out of. Returns the patch of
    each face."""
    count = len(me.polygons)
    area = [max(f.area, 1e-9) for f in me.polygons]
    face = [np.array(f.normal) * a for f, a in zip(me.polygons, area)]
    sides = {}
    for f in me.polygons:
        for k in f.edge_keys:
            sides.setdefault(k, []).append(f.index)
    size = lambda k: (me.vertices[k[0]].co - me.vertices[k[1]].co).length
    rim = [0.0] * count
    near = [{} for _ in range(count)]
    for k, fs in sides.items():
        for f in fs:
            rim[f] += size(k)
        if len(fs) == 2:
            a, b = fs
            near[a][b] = near[b][a] = near[a].get(b, 0.0) + size(k)
    age, into, bend = [0] * count, list(range(count)), list(bend)
    speck = 4 * sum(area) / count

    def offer(a, b):
        both, whole, less = face[a] + face[b], area[a] + area[b], min(area[a], area[b])
        way = float(np.linalg.norm(both))
        if way < max(bend[a], bend[b]) * whole:
            return
        if less > speck and min(float(face[k] @ both) / float(np.linalg.norm(face[k])) for k in (a, b)) < 0.35 * way:
            return
        turn = (float(np.linalg.norm(face[a])) + float(np.linalg.norm(face[b])) - way) / less
        edge = rim[a] + rim[b] - 2 * near[a][b]
        heapq.heappush(heap, (turn + 0.012 * edge * edge / whole, a, b, age[a], age[b]))

    heap = []
    for a in range(count):
        for b in sorted(near[a]):
            if a < b:
                offer(a, b)
    while heap:
        _, a, b, i, j = heapq.heappop(heap)
        if age[a] != i or age[b] != j:
            continue
        rim[a] += rim[b] - 2 * near[a][b]
        area[a] += area[b]
        bend[a] = max(bend[a], bend[b])
        face[a] = face[a] + face[b]
        into[b] = a
        age[a] += 1
        age[b] = -1
        for c, v in near[b].items():
            del near[c][b]
            if c != a:
                near[a][c] = near[c][a] = near[a].get(c, 0.0) + v
        near[b] = {}
        for c in sorted(near[a]):
            offer(min(a, c), max(a, c))

    def top(f):
        while into[f] != f:
            f = into[f]
        return f

    out = [top(f) for f in range(count)]
    for e in me.edges:
        e.use_seam = len({out[f] for f in sides.get(e.key, ())}) > 1
    return out


def squeezed(me, patch):
    """The patches that lie badly: a twentieth of the skin turned over or with
    less than 60 percent of the usual paint along each side, or a part that
    lies over another part of the same patch."""
    uv = me.uv_layers[0].data
    drawn, real, poor, flat = [], {}, {}, []
    for f in me.polygons:
        q = [uv[i].uv for i in f.loop_indices]
        drawn.append(sum(a.x * b.y - b.x * a.y for a, b in zip(q, q[1:] + q[:1])) / 2)
        flat += [(patch[f.index], q[0], b, c) for b, c in zip(q[1:], q[2:])]
    usual = sum(map(abs, drawn)) / sum(f.area for f in me.polygons)
    for f, d in zip(me.polygons, drawn):
        k = patch[f.index]
        real[k] = real.get(k, 0.0) + f.area
        poor[k] = poor.get(k, 0.0) + (f.area if d < 0.36 * usual * f.area else 0.0)
    # Lay a grid over the texture and look for points that a patch covers twice.
    step, seen = math.sqrt(sum(map(abs, drawn)) / 400000), []
    for k, a, b, c in flat:
        a, b, c = (np.array(v) / step for v in (a, b, c))
        whole = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(whole) < 1e-9:
            continue
        lo, hi = np.ceil(np.minimum(np.minimum(a, b), c)), np.floor(np.maximum(np.maximum(a, b), c))
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / whole
        v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / whole
        inside = (u > 0.01) & (v > 0.01) & (u + v < 0.99)
        seen.append(np.stack([np.full(inside.sum(), k), x[inside], y[inside]], 1).astype(np.int64))
    spots, count = np.unique(np.concatenate(seen), axis=0, return_counts=True)
    twice, much = np.unique(spots[count > 1, 0], return_counts=True)
    return {k for k in real if poor[k] > 0.05 * real[k]} | {int(k) for k, n in zip(twice, much) if n > 6}


def bake_hide(ob, size, occlusion):
    """The kit's bake, on patches from charts(). The kit unwraps only what is
    in view, so the finished layout is hidden from it."""
    me = ob.data
    bpy.context.view_layer.objects.active = ob
    me.uv_layers.new(name="UVMap")
    bend = [0.55] * len(me.polygons)
    for _ in range(10):
        patch = charts(me, bend)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode="OBJECT")
        bad = squeezed(me, patch)
        if not bad:
            break
        bend = [min(0.97, b + 0.10) if k in bad else b for b, k in zip(bend, patch)]  # cut those finer
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=4 / size, shape_method="CONCAVE")
    bpy.ops.mesh.hide(unselected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bake([ob], size, occlusion=occlusion, margin=4)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.reveal()
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers.remove(me.uv_layers[1])  # the kit's empty layer
