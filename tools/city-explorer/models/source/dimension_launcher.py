"""Dimension Missile Launcher, a grown weapon. Lengths follow the Equip icon,
heights the side view on plate W47 and the great width the held sprites."""

from handheld_parts import *

ID = "dimension-missile-launcher"
P = Plan(21.07, (268, 32))  # heights are pixels below the middle of the body


def build():
    IVORY, HAIR, BLACK = paint(ID, "ivory", "hair", "black")
    # The shared spotted hide in the darker red brown of the plate.
    slot, _, rough, metal, more = PALETTE["spotted"]
    HIDE = f"{ID}.{slot}"
    material(HIDE, 0x5E2E1A, rough, metal, **{**more, "vary": (0x8C3A20, 0.9, 0.6)})
    m = Mesh(ID)

    # Long flat blade with a raised spine.
    rows = []
    for px, w, top, low in [(16, 0.5, 2.4, 3.6), (28, 6, -1, 4.6), (46, 15, -5.5, 6), (68, 25, -10, 8), (90, 31, -13, 9), (120, 34, -14.6, 9), (160, 35, -15.6, 9), (188, 36, -17, 8), (200, 33, -16.6, 5), (206, 26, -15, 0)]:
        rows.append([P.at(px, y, w * u) for u, y in ((-1, lerp(low, top, 0.40)), (-0.72, low), (0.72, low), (1, lerp(low, top, 0.40)), (0.62, lerp(low, top, 0.90)), (0.10, top), (-0.10, top), (-0.62, lerp(low, top, 0.90)))])
    loft(m, rows, IVORY, smooth=False)
    # Oval launch tube beneath it.
    rows = []
    for px, w, h in [(110, 17, 4.6), (62, 23, 6.6), (60.5, 25.4, 8.2), (62, 27.4, 9.6), (70, 28.4, 10.2), (130, 30, 11), (176, 34, 12), (186, 34, 12)]:
        rows.append([P.at(px, 12.5 - h * sin(a), w * cos(a)) for a in [i * TAU / 26 for i in range(26)]])
    loft(m, rows, lambda k, i: BLACK if k == 0 else HAIR)

    # Tall swept fin on the spine.
    keys = [(0, 128, 12, 197, 14, 7.0), (0.25, 147, 26, 194, 26, 4.6), (0.6, 173, 47, 194.5, 46, 2.8), (0.88, 193, 65, 199, 63.5, 1.5), (1, 202, 71.5, 204, 71, 0.5)]
    rows = []
    for k in range(13):
        fx, fy, bx, by, w = curve(keys, k / 12)
        f, b = Vector(P.at(fx, -fy)), Vector(P.at(bx, -by))
        rows.append([f] + [f.lerp(b, t) + Vector((P.r(w) * s, 0, 0)) for t, s in ((0.35, 0.8), (0.75, 1))] + [b] + [f.lerp(b, t) - Vector((P.r(w) * s, 0, 0)) for t, s in ((0.75, 1), (0.35, 0.8))])
    loft(m, rows, IVORY)

    # Hoop over the blade: a thick spotted arch between two ivory horns.
    def hoop(a):
        lift = sin(a)
        return P.at(80 + 10 * max(0, lift) + 7 * cos(a) ** 2, -(17 + 25 * lift), 59 * cos(a))

    m.tube([hoop(math.radians(d)) for d in range(48, 133, 7)], lambda t: P.r(6.6 + 3.6 * sin(pi * t) ** 0.7), HIDE, sides=12)
    for s in (0, 1):
        path = [hoop(math.radians(d if not s else 180 - d)) for d in range(52, -76, -8)]
        m.tube(path, lambda t: P.r(0.8 + 7.2 * (1 - t) ** 0.75 * (1 - 0.18 * (1 - t))), IVORY, sides=12)

    # Broad flat body of two lobes with a groove along the middle.
    rows = []
    for px, k in [(158, 0.34), (161, 0.62), (168, 0.82), (180, 0.94), (200, 1), (230, 1.0), (262, 0.99), (290, 0.95), (304, 0.86), (312, 0.68), (315.5, 0.36)]:
        row = []
        for i in range(40):
            a = i * TAU / 40
            u, w = cos(a), sin(a)
            x = 69 * (0.45 + 0.55 * k) * u
            h = 17.5 * k * math.copysign(abs(w) ** 0.8, w) * (1 - 0.42 * math.exp(-(x / 15) ** 2))
            p = Vector(P.at(px, -h, x))
            row.append(p + Vector((0, 0, 0.10 * k * noise.noise(p * 1.7))))
        rows.append(row)
    loft(m, rows, HIDE)
    # Dark mouth line between the upper and lower halves at the rear.
    for s in (-1, 1):
        m.tube([P.at(250, 3.4, s * 69.4), P.at(280, 3.8, s * 67.6), P.at(300, 4, s * 62), P.at(312, 4, s * 48), P.at(316, 4, s * 28)], lambda t: P.r(1.0 + 1.5 * t), HAIR, sides=6)

    # Ribbed dark handle under the body.
    rows, n = [], 25
    for k in range(n):
        t = k / (n - 1)
        q = P.r(7.0 + 0.8 * sin(t * TAU * 7) + 1.2 * smoothstep(0.86, 1, t))
        # The centre groove leaves only ten pixels of hide below the axis.
        c = Vector(P.at(lerp(266, 270, t), 8 if k == 0 else lerp(14, 50, t)))
        rows.append([c + Vector((q * 0.92 * cos(a), q * 1.1 * sin(a), 0)) for a in [i * TAU / 14 for i in range(14)]])
    loft(m, rows, BLACK)

    finish(m, P.at(176, 19), P.at(60.5, 12.5), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_DIMENSION_MISSILE_LAUNCHER"],
                       "inferred": ["underside", "angle and length of the handle, which only the icon shows, cut off", "length of the launch tube"]})}
