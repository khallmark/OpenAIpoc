"""Megapol Plasma Gun. Proportions follow the UFOpaedia W16 blueprint."""

from handheld_parts import *

ID = "megapol-plasma-gun"
P = Plan(35.4, (574.6, 165.8))


def build():
    BLACK, STEEL, YELLOW, SHELLS, RUBBER = paint(ID, "black", "steel", "yellow", "shells", "rubber")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(127)
    mid = (0, 0, axis)

    # Thick barrel that opens into a cone, a wide flange and a round drum.
    turned(m, [(y(380), 0), (y(380), r(5.2)), (y(353), r(5.4)), (y(352), r(6.0)), (y(352), r(9.8)), (y(353), r(10.6)), (y(412), r(10.8)), (y(413), r(11.8)), (y(418), r(11.8)), (y(419), r(11.0)),
               (y(427), r(11.6)), (y(438), r(15.5)), (y(456), r(20.5)), (y(456), r(29.0)), (y(457.5), r(30.2)), (y(459), r(29.8)), (y(471), r(22)), (y(473), r(22.8)), (y(476), r(23.4)), (y(488), r(23.4)), (y(492), r(22)), (y(494), r(18)), (y(494), 0)],
           BLACK, at=mid, sides=28)
    # Six bright lugs lie on the cone, joined by a thin ring.
    turned(m, [(y(443), r(16.6)), (y(443.5), r(18.4)), (y(445.5), r(18.9)), (y(446), r(17.2))], STEEL, at=mid, sides=28, ends=(False, False))
    for k in range(6):
        m.xf = Matrix.Translation(mid) @ Matrix.Rotation(k * TAU / 6 + TAU / 12, 4, "Y")
        m.prism([(y(428), r(12)), (y(428), r(17)), (y(431), r(19)), (y(446), r(24)), (y(449), r(22.5)), (y(449), r(17))], -r(3.6), r(3.6), STEEL, bevel=0.035)
        m.xf = Matrix()

    # Receiver: a flat-sided block that runs to a point at the rear.
    rows = []
    for px, top, low, w in [(492, 109, 141, 11.5), (540, 108, 141, 11.5), (556, 110, 139, 10.5), (566, 115, 131, 7.5), (573, 119, 125, 4)]:
        t, b = z(top), z(low)
        rows.append([(r(w) * u, y(px), lerp(b, t, v)) for u, v in ((-0.6, 0), (0.6, 0), (1, 0.2), (1, 0.8), (0.6, 1), (-0.6, 1), (-1, 0.8), (-1, 0.2))])
    loft(m, rows, BLACK, smooth=False)
    # Three stepped knobs on the left side.
    for px, py in ((513, 120), (532, 120), (550, 118)):
        turned(m, [(r(10), r(6.4)), (r(13.5), r(6.4)), (r(14.3), r(5.6)), (r(14.3), r(3.4), STEEL), (r(16), r(3.0), STEEL), (r(16.4), 0, STEEL)], BLACK, at=(0, y(px), z(py)), sides=14, axis="x")

    # Curved yellow magazine; the cartridges show along its open front.
    keys = [(i / 5, *s) for i, s in enumerate([(508, 108, 547, 107, 9.5), (506, 96, 545, 94, 9.5), (502, 82, 539, 78, 9.2), (494, 69, 528, 61, 8.8), (484, 58, 512, 47, 8.0), (477, 52, 501, 40, 7.0)])]
    rows = []
    for k in range(16):
        fx, fy, bx, by, w = curve(keys, k / 15)
        f, b = Vector(P.at(fx, fy)), Vector(P.at(bx, by))
        rows.append([f.lerp(b, v) + Vector((r(w) * u, 0, 0)) for u, v in ((-0.62, 0.16), (-0.70, 0), (-1, 0.05), (-1, 0.72), (-0.6, 1), (0.6, 1), (1, 0.72), (1, 0.05), (0.70, 0), (0.62, 0.16))])
    loft(m, rows, lambda k, i: BLACK if i == 9 else YELLOW, smooth=False)
    for k in range(8):
        fx, fy, bx, by, w = curve(keys, 0.12 + k * 0.108)
        f, b = Vector(P.at(fx, fy)), Vector(P.at(bx, by))
        m.tube([f.lerp(b, 0.24), f.lerp(b, 0.06), f.lerp(b, -0.05)], lambda t: r(3.4) * (1 if t < 0.6 else 0.35), SHELLS, sides=8)
    m.prism(P.outline([(501, 103), (501, 112), (556, 112), (556, 103), (550, 99), (506, 99)]), -r(11), r(11), BLACK, bevel=0.04)

    # Guard, trigger and grip.
    m.prism(P.outline([(498, 133), (498, 142), (556, 145), (566, 140), (566, 130)]), -r(7.5), r(7.5), BLACK, bevel=0.04)
    strip(m, [P.at(*p) for p in ((501, 137), (502, 151), (508, 158), (517, 160.5), (556, 150))], r(11), r(3.4), STEEL)
    m.prism(P.outline([(528, 140), (523, 146), (522, 152), (525, 156), (529, 150), (536, 141)]), -r(2.6), r(2.6), STEEL, bevel=0.015)
    studded_grip(m, P, (557, 141), 0.8, RUBBER)

    finish(m, P.at(482, 140), P.at(352, 127), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MEGAPOL_PLASMA_GUN"],
                       "inferred": ["top of the magazine, which the plate's header covers", "right side of the receiver"]})}
