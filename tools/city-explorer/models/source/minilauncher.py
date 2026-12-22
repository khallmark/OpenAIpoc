"""Marsec MiniLauncher with its missile loaded. Proportions follow the
UFOpaedia W22 blueprint."""

from handheld_parts import *

ID = "marsec-minilauncher"
P = Plan(36.6, (579, 143))


def build():
    BLACK, STEEL, GREEN, RED, GRIP = paint(ID, "black", "steel", "green", "red", "ribbed")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(81)
    mid = (0, 0, axis)

    # Missile: steel tip, long green cone, red band between two rings, tail tube.
    turned(m, [(y(344), 0), (y(344), r(3.6)), (y(346), r(4.6)), (y(349), r(4.6)), (y(349), r(4.0))], STEEL, at=mid, sides=14)
    turned(m, [(y(348), 0), (y(348), r(8.4)), (y(349.5), r(9.2)), (y(355), r(9.4)), (y(356), r(10.0)), (y(382), r(16.2)), (y(384), r(18.0)), (y(387), r(18.6)), (y(390), r(18.0)), (y(391.5), r(16.2)),
               (y(391.5), r(16.2), RED), (y(394), r(17.2), RED), (y(399), r(17.4), RED), (y(404), r(16.0), RED), (y(405.5), r(15.0), RED),
               (y(405.5), r(16.0)), (y(407), r(17.2)), (y(410), r(17.2)), (y(412), r(15.8)), (y(420), r(11.6)), (y(424), r(10.8)), (y(474), r(10.8))], GREEN, at=mid, sides=26)
    # Four curved rails with round holes hold the tube.
    n = 9
    for k in range(4):
        turn = 45 + 90 * k
        m.xf = Matrix.Translation(mid) @ Matrix.Rotation(math.radians(turn), 4, "Y")
        section = [(y(412), r(15.4)), (y(412), r(13.8)), (y(472), r(13.8)), (y(472), r(15.4))]
        holes = [((0, y(px), r(14.6)), (r(3.4), r(4.2), r(4)), 0) for px in (424, 439, 454)]
        carve(m, section, holes, STEEL, sides=n, arc=27)
        m.xf = Matrix()
        a = math.radians(turn)
        bolts(m, [((r(14.6) * sin(a) * 1.06, y(470), axis + r(14.6) * cos(a) * 1.06), 1 if sin(a) > 0 else -1)], r(2.6), BLACK)

    # Body tube with a domed rear, a collar and pointed steel flutes.
    turned(m, [(y(466), r(11)), (y(466), r(16.2)), (y(468), r(17)), (y(474), r(17)), (y(476), r(15.6)), (y(584), r(15.6)), (y(592), r(14.4)), (y(599), r(11)), (y(603), r(5.6)), (y(604), 0)], BLACK, at=mid, sides=24)
    for turn in (-90, -52, -18, 18, 52, 90):
        a = math.radians(turn)
        at = lambda px, q: (r(q) * sin(a), y(px), axis + r(q) * cos(a))
        m.tube([at(498, 15.0), at(506, 15.6), at(530, 15.9), at(566, 15.7), at(588, 14.4)], lambda t: r(2.5) * (0.25 + 0.75 * smoothstep(0, 0.35, t)) * (1 - 0.75 * smoothstep(0.75, 1, t)), STEEL, sides=7)

    # Lower receiver with a bolted steel plate on each side.
    m.prism(P.outline([(477, 92), (477, 113), (500, 114), (548, 112), (581, 110), (588, 100), (588, 88)]), -r(11.5), r(11.5), BLACK, bevel=0.06)
    for s in (-1, 1):
        lo, hi = sorted((s * r(10.5), s * r(13.4)))
        m.box((lo, y(508), z(103.5)), (hi, y(564), z(93.5)), STEEL, 0.03)
        lo, hi = sorted((s * r(9), s * r(14.8)))
        m.prism(P.outline([(502, 94), (512, 87), (556, 87), (566, 93)]), lo, hi, STEEL, bevel=0.04)
        bolts(m, [((s * r(13.4), y(px), z(98.5)), s) for px in (520, 552)], r(2.3), BLACK)
    # Fairing: a wedge under the missile that ends in a thick rounded band.
    rows = []
    for px, top, low, w in [(411, 95, 97.5, 5), (425, 92, 104, 9), (445, 90, 112.5, 11.5), (462, 88, 119, 12.5), (472, 88, 122, 12.5)]:
        t, b = z(top), z(low)
        rows.append([(r(w) * u, y(px), lerp(b, t, v)) for u, v in ((-0.45, 0), (0.45, 0), (1, 0.35), (1, 1), (-1, 1), (-1, 0.35))])
    loft(m, rows, BLACK, smooth=False)
    band = [(-14.2, 84), (-14.4, 104), (-12.6, 116), (-7, 123.5), (0, 125.5), (7, 123.5), (12.6, 116), (14.4, 104), (14.2, 84)]
    keys = [(i / 8, *b) for i, b in enumerate(band)]
    m.tube([P.at(474.5, q, x) for x, q in (curve(keys, i / 24) for i in range(25))], r(5.0), BLACK, sides=10)

    # Steel guard that flows out of the band, trigger and grip.
    strip(m, [P.at(*p) for p in ((478, 122), (492, 119.5), (508, 119), (520, 122), (532, 129), (543, 134), (553, 134.5), (563, 131))], r(8), r(3.2), STEEL)
    m.prism(P.outline([(478, 113), (478, 122), (498, 120), (512, 118), (520, 112)]), -r(4), r(4), STEEL, bevel=0.03)
    m.prism(P.outline([(551, 112), (545, 119), (545, 126), (549, 131), (552, 126), (558, 113)]), -r(3), r(3), BLACK, bevel=0.015)
    ribbed_grip(m, P, [(560, 108, 584, 104, 8.5), (560, 122, 580, 118, 9), (564, 136, 586, 130, 10), (569, 149, 596, 142, 11), (570, 163, 603, 154, 11.8), (567, 176, 601, 165, 11.2)], GRIP, GRIP, ribs=14)

    finish(m, P.at(466, 113), P.at(344, 81), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MARSEC_MINILAUNCHER"],
                       "inferred": ["number of rails around the missile", "right side of the receiver"]})}
