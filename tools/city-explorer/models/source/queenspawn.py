"""Queenspawn. The 11QNSPWN plate gives the head, tentacles and skin; the
unit sprites give the long grub body, which never turns: only the head and
tentacles swing between the five facings."""

from kit import *

R = "queenspawn"
HIDE, SKIN, VEIN, CLAW, GILL = (f"{R}.{s}" for s in ("hide", "skin", "vein", "claw", "gill"))
JOINTS = 10
ROOT = 5  # the first steps of each tentacle belong to the head
LENGTH = 43.0  # the same in all five sprites
HEAD = Vector((0, -13.5, 8.8))

# distance along the body, centre height, half width, half height
BODY = [(-18.5, 8.7, 0.05, 0.05), (-18.3, 8.7, 1.5, 1.4), (-17.5, 8.7, 2.9, 2.8), (-15.6, 8.8, 4.5, 4.4), (-12.4, 8.8, 5.1, 5.1), (-6.5, 9.0, 6.5, 6.8),
        (0, 8.6, 7.9, 7.9), (6, 7.6, 7.9, 7.0), (12, 6.4, 6.8, 5.9), (18, 5.0, 5.2, 4.6), (23, 3.8, 3.7, 3.4), (28.5, 3.2, 2.5, 2.4), (32.5, 3.2, 1.4, 1.4), (35, 3.5, 0.05, 0.05)]

# Root direction on the head (degrees left, degrees up), from the creature's
# right to its left, and the direction each tentacle rests in.
ROOTS = [((-56, 8), (-34, 2)), ((-24, 38), (-18, 13)), ((-36, -24), (-9, -5)), ((24, 38), (10, 14)), ((36, -24), (18, -5)), ((56, 8), (34, 2))]

# The gestures of the plate, as (forward, left, up) from the head centre.
PLATE = [
    [(4, -6, 0), (9, -10, 1.5), (15, -12, 3), (21, -12, 2), (27, -14, -0.5), (32, -18, -1), (36, -21, 1.5)],
    [(6, -3.5, 4), (11, -5, 7.5), (17, -6, 9), (23, -6, 7), (28, -6.5, 3), (31, -8, -1.5), (34, -9, -5), (38, -9, -7)],
    [(4.5, -5, -4), (7.5, -7, -6.6), (12, -8, -7.5), (17, -7, -7.6), (20.5, -4, -7.6), (21.5, 0, -7.6), (20, 4, -7.6), (16.5, 6, -7.6), (12.5, 5.5, -7.4)],
    [(6, 4, 3.5), (11, 6, 6.5), (17, 8, 7), (22, 11, 5), (27, 13, 1.5), (31, 13.5, -3), (35, 12, -6.5)],
    [(4.5, 5, -4), (8, 8, -6.6), (13, 10, -7.5), (19, 11, -7.6), (25, 9.5, -7.6), (30, 6, -7.6), (34, 2, -7.6), (38, -1, -7.4)],
    [(3, 7, 0), (6, 12, 1), (11, 16, 0.5), (17, 18, -1.5), (23, 18, -5), (28, 16, -7), (33, 12, -7.5)],
]

