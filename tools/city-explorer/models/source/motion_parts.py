"""Clips for creatures on their own skeleton: key poses with timing, planted
feet, trailing parts and a floor that nothing sinks through."""

from kit import *
import numpy as np


def _slopes(t, v, loop):
    """Tangents that never overshoot a key, so a held pose stays still."""
    n, step = len(t), [b - a for a, b in zip(t, t[1:])]
    d = [(b - a) / h for a, b, h in zip(v, v[1:], step)]
    out = []
    for k in range(n):
        if 0 < k < n - 1:
            a, b, h, g = d[k - 1], d[k], step[k - 1], step[k]
        elif loop:
            a, b, h, g = d[-1], d[0], step[-1], step[0]
        else:
            out.append(0.0)
            continue
        out.append(0.0 if a * b <= 0 else 3 * (h + g) / ((2 * g + h) / a + (g + 2 * h) / b))
    return out


def _at(t, v, m, x):
    k = max(0, min(len(t) - 2, next((i for i, q in enumerate(t) if q > x), len(t)) - 1))
    h = t[k + 1] - t[k]
    s = max(0.0, min(1.0, (x - t[k]) / h))
    return (1 + 2 * s) * (1 - s) ** 2 * v[k] + s * (1 - s) ** 2 * h * m[k] + s * s * (3 - 2 * s) * v[k + 1] + s * s * (s - 1) * h * m[k + 1]


def swap(pose):
    """The same pose with left and right exchanged."""
    out = {}
    for name, v in pose.items():
        name = name[:-1] + {"l": "r", "r": "l"}[name[-1]] if name[-2:] in ("_l", "_r") else name
        kind = name.split(":")[-1].split("_")[0]
        out[name] = v if isinstance(v, (int, float)) else (-v[0], *v[1:]) if kind in ("move", "ankle") else (v[0], -v[1], -v[2])
    return out


def pair(**parts):
    """{left and right} from poses given for the left side."""
    left = {f"{k}_l": v for k, v in parts.items()}
    return {**left, **swap(left)}


