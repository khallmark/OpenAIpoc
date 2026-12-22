"""Every clip of the shared human skeleton, in one file without geometry. All
suits play these, so a pose is changed here once and no suit is rebuilt.

A pose is a dictionary, and poses blend by blending their numbers:
  bone          degrees (x, y, z) about the model axes, on top of the parent
  move          shift of the hips
  gaze          where the face points, as (down, left, tilt), whatever the
                body does
  foot_l        the planted foot: (x, y, turn out, heel up, lift). A raised
                heel pivots on the toe and a raised toe on the heel
  ankle_l       a foot off the ground: (x, y, z, turn out, heel up)
  knee_l        direction the knee points
  grip          the weapon in the right hand: (x, y, z, down, left, tilt)
  support       how far the left hand is on the weapon's support point, 0 to 1
  palm_l        a free hand put somewhere: (x, y, z, down, left) of the wrist and
                the way the fingers point; press_l, 0 to 1, is how far it is there
  elbow_l       direction the elbow points while a hand is placed
  prop_l        how far that elbow rests on the ground instead, 0 to 1
  pad           extra height of knees and elbows on the ground, for a body that
                is thicker there than most (floor_parts.py)
Forward is -Y and left is +X. The legs are solved from the feet, so a planted
foot stays where it is while the body moves over it.
"""

from humanoid_parts import *

SUPPORT = Vector((0, -7.3, -0.67))  # Of the M4000. Other weapons need the left arm to reach again.
PALM = Vector((0.07, -0.13, -1.4))  # From the wrist to the grip socket of the right hand; mirrored on the left.
TOE, HEEL, SOLE = 2.95, 0.8, 1.75  # Toe and heel from the ankle, and the ankle's height. The boots do not bend.
KNEE, ELBOW = 1.28, 0.9  # Joints on the ground, with the skin and plates below them.
STEP = 1 / 24
WALK, RUN, SIDE, CRAWL = 24, 48, 6, 9  # Ground covered by one cycle, as in the original; its crawl covers 18.


def turn(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)]).to_matrix()


def facing(down=0, left=0, tilt=0):
    return turn(z=left) @ turn(x=down) @ turn(y=tilt)


def frame(along, front):
    d = along.normalized()
    f = (front - d * front.dot(d)).normalized()
    return Matrix((d, f, d.cross(f))).transposed()


def plant(foot, side):
    """Ankle position and foot rotation of a planted foot."""
    x, y, out, up, lift = foot
    yaw = turn(z=out if side == "l" else -out)
    pivot = Vector((0, -TOE if up > 0 else HEEL, -SOLE))
    return Vector((x, y, SOLE + lift)) + yaw @ (pivot - turn(x=up) @ pivot), yaw @ turn(x=up)


def grounded(hip, ankle, sole, l1, l2, point, pad):
    """A raised foot and its knee kept out of the floor. A knee that would sink
    stays on the ground and the foot slides along instead. A raised shin stands
    on the point of the knee, where there is less below the joint."""
    low = min((sole @ Vector((0, y, -SOLE))).z for y in (-TOE, HEEL))
    ankle = Vector((ankle.x, ankle.y, max(ankle.z, -low)))
    floor = KNEE + pad - 0.59 * smoothstep(1.2, 2.0, ankle.z - KNEE)
    far = ankle - hip
    d = min(far.length, (l1 + l2) * 0.9995)
    u = far.normalized()
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    knee = hip + u * k + (point - u * point.dot(u)).normalized() * math.sqrt(max(0, l1 * l1 - k * k))
    if knee.z >= floor:
        return ankle, point
    side = (point - u * point.dot(u)).normalized()
    out = Vector((knee.x - hip.x, knee.y - hip.y, 0)).normalized()
    knee = Vector((hip.x, hip.y, floor)) + out * math.sqrt(max(0, l1 * l1 - (hip.z - floor) ** 2))
    along = Vector((ankle.x - knee.x, ankle.y - knee.y, 0)).normalized()
    rise = ankle.z - floor
    moved = knee + along * math.sqrt(l2 * l2 - rise * rise) + Vector((0, 0, rise))
    u = (moved - hip).normalized()
    bent = (knee - hip) - u * (knee - hip).dot(u)
    if bent.dot(side) <= 0:
        # The leg is straight before the knee is up, so the foot comes up too.
        ankle.z = max(ankle.z, hip.z + (floor - hip.z) * (l1 + l2) / l1)
        return hip + (ankle - hip).normalized() * (l1 + l2), point
    # A nearly straight leg keeps facing where it did.
    return moved, side.lerp(bent.normalized(), min(1, bent.length / 0.8))


def propped(shoulder, wrist, l1, l2, point, pad):
    """The direction in which an elbow meets the ground, on the side it already
    points to. An arm that is too far up or out gets about as low as it can, but
    always bends to its side, so it cannot swing across under the shoulder. A raised
    forearm stands on the point of the elbow, where there is less below the joint."""
    far = wrist - shoulder
    d = min(far.length, (l1 + l2) * 0.9995)
    u = far.normalized()
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    down = u * u.z - Vector((0, 0, 1))
    fall = down.length * math.sqrt(max(0, l1 * l1 - k * k))
    low = ELBOW + pad - 0.8 * min(1, max(0, (wrist.z - ELBOW) / l2))
    c = min(0.95, max(-1, (shoulder.z + u.z * k - low) / max(fall, 1e-6)))
    side = u.cross(down).normalized()
    return down.normalized() * c + side * math.copysign(math.sqrt(1 - c * c), side.dot(point))


