"""Small globe lamps on a wall. The wall keeps its own paint, with the pool of
light around the lamp, and these stand in front of it. The round backplate
covers the painted globe, which would show from the side. The mount's face is at
x=0 and the room lies toward +x; z=0 is the height of the mount. Maps hold
thousands, so each is a few hundred triangles."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]


def lamp(name, light, plate, cup=None):
    def build():
        back = material(f"{name}.plate.paint", plate, 0.6, bevel=0).name
        globe = material(f"{name}.globe.glow", light, 0.3, glow=1).name
        m = Mesh("mount")
        m.lathe([(0, 2.6), (0.4, 2.4), (0.4, 0)], back, axis="x", sides=12, caps=False)
        if cup:
            # An open dish under the globe. Its lip shows a dark edge all round.
            dish = material(f"{name}.dish.dark", cup, 0.4, bevel=0).name
            m.lathe([(-2.2, 0.8), (-0.7, 2.35), (-0.7, 2.05), (-1.6, 1.3)], dish, axis="z", at=(2, 0, 0), sides=10, caps=True)
        bake([m.object()], 64, margin=4)
        # The globe has no picture, so the bake doesn't finish its material.
        publish(bpy.data.materials[globe], PAINT[globe], {})
        g = Mesh("globe")
        g.ball((2 if cup else 1.6, 0, 0), 1.9 if cup else 2.05, globe, sides=12, rings=6)
        g.object()
    return build


GUESSES = ["backplate: the sprites show only the globe and its light", "sides away from the camera"]
MODELS = {
    "wall-globe-warm": prop(lamp("wall-globe-warm", 0xFFE9A0, 0xDDD3B4), ["01L28", "01R29"], GUESSES),
    "wall-globe-white": prop(lamp("wall-globe-white", 0xF4F4F0, 0xB4B4B2), ["05L12", "05R12"], GUESSES),
    "wall-cup-lamp-warm": prop(lamp("wall-cup-lamp-warm", 0xFFE48A, 0xC9B083, 0x232020), ["10L22", "10R22"], GUESSES),
    "wall-cup-lamp-white": prop(lamp("wall-cup-lamp-white", 0xF6F6F4, 0x6A6866, 0x181818), ["12L48", "12R44"], GUESSES),
}
