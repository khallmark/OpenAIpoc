"""Megapol Tracker Gun. Proportions follow the UFOpaedia W29 blueprint."""

from handheld_parts import *

ID = "megapol-tracker-gun"
P = Plan(37.4, (563.5, 138.2))


def build():
    BLACK, STEEL, SIGHT, RUBBER = paint(ID, "black", "steel", "sight", "rubber")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(95.5)
    mid = (0, 0, axis)

    # Dark barrel with a bright sleeve that carries the tall front sight.
    turned(m, [(y(362), 0), (y(362), r(5.8)), (y(338), r(6.0)), (y(337), r(6.6)), (y(337), r(7.8)), (y(338), r(8.6)), (y(520), r(8.6)), (y(520), 0)], BLACK, at=mid, sides=22)
    turned(m, [(y(361), r(8.4)), (y(361), r(9.6)), (y(362.5), r(10.2)), (y(393), r(10.2)), (y(394.5), r(9.6)), (y(394.5), r(8.4))], STEEL, at=mid, sides=26)
    m.prism(P.outline([(368, 87), (371.5, 65.5), (376, 62.5), (384, 65), (387, 87)]), -r(2.6), r(2.6), SIGHT, bevel=0.02)

    # Jacket: an open half pipe below, six slanted hoops above.
    rows = []
    for px in (412, 414, 500, 506):
        q = 12.4 if 412 < px < 506 else 11.4
        arc = [math.radians(a) for a in range(-190, 11, 20)]
        rows.append([(r(q) * cos(a), y(px), axis + r(q) * sin(a)) for a in arc] + [(r(q - 2.6) * cos(a), y(px), axis + r(q - 2.6) * sin(a)) for a in reversed(arc)])
    loft(m, rows, STEEL)
    for k in range(6):
        base = 420 + 13.4 * k
        path = [P.at(base + 13 * max(0, sin(a)), 95.5 - 24.5 * sin(a) ** 0.8 if sin(a) > 0 else 96.5, 11.2 * cos(a)) for a in [i * pi / 12 for i in range(13)]]
        m.tube(path, r(2.3), STEEL, sides=6)
    # Rail that ties the hoops together at the top of the receiver.
    m.prism(P.outline([(488, 88), (498, 74), (520, 74), (528, 88)]), -r(5), r(5), STEEL, bevel=0.05)

    # Receiver with a flat housing below and a dark cap behind.
    turned(m, [(y(500), r(9)), (y(503), r(12.2)), (y(508), r(12.6)), (y(516), r(11.4)), (y(524), r(10.4)), (y(586), r(10.4)), (y(588), r(9.4)), (y(588), 0)], STEEL, at=mid, sides=24)
    turned(m, [(y(586), r(9.6)), (y(589), r(10)), (y(597), r(9.8)), (y(600), r(8.4)), (y(601), r(5)), (y(601), 0)], BLACK, at=mid, sides=22)
    m.prism(P.outline([(494, 102), (500, 112), (514, 114), (578, 114), (584, 111), (584, 100)]), -r(8), r(8), STEEL, bevel=0.06)
    for s in (-1, 1):  # raised blister on each side above the guard
        m.tube([P.at(500, 104, s * 9.5), P.at(506, 104, s * 11.2), P.at(520, 103, s * 11.4), P.at(536, 101, s * 10), P.at(544, 100, s * 8.6)], lambda t: r(3.6) * (0.35 + 0.9 * sin(pi * min(1, t * 1.05 + 0.02))), STEEL, sides=8)

    # Dark cylinder above the rear, on a bright neck.
    top = (0, 0, z(77.5))
    turned(m, [(y(494), 0), (y(494), r(4.2)), (y(502), r(5.8)), (y(507), r(4.2)), (y(512), r(4.2)), (y(518), r(6.6)), (y(520), r(6.6))], STEEL, at=top, sides=16)
    turned(m, [(y(515), r(5.6)), (y(517), r(7.4)), (y(522), r(8.8)), (y(530), r(9.2)), (y(610), r(8.6)), (y(617), r(7.2)), (y(621), r(4.2)), (y(622), 0)], RUBBER, at=top, sides=22)
    m.box((-r(3.4), y(548), z(90)), (r(3.4), y(566), z(82)), BLACK, 0.03)

    # Guard, trigger and grip.
    strip(m, [P.at(*p) for p in ((500, 109), (502.5, 129), (507, 134.5), (513, 136.5), (548, 127))], r(12), r(3.6), STEEL)
    m.prism(P.outline([(526, 113), (522, 119), (522, 125), (525, 129), (528, 123), (534, 113)]), -r(2.6), r(2.6), BLACK, bevel=0.015)
    studded_grip(m, P, (547, 115), 0.75, RUBBER)

    finish(m, P.at(446, 104), P.at(337, 95.5), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_TRACKER_GUN"],
                       "inferred": ["rear end of the upper cylinder, which the blueprint cuts off", "right side of the receiver"]})}
