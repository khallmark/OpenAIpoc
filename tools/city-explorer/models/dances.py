"""Bake viewer-only loops: blender -b -t 2 --python-exit-code 1 -P dances.py"""

import sys
from math import cos, sin, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "source")]
sys.dont_write_bytecode = True

import bpy
from mathutils import Matrix, Quaternion, Vector
import levels
import humanoid_clips as human
import brainsucker
import hyperworm
import multiworm
import overspawn
import popper
import skirt_parts
from balloon_dress import balloon_dress
from wrap_skirt import wrap_skirt
from creature_parts import act, carry, reach, reset, rig, rotation, smoothstep

ROUTINES = {"swing": 2, "shuffle": 2, "robot": 2, "victory": 2, "salute": 2, "breakbeat": 6, "power": 6}


def power(t):
    # Roll onto the shoulders for two windmills, straighten into a headspin,
    # then push up and hold a split freeze before kicking back to standing.
    s = 6 * t
    roll = smoothstep(0.12, 0.72, s)
    invert = smoothstep(2.1, 2.65, s)
    land = smoothstep(5.18, 5.92, s)
    push = smoothstep(3.86, 4.3, s) - smoothstep(5.18, 5.54, s)
    yaw = 720 * smoothstep(0.38, 2.48, s) + 1260 * smoothstep(2.38, 4.03, s) + 180 * land
    pitch = (-111 * roll - 69 * invert) * (1 - land)
    return rotation((pitch, 0, yaw)), roll - land, invert - land, push


def floorwork(body, t, skirt):
    turn, down, inverted, freeze = power(t)
    mill = down - inverted
    scissors = sin(tau * 6 * t) * (down - freeze)
    tuck = sin(tau * down / 2)
    pose = {"neck": (29 * mill, 0, 0), "head": (22 * mill, 0, 0)}
    for side, sign in (("l", 1), ("r", -1)):
        split = 58 * mill + 26 * inverted + 24 * freeze + 12 * sign * scissors
        pose[f"thigh_{side}"] = (-40 * tuck - 21 * mill - 16 * sign * scissors,
                                -sign * (6 + split * (0.44 if skirt else 1)), 0)
        pose[f"shin_{side}"] = (80 * tuck + (62 if sign == 1 else 4) * freeze + 9 * inverted, 0, 0)
        pose[f"foot_{side}"] = (-40 * tuck + 25 * down, 0, 0)
        # Keep the weapon hand out to the side, support the freeze on the left palm.
        reach_up = freeze if sign == 1 else 0
        spread = 23 + 43 * mill + 66 * inverted + 81 * reach_up
        pose[f"upperarm_{side}"] = (-32 * mill, -sign * spread, 0)
        pose[f"forearm_{side}"] = (-20 * (1 - inverted) - 18 * mill, 0, 0)
        pose[f"hand_{side}"] = (85 * reach_up, 0, 0)

    # The clip has no mesh. Track the support joints in the fitted skeleton
    # so a change of pivot doesn't swing the dancer around the rig origin.
    at = body.at
    points, axes = {"root": Vector()}, {"root": turn}
    for bone, parent in body.up.items():
        if parent:
            points[bone] = points[parent] + axes[parent] @ (at[bone] - at[parent])
            axes[bone] = axes[parent] @ rotation(pose.get(bone, (0, 0, 0)))
    pivot = points["hips"].lerp(points["chest"], down).lerp(points["head"], inverted)
    pivot = pivot.lerp(points["hand_l"], freeze)
    contact = {"head": 3.4, "chest": 2.4, "hips": 2.1, "neck": 1.8}
    for side in "lr":
        contact.update({f"foot_{side}": human.SOLE, f"shin_{side}": 1.1,
                        f"upperarm_{side}": 1.5, f"forearm_{side}": 1, f"hand_{side}": 0.75})
    height = max(radius - points[bone].z for bone, radius in contact.items())
    pose["root"] = {"turn": turn, "move": (-pivot.x, -pivot.y, height)}
    return pose


