"""The upright energy bars that fence in the Spawning Chamber's nest: four to a
tile, one storey tall. Each is a blade with bright blue edges and a teal core
that stands proud on both faces, so it shows blue, teal, blue from either side
of the fence, as the sprite does. x is through the fence, y along it. z=0 is the
foot of the storey, and the bars meet the ones above and below."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
PITCH = 6
TOP = z(19.99)  # The next storey starts at 20.


def bars():
    def sheath(n, c, r):
        # Faint filaments run up the edges. They fade out at both ends, so stacked
        # storeys join without a seam.
        end = n.math("DIVIDE", n.new("SeparateXYZ", {0: n.pos}).outputs[2], TOP)
        fade = n.math("MULTIPLY", n.math("MULTIPLY", end, n.math("SUBTRACT", 1.0, end)), 4.0, clamp=True)
        streak = n.ramp(n.noise(1.0, 3, n.scaled((2.6, 2.6, 0.3)), 0.6), 0.42, 0.7)
        return n.mix(n.math("MULTIPLY", n.math("MULTIPLY", streak, fade), 0.45), c, rgb(0xB4F2FF)), r, None

    # A shade brighter than the sprite, because the maps shade upright faces.
    edge = material("wall-energy-bars.edge.paint", 0x44E4FF, 0.3, bevel=0, custom=sheath).name
    core = material("wall-energy-bars.core.paint", 0x00D2AC, 0.3, bevel=0).name
    # Counter-clockwise from the core's corner on +x, seen from above. The first three
    # sides of each half are the core.
    half = [(0.2, -0.5), (0.4, -0.4), (0.4, 0.4), (0.2, 0.5), (0.2, 1.28), (0.1, 1.4)]
    ring = half + [(-x, -y) for x, y in half]
    m = Mesh("bars")
    for k in range(4):
        at = PITCH * (k - 1.5)
        for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            face(m, [(a[0], at + a[1], 0), (b[0], at + b[1], 0), (b[0], at + b[1], TOP), (a[0], at + a[1], TOP)],
                 core if i % 6 < 3 else edge)
        face(m, [(x, at + y, TOP) for x, y in ring], edge)
        face(m, [(x, at + y, 0) for x, y in ring[::-1]], edge)
    bake([m.object()], 64, margin=2)


MODELS = {
    "wall-energy-bars": prop(bars, ["40L6", "40R6"], ["depth of a bar", "the side away from the camera"]),
}
