"""Standalone beam pods with closed cages and coil ends, separate from fitted scenery."""

from equipment_parts import *
from disruptor_beams import A, A4, R, DROP, GAP, growth, surfaces, pair, MODELS as family

USES = ["disruptor_beams.py", "equipment_parts.py"]


def tube(M):
    m = Mesh("tube")
    y = lambda px: -(2.95 / 2 - (px - 60) * A)
    turned = lambda stations, mat=M.black, sides=16, **k: m.lathe([(y(a), r * R) for a, r in stations], mat, sides=sides, **k)
    # Muzzle brake on a thin barrel.
    turned([(120, 0), (120, 16), (60, 17), (60, 28), (85, 28), (88, 53), (346, 53), (350, 28), (505, 28)], M.brake, 12, caps=False, flow=1)
    # Dark core: a half shell over two growths, seen between rods and sleeve.
    m.prism([(86 * R * cos(pi * i / 6), 86 * R * sin(pi * i / 6)) for i in range(7)], y(590), y(470), M.black, axis="y", bevel=0)
    for a, r in ((540, 62), (800, 74)):
        m.ball((0, y(a), -10 * R), (r * R, 46 * A, r * R), M.shag, sides=8, rings=5)
    # Perforated sleeve with rolled rims, then two discs and the black end cap.
    turned([(585, 121), (593, 121), (593, 116), (766, 116), (766, 121), (774, 121)], M.sleeve, 16)
    turned([(774, 80), (820, 80), (820, 114), (840, 114), (840, 104), (862, 104), (862, 116), (920, 116), (920, 52), (985, 36)])
    # Front cage: four bent rods carrying springs, joined by a ring.
    for i in range(4):
        m.xf = Matrix.Rotation(i * TAU / 4, 4, "Y")
        m.tube([(0, y(a), r * R) for a, r in ((308, 45), (305, 90), (325, 108), (400, 109), (590, 109))], 5 * R, M.chrome, sides=4, caps=False)
        coil = []
        for k in range(5):
            a = 408 + k * 35
            coil += [(y(a), 5.5 * R), (y(a + 17), 11 * R)]
        m.lathe(coil, M.graphite, at=(0, 0, 109 * R), sides=6)
        m.xf = Matrix()
    hoop = lambda a, r: turned([(a - 6, r - 4), (a, r + 5), (a + 6, r - 4), (a - 6, r - 4)], M.chrome, sides=12, caps=False, flow=1)
    hoop(395, 109)
    # Rear cage: six rods and three hoops round the glowing growth.
    for i in range(6):
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 6, 4, "Y")
        m.tube([(0, y(a), r * R) for a, r in ((958, 30), (962, 98), (1312, 102), (1322, 84))], 5 * R, M.chrome, sides=6)
        m.xf = Matrix()
    for a in (1085, 1195, 1312):
        hoop(a, 101)
    growth(m, M, y(1148), 170 * A, 86 * R, sides=12)
    return m.object()


def light():
    y = lambda px: -(2.95 / 2 - (px - 60) * A)
    M = surfaces("light-disruptor-beam", GAP, {"sleeve": (y(606), 29.5 * A, 6)}, (y(130), 82 * A))
    pair("light-disruptor-beam", (M, tube(M)), GAP, DROP, -0.29, y(60))


def medium():
    """Plate V30: the front rods run on over a half shell full of growths, and
    the rear cage is longer. 2 x 3 cells."""
    gap, drop, U, V = 0.50, -0.66, 0.00842, 0.0118  # units per plate pixel along and across
    y = lambda px: (px - 1295) * U
    M = surfaces("medium-disruptor-beam", gap, {"sleeve": (y(1217), 9.8 * U, 6)}, (y(1050), 23 * U))
    m = Mesh("tube")
    turned = lambda stations, mat=M.black, sides=16, caps=False, **k: m.lathe([(y(a), r * V) for a, r in stations], mat, sides=sides, caps=caps, **k)
    turned([(1052, 0), (1052, 8), (1035, 8), (1035, 12), (1046, 12), (1048, 16), (1122, 16), (1124, 8), (1160, 8)], M.brake, 12, flow=1)
    for a, r, w in ((1168, 17, 15), (1194, 21, 16), (1295, 25, 20), (1330, 27, 20)):
        m.ball((0, y(a), -3 * V), (r * V, w * U, r * V), M.shag, sides=7, rings=5)
    shell = [(cos(pi * i / 8), sin(pi * i / 8)) for i in range(9)]
    m.prism([(20 * V * a, 20 * V * b) for a, b in shell], y(1214), y(1180), M.black, axis="y", bevel=0)
    m.prism([(30 * V * a, 30 * V * b) for a, b in shell], y(1360), y(1268), M.black, axis="y", bevel=0)
    turned([(1212, 34), (1214, 36), (1217, 34), (1266, 34), (1269, 36), (1271, 34)], M.sleeve, 18, caps=True)
    turned([(1356, 20), (1357, 34), (1364, 34), (1365, 31), (1369, 31), (1370, 35), (1388, 35), (1388, 20), (1404, 18)], caps=True)
    for i in range(6):
        m.xf = Matrix.Rotation(i * TAU / 6, 4, "Y")
        m.tube([(0, y(a), r * V) for a, r in ((1086, 15), (1085, 29), (1090, 33), (1357, 33))], 1.5 * V, M.chrome, sides=3, caps=False)
        m.lathe([(y(1112 + k * 11), (2.0 if k % 2 else 3.6) * V) for k in range(9)], M.graphite, at=(0, 0, 33 * V), sides=6)
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 6, 4, "Y")
        m.tube([(0, y(a), r * V) for a, r in ((1402, 14), (1403, 37), (1408, 41), (1547, 41), (1552, 37))], 1.6 * V, M.chrome, sides=5)
        m.xf = Matrix()
    hoop = lambda a, r: turned([(a - 2, r - 1.5), (a, r + 2), (a + 2, r - 1.5), (a - 2, r - 1.5)], M.chrome, 10, flow=1)
    hoop(1110, 33)
    for a in (1453, 1500, 1548):
        hoop(a, 41)
    growth(m, M, y(1478), 68 * U, 34 * V, sides=12, drop=0.06)
    pair("medium-disruptor-beam", (M, m.object()), gap, drop, -0.34, y(1035))


