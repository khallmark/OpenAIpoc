"""Megapol Stun Grapple. Proportions follow the UFOpaedia W26 blueprint."""

from handheld_parts import *

ID = "megapol-stun-grapple"
P = Plan(36.9, (532, 162))


def build():
    BLACK, STEEL, BRONZE, YELLOW, RUBBER, RED, SIGHT = paint(ID, "black", "steel", "bronze", "yellow", "rubber", "red", "sight")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r
    axis = z(84)
    mid = (0, 0, axis)

    # Bronze nose and body with a yellow band.
    turned(m, [(y(359), 0), (y(359.6), r(2.6)), (y(362), r(5)), (y(369), r(9.4)), (y(380), r(14.2)), (y(392), r(18)), (y(402), r(20.2)), (y(410), r(20.8)), (y(456), r(20.8)), (y(458), r(20.8), YELLOW), (y(459), r(21.8), YELLOW), (y(493), r(21.8), YELLOW), (y(494), r(20.8)), (y(526), r(20.8)), (y(534), r(18.6)), (y(539), r(13)), (y(541), r(7)), (y(541), 0)],
           BRONZE, at=mid, sides=28)
    # Steel hub; four hinged claws on the diagonals, four grey vanes between.
    turned(m, [(y(405), r(20)), (y(406), r(23)), (y(409), r(24.4)), (y(422), r(24.4)), (y(426), r(23)), (y(427), r(20))], STEEL, at=mid, sides=24)
    for k in range(4):
        m.xf = Matrix.Translation(mid) @ Matrix.Rotation(k * TAU / 4 + TAU / 8, 4, "Y")
        m.prism([(y(404), r(20)), (y(405), r(29)), (y(411), r(33)), (y(420), r(32)), (y(427), r(26)), (y(427), r(20))], -r(6.5), r(6.5), STEEL, bevel=0.04)
        turned(m, [(-r(9.5), 0), (-r(9.5), r(3.6)), (-r(8.6), r(4.6)), (r(8.6), r(4.6)), (r(9.5), r(3.6)), (r(9.5), 0)], STEEL, at=(0, y(416), r(29.5)), sides=12, axis="x")
        keys = [(i / 5, *s) for i, s in enumerate([(414, 28, 6.4, 11), (411, 39, 6.2, 10.5), (404, 52, 5.6, 9), (392, 66, 4.4, 7), (375, 77, 2.8, 4.4), (356, 82.5, 0.5, 0.9)])]
        rows, step = [], 14
        for i in range(step + 1):
            px, q, w, deep = curve(keys, i / step)
            c = Vector((0, y(px), r(q)))
            a, b = curve(keys, max(0, i / step - 0.03)), curve(keys, min(1, i / step + 0.03))
            d = Vector((0, y(b[0]) - y(a[0]), r(b[1]) - r(a[1]))).normalized()
            out = Vector((0, -d.z, d.y))
            if out.z < 0:
                out = -out
            # A blade: broad outside, a sharp edge on the inside of the curve.
            rows.append([c + out * r(deep) * v + Vector((r(w) * u, 0, 0)) for u, v in ((-1, 0.42), (1, 0.42), (0.75, -0.1), (0, -0.62), (-0.75, -0.1))])
        loft(m, rows, STEEL, smooth=False)
        m.xf = Matrix()
    for turn, reach in ((0, 42), (90, 40), (180, 52), (270, 40)):
        m.xf = Matrix.Translation(mid) @ Matrix.Rotation(math.radians(turn), 4, "Y")
        m.prism([(y(407), r(22)), (y(407), r(reach - 1)), (y(409), r(reach)), (y(425), r(reach)), (y(429), r(22))], -r(2.6), r(2.6), SIGHT, bevel=0.02)
        m.xf = Matrix()
    for s in (-1, 1):  # flat bars that tie the hub to the band
        lo, hi = sorted((s * r(19), s * r(23.6)))
        m.box((lo, y(424), z(87.5)), (hi, y(466), z(80.5)), STEEL, 0.03)

    # Black housing below, with a smaller rail under it.
    rows = []
    for px, k in ((424, 0.94), (426, 1), (524, 1), (532, 0.9)):
        c = z(113)
        rows.append([(r(20) * k * cos(a) * (abs(cos(a)) ** -0.3 if abs(cos(a)) > 0.05 else 1), y(px), c + r(14.5) * k * sin(a)) for a in [i * TAU / 20 for i in range(20)]])
    loft(m, rows, BLACK)
    turned(m, [(y(420), 0), (y(420), r(5.4)), (y(422), r(6.4)), (y(530), r(6.4)), (y(532), r(5.4)), (y(532), 0)], BLACK, at=(0, 0, z(125.5)), sides=14)
    # Flared black outlet that turns up at the rear and is cut at a slant.
    rows = []
    for px, py, q, lean in [(498, 117, 8, 0), (512, 115.5, 11.5, 0), (532, 113, 13, 2), (556, 111.5, 13.6, 8), (584, 111.5, 14.6, 16), (585, 111.5, 13.4, 16), (578, 112, 11, 12), (560, 112, 8, 6)]:
        rows.append([(r(q * 1.1) * cos(a), y(px + lean * sin(a)), z(py) + r(q) * sin(a)) for a in [i * TAU / 20 for i in range(20)]])
    loft(m, rows, BLACK)

    # Cross spool behind the body: a threaded shaft between two black discs.
    at = (0, y(572), z(84))
    thread = []
    for k in range(10):
        x = -18 + 4 * k
        thread += [(r(x - 1.6), r(6.4)), (r(x), r(8.2)), (r(x + 1.6), r(6.4))]
    turned(m, [(thread[0][0], 0)] + thread + [(thread[-1][0], 0)], STEEL, at=at, sides=14, axis="x")
    for s in (-1, 1):
        turned(m, [(s * r(17.5), 0), (s * r(17.5), r(12.8)), (s * r(18.5), r(14)), (s * r(24), r(14)), (s * r(25.4), r(12.8)), (s * r(25.4), 0)], RUBBER, at=at, sides=22, axis="x")
        m.tube([P.at(526, 75, s * 13), P.at(548, 74.5, s * 13), P.at(571, 82, s * 13)], r(3.2), STEEL, sides=8)
        turned(m, [(s * r(10), r(5.4)), (s * r(17), r(5.4)), (s * r(17.8), r(4.4)), (s * r(17.8), 0)], STEEL, at=(0, y(528), z(75)), sides=12, axis="x")

    # Small launcher on top: red dart, steel clamps, ribbed end cap.
    top = (0, 0, z(52))
    turned(m, [(y(466), 0), (y(467), r(2.4)), (y(471), r(5.2)), (y(478), r(7.6)), (y(485), r(8.4)), (y(496), r(8.4))], RED, at=top, sides=18)
    turned(m, [(y(492), r(8)), (y(492), r(9.8)), (y(493), r(10.6)), (y(508), r(10.6)), (y(509), r(9.8)), (y(509), r(6))], STEEL, at=top, sides=20)
    turned(m, [(y(507), r(5)), (y(507), r(7.4)), (y(566), r(7.0)), (y(566), r(4))], BLACK, at=top, sides=18)
    cap = [(y(562), r(6))]
    for k in range(5):
        px, q = 564 + 5.4 * k, (9.0, 10.6, 11.4, 11.0, 9.2)[k]
        cap += [(y(px), r(q - 1.4)), (y(px + 1.4), r(q)), (y(px + 4), r(q))]
    turned(m, cap + [(y(592), r(6.6)), (y(592.6), 0)], RUBBER, at=top, sides=18)
    m.prism(P.outline([(515, 47), (520, 34), (537, 34), (544, 47)]), -r(2), r(2), SIGHT, bevel=0.015)
    for px in (500, 524):
        m.box((-r(5), y(px - 6), z(66)), (r(5), y(px + 6), z(57)), STEEL, 0.03)

    # Guard, trigger and grip.
    strip(m, [P.at(*p) for p in ((443.5, 128), (441.5, 156), (445, 159.5), (456, 161), (506, 148))], r(12), r(4), STEEL)
    m.prism(P.outline([(470, 128), (476, 137), (475, 145), (471, 151), (479, 148), (484, 140), (483, 128)]), -r(3.4), r(3.4), BLACK, bevel=0.02)
    studded_grip(m, P, (510, 131), 1.0, RUBBER)

    finish(m, P.at(458, 118), P.at(359, 84), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_MEGAPOL_STUN_GRAPPLE"],
                       "inferred": ["height of the small launcher, which the plate's header covers", "inside of the rear outlet"]})}
