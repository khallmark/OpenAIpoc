"""Shared by the creatures: motion that is solved for every frame, and helpers
to paint living skin.

A clip is a function of time. It returns loose numbers such as a body height
or the place of a foot; a solver turns those into bones. Feet are given in the
world, so they stay planted while the body moves over them."""

from mathutils import Quaternion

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


def act(arm, name, seconds, pose, loop=False):
    """Bake a clip. pose(x) takes the phase 0 to 1 of a loop, or the seconds of
    a single action, and maps a bone to a turn or to a dict of turn, move and
    size. All three are given along the model axes."""
    action = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = action
    fps = bpy.context.scene.render.fps
    n = max(1, round(seconds * fps))
    last = {}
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

    def done(self, depth):
        return self.c, self.r, (self.h, depth)