def spin(t):
    return 720 * smoothstep(4.15, 5.45, 6 * t)


def rhythm(name, t):
    # Four beats: direction, downbeat, signed heel kick, offbeat accent.
    a = tau * t
    if name == "breakbeat":
        beat = 6 * t
        if beat < 2:
            return rhythm("robot", beat / 2)
        # Sink, sweep each leg out, then lock into a low double turn.
        low = smoothstep(2, 2.34, beat) * (1 - smoothstep(5.5, 5.92, beat))
        kick = sin(tau * (beat - 2) / 2) ** 3 if beat < 4 else -smoothstep(4, 4.15, beat)
        return 1 - low + 0.88 * kick * low, low, kick * low, 1 - low - low * cos(tau * beat)
    if name == "victory":
        # Two small cheers and a longer, held finish.
        cheer = sin(2 * a if t < 0.5 else a) ** 2
        return 0.68 * sin(a), 1 - cheer, 0, cheer
    if name == "salute":
        return sin(a), (1 + cos(2 * a)) / 2, 0, sin(3 * a)
    if name == "robot":
        stops = [(1, 0, 0, 1), (1, 1, 0, -1), (0, 1, 0, 1), (-1, 0, 0, 1),
                 (-1, 1, 0, -1), (0, 0, 0, -1), (0, 1, 0, 1), (1, 1, 0, 0)]
        i = int(t * 8) % 8
        u = smoothstep(0.55, 1, t * 8 % 1)
        return tuple(x + (y - x) * u for x, y in zip(stops[i], stops[(i + 1) % 8]))
    if name == "shuffle":
        return sin(2 * a), cos(2 * a) ** 2, sin(2 * a) ** 3, cos(a)
    return sin(a) * (1 + 0.32 * cos(2 * a)) * 1.4, cos(2 * a) ** 2, 0, sin(2 * a)


def stride(name, t, skirt=False):
    side, dip, kick, snap = rhythm(name, t)
    pose = {"move": (1.45 * side, 0, -1.05 - 1.55 * dip), "hips": (0, -5 * side, 12 * side),
            "spine": (5 * dip, -7 * side, -14 * side), "chest": (0, -4 * side, -14 * side),
            "gaze": (8 * dip, -18 * side, 5 * snap)}
    floorwork = name == "breakbeat" and t >= 1 / 3
    if floorwork:
        # A narrow hem needs a higher stance and a shorter sweep.
        pose["move"] = (1.45 * side, 1.6 * dip, -1.05 - (2.1 if skirt else 6.9) * dip)
        pose["spine"] = (-14 * dip, -7 * side + 25 * kick, -14 * side)
        pose["chest"] = (10 * dip, -4 * side + 13 * kick, -14 * side + 32 * kick)
    for s, sign in (("l", 1), ("r", -1)):
        lift = max(0, -sign * kick)
        pose[f"foot_{s}"] = (sign * (3.1 + lift), 3.6 * lift, 14, 35 * lift, 3.2 * lift)
        if floorwork:
            if skirt:
                lift *= 0.6
            pose[f"foot_{s}"] = (sign * (3.1 + 4 * lift), -6.1 * lift, 14 + 23 * lift, -25 * lift, 2.2 * lift)
            if not skirt:
                pose[f"knee_{s}"] = (sign * (0.25 + dip), -1, 1.4 * lift)
            arm = (-24 * dip, -sign * (52 + 26 * dip) - 32 * side + 85 * kick, 0)
            elbow = -86 * sign * (1 - dip) - 14 * dip
        elif name == "victory":
            arm = (-18, -sign * (58 + 85 * snap), 0)
            elbow = -68 + 55 * snap
        elif name == "salute":
            arm = (-28, -sign * (78 + 13 * snap) - 66 * side, 0)
            elbow = -50 + 44 * sign * side
        elif name == "swing":
            arm = (-38 + 32 * sign * side, -sign * 37 - 63 * side, -sign * 9)
            elbow = -22 + 17 * sign * side
        elif name == "shuffle":
            arm = (-16 - 52 * sign * side, -sign * (22 + 13 * snap), 0)
            elbow = -55 - 24 * sign * side
        else:
            arm = (-16 + 16 * snap, -sign * 52 - 32 * side, 0)
            elbow = -86 * sign * snap
        pose[f"upperarm_{s}"] = arm
        pose[f"forearm_{s}"] = (elbow, 0, 0)
        pose[f"hand_{s}"] = (30 * snap if name in ("robot", "breakbeat") else -8, 0, 0)
    return pose


