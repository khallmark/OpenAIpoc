"""Close-set rubble in the Senate, police station and school.

These share broken sections with the looser tileset heaps. Keep the narrow
uprights intact and leave the gaps between them free of scattered chips.
"""

from functools import partial

from mathutils import Vector

from hospital_rubble import NAMES, Pieces, brick, slope
from tileset_rubble import boulder, cairn, prong, stump, tusk
from wreck_parts import Mesh, bake, chunk, prop, rand, rock, stone

USES = ["hospital_rubble.py", "tileset_rubble.py", "wreck_parts.py"]


def shards(m, charred, gray, pale, soot, slab, burnt):
    """Two stubs of a partition with a broken facing lying between them."""
    chunk(m, [(6, 42), (8, 31), (11, 31), (16, 35), (16, 45)], gray, 6, seed=410, rough=.4)
    chunk(m, [(3, 45), (5, 42), (15, 39), (17, 48), (13, 54)], burnt, 5, seed=411)
    slope(m, [(6, 45), (12, 42), (15, 49), (13, 53)], slab, 4, 412)
    chunk(m, [(15, 40), (22, 42), (21, 46), (15, 46)], soot, 3, seed=413)
    chunk(m, [(24, 45), (25, 33), (28, 33), (30, 35), (30, 47), (27, 50)], charred, 4, seed=414)
    rock(m, [25, 34, 30, 40], pale, 415, s=-2, lifted=True)
    slope(m, [(19, 50), (22, 48), (26, 51), (27, 57), (19, 57)], gray, 4, 416)
    chunk(m, [(32, 44), (34, 43), (36, 49), (32, 52)], charred, 2, seed=417)


def fin(m, charred, gray, pale, soot, slab, burnt):
    """A high narrow ridge with a terracotta cap slid off to one side."""
    chunk(m, [(28, 29), (31, 24), (36, 23), (38, 36), (35, 43), (28, 41)], charred, 7, seed=420, rough=.45)
    chunk(m, [(22, 34), (26, 32), (31, 33), (32, 42), (28, 45), (24, 38)], gray, 5, seed=421)
    slope(m, [(33, 41), (37, 36), (40, 40), (42, 46), (37, 45)], burnt, 4, 422)
    slope(m, [(37, 46), (43, 41), (47, 44), (46, 47), (40, 51)], slab, 4, 423)
    rock(m, [25, 47, 30, 52], charred, 424)
    rock(m, [16, 47, 18, 49], pale, 425)
    rock(m, [20, 40, 23, 43], soot, 426)


def scatter(m, charred, gray, pale, soot, slab, burnt):
    """Split concrete with a thin foot and a detached tile on the left."""
    chunk(m, [(16, 40), (20, 29), (26, 26), (28, 26), (31, 38), (29, 43), (18, 42)], charred, 6, seed=430, rough=.4)
    chunk(m, [(17, 36), (24, 32), (29, 37), (27, 42), (17, 40)], gray, 4, seed=431)
    chunk(m, [(31, 34), (37, 34), (38, 46), (34, 49), (31, 44)], gray, 5, seed=432, rough=.4)
    slope(m, [(25, 43), (29, 40), (30, 48), (22, 54)], soot, 4, 433)
    slope(m, [(9, 43), (13, 39), (16, 39), (10, 46)], slab, 2, 434)
    rock(m, [13, 48, 16, 51], pale, 435)


def spike(m, charred, gray, pale, soot, slab, burnt):
    """A blackened strip of metal above two splintered feet, a stone off to the right."""
    chunk(m, [(24, 39), (27, 29), (28, 29), (28, 44), (24, 43)], soot, 2.2, seed=401)
    chunk(m, [(21, 41), (25, 38), (26, 42), (23, 49), (21, 48)], gray, 3, seed=402)
    slope(m, [(19, 49), (23, 46), (25, 48), (22, 54), (19, 54)], burnt, 3, 403)
    chunk(m, [(28, 45), (29, 40), (32, 41), (36, 46), (35, 53), (29, 54)], burnt, 4, seed=404)
    slope(m, [(25, 53), (31, 46), (35, 49), (34, 52), (26, 56)], slab, 3.5, 405)
    chunk(m, [(36, 46), (38, 42), (43, 42), (45, 46), (40, 51), (37, 49)], pale, 4, seed=406, rough=.5)
    rock(m, [16, 46, 19, 49], charred, 407)


def build(name, shape):
    # Soot, concrete and exposed terracotta. The Senate has more red in its brickwork.
    warm = shape in (shards, stump, spike, fin)
    colors = [(0x494342, 0x302C2A), (0x625F5B, 0x47453F), (0x81776C, 0x554F46),
              (0x272221, 0x100F0E), (0xAB6643, 0x77402D) if warm else (0x917157, 0x674939),
              (0x874932, 0x512C20) if warm else (0x614D3F, 0x33281F)]
    parts = [stone(f"{name}.{slot}", base, patch, .6) for slot, (base, patch) in zip(NAMES, colors)]
    pieces, mesh = Pieces(), Mesh(name)
    shape(pieces, *parts)
    if shape is cairn:
        # The scorched facing needs a backing down to the floor.
        chunk(pieces, [(15, 34), (19, 32), (20, 42), (17, 48), (15, 44)], parts[0], 5, s=-4, seed=440)
    # Embed small bricks in the broken faces, leaving the tips sharp.
    laid = []
    for verts, faces, mats in pieces.list:
        ids = [mesh.v(v) for v in verts]
        # Hull face order can vary. Lay the bricks from the ground up.
        centers = [sum((verts[i] for i in face), Vector()) / len(face) for face in faces]
        for center, face, mat in sorted(zip(centers, faces, mats), key=lambda row: tuple(row[0].zyx)):
            mesh.f([ids[i] for i in face], mat, False)
            a, b, c = (verts[i] for i in face[:3])
            normal = (b - a).cross(c - a).normalized()
            if center.z < .6 or normal.z < -.3 or any((center - p).length < 1.9 for p in laid):
                continue
            laid.append(center)
            seed = len(laid)
            shade = mat if rand(seed, 30) < .72 else parts[seed % 4]
            size = .8 + .6 * rand(seed, 31)
            if shape in (shards, fin, spike, scatter):
                size *= .72
            brick(mesh, center - normal * .3, normal, size, shade, seed)
    for v in mesh.verts:
        v.z -= .13
    bake([mesh.object()], 512, occlusion=5)


MODELS = {name: (partial(build, name, shape), prop(*tags)) for name, shape, *tags in (
    ("senate-rubble-shards", shards, "01F241"),
    ("senate-rubble-stump", stump, "01F242", "02F229"),
    ("senate-rubble-spire", spike, "01F243", "02F230"),
    ("senate-rubble-fin", fin, "01F244", "02F231"),
    ("senate-rubble-scatter", scatter, "01F250", "02F237"),
    ("senate-rubble-cairn", cairn, "01F255", "02F242"),
    ("police-rubble-prong", prong, "02F238"),
    ("police-rubble-boulder", boulder, "02F240"),
    ("police-rubble-tusk", tusk, "02F241", "04F215"),
)}
