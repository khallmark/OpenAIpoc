"""One skeleton, its clips and the shell helpers shared by every human suit.

Any suit built on SKELETON can lend its helmet, body, legs or either arm to
any other: the bones, names and rest pose are identical. Each part's
undersuit runs past its seam, so two parts always overlap."""

from kit import *

# Left side only; the right is mirrored. A unit is one ground voxel.
LIMBS = {
    "clavicle": ("chest", (0.55, 0.1, 20.4), (2.75, 0.1, 20.3)),
    "upperarm": ("clavicle", (2.95, 0.1, 20.1), (3.65, 0.2, 16.2)),
    "forearm": ("upperarm", (3.65, 0.2, 16.2), (4.05, -0.15, 12.9)),
    "hand": ("forearm", (4.05, -0.15, 12.9), (4.15, -0.3, 11.2)),
    "thigh": ("hips", (1.45, 0.0, 13.2), (1.62, -0.15, 7.5)),
    "shin": ("thigh", (1.62, -0.15, 7.5), (1.72, 0.25, 1.75)),
    "foot": ("shin", (1.72, 0.25, 1.75), (1.85, -1.9, 0.45)),
}


def skeleton():
    bones = {
        "root": (None, (0, 0, 0), (0, 0, 2)),
        "hips": ("root", (0, 0.1, 13.5), (0, 0.1, 15.0)),
        "spine": ("hips", (0, 0.1, 15.0), (0, 0.1, 17.2)),
        "chest": ("spine", (0, 0.1, 17.2), (0, 0.15, 21.2)),
        "neck": ("chest", (0, 0.15, 21.2), (0, 0.0, 22.3)),
        "head": ("neck", (0, 0.0, 22.3), (0, 0.0, 26.0)),
    }
    for s, x in (("l", 1), ("r", -1)):
        for b, (parent, head, tail) in LIMBS.items():
            p = f"{parent}_{s}" if parent in LIMBS else parent
            bones[f"{b}_{s}"] = (p, (head[0] * x, *head[1:]), (tail[0] * x, *tail[1:]))
    arm = rig("rig", bones)
    assert [b for b in SPEC["rigs"]["humanoid"] if b not in bones] == []
    return arm


def mix(a, b, t):
    t = min(1, max(0, t))
    return {a: 1 - t, b: t} if 0 < t < 1 else (b if t >= 1 else a)


class Suit(Mesh):
    """A mesh that can work on the mirrored side with the same numbers."""

    side = "l"

    def deepen(self, factor):
        """Stretch front to back; the side-on sprites are deeper than the
        plate suggests. Shoes keep their length."""
        for v in self.verts:
            v.y *= lerp(1, factor, smoothstep(1.2, 3.2, v.z))
        return self

    def on(self, side):
        self.side = side
        self.mirror = side == "r"
        self.xf = Matrix.Scale(-1, 4, (1, 0, 0)) if self.mirror else Matrix()
        return self

    def rigid(self, bone):
        self.bone = f"{bone}_{self.side}" if bone in LIMBS else bone
        return self

    def shell(self, fn, us, lo, hi, mat, thick=0.28, n=6, bulge=0.0, edge=0.12, under=-0.12, rim=None):
        """Curved plate with a chamfered border.

        fn(u, v, d) is a surface; the plate spans us = (from, to) and, for each
        u, lo(s)..hi(s) with s in 0..1. Border points sit lower than the face.
        """
        k = max(4, round((us[2] if len(us) > 2 else 8) * 0.68))
        n = max(4, round(n * 0.72))
        ss = [0, edge / 2, *[edge / 2 + (1 - edge) * i / (k - 2) for i in range(1, k - 2)], 1 - edge / 2, 1]
        ts = [0, edge / 2, *[edge / 2 + (1 - edge) * i / (n - 2) for i in range(1, n - 2)], 1 - edge / 2, 1]
        lo_ = lo if callable(lo) else lambda s: lo
        hi_ = hi if callable(hi) else lambda s: hi
        point = lambda s, t, d: fn(lerp(us[0], us[1], s), lerp(lo_(s), hi_(s), t), d)
        rows = []
        for t in ts:
            row = []
            for s in ss:
                border = s in (0, 1) or t in (0, 1)
                d = thick * (0.45 if border else 1) + (bulge * sin(pi * s) * sin(pi * t) if bulge else 0)
                row.append(self.v(point(s, t, d)))
            rows.append(row)
        # Face along the lift direction, whichever way u and v run.
        o, a, b, up = point(0.5, 0.5, 0), point(0.52, 0.5, 0), point(0.5, 0.52, 0), point(0.5, 0.5, 0.1)
        flip = (a - o).cross(b - o).dot(up - o) < 0
        self.grid(rows, mat, flip=flip, smooth=True)
        loop = [(s, 0) for s in ss] + [(1, t) for t in ts[1:]] + [(s, 1) for s in ss[-2::-1]] + [(0, t) for t in ts[-2:0:-1]]
        top = [self.v(point(s, t, thick * 0.45)) for s, t in loop]
        low = [self.v(point(s, t, under)) for s, t in loop]
        self.grid([low, top], rim or mat, wrap=True, flip=flip)
        return rows

    def disc(self, at, normal, r, mat, face=None, high=0.12, sides=14, cross=None):
        """Round boss with a recessed centre and an optional dark cross."""
        q = Vector(normal).to_track_quat("Z", "Y").to_matrix().to_4x4()
        old = self.xf
        self.xf = old @ Matrix.Translation(at) @ q
        self.lathe([(-0.3, r), (high * 0.7, r), (high, r * 0.92), (high, r * 0.76), (high * 0.75, r * 0.70), (high * 0.75, 0)], mat, axis="z", sides=sides, caps=False)
        if cross:
            for i in range(4):
                keep = self.xf
                self.xf = keep @ Matrix.Rotation(i * TAU / 4, 4, "Z")
                self.box((-0.11 * r / 0.5, 0.14 * r / 0.5, 0), (0.11 * r / 0.5, 0.31 * r / 0.5, high * 1.05), cross, 0.02)
                self.xf = keep
        self.xf = old


