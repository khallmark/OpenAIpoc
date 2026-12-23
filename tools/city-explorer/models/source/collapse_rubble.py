"""What piles up where a falling wall, floor or prop lands. RUBBLE.DAT lists five
heaps each for props and for walls, and the next part to land turns one into the
next. The wall heaps are the same five in every tileset, and the ones at right
walls are mirrored. UFOs repaint the prop heaps brown. The backs carry on plainly."""

from functools import partial

from hospital_rubble import LOOK, NAMES, Pieces, chips, crumble, lump, pillar, slabs, slope
from tileset_rubble import cairn, fin, prong, splinter, split
from wreck_parts import *

USES = ["hospital_rubble.py", "tileset_rubble.py", "wreck_parts.py"]
UFO = ((0x3C352F, 0x302A26), (0x50483F, 0x413A33), (0x655A4D, 0x51473D), (0x292521, 0x1E1B18), (0x594A3B, 0x483B30), (0x463B32, 0x373029))


def crumbs(m, charred, gray, pale, soot, slab, burnt):
    """A few stones in a line along the foot of the wall."""
    for i, (box, mat) in enumerate((([2.4, 48, 7, 52.6], pale), ([6, 45.8, 10, 50], gray), ([11.4, 44, 17, 49], slab), ([17, 40, 22.6, 44.2], pale),
                                    ([23, 41, 26, 45], burnt), ([10.6, 49, 13, 51.2], burnt), ([8, 50, 10, 51.6], soot), ([18, 46.8, 19.4, 48], gray))):
        rock(m, box, mat, 301 + i)


def ridge(m, charred, gray, pale, soot, slab, burnt):
    """A low broken ridge, with slabs at both ends."""
    chunk(m, [(6, 45), (8, 41), (12, 40), (14, 41), (14, 47), (12, 51), (7, 51)], gray, 4, seed=311, rough=0.5)
    chunk(m, [(12, 42), (15, 41), (20, 40), (21, 43), (19, 47), (13, 48)], charred, 4, seed=312, rough=0.5)
    slope(m, [(2, 50), (5, 46), (9, 48), (9, 53), (5, 54.6), (1.4, 52.6)], burnt, 2.6, 313, rough=0.4)
    slope(m, [(4, 51), (10, 49), (11.6, 53), (7, 54.8)], charred, 1.8, 314)
    slope(m, [(10, 41), (13.4, 40), (14, 44), (11, 45)], slab, 3, 315)
    rock(m, [21.6, 42, 27, 47], slab, 316)
    rock(m, [20, 41, 23, 44.6], soot, 317)
    rock(m, [13, 45, 17, 48.8], pale, 318)


def leaning(m, charred, gray, pale, soot, slab, burnt):
    """Two orange slabs leaning on a gray heap."""
    lump(m, -6.4, -3, 3.4, 2.6, charred, 321)
    chunk(m, [(9, 45), (10, 40), (13, 37), (16.4, 37), (18, 40), (15, 47), (10, 48)], slab, 4, seed=322, rough=0.4)
    chunk(m, [(14, 47), (18, 41), (21, 40), (22.6, 43), (19, 50), (15, 52), (12, 51)], slab, 4, seed=323, rough=0.4)
    chunk(m, [(21, 41), (25, 40.4), (27, 43), (24, 48), (20, 49)], soot, 4, seed=324, rough=0.4)
    slope(m, [(5, 47), (9, 44), (13, 47), (12, 53), (7, 55), (3, 52)], gray, 3.6, 325, rough=0.7)
    slope(m, [(1, 52), (4, 49), (9, 50), (10, 54), (4, 54)], charred, 1.8, 326, rough=0.4)
    rock(m, [24, 43, 28.6, 46.6], burnt, 327)
    rock(m, [17, 48.6, 21, 51.4], gray, 328)


def bank(m, charred, gray, pale, soot, slab, burnt):
    """A long bank, pale and burnt in front, gray behind."""
    lump(m, -7, -2, 4, 4, charred, 331)
    chunk(m, [(8, 40), (12, 34.4), (17, 33.4), (20, 35), (20, 43), (9, 45)], gray, 6, seed=332, rough=0.9)
    chunk(m, [(20, 36), (22, 34.4), (25, 34.6), (28, 39), (29, 44), (26, 47), (21, 46)], gray, 5, seed=333, rough=0.8)
    chunk(m, [(18, 35), (21, 34.4), (22, 43), (19, 45)], soot, 4, seed=334)
    slope(m, [(0.8, 45), (4, 40), (9, 41), (13, 46), (12, 51), (2, 51.6)], pale, 5, 335, rough=1)
    slope(m, [(9, 42), (16, 41), (21, 43), (18, 50), (13, 52.6), (9, 51)], burnt, 4.6, 336, rough=0.9)
    slope(m, [(1, 49), (8, 48.6), (9, 52), (2, 52)], burnt, 1.6, 337)
    rock(m, [17.4, 42, 22, 46.6], slab, 338)