class Body:
    """Turns a described pose into the bone rotations that clip() takes."""

    def __init__(self, arm):
        self.at = {b.name: b.head_local.copy() for b in arm.data.bones}
        self.up = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}

    def solve(self, pose):
        at, world, head, out = self.at, {}, {}, {"move": pose.get("move", (0, 0, 0))}

        def put(bone, rotation=None):
            """Place a bone, by its own turn or by a rotation in the world."""
            parent = self.up[bone]
            base = world[parent] if parent else Matrix.Identity(3)
            head[bone] = head[parent] + base @ (at[bone] - at[parent]) if parent else at[bone].copy()
            if bone == "hips":
                head[bone] = head[bone] + Vector(out["move"])
            world[bone] = base @ turn(*pose.get(bone, (0, 0, 0))) if rotation is None else rotation
            out[bone] = (base.inverted() @ world[bone],)

        def reach(names, target, point, rest, end, share=0):
            a, b, c = (at[n] for n in names)
            upper, lower = b - a, c - b
            put(names[0])
            start, far = head[names[0]], target - head[names[0]]
            l1, l2 = upper.length, lower.length
            d = min(far.length, (l1 + l2) * 0.9995)
            u = far.normalized()
            k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
            p = (point - u * point.dot(u)).normalized()
            joint = start + u * k + p * math.sqrt(max(0, l1 * l1 - k * k))
            # Both halves turn about the joint's hinge, so a tight fold cannot flip one.
            hinge = u.cross(p)
            one, two = joint - start, start + u * d - joint
            put(names[0], frame(one, hinge.cross(one)) @ frame(upper, rest).transposed())
            low = frame(two, hinge.cross(two)) @ frame(lower, rest).transposed()
            if share:
                # The forearm carries part of the wrist's twist, as a real one does.
                q, axis = (low.transposed() @ end).to_quaternion(), lower.normalized()
                twist = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
                twist = (twist + pi) % TAU - pi
                low = low @ Matrix.Rotation(twist * share, 3, axis)
            put(names[1], low)
            put(names[2], end)

        for bone in ("root", "hips", "spine", "chest", "neck", "head"):
            put(bone)
        if "gaze" in pose:
            want = facing(*pose["gaze"])
            half = world["chest"].to_quaternion().slerp(want.to_quaternion(), 0.45).to_matrix()
            put("neck", half)
            put("head", want)
        for s in "lr":
            x = 1 if s == "l" else -1
            leg = [f"{n}_{s}" for n in ("thigh", "shin", "foot")]
            if f"ankle_{s}" in pose:
                px, py, pz, left, up = pose[f"ankle_{s}"]
                target, sole = Vector((px, py, pz)), turn(z=left * x) @ turn(x=up)
            else:
                target, sole = plant(pose[f"foot_{s}"], s)
            toe = sole @ Vector((0, -1, 0))
            knee = Vector(pose[f"knee_{s}"]) if f"knee_{s}" in pose else Vector((toe.x, min(toe.y, -0.5), 0))
            hip = head["hips"] + world["hips"] @ (at[leg[0]] - at["hips"])
            target, knee = grounded(hip, target, sole, (at[leg[1]] - at[leg[0]]).length, (at[leg[2]] - at[leg[1]]).length, knee, pose.get("pad", 0))
            reach(leg, target, knee, Vector((0, -1, 0)), sole)
            put(f"clavicle_{s}")
            arm = [f"{n}_{s}" for n in ("upperarm", "forearm", "hand")]
            for bone in arm:
                put(bone)
            wrist, palm, placed = head[arm[2]], world[arm[2]], 0
            targets = []
            if pose.get(f"press_{s}"):
                px, py, pz, down, left = pose[f"palm_{s}"]
                targets.append((pose[f"press_{s}"], Vector((px, py, pz)), turn(z=left * x) @ turn(x=down - 90)))
            held = 1 if s == "r" else pose.get("support", 0)
            if "grip" in pose and held:
                aim = facing(*pose["grip"][3:])
                hand, to = aim @ turn(x=-90), Vector(pose["grip"][:3])
                if s == "l":
                    hand, to = aim @ turn(x=-62) @ turn(y=38), to + aim @ SUPPORT
                targets.append((held, to - hand @ Vector((PALM.x * -x, PALM.y, PALM.z)), hand))
            for by, at_, hand in targets:
                wrist = wrist.lerp(at_, by)
                palm = palm.to_quaternion().slerp(hand.to_quaternion(), by).to_matrix()
                placed = max(placed, by)
            if placed and "grip" not in pose:
                wrist.z = max(wrist.z, 0.45 - min(0, (palm @ Vector((0, 0, -2.6))).z))
            if placed:
                # The elbow leaves its free direction as the hand leaves its own.
                free = head[arm[1]] - (head[arm[0]] + head[arm[2]]) / 2
                pole = free.normalized().lerp(Vector(pose[f"elbow_{s}"]).normalized(), placed)
                if pose.get(f"prop_{s}"):
                    low = propped(head[arm[0]], wrist, (at[arm[1]] - at[arm[0]]).length, (at[arm[2]] - at[arm[1]]).length, pole, pose.get("pad", 0))
                    pole = pole.lerp(low, pose[f"prop_{s}"])
                reach(arm, wrist, pole, Vector((0, 1, 0)), palm, 0.45 * placed)
        return out


# Heights follow the game's numbers for a person: 26.1 standing, 18.0 kneeling
# and 13.1 prone, less what elbows on the ground allow. A weapon is held where
# the sprites hold it, at the chest.

# At ease. The original stands with its feet together; here they are apart, the
# weight rests on the right leg and the left one is loose. The ankles are behind
# the hips, as in the sprites, which puts the body over the middle of the feet.
LEGS = {"move": (-0.55, -0.1, -0.17), "hips": (1, 4.4, 5), "spine": (2, -4.6, -3), "chest": (3, -1.6, -4), "gaze": (3, 3, 0),
        "foot_l": (2.6, -0.15, 24, 0, 0), "foot_r": (-2.15, 0.9, 14, 0, 0)}
