"""What is left when a keyboard console or tiered plinth is destroyed. The original
shares fifteen heaps between its tilesets and repaints them. Five are the
hospital's, and the generator quarter falls to two of those. The backs carry on
plainly."""

from functools import partial

from hospital_rubble import NAMES, Pieces, bed, chips, crumble, lump, mound, pillar, scatter, slabs, slope, spike
from wreck_parts import *

USES = ["hospital_rubble.py", "wreck_parts.py"]


def split(m, charred, gray, pale, soot, slab, burnt):
    """A tall block at the right, a broken one in the middle, a slab apart."""
    lump(m, -6, 8, 3, 3.4, gray, 101)
    lump(m, -8.6, -1, 2.4, 2, charred, 102)
    chunk(m, [(12, 31.4), (14, 32), (18, 32.4), (18, 45.6), (14, 47), (12, 44)], gray, 3.5, seed=103, rough=0.6)
    chunk(m, [(20, 35), (22, 31.6), (25, 30.2), (28, 35), (30, 40), (29.4, 46), (24, 46), (21, 40.4)], charred, 5, seed=104, rough=0.7)
    chunk(m, [(20, 35), (24.6, 35), (25, 40), (21.4, 40)], soot, 4, s=-1, seed=105, lifted=True)
    chunk(m, [(30, 34), (32, 28.4), (36.6, 26), (39, 26.4), (39.6, 34), (40, 45.6), (35, 48), (30, 50)], charred, 7, seed=106, rough=0.9)
    chunk(m, [(35, 41), (39.6, 37), (40, 45.6), (35, 48)], soot, 5, seed=107)
    slope(m, [(24.6, 50), (26, 45), (30, 44), (30.4, 50), (27, 55), (25, 55)], pale, 3.4, 108, rough=0.6)
    slope(m, [(39.6, 41), (43, 41.4), (45.8, 43.4), (45.8, 46), (42, 45.6), (39.6, 46)], slab, 2.4, 109)
    rock(m, [18, 41.6, 21, 44], soot, 110)


def clump(m, charred, gray, pale, soot, slab, burnt):
    """A close heap under one upright orange slab."""
    lump(m, 4, 4, 6, 3.4, charred, 120)
    lump(m, -1, 9, 2.6, 3, gray, 119)
    chunk(m, [(28, 37), (31, 34.6), (31, 30), (33, 30), (37, 31), (37, 40), (28, 41)], slab, 4, seed=121, rough=0.5)
    chunk(m, [(22, 39), (24, 36), (28, 38), (30, 42), (29, 49), (24, 49), (22, 47)], gray, 6, seed=122, rough=0.9)
    chunk(m, [(30, 40), (37, 40), (38, 45), (34, 47.4), (30, 46)], soot, 5, seed=123, rough=0.5)
    chunk(m, [(39.6, 40), (43, 40), (45, 45), (44, 48), (39, 48)], soot, 4, seed=124, rough=0.5)
    slope(m, [(36.6, 41), (40, 41), (40.4, 45.4), (37, 46)], pale, 3.4, 125)
    slope(m, [(30, 46.6), (37, 44.6), (40, 48), (38, 53), (32, 54), (29.4, 50)], pale, 4.4, 126, rough=1)
    slope(m, [(24, 49), (29, 48.4), (30, 53), (26, 54), (24, 52)], burnt, 3, 127)
    rock(m, [30, 53, 32.4, 56], slab, 128)
    rock(m, [19, 51, 21, 53], charred, 129)


def prong(m, charred, gray, pale, soot, slab, burnt):
    """One thin post at the left and a wide heap that is dark at the right."""
    bed(m, 4, charred, (-7.6, 6.4, 3, 3.4, gray), (-1, 9, 2.4, 2.4, burnt))
    chunk(m, [(11, 35), (12, 30), (13, 29), (14, 29.4), (14, 43), (11, 43)], burnt, 2.4, seed=141)
    chunk(m, [(10, 41), (14, 40), (16, 44), (16, 51), (9, 51), (9, 46)], gray, 5, seed=142, rough=0.6)
    chunk(m, [(27, 43.4), (30, 39.4), (33, 38), (34, 44), (30, 48)], charred, 5, seed=143, rough=0.6)
    chunk(m, [(31.6, 39), (33.4, 38), (36.6, 39), (38, 43), (39, 50), (38, 54), (32, 54), (31, 48)], soot, 6, seed=144, rough=0.8)
    slope(m, [(17, 45), (24, 44), (31, 44.6), (31, 50), (26, 54), (17, 52)], pale, 5, 145, rough=0.9)
    slope(m, [(8, 49), (12, 48.4), (16.4, 50), (14, 52), (8, 52)], pale, 1.6, 146)
    slope(m, [(23, 51), (30, 48), (31.6, 54), (30, 58), (24, 59)], charred, 4, 147, rough=0.8)
    slope(m, [(15, 57), (17, 51.6), (20, 51), (23, 55), (22.4, 59), (17, 58)], slab, 3.4, 148)
    rock(m, [38, 45, 42, 50], burnt, 149)


