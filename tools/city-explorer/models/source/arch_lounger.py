"""A padded lounger hung in a white tube arch. The sprites draw it longer than
its tile, so it is a little shorter here, and narrow enough to clear a wall."""

from appliance_parts import *

USES = SHARED
# Height of the pads along the seat, from the feet to the head.
LINE = [(9.1, h(4.4)), (7.6, h(3.3)), (4.6, h(2.7)), (0.6, h(2.6)), (-2.6, h(3)), (-4.6, h(4.4)), (-6.4, h(6.5)), (-9, h(9.7))]


def build():
    look = Goods("arch-lounger")
    cloth = look.new("seat.suit", 0x0F4634, 0.8)
    under = look.new("underside.suit", 0x0A1F18, 0.85)
    head = look.new("head.suit", 0x067E6A, 0.75)
    tube = look.metal("tube", 0xC7CBC7, 0.22)
    m = start("lounger")

    def pad(i, j, w, t, mat):
        rows, part = [], [Vector((0, *p)) for p in LINE[i:j + 1]]
        for k, p in enumerate(part):
            d = (part[min(k + 1, len(part) - 1)] - part[max(k - 1, 0)]).normalized()
            up = Vector((0, d.z, -d.y))
            e = 0.8 if k in (0, len(part) - 1) else 1
            rows.append([p + Vector((x, 0, 0)) + up * (s * t * e) for x, s in ((w, -1), (w, 0.5), (w - 0.7, 1), (0.7 - w, 1), (-w, 0.5), (-w, -1))])
        loft(m, mat, rows)

    pad(0, 3, 6.9, 0.9, cloth)
    pad(3, 6, 6.9, 0.9, cloth)
    pad(6, 7, 6.95, 1.15, head)
    # The deep shell below, which the sprites show as a black flank.
    rows = [(8.5, 4.1, 5.6), (7.2, 2.2, 4.4), (0.6, 1.2, 3.4), (-3, 1.7, 4), (-6.2, 6.4, 9), (-8.4, 11.2, 14.4)]
    loft(m, under, [[(-6.4, y, low), (-6.4, y, high), (6.4, y, high), (6.4, y, low)] for y, low, high in rows][::-1])
    # The arch over the lap and its splayed feet.
    y, side = -0.6, 7.9
    m.tube([(-side, y, h(2.4)), (-side, y, h(6.7)), (-side + 0.8, y, h(7.4)), (side - 0.8, y, h(7.4)), (side, y, h(6.7)), (side, y, h(2.4))], 0.5, tube, sides=6)
    for s in (-1, 1):
        for reach in (-4.2, 3.8):
            m.tube([(s * side, y, h(2.8)), (s * side, y + reach, BELT + 0.25)], 0.45, tube, sides=6)
        m.tube([(s * side, y, h(2.9)), (s * 6.4, y, h(2.2))], 0.45, tube, sides=5, caps=False)
    finish(m)


MODELS = {"arch-lounger": prop(build, "21F176 21F177 21F178", "underside", "far side of the arch")}