LEFT = {"clavicle_l": (0, 5, 0), "upperarm_l": (4, -5, -12), "forearm_l": (-20, 0, 0), "hand_l": (-4, 0, -10)}
STAND = {**LEGS, **LEFT, "clavicle_r": (0, -3, 0), "upperarm_r": (8, 5, 12), "forearm_r": (-18, 0, 0), "hand_r": (-4, 0, 10)}
BOTH = {"support": 1, "clavicle_l": (0, 4, -10), "clavicle_r": (0, -2, 0), "elbow_l": (0.5, 0.1, -1), "elbow_r": (-0.35, 0.9, -0.9)}
ONE = {"clavicle_r": (0, -2, 4), "elbow_r": (-0.45, 1, -0.6)}
CARRY = {**LEGS, **BOTH, "chest": (2, -1.6, -13), "gaze": (3, 2, 0), "grip": (-3.55, -1.6, 15.4, 8, 44, 0)}
CARRY_ONE = {**LEGS, **LEFT, **ONE, "grip": (-3.5, -3.5, 14.9, 12, 8, 0)}
# Weapon under the shoulder, left side forward and the left arm long.
SHOULDER = {"support": 1, "clavicle_l": (0, 2, -14), "clavicle_r": (0, -4, 4), "elbow_l": (0.55, -0.1, -1), "elbow_r": (-0.9, 0.6, -0.6), "gaze": (4, 0, 0)}
AIM = {**SHOULDER, "move": (-0.1, -0.1, -0.35), "hips": (2, 0, -36), "spine": (2, 0, -9), "chest": (2, 0, -11),
       "foot_l": (1.55, -2.4, -6, 0, 0), "foot_r": (-1.75, 2.1, 42, 0, 0), "grip": (-2.7, -2.4, 17.6, 0, 0, 0)}
# One hand: the arm straight out and the right shoulder behind it.
OUT = {**LEFT, "clavicle_r": (0, 2, 12), "elbow_r": (-0.5, 0.2, -1), "gaze": (3, 0, 0)}
AIM_ONE = {**LEGS, **OUT, "spine": (2, -4.6, 2), "chest": (3, -1.6, 10), "grip": (-2.3, -7.4, 19.3, 0, 0, 0)}
# The same upper bodies on hips that face forward, to lay over moving legs.
FORWARD = {"move": (0, 0, -0.55), "hips": (3, 0, 0), "foot_l": (1.6, -1.2, 5, 0, 0), "foot_r": (-1.6, 1.2, 10, 0, 0)}
AIM_MOVING = {**AIM, **FORWARD, "spine": (3, 0, -26), "chest": (2, 0, -30)}
AIM_MOVING_ONE = {**AIM_ONE, **FORWARD, "spine": (2, 0, 4), "chest": (2, 0, 14)}

KNEES = {"move": (0, 1.2, -7.5), "hips": (6, 0, 2), "spine": (12, 0, 0), "chest": (10, 0, -3), "foot_r": (-1.75, -4.8, 6, 0, 0), "foot_l": (1.65, 8.2, 0, 80, 0.12),
         "knee_r": (-0.15, -1, 0.2), "knee_l": (0.12, -0.9, -0.5), "gaze": (2, 0, 0)}
KNEEL = {**KNEES, "clavicle_l": (0, 4, 0), "clavicle_r": (0, -3, 0), "upperarm_l": (-12, -3, -10), "forearm_l": (-52, 0, 0), "upperarm_r": (-42, 5, 6), "forearm_r": (-54, 0, 0), "hand_r": (26, 0, 0)}
KNEEL_LEFT = {k: KNEEL[k] for k in ("clavicle_l", "upperarm_l", "forearm_l")}
KNEEL_CARRY = {**KNEES, **BOTH, "chest": (8, 0, -13), "gaze": (3, 0, 0), "grip": (-3.5, -2.2, 10.4, 0, 44, 0)}
KNEEL_CARRY_ONE = {**KNEES, **KNEEL_LEFT, **ONE, "grip": (-3.7, -4.4, 9.9, 8, 6, 0)}
KNEEL_AIM = {**KNEES, **SHOULDER, "hips": (6, 0, -8), "spine": (8, 0, -22), "chest": (6, 0, -26), "grip": (-2.8, -3.0, 10.7, 0, 0, 0)}
KNEEL_AIM_ONE = {**KNEES, **OUT, **KNEEL_LEFT, "chest": (8, 0, 12), "grip": (-2.3, -8.4, 11.6, 0, 0, 0)}

# Face down with the chest up on the elbows.
FLAT = {"move": (0, -0.2, -10.7), "hips": (82, 0, 3), "spine": (-13, 0, 0), "chest": (-14, 0, 0), "ankle_l": (2.5, 11.75, 1.6, 24, 130), "ankle_r": (-2.4, 11.8, 1.4, 22, 134),
        "knee_l": (0.35, 0, -1), "knee_r": (-0.35, 0, -1), "gaze": (8, 0, 0)}
PRONE_LEFT = {"clavicle_l": (0, 0, -18), "upperarm_l": (-56, -6, -14), "forearm_l": (-76, 0, 0), "palm_l": (2.6, -9.9, 0.85, 0, -14), "press_l": 1, "elbow_l": (0.6, 0.5, -0.8), "prop_l": 1}
PRONE = {**FLAT, **PRONE_LEFT, "clavicle_r": (0, 0, 18), "upperarm_r": (-52, 6, 16), "forearm_r": (-84, 0, 0), "palm_r": (-2.4, -9.6, 0.85, 0, -20), "press_r": 1, "elbow_r": (-0.6, 0.5, -0.8), "prop_r": 1}
PRONE_CARRY = {**FLAT, "spine": (-13, -7, 0), "chest": (-8, -10, 0), "clavicle_l": (-4, 0, -33), "clavicle_r": (0, 0, 20), "grip": (-3.7, -7.9, 2.7, 0, 46, 0), "support": 1, "elbow_l": (1, 0, -0.6), "elbow_r": (-1, 0, -0.6), "prop_l": 1, "prop_r": 1}
PRONE_CARRY_ONE = {**FLAT, **PRONE_LEFT, "clavicle_r": (0, 0, 32), "grip": (-3.3, -10.2, 2.4, 0, 6, 0), "elbow_r": (-0.6, 0.4, -1), "prop_r": 1}
PRONE_AIM = {**FLAT, "hips": (82, 0, -14), "spine": (-12, -12, 0), "chest": (-5, -18, 0), "gaze": (2, 0, -5), "clavicle_l": (-6, 0, -48), "clavicle_r": (0, 5, 11), "grip": (-4.6, -5.9, 3.0, 0, 0, 0), "support": 1, "prop_l": 1, "prop_r": 1,
             "ankle_l": (5.1, 11.0, 1.6, 34, 130), "ankle_r": (0.5, 11.95, 1.4, 12, 134), "elbow_l": (1, 0, -0.6), "elbow_r": (-1, 0, -0.6)}
