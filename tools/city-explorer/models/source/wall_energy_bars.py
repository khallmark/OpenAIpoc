"""The upright energy bars that fence in the Spawning Chamber's nest: four to a
tile, one storey tall. Each is a flattened rod with bright blue edges and a teal
core that stands proud on both faces, so it shows blue, teal, blue from either
side of the fence, as the sprite does. x is through the fence, y along it. z=0
is the foot of the storey, and the bars meet the ones above and below."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
PITCH, DEEP, WIDE = 6, 0.6, 1.28  # Half the depth and half the width of a bar.
TOP = z(19.99)  # The next storey starts at 20.


def bars():
    def sheath(n, c, r):
        # Faint filaments run up the edges. They fade out at both ends, so stacked
        # storeys join without a seam.
        end = n.math("DIVIDE", n.new("SeparateXYZ", {0: n.pos}).outputs[2], TOP)
        fade = n.math("MULTIPLY", n.math("MULTIPLY", end, n.math("SUBTRACT", 1.0, end)), 4.0, clamp=True)
        streak = n.ramp(n.noise(1.0, 3, n.scaled((2.6, 2.6, 0.3)), 0.6), 0.42, 0.7)
        return n.mix(n.math("MULTIPLY", n.math("MULTIPLY", streak, fade), 0.45), c, rgb(0x9CE4FF)), r, None

    edge = material("wall-energy-bars.edge.paint", 0x3CC7FF, 0.3, bevel=0, custom=sheath).name
    core = material("wall-energy-bars.core.glow", 0x00AF8F, glow=1).name
    # Counter-clockwise from the core's corner on +x, seen from above. The first three
    # sides of each half are the core.
    half = [(0.48, -0.5), (DEEP, -0.3), (DEEP, 0.3), (0.48, 0.5), (0.42, 1.08), (0.22, WIDE)]
    ring = half + [(-x, -y) for x, y in half]
    body, light = Mesh("bars"), Mesh("cores")
    for k in range(4):
        at = PITCH * (k - 1.5)
        for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            m, mat = (light, core) if i % 6 < 3 else (body, edge)
            face(m, [(a[0], at + a[1], 0), (b[0], at + b[1], 0), (b[0], at + b[1], TOP), (a[0], at + a[1], TOP)], mat)
        face(body, [(x, at + y, TOP) for x, y in ring], edge)
        face(body, [(x, at + y, 0) for x, y in ring[::-1]], edge)
    bake([body.object()], 64, margin=2)
    # The core has no picture, so the bake doesn't finish its material.
    publish(bpy.data.materials[core], PAINT[core], {})
    light.object()


MODELS = {
    "wall-energy-bars": prop(bars, ["40L6", "40R6"], ["depth of a bar", "the side away from the camera"]),
}
