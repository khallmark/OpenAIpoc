"""Upright lamp panels on a wall: a pillow of frosted glass in a painted frame.
The wall keeps its own paint, with the pool of light around the lamp, and the
frame covers the painted panel, which would show from the side. The mount's face
is at x=0 and the room lies toward +x; z=0 is the middle of the panel."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]


def outline(m, x, wide, high, round_, steps=3):
    """A rounded rectangle at depth x, counted from its middle."""
    spots = []
    for k, (sy, sz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        for i in range(steps + 1):
            a = (k + i / steps) * pi / 2
            spots.append(m.v((x, sy * (wide - round_) + round_ * cos(a), sz * (high - round_) + round_ * sin(a))))
    return spots


def lamp(name, frame, *glass):
    """glass runs from the edge of the pane to its middle, which shines most."""
    def build():
        paint = material(f"{name}.frame.paint", frame, 0.45, bevel=0.08).name
        m = Mesh("mount")
        rings = [(0, 4.1, 5.1, 1.9), (0.4, 4.1, 5.1, 1.9), (0.65, 3.9, 4.9, 1.7), (0.65, 3.55, 4.55, 1.5), (0.35, 3.5, 4.5, 1.45)]
        for a, b in zip(rings, rings[1:]):
            m.grid([outline(m, *a), outline(m, *b)], paint, wrap=True, smooth=False)
        bake([m.object()], 64, margin=4)
        # The glass has no picture, so the bake doesn't finish its materials.
        bands = []
        for k, (color, shine) in enumerate(zip(glass, (0.05, 0.1, 0.15, 0.3, 0.8, 1.5))):
            bands.append(material(f"{name}.glass-{k + 1}.glow", color, 0.3, glow=shine).name)
            publish(bpy.data.materials[bands[k]], PAINT[bands[k]], {})
        g = Mesh("glass")
        # The widths and heights of the painted rings, with one step between each two.
        rows = [outline(g, *r) for r in [(0.35, 3.5, 4.5, 1.5), (0.75, 3.4, 4.4, 1.4), (0.95, 2.95, 4.05, 1.3), (1.1, 2.5, 3.65, 1.15),
                                         (1.2, 2, 3.25, 1), (1.27, 1.5, 2.85, 0.8), (1.3, 0.9, 2.3, 0.6)]]
        for a, b, mat in zip(rows, rows[1:], bands[:1] + bands):
            g.grid([a, b], mat, wrap=True)
        g.f(rows[-1], bands[-1])
        g.object()
    return build


GUESSES = ["frame: the sprites show only its color around the light", "depth and sides"]
MODELS = {
    "wall-panel-pink": prop(lamp("wall-panel-pink", 0xB03A74, 0xDF75BA, 0xF28BCB, 0xFFA2DB, 0xFFC3E7, 0xFFFFDB, 0xFFFFFF), ["01L17", "01R17"], GUESSES),
    "wall-panel-yellow": prop(lamp("wall-panel-yellow", 0xA87C42, 0xCFAA5D, 0xCFC345, 0xDBD368, 0xE7E38A, 0xE7E3A0, 0xE7E3B6), ["06L47", "06R49"], GUESSES),
    "wall-panel-blue": prop(lamp("wall-panel-blue", 0x59829A, 0x8AAEDB, 0x82CBFF, 0x92DDFF, 0xA2EFFF, 0xE7EFF7, 0xFFFFFF), ["06L39", "06R41"], GUESSES),
}
