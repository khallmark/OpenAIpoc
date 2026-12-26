"""The low parapet round the sunken gardens of Procreation Park: rusty ribs and
slate panels under a mossy coping, with a rounded buttress on a sandstone foot in
the middle of every tile.

The map keeps its own wall, a plain slab 3 deep, so this is a shell around it. Built
for a left wall: the slab fills x=0 to 3, the garden lies toward +x and the map's y
runs along the wall from -12 to 12. Right walls take it `mirrored`. The ends stand
0.05 past the tile, which hides the slab's own ends and joins the next tile."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
END = 12.05


def parapet():
    name = "park-parapet"
    grime = dict(grime=(0x17130F, 0.7))
    dark = material(f"{name}.panel.dark", 0x2B211A, 0.75, vary=(0x40301F, 0.5, 0.6), bevel=0.08).name
    rust = material(f"{name}.rib.paint", 0x7C3A1E, 0.7, 0.15, vary=(0x4A2413, 0.55, 0.7), wear=(0xB4622E, 0.6), bevel=0.12, **grime).name
    slate = material(f"{name}.slate.plate", 0x48555C, 0.5, 0.25, vary=(0x333B40, 0.5, 0.6), wear=(0x78868C, 0.5), bevel=0.12, **grime).name
    sand = material(f"{name}.foot.paint", 0xB07F4C, 0.8, vary=(0x7E5A34, 0.6, 0.6), wear=(0xCDA36C, 0.5), bevel=0.12, **grime).name

    def moss(n, c, r):
        # Stone shows through the moss in flecks.
        green = n.mix(n.ramp(n.noise(0.9, 4), 0.4, 0.62), rgb(0x55612C), rgb(0x7C8A44))
        fleck = n.ramp(n.noise(1.1, 3), 0.5, 0.58)
        stone = n.mix(n.ramp(n.noise(2.4, 2), 0.42, 0.6), rgb(0x7E5C38), rgb(0xD6BC80))
        return n.mix(fleck, green, stone), 0.9, (n.noise(2.2, 3), 0.15)

    top = material(f"{name}.coping.paint", 0x6E7A3C, 0.9, custom=moss, bevel=0.15).name
    m = Mesh("parapet")
    m.xf, m.mirror = Matrix.Diagonal((1, -1, 1, 1)), True
    m.box((-0.2, -END, 0), (3.2, END, z(5.4)), dark, 0.02)
    m.box((-0.5, -END, z(5.45)), (3.95, END, z(6.25)), top, 0.3)
    m.box((-0.4, -END, z(4.85)), (3.7, END, z(5.5)), sand, 0.12)
    # From the near end of the tile to the far one: along, width, depth and paint.
    for at, wide, deep, mat in ((-10.9, 1.5, 0.5, rust), (-9.1, 1.7, 0.35, slate), (-7.3, 1.3, 0.55, rust),
                                (3.9, 2.8, 0.5, rust), (6.5, 1.5, 0.35, slate), (8.4, 1.7, 0.6, rust), (10.8, 2.0, 0.45, rust)):
        m.box((3.1, at - wide / 2, 0), (3.2 + deep, at + wide / 2, z(4.85)), mat, 0.15)
        m.box((-0.2 - deep * 0.6, at - wide / 2, 0), (-0.1, at + wide / 2, z(4.85)), mat, 0.12)
    # Small feet under the ribs beside the buttress.
    for at in (-10, 7.4):
        m.box((3.1, at - 1.5, 0), (4.1, at + 1.5, z(1.1)), sand, 0.25)
    # The buttress is a flat arc, so it reaches little into the garden.
    arc = lambda r, d: [(3.1, -2.2 - r)] + [(3.1 + d * sin(pi * k / 8), -2.2 - r * cos(pi * k / 8)) for k in range(1, 8)] + [(3.1, -2.2 + r)]
    m.prism(arc(3.8, 1.5), z(0.9), z(4.9), slate, axis="z", bevel=0)
    m.prism(arc(4.3, 1.95), 0, z(1.5), sand, axis="z", bevel=0.15)
    m.prism(arc(4.1, 1.75), z(3.9), z(4.4), sand, axis="z", bevel=0.1)
    m.box((-0.55, -5.9, 0), (-0.1, 1.5, z(4.85)), slate, 0.15)
    bake([m.object()], 256, margin=4)


MODELS = {
    "park-parapet": prop(parapet, ["11L50", "11R28"], ["face away from the camera", "ends of a run"]),
}
