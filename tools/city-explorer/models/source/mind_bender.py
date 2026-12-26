"""Mind Bender. Proportions follow the UFOpaedia W39 blueprint; the spread of
the two handles follows its front wireframe and the held sprites."""

from handheld_parts import *

ID = "mind-bender"
P = Plan(54.0, (587, 72))
OUT = 97  # blueprint pixels from the middle to each handle


def build():
    RED, STEEL, YELLOW, RUBBER, BLACK, LAMP = paint(ID, "crimson", "steel", "yellow", "rubber", "black", "red")
    m = Mesh(ID)
    r = P.r
    # The right handle is the grip, so the head sits to its left.
    m.xf = Matrix.Translation((r(OUT), 0, 0))
    cy, cz, R = 502, 134, 62
    at = lambda px, py, x=0.0: Vector(P.at(px, py, x))
    centre = at(cy, cz)

    # Dark red head with a raised seam round its lower half.
    m.ball(centre, r(R), RED, sides=28, rings=18)
    path = [centre + (Vector((cos(a), sin(a), 0)) * math.sqrt(R * R - 26 * 26) + Vector((0, 0, -26))) / P.scale for a in [i * TAU / 32 for i in range(33)]]
    m.tube(path, r(3.0), RED, sides=6, caps=False)

    # Steel arch over the top; it narrows down the back.
    def arch(deg, q, x):
        a = math.radians(deg)
        return centre + Vector((r(x), -r(q) * cos(a), r(q) * sin(a)))

    rows = []
    for k in range(17):
        t = k / 16
        deg = lerp(38, 196, t)
        w, q = curve([(0, 17, 72), (0.3, 24, 77), (0.6, 22, 77), (0.85, 15, 74), (1, 9, 68)], t)
        rows.append([arch(deg, R - 4, -w), arch(deg, R - 4, w), arch(deg, q - 5, w), arch(deg, q, w * 0.6), arch(deg, q, -w * 0.6), arch(deg, q - 5, -w)])
    loft(m, rows, STEEL)
    rows = []
    for k in range(7):
        deg = lerp(84, 140, k / 6)
        rows.append([arch(deg, 72, -17), arch(deg, 72, 17), arch(deg, 79.8, 14), arch(deg, 79.8, -14)])
    loft(m, rows, LAMP, smooth=False)

    # The beak: a steel sleeve with four spikes, then a fluted yellow cone.
    root, neck, tip = at(502, 56), at(444, 72), at(356, 93)
    d = (tip - root).normalized()
    side = Vector((1, 0, 0))
    up = side.cross(d) * -1
    up = up if up.z > 0 else -up

    def cone(stations, mat, flutes=0, sides=20):
        rows = []
        for t, q in stations:
            c = neck + d * r(t)
            row = []
            for i in range(sides):
                a = i * TAU / sides
                e = q * (1 - (0.13 if flutes and i % 2 else 0))
                row.append(c + (side * cos(a) + up * sin(a)) * r(e))
            rows.append(row)
        loft(m, rows, mat, smooth=not flutes)

    cone([(-62, 19), (-40, 23), (-20, 22), (-4, 20), (0, 19), (0, 15)], STEEL)
    cone([(-3, 15), (-1, 17.2), (3, 17.2), (36, 11.4), (64, 6.0), (84, 2.4), (91, 0.5)], YELLOW, flutes=1, sides=32)
    for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
        o = side * cos(a) + up * sin(a)
        c = neck + d * r(-22)
        across = d.cross(o)
        foot = [c + o * r(19) + d * r(u) + across * r(v) for u, v in ((-9, -6), (9, -6), (9, 6), (-9, 6))]
        top = [c + o * r(31) + d * r(u) + across * r(v) for u, v in ((2, -0.6), (4, -0.6), (4, 0.6), (2, 0.6))]
        loft(m, [foot, top], STEEL, smooth=False)

    # Toothed lens ring low on the front.
    eye = (0, 0, P.z(145))
    y = P.y
    turned(m, [(y(470), r(30)), (y(449), r(38)), (y(446), r(40)), (y(436), r(40)), (y(434), r(37)), (y(431), r(34)), (y(423), r(33)), (y(420), r(31)), (y(420), r(27)), (y(423), r(24.5)), (y(436), r(23)), (y(436), r(23), BLACK), (y(438), r(14), BLACK), (y(434), r(6), BLACK), (y(433), 0, BLACK)], STEEL, at=eye, sides=28)
    for k in range(12):
        m2 = m.xf
        m.xf = m2 @ Matrix.Translation(eye) @ Matrix.Rotation(k * TAU / 12, 4, "Y")
        m.box((-r(5.4), y(434), r(37)), (r(5.4), y(445), r(45)), STEEL, 0.03)
        m.xf = m2

    # Six tubes wrap each cheek: a black sleeve in the middle, bright ends.
    for s in (-1, 1):
        for k in range(6):
            h = 36 - 11 * k
            q = math.sqrt(R * R - h * h)
            ring = lambda deg, lift: centre + Vector((s * r(q + lift) * cos(math.radians(deg)), r(q + lift) * sin(math.radians(deg)), r(h)))
            m.tube([ring(a, 0.8) for a in (-46, -24, -2, 20, 42, 62)], r(3.4), STEEL, sides=5)
            m.tube([ring(a, 1.0) for a in (4, 19, 34, 50)], r(5.2), BLACK, sides=6)
            m.tube([ring(a, 1.0) for a in (-50, -36)], r(4.8), BLACK, sides=6)

    # Curved arms, small hoops with ball joints, and the ribbed handles.
    for s in (-1, 1):
        keys = [(0, 512, 190, 8), (0.25, 542, 186, 42), (0.5, 566, 170, 70), (0.75, 580, 143, 89), (1, 586, 108, OUT)]
        m.tube([at(px, py, s * x) for px, py, x in (curve(keys, k / 14) for k in range(15))], r(5.2), STEEL, sides=10)
        a, b = at(568, 166, s * 73), at(556, 118, s * 34)
        m.tube([a, at(588, 150, s * 66), at(592, 132, s * 50), b], r(3.4), STEEL, sides=8)
        m.ball(a, r(7.6), STEEL, sides=10, rings=6)
        m.ball(b, r(6.4), STEEL, sides=10, rings=6)
        profile = [(P.z(111), r(10)), (P.z(110), r(15.5)), (P.z(107), r(16)), (P.z(105), r(11))]
        for k in range(5):
            py = 101 - 11.5 * k
            profile += [(P.z(py + 1.6), r(10.4)), (P.z(py - 2.6), r(14.2 - 0.3 * k)), (P.z(py - 5.6), r(14.0 - 0.3 * k)), (P.z(py - 8.6), r(10.2))]
        profile += [(P.z(42), r(10)), (P.z(39), r(18.5)), (P.z(36.5), r(19)), (P.z(35), r(12)), (P.z(34), r(8))]
        turned(m, profile, RUBBER, at=(s * r(OUT), 0, 0), sides=14, axis="z")
        turned(m, [(P.z(36), r(7.4)), (P.z(22), r(7.4)), (P.z(18), r(5.4)), (P.z(16.5), 0)], STEEL, at=(s * r(OUT), 0, 0), sides=12, axis="z")

    m.xf = Matrix()
    # One hand holds it in the game, so it has no support point: a left hand
    # sent to the other handle, twice OUT away, drags the elbow through the
    # floor when its holder lies down.
    ob = m.object()
    bake([ob], 1024, occlusion=1.2)
    socket("grip", (0, 0, 0), ob, aim=(0, -1, 0))
    socket("muzzle", Vector((r(OUT), 0, 0)) + at(356, 93), ob, aim=(0, -1, 0))


USES = ["handheld_parts.py"]
MODELS = {ID: (build, {"kind": "weapon", "space": "ground", "status": "pilot", "hands": 1, "covers": ["AEQUIPMENTTYPE_MIND_BENDER"],
                       "inferred": ["left cheek, mirrored from the right", "bottom and back of the head"]})}