PRONE_AIM_ONE = {**FLAT, **PRONE_LEFT, "gaze": (3, 0, 0), "clavicle_r": (0, 4, 38), "grip": (-2.9, -11.1, 3.2, 0, 0, 0), "elbow_r": (-0.6, 0.2, -1), "prop_r": 1}

# In the air the legs trail behind a body that leans into the flight.
AIR = {"move": (0, -0.6, 0.6), "hips": (30, 0, 0), "spine": (-9, 0, 0), "chest": (-10, 0, 0), "gaze": (3, 0, 0), "ankle_l": (1.75, 5.1, 4.1, 8, 58), "ankle_r": (-1.6, 5.9, 4.5, 6, 64)}
LIFTED = (0, -2.6, 0.2)


def aloft(pose, chest=0):
    """The arms of a standing pose on the flying body."""
    arms = {k: v for k, v in pose.items() if k not in LEGS}
    if "grip" in pose:
        arms["grip"] = tuple(p + q for p, q in zip(pose["grip"], (*LIFTED, 0, 0, 0)))
    return {**AIR, **arms, "spine": (-9, 0, chest * 0.45), "chest": (-10, 0, chest * 0.55)}


FLY = {**aloft(STAND), "upperarm_l": (16, -6, -12), "upperarm_r": (20, 5, 12)}
FLY_CARRY, FLY_CARRY_ONE, FLY_AIM, FLY_AIM_ONE = aloft(CARRY, -13), aloft(CARRY_ONE), aloft(AIM, -56), aloft(AIM_ONE, 12)

# Lying where a fall ends, one arm up and the head on its side.
DEAD = {"move": (0.2, 0.0, -10.65), "hips": (87, 0, 6), "spine": (-2, 0, 3), "chest": (3, 0, 4), "gaze": (84, 8, 52), "ankle_l": (3.4, 11.4, 1.6, 30, 130), "ankle_r": (-1.9, 11.6, 1.4, 14, 134),
        "knee_l": (1, 0, -0.15), "knee_r": (-1, 0, -0.15), **{k: STAND[k] for k in STAND if k.startswith(("clavicle", "upperarm", "forearm", "hand"))},
        "palm_l": (4.9, -10.2, 0.75, 4, 10), "palm_r": (-4.9, -4.6, 0.75, 4, -28), "press_l": 1, "press_r": 1, "elbow_l": (1, 0.3, 0.1), "elbow_r": (-1, 0.5, 0.1)}


def sway(pose, breath, shift=0.0):
    """The same pose a little later: chest filling, weight drifting. Hands on
    a weapon ride with the chest."""
    add = {"chest": (-1.5 * breath, 0, 0), "clavicle_l": (0, -1.6 * breath, 0), "clavicle_r": (0, 1.6 * breath, 0), "move": (shift, 0.12 * shift, 0.05 * breath),
           "hips": (0, -1.6 * shift, 1.5 * shift), "spine": (0, 1.8 * shift, -1.2 * shift), "gaze": (-0.8 * breath, 5 * shift, 0)}
    if "grip" in pose:
        add["grip"] = (shift * 0.8, -0.05 * breath, 0.13 * breath, -0.5 * breath, 0, 0)
    return {k: tuple(p + q for p, q in zip(v, add.get(k, (0,) * len(v)))) if isinstance(v, tuple) else v for k, v in {**{k: (0, 0, 0) for k in add if k != "grip"}, **pose}.items()}


def rest(seconds, breaths, drift, pose, depth=1.0):
    """A loop of breathing and slow weight shifts. A body that rests on its elbows
    breathes less deep, or they would leave the ground."""
    return seconds, lambda t: sway(pose, depth * (0.5 - 0.5 * cos(TAU * breaths * t)), drift * sin(TAU * t) * (1 - 0.25 * cos(TAU * t)))


def loose(pose):
    """The same pose with its feet given as ankles, so that any two can be mixed."""
    out = dict(pose)
    for s, x in (("l", 1), ("r", -1)):
        if f"foot_{s}" in out:
            foot = out.pop(f"foot_{s}")
            out[f"ankle_{s}"] = (*plant(foot, s)[0], foot[2], foot[3])
        px, py, pz, left, up = out[f"ankle_{s}"]
        toe = turn(z=left * x) @ turn(x=up) @ Vector((0, -1, 0))
        out.setdefault(f"knee_{s}", (toe.x, min(toe.y, -0.5), 0))
    return out


def through(seconds, *keys):
    """One smooth move through poses, given as (time from 0 to 1, pose)."""
    poses = [(t, loose(p)) for t, p in keys]
    names = sorted({k for _, p in poses for k in p})
    wide = {k: next(len(p[k]) if isinstance(p[k], tuple) else 0 for _, p in poses if k in p) for k in names}

    def value(i, k):
        if k in poses[i][1]:
            v = poses[i][1][k]
        elif k.startswith(("palm", "elbow", "grip")):
            # Nothing is there yet, so wait at the nearest place it will be.
            v = min(((abs(poses[j][0] - poses[i][0]), p[k]) for j, (_, p) in enumerate(poses) if k in p), key=lambda q: q[0])[1]
        else:
            v = (0,) * wide[k]or 0
        return v if isinstance(v, tuple) else (v,)
    rows = [(t, *(n for k in names for n in value(i, k))) for i, (t, _) in enumerate(poses)]

    def at(t):
        numbers, out = iter(curve(rows, lerp(t, smoothstep(0, 1, t), 0.6))), {}
        for k in names:
            out[k] = tuple(next(numbers) for _ in range(wide[k])) if wide[k] else min(1, max(0, next(numbers)))
        return out
    return seconds, at


