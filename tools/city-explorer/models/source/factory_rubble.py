"""Machine shop wreckage. The narrow gaps between broken castings show the floor.
The robots and flyers use sheets with some heaps printed eight pixels lower,
the large flyers four. Keep their feet on the same plane as the other rubble.
"""

from functools import partial

from hospital_rubble import NAMES, brick, slope
from wreck_parts import *

USES = ["hospital_rubble.py", "wreck_parts.py"]


def stump(m, iron, gray, pale, soot, rust, clay):
    """Crushed orange footing with a black beam trailing away to the right."""
    chunk(m, [(19, 46), (21, 41), (27, 41), (30, 46), (30, 53), (19, 53)], clay, 7, seed=1, rough=.65)
    chunk(m, [(26, 41), (28, 42), (30, 46), (30, 52), (27, 51)], soot, 4, seed=2)
    slope(m, [(29, 49), (35, 47), (40, 43), (43, 45), (32, 53), (29, 53)], soot, 3, 3, rough=.4)
    rock(m, [38, 42, 46, 46], iron, 4, rough=.5)
    rock(m, [35, 44, 41, 48], gray, 5)
    rock(m, [31, 48, 36, 51], iron, 6)
    rock(m, [19, 45, 25, 52], clay, 7, rough=.5)
    rock(m, [22, 46, 29, 53], rust, 8, rough=.5)
    rock(m, [17, 51, 23, 54], rust, 9)
    rock(m, [20, 52, 28, 56], clay, 10, rough=.4)
    rock(m, [11, 47, 13, 48.4], gray, 11)


def splinter(m, iron, gray, pale, soot, rust, clay):
    """A torn rib and two separate spills of brick."""
    chunk(m, [(24, 39), (26, 31), (28, 28.5), (28, 43), (24, 44)], soot, 3, seed=12, rough=.35)
    chunk(m, [(24, 38), (26, 33), (27, 41), (24, 43)], clay, 2, s=-7, seed=13)
    rock(m, [21, 41, 25.5, 48], gray, 14, rough=.4)
    rock(m, [19, 47, 26, 50], clay, 15)
    rock(m, [16, 46, 19, 49], iron, 16)
    rock(m, [19, 49, 23, 54], rust, 17)
    chunk(m, [(29, 39.5), (34, 43), (36, 49), (31, 53), (28, 50)], clay, 5, seed=18, rough=.55)
    rock(m, [32, 45, 39, 49], iron, 19, rough=.5)
    rock(m, [37, 42, 45, 48], gray, 20, rough=.65)
    rock(m, [28, 45, 33, 51], rust, 21, rough=.4)
    rock(m, [27, 49, 34, 53], clay, 22)
    rock(m, [25, 52, 30, 55], rust, 23)


def fin(m, iron, gray, pale, soot, rust, clay):
    """An upright flange with a sheared lug and a fan of oxidised shavings."""
    chunk(m, [(28, 28), (30, 24), (36, 23), (37, 36), (34, 43), (28, 44)], gray, 7, seed=24, rough=.7)
    chunk(m, [(35, 24), (36, 24), (38, 37), (36, 40), (35, 32)], iron, 3, seed=25)
    rock(m, [22, 32, 29, 40], gray, 26, rough=.65)
    rock(m, [27, 34, 35, 43], iron, 27, rough=.6)
    rock(m, [24, 40, 31, 46], gray, 28, rough=.5)
    slope(m, [(33, 41), (36, 35), (40, 40), (42, 45), (38, 47)], clay, 5, 29, rough=.5)
    rock(m, [37, 42, 43, 49], rust, 30, rough=.55)
    rock(m, [40, 41, 45, 45], clay, 31)
    rock(m, [42, 43, 47, 46], rust, 32)
    rock(m, [25, 47, 30, 52], iron, 33)
    rock(m, [16, 47, 18, 49], gray, 34)
    rock(m, [20, 41, 22, 42.5], pale, 35)


