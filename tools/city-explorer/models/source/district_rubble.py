"""Damaged fittings in the two residential blocks, Hydro-Farm and Sewage Works.

The intact ribs of these heaps show through a thin crust of broken masonry.
The taller stones share their profiles with the loose piles in other districts.
"""

from functools import partial

from hospital_rubble import NAMES, Pieces, brick, slope
from tileset_rubble import boulder, cairn, stump, tusk
from wreck_parts import *

USES = ["hospital_rubble.py", "tileset_rubble.py", "wreck_parts.py"]

# Char, concrete, exposed aggregate, soot, fired facing and its broken edge.
BRICK = (0x403C39, 0x575354, 0x77645C, 0x211C19, 0xA34F39, 0x783E30)
OCHRE = (0x3C3834, 0x585351, 0x705E51, 0x221C18, 0x996137, 0x73472C)
STONE = (0x373634, 0x514F50, 0x615C59, 0x211F1C, 0x926E59, 0x52433D)


def scatter(m, char, gray, pale, soot, slab, burnt):
    """Two split blocks, a narrow hook reaching forward and one exposed tile."""
    chunk(m, [(17, 37), (19, 30), (25, 26), (28, 26), (30, 40), (29, 44), (17, 41)], char, 6, seed=1, rough=.5)
    chunk(m, [(16, 39), (19, 34), (27, 33), (29, 43), (22, 42)], gray, 4, seed=2)
    chunk(m, [(29, 35), (33, 34), (37, 34), (37.5, 46), (34, 49), (31, 46)], gray, 5, seed=3, rough=.4)
    slope(m, [(25, 42), (29, 41), (29.5, 48), (25, 52)], char, 3, 4)
    slope(m, [(22, 48), (26, 51), (22, 54)], soot, 2, 5)
    slope(m, [(9, 46), (10, 41), (16, 38), (14, 43)], slab, 2, 6)
    rock(m, [13, 48, 16, 51], pale, 7)


def shards(m, char, gray, pale, soot, slab, burnt):
    """The cap and foot of the narrow upright are one broken column."""
    chunk(m, [(6, 42), (8, 31), (11, 31), (16, 35), (17, 46), (8, 48)], gray, 6, seed=11, rough=.5)
    chunk(m, [(3, 46), (6, 41), (15, 39), (17, 49), (13, 54)], burnt, 6, seed=12, rough=.4)
    slope(m, [(5, 45), (14, 41), (15, 51), (12, 53)], slab, 5, 13)
    chunk(m, [(15, 40), (22, 42), (21, 46), (16, 46)], soot, 4, seed=14)
    chunk(m, [(25, 33), (30, 34), (30, 48), (27, 50), (24, 45)], char, 4, seed=15)
    rock(m, [25, 33, 30, 40], pale, 16, s=1, lifted=True)
    chunk(m, [(19, 51), (22, 48), (27, 52), (27, 57), (19, 57)], gray, 5, seed=17)
    chunk(m, [(32, 45), (34, 43), (36, 49), (32, 52)], char, 3, seed=18)


def splinter(m, char, gray, pale, soot, slab, burnt, tip=29):
    """Hydro's last heap loses the tip and right block, and sits further left."""
    x = 16 if tip is None else 24
    if tip is not None:
        chunk(m, [(25, 34), (27, tip), (28, tip), (28, 44), (24, 44)], soot, 3, seed=21)
    rock(m, [x, 37, x + 4, 44], burnt, 22)
    rock(m, [x - 3, 41, x + 1, 49], gray, 23)
    slope(m, [(x - 5, 48), (x, 46), (x - 1, 54), (x - 5, 54)], burnt, 3, 24)
    rock(m, [x - 8, 46, x - 5, 49], char, 25)
    chunk(m, [(x + 4, 48), (x + 5, 40), (x + 8, 42), (x + 13, 47), (x + 12, 53), (x + 4, 54)], burnt, 6, seed=26, rough=.45)
    slope(m, [(x + 1, 54), (x + 6, 47), (x + 10, 51), (x + 2, 56)], slab, 3, 27)
    if tip is not None:
        rock(m, [37, 42, 45, 51], pale, 28, rough=.45)


def fin(m, char, gray, pale, soot, slab, burnt):
    """A raked fin at the back, with a tongue of rust and two loose stones."""
    chunk(m, [(28, 30), (30, 24), (36, 23), (38, 40), (28, 44)], gray, 6, s=-12, seed=31, rough=.5)
    chunk(m, [(22, 34), (26, 32), (29, 35), (24, 40), (22, 37)], char, 4, s=-18, seed=32)
    chunk(m, [(24, 41), (31, 36), (34, 40), (29, 46)], char, 4, seed=33)
    slope(m, [(33, 42), (36, 36), (41, 42), (39, 46)], burnt, 4, 34)
    slope(m, [(38, 43), (45, 41), (47, 45), (39, 51)], slab, 4, 35)
    rock(m, [25, 47, 30, 52], gray, 36)
    rock(m, [16, 47, 18, 49], char, 37)


def build(name, shape, colors):
    parts = [stone(f"{name}.{slot}", color, (color & 0xFCFCFC) * 3 // 4, .6) for slot, color in zip(NAMES, colors)]
    pieces, mesh = Pieces(), Mesh(name)
    shape(pieces, *parts)
    mesh.xf = Matrix.Translation((0, 0, -.16))
    # Keep the entire core, including the thin tips. Space the chips out so
    # there is still exposed stone between them on the broad facets.
    chipped = []
    for i, (verts, faces, mats) in enumerate(pieces.list):
        ids = [mesh.v(p) for p in verts]
        for j, (face, mat) in enumerate(zip(faces, mats)):
            mesh.f([ids[k] for k in face], mat)
            a, b, c = (verts[k] for k in face[:3])
            normal = (b - a).cross(c - a)
            center = (a + b + c) / 3
            if normal.length < 2 or center.z < .65 or normal.normalized().z < -.3:
                continue
            if any((center - p).length < 1.7 for p in chipped):
                continue
            chipped.append(center)
            seed = i * 137 + j
            size = min(1.45, .43 * math.sqrt(normal.length))
            up = normal.normalized()
            tint = parts[1] if rand(seed, 1) < .16 else mat
            brick(mesh, center - up * size * .22, up, size, tint, seed)
    bake([mesh.object()], 512, occlusion=5)


MODELS = {name: (partial(build, name, shape, colors), prop(*tags)) for name, shape, colors, *tags in (
    ("district-rubble-tusk", tusk, STONE, "14F148", "19F199"),
    ("district-rubble-cairn", cairn, STONE, "14F149", "19F200"),
    ("district-rubble-shards", shards, BRICK, "14F151", "18F63", "19F202"),
    ("district-rubble-stump", stump, BRICK, "14F152"),
    ("district-rubble-splinter", splinter, BRICK, "14F153", "15F234"),
    ("district-rubble-scatter", scatter, STONE, "15F230", "18F61"),
    ("hydro-rubble-stump", stump, OCHRE, "18F64", "19F203"),
    ("hydro-rubble-splinter", partial(splinter, tip=33), OCHRE, "18F65"),
    ("hydro-rubble-fork", partial(splinter, tip=None), OCHRE, "18F66"),
    ("sewage-rubble-boulder", boulder, STONE, "19F198"),
    ("sewage-rubble-fin", fin, OCHRE, "19F205"),
)}
