"""Unit-sized impacts facing the camera. The live renderer supplies colour and age."""

from math import cos, sin, tau

import bpy
from mathutils import Vector
from kit import Mesh, publish


def build():
    light = bpy.data.materials.new("battle-hits.glow")
    light.use_nodes = True
    publish(light, {"hex": 0xffffff, "glow": 1}, {})
    arc = Mesh("arc")

    def bolt(path, radius):
        # Mitre the rings where the direction changes. A round ring across
        # the bisector alone pinches the short zigzags below a pixel.
        points = list(map(Vector, path))
        up = Vector((0, 1, 0))
        normals = [(b - a).cross(up).normalized() for a, b in zip(points, points[1:])]
        angles = [j * tau / 8 for j in range(8)]
        rings = []
        for i, p in enumerate(points):
            a, b = normals[max(0, i - 1)], normals[min(i, len(normals) - 1)]
            side = (a + b) / (1 + a.dot(b))
            rings.append([arc.v(p + radius * (side * cos(t) + up * sin(t)))
                          for t in angles])
        arc.grid(rings, light.name, wrap=True, flip=True)
        arc.cap(rings[0], light.name)
        arc.cap(rings[-1], light.name, flip=True)

    bolt([(-1.02, 0, -.78), (-.74, 0, -.02), (-.51, 0, -.19), (-.19, 0, .43),
          (.04, 0, -.07), (.45, 0, .15), (.36, 0, -.32), (.76, 0, -.21), (1.02, 0, -.86)], .08)
    bolt([(-.19, 0, .43), (-.09, 0, .69), (.16, 0, .64), (.31, 0, .91)], .075)
    arc.object()

    drops = Mesh("drops")
    for x, z, r in [(-.75, .2, .13), (-.52, .68, .1), (-.32, -.19, .25), (.1, .26, .29),
                    (.21, -.61, .15), (.65, -.15, .17), (.78, .6, .08), (.04, .91, .07)]:
        drops.ball((x, 0, z), (r, r, r * 1.25), light.name, sides=8, rings=5)
    drops.object()


MODELS = {"battle-hits": (build, {"kind": "prop", "space": "ground", "status": "pilot",
                                 "covers": ["DOODAD_26_STUN", "DOODAD_28_ENZYME"],
                                 "inferred": ["arc and droplet outlines"]})}
