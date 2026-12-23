"""A floor polisher: a green shoe with pale ribs, a twin stem and a loop
handle."""

from appliance_parts import *

USES = SHARED


def build():
    look = Goods("floor-polisher")
    sole = look.matte("sole", 0x12241E, 0.7)
    shoe = look.paint("shoe", 0x12503C, 0.26)
    trim = look.metal("rib", 0xC7CBC7, 0.24)
    m = start("polisher")
    stack(m, sole, [(BELT, 5.4, 6.8, 1.4), (1, 5.4, 6.8, 1.4), (1.35, 5.1, 6.5, 1.3)], (0, 0.4))
    # The cowling falls from the heel to the nose.
    roof = lambda y: h(1.4 + (6.4 - y) * 0.13)
    rows = [(-5.7, 4.5, 0.9), (-5, 4.8, 0.7), (3.6, 4.8, 0.7), (6.4, 3.6, 0.7)]
    loft(m, shoe, [[(-w, y, 1.2), (-w, y, roof(y) - e), (0.9 - w, y, roof(y)), (w - 0.9, y, roof(y)), (w, y, roof(y) - e), (w, y, 1.2)] for y, w, e in rows])
    for x in (-3.6, -2.1, 2.1, 3.6):
        reach = 4.4 if abs(x) > 3 else 5.5
        m.tube([(x, y, roof(y) + 0.05) for y in (-4.6, reach)], 0.42, trim, sides=6)
    a, b = -3.6, 5.9
    loft(m, trim, [[(-0.95, y, roof(y) - 0.5), (-0.95, y, roof(y) + 0.3), (0.95, y, roof(y) + 0.3), (0.95, y, roof(y) - 0.5)] for y in (a, b)])
    # The hinge, two stems and the loop.
    m.lathe([(-3.2, 0.85), (3.2, 0.85)], trim, axis="x", at=(0, -4.5, h(2.8)), sides=10)
    for x in (-0.9, 0.9):
        m.tube([(x, -4.5, h(2.8)), (x, -5.2, h(6))], 0.45, trim, sides=6, caps=False)
    ring = []
    for k in range(20):
        a = k * TAU / 20
        c = cos(a)
        ring.append(Vector((5.1 * math.copysign(abs(c) ** 0.8, c), -5.4 - 0.4 * sin(a), h(7.8 + 1.9 * sin(a)))))
    # A closed sweep: the tube of kit.py would leave a seam.
    rows = []
    for k, p in enumerate(ring):
        d = (ring[(k + 1) % 20] - ring[k - 1]).normalized()
        side = Vector((0, 1, 0))
        up = side.cross(d).normalized()
        side = d.cross(up)
        rows.append([m.v(p + (side * cos(t) + up * sin(t)) * 0.52) for t in [i * TAU / 6 for i in range(6)]])
    m.grid(rows + rows[:1], trim, wrap=True, flip=True)
    finish(m)


MODELS = {"floor-polisher": prop(build, "21F211 21F212 21F213 21F214", "underside", "rear of the shoe")}