# Where the tentacles go in each original facing, in model axes. A sprite fixes
# two directions; the constant length and the ground settle the third.
SWINGS = {
    0: [
        [(-0.5, -20, 10), (1, -23.5, 11.5), (2.5, -26, 14), (4, -28, 17.5), (5.5, -30, 20.5), (7, -32, 24), (9, -35, 25.5), (11.5, -38, 26), (14, -41, 26.5), (17, -44, 26.5)],
        [(0.5, -21, 10), (1.5, -24.5, 11), (3.5, -28, 11.5), (6, -31.5, 11.5), (8, -35, 11.5), (10, -38.5, 12), (11.5, -41.5, 14), (12.5, -44.5, 16.5), (15, -47.5, 17), (17.5, -51, 17)],
        [(0.5, -21, 9.5), (1.5, -25, 10), (3.5, -28.5, 9.5), (6, -31.5, 9.5), (8.5, -35, 9), (11, -38.5, 8.5), (13.5, -41.5, 8), (16, -45, 8), (17, -48.5, 8.5), (17.5, -52, 11)],
        [(4, -20.5, 7.5), (7, -23, 7), (10, -25.5, 6.5), (13, -28.5, 5.5), (16, -31, 5), (19, -33.5, 4), (22.5, -36, 3.5), (25.5, -38.5, 2.5), (28.5, -41.5, 2), (32, -43.5, 1)],
        [(3.5, -20, 8), (6, -23, 9), (9, -25.5, 9.5), (12, -28.5, 10), (15, -31, 10.5), (18.5, -33.5, 11.5), (21.5, -35.5, 12), (25, -38, 12.5), (28, -40.5, 13.5), (31, -43, 14)],
        [(3.5, -19.5, 8.5), (5.5, -22.5, 10), (8.5, -25.5, 11), (11.5, -28, 12), (14.5, -30.5, 13), (17.5, -33, 14), (20.5, -35.5, 15), (24, -38, 16.5), (27, -40, 17.5), (30, -42.5, 18.5)],
    ],
    1: [
        [(-5.5, -16, 10.5), (-9.5, -16, 10.5), (-13.5, -16, 10), (-17, -16.5, 8.5), (-21, -16.5, 7.5), (-24, -15, 9), (-24.5, -15.5, 13), (-24.5, -18.5, 16), (-23.5, -22.5, 16), (-22.5, -26.5, 15.5)],
        [(-3, -19, 12), (-4.5, -22.5, 14), (-5.5, -26, 15.5), (-5.5, -30, 16), (-6, -34, 15.5), (-6.5, -38, 16), (-7, -41.5, 17.5), (-8, -44, 20.5), (-8, -48.5, 21.5), (-8, -52.5, 21.5)],
        [(-3, -19.5, 11.5), (-4.5, -23, 13.5), (-5.5, -27, 14.5), (-5.5, -31, 14), (-5, -34.5, 13), (-4.5, -38.5, 12), (-4, -42.5, 11), (-4.5, -46.5, 11.5), (-6, -49.5, 14), (-7.5, -52.5, 16)],
        [(-1.5, -19, 11.5), (-0.5, -22, 13.5), (0, -25.5, 16), (1, -29, 18), (2, -32.5, 20), (3, -36, 21.5), (4.5, -39.5, 22.5), (6, -43.5, 23.5), (8, -46.5, 24), (9.5, -50, 25.5)],
        [(-1.5, -20, 11), (-1.5, -24, 12.5), (-0.5, -27.5, 13), (1, -31.5, 13), (2, -35.5, 13), (4.5, -39, 12.5), (7, -41.5, 11.5), (10, -44.5, 11), (11.5, -48.5, 10.5), (13, -52, 10)],
        [(-0.5, -20, 11), (0, -23.5, 12.5), (1.5, -27, 14), (3.5, -30.5, 14.5), (5.5, -34, 15), (7, -38, 16), (9, -41, 16.5), (11.5, -44.5, 16.5), (14.5, -46.5, 18), (17, -47.5, 21)],
    ],
    2: [
        [(-6, -16.5, 11), (-10, -18, 12.5), (-13, -20.5, 13.5), (-16.5, -22.5, 14), (-20, -24.5, 15), (-23.5, -25.5, 17), (-26, -24, 20.5), (-29, -24, 23), (-32, -27, 22.5), (-34.5, -30, 21.5)],
        [(-5.5, -17.5, 11), (-9, -19.5, 12.5), (-12, -22, 13), (-15, -25, 13), (-18, -28, 13), (-21, -30.5, 13), (-24.5, -32.5, 13.5), (-28, -34, 15.5), (-31.5, -34.5, 17), (-34.5, -36.5, 16.5)],
        [(-5, -17.5, 11.5), (-7.5, -20.5, 13.5), (-10.5, -23, 14.5), (-13.5, -25.5, 15.5), (-16.5, -28, 16), (-20, -30.5, 16.5), (-23, -33, 15), (-26, -35, 13), (-29.5, -36, 13.5), (-33.5, -37, 14)],
        [(-5.5, -18, 10.5), (-8.5, -20.5, 11), (-11, -23.5, 10.5), (-13.5, -26.5, 8.5), (-16.5, -28, 8), (-20.5, -29, 9), (-23.5, -31.5, 7.5), (-26.5, -33.5, 5.5), (-30, -35, 6.5), (-33.5, -37.5, 6.5)],
        [(-4, -18.5, 11), (-5.5, -22, 13), (-7, -25.5, 14.5), (-8.5, -29.5, 15), (-10.5, -33, 14.5), (-13, -35.5, 12.5), (-16.5, -37, 11), (-19.5, -37, 8.5), (-19.5, -34.5, 5.5), (-18.5, -30.5, 5)],
        [(-5.5, -18, 10), (-9, -20.5, 10.5), (-11.5, -23.5, 10), (-14, -27, 9), (-16.5, -30, 8.5), (-19, -33.5, 8.5), (-19.5, -37, 7.5), (-18, -40, 5.5), (-19, -43.5, 3.5), (-20.5, -47, 2)],
    ],
    3: [
        [(-7.5, -15, 10), (-11.5, -17, 11), (-15, -19, 12.5), (-18.5, -20.5, 14), (-22, -21.5, 16), (-25.5, -22, 18.5), (-27.5, -20.5, 22), (-30, -19, 25.5), (-33, -21, 26.5), (-36.5, -23.5, 27)],
        [(-7.5, -15.5, 9.5), (-11, -17.5, 10.5), (-14.5, -19, 11.5), (-18, -20.5, 13), (-22, -21.5, 15), (-25.5, -23, 16.5), (-29, -24, 18), (-32, -23.5, 20.5), (-36, -25, 22), (-39.5, -27, 22.5)],
        [(-7, -16, 9.5), (-10.5, -18, 10.5), (-14, -20, 11.5), (-18, -22, 13), (-21.5, -23.5, 14.5), (-25, -25, 16.5), (-28.5, -26, 18.5), (-32, -28, 19.5), (-35, -30.5, 20), (-38.5, -32, 22)],
        [(-7, -15.5, 8.5), (-11, -17, 8.5), (-15, -18.5, 8.5), (-19, -20, 8.5), (-22.5, -21.5, 7.5), (-26, -23, 7), (-30, -23, 7.5), (-34, -23, 9.5), (-37.5, -22.5, 11), (-41.5, -23, 12)],
        [(-7, -16.5, 9.5), (-10, -19, 10.5), (-13.5, -21.5, 11.5), (-17, -24, 12), (-20, -27, 12), (-23.5, -29, 13.5), (-26.5, -30.5, 15.5), (-30, -33.5, 15.5), (-29, -35, 12.5), (-26, -32.5, 11)],
        [(-6.5, -16.5, 9), (-10, -19, 10), (-13.5, -21.5, 10.5), (-16.5, -24, 11), (-20, -26.5, 10.5), (-23.5, -28.5, 10.5), (-27, -30, 10), (-28.5, -31.5, 7), (-32, -33.5, 6), (-35.5, -35.5, 6.5)],
    ],
    7: [
        [(3.5, -18, 8), (7.5, -19, 7.5), (11.5, -20, 7.5), (15.5, -20.5, 7.5), (19.5, -21.5, 7), (23.5, -22, 7), (27.5, -22.5, 7.5), (31.5, -23, 8), (36, -23, 8.5), (40, -23.5, 9)],
        [(4.5, -17, 8), (8.5, -17.5, 7.5), (12.5, -18.5, 7), (16.5, -19, 7.5), (20, -18.5, 9.5), (24, -19, 10), (27.5, -20.5, 9), (31, -22, 8), (35, -22.5, 7.5), (39, -23, 7)],
        [(5, -15.5, 8.5), (9, -16, 8.5), (13, -17, 8.5), (17, -17.5, 8.5), (21, -18, 9), (25, -18.5, 9), (29, -19.5, 9), (33, -20.5, 8.5), (37, -21, 9), (41, -21.5, 9)],
        [(5.5, -15, 8.5), (9.5, -15.5, 8.5), (13.5, -16, 8.5), (17.5, -16.5, 8.5), (21.5, -17, 8.5), (25.5, -17.5, 9), (29.5, -17.5, 10), (33.5, -18.5, 10), (37.5, -19.5, 9.5), (41, -21.5, 8.5)],
        [(5.5, -14, 8), (9.5, -14.5, 7), (13.5, -14, 6.5), (18, -14, 6.5), (21.5, -13.5, 7.5), (25.5, -12.5, 8.5), (29, -13.5, 7.5), (33, -14.5, 6.5), (37, -15, 5.5), (41, -15, 4.5)],
        [(5.5, -14, 9), (9.5, -13.5, 9.5), (13.5, -12.5, 10), (17.5, -12, 10.5), (21.5, -11, 11), (25.5, -11, 11), (29.5, -11.5, 10.5), (33.5, -12, 10), (37, -11, 12.5), (40.5, -10, 14)],
    ],
}


