"""Megapol Lawpistol. Proportions follow the UFOpaedia W06 blueprint."""

from handheld_parts import *

ID = "megapol-lawpistol"
P = Plan(39.0, (571, 134))


def build():
    BLACK, SAND, STEEL, SIGHT, SHELLS, GRIP = paint(ID, "black", "sand", "steel", "sight", "shells", "ribbed")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r

    def octagon(px, top, low, wide, cut=0.55):
        """Side heights and half width at one station, corners cut off."""
        t, b, w = z(top), z(low), r(wide)
        c = (t - b) * 0.24
        return [(-w, y(px), b + c), (-w * cut, y(px), b), (w * cut, y(px), b), (w, y(px), b + c), (w, y(px), t - c), (w * cut, y(px), t), (-w * cut, y(px), t), (-w, y(px), t - c)]

    # Sand-coloured shroud around a black core that shows above and below.
    front = [octagon(px, top, low, wide) for px, top, low, wide in [(357, 50, 133, 17.5), (359, 48, 134.5, 18.5), (452, 46, 134.5, 20), (470, 47, 126, 20.2)]]
    loft(m, front, lambda k, i: BLACK if i in (1, 5) else SAND, smooth=False)
    # Receiver behind it, tapering to a rounded tail.
    rear = [octagon(px, top, low, wide) for px, top, low, wide in [(466, 46, 118, 19.2), (510, 46, 116, 19), (545, 50, 102, 16), (575, 56, 98, 13), (594, 63, 91, 10), (600, 69, 86, 7)]]
    loft(m, rear, BLACK, smooth=False)
    # Slanted cooling ribs on both flanks.
    for s in (-1, 1):
        for k in range(6):
            px = 474 + 9 * k
            m.tube([P.at(px + 10, 60 + k, s * (18.6 - 0.35 * k)), P.at(px + 3, 82, s * (19.6 - 0.35 * k)), P.at(px - 2, 100 - k, s * (18.8 - 0.35 * k))], r(2.0), BLACK, sides=6)

    # Two barrels in a black muzzle plate.
    m.prism(P.outline([(352.5, 53), (352.5, 126), (358, 131), (358, 50)]), -r(15.5), r(15.5), BLACK, bevel=0.03)
    for py, px in ((67, 346), (104, 348)):
        turned(m, [(y(356), r(15.5)), (y(px + 3), r(15.5)), (y(px), r(14.5)), (y(px), r(10.5)), (y(px + 1), r(9.5)), (y(px + 22), r(9.5)), (y(px + 22), 0)], BLACK, at=(0, 0, z(py)), sides=20)
        turned(m, [(y(px + 0.2), r(12.6)), (y(px - 1), r(12.2)), (y(px - 1), r(11.2)), (y(px + 0.2), r(10.8))], STEEL, at=(0, 0, z(py)), sides=20, ends=(False, False))
    # Front and rear sights are plain grey plates.
    m.prism(P.outline([(366, 47), (370, 36), (384, 33), (392, 36), (396, 46)]), -r(2.2), r(2.2), SIGHT, bevel=0.02)
    m.prism(P.outline([(578, 58), (583, 44), (596, 41), (606, 47), (607, 60), (598, 68)]), -r(6), r(6), SIGHT, bevel=0.03)

    # Magazine: a slanted black box with a window onto the cartridges.
    top, low = Vector((0, y(484), z(98))), Vector((0, y(432), z(192)))
    d = (low - top).normalized()
    f = Vector((0, d.z, -d.y))  # towards the muzzle
    f = f if f.y < 0 else -f
    rows = []
    for t, k in ((0, 1.0), (0.93, 1.0), (0.985, 0.96), (1.0, 0.86)):
        c = top.lerp(low, t)
        rows.append([c + Vector((r(12.5) * k * u, 0, 0)) + f * r(23) * k * w for u, w in ((-1, -0.88), (-0.8, -1), (0.8, -1), (1, -0.88), (1, 0.62), (0.55, 1), (-0.55, 1), (-1, 0.62))])
    loft(m, rows, BLACK, smooth=False)
    for s in (-1, 1):
        x = Vector((s * r(12.5), 0, 0))
        a, b = top.lerp(low, 0.17) - f * r(4), top.lerp(low, 0.88) - f * r(4)
        edge = [a - f * r(9), a + f * r(9), b + f * r(9), b - f * r(9)]
        for i in range(4):
            m.tube([edge[i] + x, edge[(i + 1) % 4] + x], r(1.3), BLACK, sides=5)
        n = 9
        for k in range(n):
            c = a.lerp(b, (k + 0.5) / n) + x * 0.985
            tilt = d * r(2.2)
            m.tube([c - f * r(8.6) - tilt, c - f * r(7.8) - tilt * 0.9, c + f * r(3) + tilt * 0.35, c + f * r(5.4) + tilt * 0.6, c + f * r(8.6) + tilt], lambda t: r(4.0) * (1.0 if t < 0.6 else 0.62), SHELLS, sides=8)

    # Bright trim runs from the tail, steps round the magazine and ends below the shroud.
    for s in (-1, 1):
        line = [(520, 106, 19.0), (497, 101, 19.6), (491, 97, 19.8), (486, 111, 19.8), (470, 111, 20.4), (461, 119, 20.6), (452, 130, 19.6), (438, 136, 16.5)]
        m.tube([P.at(a, b, s * c) for a, b, c in line], r(2.3), STEEL, sides=8)
        m.tube([P.at(a, b, s * c) for a, b, c in [(560, 53, 12), (572, 62, 13.4), (584, 76, 12.4), (592, 88, 8.5)]], r(2.2), STEEL, sides=8)

    # Trigger guard, trigger and grip.
    strip(m, [P.at(*p) for p in ((503, 116), (509, 121), (520, 122.5), (548, 119), (558, 116))], r(9), r(3), BLACK)
    m.prism(P.outline([(543, 98), (537, 104), (536, 111), (539, 117), (543, 112), (549, 99)]), -r(3), r(3), STEEL, bevel=0.015)
    m.prism(P.outline([(552, 92), (579, 88), (577, 103), (580, 112), (557, 119), (553, 108)]), -r(9), r(9), BLACK, bevel=0.04)
    ribbed_grip(m, P, [(554, 106, 576, 100, 8.5), (556, 119, 579, 113, 9), (559, 130, 586, 125, 10), (558, 144, 594, 138, 11), (554, 154, 597, 148, 11.5), (550, 161, 592, 155, 11)], GRIP, BLACK, ribs=13)

    # A second hand steadies the magazine well.
    finish(m, P.at(484, 126), P.at(346, 85), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MEGAPOL_LAWPISTOL"],
                       "inferred": ["top of the shroud, which the plate's header covers", "tail from behind", "a left hand's place, since the pistol is fired with one hand"]})}