def boulder(m, iron, gray, pale, soot, rust, clay):
    """Split concrete jacket, with the dark inner sleeve showing in the crack."""
    chunk(m, [(6, 42), (8, 35), (12, 31), (18, 31), (19, 49), (11, 52), (7, 47)], gray, 8, seed=36, rough=.85)
    chunk(m, [(17, 32), (19, 30), (22, 32), (23, 48), (18, 51)], clay, 6, seed=37, rough=.4)
    rock(m, [21, 40, 27, 49], soot, 38, rough=.5)
    rock(m, [18, 39, 23, 52], iron, 39, rough=.55)
    rock(m, [10, 42, 18, 52], gray, 40, rough=.75)
    rock(m, [3, 44, 10, 50], pale, 41, rough=.45)
    rock(m, [6, 41, 11, 49], gray, 42, rough=.6)
    rock(m, [17, 49, 25, 56], iron, 43, rough=.55)
    rock(m, [26, 42, 31, 47], pale, 44)
    rock(m, [30, 43, 34, 48], clay, 45)
    rock(m, [35, 44, 40, 49], rust, 46)
    rock(m, [27, 49, 30, 51], gray, 47)


def tusk(m, iron, gray, pale, soot, rust, clay):
    """A fractured housing with a narrow dark return and a long crumbled toe."""
    chunk(m, [(16, 31), (19, 27), (25, 25), (29, 27), (29, 41), (24, 46), (16, 45)], gray, 8, seed=48, rough=.85)
    chunk(m, [(27, 28), (30, 28), (30, 41), (26, 45)], soot, 5, seed=49, rough=.4)
    rock(m, [23, 25, 28, 29], clay, 50, s=-9)
    chunk(m, [(20, 34), (22, 35), (23, 44), (20, 46)], clay, 3, seed=51)
    slope(m, [(9, 43), (17, 37), (20, 40), (18, 48), (10, 50)], gray, 4, 52, rough=.6)
    rock(m, [14, 39, 20, 46], pale, 53, rough=.55)
    rock(m, [9, 43, 16, 50], iron, 54, rough=.6)
    rock(m, [3, 44, 10, 50], pale, 55, rough=.55)
    rock(m, [31, 40, 34, 43], gray, 56)
    rock(m, [16, 51, 19, 54], iron, 57)


def scatter(m, iron, gray, pale, soot, rust, clay):
    """A sloping block and a detached end cap. Only chips bridge the gap."""
    chunk(m, [(16, 38), (20, 29), (27.5, 25.5), (31, 35), (31, 42), (18, 41)], iron, 6, seed=58, rough=.6)
    rock(m, [17, 33, 28, 41], gray, 59, s=-10, rough=.55)
    rock(m, [24, 36, 31, 42], gray, 60, rough=.5)
    rock(m, [30.5, 33.5, 37.5, 47], gray, 61, rough=.65)
    rock(m, [31, 41, 38, 48], pale, 62, rough=.45)
    rock(m, [25, 42, 29.5, 49], iron, 63, rough=.4)
    chunk(m, [(22, 48), (27, 49), (22, 54)], iron, 3, seed=64)
    rock(m, [13, 48, 16, 51], gray, 65)
    rock(m, [13, 38, 18, 41], gray, 66)
    chunk(m, [(9, 42), (14, 38), (15, 41), (9, 46)], rust, 3, seed=67)
    rock(m, [20, 44, 22, 46], soot, 68)


def prong(m, iron, gray, pale, soot, rust, clay):
    """A thin rod through a broken collar; light concrete between two stubs."""
    chunk(m, [(10, 41), (12, 30), (14, 29), (14, 45), (10, 46)], clay, 3, seed=69, rough=.3)
    rock(m, [10, 38, 14, 48], gray, 70, rough=.45)
    rock(m, [9, 43, 16, 50], iron, 71, rough=.6)
    chunk(m, [(29, 41), (33, 38), (37, 40), (39, 47), (32, 52), (28, 50)], soot, 6, seed=72, rough=.75)
    rock(m, [29, 39, 35, 46], gray, 73, rough=.5)
    rock(m, [36, 44, 42, 49], iron, 74)
    slope(m, [(13, 48), (19, 44), (30, 44), (34, 49), (24, 56), (19, 54)], pale, 4, 75, rough=.6)
    rock(m, [15, 46, 21, 53], rust, 76, rough=.4)
    rock(m, [19, 45, 25, 53], pale, 77, rough=.45)
    rock(m, [24, 44, 31, 51], gray, 78, rough=.5)
    rock(m, [21, 50, 28, 56], pale, 79, rough=.4)