def surface(turn, y, lift=0.0):
    """turn is radians from the top towards the left."""
    z, rx, rz = curve(BODY, y)
    t = smoothstep(-9, 2, y) * smoothstep(35, 25, y)
    fold = 0.035 * sin(1.15 * y + 0.7 * sin(2 * turn)) * t
    p = Vector((sin(turn) * 1.1, y * 0.17, cos(turn) * 1.1))
    lump = 0.15 * noise.noise(p * 1.25) * t + 0.05 * noise.noise(p * 3.1 + Vector((7, 1, 3))) * smoothstep(-13, -8, y)
    # Two swollen lobes either side of the spine, and a flattened belly.
    lobe = 0.05 * (cos(2 * turn) * -1 + 1) * smoothstep(-8, -2, y) * smoothstep(12, 4, y) * (cos(turn) > 0)
    k = 1 + fold + lump + lobe
    q = Vector(((rx * k + lift) * sin(turn), y, z + (rz * k + lift) * cos(turn)))
    q.z = max(q.z, 0.12 + 0.25 * abs(cos(turn)) * 0)
    return q


def trunk(y):
    t = smoothstep(-6.0, -13.5, y)
    if t >= 1:
        return "head"
    if y < 4:
        return {"head": t, "body": 1 - t}
    k = smoothstep(4, 22, y)
    return {"body": 1 - k, "tail": k}