def boulders(m, charred, gray, pale, soot, slab, burnt):
    """A tall heap, with orange slabs down its left side and in front."""
    lump(m, -5.4, -2, 5, 5, charred, 341)
    chunk(m, [(17, 31), (20, 27.4), (23, 27.6), (26, 31), (28, 38), (29, 47), (24, 50), (17, 48)], gray, 7, seed=342, rough=1)
    chunk(m, [(6, 35), (9, 32.4), (15, 32.6), (17, 36), (17, 47), (8, 48)], charred, 7, seed=343, rough=1)
    chunk(m, [(23, 33), (26, 32), (29, 40), (29, 49), (25, 49)], soot, 5, seed=344)
    chunk(m, [(2, 41), (5, 34), (8, 33.4), (7, 46), (2, 49)], slab, 4, seed=345, rough=0.6)
    slope(m, [(1.6, 46), (5, 43.4), (10, 44), (15, 49), (14, 53.4), (6, 50.4), (2, 48.2)], slab, 5, 346, rough=1)
    slope(m, [(11, 44), (16, 42.4), (19, 47), (19, 53), (15, 53.6)], pale, 5, 347, rough=0.7)
    slope(m, [(19, 47), (24, 45), (24, 51), (20, 54), (17, 54)], charred, 3.6, 348, rough=0.6)
    chunk(m, [(28, 39), (30, 39), (32.6, 45), (31, 48.6), (28, 48)], burnt, 3.4, seed=349)
    rock(m, [15.4, 50.4, 19.6, 54], gray, 350)


def leaner(m, charred, gray, pale, soot, slab, burnt):
    """A tall slab at the left, its foot buried by a tail of rubble."""
    lump(m, -8, 5, 3.4, 3.4, charred, 361)
    chunk(m, [(6, 25), (8, 24.4), (12, 27), (14.6, 30), (15, 43), (11, 47), (5, 45), (5, 33)], gray, 6, seed=362, rough=0.8)
    chunk(m, [(12, 30), (15, 30), (16, 42), (13, 44)], soot, 4, s=-9, seed=363, lifted=True)
    chunk(m, [(3, 41), (5, 34), (9, 32), (10, 43), (4, 44)], slab, 4, seed=364, rough=0.5)
    slope(m, [(4.6, 45), (12, 43), (18, 43), (20, 50), (16, 55), (9, 53), (6, 50)], gray, 5, 365, rough=1.1)
    slope(m, [(16, 44), (21, 41.4), (25, 46), (25, 52), (18, 52)], pale, 5, 366, rough=0.7)
    slope(m, [(21, 45), (24, 45), (27.6, 50), (26, 56), (22, 53)], soot, 4, 367, rough=0.6)
    slope(m, [(14, 52), (20, 50), (25, 53), (25, 58.4), (20, 58)], charred, 3, 368, rough=0.6)
    rock(m, [31, 51, 33, 53], burnt, 369)
    rock(m, [28, 54, 30, 57], soot, 370)


def pile(name, shape, look, size):
    parts = [stone(f"{name}.{n}", base, patch, 0.6) for n, (base, patch) in zip(NAMES, look)]
    m, heap = Mesh(name), Pieces()
    shape(heap, *parts)
    crumble(m, heap.list, parts)
    if size > 256:  # the chips ring the tile, which a wall heap only edges
        chips(m, parts[:3], len(name))
    bake([m.object()], size, occlusion=5)


WALLS = (crumbs, ridge, leaning, bank, boulders)
MODELS = {f"wall-rubble-{shape.__name__}": (partial(pile, f"wall-rubble-{shape.__name__}", shape, LOOK, 256), prop(f"03L{80 + i}", f"03R{59 + i}"))
          for i, shape in enumerate(WALLS)}
MODELS["collapse-rubble-leaner"] = (partial(pile, "collapse-rubble-leaner", leaner, LOOK, 512), prop("08F7"))
MODELS |= {f"ufo-rubble-{shape.__name__}": (partial(pile, f"ufo-rubble-{shape.__name__}", shape, UFO, 512), prop(sprite))
           for shape, sprite in ((splinter, "51F99"), (fin, "51F100"), (split, "51F101"), (pillar, "51F95"), (slabs, "51F94"), (prong, "54F98"), (cairn, "55F97"), (leaner, "54F100"))}
