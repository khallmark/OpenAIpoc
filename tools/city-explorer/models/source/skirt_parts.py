"""Skirts that move like cloth.

A Skirt hangs a ring of bone chains, skirt_<column>_<row>, from the hips. For
each clip a person without a weapon can play, it lets the cloth swing, sag and
rest on the moving legs, and stores the result as rotations of those bones in
the model's own file. stage.js joins them to the shared clip of the same name.
The motion is worked out here, not in the viewer, so that any moment of a clip
always looks the same, whatever was shown before it."""

import json
import struct

import numpy as np

from mathutils import Quaternion

from humanoid_clips import CLIPS, RUN, STEP, WALK, Body
from humanoid_parts import *

COLUMNS, ROWS = 12, 3
SUB = 4  # Steps of the cloth for each frame of a clip.
GRAVITY = 147.0  # A metre is about 15 units.
SWING = (0.0, 3.0, 2.1, 1.6)  # Swings each second, from the waist to the hem.
FOLD = 0.7  # Cosine of the sharpest bend between two bones of a chain.
ONCE = ("fall", "get_up", "jump", "land", "throw", "stand_to_kneel", "kneel_to_", "prone_to_")
HELD = ("aim", "fire", "raise", "lower")  # The legs stand still, unless they kneel or lie.


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)


def loops(name):
    return name == "jump_air" or not name.startswith(ONCE)


def wind(name, seconds):
    """Air that meets a person who walks on the spot, for each second."""
    for start, way in (("walk_back", (0, -WALK * 0.6)), ("walk", (0, WALK)), ("run", (0, RUN)), ("strafe_left", (-WALK * 0.4, 0)), ("strafe_right", (WALK * 0.4, 0))):
        if name.startswith(start):
            return np.array([*way, 0.0]) / seconds
    return np.zeros(3)