def long_tube(M, y, R):
    """The Heavy beam's tube, plate V31: two sleeves with an open bay between
    them and eight sprung rods. Four must share one budget, so rods have three
    sides, hoops six corners, and coils, rims and holes live in the maps."""
    m = Mesh("tube")
    turned = lambda stations, mat=M.black, sides=12, **k: m.lathe([(y(a), r * R) for a, r in stations], mat, sides=sides, **k)
    turned([(80, 0), (80, 24), (35, 25), (35, 33), (100, 33), (104, 44), (318, 44), (322, 32), (590, 32)], M.brake, 10, caps=False, flow=1)
    turned([(585, 97), (741, 97)], M.front)
    turned([(968, 97), (1130, 97)], M.rear)
    turned([(1170, 95), (1310, 95)])
    turned([(1305, 28), (1350, 26)], sides=6)
    # The growths in the open bay, and the rods that cross it.
    turned([(735, 62), (795, 80), (850, 62), (905, 80), (975, 62)], M.shag, sides=6, caps=False)
    turned([(1125, 78), (1175, 78)], M.shag, sides=6, caps=False)
    for i in range(8):
        m.xf = Matrix.Rotation(i * TAU / 8, 4, "Y")
        m.tube([(0, y(a), r * R) for a, r in ((205, 40), (212, 90), (590, 90))], 4.5 * R, M.chrome, sides=3, caps=False)
        m.tube([(0, y(a), 90 * R) for a in (738, 970)], 4.5 * R, M.chrome, sides=3, caps=False)
        m.lathe([(y(288), 5 * R), (y(430), 19 * R), (y(584), 8 * R)], M.spring, at=(0, 0, 90 * R), sides=5)
        m.xf = Matrix()
    hoop = lambda a, r, sides: turned([(a - 6, r - 4), (a, r + 6), (a + 6, r - 4), (a - 6, r - 4)], M.chrome, sides=sides, caps=False, flow=1)
    hoop(283, 90, 8)
    for i in range(6):
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 6, 4, "Y")
        m.tube([(0, y(a), r * R) for a, r in ((1336, 22), (1342, 88), (1646, 88))], 4.5 * R, M.chrome, sides=4)
        m.xf = Matrix()
    for a in (1445, 1540, 1642):
        hoop(a, 90, 6)
    growth(m, M, y(1490), 146 * A4, 78 * R, rings=6, sides=8, drop=0.05, light=0, strands=30)
    # The light inside the growth, as in the smaller beams but plainer.
    turned([(1385, 0), (1440, 72), (1540, 72), (1595, 0)], M.toxic, sides=5, caps=False, flow=1)
    return m.object()


def heavy():
    """Four tubes side by side, 4 x 4 cells; the icon gives their spacing."""
    p, pitch, drop = "heavy-disruptor-beam", 1.37, DROP
    R, A = 0.0047, A4
    y = lambda px: -(5.84 / 2 - (px - 35) * A)
    M = surfaces(p, pitch / 2, {n: (y(f), 25.5 * A, 3) for n, f in (("front", 598), ("rear", 982))}, (y(124), 62 * A))

    def coils(n, c, r):
        t = n.math("FRACT", n.math("DIVIDE", n.math("SUBTRACT", n.new("SeparateXYZ", {0: n.pos}).outputs[1], y(288)), 13 * A))
        k = n.math("GREATER_THAN", t, 0.55)
        return n.mix(k, c, rgb(0x202020)), r, (n.math("SUBTRACT", 1.0, k), 0.02)
    material(f"{p}.spring.trim", 0xA8ABB0, 0.35, 0.9, custom=coils, bevel=0)
    M.spring = f"{p}.spring.trim"
    first = long_tube(M, y, R)
    first.name = "tube_1"
    first.matrix_world = Matrix.Translation((pitch / 2, 0, drop))
    for k, x in ((2, -0.5), (3, 1.5), (4, -1.5)):
        place(first, f"tube_{k}", (x * pitch, 0, drop))
    # Two silver couplers span each gap between the open bays (icon 7).
    m = Mesh("frame")
    for a, b in ((605, 721), (991, 1107)):
        m.box((-1.5 * pitch, y(a), drop - 0.12), (1.5 * pitch, y(b), drop + 0.12), M.graphite, 0)
        m.box((-0.18, y(a + 6), drop + 0.05), (0.18, y(b - 6), 0.0), M.black, 0.05)
    for x in (-1, 0, 1):
        for a in (795, 910):
            m.ball((x * pitch, y(a), drop), (0.38, 0.20, 0.20), M.steel, sides=12, rings=6)
    frame = m.object()
    # All tubes share one map, so the bars must not darken the outer flanks.
    frame.location.z = -50
    bake([first, frame], 512, occlusion=0.6)
    frame.location.z = 0
    socket("mount", (0, 0, 0), None, aim=(0, -1, 0))
    socket("muzzle", (0, y(35), drop), None, aim=(0, -1, 0))


MODELS = {name: (make, family[name][1]) for name, make in (
    ("light-disruptor-beam", light),
    ("medium-disruptor-beam", medium),
    ("heavy-disruptor-beam", heavy),
)}