def stepping(seconds, a, b, left=(0.0, 0.5), right=(0.5, 1.0), lift=0.9):
    """From one stance to another. Each foot moves in its own share of the time,
    off the ground, and stands still for the rest."""
    a, b = loose(a), loose(b)
    _, body = through(seconds, (0, a), (1, b))

    def at(t):
        pose = body(t)
        for s, (t0, t1) in (("l", left), ("r", right)):
            p, q = a[f"ankle_{s}"], b[f"ankle_{s}"]
            k = smoothstep(t0, t1, t)
            far = min(1, math.dist(p[:3], q[:3]) / 1.5)
            x, y, z, out, up = (lerp(m, n, k) for m, n in zip(p, q))
            pose[f"ankle_{s}"] = (x, y, z + lift * far * sin(pi * k), out, up)
        return pose
    return seconds, at


def back(move, seconds=None):
    """A move played backwards."""
    return seconds or move[0], lambda t: move[1](1 - t)


def tilted(pose, up):
    """An aim turned up or down about the shoulder; the chest takes a part."""
    x, y, z, down, left, tilt = pose["grip"]
    pivot = Vector((-2.6, 0.2, 19.0))
    at = pivot + turn(x=-up) @ (Vector((x, y, z)) - pivot)
    lean = lambda bone, by: (pose[bone][0] - up * by, *pose[bone][1:])
    return {**pose, "grip": (*at, down - up, left, tilt), "chest": lean("chest", 0.2), "spine": lean("spine", 0.15), "gaze": lean("gaze", 0.85)}


def kick(pose, rise=7.0, back=0.7, give=1.0):
    """One shot: the weapon jumps back and up, the shoulder gives, then settles.
    A body that rests on its elbows gives less, or they would leave the ground."""
    def at(t):
        k = curve([(0, 0.0), (0.1, 1.0), (0.24, 0.62), (0.5, 0.1), (0.68, -0.05), (0.85, 0.0), (1, 0.0)], t)[0]
        x, y, z, down, left, tilt = pose["grip"]
        hit = {"grip": (x, y + back * k, z + 0.18 * k, down - rise * k, left, tilt - 1.5 * k)}
        for bone, by in (("chest", (-3.2 * give, 0, -2.5 * give)), ("spine", (-1.2 * give, 0, 0)), ("gaze", (-1.5, 0, 0)), ("move", (0, 0.12, 0))):
            hit[bone] = tuple(p + q * k for p, q in zip(pose.get(bone, (0, 0, 0)), by))
        return {**pose, **hit}
    return 0.375, at


def stride(phase, on, length, start, heel, swing):
    """One foot through a cycle: planted while it carries the body, then along
    `swing`, keys of (phase, y, z, heel up). Returns (y, z, heel up)."""
    def planted(p):
        t = p / on
        up = curve([(0, heel[0]), (0.16, 0.0), (heel[1], 0.0), (1, heel[2])], t)[0]
        ankle, _ = plant((0, start + length * p, 0, up, 0), "l")
        return ankle.y, ankle.z, up
    p = phase % 1
    if p <= on:
        return planted(p)
    e = 0.02
    return curve([(on - e, *planted(on - e)), (on, *planted(on)), *swing, (1, *planted(0)), (1 + e, *planted(e))], p)


def walking(t):
    pose = {}
    p = t % 1  # The left heel lands at the start.
    for s, q, x in (("l", p, 1), ("r", p + 0.5, -1)):
        y, z, up = stride(q, 0.60, WALK, -5.7, (-20, 0.5, 48), [(0.72, 4.3, 4.35, 58), (0.84, -1.6, 3.5, 18), (0.94, -5.9, 2.75, -16)])
        pose[f"ankle_{s}"] = (x * 1.3, y, z, 7, up)
        lead = cos(TAU * (q + 0.02))  # 1 when this leg is in front.
        pose[f"upperarm_{s}"] = (15 * lead + 5, x * -3, x * -7)
        pose[f"forearm_{s}"] = (-20 + 4 * lead, 0, 0)
        pose[f"clavicle_{s}"] = (0, x * 3, 0)
    lead, carry = cos(TAU * (p + 0.02)), sin(TAU * p)  # carry is 1 with the weight on the left leg.
    pose.update({"move": (0.38 * carry, 0, -0.72 - 0.5 * cos(2 * TAU * p)), "hips": (3, -2.4 * carry, -6 * lead), "spine": (2, 2.6 * carry, 5 * lead), "chest": (2, 0.8 * carry, 7 * lead), "gaze": (3, 0, 0)})
    return pose


def running(t):
    pose = {}
    p = (t - 0.11) % 1  # The left foot lands just after the start, as the right leg swings up behind.
    for s, q, x in (("l", p, 1), ("r", p + 0.5, -1)):
        y, z, up = stride(q, 0.30, RUN, -5.0, (-6, 0.42, 62), [(0.40, 8.6, 5.6, 88), (0.52, 6.3, 7.4, 98), (0.66, 0.0, 6.6, 70), (0.80, -5.0, 5.7, 22), (0.92, -7.3, 3.0, -8)])
        pose[f"ankle_{s}"] = (x * 0.95, y, z, 4, up)
        lead = cos(TAU * (q + 0.13))
        pose[f"upperarm_{s}"] = (4 + 44 * lead, x * -4, x * (-10 + 14 * lead))
        pose[f"forearm_{s}"] = (-78 + 26 * lead, 0, 0)
        pose[f"clavicle_{s}"] = (0, x * 2, x * 5 * lead)
    lead, carry = cos(TAU * (p + 0.13)), sin(TAU * (p + 0.10))
    pose.update({"move": (0.2 * carry, -0.2, -1.3 + 0.62 * cos(2 * TAU * (p + 0.33))), "hips": (7, -2 * carry, -9 * lead), "spine": (6, 1.5 * carry, 8 * lead), "chest": (5, 0.5 * carry, 12 * lead), "gaze": (4, 0, 0)})
    return pose


