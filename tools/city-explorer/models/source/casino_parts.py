"""Screens on which the map viewer plays a casino game, see ground/casino.js."""

from arcade_gym_parts import *


class Screens:
    """Game screens of one mesh. Their texture coordinates run across the screen."""

    def __init__(self, m, mat):
        self.m, self.mat, self.at = m, mat, {}

    def add(self, name, color, glow, w, h, lift, crop=(0, 1)):
        """name is poker, blackjack or reels, and may end in a clock, as poker-2. crop is the part
        of the picture's height to show, from its bottom."""
        key = self.mat(f"screen-{name}", "glow", color, glow=glow)
        corners = ((-w, -h, 0, crop[0]), (w, -h, 1, crop[0]), (w, h, 1, crop[1]), (-w, h, 0, crop[1]))
        ids = [self.m.v((x, y, lift)) for x, y, _, _ in corners]
        self.m.f(ids, key, False)
        for i, (_, _, u, v) in zip(ids, corners):
            self.at[key, spot(self.m.verts[i])] = u, v

    def finish(self, size=512, occlusion=3.0):
        ob = self.m.object()
        bake([ob], size, occlusion=occlusion)
        # The bake gives every face a place in the atlas. A glow face reads no picture.
        me, uv = ob.data, ob.data.uv_layers[0].data
        for p in me.polygons:
            key = me.materials[p.material_index].name
            if ".screen-" in key:
                for loop in p.loop_indices:
                    uv[loop].uv = self.at[key, spot(me.vertices[me.loops[loop].vertex_index].co)]


def spot(p):
    return tuple(round(c, 3) for c in p)
