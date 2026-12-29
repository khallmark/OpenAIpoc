"""Megapol Laser Sniper Gun. Proportions follow the UFOpaedia W10 blueprint."""

from handheld_parts import *

ID = "megapol-laser-sniper"
P = Plan(12.0, (555, 156))


def build():
    DARK, TRIM, LENS, RUBBER, BLACK = paint(ID, "blued", "steel", "lens", "rubber", "black")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(133)

    # Barrel: wide muzzle half, dark collar, thin half into the receiver.
    m.lathe([(y(374), 0.20), (y(352), 0.20), (y(352), 0.20), (y(352), 0.13), (y(352), 0.13), (y(366), 0.12), (y(366), 0.0)], TRIM, at=(0, 0, axis), sides=16)
    m.lathe([(y(388), 0.22), (y(386), 0.25), (y(374), 0.25), (y(372), 0.22)], DARK, at=(0, 0, axis), sides=16)
    m.lathe([(y(482), 0.165), (y(386), 0.165)], TRIM, at=(0, 0, axis), sides=14)
    m.lathe([(y(500), 0.36), (y(486), 0.36), (y(486), 0.36), (y(484), 0.30), (y(478), 0.30), (y(476), 0.22)], DARK, at=(0, 0, axis), sides=16)

    # Fork that steadies the barrel, on a flat arm from under the receiver.
    for s in (-1, 1):
        lo, hi = sorted((s * 0.24, s * 0.42))
        m.box((lo, y(426), z(143.5)), (hi, y(433), z(127.5)), DARK, 0.03)
    m.box((-0.40, y(426), z(143.5)), (0.40, y(433), z(138)), DARK, 0.03)
    m.box((-0.17, y(431), z(143)), (0.17, y(506), z(138.5)), DARK, 0.04)

    # Rounded fore-end: the left hand holds it from below.
    m.lathe([(y(517), 0.30), (y(514), 0.45), (y(508), 0.50), (y(462), 0.50), (y(457), 0.45), (y(455), 0.33)], RUBBER, at=(0, 0, z(143)), sides=18)

    # Receiver block, side plate, and the neck of the stock.
    m.prism(P.outline([(496, 126), (496, 139), (512, 146), (546, 146), (564, 149), (564, 127), (546, 127), (543, 124.5), (500, 124.5)]), -0.40, 0.40, DARK, bevel=0.05)
    m.box((-0.47, y(503), z(138)), (0.47, y(538), z(127)), DARK, 0.04)
    for s in (-1, 1):
        for px in (511, 528):
            m.lathe([(s * 0.44, 0.17), (s * 0.53, 0.15), (s * 0.53, 0.15), (s * 0.53, 0.0)], TRIM, axis="x", at=(0, y(px), z(132.5)), sides=10)

    # Dovetail rail and the pylons that carry the sight.
    m.prism(P.outline([(451, 127.5), (458, 121), (527, 121), (534, 127.5)]), -0.36, 0.36, DARK, bevel=0.04)
    m.prism(P.outline([(456, 122), (461, 116), (478, 113), (490, 122)]), -0.20, 0.20, DARK, bevel=0.03)
    m.prism(P.outline([(484, 122), (500, 110), (512, 110), (512, 122)]), -0.16, 0.16, DARK, bevel=0.03)

    # Sight: domed lens in a silver rim, black band, second silver ring.
    eye = (0, 0, z(99.5))
    m.lathe([(y(449), 1.42), (y(446), 1.40), (y(441), 1.22), (y(437), 0.88), (y(434.5), 0.45), (y(434), 0.0)], LENS, at=eye, sides=28, caps=False, flow=-1)
    m.lathe([(y(462), 1.52), (y(458), 1.58), (y(446), 1.60), (y(442), 1.56), (y(441), 1.48), (y(442), 1.40), (y(450), 1.38)], TRIM, at=eye, sides=28)
    m.lathe([(y(476), 1.62), (y(474), 1.77), (y(463), 1.79), (y(461), 1.74), (y(461), 1.50)], TRIM, at=eye, sides=28)
    m.lathe([(y(517), 1.00), (y(500), 1.03), (y(484), 1.05), (y(480), 1.30), (y(475), 1.62)], BLACK, at=eye, sides=28)
    m.lathe([(y(508), 1.04), (y(507), 1.14), (y(500), 1.14), (y(499), 1.04)], TRIM, at=eye, sides=28)
    # The rear half drops to a small eyepiece below the axis.
    rows = []
    for px, top, low in [(516, 87.2, 111.8), (519, 89, 114.5), (523, 94, 117.5), (529, 99.5, 119), (537, 103.5, 119), (545, 107, 119), (566, 107, 119), (567.5, 107.8, 118.2)]:
        rad = r(low - top) / 2
        rows.append([(rad * cos(i * TAU / 20), y(px), z((top + low) / 2) + rad * sin(i * TAU / 20)) for i in range(20)])
    loft(m, rows, BLACK)
    m.lathe([(y(568), 0.45), (y(566), 0.54), (y(561), 0.54), (y(559), 0.47)], RUBBER, at=(0, 0, z(113)), sides=18)

    # Ribbed grip, trigger and guard.
    pistol_grip(m, P.at(556, 144), P.at(554.5, 163), 0.50, TRIM, lobes=5.5, base=DARK)
    trigger(m, [P.at(*p) for p in ((512, 144), (516, 151), (524, 155.5), (534, 155.5), (543, 151), (548, 145))], [P.at(*p) for p in ((531, 145), (530, 149), (533, 153.5))], DARK, TRIM)

    # Stock: a flattened drum between two rings, a butt plate and a rear hook.
    oval = (0.62, 1.0)
    m.lathe([(y(598), 1.00), (y(595), 1.14), (y(568), 1.14), (y(564), 1.02), (y(561), 0.86)], RUBBER, at=(0, 0, z(137)), sides=24, power=0.75, squash=oval)
    for a, b in ((564, 567), (595, 598)):
        m.lathe([(y(b), 1.10), (y(b), 1.18), (y(a), 1.18), (y(a), 1.10)], DARK, at=(0, 0, z(137)), sides=24, power=0.75, squash=oval)
    m.lathe([(y(608), 0.86), (y(606.5), 1.00), (y(600), 1.02), (y(597), 0.90)], RUBBER, at=(0, 0, z(138.5)), sides=24, power=0.7, squash=(0.56, 1.0))
    m.prism(P.outline([(562, 149), (562, 152.5), (588, 153), (591.5, 160), (599.5, 160), (599.5, 149)]), -0.26, 0.26, DARK, bevel=0.05)

    # Fit the 256 px blueprint to half a standing agent (8 visual voxels).
    # Scale about the grip, including the turned parts with fixed radii.
    scale = 8 * (26.1 / 16) / r(256)
    for vertex in m.verts:
        vertex *= scale
    finish(m, Vector(P.at(496, 148)) * scale, Vector(P.at(351, 133)) * scale, CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MEGAPOL_LASER_SNIPER_GUN"],
                       "inferred": ["left side of the receiver", "butt plate from behind"]})}
