"""Damaged machinery in the Water Purifier, Appliances and Arms factories.

The Appliances sheet prints the same heaps eight pixels higher. Keep their feet
at the common floor rather than suspending them four map steps above it.
"""

from functools import partial

from burnt_scrap import SHAPES, body, burnt
from wreck_parts import Mesh, bake, prop, rock, sin, stone

USES = ["burnt_scrap.py", "wreck_parts.py"]

# Dark cement and oxidised casing. The three tones of a surface lie close together, since
# the sprites are nearly plain grey. The Appliances machines keep whole stretches of green
# enamel.
IRON = {
    "ash": (0x32322F, 0x3F403C, 0x4E504B),
    "dust": (0x3A372F, 0x48443B, 0x575146),
    "soot": (0x262523, 0x31312E, 0x3E3E3B),
    "char": (0x0F0D0C, 0x191614, 0x272421),
    "pale": (0x5E5852, 0x6A645E, 0x767169),
    "ember": (0x8A4527, 0x9C5830, 0xB4713F),
    "wine": (0x4E2A21, 0x59342A, 0x67402F),
}
ENAMEL = {
    **IRON,
    "ash": (0x343633, 0x424541, 0x515550),
    "dust": (0x1F3D29, 0x274B33, 0x33593E),
    "soot": (0x22302A, 0x2C3B33, 0x39483F),
}

# Fractured blocks wedged under the standing sheets and at the ends of the
# trails of scrap. Boxes are in the same camera coordinates as burnt_scrap.
BLOCKS = {
    "arch": [(18, 35, 24, 42), (26, 37, 30, 44), (31, 38, 36, 46), (23, 48, 27, 52)],
    "mast": [(9, 44, 15, 51), (16, 46, 23, 54), (24, 49, 30, 57), (32, 43, 38, 53)],
    "knot": [(23, 42, 29, 49), (30, 36, 36, 45), (30, 46, 36, 54), (38, 41, 44, 47)],
    "dome": [(7, 40, 13, 49), (13, 38, 19, 51), (20, 41, 27, 49), (18, 52, 24, 56)],
    "crag": [(6, 45, 10, 49), (11, 42, 17, 50), (17, 36, 23, 46), (22, 35, 28, 44)],
    "cone": [(5, 42, 10, 47), (10, 36, 16, 45), (15, 41, 20, 51), (19, 37, 26, 45)],
    "horn": [(6, 40, 11, 51), (10, 38, 15, 50), (13, 46, 21, 55), (21, 49, 26, 57)],
    "shards": [(6, 41, 12, 49), (11, 42, 16, 51), (20, 48, 26, 54), (25, 39, 30, 49)],
    "bank": [(10, 46, 17, 52), (17, 39, 24, 54), (24, 38, 32, 48), (31, 45, 38, 52)],
    "stack": [(7, 44, 13, 50), (20, 41, 28, 53), (24, 51, 29, 56), (33, 38, 41, 49)],
}


def build(name, shape, tones):
    m = Mesh(name)
    casing = burnt(f"{name}.ash.plate", tones, shape, 1.25, loose=0.35)
    for i, (_, hidden, outline) in enumerate(SHAPES[shape]):
        start = len(m.verts)
        body(m, outline, casing, hidden, i * 1.7 + len(shape) * 3.7)
        # Keep the buried rims uneven. At a tile edge a flat rim collapses
        # into a line and the exporter drops triangles from the underside.
        for v in m.verts[start:]:
            if v.z < 0.2:
                v.z -= 0.16 + 0.03 * sin(1.7 * v.x + 2.3 * v.y + i)
    core = stone(f"{name}.core.dark", tones["ash"][1], tones["soot"][0])
    start = len(m.verts)
    for i, box in enumerate(BLOCKS[shape]):
        rock(m, box, core if i % 2 else casing, seed=71 + i, rough=0.32)
    for v in m.verts[start:]:
        if v.z < 0.2:
            v.z -= 0.16
    bake([m.object()], 512, occlusion=4)


def entry(factory, shape, *tags):
    name = f"{factory}-scrap-{shape}"
    tones = ENAMEL if factory == "appliance" else IRON
    return name, (partial(build, name, shape, tones), prop(*tags))


MODELS = dict([
    entry("water", "arch", "20F249"), entry("water", "mast", "20F250"),
    entry("water", "knot", "20F251"), entry("water", "dome", "20F252"),
    entry("water", "crag", "20F253", "22F240"), entry("water", "cone", "20F254", "22F241"),
    entry("appliance", "bank", "21F148"), entry("appliance", "stack", "21F149"),
    entry("appliance", "arch", "21F150"), entry("appliance", "mast", "21F151"),
    entry("appliance", "dome", "21F153"),
    entry("armory", "horn", "22F242"), entry("armory", "shards", "22F243"),
])
