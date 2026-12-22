"""Debugger Cannon. Proportions follow the UFOpaedia W32 blueprint."""

from handheld_parts import *

ID = "debugger-cannon"
P = Plan(29.0, (593, 157))


def build():
    BLACK, STEEL, SIGHT, RUBBER = paint(ID, "black", "steel", "sight", "rubber")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(100)
    mid = (0, 0, axis)

    # Split and slotted muzzle shroud over dark cooling rings.
    ring = [(y(px), r(q)) for px, q in [(377, 15), (376, 20), (373.5, 21), (358, 21), (354, 16.5), (338, 15.4), (337, 14.6), (337.5, 12.8), (354, 13.4), (359, 18), (373, 18)]]
    holes = [((s * r(16), y(345), axis), (r(4.6), r(13), r(8)), 90) for s in (-1, 1)]
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        holes.append(((r(19.5) * sin(a), y(366), axis + r(19.5) * cos(a)), (r(3.1), r(6), r(4)), math.degrees(a)))
    carve(m, ring, holes, STEEL, at=mid, sides=32)
    turned(m, [(y(382), 0), (y(382), r(7)), (y(362), r(7.4)), (y(361), r(8.4)), (y(361), r(11)), (y(362), r(12)), (y(375), r(12.4)), (y(375), r(16)), (y(377), r(17)), (y(380), r(17)), (y(382), r(15)), (y(384), r(15)), (y(386), r(17.6)), (y(389), r(17.6)), (y(391), r(15.4)), (y(410), r(15.4)), (y(410), 0)],
           BLACK, at=mid, sides=24)

    # Main tube. Its open front slants, so the lower lip reaches further.
    body = z(101)

    def oval(px, q, slant=0.0):
        return [(r(q) * cos(a), y(px + slant * sin(a)), body + r(q) * sin(a)) for a in [i * TAU / 28 for i in range(28)]]

    loft(m, [oval(408, 15.6), oval(400, 17.6, 4), oval(387.5, 18.6, 6.5), oval(386, 20, 6.5), oval(386.5, 21.6, 6.5), oval(388, 22.2, 6.5), oval(410, 22.2), oval(524, 22.2), oval(532, 21.2), oval(538, 18.6), oval(541, 15)], BLACK)
    # Smaller breech behind it.
    turned(m, [(y(530), r(16)), (y(538), r(18.4)), (y(541), r(18.4)), (y(542), r(17.6)), (y(590), r(17.6)), (y(595), r(16)), (y(597.5), r(12)), (y(598), 0)], BLACK, at=(0, 0, z(104)), sides=24)
    # Grey triangular sight on a low rail.
    m.box((-r(3.4), y(393), z(81)), (r(3.4), y(424), z(77.5)), BLACK, 0.02)
    m.prism(P.outline([(394, 79), (404.5, 66.5), (420, 79)]), -r(1.8), r(1.8), SIGHT, bevel=0.012)

    # Steel clamp around the tube; its lower half runs into the frame.
    def clamp(px, lean, q):
        return [(r(q) * cos(a), y(px - lean * sin(a)), body + r(q + 1.6) * sin(a)) for a in [i * TAU / 28 for i in range(28)]]

    loft(m, [clamp(450, 3.5, 21), clamp(449, 3.5, 23), clamp(451, 3.5, 24.6), clamp(481, -3.5, 24.6), clamp(483, -3.5, 23), clamp(482, -3.5, 21)], STEEL)
    rows = []
    for px, top, low, w in [(452, 112, 125, 15), (470, 112, 134, 14.5), (484, 112, 144, 13), (497, 112, 146.5, 11), (508, 114, 141, 8.5), (518, 118, 142, 7), (530, 120, 151, 6.5)]:
        t, b = z(top), z(low)
        rows.append([(r(w) * u, y(px), lerp(b, t, v)) for u, v in ((-0.6, 0), (0.6, 0), (1, 0.28), (1.15, 1), (-1.15, 1), (-1, 0.28))])
    loft(m, rows, STEEL, smooth=False)
    # Domed black pivots on both sides.
    for s in (-1, 1):
        turned(m, [(s * r(9), r(11)), (s * r(14), r(11)), (s * r(17), r(9.4)), (s * r(18.6), r(6)), (s * r(18.6), r(4.4)), (s * r(23), r(4.4)), (s * r(24), r(3.6)), (s * r(24), 0)], BLACK, at=(0, y(492.5), z(135.5)), sides=18, axis="x")

    # Guard with a rounded window, trigger and grip.
    m.prism(P.outline([(524, 119), (524, 127), (532, 129), (572, 129), (590, 131), (594, 119)]), -r(6.5), r(6.5), STEEL, bevel=0.04)
    strip(m, [P.at(*p) for p in ((526, 124), (526, 143), (530, 149), (537, 151), (566, 149), (578, 144), (584, 137))], r(13), r(5), STEEL)
    m.prism(P.outline([(556, 128), (552, 134), (552, 141), (556, 145), (559, 139), (565, 128)]), -r(3), r(3), BLACK, bevel=0.02)
    studded_grip(m, P, (571, 126), 1.0, RUBBER)

    finish(m, P.at(438, 114), P.at(337, 100), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_DEBUGGER_CANNON"],
                       "inferred": ["lower end of the grip, which the blueprint cuts off", "inside of the muzzle"]})}
