"""Broken masonry shared by the park, Astrodome and shops. Keep the gaps
between the loose stones: the five heaps have no continuous bed of ash."""

from functools import partial

from hospital_rubble import NAMES, brick, slope
from wreck_parts import *

USES = ["hospital_rubble.py", "wreck_parts.py"]


def wedge(m, coal, gray, pale, soot, clay, rust):
    # A leaning triangular end, a detached upright and a trail of chips.
    chunk(m, [(17, 36), (20, 29), (26, 26), (28, 26), (29, 40), (23, 42), (17, 40)], coal, 6, seed=11, rough=.7)
    chunk(m, [(25, 28), (27, 27), (31, 35), (32, 42), (27, 43)], soot, 4, seed=12)
    chunk(m, [(17, 37), (20, 33), (26, 32), (29, 40), (21, 42), (17, 40)], gray, 4, s=-12, seed=13, rough=.5)
    chunk(m, [(31, 34), (37, 34), (38, 43), (35, 48), (32, 46)], gray, 5, seed=14, rough=.7)
    slope(m, [(9, 46), (10, 42), (14, 39), (18, 38), (14, 43)], clay, 2, 15)
    rock(m, (25, 40, 29.5, 49), coal, 16)
    slope(m, [(22, 48), (27, 50), (22, 54)], gray, 1.8, 17)
    rock(m, (13, 48, 16, 51), rust, 18)
    rock(m, (20, 44, 22, 46), coal, 19)


def fang(m, coal, gray, pale, soot, clay, rust):
    # A narrow torn strip still stands in the foot of the left pier.
    chunk(m, [(10, 41), (13, 29), (14, 29), (14, 46), (10, 48)], rust, 2, s=5, seed=21)
    chunk(m, [(8, 52), (10, 39), (13, 38), (17, 47), (15, 53)], gray, 4, seed=22, rough=.55)
    chunk(m, [(28, 45), (31, 39), (34, 38), (37, 40), (39, 48), (35, 54), (28, 52)], coal, 6, seed=23, rough=.75)
    rock(m, (34, 45, 42, 50), soot, 24)
    slope(m, [(12, 49), (18, 44), (22, 44), (26, 49), (21, 55), (13, 53)], rust, 4, 25, rough=.6)
    slope(m, [(23, 46), (28, 42), (33, 47), (31, 56), (25, 58), (22, 52)], gray, 5, 26, rough=.75)
    slope(m, [(16, 51), (22, 47), (26, 52), (25, 59.5), (17, 57)], clay, 4, 27, rough=.65)
    rock(m, (8, 49, 15, 53), clay, 28)
    rock(m, (25, 51, 31, 58), pale, 29)


def buttress(m, coal, gray, pale, soot, clay, rust):
    chunk(m, [(7, 36), (12, 31), (19, 31), (21, 45), (14, 49), (6, 46)], gray, 7, seed=31, rough=.9)
    chunk(m, [(16, 31), (22, 32), (23, 46), (18, 49)], rust, 5, seed=32, rough=.6)
    chunk(m, [(22, 39), (26, 40), (28, 46), (24, 51), (20, 48)], soot, 4, seed=33, rough=.5)
    slope(m, [(3, 45), (8, 40), (12, 44), (10, 51), (3, 49)], gray, 3, 34, rough=.55)
    rock(m, (12, 42, 18, 53), coal, 35, rough=.5)
    rock(m, (27, 42, 34, 47), rust, 36)
    rock(m, (35, 44, 40, 49), clay, 37)
    rock(m, (18, 52, 21.5, 57), rust, 38)
    rock(m, (27, 49, 30, 51), coal, 39)
    rock(m, (22, 49, 24, 55), gray, 40)


def crest(m, coal, gray, pale, soot, clay, rust):
    # The tile's back corner carries most of the weight, under a rusty cap.
    chunk(m, [(16, 32), (19, 27), (26, 26), (28, 41), (22, 45), (16, 42)], gray, 6, seed=41, rough=.7)
    chunk(m, [(24, 26), (29, 27), (30, 30), (30, 41), (26, 45), (24, 44)], soot, 5, seed=42, rough=.45)
    chunk(m, [(23, 26), (25, 25), (29, 27), (28, 30), (24, 29)], clay, 3, s=-14, seed=43, lifted=True)
    slope(m, [(9, 45), (17, 37), (24, 42), (18, 48), (12, 50)], coal, 4, 44, rough=.65)
    rock(m, (3, 44, 10, 49.5), gray, 45)
    rock(m, (9, 44, 16, 51), gray, 46, rough=.4)
    rock(m, (30, 40, 34, 43), gray, 47)
    rock(m, (16, 51, 19, 54), coal, 48)


def arch(m, coal, gray, pale, soot, clay, rust):
    chunk(m, [(10, 40), (12, 30), (14, 25), (18, 26), (20, 34), (17, 44), (10, 45)], coal, 6, seed=51, rough=.65)
    chunk(m, [(18, 40), (21, 33), (26, 35), (25, 43), (20, 44)], rust, 5, seed=52, rough=.55)
    slope(m, [(22, 42), (25, 37), (29, 45), (28, 48), (25, 46)], soot, 4, 53, rough=.5)
    slope(m, [(13, 44), (17, 39), (21, 48), (16, 52)], gray, 4, 54, rough=.5)
    rock(m, (3, 40, 11, 48), clay, 55, rough=.6)
    rock(m, (9, 50, 12, 53), coal, 56)
    rock(m, (29, 46, 32, 49), soot, 57)
    rock(m, (22, 47, 24, 49), coal, 58)


def build(name, shape):
    colors = (0x393B3B, 0x515354, 0x69655F, 0x242323, 0x896346, 0x604F44)
    if shape is arch:  # Blackened through, even the loose bricks.
        colors = (0x2F3432, 0x444947, 0x525651, 0x191D1B, 0x694F3D, 0x463F38)
    m = Mesh(name)
    parts = [stone(f"{name}.{slot}", color, 0x261F1C, .42) for slot, color in zip(NAMES, colors)]
    shape(m, *parts)
    # Leave chipped brick ends embedded in the broad faces of each solid.
    joints = []
    for i, face in enumerate(m.faces.copy()):
        a, b, c = (m.verts[j] for j in face[:3])
        normal = (b - a).cross(c - a)
        center = (a + b + c) / 3
        if normal.length < 3 or center.z < .7 or any((center - p).length < 1.9 for p in joints):
            continue
        joints.append(center)
        normal.normalize()
        mat = m.slots[m.mats[i]] if i % 3 else parts[i % 5]
        brick(m, center - normal * .28, normal, .8 + .48 * rand(72, i), mat, i + 1)
    for v in m.verts:
        v.z -= .14
    bake([m.object()], 512, occlusion=5)


MODELS = {name: (partial(build, name, shape), prop(*tags)) for name, shape, *tags in (
    ("park-rubble-wedge", wedge, "10F253", "11F238"),
    ("park-rubble-fang", fang, "10F254", "11F239"),
    ("park-rubble-buttress", buttress, "11F241", "12F232"),
    ("park-rubble-crest", crest, "11F242", "12F233"),
    ("park-rubble-arch", arch, "11F243"),
)}
