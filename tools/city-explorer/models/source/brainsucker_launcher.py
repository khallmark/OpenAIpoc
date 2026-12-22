"""Brainsucker Launcher, a grown weapon. Its whole side view is only on the
Equip icon, so lengths and heights follow that; surfaces follow plate W45."""

from handheld_parts import *

ID = "brainsucker-launcher"
P = Plan(26.75, (117, 116))
SIDES = 28


def ring(px, slant, side, high, wide):
    """One cross-section. slant moves its top towards the rear; side is the
    icon's horizontal pixel, which is height on the weapon."""
    return [(P.r(wide) * cos(a), P.y(px + slant * sin(a)), P.z(130 - side) + P.r(high) * sin(a)) for a in [i * TAU / SIDES for i in range(SIDES)]]


def build():
    SHELL, MEAT, HIDE, BLACK, BONE = paint(ID, "shell", "meat", "leather", "black", "bone")
    m = Mesh(ID)

    # Pale plated shell with a double lip around a deep mouth.
    rows = [ring(*s) for s in [(78, -4, 66, 13, 13), (38, -8, 66, 19, 19), (29, -10, 66, 21, 21), (26.5, -10, 66, 22.5, 22.5), (28, -10, 66, 23.4, 23.4), (26, -10, 66, 24.4, 24.4), (27.5, -9.5, 66, 25.8, 25.8),
                               (36, -6, 66, 26.6, 26.6), (52, 4, 66, 27, 27), (72, 16, 66, 27, 27.4), (88, 27, 66, 26.4, 27), (92, 29, 66, 24.6, 25)]]
    loft(m, rows, lambda k, i: BLACK if k < 2 else SHELL)
    # Raw collar that runs from low in front to high at the rear.
    loft(m, [ring(*s) for s in [(86, 28, 65, 23, 24), (91, 29, 64.5, 25.4, 26.4), (99, 29, 63.8, 26.8, 27.2), (109, 28, 62.8, 28.4, 28.2), (118, 26, 61.6, 29.6, 28.6), (121, 25, 61, 27.6, 26.6)]], MEAT)
    # Dark scaly body that narrows and droops at the rear.
    body = []
    for px, slant, side, high, wide in [(114, 25, 61, 28, 27), (119, 24, 61, 30, 28.6), (135, 17, 61, 30, 28.6), (155, 9, 61, 29.8, 28), (178, 3, 60, 29, 26.6), (200, 0, 57.5, 27, 24), (220, 0, 53, 24, 20.6), (236, 0, 46.5, 19.6, 16), (248, 0, 40, 14.4, 11), (256, 0, 35, 8.6, 6.4), (259.5, 0, 33, 3.4, 2.8)]:
        row = ring(px, slant, side, high, wide)
        body.append([Vector(p) + Vector((p[0], 0, p[2] - P.z(130 - side))) * 0.045 * noise.noise(Vector((p[0] * 3.1, p[1] * 3.1, p[2] * 3.1))) for p in row])
    loft(m, body, HIDE)
    # Overlapping ridges on the back, as in the top view.
    for px in (168, 186, 204, 220):
        k = curve([(168, 60.6, 29.4, 27.4), (186, 59.4, 28.4, 25.8), (204, 56.8, 26.4, 23.4), (220, 53, 24, 20.6)], px)
        path = []
        for i in range(-5, 6):
            a = pi / 2 + i * 0.2
            path.append((P.r(k[2] * 0.985) * cos(a), P.y(px + 14 - 3.2 * abs(i)), P.z(130 - k[0]) + P.r(k[1] * 0.985) * sin(a)))
        m.tube(path, lambda t: 0.09 * (0.35 + 0.65 * sin(pi * t)), HIDE, sides=6)

    # Swept fin: thick at its root, sharp at the tip and the trailing edge.
    keys = [(0, 50, 86, 91, 85, 2.6), (0.35, 61, 97, 90.5, 96, 2.0), (0.7, 78, 108.5, 95, 106, 1.2), (0.92, 92, 114.5, 100, 113.6, 0.6), (1, 98.5, 117, 102, 117, 0.2)]
    rows = []
    for k in range(11):
        fx, fy, bx, by, w = curve(keys, k / 10)
        f, b = Vector(P.at(fx, 130 - fy)), Vector(P.at(bx, 130 - by))
        rows.append([f] + [f.lerp(b, t) + Vector((P.r(w) * s, 0, 0)) for t, s in ((0.3, 1), (0.7, 0.8))] + [b] + [f.lerp(b, t) - Vector((P.r(w) * s, 0, 0)) for t, s in ((0.7, 0.8), (0.3, 1))])
    loft(m, rows, SHELL)

    # Short ribbed handle in a pale socket.
    m.tube([P.at(116, 91), P.at(116.5, 98), P.at(117, 102)], lambda t: P.r(13 - 3.4 * t), BONE, sides=16)
    rows, n = [], 25
    for k in range(n):
        t = k / (n - 1)
        q = P.r((9.4 + 0.9 * sin(t * TAU * 6)) * (1 - 0.10 * sin(pi * t)) + 1.2 * smoothstep(0.8, 1, t))
        c = Vector(P.at(lerp(116.5, 118.5, t), lerp(99, 129, t)))
        rows.append([c + Vector((q * 0.9 * cos(a), q * sin(a), 0)) for a in [i * TAU / 14 for i in range(14)]])
    loft(m, rows, lambda k, i: BLACK)

    finish(m, P.at(66, 85), P.at(26, 64), CRADLE)


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_BRAINSUCKER_LAUNCHER"],
                       "inferred": ["underside of the body", "depth of the mouth"]})}