def fin(m, charred, gray, pale, soot, slab, burnt):
    """A tall leaning block with orange slabs slid off its right side."""
    lump(m, -4, 7, 3.2, 3.6, gray, 161)
    lump(m, 1.5, 5.5, 4.2, 3, charred, 162)
    chunk(m, [(28, 30), (30, 26), (33, 24), (35.6, 23), (36.6, 28), (37, 38), (36, 43), (28, 44)], charred, 6, seed=163, rough=0.9)
    chunk(m, [(22, 34), (25, 32), (28, 33), (28.4, 38), (23.4, 40), (22, 38)], gray, 4, s=-9, seed=164, rough=0.6)
    chunk(m, [(25, 40), (29, 38), (30.4, 44), (28, 46), (25.4, 44)], soot, 4, seed=165)
    slope(m, [(33, 41), (36, 36), (38, 37), (40, 40), (41, 45), (38.6, 48), (34, 44.4)], slab, 5, 166)
    slope(m, [(38, 45), (42, 42), (45, 41.6), (47, 45), (45, 48), (41, 50), (38.6, 50.6)], burnt, 4, 167, rough=0.6)
    rock(m, [25, 47, 29, 52], charred, 168)
    rock(m, [16, 47, 18.4, 49.2], pale, 169)


def cairn(m, charred, gray, pale, soot, slab, burnt):
    """A pointed pile at the left of the tile, pale rubble at its foot."""
    lump(m, -9, 5, 2.8, 3, gray, 181)
    chunk(m, [(10, 33), (12, 29), (14, 25), (17, 26), (18.6, 29), (20, 33), (20, 42), (10, 42)], charred, 6, seed=182, rough=0.8)
    chunk(m, [(15, 33), (18.6, 30), (20, 36), (20, 41), (15, 40)], soot, 4, s=-3, seed=183, lifted=True)
    chunk(m, [(18, 37), (20, 34), (22, 33), (26, 34), (27, 42), (18, 42)], burnt, 5, seed=184, rough=0.6)
    chunk(m, [(23, 36), (26, 34.6), (27, 42.6), (22.6, 43)], soot, 4, seed=185)
    chunk(m, [(12, 41), (20, 39), (20.4, 50), (17, 52), (13, 47)], gray, 5, seed=186, rough=0.7)
    slope(m, [(20, 42), (26, 42), (29, 46), (28, 48), (24, 47)], charred, 3, 187, rough=0.5)
    slope(m, [(3, 43.4), (5, 40), (9, 40), (11, 43), (10, 47.4), (6, 48), (3, 46)], slab, 3, 188, rough=0.6)
    rock(m, [9, 50, 12, 53], soot, 189)
    rock(m, [22, 47, 24.4, 49.4], soot, 190)
    rock(m, [29.6, 46.6, 32, 49], charred, 191)


def stump(m, charred, gray, pale, soot, slab, burnt):
    """The stump of an orange post in front of a low dark ridge."""
    lump(m, -5, 5, 3, 3, charred, 201)
    chunk(m, [(19, 47), (20, 42), (22, 41), (27, 41), (29, 46), (30, 51), (29, 57), (20, 58)], burnt, 7, seed=202, rough=0.7)
    chunk(m, [(26.4, 41), (28, 42), (30.4, 50), (28, 52)], soot, 5, seed=203, lifted=True)
    chunk(m, [(30, 48), (35, 47), (40, 42), (45, 41.6), (46, 47), (42, 51), (31, 52)], soot, 5, seed=204, rough=0.7)
    chunk(m, [(35, 45), (39, 43), (38, 48), (35, 49)], gray, 4, seed=205, lifted=True)
    slope(m, [(28, 53), (35, 51), (35.6, 54), (30, 57)], pale, 2.6, 206, rough=0.4)
    slope(m, [(16, 52), (20, 51), (26, 53.4), (28, 57), (24, 60), (19, 58), (16, 56)], slab, 3.4, 207, rough=0.5)
    rock(m, [10, 51.6, 13, 54], slab, 208)


