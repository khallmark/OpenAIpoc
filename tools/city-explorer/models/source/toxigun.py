"""Toxigun. Lengths and heights follow the UFOpaedia W33 blueprint; the width
follows the held sprites, because the plate shows the front in perspective."""

from handheld_parts import *

ID = "toxigun"
P = Plan(55.4, (568.8, 149.3))


def build():
    NAVY, BLACK, STEEL, RUBBER, PALE, RED, SIGHT = paint(ID, "blued", "black", "steel", "rubber", "ribbed", "red", "sight")
    m = Mesh(ID)
    y, z, r = P.y, P.z, P.r

    def hexagon(px, top, low, wide, ridge=0.42, flat=0.62):
        t, b, w = z(top), z(low), r(wide)
        return [(-w * flat, y(px), b), (w * flat, y(px), b), (w, y(px), lerp(b, t, ridge)), (w * flat, y(px), t), (-w * flat, y(px), t), (-w, y(px), lerp(b, t, ridge))]

    # Flat six-sided barrel with a wide oval bore, then a deeper body.
    loft(m, [hexagon(*s) for s in ((352, 87, 107, 30), (380, 81.5, 108.5, 34), (424, 77, 109, 36))], NAVY, smooth=False)
    n, face, bore = 24, [], []
    outer = hexagon(336.5, 91, 106, 26)
    mid = Vector((0, y(336.5), z(98.5)))
    for i in range(n):  # the same six-sided outline, sampled all the way round
        a = i * TAU / n
        d, best = Vector((cos(a), 0, sin(a))), 9.0
        for p, q in zip(outer, outer[1:] + outer[:1]):
            p, e = Vector(p) - mid, Vector(q) - Vector(p)
            k = d.x * e.z - d.z * e.x
            if abs(k) > 1e-9:
                t, u = (p.x * e.z - p.z * e.x) / k, (p.x * d.z - p.z * d.x) / k
                if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                    best = min(best, t)
        face.append(mid + d * best)
        bore.append((cos(a) * r(19), sin(a) * r(5.2)))
    back = [Vector((p.x * 30.4 / 26, y(353), z(97) + (p.z - mid.z) * 20 / 15)) for p in face]
    hole = lambda px, k: [(u * k, y(px), mid.z + w * k) for u, w in bore]
    loft(m, [back, face, hole(336.5, 1.0), hole(338, 0.92), hole(372, 0.80)], lambda k, i: SIGHT if k < 2 else BLACK, smooth=False)
    loft(m, [hexagon(*s) for s in ((416, 77, 109, 38), (437, 70.5, 110.5, 42), (484, 63, 110.5, 44), (532, 61, 110, 44), (570, 64, 109, 42), (587, 71, 97, 34))], NAVY, smooth=False)
    # Dark groove between the barrel and the body.
    loft(m, [hexagon(*s) for s in ((489, 61.8, 111.4, 45), (494, 61.4, 111.4, 45))], BLACK, smooth=False)

    # Front sight.
    m.prism(P.outline([(343, 90), (348, 79), (354, 79), (364, 87)]), -r(5), r(5), SIGHT, bevel=0.02)
    # Pale slatted vents on the four side faces near the rear.
    for s in (-1, 1):
        for k in range(4):
            px = 540 + 7.5 * k
            m.tube([P.at(px, 67.5, s * 32), P.at(px + 3, 80, s * 39.4)], r(3.1), PALE, sides=6)
            m.tube([P.at(px, 94, s * 41), P.at(px - 4, 104, s * 32.5)], r(3.1), PALE, sides=6)

    # A bright pressure flask with a ball valve on each upper face.
    for s in (-1, 1):
        at = (s * r(30), 0, z(60))
        turned(m, [(y(494), 0), (y(494), r(3)), (y(506), r(6.4)), (y(512), r(8)), (y(514), r(9.6)), (y(552), r(10.4)), (y(560), r(9.4)), (y(565), r(6)), (y(568), r(3.6)), (y(574), r(3.6)), (y(576), r(6.4)), (y(581), r(9.4)), (y(587), r(10.4)), (y(593), r(9.0)), (y(597), r(5.0)), (y(598.5), 0)], STEEL, at=at, sides=18)
        m.xf = Matrix.Translation(at)
        m.box((-r(4.6), y(518), r(8.4)), (r(4.6), y(546), r(11.2)), RED, 0.015)
        m.xf = Matrix()

    # Wide guard, pale trigger and grip.
    m.prism(P.outline([(500, 107), (508, 118), (556, 121), (566, 107)]), -r(12), r(12), BLACK, bevel=0.03)
    strip(m, [P.at(*p) for p in ((468, 108), (472, 136), (478, 144), (489, 148.5), (548, 132))], r(24), r(5), STEEL)
    m.prism(P.outline([(516, 115), (511, 123), (511, 131), (515, 137), (519, 129), (527, 115)]), -r(5), r(5), PALE, bevel=0.02)
    studded_grip(m, P, (546, 112), 1.15, RUBBER, turn=-4)

    finish(m, P.at(446, 100), P.at(336.5, 98.5), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_TOXIGUN"],
                       "inferred": ["second flask on the left side, taken from the front and top wireframes", "top of the body, which the plate's header covers"]})}
