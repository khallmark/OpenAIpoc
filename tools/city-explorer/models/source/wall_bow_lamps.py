"""Two bowed light tubes on a wall, set like a pair of brackets. Each stands on a
dark strip of the same bow, which covers the tube painted on the wall behind it, and
a brass clip holds it at half height. The wall keeps its paint and pool of light.

Built for a left wall: the wall's face is at x=0, the room lies toward +x and the
map's y runs along the wall. Right walls take it `mirrored`. The origin is midway
between the tubes at half their height."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
HALF = 7.4  # half the height, in map steps
BOWS = ((-4.05, 1.75), (4.1, -2.0))  # where each tube stands at half height, and how far its ends bend in


def bow(at, bend, t):
    return at + bend * t * t


def lamp(name, glow):
    def build():
        strip = material(f"{name}.strip.dark", 0x39424A, 0.5, 0.3, vary=(0x55606A, 0.6, 0.4), bevel=0.08).name
        brass = material(f"{name}.clip.trim", 0xC48A34, 0.35, 0.6, wear=(0xE8C070, 0.6), bevel=0.08).name
        light = material(f"{name}.tube.glow", glow, 0.3, glow=1).name
        m, g = Mesh("mount"), Mesh("tubes")
        for mesh in (m, g):
            mesh.xf, mesh.mirror = Matrix.Diagonal((1, -1, 1, 1)), True
        steps = [k / 6 - 1 for k in range(13)]
        for at, bend in BOWS:
            reach = lambda t: 2.15 - 0.45 * t ** 6
            side = lambda s, t: (bow(at, bend, t) + 0.5 + s * reach(t), z(t * 8.3))
            m.prism([side(-1, t) for t in steps] + [side(1, t) for t in reversed(steps)], 0, 0.35, strip, bevel=0.1)
            # The clip reaches round the tube from one side.
            m.box((0.2, at + 1.7, z(0.5)), (1.7, at + 3.9, z(2.4)), brass, 0.25)
            m.box((0.2, at - 0.2, z(1)), (2.65, at + 2.7, z(1.8)), brass, 0.2)
            g.tube([(1.3, bow(at, bend, t) + 1.25, z(t * HALF + 0.65)) for t in steps],
                   lambda t: 1.22 * (1 - 0.45 * abs(2 * t - 1) ** 10), light, sides=8)
        bake([m.object()], 128, margin=4)
        # The tubes have no picture, so the bake doesn't finish their material.
        publish(bpy.data.materials[light], PAINT[light], {})
        g.object()
    return build


GUESSES = ["strip behind each tube: the sprites show only a dark outline", "sides away from the camera"]
MODELS = {
    # The viewers draw a glow in the nearest color of the game's palette, so these
    # are a pale yellow and the peach of the People Tubes there.
    "wall-bow-lamp": prop(lamp("wall-bow-lamp", 0xF0E296), ["12L11", "12R10", "08L8", "08R8"], GUESSES),
    "wall-bow-lamp-peach": prop(lamp("wall-bow-lamp-peach", 0xD8CA90), ["35L3", "35R3"], GUESSES),
}