class Skirt:
    def __init__(self, fn, heights, leg=1.0):
        """fn(u, z) is the cloth at rest, heights the joints of a chain from
        the waist to the hem, and leg the radius of a thigh and the cloth on
        it."""
        self.fn, self.zs, self.leg = fn, heights, leg
        self.rest = np.array([[tuple(fn(360 * c / COLUMNS, z)) for z in heights] for c in range(COLUMNS)])
        # More room in front and behind, where a thigh swings between chains.
        self.room = np.array([leg * (1 + 0.28 * abs(cos(TAU * c / COLUMNS))) for c in range(COLUMNS)])[:, None, None]
        self.away = np.array([(sin(TAU * c / COLUMNS), -cos(TAU * c / COLUMNS), 0.0) for c in range(COLUMNS)])

    def bone(self, c, r):
        return f"skirt_{c % COLUMNS:02d}_{r}"

    def hang(self, arm):
        """Add the bones to a finished skeleton and work out the clips."""
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for c in range(COLUMNS):
            for r in range(ROWS):
                e = arm.data.edit_bones.new(self.bone(c, r))
                e.head, e.tail = self.rest[c][r], self.rest[c][r + 1]
                e.align_roll((0, 0, 1) if abs((e.tail - e.head).normalized().z) < 0.9 else (0, -1, 0))
                e.parent = arm.data.edit_bones[self.bone(c, r - 1) if r else "hips"]
        bpy.ops.object.mode_set(mode="OBJECT")
        body = Body(arm)
        self.clips = {n: self.swing(body, n, *CLIPS[n]) for n in sorted(CLIPS) if not n.endswith("_handed") and (not n.startswith(HELD) or "kneel" in n or "prone" in n)}

    def weight(self, p):
        """Weights of a point of the skirt, or of the bodice above it."""
        zs = self.zs
        above = trunk_weight(p.z)
        above = {above: 1.0} if isinstance(above, str) else dict(above)
        if p.z > zs[0] + 0.6:
            return above
        t = next((r + (zs[r] - p.z) / (zs[r] - zs[r + 1]) for r in range(ROWS) if p.z >= zs[r + 1]), ROWS)
        t = max(0.0, t)
        r = min(ROWS - 1, int(t))
        f = t - r
        k = 0.5 * smoothstep(0.35, 0.0, f)
        rows = {r: 1 - k}
        if r:
            rows[r - 1] = k
        else:
            k = 0.5 * smoothstep(0.35, 0.0, f) + 0.5 * max(0.0, (p.z - zs[0]) / 0.6)
            rows[r] = 1 - k
        if f > 0.65 and r < ROWS - 1:
            q = 0.5 * smoothstep(0.65, 1.0, f)
            rows = {r: 1 - q, r + 1: q}
        a = math.atan2(p.x, -(p.y - self.fn(0, p.z).lerp(self.fn(180, p.z), 0.5).y)) % TAU
        turn_ = [math.atan2(q[1][0], -(q[1][1] - (self.rest[0][1][1] + self.rest[COLUMNS // 2][1][1]) / 2)) % TAU for q in self.rest] + [TAU]
        c = next(i for i in range(COLUMNS) if a <= turn_[i + 1] + 1e-9)
        s = (a - turn_[c]) / (turn_[c + 1] - turn_[c])
        out = {}
        for row, w in rows.items():
            for col, q in ((c, 1 - s), (c + 1, s)):
                out[self.bone(col, row)] = out.get(self.bone(col, row), 0) + w * q
        if not r and k > 0:
            for b, w in above.items():
                out[b] = out.get(b, 0) + w * k
        return {b: w for b, w in out.items() if w > 1e-3}

    # ------------------------------------------------------------- motion

    def swing(self, body, name, seconds, at):
        """Rotations of the bones about the model axes for every frame."""
        n = round(seconds / STEP)
        cycle = loops(name)
        frames = [self.stage(body, body.solve(at(k / n))) for k in range(n + 1)]
        air = wind(name, seconds)
        state = [frames[0][0].copy(), np.zeros_like(self.rest)]
        shapes = []
        if cycle:
            for lap in range(max(2, math.ceil(2.5 / seconds))):
                shapes = [state[0].copy()]
                for a, b in zip(frames, frames[1:]):
                    self.step(state, a, b, air)
                    shapes.append(state[0].copy())
            # Close the loop exactly.
            gap = shapes[0] - shapes[-1]
            shapes = [s + gap * smoothstep(0.7, 1.0, k / n) for k, s in enumerate(shapes)]
        else:
            for _ in range(48):
                self.step(state, frames[0], frames[0], air)
            shapes = [state[0].copy()]
            for a, b in zip(frames, frames[1:]):
                self.step(state, a, b, air)
                shapes.append(state[0].copy())
            # End at rest, where the next clip begins.
            for _ in range(48):
                self.step(state, frames[-1], frames[-1], air)
            shapes = [s + (state[0] - shapes[-1]) * smoothstep(0.55, 1.0, k / n) for k, s in enumerate(shapes)]
        every = [k for k in range(n + 1) if k % 2 == 0 or k == n]
        return [k * STEP for k in every], [self.turns(shapes[k], frames[k][2]) for k in every]

    def stage(self, body, pose):
        """Where the hips carry the resting cloth, and the bones of the legs."""
        world, head = {}, {}
        for b in ("root", "hips", "thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r"):
            up = body.up[b]
            base = world[up] if up else Matrix.Identity(3)
            head[b] = head[up] + base @ (body.at[b] - body.at[up]) if up else body.at[b].copy()
            if b == "hips":
                head[b] = head[b] + Vector(pose["move"])
            world[b] = base @ pose[b][0]
        turn_ = np.array(world["hips"])
        goal = (self.rest - np.array(body.at["hips"])) @ turn_.T + np.array(head["hips"])
        legs = np.array([[head[f"{a}_{s}"], head[f"{b}_{s}"]] for s in "lr" for a, b in (("thigh", "shin"), ("shin", "foot"))])
        # A chain lies along a thigh that swings towards it.
        for c in range(COLUMNS):
            bend = np.zeros(3)
            for s, sign in (("l", 1), ("r", -1)):
                way = np.array((head[f"shin_{s}"] - head[f"thigh_{s}"]).normalized())
                bend += smoothstep(-1.0, 1.0, sign * self.rest[c][0][0]) * smoothstep(0.15, 0.75, float((turn_ @ self.away[c]) @ way)) * way
            k = np.linalg.norm(bend)
            line = np.diff(goal[c], axis=0)
            long = np.linalg.norm(line, axis=1, keepdims=True)
            line = line / long * (1 - k) + bend
            line *= long / np.linalg.norm(line, axis=1, keepdims=True)
            goal[c][1:] = goal[c][0] + np.cumsum(line, axis=0)
        # Which way is out for each chain, on each thigh as it turns.
        away = np.array([self.away @ np.array(world[f"thigh_{s}"]).T for s in "lr"])
        return goal, legs, turn_, away

    def step(self, state, a, b, air):
        x, v = state
        dt = STEP / SUB
        w = np.array(SWING)[None, :, None] * TAU
        down = np.array([0, 0, -1.0])
        for i in range(1, SUB + 1):
            q = i / SUB
            goal, legs, hips, away = (p + (r - p) * q for p, r in zip(a, b))
            moving = (b[0] - a[0]) / STEP
            # At rest the cloth hangs in balance; only a change of what is down
            # for the hips pulls on it.
            pull = GRAVITY * 0.8 * (down - hips @ down)
            force = w * w * (goal - x) - 0.44 * w * (v - moving) + pull + 1.6 * (air - v * 0.25)
            before = x.copy()
            v = v + force * dt
            x = x + v * dt
            free = x.copy()
            for _ in range(4):
                x[:, 0] = goal[:, 0]
                self.keep(x)
                self.push(x, legs, away)
            # Bones only turn, so in the end each chain must have its true
            # length: settle it joint by joint from the waist down.
            x[:, 0] = goal[:, 0]
            for r in range(1, ROWS + 1):
                long = np.linalg.norm(self.rest[:, r] - self.rest[:, r - 1], axis=1, keepdims=True)
                # Cloth resists a sharp fold, so it leans to its resting line.
                x[:, r] += 0.35 * (x[:, r - 1] + goal[:, r] - goal[:, r - 1] - x[:, r])
                for k in range(5):
                    if k:
                        self.push(x[:, r:r + 1], legs, away, x[:, r - 1:r], long[:, None])
                    d = unit(x[:, r] - x[:, r - 1])
                    if r > 1:
                        # Nor does it turn back under a knee: from one bone to
                        # the next it bends by 45 degrees at most.
                        way = unit(x[:, r - 1] - x[:, r - 2])
                        along = (d * way).sum(axis=1, keepdims=True)
                        d = np.where(along < FOLD, way * FOLD + unit(d - way * along) * math.sqrt(1 - FOLD * FOLD), d)
                    x[:, r] = x[:, r - 1] + d * long
            # Contact stops the cloth but does not throw it back.
            v = v + np.clip((x - free) / dt, -np.abs(v), np.abs(v)) + 0.25 * (moving - v) * (np.linalg.norm(x - free, axis=2, keepdims=True) > 0.05)
        state[0], state[1] = x, v

    def keep(self, x):
        """Chains keep their length; the ring between them may give a little."""
        for r in range(ROWS):
            d = x[:, r + 1] - x[:, r]
            long = np.linalg.norm(d, axis=1, keepdims=True)
            want = np.linalg.norm(self.rest[:, r + 1] - self.rest[:, r], axis=1, keepdims=True)
            x[:, r + 1] -= d * (1 - want / np.maximum(long, 1e-6))
        d = np.roll(x, -1, axis=0) - x
        long = np.linalg.norm(d, axis=2, keepdims=True)
        want = np.linalg.norm(np.roll(self.rest, -1, axis=0) - self.rest, axis=2, keepdims=True)
        fix = d * (1 - np.clip(long, want * 0.72, want * 1.10) / np.maximum(long, 1e-6)) * 0.4
        fix[:, 0] = 0
        x += fix
        x -= np.roll(fix, 1, axis=0)

    def push(self, x, legs, away, above=None, long=0):
        """Out of the legs and off the floor. With the joints above them given,
        the points rise from those no more than a chain can slope."""
        for k, (p, q) in enumerate(legs):
            line = q - p
            along = ((x - p) @ line) / (line @ line)
            t = np.clip(along, 0, 1)[..., None]
            out = x - (p + line * t)
            if k % 2:
                far = np.linalg.norm(out, axis=2, keepdims=True)
                x += out / np.maximum(far, 1e-6) * np.maximum(0, self.leg * 0.75 - far)
                continue
            # A chain stays on its own side of a thigh, however fast it moves:
            # the front of the skirt goes up with the knee and lies on it.
            n = away[k // 2] - ((away[k // 2] @ line) / (line @ line))[:, None] * line
            n = (n / np.linalg.norm(n, axis=1, keepdims=True))[:, None, :]
            high = (out * n).sum(axis=2, keepdims=True)
            beside = np.linalg.norm(out - n * high, axis=2, keepdims=True)
            need = self.room * (1.0 - 0.18 * t) * np.sqrt(np.maximum(0, 1 - (beside / (self.leg * 1.55)) ** 2))
            if above is not None:
                need = np.minimum(need, ((above - p - line * t) * n).sum(axis=2, keepdims=True) + 0.70 * long)
            here = (need > 0) & (along[..., None] > 0.02) & (along[..., None] < 1.1)
            x += n * np.where(here, np.maximum(0, need - high), 0)
        x[..., 2] = np.maximum(x[..., 2], 0.25)

    def turns(self, x, hips):
        out = {}
        for c in range(COLUMNS):
            base = Matrix(hips.tolist())
            for r in range(ROWS):
                was = base @ Vector(self.rest[c][r + 1] - self.rest[c][r])
                now = Vector(x[c][r + 1] - x[c][r])
                q = was.rotation_difference(now)
                world = q.to_matrix() @ base
                out[self.bone(c, r)] = (base.inverted() @ world).to_quaternion()
                base = world
        return out

    # --------------------------------------------------------------- file

    def write(self, path):
        """Add the clips to an exported GLB."""
        data = Path(path).read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        doc = json.loads(data[20:20 + size])
        blob = bytearray(data[28 + size:28 + size + struct.unpack_from("<I", data, 20 + size)[0]])
        nodes = doc["nodes"]
        index = {n["name"]: i for i, n in enumerate(nodes)}
        up = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}

        def local(i):
            x, y, z, w = nodes[i].get("rotation", (0, 0, 0, 1))
            return Quaternion((w, x, y, z))

        def world(i):
            return world(up[i]) @ local(i) if i in up else local(i)
        frames = {f"skirt_{c:02d}_{r}": (world(up[index[f"skirt_{c:02d}_{r}"]]).inverted(), world(index[f"skirt_{c:02d}_{r}"])) for c in range(COLUMNS) for r in range(ROWS)}

        def store(raw, **accessor):
            while len(blob) % 4:
                blob.append(0)
            doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)})
            blob.extend(raw)
            doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, **accessor})
            return len(doc["accessors"]) - 1
        doc["animations"] = []
        for name, (times, poses) in self.clips.items():
            clock = store(struct.pack(f"<{len(times)}f", *times), componentType=5126, count=len(times), type="SCALAR", min=[struct.unpack("<f", struct.pack("<f", times[0]))[0]], max=[struct.unpack("<f", struct.pack("<f", times[-1]))[0]])
            channels, samplers = [], []
            # One block of rotations for the whole clip, 16 bits for a number.
            raw = bytearray()
            for b, (before, after) in frames.items():
                last = None
                for pose in poses:
                    q = pose[b]
                    q = before @ Quaternion((q.w, q.x, q.z, -q.y)) @ after
                    q.normalize()
                    if last and last.dot(q) < 0:
                        q.negate()
                    last = q
                    raw += struct.pack("<4h", *(round(32767 * v) for v in (q.x, q.y, q.z, q.w)))
            first = store(bytes(raw), componentType=5122, normalized=True, count=len(times), type="VEC4")
            view = doc["accessors"][first]["bufferView"]
            for i, b in enumerate(frames):
                if i:
                    doc["accessors"].append({"bufferView": view, "byteOffset": 8 * len(times) * i, "componentType": 5122, "normalized": True, "count": len(times), "type": "VEC4"})
                samplers.append({"input": clock, "output": first + i})
                channels.append({"sampler": i, "target": {"node": index[b], "path": "rotation"}})
            doc["animations"].append({"name": name, "channels": channels, "samplers": samplers})
        while len(blob) % 4:
            blob.append(0)
        doc["buffers"][0]["byteLength"] = len(blob)
        text = json.dumps(doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        Path(path).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob)
