"""Broken masonry at the construction site, warehouse and power station.

Keep the gaps between standing fragments: the industrial heaps have little
loose gravel, finer fractures and more of the original slab still visible.
"""

from functools import partial

from hospital_rubble import NAMES, Pieces, brick
from tileset_rubble import prong, shards, splinter, split
from wreck_parts import Mesh, bake, block, prop, rand, rock, stone

USES = ["hospital_rubble.py", "tileset_rubble.py", "wreck_parts.py"]

# Charred concrete, cut stone, exposed aggregate, soot, brick and burned brick.
SITE = (0x403D39, 0x524F48, 0x806657, 0x181514, 0xAC5930, 0x7E4025)
DEPOT = (0x423C3C, 0x524948, 0x875F55, 0x1A1719, 0xB34B30, 0x853221)
POWER = (0x353538, 0x585553, 0x776A65, 0x1A1819, 0x966B55, 0x654D3C)


def heap(name, shape, colors):
    parts = [stone(f"{name}.{slot}", color, (color & 0xFCFCFC) // 4 * 3, 0.6)
             for slot, color in zip(NAMES, colors)]
    charred, gray, pale, soot, slab, burnt = parts
    m = Mesh(name)
    pieces = Pieces()
    shape(pieces, *parts)
    if shape is shards:
        # The two-tone upright is a single shaft down to the floor.
        block(m, 27.5, 37, 17, (2.6, 2.4, 17), gray, pale)
        rock(pieces, [19, 48, 27, 57], gray, 402)
        rock(pieces, [3, 42, 9, 46], burnt, 403)
    elif shape is split:
        block(m, 22.5, 36, 0, (2.6, 2.2, 11), soot, charred)
    elif shape is prong:
        rock(pieces, [14, 44, 25, 54], pale, 407, depth=6)
    # Leave the slab cores intact. Each exposed brick straddles a face so it
    # stays embedded even on the narrow tips of the standing fragments.
    placed = []
    for verts, faces, materials in pieces.list:
        ids = [m.v(v) for v in verts]
        for face, mat in zip(faces, materials):
            m.f([ids[i] for i in face], mat, False)
            a, b, c = (verts[i] for i in face[:3])
            normal = (b - a).cross(c - a).normalized()
            center = (a + b + c) / 3
            if normal.z < -0.4 or center.z < 0.7 or any((center - p).length < 2.3 for p in placed):
                continue
            placed.append(center)
            seed = len(placed)
            brick(m, center, normal, 0.75 + 0.6 * rand(seed, 0), mat if seed % 5 else charred, seed)
    for v in m.verts:
        if v.z < 0.01:
            v.z = -0.16
    bake([m.object()], 512, occlusion=5)


MODELS = {}
for family, colors, forms in (
    ("construction", SITE, {"27F249": shards, "27F253": split}),
    ("warehouse", DEPOT, {"30F247": shards, "30F249": splinter}),
    ("power", POWER, {"32F216": prong}),
):
    for tag, shape in forms.items():
        name = f"{family}-rubble-{shape.__name__}"
        MODELS[name] = (partial(heap, name, shape, colors), prop(tag))