def paints():
    def hide(n, c, r):
        y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
        rear = n.ramp(y, -7.0, 6.0)
        cells = n.cells(1.35)
        fine, pore = n.cells(2.9), n.cells(6.2)
        blot = n.ramp(n.noise(0.34, 5, rough=0.6), 0.40, 0.64)
        c = n.mix(n.math("MULTIPLY", blot, 0.7), c, rgb(0x565E08))
        c = n.mix(n.math("MULTIPLY", rear, 0.55), c, rgb(0x5C6410))
        # A trace of the purple-red that the sprites mottle the grub with.
        spot = n.math("MULTIPLY", n.ramp(n.noise(0.85, 5, rough=0.72, distort=0.6), 0.45, 0.58), n.math("MULTIPLY", rear, 0.3))
        c = n.mix(spot, c, rgb(0x6A2431))
        lime = n.math("MULTIPLY", n.ramp(n.noise(1.1, 4, rough=0.7), 0.52, 0.66), n.math("ADD", n.math("MULTIPLY", rear, 0.35), 0.2))
        c = n.mix(lime, c, rgb(0x5E8A14))
        c = n.mix(n.math("MULTIPLY", n.ramp(cells, 0.55, 0.95), 0.55), c, rgb(0x2C2E04))
        c = n.mix(n.math("MULTIPLY", n.ramp(pore, 0.40, 0.85), 0.40), c, rgb(0x3E4206))
        bead = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, cells), 0.8), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, fine), 0.35))
        depth = n.math("MULTIPLY", bead, n.math("ADD", n.math("MULTIPLY", n.ramp(y, -13, -4), 0.85), 0.15))
        depth = n.math("ADD", depth, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, pore), 0.22))
        return c, n.math("ADD", r, n.math("MULTIPLY", rear, 0.16)), (depth, 0.32)

    material(HIDE, 0x8F9610, 0.38, 0.0, custom=hide, grime=(0x15160A, 0.7), bevel=0.9, grime_size=2.2)

    def skin(n, c, r):
        # mask runs from the head (0) to the wrist (1): rings, then a purple cuff.
        t = n.attr()
        ring = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("ADD", n.math("MULTIPLY", t, 557.0), n.math("MULTIPLY", n.noise(0.7, 2), 5.0))), 0.5), 0.5)
        ring = n.math("MULTIPLY", ring, n.ramp(t, 0.03, 0.13))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.5, 4), 0.42, 0.66), 0.5), c, rgb(0x68700A))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, ring), n.math("MULTIPLY", n.ramp(t, 0.03, 0.13), 0.28)), c, rgb(0x4A5206))
        c = n.mix(n.math("MULTIPLY", n.ramp(t, 0.89, 0.94), 0.92), c, rgb(0x6E3A3C))
        pore = n.cells(6.2)
        c = n.mix(n.math("MULTIPLY", n.ramp(pore, 0.40, 0.85), 0.40), c, rgb(0x3E4206))
        return c, r, (n.math("ADD", ring, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, pore), 0.5)), 0.09)

    material(SKIN, 0x8F9610, 0.36, 0.0, custom=skin, grime=(0x1C1E06, 0.5), bevel=0.9, grime_size=1.6)
    material(VEIN, 0x5A3444, 0.42, 0.0, vary=(0x7A5058, 1.6, 0.8), bevel=0)
    material(CLAW, 0x5DA486, 0.2, 0.0, vary=(0x9CD2B0, 0.8, 0.8), grime=(0x18382E, 0.8), bevel=0.05, grime_size=0.5)
    material(GILL, 0x3C1024, 0.22, 0.0, vary=(0x0C0208, 0.9, 0.8), bevel=0)


