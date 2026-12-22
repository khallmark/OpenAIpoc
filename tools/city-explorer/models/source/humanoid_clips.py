"""Every clip of the shared human skeleton, in one file without geometry. All
suits play these, so a pose is changed here once and no suit is rebuilt."""

from humanoid_parts import *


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


def build():
    animate(skeleton())


USES = ["humanoid_parts.py"]
MODELS = {"humanoid-clips": (build, {"kind": "clips", "space": "ground", "status": "pilot", "rig": "humanoid"})}