def apron(m, iron, gray, pale, soot, rust, clay):
    """The wider apron around the same post in the large flyer works."""
    prong(m, iron, gray, pale, soot, rust, clay)
    rock(m, [8, 48, 16, 52], gray, 80)
    rock(m, [13, 50, 22, 56], rust, 81, rough=.55)
    rock(m, [17, 53, 26, 59], clay, 82, rough=.55)
    rock(m, [23, 51, 32, 58], pale, 83, rough=.45)
    rock(m, [30, 47, 39, 54], soot, 84, rough=.6)


def pillar(m, iron, gray, pale, soot, rust, clay):
    """A concrete pier, its right shoulder broken off under the rusted cap."""
    chunk(m, [(18, 39), (20, 25), (21, 22), (26, 22), (28, 26), (29, 46), (19, 48)], iron, 8, seed=85, rough=.8)
    chunk(m, [(20, 29), (21, 22), (24, 22), (24, 37), (19, 43)], gray, 5, seed=86, rough=.5)
    chunk(m, [(11, 40), (12, 34), (16, 38), (18, 47), (12, 51)], soot, 5, seed=87, rough=.5)
    rock(m, [8, 42, 13, 49], gray, 88, rough=.5)
    rock(m, [3, 44, 10, 48], clay, 89)
    rock(m, [16, 38, 24, 48], iron, 90, rough=.8)
    rock(m, [31, 32, 40, 47], clay, 91, rough=.7)
    rock(m, [37, 36, 43, 47], rust, 92, rough=.6)
    rock(m, [27, 40, 37, 51], gray, 93, rough=.8)
    slope(m, [(19, 48), (26, 43), (33, 45), (35, 51), (24, 56), (20, 55)], pale, 5, 94, rough=.7)
    rock(m, [23, 46, 31, 53], gray, 95, rough=.55)


def build(name, shape, colors):
    m = Mesh(name)
    parts = [stone(f"{name}.{slot}", base, patch, .6) for slot, (base, patch) in zip(NAMES, colors)]
    shape(m, *parts)
    # Seat small broken blocks in the larger fracture faces. Leave the narrow
    # ribs and the spaces between castings clear, even on the smallest heap.
    iron, gray, pale, soot, rust, clay = parts
    worn = {iron: gray, gray: iron, pale: gray, soot: iron, rust: clay, clay: rust}
    for seed, face in enumerate(m.faces.copy()):
        a, b, c = (m.verts[i] for i in face[:3])
        normal = (b - a).cross(c - a)
        at = (a + b + c) / 3
        up = normal.normalized()
        if normal.length < 9 or at.z < 1 or up.z < -.1:
            continue
        mat = m.slots[m.mats[seed]]
        brick(m, at - up * .18, up, .75 + .35 * rand(seed, 8), worn[mat] if seed % 3 == 0 else mat, seed)
    for v in m.verts:
        if v.z < .001:
            v.z = -.12
    bake([m.object()], 512, occlusion=5)


ROBOTS = ((0x423F3A, 0x262629), (0x585659, 0x403F3E), (0x867C73, 0x635850),
          (0x211C19, 0x0C0B0B), (0x985B43, 0x754031), (0x744632, 0x523125))
FLYER = ((0x454342, 0x302D28), (0x5E5D5A, 0x474541), (0x6D6B63, 0x514C42),
         (0x30251E, 0x18130F), (0x986948, 0x724C38), (0x58402F, 0x392C23))
MODELS = {name: (partial(build, name, shape, colors), prop(*sprites)) for name, shape, colors, *sprites in (
    ("robotics-rubble-stump", stump, ROBOTS, "23F242"),
    ("robotics-rubble-splinter", splinter, ROBOTS, "23F243"),
    ("robotics-rubble-fin", fin, ROBOTS, "23F244"),
    ("flyer-rubble-boulder", boulder, FLYER, "25F110"),
    ("flyer-rubble-tusk", tusk, FLYER, "25F111"),
    ("flyer-rubble-pillar", pillar, FLYER, "25F116"),
    ("flyer-rubble-scatter", scatter, FLYER, "25F117", "26F253"),
    ("flyer-rubble-prong", prong, FLYER, "25F118"),
    ("lifter-rubble-apron", apron, FLYER, "26F254"),
)}