def skeleton(paths):
    bones = {"root": (None, (0, 0, 0), (0, 0, 2)), "body": ("root", (0, 2, 7), (0, 12, 6)), "tail": ("body", (0, 12, 6), (0, 32, 2.6)),
             "head": ("body", tuple(HEAD), tuple(HEAD + Vector((0, -4, 0))))}
    for i, p in enumerate(paths, 1):
        for j in range(JOINTS):
            a, b = p[ROOT + j * (len(p) - 1 - ROOT) // JOINTS], p[ROOT + (j + 1) * (len(p) - 1 - ROOT) // JOINTS]
            bones[f"tentacle{i}_{j + 1}"] = ("head" if j == 0 else f"tentacle{i}_{j}", tuple(a), tuple(b))
    return rig("rig", bones)


def centre_lines():
    """Rest pose: an open fan, so that every pose bends the skin evenly."""
    out = []
    for (left, up), (yaw, rise) in ROOTS:
        d, f = (Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b))) for a, b in ((math.radians(left), math.radians(up)), (math.radians(yaw), math.radians(rise))))
        line, step = [HEAD + d * 1.8], LENGTH / 65
        for k in range(65):
            line.append(line[-1] + d.lerp(f, smoothstep(1.5, 11, k * step)).normalized() * step)
        out.append(line)
    return out


def reach(arm, targets, yaw=0, lift=0):
    """Turn the head and lay every tentacle along its target points."""
    head = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(-lift), 3, "X")
    pose = {"head": (head,)}
    for i, points in enumerate(targets, 1):
        bones = [arm.data.bones[f"tentacle{i}_{j}"] for j in range(1, JOINTS + 1)]
        at, turned = HEAD + head @ (bones[0].head_local - HEAD), head
        points = [p for p in points if (Vector(p) - HEAD).length > (at - HEAD).length + 2]
        keyed = [(k, *p) for k, p in enumerate([at, *points])]
        line = [Vector(curve(keyed, k / 40)) for k in range(40 * len(points) + 1)]
        k = 0
        for b in bones:
            rest = b.tail_local - b.head_local
            while k < len(line) - 1 and (line[k] - at).length < rest.length:
                k += 1
            aim = (line[k] - at if (line[k] - at).length > 0.5 * rest.length else line[-1] - line[-20]).normalized()
            now = (turned @ rest).rotation_difference(aim).to_matrix() @ turned
            pose[b.name] = (turned.inverted() @ now,)
            at, turned = at + aim * rest.length, now
    return pose


