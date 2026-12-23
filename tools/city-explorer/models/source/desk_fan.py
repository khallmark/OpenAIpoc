"""A desk fan on a square base. The blades are a node of their own, turned
about the axis they blow along, so a viewer can spin them."""

from appliance_parts import *

USES = SHARED


def build():
    look = Goods("desk-fan")
    metal = look.paint("shell", 0xDBC7B6, 0.3)
    wire = look.metal("guard", 0xB4AAA0, 0.3)
    dark = look.matte("motor", 0x2A2824, 0.45)
    m = start("fan")
    slab(m, (-3.4, -3.4, 0), (3.4, 3.4, h(1.3)), metal, 0.9, 0.4, 2)
    m.lathe([(h(1.25), 1.2), (h(1.7), 0.5), (h(6), 0.5)], dark, axis="z", sides=8, caps=False)
    block(m, (-0.6, -0.7, h(5.6)), (0.6, 0.6, h(6.7)), dark)
    head = Matrix.Translation((0, 0, h(7.4))) @ Matrix.Rotation(math.radians(9), 4, "X")
    base = m.xf.copy()
    m.xf = m.xf @ head
    m.lathe([(-2.75, 0), (-2.5, 1.05), (-1.5, 1.2), (-1.2, 1.65), (1, 1.65), (1.5, 1.1), (1.6, 0)], dark, axis="y", sides=10, caps=False, flow=1)
    m.lathe([(1.7, 5.6), (2.6, 5.75), (3.4, 5.4), (3.2, 5.05), (1.7, 5.1), (1.7, 5.6)], metal, axis="y", sides=20, caps=False, flow=1)
    dome = lambda r: 3.3 + 1.3 * math.sqrt(max(0, 1 - (r / 5.4) ** 2))
    ray = lambda a, path: [(r * cos(a), y, r * sin(a)) for r, y in path]
    for k in range(12):
        m.tube(ray((k + 0.5) * TAU / 12, [(5.2, dome(5.2)), (3.6, dome(3.6)), (1.1, dome(1.1))]), 0.09, wire, sides=3, caps=False)
    for k in range(6):
        m.tube(ray(k * TAU / 6, [(5.3, 1.7), (3.4, 1.1), (1.4, 0.9)]), 0.09, wire, sides=3, caps=False)
    for r, y in ((3.6, dome(3.6)), (3.4, 1.1)):
        hoop(m, wire, r, 0.09, y, "y", 18, 3)
    m.lathe([(4.3, 0), (4.4, 1), (4.7, 0.95), (4.9, 0.55), (4.95, 0)], look.paint("badge", 0xCB1C0C, 0.2), axis="y", sides=10, caps=False, flow=1)
    m.xf = base
    body = m.object()

    # Blades, drawn about their hub.
    m = start("blades")
    blade = look.paint("blade", 0x8E8074, 0.35)
    m.lathe([(-0.9, 0.95), (0.3, 0.95), (0.95, 0.6), (1.15, 0)], dark, axis="y", sides=8, caps=False, flow=1)
    for k in range(5):
        for side, lift in ((1, 0.05), (-1, -0.05)):
            rows = []
            for r, w, p in ((0.8, 0.32, 0.45), (2.6, 0.52, 0.64), (4.1, 0.42, 0.5), (4.75, 0.2, 0.24)):
                row = []
                for s in (-1, 0, 1):
                    a = k * TAU / 5 + s * w + r * 0.06
                    row.append(m.v((r * cos(a), s * p + (1 - s * s) * 0.18 + lift, r * sin(a))))
                rows.append(row)
            m.grid(rows, blade, flip=side < 0)
    blades = m.object()
    flip = Matrix.Diagonal((1, -1, 1, 1))
    blades.matrix_world = flip @ head @ Matrix.Translation((0, 2.55, 0)) @ flip
    finish([body, blades])


MODELS = {"desk-fan": prop(build, "21F201 21F202 21F203 21F204", "underside")}
