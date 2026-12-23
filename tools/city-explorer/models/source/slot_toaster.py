"""A long two-slot toaster with round ends on a dark green base."""

from appliance_parts import *

USES = SHARED


def build():
    look = Goods("slot-toaster")
    base = look.paint("base", 0x1A3216, 0.42)
    steel = look.metal("shell", 0xB4BCC2, 0.24)
    top = look.paint("top", 0x3C3A3A, 0.4)
    slot = look.matte("slot", 0x1A1616, 0.9)
    wire = look.metal("wire", 0xBEBEBE, 0.25)
    m = start("toaster")
    L, W, high, end, deep = 8.2, 3.1, h(5.6), 6.3, h(2.4)
    stack(m, base, [(BELT, L + 0.4, W + 0.4, 2.4), (h(0.9), L + 0.4, W + 0.4, 2.4), (h(1.25), L + 0.1, W + 0.1, 2.2)], n=3)
    rings = [[(x, y, z) for x, y in outline(w, d, r, 3)] for z, w, d, r in (
        (h(1.25), L, W, 2.1), (h(4.6), L, W, 2.1), (h(5.2), L - 0.2, W - 0.2, 1.9), (high, L - 0.8, W - 0.6, 0.02))]
    loft(m, steel, rings[:2], caps=(False, False))
    loft(m, top, rings[1:], caps=(False, False))
    # The lid is laid round the slots, so they are real openings.
    x, y = L - 0.8, W - 0.6
    flat = lambda a, b, c, d, z, mat: m.f([m.v(p) for p in ((a, b, z), (c, b, z), (c, d, z), (a, d, z))], mat, False)
    flat(-x, -y, -end, y, high, top)
    flat(end, -y, x, y, high, top)
    slots = ((-1.95, -0.35), (0.35, 1.95))
    for a, b in ((-y, slots[0][0]), (slots[0][1], slots[1][0]), (slots[1][1], y)):
        flat(-end, a, end, b, high, top)
    for a, b in slots:
        rim = [(-end, a), (end, a), (end, b), (-end, b)]
        # Walls that face into the slot, then its floor.
        for p, q in zip(rim, rim[1:] + rim[:1]):
            m.f([m.v((*c, z)) for c, z in ((p, high), (q, high), (q, high - deep), (p, high - deep))], slot, False)
        flat(-end, a, end, b, high - deep, slot)
        for e in (a, b):
            m.tube([(-end, e, high + 0.05), (end, e, high + 0.05)], 0.17, wire, sides=4, caps=False)
    # The lever in its track and a browning dial at the end.
    block(m, (L - 0.3, -0.45, h(2)), (L + 0.12, 0.45, h(4.6)), slot)
    block(m, (L, -1.1, h(3.8)), (L + 1.3, 1.1, h(4.5)), base, 0.15)
    m.lathe([(L - 0.2, 0.62), (L + 0.4, 0.55)], base, axis="x", at=(0, 1.9, h(2.2)), sides=8)
    finish(m)


MODELS = {"slot-toaster": prop(build, "21F165 21F166 21F167 21F168", "browning dial", "underside")}