def dry(arm, pose):
    """Bend tentacles upwards wherever they would sink into the ground."""
    bones = arm.data.bones
    turn = {b.name: (Matrix(pose[b.name][0]) if len(pose.get(b.name, (0, 0, 0))) == 1 else Euler([math.radians(a) for a in pose.get(b.name, (0, 0, 0))]).to_matrix()) for b in bones}
    for i in range(1, 7):
        # Bones run outwards, so each one only has to clear its own end.
        for j in range(1, JOINTS + 1):
            name = f"tentacle{i}_{j}"
            at, now, chain = Vector(), Matrix.Identity(3), [bones[name]]
            while chain[0].parent:
                chain.insert(0, chain[0].parent)
            for b in chain[:-1]:
                step = now @ turn[b.name]
                at, now = at + now @ b.head_local - step @ b.head_local, step
            b = bones[name]
            start, along = at + now @ b.head_local, now @ turn[name] @ (b.tail_local - b.head_local)
            clear = 2.2 if j == JOINTS else 1.0 + 0.3 * (j == JOINTS - 1)
            if j == JOINTS:
                along = along * 1.75  # the claw reaches past the last bone
            if start.z + along.z < clear and along.length > 0:
                rise = min(0.95, max(-0.95, (clear - start.z) / along.length))
                flat = Vector((along.x, along.y, 0)).normalized()
                want = flat * math.sqrt(1 - rise * rise) + Vector((0, 0, rise))
                turn[name] = now.inverted() @ along.rotation_difference(want).to_matrix() @ now @ turn[name]
    return {**pose, **{f"tentacle{i}_{j}": (turn[f"tentacle{i}_{j}"],) for i in range(1, 7) for j in range(1, JOINTS + 1)}}