def backing(t):
    """The walk in reverse, upright and with quieter arms."""
    pose = walking(1 - t)
    pose["spine"] = (-1, *pose["spine"][1:])
    for s in "lr":
        x, y, z = pose[f"upperarm_{s}"]
        pose[f"upperarm_{s}"] = (x * 0.6, y, z)
    return pose


def sidestep(way):
    """Short side steps; way is 1 to the left. The feet never cross."""
    def at(t):
        pose, on = {**STAND, "move": (0, 0, -0.75 + 0.14 * cos(2 * TAU * t)), "hips": (3, 1.5 * way * sin(TAU * t), 0), "spine": (3, -1.5 * way * sin(TAU * t), 0), "chest": (3, 0, 0), "gaze": (3, 0, 0)}, 0.55
        for s, x in (("l", 1), ("r", -1)):
            p = (t + (0 if x == way else 0.5)) % 1
            if p <= on:
                along, up = SIDE * (on / 2 - p), 0
            else:
                k = (p - on) / (1 - on)
                along, up = SIDE * on * (smoothstep(0, 1, k) - 0.5), 1.1 * sin(pi * k)
            pose[f"foot_{s}"] = (x * 2.55 + way * along, 0.3, 8, 0, up)
        return pose
    return at


def crawling(pose):
    """On the elbows, opposite hand and knee together."""
    def at(t):
        out = dict(pose)
        for s, x, q in (("l", 1, t), ("r", -1, t + 0.5)):
            leg, arm = (q + 0.5) % 1, q % 1
            pull = lambda p: 0.5 - p * 2 if p < 0.5 else -cos(TAU * (p - 0.5)) * 0.5  # 0.5 ahead, -0.5 behind
            ahead, up = pull(leg), 0.5 * max(0, sin(TAU * (leg - 0.5)))
            out[f"ankle_{s}"] = (x * (2.5 + 0.5 * (ahead + 0.5)), 9.45 - CRAWL / 2 * ahead, 1.6 + up, 24, 130)
            out[f"knee_{s}"] = (x * 1.0, -0.2, 0.05)
            ahead, up = pull(arm), 0.8 * max(0, sin(TAU * (arm - 0.5)))
            if s == "l" and pose.get("support") or s == "r" and "grip" in pose:
                continue
            out.update({f"palm_{s}": (x * 2.7, -9.7 - CRAWL / 2 * ahead, 0.95 + up, 0, -14), f"press_{s}": 1, f"elbow_{s}": (x * 0.6, 0.5, -0.8)})
        roll = sin(TAU * t)
        down, side, left = pose["chest"]
        out["hips"], out["chest"] = (82, 0, 3 + 4 * roll), (down, side + 3 * roll, left - 7 * roll)
        if "grip" in pose:
            x, y, z, *aim = pose["grip"]
            out["grip"] = (x, y - 0.9 * sin(TAU * t), z + 0.25 * abs(cos(TAU * t)), *aim)
        return out
    return 1.0, at


def hovering(pose, lean=0, bank=0, seconds=3):
    """Afloat: a slow bob that the legs follow late. lean and bank are the way it flies."""
    def at(t):
        bob, late = 0.32 * sin(TAU * t), 0.32 * sin(TAU * (t - 0.14))
        out = dict(pose)
        x, y, z = pose["move"]
        out["move"] = (x, y, z + bob)
        out["hips"] = (30 + lean, bank, 0)
        out["spine"] = tuple(p - q for p, q in zip(pose["spine"], (lean * 0.3, bank * 0.4, 0)))
        for s, sign in (("l", 1), ("r", -1)):
            ax, ay, az, left, up = pose[f"ankle_{s}"]
            # The legs trail the hips by the same lean.
            swung = Vector((0, 0.1, 13.7)) + turn(lean, bank, 0) @ (Vector((ax, ay, az)) - Vector((0, 0.1, 13.7)))
            out[f"ankle_{s}"] = (swung.x, swung.y + sign * 0.35 * sin(TAU * t), swung.z + 1.5 * late, left, up + lean)
        if "grip" in pose:
            gx, gy, gz, *aim = pose["grip"]
            out["grip"] = (gx, gy, gz + bob * 0.95, *aim)
        return out
    return seconds, at


def carrying(moving, grip, bob, hands=BOTH):
    """A moving clip with the weapon in both hands across the body, or in the
    right one. It swings a little with the shoulders and lags behind the hips."""
    def at(t):
        pose = {k: v for k, v in moving(t).items() if not k.startswith(("upperarm", "forearm") if "support" in hands else ("upperarm_r", "forearm_r"))}
        late = moving(t - 0.06)["move"]
        swing = pose["chest"][2] / 12
        x, y, z, down, left, tilt = grip
        if "support" in hands:
            pose["chest"] = (pose["chest"][0], pose["chest"][1], pose["chest"][2] * 0.45 - 9)
        pose.update(hands)
        pose.update({"grip": (x + 0.8 * late[0] + 0.35 * swing, y - 0.3 * swing, z + late[2] * bob, down + 2 * swing, left + 4 * swing, tilt)})
        return pose
    return at


# Between stances. Both knees and the hands touch down on the way to the ground.
ALL_FOURS = {"move": (0, -0.4, -6.7), "hips": (46, 0, 0), "spine": (8, 0, 0), "chest": (4, 0, 0), "gaze": (28, 0, 0), "ankle_l": (1.7, 4.9, 2.2, 6, 122), "ankle_r": (-1.7, 4.7, 2.2, 6, 122),
             "knee_l": (0.15, -1, -0.4), "knee_r": (-0.15, -1, -0.4), "palm_l": (3.0, -8.2, 1.5, 38, 0), "press_l": 1, "elbow_l": (0.8, 0.6, 0.2),
             **{k: PRONE[k] for k in PRONE if k.startswith(("clavicle", "upperarm", "forearm"))}}