def dancer(body, name, t, skirt=False):
    if name == "power":
        return floorwork(body, t, skirt)
    solved = body.solve(stride(name, t, skirt))
    if name == "breakbeat" and t > 2 / 3:
        # Pivot at the supporting ankle, not the centre of the rig.
        turn = rotation((0, 0, spin(t)))
        pivot = Vector((-3.1, 0, 0))
        solved["root"] = ({"turn": turn, "move": pivot - turn @ pivot},)
    return {**{b: v[0] for b, v in solved.items() if b != "move"},
            "hips": {"turn": solved["hips"][0], "move": solved["move"]}}


def rigid(name, t):
    if name == "power":
        turn, down, _, freeze = power(t)
        return {"root": {"turn": turn, "move": (0, 0, 0.12 * down + 0.15 * freeze)}}
    side, dip, kick, snap = rhythm(name, t)
    return {"root": {"turn": (10 * snap, 16 * side, 27 * side + (spin(t) if name == "breakbeat" else 0)),
                     "move": (0.09 * side, 0, 0.085 * (1 - dip) + 0.11 * abs(kick))}}


def biped(bones, name, t):
    side, dip, kick, snap = rhythm(name, t)
    depth = bones["hips"][1].z
    move = (0.085 * depth * side, 0, -depth * (0.09 + 0.11 * dip))
    tilt = (0, -3 * side, 8 * side)
    body = carry(bones, "hips", tilt, move)
    pose = {"hips": {"move": move, "turn": tilt}, "chest": (6 * dip, -10 * side, -22 * side),
            "neck": (8 * snap, 4 * side, 10 * side)}
    arms = stride(name, t)
    for s, sign in (("l", 1), ("r", -1)):
        for part in ("upperarm", "forearm", "hand"):
            key = f"{part}_{s}"
            pose[key] = arms[key]
        pose[f"claw_{s}"] = (-32 * sign * side, 0, 18 * sign * dip)
        pose[f"barrel_{s}"] = (22 * sign * side, 0, 12 * sign * dip)
        pose[f"arm_{s}"] = (15 * snap, -46 * side, -25 * sign * dip)
        if name in ("victory", "salute"):
            raise_arm = snap if name == "victory" else (1 + sign * side) / 2
            pose[f"arm_{s}"] = (-45 * raise_arm, -sign * (20 + 68 * raise_arm), 0)
            pose[f"claw_{s}"] = (-50 * raise_arm, 0, 24 * sign * dip)
            pose[f"barrel_{s}"] = (-42 * raise_arm, 0, 12 * sign * dip)
        thigh, shin, foot = (f"{part}_{s}" for part in ("thigh", "shin", "foot"))
        lift = max(0, -sign * kick)
        goal = bones[foot][1] + depth * Vector((0.04 * sign, 0.22 * lift, 0.38 * lift))
        pose.update(reach(bones, thigh, shin, goal, (0.15 * sign, -1, 0), body))
        up = body.to_3x3() @ rotation(pose[thigh]) @ rotation(pose[shin])
        pose[foot] = up.inverted() @ rotation((28 * lift, 0, 0))
    return pose