def build():
    paints()
    paths = centre_lines()
    arm = skeleton(paths)
    m = Mesh(R)

    # One closed grub from the head to the tail.
    sides = 36
    stations = [-18.5, -18.3, -17.9, -17.1, -16.0, -15.0, -13.8, -12.4, -11.0, -9.4, -7.6, -6.0] + [-4.4 + 1.5 * k for k in range(24)] + [31.6, 33.0, 34.2, 35.0]
    rows = [[m.v(surface(i * TAU / sides, y), trunk(y)) for i in range(sides)] for y in stations]
    m.grid(rows, HIDE, wrap=True, flip=False)
    m.cap(rows[0], HIDE, flip=True)
    m.cap(rows[-1], HIDE)

    # Tentacles: a flared root that leaves the head on a tangent.
    for i, p in enumerate(paths, 1):
        def weight(t, i=i):
            x = (t * 65 - ROOT) / 6
            if x < 0.5:
                k = smoothstep(-0.4, 0.5, x)
                return {"head": 1 - k, f"tentacle{i}_1": k} if k else "head"
            x -= 0.5
            j = min(JOINTS - 1, max(0, math.floor(x)))
            k = min(1, max(0, x - j))
            a, b = f"tentacle{i}_{j + 1}", f"tentacle{i}_{min(JOINTS, j + 2)}"
            return {a: 1 - k, b: k} if a != b and k else a

        def radius(t):
            r = lerp(1.1, 0.74, min(1, t * 1.6))
            r += 1.5 * (1 - smoothstep(0.0, 0.15, t))
            # Start narrow, so the buried end never breaks the back of the head.
            r *= lerp(0.3, 1.0, smoothstep(0.0, 0.055, t))
            # The sprites end every tentacle in a club twice its width.
            return r + 0.55 * smoothstep(0.885, 0.945, t) - 0.12 * smoothstep(0.97, 1.0, t)
        m.tube(p, radius, SKIN, sides=10, weight=weight, mask=lambda t: t)
        # Two-pronged claw, like a cloven hoof.
        m.bone = f"tentacle{i}_{JOINTS}"
        end, d = p[-1], (p[-1] - p[-4]).normalized()
        flat = d.cross(Vector((0, 0, 1))).normalized()
        m.tube([end - d * 0.4, end + d * 0.25], 1.13, CLAW, sides=12)
        for s in (-1, 1):
            tip = [end + flat * s * o + d * f for o, f in ((0.50, -0.3), (0.72, 0.7), (0.76, 1.7), (0.52, 2.7), (0.18, 3.3))]
            m.tube(tip, lambda t: [0.82, 0.86, 0.70, 0.37, 0.03][round(t * 4)], CLAW, sides=9, shape=lambda t, a: 1.0 + 0.22 * abs(sin(a)))

    # Mouth: short ribbed trunk, dark throat and two rings of teal teeth.
    m.bone = "head"
    aim = Vector((0, -0.93, -0.36)).normalized()
    start = HEAD + Vector((0, 0, -1.0)) + aim * 2.4
    side, up = Vector((1, 0, 0)), Vector((1, 0, 0)).cross(aim).normalized()
    at = lambda f, a, r: start + aim * f + (side * cos(a) + up * sin(a)) * r
    n = 24
    outer = [(0, 4.2, 0.02), (1.2, 3.5, 0.045), (2.4, 3.1, 0.07), (3.6, 2.95, 0.095), (4.5, 3.05, 0.12), (5.1, 3.3, 0.95), (5.5, 3.25, 1.0), (5.6, 2.95, 1.0)]
    rings = [[m.v(at(f, i * TAU / n, r), mask=t) for i in range(n)] for f, r, t in outer]
    m.grid(rings, SKIN, wrap=True, flip=True)
    inner = [(5.6, 2.95), (5.2, 2.6), (4.0, 2.3), (2.4, 1.6), (1.2, 0.7), (1.0, 0.02)]
    throat = [[m.v(at(f, i * TAU / n, r)) for i in range(n)] for f, r in inner]
    m.grid(throat, GILL, wrap=True, flip=True)
    m.cap(rings[0], SKIN)
    m.cap(throat[-1], GILL, flip=True)
    for count, f, r, size in ((13, 5.2, 2.55, 1.25), (10, 4.0, 2.2, 1.0)):
        for i in range(count):
            a = (i + 0.5 * (count == 10)) * TAU / count
            m.tube([at(f, a, r + 0.1), at(f + 0.1, a, r - 0.55 * size), at(f + 0.45, a, r - 1.05 * size)], lambda t: [0.30, 0.19, 0.015][round(t * 2)] * size, CLAW, sides=6)

    # Raised, branching veins over the hump. (degrees from the top, y)
    def vein(path, size):
        pts = []
        for (a0, y0), (a1, y1) in zip(path, path[1:]):
            pts += [(lerp(a0, a1, k / 4), lerp(y0, y1, k / 4)) for k in range(4)]
        pts.append(path[-1])
        for _ in range(2):
            pts = [pts[0]] + [tuple((a[c] + 2 * b[c] + d[c]) / 4 for c in (0, 1)) for a, b, d in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
        line = [surface(math.radians(a), y, 0.02) for a, y in pts]
        ys = [q[1] for q in pts]
        last = len(line) - 1
        m.tube(line, lambda t: size * 0.82 * (1.0 - 0.75 * t) * (1 + 0.15 * sin(t * last * 1.7)), VEIN, sides=6, weight=lambda t: trunk(ys[round(t * last)]))
    for s in (1, -1):
        vein([(s * 6, 9), (s * 14, 5), (s * 8, 1.5), (s * 20, -1.5), (s * 26, -5), (s * 40, -7.5), (s * 52, -11.6)], 0.42)
        vein([(s * 20, -1.5), (s * 38, 0.5), (s * 50, -1.5), (s * 66, -0.5), (s * 78, -3.5)], 0.34)
        vein([(s * 38, 0.5), (s * 46, 4), (s * 62, 5.5), (s * 70, 9)], 0.30)
        vein([(s * 26, -5), (s * 12, -6.5), (s * 8, -9), (s * 16, -11)], 0.28)
        vein([(s * 40, -7), (s * 56, -5), (s * 70, -6.5), (s * 84, -5.6)], 0.28)
        vein([(s * 14, 5), (s * 30, 7.5), (s * 34, 11), (s * 48, 13.5)], 0.32)
        vein([(s * 52, -11.6), (s * 66, -10.4), (s * 80, -11.6)], 0.22)
    vein([(-100, 6), (-92, 2), (-104, -1), (-96, -4)], 0.28)
    vein([(100, 4), (90, 1), (98, -3)], 0.28)

    # Pores: a line across the brow and a row of craters down the spine.
    def pore(a, y, r):
        p, q = surface(math.radians(a), y), surface(math.radians(a), y, 1)
        frame = (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()
        m.bone = trunk(y)
        m.xf = Matrix.Translation(p) @ frame
        m.lathe([(-0.25, r * 1.8), (r * 0.30, r * 1.25), (r * 0.42, r * 0.95), (r * 0.25, r * 0.75, GILL), (-0.02, 0.0)], VEIN, axis="z", sides=9, flow=1)
        m.xf = Matrix()
    for k in range(8):
        for s in (1, -1):
            pore(s * (66 - 8.4 * k), -13.2 + 0.42 * k + 0.25 * sin(2 * k), 0.13 + 0.022 * k)
    for k in range(9):
        pore(4 * sin(k * 2.2), 4.2 + 2.3 * k, 0.55 - 0.035 * k)

    ob = m.object(arm)
    bake([ob], 2048, occlusion=3.5)

    plate = reach(arm, [[HEAD + Vector((left, -forward, up)) for forward, left, up in p] for p in PLATE])

    def sway(base, phase, size, tail=3.5):
        """Waves that run out along every tentacle, starting on the base pose."""
        pose = {**base, "tail": (0, 0, tail * sin(phase * TAU))}
        for i in range(1, 7):
            for j in range(1, JOINTS + 1):
                w = i * 1.9 - j * 0.55
                wave = lambda x: sin(phase * TAU + x) - sin(x)
                turn = Euler((math.radians(size * (1.0 + 0.45 * j) * wave(w)), 0, math.radians(size * (1.0 + 0.5 * j) * wave(w + 1.3 + i))))
                pose[f"tentacle{i}_{j}"] = (pose[f"tentacle{i}_{j}"][0] @ turn.to_matrix(),)
        return pose

    def play(name, keys):
        # clip() keys from frame 1, which would delay every clip by a frame.
        clip(arm, name, [(t - 1 / 24, p) for t, p in keys])

    def loop(name, base, seconds, size):
        keys = [sway(base, k / 16, size) for k in range(16)]
        play(name, [(k * seconds / 16, dry(arm, p)) for k, p in enumerate([*keys, keys[0]])])
    loop("idle", plate, 4.0, 0.8)
    # Each original facing is a loop of its own, in which only the head and
    # the tentacles move. The first key is the first frame.
    for d, targets in SWINGS.items():
        loop(f"swing_{d}", reach(arm, targets, {0: 45, 1: 0, 2: -45, 3: -78, 7: 78}[d], 14), 2.8, 1.5)

    # One fall serves all facings: the head drops, and the tentacles thrash,
    # hit the ground one after another and go slack.
    def slack(yaw, curl, high):
        at, out = Vector((0.12 * yaw, -20.0, 5.0)), []
        for k in range(11):
            out.append(tuple(at))
            a = math.radians(yaw + curl * k)
            at = at + Vector((sin(a), -cos(a), 0)) * 3.9
            at.z = max(1.35 + high, at.z - 2.4)
        return out
    down = [slack(*p) for p in ((-40, 1, 0), (-34, 27, 1.6), (-10, -31, 0), (6, 34, 1.6), (18, -4, 0), (36, -36, 0))]
    fall, last = [], 1.7
    for k in range(18):
        t = k / 17 * last
        now = []
        for i, (a, b) in enumerate(zip(SWINGS[1], down)):
            w = smoothstep(0.10 + 0.07 * i, 0.72 + 0.09 * i, t) ** 1.6
            thrash = 3.6 * sin(pi * min(1, t / 0.8)) * (1 - w)
            now.append([tuple(Vector(p).lerp(Vector(q), w) + Vector((sin(9 * t + i + j * 0.7), 0, 0.8 + sin(11 * t + 2 * i - j * 0.8))) * thrash * j / 10) for j, (p, q) in enumerate(zip(a, b))])
        drop = smoothstep(0.15, 0.85, t) + 0.12 * sin(pi * smoothstep(0.85, 1.25, t))
        fall.append((t, dry(arm, {**reach(arm, now, 0, 14 + 10 * sin(pi * min(1, t / 0.3)) - 34 * drop), "tail": (0, 0, 5 * sin(7 * t) * (1 - t / last))})))
    play("fall", fall)
    play("dead", [(0, fall[-1][1]), (0.1, fall[-1][1])])


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_QUEENSPAWN"], "rig": "own",
                      "inferred": ["rear, belly and far side of the grub body"]})}