RIGHT_DOWN = {"palm_r": (-3.0, -8.2, 1.5, 38, 0), "press_r": 1, "elbow_r": (-0.8, 0.6, 0.2)}
SLUMP = {"move": (0, 0.9, -6.75), "hips": (10, 0, 4), "spine": (16, 0, 2), "chest": (14, 0, 4), "gaze": (48, 6, 8), "ankle_l": (1.9, 5.3, 2.3, 8, 124), "ankle_r": (-1.8, 5.1, 2.3, 6, 124),
         "knee_l": (0.2, -1, -0.4), "knee_r": (-0.2, -1, -0.4), "clavicle_l": (0, -4, 0), "clavicle_r": (0, 4, 0), "upperarm_l": (-14, -4, 0), "forearm_l": (-16, 0, 0), "upperarm_r": (-10, 4, 0), "forearm_r": (-12, 0, 0)}
BUCKLE = {**{k: v for k, v in SLUMP.items() if not k.startswith(("ankle", "knee"))}, "move": (0, 0.7, -3.6), "hips": (6, 0, 4), "spine": (12, 0, 2), "chest": (10, 0, 4), "gaze": (30, 5, 4), "foot_l": (2.6, -0.15, 24, 42, 0.1), "foot_r": (-2.15, 0.9, 14, 38, 0.1)}
PITCH = {**SLUMP, "move": (0.1, 0.6, -8.4), "hips": (58, 0, 5), "spine": (8, 0, 3), "chest": (8, 0, 4), "gaze": (72, 8, 26), "ankle_l": (2.4, 10.7, 2.0, 18, 126), "ankle_r": (-1.9, 10.5, 2.0, 10, 128), "knee_l": (0.3, 0, -1), "knee_r": (-0.3, 0, -1),
         "palm_l": (4.3, -8.6, 1.3, 30, 6), "palm_r": (-4.4, -6.2, 1.3, 30, -14), "press_l": 0.9, "press_r": 0.9, "elbow_l": (1, 0.5, 0.2), "elbow_r": (-1, 0.5, 0.2)}
DROPPED = {**SLUMP, "move": (0, 0.2, -4.5), "hips": (34, 0, 3), "ankle_l": (2.0, 6.2, 3.4, 12, 88), "ankle_r": (-1.8, 6.6, 3.4, 8, 92)}
# The front foot passes under the body on its way back, and an arm goes out.
PASSING = {"move": (0, 0.7, -6.7), "hips": (20, 0, 0), "ankle_r": (-1.75, 0.2, 4.0, 6, 62), "knee_r": (-0.15, -1, 0)}
SPRAWL = {**DEAD, "move": (0.1, -0.1, -10.6), "hips": (84, 0, 4), "spine": (-10, 0, 2), "chest": (-7, 0, 2), "gaze": (46, 4, 26), "palm_l": (4.4, -10.0, 1.6, 8, 4), "palm_r": (-4.4, -7.0, 1.6, 8, -14)}
CROUCH = {**STAND, "move": (0, 0.5, -3.6), "hips": (24, 0, 0), "spine": (12, 0, 0), "chest": (8, 0, 0), "gaze": (4, 0, 0), "upperarm_l": (42, -6, -10), "upperarm_r": (44, 6, 10), "forearm_l": (-26, 0, 0), "forearm_r": (-26, 0, 0)}
# Tucked in the air, as in the original's one frame of a jump.
TUCK = {**STAND, "move": (0, 0.6, 1.0), "hips": (22, 0, 0), "spine": (14, 0, 0), "chest": (10, 0, 0), "gaze": (6, 0, 0), "ankle_l": (1.5, -2.2, 7.2, 4, -4), "ankle_r": (-1.5, -0.4, 6.6, 4, 12),
        "upperarm_l": (28, -8, -8), "upperarm_r": (24, 8, 8), "forearm_l": (-46, 0, 0), "forearm_r": (-46, 0, 0)}
LEAP = {**STAND, "move": (0, -0.6, 0.6), "hips": (12, 0, 0), "spine": (4, 0, 0), "chest": (2, 0, 0), "gaze": (2, 0, 0), "ankle_l": (1.9, 1.2, 3.3, 10, 42), "ankle_r": (-1.8, 1.9, 3.3, 8, 44),
        "upperarm_l": (-48, -6, -6), "upperarm_r": (-44, 6, 6), "forearm_l": (-40, 0, 0), "forearm_r": (-40, 0, 0)}
LANDING = {**CROUCH, "move": (0, 0.7, -2.9), "upperarm_l": (-16, -14, -8), "upperarm_r": (-14, 14, 8), "forearm_l": (-44, 0, 0), "forearm_r": (-44, 0, 0)}
# A throw: wind up behind the head, step in, let go in front.
WIND = {**STAND, "move": (-0.4, 0.7, -0.5), "hips": (-3, 0, -16), "spine": (-5, 0, -10), "chest": (-8, 0, -20), "gaze": (-2, 0, 0), "foot_l": (2.0, -2.2, 6, 0, 1.3),
        "clavicle_r": (0, 10, -8), "upperarm_r": (-142, 26, -10), "forearm_r": (-84, 0, 0), "hand_r": (0, 0, 0), "upperarm_l": (-52, -8, 0), "forearm_l": (-34, 0, 0)}
RELEASE = {**STAND, "move": (0, -2.6, -1.9), "hips": (8, 0, 16), "spine": (8, 0, 8), "chest": (9, 0, 16), "gaze": (3, 0, 0), "foot_l": (2.0, -6.2, 6, 0, 0), "foot_r": (-2.15, 0.9, 14, 30, 0),
           "clavicle_r": (0, 6, 12), "upperarm_r": (-104, 6, 0), "forearm_r": (-16, 0, 0), "hand_r": (10, 0, 0), "upperarm_l": (34, -10, 0), "forearm_l": (-30, 0, 0)}
FOLLOW = {**RELEASE, "move": (0, -2.3, -1.9), "chest": (15, 0, 24), "upperarm_r": (-34, 4, 26), "forearm_r": (-22, 0, 0)}

