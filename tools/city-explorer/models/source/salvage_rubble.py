"""Broken masonry in Recycling, People Tubes, the church and Senso.

The same breaks recur in different buildings. Here the large faces survive,
with smaller stones still embedded in them and open floor between the pieces.
"""

from functools import partial

from hospital_rubble import NAMES, Pieces, brick, slope
from tileset_rubble import boulder, splinter, stump, tusk
from wreck_parts import *

USES = ["hospital_rubble.py", "tileset_rubble.py", "wreck_parts.py"]


def scatter(m, charred, gray, pale, soot, slab, burnt):
    """Two broken uprights with a loose brick on the left and a trail of gravel."""
    chunk(m, [(17, 35), (20, 29), (28, 26), (29, 33), (31, 42), (18, 42)], charred, 6, seed=71, rough=.35)
    chunk(m, [(15, 40), (19, 34), (26, 32), (30, 38), (29, 43), (21, 42)], gray, 4, seed=72, rough=.35)
    chunk(m, [(31, 34), (37, 34), (37, 45), (34, 49), (31, 46)], gray, 5, seed=73, rough=.35)
    slope(m, [(25, 43), (29, 40), (29, 47), (25, 51)], charred, 3, 74)
    rock(m, [22, 48, 25, 54], charred, 75)
    slope(m, [(9, 43), (13, 39), (15, 41), (10, 46)], slab, 1.5, 76)
    rock(m, [13, 48, 16, 50], pale, 77)
    rock(m, [19, 44, 21, 46], soot, 78)


def prong(m, charred, gray, pale, soot, slab, burnt):
    """A thin post and two banks of rubble with a deep saddle between them."""
    chunk(m, [(10, 42), (12, 31), (14, 29), (14, 42)], burnt, 3, seed=81)
    chunk(m, [(8, 50), (10, 40), (14, 40), (18, 47), (15, 53), (9, 52)], gray, 5, seed=82, rough=.6)
    chunk(m, [(28, 46), (32, 38), (37, 39), (42, 48), (36, 54), (30, 54)], soot, 7, seed=83, rough=.65)
    slope(m, [(13, 49), (17, 45), (26, 44), (32, 46), (31, 55), (17, 55)], pale, 5, 84, rough=.75)
    slope(m, [(15, 53), (22, 48), (26, 50), (23, 60), (16, 58)], slab, 4, 85, rough=.45)
    slope(m, [(22, 55), (30, 46), (33, 53), (30, 58), (24, 59)], charred, 4, 86, rough=.5)
    rock(m, [26, 42, 29, 47], burnt, 87)


def cairn(m, charred, gray, pale, soot, slab, burnt):
    """A blackened column with its scorched front reaching down to the gravel."""
    chunk(m, [(10, 35), (14, 25), (18, 26), (20, 33), (20, 43), (10, 42)], charred, 7, seed=111, rough=.6)
    chunk(m, [(15, 33), (18, 30), (21, 38), (19, 46), (14, 42)], soot, 6, seed=112)
    chunk(m, [(19, 36), (22, 33), (26, 34), (27, 43), (19, 43)], burnt, 5, seed=113, rough=.45)
    chunk(m, [(23, 36), (26, 35), (28, 44), (23, 43)], soot, 4, seed=114)
    chunk(m, [(12, 41), (20, 39), (20, 50), (17, 52), (13, 47)], gray, 5, seed=115, rough=.6)
    slope(m, [(20, 42), (26, 42), (29, 46), (28, 48), (24, 47)], charred, 3, 116)
    slope(m, [(3, 43), (5, 40), (9, 40), (11, 43), (10, 47), (6, 48), (3, 46)], slab, 3, 117)
    rock(m, [9, 50, 12, 53], soot, 118)
    rock(m, [22, 47, 24, 49], soot, 119)
    rock(m, [30, 47, 32, 49], charred, 120)


