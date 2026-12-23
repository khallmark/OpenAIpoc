"""Conference tables of any size, pieced together from edges and corners.

The top overhangs a boxed base and has a band of dark veneer near its inner side."""

from counter_parts import *

USES = ["counter_parts.py"]
TOP = 10


def table(name, bend):
    look = Look(name)
    top = look.wood("top", 0x967149, 0x855F3C, bend=bend, amount=0.5)
    inlay = look.wood("inlay", 0x6A3418, 0x4C2110, bend=bend, pitch=1.4, amount=0.6)
    edge, under = look("edge.paint", 0x8A5D20, 0.42), look("under.dark", 0x453420, 0.6)
    base = look.wood("base", 0x866138, 0x74502C, bend=bend, amount=0.5)
    m = Prop(name, joins="ws" if bend else "wes")
    path = corner(24, round=1.5, steps=3) if bend else straight(24)
    m.loft(section(path, [(0, 8.9, 1), (-0.9, 8.9), (-0.9, 9.4), (0, 9.4, 1)]), under)
    m.loft(section(path, [(0, 9.3, 1), (0, 9.3), (0, TOP), (-12, TOP, 1), (-2, TOP, 1), (0, TOP, 1)]),
           lambda j, i: (edge, edge, top, inlay, top, edge)[j], edge, bevel=0.2)
    # The base is flush with the inner side, as the sprites with a hollow middle show.
    path = corner(14, gap=10) if bend else straight(14, 10)
    m.loft(section(path, [(0, 0, 1), (0, 0), (0, 8.95), (0, 8.95, 1)]), base, bevel=0.15)
    m.finish()


MODELS = {
    "inlaid-table-run": entry(lambda: table("inlaid-table-run", None), "02F37 02F38 02F41 02F42 04F23 04F24 04F27 04F28"),
    "inlaid-table-corner": entry(lambda: table("inlaid-table-corner", "ne"), "02F36 02F39 02F40 02F43 04F22 04F25 04F26 04F29"),
}
