"""Megapol Auto Cannon. Proportions follow the UFOpaedia W12 blueprint. The
cranked front handle and the red ammunition box come from the Equip icon and
the held sprites, which show them more clearly than the plate."""

from handheld_parts import *

ID = "megapol-auto-cannon"
P = Plan(21.2, (566, 146.8))


def build():
    BLACK, STEEL, RUBBER, RED, KNURL = paint(ID, "black", "steel", "rubber", "red", "knurl")
    m = Mesh("rotor")
    y, z, r = P.y, P.z, P.r
    axis = z(92)
    mid = (0, 0, axis)

    # Eight barrels around a spindle, clamped by a heavy faceted collar.
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        at = (r(22) * cos(a), 0, axis + r(22) * sin(a))
        turned(m, [(y(392), 0, BLACK), (y(392), r(6.0), BLACK), (y(369), r(6.0)), (y(367), r(6.4)), (y(367), r(8.0)), (y(368), r(8.5)), (y(377), r(8.5)), (y(377), r(9.1)), (y(379), r(9.1)), (y(379), r(8.5)), (y(455), r(8.5))], STEEL, at=at, sides=14, ends=(False, True))
    rotor = m.object()
    rotor.data.transform(Matrix.Translation((0, 0, -axis)))
    rotor.location.z = axis
    m = Mesh(ID)
    turned(m, [(y(372), 0), (y(372), r(4)), (y(376), r(8)), (y(384), r(13.5)), (y(455), r(13.5))], STEEL, at=mid, sides=12)
    turned(m, [(y(383), r(26)), (y(383), r(31.5)), (y(384.5), r(33)), (y(404), r(34)), (y(407), r(32.5)), (y(407), r(27))], BLACK, at=mid, sides=14)
    m.box((-r(9), y(386), z(128)), (r(9), y(402), z(118)), BLACK, 0.05)

    # The rear mount: a scalloped steel cup, a black band and a bright cone.
    rows = []
    for px, grow in ((441, 0), (443, 1.5), (450, 1.5), (453, 0)):
        rows.append([(q * cos(a), y(px), axis + q * sin(a)) for a, q in ((i * TAU / 48, r(27.5 + grow + 3.6 * cos(8 * (i * TAU / 48 - TAU / 16)))) for i in range(48))])
    loft(m, rows, STEEL)
    turned(m, [(y(449), r(27)), (y(450), r(33)), (y(452), r(34.5)), (y(461), r(34.5)), (y(463), r(33)), (y(463), r(30.5)), (y(463), r(30.5), STEEL), (y(466), r(30.5), STEEL), (y(482), r(25.5), STEEL), (y(484), r(24), STEEL)], BLACK, at=mid, sides=28)
    # Receiver drum with a raised spine, then the rear flange and its cap.
    turned(m, [(y(480), r(24.5)), (y(566), r(24.5))], BLACK, at=mid, sides=20)
    for turn in (-150, -120, -60, 60, 120, 150):
        a = math.radians(turn)
        m.tube([(r(25) * sin(a), y(px), axis + r(25) * cos(a)) for px in (486, 490, 560, 564)], lambda t: r(2.2) if 0.1 < t < 0.9 else r(1.2), STEEL, sides=6)
    turned(m, [(y(563), r(28)), (y(564.5), r(30.5)), (y(570), r(30.5)), (y(571), r(27), STEEL), (y(573), r(27)), (y(574), r(31)), (y(581), r(31)), (y(583), r(29)), (y(583), r(21)), (y(585), r(20)), (y(592), r(18)), (y(594), r(15)), (y(594), 0)], BLACK, at=mid, sides=24)

    # Steel feed drum lying across the top.
    top = (0, y(504), z(56))
    turned(m, [(-r(16), 0), (-r(16), r(9)), (-r(13.5), r(9)), (-r(13.5), r(14)), (-r(16.5), r(15)), (-r(16.5), r(17.5)), (-r(14.5), r(19)), (r(14.5), r(19)), (r(16.5), r(17.5)), (r(16.5), r(15)), (r(13.5), r(14)), (r(13.5), r(9)), (r(16), r(9)), (r(16), 0)],
           STEEL, at=top, sides=24, axis="x")
    turned(m, [(-r(4), r(19)), (-r(4), r(20.2)), (r(4), r(20.2)), (r(4), r(19))], BLACK, at=top, sides=24, axis="x", ends=(False, False))
    m.prism(P.outline([(486, 72), (492, 60), (518, 60), (536, 70)]), -r(10), r(10), BLACK, bevel=0.05)

    # Red ammunition box on the left with a steel end.
    for mat, stations in ((RED, ((20, 1), (45, 1))), (STEEL, ((44.5, 1.03), (50, 1.03), (53.5, 0.86), (54, 0.7)))):
        rows = [[P.at(521 + 19 * k * u, 88 - 12.5 * k * w, x) for u, w in ((-1, -0.55), (-0.75, -1), (0.75, -1), (1, -0.55), (1, 0.55), (0.75, 1), (-0.75, 1), (-1, 0.55))] for x, k in stations]
        loft(m, rows, mat, smooth=False)
    # Gas tube along the right side between two blocks.
    m.tube([P.at(px, 93, -37) for px in (462, 582)], r(4.2), STEEL, sides=12)
    for px in (467, 577):
        m.box((-r(43), y(px - 6), z(100)), (-r(22), y(px + 6), z(86)), BLACK, 0.05)

    # Cranked arm and front handle.
    arm = [P.at(*p) for p in ((500, 112), (497, 122), (488, 128), (466, 128.5), (455, 131), (451, 138), (450.5, 143))]
    m.tube(arm, r(3.6), STEEL, sides=10)
    fore_handle(m, P.at(450.5, 142), P.at(453, 178), 0.27, KNURL, STEEL)

    # Guard, trigger and the shared studded grip.
    m.box((-r(9), y(500), z(121)), (r(9), y(572), z(112)), BLACK, 0.05)
    strip(m, [P.at(*p) for p in ((512, 119), (512, 128), (519, 139), (560, 145))], r(10), r(3.4), STEEL)
    m.prism(P.outline([(541, 119), (533, 126), (531, 133), (535, 138), (539, 130), (550, 119)]), -r(2.4), r(2.4), STEEL, bevel=0.02)
    studded_grip(m, P, (560, 117), 0.8, RUBBER, turn=-24)

    body = m.object()
    bake([body, rotor], 1024, occlusion=1.2)
    socket("grip", (0, 0, 0), body, aim=(0, -1, 0))
    socket("support", P.at(451.8, 160), body, aim=(0, -1, 0))
    # The feed fires through the upper bore, not through the spindle.
    angle = 3 * TAU / 16
    socket("muzzle", (r(22) * cos(angle), y(367), axis + r(22) * sin(angle)), body, aim=(0, -1, 0))


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MEGAPOL_AUTO_CANNON"],
                       "inferred": ["top of the receiver, which the plate's header covers", "shape of the front handle", "right side of the gas tube"]})}
