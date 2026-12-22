"""Keeps a body that is built unlike a human's out of the floor.

The shared clips lay a human body on the ground. A longer snout or a thicker
foot goes through it. settle() finds those moments, moves that part of the pose
just far enough, and stores the new turns of a few bones in the model's own
file, under the name of the shared clip. stage.js plays them in place of the
shared ones."""

import json
import re
import struct

import numpy as np

from humanoid_clips import CLIPS, STEP, Body
from humanoid_parts import *

DEEP = 0.2  # Soft skin may press this far into the floor, as a human's does.
EASE = 0.4  # Seconds over which a part moves out of the way.


def depth(arm, bones):
    """Returns a function that tells how far the skin of these bones is below
    the floor in a solved pose."""
    order, points, weights = [b.name for b in arm.data.bones], [], []
    for ob in bpy.context.scene.objects:
        names = {g.index: order.index(g.name) for g in ob.vertex_groups if g.name in order} if ob.type == "MESH" else {}
        for v in ob.data.vertices if names else ():
            w = np.zeros(len(order))
            for g in v.groups:
                w[names[g.group]] += g.weight
            if sum(w[order.index(b)] for b in bones) > 0.5 * w.sum():
                points.append((*v.co, 1))
                weights.append(w / w.sum())
    points, weights = np.array(points), np.array(weights)

    def below(turns):
        at = {}
        for b in arm.data.bones:  # Parents come before their children.
            here = Matrix.Translation(b.head_local)
            move = Matrix.Translation(turns["move"]) if b.name == "hips" else Matrix()
            at[b.name] = (at[b.parent.name] if b.parent else Matrix()) @ move @ here @ turns.get(b.name, (Matrix.Identity(3),))[0].to_4x4() @ here.inverted()
        return -float(((points @ np.array([at[n][2][:] for n in order]).T) * weights).sum(1).min())
    return below


def eased(needs):
    """Spread each frame's need over the time before and after it, so a part
    starts to move before it meets the floor. No frame gets less than it needs,
    and the first and last keep theirs, where another clip takes over."""
    last, out = len(needs) - 1, list(needs)
    for j, need in enumerate(needs):
        for way, room in ((-1, j), (1, last - j)):
            room = min(EASE / STEP, room)
            for d in range(1, math.ceil(room)):
                out[j + way * d] = max(out[j + way * d], need * smoothstep(room, 0, d))
    return out


def settle(arm, *parts):
    """parts lists (skin, turned, change): the bones whose skin must stay above
    the floor, the bones that turn for it, and change(pose, k), which moves the
    pose further out of the floor as k grows from 0 to 1."""
    body, stored, parts = Body(arm), set(), [(depth(arm, skin), turned, change) for skin, turned, change in parts]
    for name, (seconds, at) in CLIPS.items():
        n, most = round(seconds / STEP), 0
        poses = [at(i / n) for i in range(n + 1)]
        keys = [{} for _ in poses]
        for below, turned, change in parts:
            needs = []
            for pose in poses:
                deep, low, high = below(body.solve(pose)) - DEEP, 0.0, 1.0
                most = max(most, deep)
                for _ in range(9 if deep > 0 else 0):
                    k = (low + high) / 2
                    low, high = (k, high) if below(body.solve(change(pose, k))) > DEEP else (low, k)
                needs.append(high if deep > 0 else 0.0)
            for key, pose, k in zip(keys, poses, eased(needs)):
                turns = body.solve(change(pose, k) if k else pose)
                key.update({b: turns[b] for b in turned})
        # Without turns of its own, a clip with a weapon plays the empty-handed ones.
        if most > 0.2 or re.sub("_(one|two)_handed$", "", name) in stored:
            stored.add(name)
            clip(arm, name, [((i - 1) * STEP, key) for i, key in enumerate(keys)])


def padded(pose, k):
    """A change for settle(): knees and elbows rest higher on the ground."""
    return {**pose, "pad": k}


def keep(turned):
    """The exporter writes every bone. Returns a step for the finished file
    that leaves only the turns of these bones in its clips."""
    def finish(path):
        data = path.read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        doc, rest = json.loads(data[20:20 + size]), data[20 + size:]
        for a in doc["animations"]:
            a["channels"] = [c for c in a["channels"] if c["target"]["path"] == "rotation" and doc["nodes"][c["target"]["node"]]["name"] in turned]
        text = json.dumps(doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        path.write_bytes(struct.pack("<III", 0x46546C67, 2, 20 + len(text) + len(rest)) + struct.pack("<II", len(text), 0x4E4F534A) + text + rest)
    return finish
