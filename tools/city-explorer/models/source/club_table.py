"""Small raspberry tables with blue edges, set out in rows that fan round a stage.

Every one stands alone, so nothing has to meet."""

from counter_parts import *

USES = ["counter_parts.py"]
UNDER, TOP = 9.1, 10


def table(name, shape):
    look = Look(name)
    top, rim = look("top.paint", 0xA23465, 0.3), look("edge.paint", 0x758ECF, 0.35)
    panel, strip = look("panel.paint", 0x418A71, 0.4), look("strip.paint", 0x758ECF, 0.4)
    m = Prop(name)
    row = shape == "row"
    # Tables in a row are wider on the outer side.
    lid = [(-9.4, -6.8), (9.4, -6.8), (7.4, 6.8), (-7.4, 6.8)] if row else outline((-6.8, -6.8, 6.8, 6.8), round="nw" if shape == "round" else None, r=3, steps=3)
    m.plate(lid, UNDER, TOP, rim, bevel=0.3, ends=(rim, top))
    ring = lambda x, y, c, z: [(p, q, z) for p, q in ((c - x, -y), (x - c, -y), (x, c - y), (x, y - c), (x - c, y), (c - x, y), (-x, y - c), (-x, c - y))]
    feet, head = ((4.6, 3.2), (6.2, 4.8)) if row else ((2.6, 2.6), (4.8, 4.8))
    m.loft([ring(*feet, 0.9, 0), ring(*head, 1.1, UNDER + 0.05)], lambda j, i: strip if j % 2 else panel, panel)
    m.finish()


MODELS = {
    "club-table-row": entry(lambda: table("club-table-row", "row"), "50F12 50F14 50F15"),
    "club-table-round": entry(lambda: table("club-table-round", "round"), "50F11 50F13 50F16"),
    "club-table-square": entry(lambda: table("club-table-square", "square"), "50F18"),
}
