"""nw1: keep the pink inset and silver weave distinct under stage lighting."""

import bpy
import numpy as np


def apply():
    # The white cloth and exposed limbs wash out together. Cool the warm
    # cast of the baked sRGB atlas while bringing it down to sprite values.
    atlas = bpy.data.images["body-color"]
    pixels = np.empty(len(atlas.pixels), dtype=np.float32)
    atlas.pixels.foreach_get(pixels)
    rgb = pixels.reshape(-1, 4)[:, :3]
    rgb *= (0.76, 0.79, 0.82)
    atlas.pixels.foreach_set(pixels)
