"""Wrecked kitchen appliances of the slums: a fridge (28F191, 28F192) and a
cooker (28F193, 28F194), each in two states."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]


def enamel(M, name, color, amount=0.35):
    M.own(name, "paint", color, 0.3, 0.05, custom=chipped(0x6A4028, amount), bevel=0.25)


def fridge(torn):
    """Both doors hang ajar and the lower one is slashed, or only torn halves
    of them are left."""
    def draw(p, M, name):
        W, D = 7.4, 9.4
        enamel(M, "shell", 0xD8C6B6)
        enamel(M, "top", 0xB0957C, 0.5)
        M.hollow("inside", 0x20241A)
        M.own("dirt", "dark", 0x4A3C2C, 0.9, 0.0, bevel=0)
        M.steel("rack", 0xBAA28A, 0.5, 0.4)
        M.steel("grip", 0xA2AEAE, 0.3)
        M.own("badge", "trim", 0xBA6128, 0.3, 0.6, bevel=0)
        p.casing((-W, 0, 0.5), (W, D, 15.7), M.shell, M.inside, [(-W + 0.8, 11.4, W - 0.8, 15, 8), (-W + 0.8, 1.6, W - 0.8, 10.6, 8)], "t")
        p.board((-W, 0, 15.7), (W, D + 0.1, 16.3), M.top, "b")
        p.board((-W + 0.5, 0.5, 0), (W - 0.5, D - 0.6, 0.5), M.dirt, "bt")
        for z in (4.4, 7.4):
            p.board((-W + 0.8, 1.5, z), (W - 0.8, D - 0.8, z + 0.25), M.rack, "lrk")
        leaf = lambda points: p.slice(points, -0.1, 0.6, M.shell)
        grip = lambda x, z, Z: p.board((x, 0.6, z), (x + 0.5, 1.2, Z), M.grip, "k")
        hinge = -W + 0.1, D + 0.2
        if torn:
            p.at(*hinge, 86, lambda: leaf([(0, 11.3), (0, 16), (4.6, 15.2), (7.4, 13.2), (7, 9.8), (5.4, 10.6)]))

            def lower():
                leaf([(0, 1.6), (0, 9.4), (1.4, 10.7), (4.8, 9.6), (8.6, 7.4), (8.6, 0.6)])
                grip(1.2, 5.4, 8.6)
            p.at(*hinge, 9, lower)
            return

        def doors():
            leaf([(0, 11.3), (14.2, 11.3), (14.2, 16), (0, 16)])
            grip(1.6, 12.2, 15)
            p.board((8.6, 0.6, 13.2), (11.6, 0.75, 13.8), M.badge, "k")
            # One sheet, slashed into three strips from below.
            leaf([(0, 10.7), (0, 2.6), (2.8, 3.4), (3.6, 8.6), (5, 8.6), (4.8, 4.2), (6.2, 3.2), (9.2, 3.8), (8.8, 8.4), (10.4, 8.4), (11.2, 4.4), (14.2, 3.6), (14.2, 10.7)])
            grip(1.2, 6, 9.8)
        p.at(*hinge, 44, doors)
    return draw


def cooker(ajar):
    """Four burnt hotplates. The oven door hangs open, or has lost a corner."""
    def draw(p, M, name):
        W, D = 7.2, 13.8
        enamel(M, "shell", 0xD8C6B6)
        enamel(M, "rim", 0x7E6444, 0.4)
        M.own("hob", "red.paint", 0xBE8A82, 0.4, 0.0, custom=chipped(0x54382C, 0.35), bevel=0)
        M.own("plate", "dark", 0x4E3422, 0.85, 0.2, vary=(0x2E2018, 0.8, 0.7), bevel=0.08)
        M.hollow("inside", 0x1C1C1C)
        M.own("dirt", "dark", 0x4A3C2C, 0.9, 0.0, bevel=0)
        M.steel("strip", 0xA2AEAE, 0.4, 0.7)
        M.own("knob", "grip", 0x2C2C28, 0.5, 0.0, bevel=0)
        p.casing((-W, 0, 0.5), (W, D, 8.2), M.shell, M.inside, [(-W + 1, 1.3, W - 1, 6, 11)], "t")
        p.board((-W + 0.5, 0.5, 0), (W - 0.5, D - 0.6, 0.5), M.dirt, "bt")
        # A raised rim holds the hob.
        outer, inner = (-W - 0.2, 0, W + 0.2, D + 0.4), (-W + 0.8, 1, W - 0.8, D - 0.6)
        p.board((outer[0], outer[1], 8.2), (outer[2], outer[3], 9), M.rim, "t")
        corner = lambda r, z: [(r[0], r[1], z), (r[2], r[1], z), (r[2], r[3], z), (r[0], r[3], z)]
        o, i, low = corner(outer, 9), corner(inner, 9), corner(inner, 8.64)
        for k in range(4):
            j = (k + 1) % 4
            p.face([o[k], o[j], i[j], i[k]], (0, 7, 0), M.rim)
            p.face([i[k], i[j], low[j], low[k]], tuple(2 * (a + b) / 2 - c for a, b, c in zip(i[k], i[j], (0, 7, 8.8))), M.rim)
        p.face(low, (0, 7, 0), M.hob)
        for x in (-3.1, 3.1):
            for y in (4, 10):
                p.loft([[(x + r * cos(a), y + r * sin(a), z) for a in (t * TAU / 12 for t in range(12))] for z, r in ((8.64, 2.3), (8.95, 2.1))], M.plate, (False, True))
        p.board((-W + 0.3, D, 6.5), (W - 0.3, D + 0.25, 7.9), M.strip, "k")
        for x in (-4.8, -1.6, 4.8 if ajar else 1.6):
            p.knob(x, D + 0.25, 7.2, 0.7, M.knob)

        def door():
            shape = [(-W + 0.4, 0), (W - 0.4, 0), (W - 0.4, 5.1), (-W + 0.4, 5.1)] if ajar else \
                [(-W + 0.4, 0), (2.2, 0), (3.6, 1.8), (3, 2.6), (W - 0.4, 4), (W - 0.4, 5.1), (-W + 0.4, 5.1)]
            p.slice(shape, 0, 0.6, M.shell)
            p.board((-3.6, 0.6, 4.1), (3.6, 1.2, 4.5), M.knob, "k")
        # The open door drops forward about its lower edge.
        a = math.radians(38 if ajar else 0)
        p.within(lambda q: (q[0], D + 0.05 + q[1] * cos(a) + q[2] * STEP * sin(a), 1.2 + q[2] * cos(a) - q[1] * sin(a) / STEP), door)
    return draw


MODELS = models({
    "smashed-fridge": prop(fridge(False), ["28F191"], ["back"]),
    "smashed-fridge-torn": prop(fridge(True), ["28F192"], ["back"]),
    "smashed-cooker": prop(cooker(True), ["28F193"], ["back"]),
    "smashed-cooker-torn": prop(cooker(False), ["28F194"], ["back"]),
})
