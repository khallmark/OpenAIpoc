"""Fractured uprights, brickwork and scattered concrete in Rescue, Offices,
Corporate HQ and the Port. Outlines use the Ground camera of wreck_parts."""

from functools import partial

from hospital_rubble import NAMES, brick
from wreck_parts import *

USES = ["hospital_rubble.py", "wreck_parts.py"]


def uprights(m, dark, gray, pale, soot, red, rust):
    chunk(m, [(6, 42), (8, 31), (11, 31.6), (15, 35), (16, 43), (12, 48)], pale, 5, seed=11, rough=.55)
    chunk(m, [(3, 46), (5, 42), (15, 40), (18, 45), (13, 54), (9, 51)], rust, 5, seed=12, rough=.45)
    chunk(m, [(5, 45), (13, 42), (17, 48), (13, 54)], red, 4, seed=13, rough=.35)
    rock(m, [15, 41, 22, 46], dark, 14)
    chunk(m, [(24.5, 44), (25, 33), (30, 34), (30, 46), (28, 50), (25, 47)], gray, 4, seed=15, rough=.42)
    rock(m, [25, 34, 30, 41], rust, 16, s=1, lifted=True)
    rock(m, [19, 48, 26, 57], pale, 17, rough=.52)
    chunk(m, [(32, 44), (34, 43), (36, 49), (32, 52)], dark, 3, seed=18)


def scatter(m, dark, gray, pale, soot, red, rust):
    chunk(m, [(16, 40), (18, 32), (22, 27), (28, 26), (30, 41), (26, 44), (19, 42)], gray, 6, seed=21, rough=.6)
    rock(m, [17, 33, 28, 41], pale, 22, s=-12, rough=.4)
    chunk(m, [(31, 34), (37, 34), (38, 46), (34, 49), (31, 46)], pale, 5, seed=23, rough=.5)
    rock(m, [25, 41, 30, 49], gray, 24, rough=.4)
    chunk(m, [(22, 48), (27, 49), (22, 54)], dark, 3, seed=25)
    chunk(m, [(9, 46), (9, 43), (13, 39), (16, 39), (14, 43)], rust, 3, seed=26)
    rock(m, [13, 48, 16, 51], pale, 27)
    rock(m, [20, 44, 22, 46], dark, 28)


def stump(m, dark, gray, pale, soot, red, rust, shift=0):
    # Rescue puts the whole break eight pixels left of the HQ one. Move
    # the outlines before fitting the feet at the two edges of the tile.
    def piece(outline, mat, depth, seed):
        chunk(m, [(x + shift, y) for x, y in outline], mat, depth, seed=seed, rough=.48)

    piece([(29, 49), (35, 47), (40, 42), (45, 42), (47, 48), (41, 51), (30, 52)], soot, 5, 31)
    piece([(35, 47), (40, 42), (43, 42), (39, 50)], gray, 3, 32)
    piece([(19, 51), (20, 42), (22, 41), (27, 41), (30, 48), (29, 56), (21, 57)], rust, 7, 33)
    piece([(26, 41), (28, 43), (30, 51), (28, 53)], dark, 3, 34)
    piece([(16, 54), (19, 52), (28, 51), (31, 57), (24, 60), (16, 56)], red, 4, 35)
    piece([(28, 54), (34, 51), (36, 54), (32, 57)], gray, 3, 36)
    if shift:
        # The low left chip and the toe of the brickwork project beyond
        # the diamond. Rest both on the near edge rather than flattening them.
        rock(m, [3, 47, 5.5, 49], gray, 37)
        chunk(m, [(8, 53), (11, 51), (19, 53), (21, 57), (16, 56)], red, 3, s=13, seed=38)
        rock(m, [18, 54, 23, 58], rust, 39, s=18)
    else:
        rock(m, [10, 51, 13, 54], rust, 37)