def creature(key, bones, name, t):
    if name == "power":
        turn, down, _, freeze = power(t)
        # Anchored broods, worms and tentacles ripple instead of leaving their base.
        phase = (6 * t - min(1, max(0, 6 * t - 4.25))) % 1
        pose = flourish(key, bones, "salute", phase)
        if "hips" in bones and key != "overspawn":
            center = bones["hips"][1]
            lowest = min((turn @ (head - center)).z for _, head, _ in bones.values())
            height = (1 - down) * center.z + down * (-lowest + center.z * (0.19 + 0.23 * freeze))
            pose["root"] = {"turn": turn, "move": Vector((0, 0, height)) - turn @ center}
        return pose
    pose = flourish(key, bones, name, t)
    if name == "breakbeat" and key not in ("queenspawn", "multiworm", "hyperworm") and "hips" in bones:
        pose["root"] = (0, 0, spin(t))
    # Lift the entire solved pose so the feet land together. Broods stay anchored.
    if name == "victory" and ("thigh_l" in bones or key in ("brainsucker", "popper")):
        height = bones["hips"][1].z
        jump = max(0, rhythm(name, t)[3] - 0.35) / 0.65
        pose["root"] = {"move": (0, 0, height * jump * (0.42 if t < 0.5 else 0.77))}
    return pose


def flourish(key, bones, name, t):
    side, dip, kick, snap = rhythm(name, t)
    if key == "brainsucker":
        v = brainsucker.LOW | {"body": (0.65 * side, -0.4, -0.2 - 0.9 * dip), "tilt": (5 * snap, 9 * side, 0),
                               "head": (-12 + 17 * snap, 0, -26 * side), "curl": 31 * side}
        if name in ("victory", "salute"):
            v.update(trunk=tuple(-28 * snap + 12 * sin(tau * t - i) for i in range(3)), curl=44 * side)
        for leg, sign in zip(("fl", "fr", "rl", "rr"), (1, -1, -1, 1)):
            v[leg] = (*v[leg][:2], 1.3 * max(0, sign * kick))
        return brainsucker.solve(v)
    if key == "popper":
        v = popper.STAND | {"body": (0.9 * side, 0, -0.6 - dip), "tilt": (3 * snap, -8 * side, 0),
                            "look": 35 * side, "twist": 13 * snap, "jaw": 24 * dip}
        for s, sign in (("l", 1), ("r", -1)):
            lift = max(0, -sign * kick)
            v[s] = (*v[s][:2], 2 * lift, 24 * lift)
        return popper.solve(v)
    if key == "overspawn":
        v = overspawn.REST | {"body": (1.4 * side, 0, -1.5 - 1.7 * dip), "tilt": (0, -4 * side, 0),
                              "chest": (6 * dip, -9 * side, 22 * side), "pinch": 23 * snap, "gape": 15 * dip}
        for s, sign in (("l", 1), ("r", -1)):
            lift = max(0, -sign * kick)
            v[f"foot_{s}"] = (sign * 6.6, 0.4 + lift * 3, lift * 5, lift * 20)
        return overspawn.solve(v)
    if "thigh_l" in bones:
        return biped(bones, name, t)
    if "spine_1" in bones:
        worm, base, height, span = (hyperworm, hyperworm.READY, "up", 2.5) if key == "hyperworm" else (multiworm, multiworm.BUNCH, "lift", 5)
        if name in ("victory", "salute"):
            span *= 1.65
        def wave(i, x):
            return x + span * (1 - i / 7) * rhythm(name, (t - i * 0.035) % 1)[0]
        def arch(i, x):
            return x + span * ((1 - dip) * (1 - i / 7) ** 2 + abs(kick) * (i / 7) ** 2)
        return worm.solve(worm.with_(base, side=wave, **{height: arch}) | {"gape": 0.19 * dip})
    if key == "queenspawn":
        pose = {"body": (0, 7 * side, 12 * side), "head": (12 * snap, 0, 16 * side), "tail": (0, 0, -24 * side)}
        for b in bones:
            if b.startswith("tentacle"):
                joint = int(b.split("_")[1])
                bend = rhythm(name, (t - joint * 0.025) % 1)[0]
                pose[b] = (-3 * abs(kick), 0, 6 * bend)
                if name in ("victory", "salute"):
                    pose[b] = (-7 * (1 - dip), 5 * sin(tau * 3 * t - joint * 0.6), 9 * bend)
        return pose
    # Pulses travel across a colony or a clutch. Keep the cradle's legs still.
    pose = {}
    for b in bones:
        if b.startswith(("rag_", "core")):
            pose[b] = {"size": (0.001,) * 3, "move": -bones[b][1]}
        elif b.startswith(("sac", "lobe_", "pod_")):
            pulse = rhythm(name, (t - 0.035 * int(b[-1])) % 1) if b[-1].isdigit() else (side, dip, kick, snap)
            pose[b] = {"size": (1 + 0.13 * pulse[1], 1, 1.32 - 0.48 * pulse[1] + 0.35 * abs(pulse[2])),
                       "turn": (5 * snap, 16 * pulse[0], 0)}
        elif b.startswith("tube_"):
            pose[b] = (8 * snap, 10 * side, 9 * side)
    return pose


