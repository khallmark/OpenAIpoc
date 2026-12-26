"""Devastator Cannon, a grown weapon. Heights and lengths follow the side view
on UFOpaedia plate W42; widths follow the held sprites, because the plate
shows the front and top in strong perspective."""

from handheld_parts import *

ID = "devastator-cannon"
P = Plan(39.0, (216, 180))
SIDES = 40


def ring(px, top, low, wide, power=2.6, rough=0.0, pinch=0.0, shrink=1.0):
    """One cross-section, wider than high. pinch folds the middle inwards."""
    c, h = P.z((top + low) / 2), P.r(low - top) / 2
    out = []
    for i in range(SIDES):
        a = i * TAU / SIDES
        u, w = cos(a), sin(a)
        s = (abs(u) ** power + abs(w) ** power) ** (-1 / power)
        x, up = u * s * P.r(wide) * shrink, w * s * h * shrink
        up *= 1 - pinch * (1 - smoothstep(0.0, 0.55, abs(x) / (P.r(wide) * shrink)))
        p = Vector((x, P.y(px), c + up))
        if rough:
            p += Vector((x, 0, up)).normalized() * rough * noise.noise(Vector((p.x * 2.6, p.y * 5.5, p.z * 2.6)))
        out.append(p)
    return out


def build():
    FLESH, LIP, HIDE, BONE, HAIR = paint(ID, "flesh", "lip", "fur", "bone", "hair")
    m = Mesh(ID)

    # Muzzle: a thick lip around two bores that meet in the middle.
    mouth = [ring(70, 121, 157, 34, pinch=0.72, shrink=0.52), ring(40, 121, 157, 34, pinch=0.70, shrink=0.62), ring(31, 121, 157, 34, pinch=0.55, shrink=0.70),
             ring(27, 121, 157, 34, pinch=0.25, shrink=0.80), ring(25.5, 121, 157, 34, pinch=0.10, shrink=0.90), ring(27, 121, 157, 34, pinch=0.04, shrink=0.98)]
    ids = [[m.v(p) for p in row] for row in mouth]
    m.grid(ids, LIP, wrap=True, flip=True)
    m.cap(ids[0], LIP, flip=False)

    # Three red segments, each one larger, with a pale lip at every step.
    rows = [mouth[-1]]
    for px, top, low, wide in [(31, 120.5, 157, 34.5), (50, 120.5, 157, 35.5), (78, 119.5, 157, 37), (80, 118, 158, 39), (85, 117, 158.5, 40.5), (90, 117.5, 158, 40), (128, 116, 158.5, 43),
                               (131, 113.5, 159.5, 47), (136, 110.5, 160.5, 49.5), (142, 110.5, 160.5, 49.5), (165, 110, 160.5, 51), (184, 109, 161, 53)]:
        rows.append(ring(px, top, low, wide, rough=0.035))
    # rows[0] continues the mouth; rows 3 to 6 and 8 to 11 are the pale steps.
    ids = [[m.v(p) for p in row] for row in rows]
    for k, (a, b) in enumerate(zip(ids, ids[1:])):
        m.grid([a, b], LIP if k in (0, 3, 4, 5, 7, 8, 9) else FLESH, wrap=True, flip=True)
    m.cap(ids[-1], FLESH, flip=True)

    # Hide: a collar, then a swollen body that closes at the rear.
    rows = [ring(px, top, low, wide, power=2.3, rough=0.07) for px, top, low, wide in
            [(182, 108, 161, 51), (186, 103.5, 163, 55), (192, 102, 164, 57), (215, 102, 164, 58.5), (240, 102.5, 164, 59), (252, 102, 164, 60), (257, 96, 165.5, 64), (264, 90, 167, 68),
             (280, 87.5, 168, 70.5), (305, 87, 168.5, 71.5), (335, 87, 168.5, 71.5), (362, 88, 168, 69.5), (382, 91.5, 165.5, 64.5), (396, 98, 160, 54), (405, 107, 152, 38), (410, 119, 141, 18)]]
    loft(m, rows, HIDE)
    # Coarse black hair along the top.
    hair = random.Random(41)
    for _ in range(110):
        px, a = hair.uniform(196, 392), hair.uniform(0.18, 0.82) * pi
        k = max(i for i, row in enumerate(rows) if row[0].y <= P.y(px))
        t = (P.y(px) - rows[k][0].y) / (rows[k + 1][0].y - rows[k][0].y)
        i = round(a / TAU * SIDES)
        foot = rows[k][i].lerp(rows[k + 1][i], t)
        out = Vector((cos(a), 0.45, sin(a) * 1.4)).normalized()
        size = hair.uniform(0.16, 0.34)
        m.tube([foot - out * 0.05, foot + out * size], lambda t: lerp(0.035, 0.004, t), HAIR, sides=3)

    # Bone: one rib hooks over the muzzle, two sweep down and under it.
    def rib(points, thick):
        keys = [(i / (len(points) - 1), *p) for i, p in enumerate(points)]
        path = [P.at(*curve(keys, i / 30)) for i in range(31)]
        m.tube(path, lambda t: P.r(thick) * (1.45 - 0.55 * smoothstep(0, 0.10, t)) * (1 - 0.45 * smoothstep(0.75, 1, t)), BONE, sides=9)

    rib([(33, 123, 0), (32.5, 112, 0), (37, 106, 0), (52, 105.5, 0), (80, 108.5, 0), (112, 111, 0), (146, 110, 0), (188, 105, 0)], 4.4)
    # Sink the tapered roots into the collar, inside its 58-pixel half-width.
    for s in (-1, 1):
        rib([(36, 163, s * 27), (60, 164, s * 30), (92, 164.5, s * 35), (112, 162, s * 43), (124, 154, s * 51), (131, 141, s * 55), (137, 130.5, s * 56), (160, 128.5, s * 57), (190, 129.5, s * 62), (232, 131.5, s * 54)], 4.0)
    # Dark bar between the two lower tips.
    m.tube([P.at(37, 163.5, x) for x in (-27, -9, 9, 27)], P.r(3.4), HAIR, sides=8)

    # Two soft handles: a tapered one in front, a short stump behind.
    m.tube([P.at(*p) for p in ((161, 156), (161, 166), (159, 178), (158, 190), (159, 199), (160, 204))], lambda t: lerp(0.27, 0.13, t) * (1 + 0.10 * sin(t * 22)), HAIR, sides=12)
    m.tube([P.at(*p) for p in ((214, 158), (215, 168), (216, 180), (217, 191), (217.5, 197), (218, 199.5))], lambda t: [0.36, 0.31, 0.30, 0.34, 0.33, 0.24][round(t * 5)], HAIR, sides=14)

    finish(m, P.at(159, 182), P.at(25, 139))


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "covers": ["AEQUIPMENTTYPE_DEVASTATOR_CANNON"],
                       "inferred": ["rear end of the hide", "underside between the handles", "depth of the bores"]})}