def fork(m, dark, gray, pale, soot, red, rust):
    chunk(m, [(4, 31), (10, 32), (10, 46), (5, 48)], gray, 4, seed=41, rough=.4)
    rock(m, [4, 36, 10, 41], dark, 42, s=-3, lifted=True)
    rock(m, [9, 40, 13, 44], soot, 43)
    chunk(m, [(12, 35), (17, 30), (20, 35), (21, 42), (15, 41), (12, 38)], dark, 5, seed=44, rough=.45)
    chunk(m, [(22, 33), (24, 28), (31, 26), (33, 42), (29, 47), (22, 44)], gray, 6, seed=45, rough=.6)
    chunk(m, [(22, 38), (31, 38), (32, 45), (26, 49), (22, 48)], soot, 5, seed=46, rough=.5)
    chunk(m, [(16, 39), (21, 39), (27, 46), (19, 55), (16, 53)], pale, 5, seed=47, rough=.55)
    chunk(m, [(30, 41), (33, 40), (38, 43), (37, 46), (31, 44)], rust, 3, seed=48)
    rock(m, [43, 47, 46, 50], dark, 49)


def wedge(m, dark, gray, pale, soot, red, rust):
    chunk(m, [(27, 34), (30, 25), (36, 23), (38, 38), (33, 44), (28, 44)], gray, 6, seed=51, rough=.53)
    rock(m, [22, 32, 28, 39], gray, 52, rough=.4)
    rock(m, [25, 39, 30, 46], dark, 53)
    chunk(m, [(32, 44), (36, 35), (38, 36), (41, 45), (37, 46)], rust, 4, seed=54, rough=.55)
    chunk(m, [(38, 43), (45, 41), (47, 45), (40, 51), (38, 49)], red, 4, seed=55, rough=.47)
    rock(m, [25, 47, 30, 52], gray, 56)
    rock(m, [16, 47, 18, 49], pale, 57)


def needle(m, dark, gray, pale, soot, red, rust):
    chunk(m, [(24, 38), (27, 29), (28, 29), (28, 44), (24, 43)], dark, 3, seed=61, rough=.27)
    rock(m, [21, 41, 25, 49], gray, 62)
    chunk(m, [(19, 48), (24, 46), (25, 49), (22, 54), (19, 54)], rust, 3, seed=63, rough=.32)
    chunk(m, [(27, 48), (29, 40), (32, 41), (36, 47), (34, 53), (29, 55)], rust, 5, seed=64, rough=.45)
    rock(m, [30, 51, 35, 54], soot, 65)
    chunk(m, [(25, 54), (29, 49), (31, 51), (26, 56)], red, 3, seed=66)
    rock(m, [35, 46, 39, 50], dark, 67)
    chunk(m, [(37, 44), (39, 42), (43, 42), (45, 46), (40, 51), (37, 48)], pale, 4, seed=68, rough=.48)
    rock(m, [16, 46, 19, 49], gray, 69)


def build(name, shape):
    colors = ((0x343331, 0x211F1B), (0x524F4C, 0x373634), (0x696260, 0x474443),
              (0x211E1A, 0x100E0D), (0xAB623B, 0x804226), (0x895236, 0x5F3722))
    mats = [stone(f"{name}.{slot}", base, patch, .7) for slot, (base, patch) in zip(NAMES, colors)]
    m = Mesh(name)
    shape(m, *mats)
    # Keep the big fractures intact. Embed small chips in their exposed
    # faces, including the backs, without filling the gaps between posts.
    placed = []
    for i, face in enumerate(m.faces.copy()):
        a, b, c = (m.verts[j] for j in face[:3])
        up = (b - a).cross(c - a)
        if up.length < 2:
            continue
        up.normalize()
        center = (a + b + c) / 3
        if center.z < .6 or up.z < -.4 or any((center - p).length < 1.65 for p in placed):
            continue
        placed.append(center)
        mat = m.slots[m.mats[i]]
        brick(m, center - up * .32, up, .66 + .53 * rand(i, 3), mat, i)
    for v in m.verts:
        v.z -= .12
    bake([m.object()], 512, occlusion=5)


MODELS = {name: (partial(build, name, shape), prop(*tags)) for name, shape, *tags in (
    ("rescue-rubble-uprights", uprights, "05F84", "07F227", "08F8"),
    ("rescue-rubble-scatter", scatter, "05F161"),
    ("rescue-rubble-stump", partial(stump, shift=-8), "05F85"),
    ("rescue-rubble-fork", fork, "05F86"),
    ("office-rubble-wedge", wedge, "06F196", "08F6"),
    ("corporate-rubble-stump", stump, "07F228"),
    ("corporate-rubble-needle", needle, "07F229"),
)}