HANDS = {"": (STAND, KNEEL, PRONE, FLY), "_one_handed": (CARRY_ONE, KNEEL_CARRY_ONE, PRONE_CARRY_ONE, FLY_CARRY_ONE), "_two_handed": (CARRY, KNEEL_CARRY, PRONE_CARRY, FLY_CARRY)}
AIMS = {"": (AIM, KNEEL_AIM, PRONE_AIM, FLY_AIM, AIM_MOVING), "_one_handed": (AIM_ONE, KNEEL_AIM_ONE, PRONE_AIM_ONE, FLY_AIM_ONE, AIM_MOVING_ONE)}
MOVES = {"walk": (1.0, walking), "walk_back": (1.0, backing), "strafe_left": (0.4, sidestep(1)), "strafe_right": (0.4, sidestep(-1)), "run": (0.75, running)}
RUN_GRIP = {"_one_handed": (-3.5, -5.2, 16.2, -22, 6, 0), "_two_handed": (-3.3, -4.1, 16.0, -4, 54, 0)}
WALK_GRIP = {"_one_handed": (-3.5, -4.0, 14.9, 10, 8, 0), "_two_handed": (-3.5, -2.2, 15.5, 6, 46, 0)}

# Every clip: name to (seconds, pose at a time from 0 to 1). A clip whose name
# ends in one_handed or two_handed goes with a weapon held that way; aim and
# fire are two-handed unless they say otherwise.
CLIPS = {}
for hands, (stand, kneel, prone, fly) in HANDS.items():
    CLIPS |= {f"idle{hands}": rest(6, 2, 0.28 if hands == "_two_handed" else 0.34, stand), f"kneel{hands}": rest(4, 1, 0.06, kneel), f"prone{hands}": rest(4, 1, 0.0, prone, 0.4),
              f"crawl{hands}": crawling(prone), f"fly{hands}": hovering(fly)}
    for name, (seconds, move) in MOVES.items():
        grip = (RUN_GRIP if name == "run" else WALK_GRIP).get(hands)
        CLIPS[name + hands] = (seconds, carrying(move, grip, 0.9 if name == "run" else 1.0, BOTH if hands == "_two_handed" else ONE) if grip else move)
    fours = {**ALL_FOURS, **(RIGHT_DOWN if not hands else {"grip": (-3.6, -7.4, 4.6, 6, 26, 0), "elbow_r": (-0.9, 0.7, 0)})}
    down, flat = stepping(0.5, stand, kneel, (0.3, 0.85), (0.0, 0.45)), through(0.6, (0, kneel), (0.26, {**fours, **PASSING, "gaze": (14, 0, 0), "spine": (14, 0, 0), "press_l": 0.4}), (0.52, fours), (1, prone))
    CLIPS |= {f"stand_to_kneel{hands}": down, f"kneel_to_stand{hands}": back(down), f"kneel_to_prone{hands}": flat, f"prone_to_kneel{hands}": back(flat)}
for hands, aims in AIMS.items():
    one, eased = bool(hands), HANDS[hands or "_two_handed"]
    for i, stance in enumerate(("", "_kneel", "_prone", "_fly", "_moving")):
        CLIPS[f"aim{stance}{hands}"] = hovering(aims[i]) if stance == "_fly" else rest(4, 1, 0.03 if i < 2 else 0.0, aims[i], 0.4 if stance == "_prone" else 1)
        CLIPS[f"fire{stance}{hands}"] = kick(aims[i], *((11, 0.45) if one else (3, 0.6) if stance == "_prone" else ()), give=0.2 if stance == "_prone" else 1)
        if stance != "_moving":
            CLIPS[f"raise{stance}{hands}"] = stepping(0.375, eased[i], aims[i])
            CLIPS[f"lower{stance}{hands}"] = back(CLIPS[f"raise{stance}{hands}"])
    for way, up in (("up", 32), ("down", -28)):
        CLIPS[f"aim_{way}{hands}"] = rest(4, 1, 0.03, tilted(aims[0], up))
        CLIPS[f"fire_{way}{hands}"] = kick(tilted(aims[0], up), *((11, 0.45) if one else ()))
CLIPS |= {
    "fly_forward": hovering(FLY, 16, seconds=1.5), "fly_back": hovering(FLY, -30, seconds=1.5), "fly_left": hovering(FLY, -8, -14, seconds=1.5), "fly_right": hovering(FLY, -8, 14, seconds=1.5),
    "jump": through(0.6, (0, STAND), (0.36, CROUCH), (0.72, LEAP), (1, TUCK)), "jump_air": rest(1, 1, 0.0, TUCK), "land": through(0.5, (0, TUCK), (0.45, LANDING), (1, STAND)),
    "throw": through(1.1, (0, STAND), (0.34, WIND), (0.52, RELEASE), (0.66, FOLLOW), (1, STAND)),
    "fall": through(1.0, (0, STAND), (0.25, BUCKLE), (0.5, SLUMP), (0.76, PITCH), (1, DEAD)), "fall_kneel": through(0.75, (0, KNEEL), (0.22, {**SLUMP, **PASSING, "gaze": (30, 4, 4)}), (0.42, SLUMP), (0.68, PITCH), (1, DEAD)),
    "fall_prone": through(0.4, (0, PRONE), (0.5, SPRAWL), (1, DEAD)), "fall_fly": through(0.6, (0, FLY), (0.4, DROPPED), (0.7, PITCH), (1, DEAD)),
    "downed": (4, lambda t: {**DEAD, "chest": (3 - 1.2 * (0.5 - 0.5 * cos(TAU * t)), 0, 4)}), "dead": (1 / 24, lambda t: DEAD),
}
CLIPS["get_up"] = back(CLIPS["fall"], 1.3)


def build():
    # Keys are dense, so straight lines between them keep a loop's speed even.
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    arm = skeleton()
    body = Body(arm)
    for name, (seconds, at) in CLIPS.items():
        n = round(seconds / STEP)
        clip(arm, name, [((k - 1) * STEP, body.solve(at(k / n))) for k in range(n + 1)])


USES = ["humanoid_parts.py"]
MODELS = {"humanoid-clips": (build, {"kind": "clips", "space": "ground", "status": "pilot", "rig": "humanoid"})}
