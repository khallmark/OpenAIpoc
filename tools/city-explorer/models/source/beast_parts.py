"""Shared body building for the large aliens that walk on two legs: one loft
for limbs and trunks, open tubes, mirrored bones and a walk."""

from kit import *


def both(bones):
    """Copy every bone that ends in _l to the right side."""
    flip = lambda p: (-p[0], *p[1:])
    out = {}
    for name, (parent, head, tail) in bones.items():
        out[name] = (parent, head, tail)
        if name.endswith("_l"):
            out[name[:-1] + "r"] = (parent[:-1] + "r" if parent.endswith("_l") else parent, flip(head), flip(tail))
    return out


class Beast(Mesh):
    """A mesh whose left side can be repeated on the right."""

    side = "l"

    def on(self, side):
        self.side, self.mirror = side, side == "r"
        self.xf = Matrix.Scale(-1, 4, (1, 0, 0)) if self.mirror else Matrix()
        return self

    def named(self, bone):
        return bone[:-1] + self.side if bone.endswith("_l") else bone

    def skin(self, keys, power=2.0):
        """Surface through [(x, y, z, half width, half depth, bone), ...].

        fn(t, turn, size, back) gives a point and its weight. t counts keys;
        turn is radians from the left towards the front of a standing trunk.
        Width runs across the body, depth is square to it and to the path."""
        shape = [(k, *key[:5]) for k, key in enumerate(keys)]
        end = len(keys) - 1

        def fn(t, turn, size=1.0, back=0.0, lift=0.0):
            x, y, z, w, h = curve(shape, t)
            d = (Vector(curve(shape, min(end, t + 0.3))[:3]) - Vector(curve(shape, max(0, t - 0.3))[:3])).normalized()
            across = (Vector((1, 0, 0)) - d * d.x).normalized()
            deep = across.cross(d)
            c, s = cos(turn), sin(turn)
            r = (abs(c) ** power + abs(s) ** power) ** (-1 / power) * size
            i = min(end - 1, int(t))
            a, b, k = self.named(keys[i][5]), self.named(keys[i + 1][5]), t - i
            weight = {a: 1 - k, b: k} if a != b and 0 < k < 1 else (b if k >= 1 else a)
            return Vector((x, y, z)) - d * back + across * c * (max(0.02, w) * r + lift) + deep * s * (max(0.02, h) * r + lift), weight
        return fn

    def loft(self, keys, mat, sides=20, step=3, power=2.0, bore=()):
        """Closed skin. bore continues the last ring inwards as
        [(distance back, size), ...] and leaves an open mouth."""
        fn, end = self.skin(keys, power), len(keys) - 1
        ring = lambda t, *more: [self.v(*fn(t, j * TAU / sides, *more)) for j in range(sides)]
        rows = [ring(k / step) for k in range(end * step + 1)] + [ring(end, size, back) for back, size in bore]
        self.grid(rows, mat, wrap=True, flip=True)
        self.cap(rows[0], mat, flip=False)
        self.cap(rows[-1], mat, flip=True)
        return fn

    def vein(self, fn, path, r, mat, sides=5):
        """Raised cord on a skin, through [(t, degrees), ...], thinning out."""
        keyed = [(k, *p) for k, p in enumerate(path)]
        n = 4 * (len(path) - 1)
        spots = [fn(t, math.radians(a), lift=0.25 * r) for t, a in (curve(keyed, k / 4) for k in range(n + 1))]
        self.tube([p for p, _ in spots], lambda t: r * (1 - 0.7 * t), mat, sides, weight=lambda t: spots[round(t * n)][1])

    def pipe(self, a, b, r, mat, bone, sides=10):
        """Short open tube with a rounded lip, such as a toe or a barrel."""
        a, b = Vector(a), Vector(b)
        self.loft([(*a, r * 0.95, r * 0.95, bone), (*a.lerp(b, 0.6), r * 0.92, r * 0.92, bone), (*a.lerp(b, 0.85), r, r, bone), (*b, r * 0.86, r * 0.86, bone)],
                  mat, sides, 1, bore=((0.05 * r, 0.62), (0.9 * r, 0.5)))

    def hose(self, points, r, mat, bones, sides=7):
        """Loose tube between two places. bones name its two ends."""
        keyed = [(k, *p) for k, p in enumerate(points)]
        n = 3 * (len(points) - 1)
        a, b = (self.named(x) for x in bones)
        self.tube([curve(keyed, k / 3) for k in range(n + 1)], r, mat, sides, weight=lambda t: {a: 1 - t, b: t} if a != b and 0 < t < 1 else (b if t >= 1 else a))


def gait(arm, lead, trail, knee, lift, sway, arms=(), seconds=1.0, stoop=0.0, drop=0.08, heel=0.55):
    """Idle breathing and a walk whose first key is the original stride, with
    the left foot in front. Angles are degrees. arms lists the bones that
    swing, drop is the share of leg height lost at full stride, and heel is how
    far the rear heel lifts, from 0 to 1."""
    pose = lambda s: {"chest": (stoop * 0.3 + s, 0, 0)}
    clip(arm, "idle", [(0, pose(0)), (1.5, pose(-1.4)), (3, pose(0))])

    def step(phase):
        out = {"chest": (stoop, 0, sway * cos(phase)), "neck": (-stoop, 0, 0), "hips": (0, 0, -sway * 0.6 * cos(phase))}
        for s, p in (("l", phase), ("r", phase + pi)):
            c, swing = cos(p), max(0, -sin(p))
            thigh = -(lead if c > 0 else trail) * c - lift * swing
            shin = knee[0] * max(0, c) + knee[1] * max(0, -c) ** 2 + 2.6 * lift * swing**1.2
            out[f"thigh_{s}"], out[f"shin_{s}"] = (thigh, 0, 0), (shin, 0, 0)
            out[f"foot_{s}"] = (-(thigh + shin) * (1 if c > 0 else 1 - heel), 0, 0)
            for bone, turn in arms:
                out[f"{bone}_{s}"] = (turn * c, 0, 0)
        # Keep the lower foot on the ground.
        hip = arm.data.bones["thigh_l"].head_local.z
        out["move"] = (0, 0, -hip * drop * cos(phase) ** 2)
        return out
    clip(arm, "walk", [(k / 12 * seconds, step(k / 12 * TAU)) for k in range(13)])
