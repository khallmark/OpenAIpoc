"""Disruptor Gun, a grown weapon worn over the hand. Lengths and heights follow
the side views on UFOpaedia plate W41 and the Equip icon."""

from handheld_parts import *

ID = "disruptor-gun"
P = Plan(113.0, (640, 0))  # heights are pixels from the axis


def rough(profile, amount, seed, sides=30):
    """Rings around the axis with a lumpy surface: [(px, radius, lump)]."""
    rows = []
    for px, q, lump in profile:
        row = []
        for i in range(sides):
            a = i * TAU / sides
            d = Vector((cos(a), 0, sin(a)))
            e = 1 + lump * amount * noise.noise(Vector((d.x * 2.2 + seed, P.y(px) * 3.0, d.z * 2.2)))
            row.append(d * P.r(q) * e + Vector((0, P.y(px), 0)))
        rows.append(row)
    return rows


def build():
    IVORY, MEAT, SCALES, BLACK = paint(ID, "ivory", "meat", "scales", "black")
    m = Mesh(ID)
    y, r = P.y, P.r

    # Antenna: a knob, a small disc and a hollow dish on a rod.
    turned(m, [(y(154), 0), (y(156), r(5)), (y(161), r(6.6)), (y(166), r(5)), (y(168), r(4)), (y(180), r(4.4)), (y(183), r(14)), (y(181), r(24)), (y(184), r(26)), (y(188), r(22)), (y(192), r(8)), (y(195), r(6)), (y(345), r(6)), (y(345), 0)], IVORY, sides=18)
    turned(m, [(y(222), 0), (y(221), r(12)), (y(214), r(30)), (y(200), r(41)), (y(197), r(43.5)), (y(199), r(46)), (y(210), r(43)), (y(222), r(33)), (y(231), r(18)), (y(234), r(9)), (y(234), 0)], IVORY, sides=26)

    # Two red sleeves, the first one inside the second, both open in front.
    loft(m, rough([(340, 30, 0), (290, 38, 0.4), (266, 46, 0.7), (262, 50, 1), (263, 54, 1), (268, 57, 1), (290, 58, 1), (315, 60, 1), (345, 66, 1), (375, 72, 0.4)], 0.16, 1.0), lambda k, i: BLACK if k == 0 else MEAT)
    loft(m, rough([(385, 66, 0.2), (360, 74, 0.6), (347, 82, 0.9), (345, 86, 1), (347, 90, 1), (354, 91, 1), (375, 91, 1), (400, 98, 1), (425, 108, 1), (445, 116, 1), (456, 120, 0.8), (462, 116, 0.2)], 0.13, 5.0), lambda k, i: BLACK if k == 0 else MEAT)

    # Scaled body. The rear is open for the hand.
    loft(m, rough([(462, 112, 0), (455, 119, 0), (453, 124, 0), (456, 128, 0.2), (480, 131, 0.5), (530, 135, 0.6), (590, 138, 0.6), (650, 139, 0.6), (695, 137, 0.5), (720, 131, 0.3), (732, 121, 0.1), (735, 110, 0), (731, 99, 0), (715, 92, 0), (640, 88, 0), (560, 82, 0), (552, 60, 0)], 0.05, 9.0),
         lambda k, i: BLACK if k > 12 else SCALES)
    m.tube([(0, y(640), -r(88)), (0, y(640), r(88))], 0.24, BLACK, sides=12)

    # Fin with two swept tips.
    outline = [(488, 122), (512, 142), (545, 170), (585, 200), (625, 222), (668, 235), (735, 239), (690, 226), (664, 208), (652, 192), (672, 183), (724, 178), (684, 168), (656, 152), (640, 134), (640, 118)]
    m.prism([(y(a), r(b)) for a, b in outline], -r(6), r(6), SCALES, bevel=0.035)
    m.tube([(0, y(a), r(b)) for a, b in outline[:7]], lambda t: r(8.5) * (1 - 0.72 * t), SCALES, sides=8)

    finish(m, P.at(440, 78), P.at(154, 0), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_DISRUPTOR_GUN"],
                       "inferred": ["open rear and the bar inside it: no original image shows a handle", "underside"]})}