def skeleton(doc):
    # Read the exported rest axes, including the ten fitted bodies, without
    # needing their private fitting data or importing meshes and materials.
    nodes = doc["nodes"]
    bones = {}
    def visit(i, parent, world):
        node = nodes[i]
        x, y, z, w = node.get("rotation", (0, 0, 0, 1))
        world = world @ Matrix.LocRotScale(Vector(node.get("translation", (0, 0, 0))), Quaternion((w, x, y, z)), None)
        head = world.translation
        bones[node["name"]] = (parent, head, head + world.to_3x3().col[1])
        for child in node.get("children", []):
            if child in doc["skins"][0]["joints"]:
                visit(child, node["name"], world)
    visit(next(i for i, n in enumerate(nodes) if n["name"] == "root"), None, Matrix.Rotation(tau / 4, 4, "X"))
    for s in "lr":
        if f"foot_{s}" in bones:
            shin = f"shin_{s}"
            bones[shin] = (*bones[shin][:2], bones[f"foot_{s}"][1])
    return bones


def bake(key, arm, pose):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for name, seconds in ROUTINES.items():
        act(arm, name, seconds, lambda t: pose(name, t), loop=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE / "dances" / f"{key}.glb"), export_format="GLB",
                              export_animation_mode="ACTIONS", export_force_sampling=True)


def dressed(key, build):
    # The model builder's finish hook is the fitted skirt's bound write method.
    skirt = build(key).finish.__self__
    arm = human.skeleton()
    skirt_parts.CLIPS = {n: (seconds, lambda t, name=n: stride(name, t, skirt=True))
                         for n, seconds in ROUTINES.items() if n != "power"}
    skirt.hang(arm)
    body = human.Body(arm)

    def pose(name, t):
        if name == "power":
            return dancer(body, name, t, skirt=True)
        _, frames = skirt.clips[name]
        index = t * (len(frames) - 1)
        a, b = frames[int(index):int(index) + 2]
        return dancer(body, name, t, skirt=True) | {k: q.slerp(b[k], index % 1) for k, q in a.items()}

    bake(f"skirt-{key}", arm, pose)


if __name__ == "__main__":
    (HERE / "dances").mkdir(exist_ok=True)
    reset()
    arm = human.skeleton()
    body = human.Body(arm)
    bake("humanoid", arm, lambda name, t: dancer(body, name, t))
    reset()
    dressed("upper-class-female", wrap_skirt)
    reset()
    dressed("civilian-female-2", balloon_dress)
    reset()
    bake("rigid", rig("rig", {"root": (None, (0, 0, 0), (0, 0, 1))}), rigid)
    for path in sorted((HERE / "glb").glob("*.glb")) + sorted((HERE / "humans/glb").glob("*.marsec.glb")):
        doc, _ = levels.unpack(path.read_bytes())
        info = doc["scenes"][0]["extras"]["openapoc"]
        if info.get("rig") != "own" and not info.get("body"):
            continue
        reset()
        bones = skeleton(doc)
        arm = rig("rig", bones)
        if info.get("body"):
            body = human.Body(arm)
            human.SOLE = body.at["foot_l"].z
            bake(info["body"], arm, lambda name, t: dancer(body, name, t))
        else:
            bake(path.stem, arm, lambda name, t: creature(path.stem, bones, name, t))
