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
  elbow_l       direction the elbow points while a hand holds the weapon
Forward is -Y and left is +X. The legs are solved from the feet, so a planted
foot stays where it is while the body moves over it.
"""

from humanoid_parts import *

SUPPORT = Vector((0, -7.3, -0.67))  # Of the M4000. Other weapons need the left arm to reach again.
PALM = Vector((0.07, -0.13, -1.4))  # From the wrist to the grip socket of the right hand; mirrored on the left.
TOE, HEEL, SOLE = 2.95, 0.8, 1.75  # Toe and heel from the ankle, and the ankle's height. The boots do not bend.
STEP = 1 / 24
WALK, RUN = 24, 48  # Ground covered by one cycle, as in the original.


def turn(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)]).to_matrix()


def facing(down=0, left=0, tilt=0):
    return turn(z=left) @ turn(x=down) @ turn(y=tilt)


def frame(along, front):
    d = along.normalized()
    f = (front - d * front.dot(d)).normalized()
    return Matrix((d, f, d.cross(f))).transposed()


def blend(a, b, t):
    """Numbers part way between two poses. A foot must be described alike in both."""
    out = {}
    for k in {**a, **b}:
        u, v = a.get(k), b.get(k)
        if k == "support":
            out[k] = lerp(u or 0, v or 0, t)
            continue
        n = len(u or v)
        out[k] = tuple(lerp(p, q, t) for p, q in zip(u or (0,) * n, v or (0,) * n))
    return out


def plant(foot, side):
    """Ankle position and foot rotation of a planted foot."""
    x, y, out, up, lift = foot
    yaw = turn(z=out if side == "l" else -out)
    pivot = Vector((0, -TOE if up > 0 else HEEL, -SOLE))
    return Vector((x, y, SOLE + lift)) + yaw @ (pivot - turn(x=up) @ pivot), yaw @ turn(x=up)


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
            put(names[0], frame(joint - start, p) @ frame(upper, rest).transposed())
            low = frame(start + u * d - joint, p) @ frame(lower, rest).transposed()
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
            reach(leg, target, knee, Vector((0, -1, 0)), sole)
            put(f"clavicle_{s}")
            arm = [f"{n}_{s}" for n in ("upperarm", "forearm", "hand")]
            for bone in arm:
                put(bone)
            held = 1 if s == "r" else pose.get("support", 0)
            if "grip" not in pose or not held:
                continue
            aim = facing(*pose["grip"][3:])
            if s == "r":
                palm, to = aim @ turn(x=-90), Vector(pose["grip"][:3])
            else:
                palm, to = aim @ turn(x=-62) @ turn(y=38), Vector(pose["grip"][:3]) + aim @ SUPPORT
            wrist = to - palm @ Vector((PALM.x * -x, PALM.y, PALM.z))
            if held < 1:
                free = head[arm[2]], world[arm[2]]
                wrist = free[0].lerp(wrist, held)
                palm = free[1].to_quaternion().slerp(palm.to_quaternion(), held).to_matrix()
            reach(arm, wrist, Vector(pose[f"elbow_{s}"]), Vector((0, 1, 0)), palm, 0.45)
        return out


# Heights follow the game's numbers for a person, so that hits and shots line
# up with the body: 26.1 standing, 18.9 kneeling and 14.5 prone, with shots
# leaving at 23.2, 16.0 and 11.6. Prone is as high as elbows on the ground allow.

# At ease. The original stands with its feet together; here they are apart, the
# weight rests on the right leg and the left one is loose. The ankles are behind
# the hips, as in the sprites, which puts the body over the middle of the feet.
LEGS = {"move": (-0.55, -0.1, -0.17), "hips": (1, 4.4, 5), "spine": (2, -4.6, -3), "chest": (3, -1.6, -4), "gaze": (3, 3, 0),
        "foot_l": (2.6, -0.15, 24, 0, 0), "foot_r": (-2.15, 0.9, 14, 0, 0)}
STAND = {**LEGS, "clavicle_l": (0, 5, 0), "clavicle_r": (0, -3, 0), "upperarm_l": (0, -6, -16), "forearm_l": (-37, 0, 0), "hand_l": (-6, 0, -14),
         "upperarm_r": (7, 5, 14), "forearm_r": (-24, 0, 0), "hand_r": (-6, 0, 12)}
CARRY = {**LEGS, "chest": (2, -1.6, -13), "gaze": (3, 2, 0), "clavicle_l": (0, 4, -10), "clavicle_r": (0, -2, 0), "grip": (-3.55, -1.6, 15.4, 8, 44, 0), "support": 1,
         "elbow_l": (0.8, 0.1, -1), "elbow_r": (-0.75, 0.9, -0.5)}
# Weapon in the shoulder, left side forward.
AIM = {"move": (-0.1, -0.1, -0.35), "hips": (2, 0, -34), "spine": (3, 0, -5), "chest": (3, 0, -6), "gaze": (5, 0, -4), "clavicle_l": (0, -2, -14), "clavicle_r": (0, 5, 6),
       "foot_l": (1.55, -2.4, -6, 0, 0), "foot_r": (-1.75, 2.1, 42, 0, 0), "grip": (-2.75, -3.0, 21.6, 0, 0, 0), "support": 1, "elbow_l": (0.55, -0.1, -1), "elbow_r": (-0.9, 0.3, -0.8)}
# The same upper body on hips that face forward, to lay over moving legs.
AIM_MOVING = {**AIM, "move": (0, 0, -0.55), "hips": (3, 0, 0), "spine": (4, 0, -21), "chest": (3, 0, -24), "foot_l": (1.6, -1.2, 5, 0, 0), "foot_r": (-1.6, 1.2, 10, 0, 0)}

KNEES = {"move": (0, 0.2, -6.95), "hips": (4, 0, 2), "spine": (8, 0, 0), "chest": (7, 0, -3), "foot_r": (-1.75, -4.8, 6, 0, 0), "foot_l": (1.65, 5.0, 0, 62, 0.15),
         "knee_r": (-0.15, -1, 0.2), "knee_l": (0.12, -0.9, -0.5)}
KNEEL = {**KNEES, "gaze": (2, 0, 0), "clavicle_l": (0, 4, 0), "clavicle_r": (0, -3, 0), "upperarm_l": (-12, -3, -10), "forearm_l": (-52, 0, 0), "upperarm_r": (-37, 0, 6), "forearm_r": (-44, 0, 0), "hand_r": (14, 0, 0)}
KNEEL_CARRY = {**KNEES, "chest": (7, 0, -13), "gaze": (3, 0, 0), "clavicle_l": (0, 4, -10), "grip": (-3.5, -2.2, 10.9, 0, 44, 0), "support": 1, "elbow_l": (0.8, 0.1, -1), "elbow_r": (-0.8, 0.9, -0.4)}
KNEEL_AIM = {**KNEES, "move": (0, 0.2, -6.65), "hips": (4, 0, -20), "spine": (9, 0, -11), "chest": (9, 0, -13), "gaze": (6, 0, -4), "clavicle_l": (0, -2, -14), "clavicle_r": (0, 5, 6),
             "grip": (-2.85, -3.1, 14.7, 0, 0, 0), "support": 1, "elbow_l": (0.55, -0.1, -1), "elbow_r": (-0.9, 0.3, -0.8)}

# Face down with the chest up on the elbows.
FLAT = {"move": (0, -0.2, -10.7), "hips": (82, 0, 3), "spine": (-17, 0, 0), "chest": (-17, 0, 0), "ankle_l": (2.5, 11.75, 1.6, 24, 130), "ankle_r": (-2.4, 11.8, 1.4, 22, 134), "knee_l": (0.35, 0, -1), "knee_r": (-0.35, 0, -1)}
PRONE = {**FLAT, "gaze": (8, 0, 0), "clavicle_l": (0, 0, -6), "clavicle_r": (0, 0, 6), "upperarm_l": (-56, -6, -14), "forearm_l": (-76, 0, 0), "upperarm_r": (-52, 6, 16), "forearm_r": (-84, 0, 0)}
PRONE_AIM = {**FLAT, "hips": (82, 0, -14), "chest": (-20, -13, 0), "gaze": (2, 0, -5), "clavicle_l": (-6, 0, -4), "clavicle_r": (0, 5, 8), "grip": (-3.2, -6.9, 6.0, 0, 0, 0), "support": 1,
             "ankle_l": (5.1, 11.0, 1.6, 34, 130), "ankle_r": (0.5, 11.95, 1.4, 12, 134), "elbow_l": (0.5, 0.2, -1), "elbow_r": (-0.75, 0.3, -1)}


def sway(pose, breath, shift=0.0):
    """The same pose a little later: chest filling, weight drifting. Hands on
    a weapon ride with the chest."""
    add = {"chest": (-1.5 * breath, 0, 0), "clavicle_l": (0, -1.6 * breath, 0), "clavicle_r": (0, 1.6 * breath, 0), "move": (shift, 0.12 * shift, 0.05 * breath),
           "hips": (0, -1.6 * shift, 1.5 * shift), "spine": (0, 1.8 * shift, -1.2 * shift), "gaze": (-0.8 * breath, 5 * shift, 0)}
    if "grip" in pose:
        add["grip"] = (shift * 0.8, -0.05 * breath, 0.13 * breath, -0.5 * breath, 0, 0)
    return {k: tuple(p + q for p, q in zip(v, add.get(k, (0,) * len(v)))) if k != "support" else v for k, v in {**{k: (0, 0, 0) for k in add if k != "grip"}, **pose}.items()}


def rest(seconds, breaths, drift, pose):
    """A loop of breathing and slow weight shifts."""
    return seconds, lambda t: sway(pose, 0.5 - 0.5 * cos(TAU * breaths * t), drift * sin(TAU * t) * (1 - 0.25 * cos(TAU * t)))


def kick(pose, rise=7.0, back=0.7):
    """One shot: the weapon jumps back and up, the shoulder gives, then settles."""
    def at(t):
        k = curve([(0, 0.0), (0.1, 1.0), (0.24, 0.62), (0.5, 0.1), (0.68, -0.05), (0.85, 0.0), (1, 0.0)], t)[0]
        x, y, z, down, left, tilt = pose["grip"]
        hit = {"grip": (x, y + back * k, z + 0.18 * k, down - rise * k, left, tilt - 1.5 * k)}
        for bone, by in (("chest", (-3.2, 0, -2.5)), ("spine", (-1.2, 0, 0)), ("gaze", (-1.5, 0, 0)), ("move", (0, 0.12, 0))):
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
        pose[f"upperarm_{s}"] = (19 * lead - 1, 0, x * -7)
        pose[f"forearm_{s}"] = (-29 + 9 * lead, 0, 0)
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


def carrying(moving, grip, bob):
    """A moving clip with the weapon across the body in both hands. It swings
    a little with the shoulders and lags behind the hips."""
    def at(t):
        pose = {k: v for k, v in moving(t).items() if not k.startswith(("upperarm", "forearm"))}
        late = moving(t - 0.06)["move"]
        swing = pose["chest"][2] / 12
        x, y, z, down, left, tilt = grip
        pose["chest"] = (pose["chest"][0], pose["chest"][1], pose["chest"][2] * 0.45 - 9)
        pose["clavicle_l"], pose["clavicle_r"] = (0, 4, -10), (0, -2, 0)
        pose.update({"grip": (x + 0.8 * late[0] + 0.35 * swing, y - 0.3 * swing, z + late[2] * bob, down + 2 * swing, left + 4 * swing, tilt), "support": 1,
                     "elbow_l": (0.8, 0.1, -1), "elbow_r": (-0.8, 0.9, -0.5)})
        return pose
    return at


CLIPS = {
    "idle": rest(6, 2, 0.34, STAND), "idle_two_handed": rest(6, 2, 0.28, CARRY),
    "walk": (1.0, walking), "walk_two_handed": (1.0, carrying(walking, (-3.5, -2.2, 15.5, 6, 46, 0), 1.0)),
    "run": (0.75, running), "run_two_handed": (0.75, carrying(running, (-3.3, -4.1, 16.0, -4, 54, 0), 0.9)),
    "kneel": rest(4, 1, 0.06, KNEEL), "kneel_two_handed": rest(4, 1, 0.06, KNEEL_CARRY), "prone": rest(4, 1, 0.0, PRONE),
    "aim": rest(4, 1, 0.03, AIM), "aim_kneel": rest(4, 1, 0.03, KNEEL_AIM), "aim_prone": rest(4, 1, 0.0, PRONE_AIM), "aim_moving": rest(4, 1, 0.0, AIM_MOVING),
    "fire": kick(AIM), "fire_kneel": kick(KNEEL_AIM), "fire_prone": kick(PRONE_AIM, 4.5, 0.6), "fire_moving": kick(AIM_MOVING),
}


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
