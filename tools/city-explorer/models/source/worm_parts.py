"""A ring-built worm with an open maw, shared by the Multiworm and Hyperworm.

The spine bones all hang from the root. A pose lays them along a path, so the
body can arch, bunch up and stretch: rings grow wider as they close up."""

from creature_parts import *


class Worm:
    """body is [(along, centre height, half width, half height), ...] from the
    lips to the tail; joints are the resting places of the spine bones."""

    def __init__(self, body, joints, sides=32, rough=0.12, corner=0.0, grain=1.0, calm=1.0):
        self.body, self.joints, self.sides = body, joints, sides
        self.rough, self.corner, self.grain, self.calm = rough, corner, grain, calm
        self.bones = {"root": (None, (0, 0, 0), (0, 0, 2))}
        for i, y in enumerate(joints, 1):
            z = curve(body, y)[0]
            self.bones[f"spine_{i}"] = ("root", (0, y, z), (0, y + 0.8, z))

    def bone(self, y):
        j = self.joints
        if y <= j[0]:
            return "spine_1"
        for i, (a, b) in enumerate(zip(j, j[1:]), 1):
            if y < b:
                t = smoothstep(a, b, y)
                return {f"spine_{i}": 1 - t, f"spine_{i + 1}": t} if 0 < t else f"spine_{i}"
        return f"spine_{len(j)}"

    def at(self, turn, y, lift=0.0):
        """A point on the hide; turn is radians from the top towards the left."""
        z, rx, rz = curve(self.body, y)
        first, last = self.body[0][0], self.body[-1][0]
        g = self.grain
        calm = smoothstep(first + 0.5 * self.calm, first + 4 * self.calm, y) * smoothstep(last, last - 2.5 * self.calm, y)
        p = Vector((sin(turn) * 1.3, y * 0.30 * g, cos(turn) * 1.3))
        k = 1 + calm * self.rough * (noise.noise(p * 1.1) + 0.55 * noise.noise(p * 2.7 + Vector((3, 9, 1))) + 0.25 * noise.noise(p * 6.0 + Vector((1, 2, 7))))
        # The corners of the mouth are cut back along the cheeks.
        q = Vector(((rx * k + lift) * sin(turn), y + self.back(turn, y), z + (rz * k + lift) * cos(turn)))
        q.z = max(q.z, 0.04)
        return q

    def back(self, turn, y):
        first = self.body[0][0]
        return self.corner * abs(sin(turn)) ** 3 * smoothstep(first + 6 * self.calm, first, y)

    def frame(self, turn, y):
        """A matrix on the hide whose Z axis points outwards."""
        p, q = self.at(turn, y), self.at(turn, y, 1)
        return Matrix.Translation(p) @ (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()

    def skin(self, m, stations, maw, hide, lip, flesh, gum=2):
        """One closed surface: tail, hide, rolled lips and the throat.

        maw is [(along, centre height, half width, half height), ...] from the
        lips inwards. The first gum rings of the hide use the lip material."""
        n = self.sides
        ring = lambda y: [m.v(self.at(i * TAU / n, y), self.bone(y), mask=y) for i in range(n)]
        rows = [ring(y) for y in stations]
        m.grid(rows[: gum + 1], lip, wrap=True)
        m.grid(rows[gum:], hide, wrap=True)
        m.f(rows[-1], hide)
        inner = []
        for y, z, rx, rz in maw:
            inner.append([m.v((rx * sin(a), y + self.back(a, y), z + rz * cos(a)), self.bone(y), mask=y) for a in (i * TAU / n for i in range(n))])
        m.grid([rows[0], *inner[:gum]], lip, wrap=True, flip=True)
        m.grid(inner[gum - 1:], flesh, wrap=True, flip=True)
        m.f(inner[-1][::-1], flesh)

    def lay(self, line, size=None, roll=0.0):
        """A pose with every joint on a path. line(t) gives the spine from the
        first joint (0) to the last (1); size gives (width, length, height)."""
        n = len(self.joints)
        out = {}
        for i, y in enumerate(self.joints):
            t = i / (n - 1)
            p = Vector(line(t))
            d = Vector(line(min(1, t + 0.04))) - Vector(line(max(0, t - 0.04)))
            turn = Vector((0, 1, 0)).rotation_difference(d.normalized())
            r = roll(t) if callable(roll) else roll
            if r:
                turn = turn @ Quaternion((0, 1, 0), math.radians(r))
            out[f"spine_{i + 1}"] = {"turn": turn, "move": tuple(p - Vector(self.bones[f"spine_{i + 1}"][1])), "size": size(t) if size else (1, 1, 1)}
        return out

    def knots(self, points):
        """A smooth path through one point per joint."""
        keyed = [(k / (len(points) - 1), *p) for k, p in enumerate(points)]
        return lambda t: curve(keyed, t)


def fang(m, root, tip, bow, r, mat, sides=9, steps=7):
    """A closed, curved tooth: thick at the root, with a fine point."""
    root, tip, bow = Vector(root), Vector(tip), Vector(bow)
    line = [root * (1 - t) ** 2 + (root.lerp(tip, 0.5) + bow) * 2 * t * (1 - t) + tip * t * t for t in (k / steps for k in range(steps + 1))]
    m.tube(line, lambda t: max(0.03 * r, r * (1 - t ** 1.5) ** 0.85), mat, sides=sides)