def splinter(m, charred, gray, pale, soot, slab, burnt):
    """A thin black spike beside a low orange heap."""
    lump(m, -4, 5, 3.4, 3, charred, 221)
    chunk(m, [(25, 38), (26, 31), (27, 29), (28, 29), (28.4, 42), (25, 43)], soot, 2.6, seed=222)
    chunk(m, [(24, 39.6), (28, 38.4), (29, 43), (24.6, 44)], burnt, 3.4, seed=223)
    chunk(m, [(21, 41), (24, 40), (25, 47), (21, 47.6)], gray, 3, seed=224)
    chunk(m, [(28, 45), (30, 40), (33, 41.4), (35, 45), (36, 50), (35, 54), (29, 54)], burnt, 6, seed=225, rough=0.8)
    chunk(m, [(35, 46), (38, 45), (38, 49), (35.4, 50)], charred, 3, seed=226)
    chunk(m, [(38, 44), (40, 42), (43, 42), (45, 45), (44, 49), (39, 51), (37, 48)], pale, 4, seed=227, rough=0.6)
    slope(m, [(19, 47), (24, 46), (25, 50), (23, 53.6), (19, 53.6)], burnt, 2.8, 228)
    slope(m, [(30, 51), (35, 50.6), (34, 54.6), (30, 55)], soot, 2.4, 229)
    slope(m, [(25, 53), (28, 50), (29.6, 53.6), (27, 56), (25, 55)], slab, 2.6, 230)
    rock(m, [16, 46, 19, 49], charred, 231)


def shards(m, charred, gray, pale, soot, slab, burnt):
    """A gray block behind an orange one, and upright pieces standing apart. Robotics
    draws this heap 7 pixels lower, past the tile. This is where the others have it."""
    chunk(m, [(6, 43), (7, 36), (9, 32), (12, 32), (15, 35), (15.6, 43)], gray, 5, seed=242, rough=0.5)
    chunk(m, [(5, 43), (7, 40.6), (14, 39), (16, 43), (17, 50), (15, 52.6), (9, 51), (5, 48)], burnt, 6, seed=241, rough=0.7)
    slope(m, [(6, 44), (13, 43), (15, 49), (12, 51), (7, 49)], slab, 5, 243)
    chunk(m, [(16, 42), (21, 42), (21.6, 47), (16, 47)], soot, 3, seed=244)
    chunk(m, [(25, 34), (30, 34), (30, 41), (25, 41)], pale, 3, s=17, seed=245, lifted=True)
    chunk(m, [(25, 39), (30, 39), (30, 49), (28, 51), (25, 49)], charred, 3, seed=246, rough=0.4)
    slope(m, [(19, 50.4), (23, 49), (26, 51), (26, 54), (22, 55), (19, 53)], gray, 3, 247, rough=0.5)
    chunk(m, [(32, 44), (34, 44), (35.6, 49), (34.4, 51.6), (32, 51.6)], charred, 2.6, seed=248)


def boulder(m, charred, gray, pale, soot, slab, burnt):
    """One big lump at the left, cracked open, with tiles thrown right."""
    lump(m, -9, 6, 2.8, 3, charred, 261)
    chunk(m, [(6, 41), (8, 35), (12, 31), (17, 31), (21, 32), (22, 38), (22, 50), (10, 50), (6, 48)], gray, 7, seed=262, rough=1.1)
    chunk(m, [(17, 31.6), (21.6, 31.6), (22, 40), (18, 41)], burnt, 5, s=-4, seed=263, lifted=True)
    chunk(m, [(18, 40), (20.4, 40), (20.4, 50), (18, 50)], soot, 6, seed=264, lifted=True)
    chunk(m, [(22.6, 40), (26, 40), (26, 49), (23, 49)], soot, 4, seed=265)
    slope(m, [(3, 45), (8, 42), (11, 45), (11, 50), (5, 50)], pale, 3, 266, rough=0.6)
    slope(m, [(17, 50), (25, 48.4), (25, 55), (19, 57)], charred, 3.4, 267, rough=0.7)
    slope(m, [(27, 43), (31, 42), (34, 45), (33, 47.6), (27, 46)], slab, 2.2, 268)
    rock(m, [27, 49, 30, 51.2], pale, 269)
    rock(m, [35, 44, 40, 49], slab, 270)


