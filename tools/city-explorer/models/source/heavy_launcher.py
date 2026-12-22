"""Marsec Heavy Launcher. Proportions follow the UFOpaedia W18 blueprint."""

from handheld_parts import *

ID = "marsec-heavy-launcher"
P = Plan(21.8, (488, 155))


def build():
    DARK, TRIM, BODY, IVORY, GRIP, WARHEAD = paint(ID, "black", "steel", "blued", "ribbed", "knurl", "red")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(112)
    mid = (0, 0, axis)

    # Shroud: a wide pierced ring that steps down to a split front.
    ring = [(y(px), r(q)) for px, q in [(413, 21), (409, 24.5), (377, 24.5), (372, 18.5), (354, 17.5), (352.5, 16), (353.5, 14.5), (373, 15.5), (379, 21.5), (407, 21.5), (411, 18)]]
    holes = [((s * r(20), y(374), axis), (r(5.2), r(24), r(9)), 90) for s in (-1, 1)]
    for turn in (38, 142, 218, 322):
        a = math.radians(turn)
        holes.append(((r(23) * sin(a), y(390), axis + r(23) * cos(a)), (r(4.2), r(8), r(6)), turn))
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        holes.append(((r(23) * sin(a), y(404.5), axis + r(23) * cos(a)), (r(4.5), r(2.2), r(5)), math.degrees(a)))
    for turn in (0, 180):
        a = math.radians(turn)
        holes.append(((0, y(364), axis + r(17) * cos(a)), (r(3.2), r(6), r(5)), turn))
    carve(m, ring, holes, TRIM, at=mid, sides=32)
    # Dark throat and the red nose of the loaded missile.
    m.lathe([(y(414), r(19)), (y(406), r(19)), (y(404), r(15)), (y(404), r(15)), (y(404), r(12.5)), (y(404), r(12.5)), (y(413), r(12)), (y(413), 0.0)], DARK, at=mid, sides=24)
    m.lathe([(y(414), r(8.5)), (y(396), r(8.5)), (y(388), r(6.5)), (y(383), r(3.2)), (y(381.5), 0.0)], WARHEAD, at=mid, sides=16)

    # Neck: grooved rings between the shroud and the body.
    m.lathe([(y(450), r(17)), (y(438), r(17)), (y(436), r(15)), (y(433), r(15)), (y(431), r(17.5)), (y(425), r(17.5)), (y(423), r(15)), (y(420), r(15)), (y(418), r(18)), (y(413), r(18)), (y(411), r(20))], DARK, at=mid, sides=24)
    # Body: round above, a deeper belly below. It stays wide to the
    # rear and only gets flatter.
    rows = []
    for px, top, low, wide in [(436, 96, 129, 18), (440, 92.5, 134, 23), (447, 91, 139.5, 27), (460, 90.5, 142.5, 30), (478, 91, 142.5, 30.5), (494, 91.5, 139.5, 30), (507, 92, 133, 29.5), (520, 92.5, 127.5, 29), (534, 94, 126, 28), (546, 98, 125, 26.5), (553, 100, 124, 24)]:
        row = []
        for i in range(28):
            a = i * TAU / 28
            h = r(112 - top) if sin(a) > 0 else r(low - 112)
            row.append((r(wide) * cos(a), y(px), axis + h * sin(a)))
        rows.append(row)
    # A bare metal band behind the neck, as worn on the plate.
    loft(m, rows, lambda k, i: TRIM if k in (2, 3) else BODY)

    # Curved cover over the body, flaring to the rear.
    flare = []
    for px, q in [(418, 24), (430, 31), (442, 37), (463, 43)]:
        flare.append((y(px), r(q)))
    flare += [(h, q - r(2.2)) for h, q in reversed(flare)]
    holes = []
    for turn in (-52, -18, 18, 52):
        a = math.radians(turn)
        for px, q, w, l in ((452, 40, 3.2, 5.5), (433, 32, 2.4, 4)):
            holes.append(((r(q) * sin(a), y(px), axis + r(q) * cos(a)), (r(w), r(l), r(9)), turn))
    carve(m, flare, holes, TRIM, at=mid, sides=24, arc=76)
    # One dark tube runs back from under the cover, on two clamps.
    m.tube([P.at(px, 81.5) for px in (446, 562)], r(5.6), DARK, sides=14)
    for px in (500, 546):
        m.box((-r(2.4), y(px - 2.5), z(97)), (r(2.4), y(px + 2.5), z(84)), TRIM, 0.03)
        m.lathe([(y(px + 3), r(6.7)), (y(px - 3), r(6.7))], TRIM, at=(0, 0, z(81.5)), sides=14)
    m.box((-r(3), y(440), z(75)), (r(3), y(449), z(68.5)), TRIM, 0.04)

    # Tail: struts and eight radial lugs around a ribbed bell.
    m.lathe([(y(582), r(12)), (y(545), r(13))], TRIM, at=mid, sides=20)
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        m.xf = Matrix.Translation(mid) @ Matrix.Rotation(a, 4, "Y")
        m.prism([(y(546), r(11)), (y(546), r(19)), (y(550), r(20.5)), (y(572), r(20.5)), (y(576), r(11))], -r(1.6), r(1.6), TRIM, bevel=0.02)
        m.lathe([(r(10), r(5)), (r(25), r(5)), (r(25), r(5)), (r(25), r(4)), (r(25), r(4)), (r(29.5), r(3.8))], TRIM, axis="z", at=(0, y(577), 0), sides=10)
        m.xf = Matrix()
    bell = [(566, 12), (580, 13), (584, 15.5)]
    for k in range(5):
        px = 585 + 4 * k
        q = 16 + 5.6 * (1 - (1 - (k + 0.5) / 5) ** 2)
        bell += [(px, q - 0.7), (px + 1, q + 0.6), (px + 3, q + 0.6)]
    bell += [(606, 22), (608, 21), (607, 19), (598, 17.5), (588, 12), (586, 0)]
    m.lathe([(y(px), r(q)) for px, q in bell], IVORY, at=mid, sides=24, caps=False, flow=1)

    # Grips, trigger and guard under a flat housing.
    m.prism(P.outline([(436, 137), (438, 143), (452, 146), (490, 146), (499, 140), (499, 134), (440, 131)]), -r(5.5), r(5.5), DARK, bevel=0.05)
    ribbed_grip(m, P, [(476, 143, 493, 141, 6), (478, 150, 493, 148, 6.5), (480, 157, 497, 154, 7), (480, 163, 498, 160, 7.5), (478, 168, 498, 164, 8)], IVORY, DARK, ribs=9)
    trigger(m, [P.at(*p) for p in ((451, 144), (458, 147), (466, 150.5), (476, 151), (483, 148))], [P.at(*p) for p in ((470, 143), (469, 146.5), (472, 149.5))], TRIM, TRIM)
    fore_handle(m, P.at(444, 141), P.at(439.5, 160), 0.27, GRIP, TRIM)

    finish(m, P.at(441.5, 151.5), P.at(352, 112))


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MARSEC_HEAVY_LAUNCHER"],
                       "inferred": ["number of lugs around the tail", "inside of the rear bell", "clamps of the upper tube"]})}
