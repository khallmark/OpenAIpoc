"""The Senate's reception counter: a wood top on two-tone tiled sides.

The sprites show the frame inside the open ends, which stands here round a
shallow recess."""

from counter_parts import *

USES = ["counter_parts.py"]
DEEP, TOP = 20, 9.7


def counter(name, bend):
    look = Look(name)
    top = look.wood("top", 0x9C5F42, 0xBE8651, bend=bend, pitch=0.8, amount=0.75)
    edge = look("edge.paint", 0x8A5538, 0.45)
    gold = look("moulding.trim", 0xCFAA5D, 0.3, 0.6)
    light, dark = look("light.paint", 0xE7E3B6, 0.3), look("dark.paint", 0xA6A69E, 0.3)
    frame, recess = look("frame.paint", 0xB6B2AE, 0.45), look("recess.dark", 0x4E4E4E, 0.8)
    m = Prop(name, joins="ws" if bend else "we")

    path = corner(DEEP) if bend else straight(DEEP)
    tiles = straight(DEEP, xs=(-12, 0, 12))
    if bend:
        tiles = [path[0], ((0, -12), (0, -1), (-8, 8), (-1, 1)), path[1], ((12, 0), (1, 0), (-8, 8), (-1, 1)), path[2]]
    # Half-tile checks carry the pattern on through every joint.
    half = TOP / 2
    rings = section(tiles, [(-3, 0), (-3, half), (-3, TOP), (-1, TOP, 1), (-1, half, 1), (-1, 0, 1)])
    ink = lambda j, i: {0: (dark, light), 1: (light, dark), 3: (light, dark), 4: (dark, light)}.get(j, (frame, frame))[i % 2]
    faces = [([a[j], a[(j + 1) % 6], b[(j + 1) % 6], b[j]], ink(j, i)) for i, (a, b) in enumerate(zip(rings, rings[1:])) for j in range(6)]
    for ring, way in ((rings[0], (1, 0)), (rings[-1], (0, -1) if bend else (-1, 0))):
        mid = [(ring[0][k] + ring[3][k]) / 2 for k in range(3)]
        lip = [tuple(v if abs(v - c) < 1e-6 else v + math.copysign(1.2 if k < 2 else 0.8, c - v) for k, (v, c) in enumerate(zip(p, mid))) for p in ring]
        back = [(p[0] + 4 * way[0], p[1] + 4 * way[1], p[2]) for p in lip]
        for j in range(6):
            k = (j + 1) % 6
            faces += [([ring[j], ring[k], lip[k], lip[j]], frame), ([lip[j], lip[k], back[k], back[j]], recess)]
        faces.append((back, recess))
    m.solid(faces)
    m.loft(section(path, [(-0.4, TOP - 0.4, 1), (-0.4, TOP - 0.4), (-0.4, TOP + 0.1), (-0.4, TOP + 0.1, 1)]), gold, bevel=0.12)
    m.loft(section(path, [(0, TOP, 1), (0, TOP), (0, TOP + 0.9), (0, TOP + 0.9, 1)]), lambda j, i: top if j == 2 else edge, edge, bevel=0.28)
    m.finish()


SHADE = "cream tiles on every side: the near-black sides in the sprites are read as shadow"
MODELS = {
    "senate-counter-run": entry(lambda: counter("senate-counter-run", None), "01F84 01F86 01F88 01F90", SHADE),
    "senate-counter-corner": entry(lambda: counter("senate-counter-corner", "ne"), "01F83 01F85 01F87 01F89", SHADE),
}