def tusk(m, charred, gray, pale, soot, slab, burnt):
    """A tall curved block over a tail of rubble that runs left."""
    lump(m, -5, 3, 3.4, 3.4, charred, 281)
    chunk(m, [(16, 33), (19, 28), (25, 25), (29, 26), (30, 28), (30, 41), (26, 46), (20, 47), (16, 43)], gray, 7, seed=282, rough=1)
    chunk(m, [(27, 30), (30, 28), (30, 41), (27, 45)], soot, 5, s=-3, seed=283, lifted=True)
    chunk(m, [(24, 25), (28, 25.6), (29, 28), (25, 29)], slab, 4, s=-4, seed=284, lifted=True)
    chunk(m, [(20, 32), (22, 31), (22.6, 43), (20, 45)], charred, 4, s=0, seed=285, lifted=True)
    slope(m, [(9, 43), (14, 39.4), (19, 38), (20, 46), (15, 49), (9, 48)], pale, 4, 286, rough=0.8)
    slope(m, [(3, 47), (6, 44.6), (10, 45), (11, 49), (4, 49.6)], burnt, 2, 287, rough=0.5)
    rock(m, [31, 40, 34, 43], pale, 288)
    rock(m, [16, 51, 19, 54], charred, 289)


OPEN = (scatter, split, clump, fin, cairn, stump, splinter, shards, boulder, tusk)  # floor shows between the pieces


def lit(color):
    """A color measured on a sprite, which has its shade painted in. Stones cast their own."""
    return sum(min(255, round((color >> k & 255) * 1.25)) << k for k in (16, 8, 0))


def heap(name, shape, look):
    parts = [stone(f"{name}.{n}", lit(base), lit(patch), 0.6) for n, (base, patch) in zip(NAMES, look)]
    m, pieces = Mesh(name), Pieces()
    shape(pieces, *parts)
    crumble(m, pieces.list, parts)
    chips(m, parts[:3] if shape in OPEN else parts[:5], len(name))
    bake([m.object()], 512, occlusion=5)


