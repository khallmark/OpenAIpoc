"""Ruined piers of the Slums: four square shafts in a cluster, ringed all the
way up. The topmost piece spreads into two brackets that carry the ceiling."""

from functools import partial

from wreck_parts import *

USES = ["wreck_parts.py"]
TOP = 32.65


def pier(name, brackets):
    shaft = stone(f"{name}.shaft.plate", 0x5F5A57, 0x5A504C, 0.6)
    ring = stone(f"{name}.ring.trim", 0x6A6967, 0x625C59, 0.6)
    core = stone(f"{name}.core.dark", 0x4B4544, 0x555050, 0.5)
    m = Mesh(name)
    square = lambda x, y, r, z: [m.v((x + a * r, y + b * r, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.grid([square(0, 0, 2.8, 0), square(0, 0, 2.8, TOP - 0.7)], core, wrap=True, smooth=False)
    m.f(square(0, 0, 2.8, TOP - 0.7), core, smooth=False)
    # Five rings to a floor, so stacked pieces carry on without a break.
    step = TOP / 5
    levels = [(1.3, 0)]
    for k in range(5):
        z = k * step
        levels += [(1.3, z + 1.7), (1.62, z + 2.5), (1.62, z + 4.3), (1.3, z + 5.1)]
    levels.append((1.3, TOP))
    for x in (-2.55, 2.55):
        for y in (-2.55, 2.55):
            for i, ((r, z), (R, Z)) in enumerate(zip(levels, levels[1:])):
                m.grid([square(x, y, r, z), square(x, y, R, Z)], ring if i % 4 in (1, 2, 3) and r + R > 2.7 else shaft, wrap=True, smooth=False)
            m.f(square(x, y, 1.3, TOP), shaft, smooth=False)
    if brackets:
        # They reach along -x and -y of the map, which is Blender's -X and +Y.
        arm = [(2.7, 22.6), (2.7, TOP - 0.2), (19.6, TOP - 0.2), (19.6, 31.2), (15.5, 29.4), (10.5, 26.9), (6.0, 24.4)]
        m.prism([(-a, z) for a, z in arm], -1.7, 1.7, shaft, axis="y", bevel=0)
        m.prism(arm, -1.7, 1.7, shaft, axis="x", bevel=0)
    bake([m.object()], 512, occlusion=5)


MODELS = {
    "ruined-pier": (partial(pier, "ruined-pier", False), prop("28F15", "28F16")),
    "ruined-pier-bracket": (partial(pier, "ruined-pier-bracket", True), prop("28F17", "28F18")),
}
