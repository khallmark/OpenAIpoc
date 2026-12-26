"""The pale gold of robo1 and clearance for its projecting knee guard."""

import bpy
import numpy as np

from floor_parts import keep, padded, settle

TURNS = ["thigh_l", "shin_l", "foot_l"]
USES = ["floor_parts.py", "humanoid_clips.py"]
EXTRAS = {"turns": TURNS}
finish = keep(TURNS)


def apply():
    # The highlights in the sprite are straw, not saturated yellow. Retain
    # the dark red joints by mixing blue only from the green component.
    atlas = bpy.data.images["body-color"]
    pixels = np.empty(len(atlas.pixels), dtype=np.float32)
    atlas.pixels.foreach_get(pixels)
    red, green, blue, _ = pixels.reshape(-1, 4).T
    blue += green * 0.17
    red *= 0.85
    green *= 0.89
    atlas.pixels.foreach_set(pixels)
    # Shorten the pointed sole where it rolls over the toe during a fall.
    for v in bpy.data.objects["legs"].data.vertices:
        if v.co.z < 2 and v.co.y < -1.7:
            v.co.y = -1.7 + 0.78 * (v.co.y + 1.7)
    settle(bpy.data.objects["rig"], (TURNS[:2], TURNS, padded))
