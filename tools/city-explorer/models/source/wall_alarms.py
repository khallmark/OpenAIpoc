"""The hooded alarm on the walls of police stations and schools: a tilted shield
plate, a casing with a red lens across its corner, and the wedge that carries it.
The wall keeps its own paint, and the plate covers the alarm painted there.

Built for a left wall: the mount's face is at x=0, the room lies toward +x and the
map's y runs along the wall. Right walls take it `mirrored`. z=0 is the middle of
the plate."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
LEAN = math.radians(-77)  # the way the plate's point hangs


def shield(grow):
    """Corners of the plate, by their turn from the point and their distance."""
    corners = [(0, 9.5), (77, 8.8), (135, 9.5), (180, 9.4), (225, 9.5), (283, 8.6)]
    return [((r + grow) * cos(LEAN + math.radians(a)), (r + grow) * sin(LEAN + math.radians(a))) for a, r in corners]


def alarm(name, plate, casing, hood, bezel):
    def build():
        worn = dict(wear=(0xC79A78, 0.7), grime=(0x2A1C16, 0.6))
        copper = material(f"{name}.plate.paint", plate, 0.5, 0.35, vary=(0x6E4A38, 0.5, 0.5), bevel=0.12, **worn).name
        edge = material(f"{name}.edge.trim", 0xB3B1A8, 0.45, 0.5, bevel=0).name
        body = material(f"{name}.casing.paint", casing, 0.5, 0.3, vary=(0x7A5642, 0.6, 0.45), bevel=0.15, **worn).name
        top = material(f"{name}.hood.paint", hood, 0.45, 0.3, vary=(0x8A6248, 0.7, 0.4), bevel=0.15, **worn).name
        front = material(f"{name}.front.plate", bezel, 0.4, 0.5, grime=(0x3A302A, 0.5), bevel=0.1).name
        brass = material(f"{name}.ring.trim", 0xC0702C, 0.35, 0.6, bevel=0.05).name
        red = material(f"{name}.lens.glow", 0xD80E06, 0.3, glow=1).name
        white = material(f"{name}.pilot.glow", 0xFFF1D0, 0.3, glow=1).name

        m = Mesh("mount")
        m.xf = Matrix.Diagonal((1, -1, 1, 1))
        m.mirror = True
        m.prism(shield(0.15), 0, 0.35, edge, bevel=0.1)
        m.prism(shield(-0.75), 0.3, 0.75, copper, bevel=0.15)
        # The casing's outer corner is cut across, for the lens.
        block = [(0.6, -2.3), (5.5, -2.3), (5.5, 0.5), (2.6, 3.4), (0.6, 3.4)]
        m.prism(block, 0.2, 7.3, body, axis="z", bevel=0.18)
        m.prism([(0.6, -2.75), (6, -2.75), (6, 0.7), (2.8, 3.9), (0.6, 3.9)], 7.1, 8.5, top, axis="z", bevel=0.4)
        m.box((5.3, -1.9, 0.8), (5.75, 0.1, 6.6), front, 0.12)
        for k in range(3):
            m.box((5.6, -1.6, 1.7 + 1.6 * k), (5.9, -0.2, 2.3 + 1.6 * k), body, 0.08)
        # The wedge back to the wall.
        m.prism([(0.6, -6.6), (0.6, 0.4), (4.7, 0.4), (4.7, -0.9), (1.7, -6.6)], -1.2, 2.6, body, axis="y", bevel=0.15)
        # Round fittings on the cut corner, turned toward the room.
        m.xf = m.xf @ Matrix.Translation((4.05, 1.95, 0)) @ Matrix.Rotation(math.radians(45), 4, "Z")
        m.lathe([(-0.2, 1.85), (0.55, 1.85), (0.7, 1.55)], brass, axis="x", at=(0, 0, 4.7), sides=12)
        m.lathe([(-0.2, 0.95), (0.4, 0.95), (0.5, 0.75)], front, axis="x", at=(0, 0, 1.3), sides=8)
        bake([m.object()], 128, margin=4)
        for glow in (red, white):
            publish(bpy.data.materials[glow], PAINT[glow], {})
        g = Mesh("lamps")
        g.xf, g.mirror = m.xf, True
        g.lathe([(0.6, 1.45), (1.2, 1.2), (1.6, 0.6), (1.7, 0)], red, axis="x", at=(0, 0, 4.7), sides=12)
        g.lathe([(0.4, 0.7), (0.75, 0.45), (0.85, 0)], white, axis="x", at=(0, 0, 1.3), sides=8)
        g.object()
    return build


GUESSES = ["sides away from the camera", "vents on the front of the casing"]
MODELS = {
    "wall-alarm-copper": prop(alarm("wall-alarm-copper", 0xA0704F, 0x5C473B, 0x6E5240, 0x8C8880), ["02L27", "02R22"], GUESSES),
    "wall-alarm-maroon": prop(alarm("wall-alarm-maroon", 0x9A6A3C, 0x55332E, 0x65303A, 0x8A8878), ["04L6", "04R7"], GUESSES),
}
