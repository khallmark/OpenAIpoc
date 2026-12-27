"""Unit-sized impacts facing the camera. The live renderer supplies colour and age."""

import bpy
from kit import Mesh, publish


def build():
    light = bpy.data.materials.new("battle-hits.glow")
    light.use_nodes = True
    publish(light, {"hex": 0xffffff, "glow": 1}, {})
    arc = Mesh("arc")
    arc.tube([(-1, 0, -.28), (-.74, 0, .25), (-.54, 0, .13), (-.19, 0, .63),
              (.03, 0, .24), (.4, 0, .42), (.31, 0, .05), (.76, 0, .12), (1, 0, -.35)],
             lambda t: .018 + .16 * t * (1 - t), light.name, sides=6)
    arc.tube([(-.19, 0, .63), (-.09, 0, .83), (.12, 0, .8), (.24, 0, 1)],
             lambda t: .032 - .025 * t, light.name, sides=5)
    arc.object()

    drops = Mesh("drops")
    for x, z, r in [(-.8, .2, .13), (-.52, .68, .1), (-.32, -.19, .25), (.1, .26, .29),
                    (.21, -.61, .15), (.65, -.15, .17), (.78, .6, .08), (.04, .91, .07)]:
        drops.ball((x, 0, z), (r, r, r * 1.25), light.name, sides=8, rings=5)
    drops.object()


MODELS = {"battle-hits": (build, {"kind": "prop", "space": "ground", "status": "pilot",
                                 "covers": ["DOODAD_26_STUN", "DOODAD_28_ENZYME"],
                                 "inferred": ["arc and droplet outlines"]})}
