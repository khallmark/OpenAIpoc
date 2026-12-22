"""Keeps a body that is built unlike a human's out of the floor.

The shared clips lay a human body on the ground. A longer snout or a thicker
foot goes through it. settle() finds those moments, moves that part of the pose
just far enough, and stores the new turns of a few bones in the model's own
file, under the name of the shared clip. stage.js plays them in place of the
shared ones."""

import json
import struct

import numpy as np

from humanoid_clips import CLIPS, STEP, Body
from humanoid_parts import *

DEEP = 0.2  # Soft skin may press this far into the floor, as a human's does.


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


def settle(arm, *parts):
    """parts lists (skin, turned, change): the bones whose skin must stay above
    the floor, the bones that turn for it, and change(pose, k), which moves the
    pose further out of the floor as k grows from 0 to 1."""
    body, parts = Body(arm), [(depth(arm, skin), turned, change) for skin, turned, change in parts]
    for name, (seconds, at) in CLIPS.items():
        n, keys, most = round(seconds / STEP), [], 0
        for i in range(n + 1):
            pose, key = at(i / n), {}
            for below, turned, change in parts:
                low, high = 0.0, 1.0
                turns = body.solve(pose)
                deep = below(turns) - DEEP
                if deep > 0:
                    most = max(most, deep)
                    for _ in range(9):
                        k = (low + high) / 2
                        low, high = (k, high) if below(body.solve(change(pose, k))) > DEEP else (low, k)
                    turns = body.solve(change(pose, high))
                key.update({b: turns[b] for b in turned})
            keys.append(((i - 1) * STEP, key))
        if most > 0.2:
            clip(arm, name, keys)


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
