"""A ring-built worm with an open maw, shared by the Multiworm and Hyperworm.

The spine bones all hang from the root, so a pose can bunch the body up:
each bone shifts, and its rings grow wider while they move closer together."""

from kit import *


class Worm:
    """body is [(along, centre height, half width, half height), ...] from the
    lips to the tail; joints are the resting places of the spine bones."""

    def __init__(self, body, joints, sides=32, rough=0.12, corner=0.0):
        self.body, self.joints, self.sides = body, joints, sides
        self.rough, self.corner = rough, corner

    def bone(self, y):
        j = self.joints
        if y <= j[0]:
            return "spine_1"
        for i, (a, b) in enumerate(zip(j, j[1:]), 1):
            if y < b:
                t = (y - a) / (b - a)
                return {f"spine_{i}": 1 - t, f"spine_{i + 1}": t}
        return f"spine_{len(j)}"

    def at(self, turn, y, lift=0.0):
        """A point on the hide; turn is radians from the top towards the left."""
        z, rx, rz = curve(self.body, y)
        first, last = self.body[0][0], self.body[-1][0]
        calm = smoothstep(first + 0.5, first + 4, y) * smoothstep(last, last - 2.5, y)
        p = Vector((sin(turn) * 1.3, y * 0.30, cos(turn) * 1.3))
        k = 1 + calm * self.rough * (noise.noise(p * 1.1) + 0.45 * noise.noise(p * 2.7 + Vector((3, 9, 1))))
        # The corners of the mouth are cut back along the cheeks.
        back = self.corner * abs(sin(turn)) ** 3 * smoothstep(first + 6, first, y)
        q = Vector(((rx * k + lift) * sin(turn), y + back, z + (rz * k + lift) * cos(turn)))
        q.z = max(q.z, 0.04)
        return q

    def frame(self, turn, y):
        """A matrix on the hide whose Z axis points outwards."""
        p, q = self.at(turn, y), self.at(turn, y, 1)
        return Matrix.Translation(p) @ (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()

    def skin(self, m, stations, maw, hide, lip, flesh, gum=2):
        """One closed surface: tail, hide, rolled lips and the throat.

        maw is [(along, centre height, half width, half height), ...] from the
        lips inwards. The first gum rings of the hide use the lip material."""
        n = self.sides
        ring = lambda y: [m.v(self.at(i * TAU / n, y), self.bone(y)) for i in range(n)]
        rows = [ring(y) for y in stations]
        m.grid(rows[: gum + 1], lip, wrap=True)
        m.grid(rows[gum:], hide, wrap=True)
        m.f(rows[-1], hide)
        last, inner = rows[0], []
        for y, z, rx, rz in maw:
            row = []
            for i in range(n):
                a = i * TAU / n
                back = self.corner * abs(sin(a)) ** 3 * smoothstep(self.body[0][0] + 6, self.body[0][0], y)
                row.append(m.v((rx * sin(a), y + back, z + rz * cos(a)), self.bone(y)))
            inner.append(row)
        m.grid([last, *inner[:gum]], lip, wrap=True, flip=True)
        m.grid(inner[gum - 1:], flesh, wrap=True, flip=True)
        m.f(inner[-1][::-1], flesh)

    def rig(self):
        bones = {"root": (None, (0, 0, 0), (0, 0, 2))}
        for i, y in enumerate(self.joints, 1):
            z = curve(self.body, y)[0]
            bones[f"spine_{i}"] = ("root", (0, y, z), (0, y + 1.5, z))
        return rig("rig", bones)


def crawl(arm, name, keys):
    """Key [(seconds, [spine pose, ...])]. A spine pose is (shift, turn in
    degrees about the model axes, (width, length, height) scale)."""
    action = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = action
    fps = bpy.context.scene.render.fps
    for t, pose in keys:
        for i, (shift, turn, size) in enumerate(pose, 1):
            p = arm.pose.bones[f"spine_{i}"]
            rest = p.bone.matrix_local.to_3x3()
            p.location = rest.inverted() @ Vector(shift)
            p.rotation_quaternion = (rest.inverted() @ Euler([math.radians(a) for a in turn]).to_matrix() @ rest).to_quaternion()
            p.scale = size
            for path in ("location", "rotation_quaternion", "scale"):
                p.keyframe_insert(path, frame=1 + t * fps)
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, action).name = name
    arm.animation_data.action = None
    for p in arm.pose.bones:
        p.matrix_basis = Matrix()