class Motion:
    """Writes clips for one armature.

    A pose maps a bone to degrees (x, y, z) about the model axes, on top of its
    parent. Other names: "move" shifts the hips; "move:bone" shifts and
    "size:bone" scales another bone; "ankle_l" is (x, y, z, pitch) from the
    rest position. While legs is on, knees bend so that each foot stays where
    its ankle key puts it, whatever the hips do."""

    def __init__(self, arm, mesh, bones, hips="hips", legs=("thigh", "shin", "foot")):
        self.arm, self.hips, self.legs = arm, hips, legs
        self.names, self.up = list(bones), {b: p for b, (p, _, _) in bones.items()}
        self.head = {b: Vector(h) for b, (_, h, _) in bones.items()}
        index = {b: i for i, b in enumerate(self.names)}
        self.points = np.array([tuple(v) for v in mesh.verts])
        self.share = np.zeros((len(mesh.verts), len(self.names)))
        for k, w in enumerate(mesh.weights):
            for b, x in ({w: 1.0} if isinstance(w, str) else w).items():
                self.share[k, index[b]] = x
        self.share /= self.share.sum(1, keepdims=True)

    def solve(self, turn, move, size):
        world = {}
        for b in self.names:
            a, t = world[self.up[b]] if self.up[b] else (Matrix.Identity(3), Vector())
            r = a @ turn.get(b, Matrix.Identity(3)) * size.get(b, 1.0)
            world[b] = r, a @ (self.head[b] + move.get(b, Vector())) + t - r @ self.head[b]
        return world

    def low(self, world, only=None):
        z = sum(self.share[:, i] * (self.points @ np.array(world[b][0][2]) + world[b][1].z) for i, b in enumerate(self.names))
        return float(z[only].min() if only is not None else z.min())

    def bend(self, turn, move, size, side, goal, pitch):
        """Point thigh and shin so that the ankle reaches its goal."""
        a, b, c = (f"{n}_{side}" for n in self.legs)
        ha, hb, hc = self.head[a], self.head[b], self.head[c]
        base = self.solve({k: v for k, v in turn.items() if k not in (a, b, c)}, move, size)
        up, t = base[self.up[a]]
        hip, k1, k2 = up @ ha + t, (hb - ha).length, (hc - hb).length
        way = goal - hip
        far = min(way.length, (k1 + k2) * 0.9995)
        self.short = max(self.short, way.length - far)
        way.normalize()
        front = up @ Vector((0, -1, 0))
        front = (front - way * front.dot(way)).normalized()
        along = (k1 * k1 - k2 * k2 + far * far) / (2 * far)
        knee = hip + way * along + front * math.sqrt(max(0, k1 * k1 - along * along))

        def frame(d, n):
            d = d.normalized()
            n = (n - d * n.dot(d)).normalized()
            return Matrix((d, n, d.cross(n))).transposed()
        side_axis = front.cross(way)
        thigh = frame(knee - hip, side_axis) @ frame(hb - ha, Vector((1, 0, 0))).transposed()
        shin = frame(hip + way * far - knee, side_axis) @ frame(hc - hb, Vector((1, 0, 0))).transposed()
        turn[a], turn[b] = up.transposed() @ thigh, thigh.transposed() @ shin
        turn[c] = shin.transposed() @ Euler((math.radians(pitch), 0, 0)).to_matrix()

    def play(self, name, keys, loop=False, legs=True, lag={}, floor="above"):
        """Key [(seconds, pose)]. lag delays bones by seconds, so they trail.

        floor "above" lifts the body only where it would sink into the ground;
        "rest" keeps its lowest point on the ground."""
        times = [t for t, _ in keys]
        if loop and keys[0][1] is not keys[-1][1]:
            raise ValueError(f"{name}: a loop ends on its first pose")
        parts = sorted({k for _, p in keys for k in p})
        curves = {}
        for part in parts:
            n = next(len(p[part]) if hasattr(p[part], "__len__") else 0 for _, p in keys if part in p)
            zero = 1.0 if part.startswith("size:") else (0.0,) * n
            rows = [p.get(part, zero) for _, p in keys]
            rows = [(r,) for r in rows] if n == 0 else rows
            curves[part] = [(list(c), _slopes(times, c, loop)) for c in zip(*rows)]
        fps, end = bpy.context.scene.render.fps, times[-1]
        count = max(1, round(end * fps))
        action = bpy.data.actions.new(name)
        self.arm.animation_data_create()
        self.arm.animation_data.action = action
        moving = {self.hips} | {p.split(":")[1] for p in parts if p.startswith("move:")}
        scaled = {p.split(":")[1] for p in parts if p.startswith("size:")}
        rest = {b: self.arm.pose.bones[b].bone.matrix_local.to_3x3() for b in self.names}
        soles = {s: np.nonzero(self.share[:, self.names.index(f"{self.legs[2]}_{s}")] > 0.5)[0] for s in "lr"} if legs else {}
        last, self.short, deep = {}, 0.0, 0.0
        for f in range(count + 1):
            now = end * f / count

            def value(part):
                x = now - lag.get(part.split(":")[-1], 0.0)
                x = x % end if loop and x != end else max(0.0, x)
                return [_at(times, v, m, x) for v, m in curves[part]]
            turn, move, size, ankle = {}, {}, {}, {}
            for part in parts:
                v = value(part)
                if part == "move":
                    move[self.hips] = Vector(v)
                elif part.startswith("move:"):
                    move[part[5:]] = Vector(v)
                elif part.startswith("size:"):
                    size[part[5:]] = v[0]
                elif part.startswith("ankle_"):
                    ankle[part[-1]] = v
                else:
                    turn[part] = Euler([math.radians(a) for a in v]).to_matrix()
            for _ in range(3):
                for s in soles:
                    x, y, z, pitch = ankle.setdefault(s, [0.0, 0.0, 0.0, 0.0])
                    self.bend(turn, move, size, s, self.head[f"{self.legs[2]}_{s}"] + Vector((x, y, z)), pitch)
                world = self.solve(turn, move, size)
                for s in soles:
                    ankle[s][2] += max(0.0, -self.low(world, soles[s]))
                low = self.low(world)
                if floor == "rest" or low < 0:
                    move[self.hips] = move.get(self.hips, Vector()) + Vector((0, 0, -low))
            deep = min(deep, self.low(self.solve(turn, move, size)))
            for b in self.names:
                p, r = self.arm.pose.bones[b], rest[b]
                q = (r.inverted() @ turn.get(b, Matrix.Identity(3)) @ r).to_quaternion()
                if b in last and last[b].dot(q) < 0:
                    q.negate()
                last[b] = q
                p.rotation_quaternion = q
                p.keyframe_insert("rotation_quaternion", frame=1 + f)
                if b in moving:
                    p.location = r.inverted() @ move.get(b, Vector())
                    p.keyframe_insert("location", frame=1 + f)
                if b in scaled:
                    p.scale = (size[b],) * 3
                    p.keyframe_insert("scale", frame=1 + f)
        print(f"CLIP {name}: {end:.2f} s, legs short by {self.short:.2f}, deepest {deep:.2f}")
        track = self.arm.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action).name = name
        self.arm.animation_data.action = None
        for p in self.arm.pose.bones:
            p.matrix_basis = Matrix()