def around(a, b, radius, front=(0, -1, 0)):
    """Surface round a limb: u degrees from the front towards the outside, v
    0..1 from a to b. radius may be a number, or a function of (u, v)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    f = (Vector(front) - d * Vector(front).dot(d)).normalized()
    side = f.cross(d)
    if side.x < 0:
        side = -side
    r = radius if callable(radius) else lambda u, v: radius

    def fn(u, v, lift=0.0):
        t = math.radians(u)
        q = r(u, v) + lift
        return a.lerp(b, v) + (f * cos(t) + side * sin(t)) * q
    return fn


def torso(keys):
    """Superellipse trunk: keys are (z, half width, half depth, centre y)."""
    def fn(u, z, lift=0.0):
        rx, ry, cy = curve(keys, z)
        t = math.radians(u)
        c, s = cos(t), sin(t)
        p = 2.35
        k = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        return Vector(((rx + lift) * s * k, cy - (ry + lift) * c * k, z))
    return fn


TRUNK = [(12.2, 1.75, 1.25, 0.15), (13.4, 2.15, 1.5, 0.15), (14.6, 1.95, 1.35, 0.1), (16.0, 1.95, 1.35, 0.05), (17.4, 2.3, 1.55, 0.0), (18.9, 2.7, 1.8, 0.05),
         (19.9, 2.65, 1.65, 0.1), (20.6, 2.1, 1.35, 0.15), (21.1, 1.4, 1.15, 0.15), (21.7, 1.12, 1.08, 0.1), (22.6, 1.02, 1.05, 0.0), (23.4, 0.95, 1.0, 0.0)]


def trunk_weight(z):
    if z < 14.2:
        return "hips"
    if z < 15.8:
        return mix("hips", "spine", (z - 14.2) / 1.6)
    if z < 18.0:
        return mix("spine", "chest", (z - 15.8) / 2.2)
    if z < 20.8:
        return "chest"
    if z < 21.8:
        return mix("chest", "neck", z - 20.8)
    return mix("neck", "head", (z - 21.8) / 0.8)


def loft(m, fn, zs, mat, weight, sides=24):
    rows = [[m.v(fn(360 * i / sides, z), weight(z)) for i in range(sides)] for z in zs]
    m.grid(rows, mat, wrap=True)
    return rows


ARM = [(-0.10, 0.95), (0.0, 1.08), (0.16, 1.05), (0.34, 0.92), (0.50, 0.76), (0.60, 0.80), (0.72, 0.80), (0.90, 0.58), (1.0, 0.50)]
LEG = [(-0.09, 0.55), (-0.06, 1.02), (0.0, 1.32), (0.06, 1.42), (0.16, 1.40), (0.32, 1.16), (0.47, 0.92), (0.53, 0.88), (0.62, 0.96), (0.72, 0.92), (0.88, 0.62), (1.0, 0.60)]


def chain(first, second):
    """Centre line, along two bones, for v in 0..1 with the joint at 0.5."""
    a, b, c = (Vector(LIMBS[first][1]), Vector(LIMBS[first][2]), Vector(LIMBS[second][2]))

    def at(v):
        return a.lerp(b, v * 2) if v < 0.5 else b.lerp(c, v * 2 - 1)
    return at


def limb(m, first, second, keys, mat, root, rows=26, sides=14, swell=None, span=(0, 1)):
    """Undersuit for an arm or a leg, with soft weights over both joints."""
    at = chain(first, second)
    s = m.side
    ring = []
    for k in range(rows + 1):
        v = lerp(keys[0][0] if span[0] == 0 else span[0], span[1], k / rows)
        r = curve(keys, v)[0]
        d = (at(min(1, v + 0.06)) - at(max(-0.1, v - 0.06))).normalized()
        f = (Vector((0, -1, 0)) - d * -d.y).normalized()
        side = d.cross(f)
        if v < 0.10:
            w = mix(root, f"{first}_{s}", (v + 0.06) / 0.16)
        else:
            w = mix(f"{first}_{s}", f"{second}_{s}", (v - 0.435) / 0.13)
        row = []
        for i in range(sides):
            a = i * TAU / sides
            q = r * (swell(v, a) if swell else 1)
            row.append(m.v(at(v) + (f * cos(a) - side * sin(a)) * q, w))
        ring.append(row)
    m.grid(ring, mat, wrap=True, flip=True)
    m.cap(ring[0], mat, flip=False)
    m.cap(ring[-1], mat, flip=True)


def glove(m, mat, knuckle=None):
    """Half-closed hand that fits a grip about 0.55 thick."""
    s = m.side
    w = Vector(LIMBS["hand"][1])
    m.rigid("hand")
    m.tube([w + Vector((-0.02, 0.02, 0.35)), w, w + Vector((0.03, -0.05, -0.45))], lambda t: 0.50, mat, sides=12, weight=lambda t: mix(f"forearm_{s}", f"hand_{s}", t * 1.4))
    palm = [w + Vector((0.05, -0.02, -0.25)), w + Vector((0.12, -0.08, -0.8)), w + Vector((0.12, -0.16, -1.25))]
    m.tube(palm, lambda t: 0.44 + 0.08 * sin(pi * t), mat, sides=12)
    for i in range(4):
        y = -0.52 + 0.31 * i
        base = w + Vector((0.18, y - 0.06, -1.15 + 0.05 * abs(i - 1.2)))
        pts = [base, base + Vector((0.12, -0.02, -0.42)), base + Vector((-0.10, -0.03, -0.76)), base + Vector((-0.46, -0.02, -0.74)), base + Vector((-0.60, 0, -0.46))]
        m.tube(pts, lambda t: 0.185 - 0.04 * t, mat, sides=7)
        if knuckle:
            m.ball(base + Vector((0.13, 0, -0.08)), 0.17, knuckle, sides=7, rings=5)
    t0 = w + Vector((-0.1, -0.48, -0.5))
    m.tube([t0, t0 + Vector((-0.12, -0.26, -0.35)), t0 + Vector((-0.32, -0.20, -0.68))], lambda t: 0.21 - 0.05 * t, mat, sides=7)


def sockets(arm):
    for s, x in (("r", -1), ("l", 1)):
        # The weapon points along the forearm; its top is the front of the hand.
        socket(f"grip_{s}", (x * 3.98, -0.28, 11.5), arm, aim=(0, 0, -1), up=(0, -1, 0), bone=f"hand_{s}")
    socket("back", (0, 1.95, 18.6), arm, aim=(0, -1, 0), bone="chest")
    socket("overhead", (0, 0, 28.5), arm, aim=(0, -1, 0), bone="root")


def bend(side, hand, pole, chest=Matrix.Identity(3)):
    """Two-bone reach. Returns model-axis turns that put the wrist at `hand`."""
    x = 1 if side == "l" else -1
    flip = lambda v: Vector((v[0] * x, v[1], v[2]))
    a, b, c = flip(LIMBS["upperarm"][1]), flip(LIMBS["upperarm"][2]), flip(LIMBS["forearm"][2])
    l1, l2 = (b - a).length, (c - b).length
    t = Vector(hand)
    d = min((t - a).length, (l1 + l2) * 0.999)
    u = (t - a).normalized()
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    p = Vector(pole) - u * Vector(pole).dot(u)
    elbow = a + u * k + p.normalized() * math.sqrt(max(0, l1 * l1 - k * k))
    first = (b - a).rotation_difference(elbow - a).to_matrix()
    reached = a + u * d
    second = (c - b).rotation_difference(first.inverted() @ (reached - elbow)).to_matrix()
    return (first,), (second,), first @ second


def animate(arm):
    rest = {"upperarm_l": (-3, 0, 0), "upperarm_r": (-3, 0, 0), "forearm_l": (-14, 0, 0), "forearm_r": (-14, 0, 0), "shin_l": (17, 0, 0), "shin_r": (17, 0, 0), "thigh_l": (-9, 0, 0), "thigh_r": (-9, 0, 0),
            "foot_l": (-8, 0, 0), "foot_r": (-8, 0, 0), "move": (0, 0, -0.16)}
    breathe = {**rest, "chest": (-1.6, 0, 0), "neck": (1.2, 0, 0), "clavicle_l": (0, -1.5, 0), "clavicle_r": (0, 1.5, 0), "move": (0, 0, -0.19)}
    clip(arm, "idle", [(0, rest), (1.5, breathe), (3, rest)])

    def step(phase):
        # Contact at 0 and 0.5; the left foot leads at 0.
        pose = {"chest": (4, 0, 0), "hips": (0, 0, -5 * cos(phase)), "spine": (0, 0, 9 * cos(phase)), "neck": (-3, 0, -4 * cos(phase)),
                "move": (0, 0, -0.62 * abs(cos(phase)) ** 1.5 - 0.05)}
        for s, p in (("l", phase), ("r", phase + pi)):
            swing = max(0, -sin(p))  # leg travelling forward
            pose[f"thigh_{s}"] = (-31 * cos(p) - 14 * swing, 0, 0)
            pose[f"shin_{s}"] = (6 + 52 * swing**1.2 + 14 * max(0, -cos(p)) ** 2, 0, 0)
            pose[f"foot_{s}"] = (-8 * max(0, cos(p)) + 22 * max(0, -cos(p)) - 10 * swing, 0, 0)
            pose[f"upperarm_{s}"] = (17 * cos(p), 0, 0)
            pose[f"forearm_{s}"] = (-22 - 14 * max(0, -cos(p)), 0, 0)
        return pose
    clip(arm, "walk", [(k / 12, step(k / 12 * TAU)) for k in range(13)])

    kneel = {"move": (0, 0.3, -6.2), "hips": (4, 0, 0), "chest": (3, 0, 0), "thigh_r": (-86, 0, 0), "shin_r": (78, 0, 0), "foot_r": (4, 0, 0),
             "thigh_l": (6, 0, 0), "shin_l": (78, 0, 0), "foot_l": (24, 0, 0), "upperarm_l": (-14, 0, 0), "upperarm_r": (-8, 0, 0), "forearm_l": (-42, 0, 0), "forearm_r": (-34, 0, 0)}
    clip(arm, "kneel", [(0, kneel), (1.5, {**kneel, "chest": (1.5, 0, 0)}), (3, kneel)])
    prone = {"move": (0, 0, -11.7), "hips": (86, 0, 0), "spine": (-14, 0, 0), "chest": (-18, 0, 0), "neck": (-28, 0, 0), "head": (-24, 0, 0),
             "upperarm_l": (-88, 0, 0), "upperarm_r": (-80, 0, 0), "forearm_l": (-52, 0, 0), "forearm_r": (-60, 0, 0),
             "thigh_l": (3, -4, 0), "thigh_r": (3, 4, 0), "shin_l": (4, 0, 0), "shin_r": (4, 0, 0), "foot_l": (48, 0, 0), "foot_r": (48, 0, 0)}
    clip(arm, "prone", [(0, prone), (1.5, {**prone, "chest": (-19.5, 0, 0)}), (3, prone)])

    # Both hands on a long weapon, left shoulder forward. Targets are moved
    # into the turned chest's frame before the reach is solved.
    chest = Matrix.Rotation(math.radians(-38), 3, "Z")
    hinge = Vector((0, 0.1, 17.2))
    inside = lambda p: chest.inverted() @ (Vector(p) - hinge) + hinge
    level = Matrix.Rotation(-pi / 2, 3, "X")
    grip = Vector((-2.5, -0.1, 16.6))
    r1, r2, turn = bend("r", inside(grip + Vector((0.0, 1.35, 0.25))), (-1.0, 0.5, -1.0))
    hold = Matrix.Rotation(-0.9, 3, "X") @ Matrix.Rotation(0.5, 3, "Z")
    l1, l2, left = bend("l", inside(grip + Vector((0.55, -6.2, -0.5))), (1.0, 0.2, -1.1))
    aim = {"chest": (0, 0, -38), "neck": (0, 0, 24), "head": (0, 0, 12), "upperarm_r": r1, "forearm_r": r2, "hand_r": (turn.inverted() @ chest.inverted() @ level,),
           "upperarm_l": l1, "forearm_l": l2, "hand_l": (left.inverted() @ chest.inverted() @ hold,),
           "thigh_l": (-14, 0, 0), "shin_l": (18, 0, 0), "foot_l": (-4, 0, 0), "thigh_r": (6, 0, -14), "shin_r": (10, 0, 0), "foot_r": (-10, 0, 0), "move": (0, 0, -0.25)}
    clip(arm, "aim", [(0, aim), (1.5, {**aim, "neck": (1, 0, 24)}), (3, aim)])