# The order of the colours is that of NAMES, each measured on its own sprite.
HEAPS = {
    "police-rubble-split": ("02F232", split, ((0x31302D, 0x1F211F), (0x373836, 0x292C29), (0x494744, 0x45423E), (0x151312, 0x080808), (0x5B3D29, 0x402F21), (0x31302D, 0x1F211F))),
    "police-rubble-clump": ("02F239", clump, ((0x252B2B, 0x202020), (0x4E4A45, 0x43403A), (0x4C433D, 0x312F2B), (0x211F1F, 0x0E0E0F), (0x6B5243, 0x574637), (0x513F31, 0x312A25))),
    "school-rubble-scatter": ("04F211", scatter, ((0x38332C, 0x2C241D), (0x43403A, 0x3B342C), (0x423832, 0x231810), (0x38332C, 0x2C241D), (0x6D523C, 0x483C2E), (0x38332C, 0x2C241D))),
    "school-rubble-prong": ("04F212", prong, ((0x4A4239, 0x3C342C), (0x44433F, 0x332F28), (0x64564E, 0x5D4D44), (0x27221C, 0x15120C), (0x805F49, 0x725946), (0x2C261D, 0x1C1810))),
    "corporate-rubble-scatter": ("07F224", scatter, ((0x323430, 0x242823), (0x3E3D3B, 0x312F2E), (0x3F3E39, 0x1D201D), (0x323430, 0x242823), (0x664738, 0x463730), (0x323430, 0x242823))),
    "corporate-rubble-fin": ("07F225", fin, ((0x3E3A36, 0x332F2C), (0x35322E, 0x262824), (0x333533, 0x283028), (0x38302A, 0x28231E), (0x5B4534, 0x493731), (0x523E2B, 0x3B2C1D))),
    "astrodome-rubble-mound": ("10F251", mound, ((0x2E2D29, 0x21211D), (0x353432, 0x292A25), (0x444241, 0x323330), (0x1F1E1A, 0x171612), (0x69442E, 0x543927), (0x35281D, 0x231C16))),
    "astrodome-rubble-pillar": ("10F252", pillar, ((0x2D2F2D, 0x1D1F1D), (0x343431, 0x252722), (0x444242, 0x353534), (0x222320, 0x131512), (0x64432C, 0x563C25), (0x3F3427, 0x2B241D))),
    "shop-rubble-cairn": ("12F234", cairn, ((0x2E312F, 0x232621), (0x353635, 0x252523), (0x2E312F, 0x232621), (0x221D1C, 0x1F1717), (0x655D4D, 0x584F42), (0x433F3A, 0x312C2A))),
    "shop-rubble-slabs": ("12F225", slabs, ((0x343531, 0x252926), (0x36332E, 0x232320), (0x594E40, 0x494037), (0x282422, 0x201818), (0x705030, 0x583F29), (0x332B23, 0x23201F))),
    "shop-rubble-prong": ("12F230", prong, ((0x48413A, 0x37332F), (0x414243, 0x302D2D), (0x5F594E, 0x554B3E), (0x252322, 0x181212), (0x7C5F3E, 0x775B3A), (0x2A2521, 0x201818))),
    "residence-rubble-scatter": ("15F229", scatter, ((0x30312F, 0x212222), (0x3F3E3A, 0x31332E), (0x3D3936, 0x1D1B15), (0x30312F, 0x212222), (0x6B503D, 0x473B2D), (0x30312F, 0x212222))),
    "armory-rubble-stump": ("22F244", stump, ((0x423F3B, 0x343434), (0x423F3B, 0x343434), (0x514434, 0x3D372A), (0x1E1D1B, 0x101010), (0x7A4332, 0x62402E), (0x643D28, 0x573620))),
    "armory-rubble-splinter": ("22F245", splinter, ((0x31291E, 0x1D1C13), (0x363531, 0x302E27), (0x484038, 0x393532), (0x2C251B, 0x171510), (0x753A2A, 0x57331F), (0x543521, 0x422B1B))),
    "robotics-rubble-spike": ("23F246", spike, ((0x2D2F29, 0x1A261F), (0x3E3B36, 0x31322E), (0x342B26, 0x0E0B09), (0x211711, 0x090908), (0x6A412C, 0x563925), (0x4E3323, 0x3A2418))),
    "robotics-rubble-shards": ("23F241", shards, ((0x393733, 0x242826), (0x434240, 0x393939), (0x67534D, 0x5D4F49), (0x0C0E0C, 0x080808), (0x563621, 0x462B1A), (0x412D20, 0x311D12))),
    "lifter-rubble-spike": ("26F250", spike, ((0x302F2B, 0x222421), (0x3D3B37, 0x31312D), (0x383029, 0x181311), (0x271C15, 0x15130F), (0x6F4028, 0x603721), (0x533423, 0x42261B))),
    "construction-rubble-stump": ("27F250", stump, ((0x423E37, 0x36312D), (0x423E37, 0x36312D), (0x50443A, 0x38312B), (0x1C1B19, 0x0D0D0D), (0x764C37, 0x693D2B), (0x653925, 0x4D331F))),
    "construction-rubble-splinter": ("27F251", splinter, ((0x2E261F, 0x1C1814), (0x393530, 0x302E29), (0x484038, 0x39332D), (0x2A231B, 0x171510), (0x683F2A, 0x50301C), (0x4E3322, 0x36291C))),
    "warehouse-rubble-split": ("30F251", split, ((0x30302F, 0x1D2121), (0x363837, 0x262B2A), (0x494744, 0x45423E), (0x181716, 0x0F0F0F), (0x613827, 0x452D27), (0x30302F, 0x1D2121))),
    "warehouse-rubble-pillar": ("30F255", pillar, ((0x2C2D2C, 0x1A1C1B), (0x333331, 0x212525), (0x44423F, 0x363635), (0x1F2121, 0x111111), (0x693C2A, 0x58342C), (0x3D2F27, 0x1E1F1E))),
    "tubes-rubble-pillar": ("35F198", pillar, ((0x2F302B, 0x211F15), (0x363631, 0x282822), (0x444442, 0x383836), (0x25241D, 0x18140A), (0x63442C, 0x553E21), (0x3F3424, 0x2E2318))),
    "tubes-rubble-boulder": ("35F202", boulder, ((0x3A3733, 0x2C2923), (0x444241, 0x383838), (0x424144, 0x353335), (0x20170F, 0x1E130B), (0x5E4B3C, 0x4D3E30), (0x4D412E, 0x3D3424))),
    "tubes-rubble-tusk": ("35F203", tusk, ((0x292926, 0x201D14), (0x403E3A, 0x36332C), (0x424144, 0x343436), (0x1E140C, 0x1E130B), (0x654831, 0x5A482C), (0x403D3F, 0x322E32))),
}
MODELS = {name: (partial(heap, name, shape, look), prop(sprite)) for name, (sprite, shape, look) in HEAPS.items()}
