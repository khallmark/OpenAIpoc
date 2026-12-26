"""The bank of six red warning lights that fills a wall tile of the power
station. A steel panel stands on the wall and covers the whole tile, so the
painted lights never show and panels join without a gap. Each light sits low in
a dark rounded well, which leaves the shaded strip that the sprites show above
it. The wall's face is at x=0 and the room lies toward +x; z=0 is the bottom of
the storey. One light is one mesh, placed six times."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

DEPTH = 1.5
# The panel ends a hair under the storey above, level with its wall.
TOP = z(19.96)
SIDES = 20
# From the sprites: the lights sit a little off the middle, and closer together in
# a column than in a row. Each entry is the edges of a light's part and its place.
ACROSS = [(-12, -0.7, -7.15), (-0.7, 12, 5.75)]
UP = [(0, 13.27, 8.4), (13.27, 23.02, 18.15), (23.02, TOP, 27.9)]
WELL = (4.75, 4.65)
LIP = (4.5, 4.4)
DROP = 0.8


def ring(m, x, wide, high, drop=0):
    """A rounded square, facing the room."""
    row = []
    for i in range(SIDES):
        a = i * TAU / SIDES
        c, s = cos(a), sin(a)
        r = (abs(c) ** 4 + abs(s) ** 4) ** (-1 / 4)
        row.append(m.v((x, c * r * wide, s * r * high - drop)))
    return row


def bank():
    n = "wall-warning-light-bank"
    # No worn or rounded edges on the panel: they would draw a line at every tile.
    steel = material(f"{n}.panel.plate", 0xAEBAC6, 0.8, metal=0.1, vary=(0x8E9CAA, 0.35, 0.6), scratch=0.25, bevel=0).name
    rim = material(f"{n}.rim.trim", 0x4A4D50, 0.7, metal=0.1, bevel=0).name
    well = material(f"{n}.well.dark", 0x141415, 0.8, bevel=0).name
    edge = material(f"{n}.lens.paint", 0x5E0C0C, 0.3, bevel=0).name
    side = material(f"{n}.lamp-side.glow", 0x9E180C, 0.3, glow=0.45).name
    core = material(f"{n}.lamp.glow", 0xCB1C0C, 0.3, glow=0.55).name

    p = Mesh("panel")
    for y0, y1, y in ACROSS:
        for z0, z1, up in UP:
            hole = [p.v((DEPTH, *q)) for q in opening(y, up)]
            box = [p.v((DEPTH, *q)) for q in ((y1, z1), (y0, z1), (y0, z0), (y1, z0))]
            n = SIDES // 4
            for q in range(4):
                for i in range(q * n, (q + 1) * n):
                    p.f((hole[i], box[q], hole[(i + 1) % SIDES]), steel, False)
                p.f((hole[q * n], box[q - 1], box[q]), steel, False)
    for a, b in (((-12, 0), (12, 0)), ((12, 0), (12, TOP)), ((12, TOP), (-12, TOP)), ((-12, TOP), (-12, 0))):
        p.f([p.v(q) for q in ((0, *a), (0, *b), (DEPTH, *b), (DEPTH, *a))], steel, False)

    m = Mesh("light")
    m.grid([ring(m, DEPTH, *WELL), ring(m, DEPTH - 0.25, *LIP)], rim, wrap=True, smooth=False)
    m.grid([ring(m, DEPTH - 0.25, *LIP), ring(m, 0.3, 3.7, 3.55, DROP)], well, wrap=True)
    m.grid([ring(m, 0.3, 3.7, 3.55, DROP), ring(m, 0.9, 3.3, 3.2, DROP)], edge, wrap=True)
    m.grid([ring(m, 0.9, 3.3, 3.2, DROP), ring(m, 1.2, 2.6, 2.5, DROP)], side, wrap=True)
    dome = ring(m, 1.2, 2.6, 2.5, DROP)
    tip = m.v((1.4, 0, -DROP))
    for i in range(SIDES):
        m.f((dome[i], dome[(i + 1) % SIDES], tip), core)

    panel, light = p.object(), m.object()
    spots = [(0, y, up) for *_, y in ACROSS for *_, up in UP]
    light.location = spots[0]
    for i, at in enumerate(spots[1:], 2):
        place(light, f"light_{i}", at)
    bpy.context.view_layer.update()
    bake([panel, light], 512, margin=4)
    # The lamp has no picture, so the bake doesn't finish its materials.
    for name in (side, core):
        publish(bpy.data.materials[name], PAINT[name], {})


def opening(y, up):
    probe = Mesh("probe")
    ring(probe, 0, *WELL)
    return [(v.y + y, v.z + up) for v in probe.verts]


MODELS = {
    "wall-warning-light-bank": prop(bank, ["32L26", "32R27"], [
        "depth: the sprites are flat, and only shade the top of each well",
        "ends, top and underside of the panel",
    ]),
}