def shards(m, charred, gray, pale, soot, slab, burnt):
    """Church stonework split into three standing pieces, with fallen red facing."""
    chunk(m, [(6, 44), (9, 31), (13, 32), (16, 37), (16, 44)], gray, 5, seed=91, rough=.45)
    chunk(m, [(3, 46), (5, 42), (15, 39), (17, 49), (11, 54), (9, 48)], burnt, 5, seed=92, rough=.4)
    slope(m, [(7, 45), (13, 42), (15, 50), (11, 53)], slab, 4, 93)
    chunk(m, [(15, 41), (22, 42), (21, 46), (16, 46)], soot, 3, seed=94)
    chunk(m, [(25, 34), (30, 35), (30, 49), (27, 51), (25, 46)], charred, 4, seed=95, rough=.3)
    rock(m, [25, 33, 30, 40], pale, 96, s=0, lifted=True)
    slope(m, [(19, 51), (22, 48), (27, 51), (27, 56), (19, 57)], gray, 3, 97)
    rock(m, [32, 43, 36, 52], charred, 98)


def fin(m, charred, gray, pale, soot, slab, burnt):
    """Leaning pier rising above a fan of orange tiles."""
    chunk(m, [(27, 31), (30, 25), (36, 23), (38, 39), (34, 42), (27, 43)], gray, 7, seed=101, rough=.5)
    chunk(m, [(22, 35), (26, 32), (29, 34), (28, 40), (22, 39)], charred, 5, seed=102)
    chunk(m, [(23, 42), (31, 36), (33, 43), (27, 46)], soot, 4, seed=103)
    slope(m, [(31, 42), (37, 35), (42, 42), (40, 46), (35, 46)], burnt, 5, 104)
    slope(m, [(37, 43), (45, 41), (47, 46), (41, 51)], slab, 4, 105, rough=.5)
    rock(m, [25, 47, 29, 52], charred, 106)
    rock(m, [16, 47, 18, 49], pale, 107)


def build(name, shape, colors):
    parts = [stone(f"{name}.{slot}", color, color - 0x101010, .65) for slot, color in zip(NAMES, colors)]
    heap, m = Pieces(), Mesh(name)
    shape(heap, *parts)
    # Finer chips on the narrow, widely separated fragments.
    chip = .7 if shape in (scatter, shards, splinter) else 1
    # Leave the broad facets exposed between chipped stones. Each stone straddles
    # a surface triangle, so even the ones on the back stay attached.
    for n, (verts, faces, materials) in enumerate(heap.list):
        ids = [m.v(v) for v in verts]
        for face, mat in zip(faces, materials):
            m.f([ids[i] for i in face], mat, False)
        kept = []
        for i, face in enumerate(faces):
            a, b, c = (verts[j] for j in face[:3])
            normal = (b - a).cross(c - a).normalized()
            at = (a + b + c) / 3
            if normal.z < -.45 or at.z < .45 or any((p - at).length < 2.1 for p in kept):
                continue
            kept.append(at)
            seed = 100 * n + i
            mat = materials[i] if rand(seed, 1) < .65 else parts[i % 3]
            brick(m, at, normal, chip * (.65 + .55 * rand(seed, 2)), mat, seed)
    for v in m.verts:
        if v.z == 0:
            v.z = -.16
    bake([m.object()], 512, occlusion=5)


# Charred, grey and pale stone, soot, fired tile and its burnt edge.
ASH = (0x393934, 0x52524F, 0x77716B, 0x231E19, 0x905334, 0x633F2D)
RED = (0x423831, 0x594E4A, 0x8B7362, 0x251916, 0xA64B32, 0x78402E)
MODELS = {}
for shape, colors, covers in (
    (scatter, ASH, ("33F248", "35F199", "36F130", "50F213")),
    (prong, ASH, ("33F249", "35F200", "50F214")),
    (boulder, ASH, ("33F251", "50F216")),
    (tusk, ASH, ("33F252", "50F217")),
    (cairn, ASH, ("33F253", "50F218")),
    (shards, RED, ("36F132",)),
    (stump, RED, ("36F133",)),
    (splinter, RED, ("36F134",)),
    (fin, RED, ("36F135",)),
):
    name = f"{'church' if colors is RED else 'salvage'}-rubble-{shape.__name__}"
    MODELS[name] = (partial(build, name, shape, colors), prop(*covers))
