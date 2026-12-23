"""Lime tops on mauve panels with gray ribs. The corner tables stand free of the runs."""

from counter_parts import *

USES = ["counter_parts.py"]
UNDER, TOP = 8, 9.1


def counter(name, shape):
    look = Look(name)
    top, edge = look("top.paint", 0x8A9E24, 0.32), look("edge.paint", 0x79551C, 0.45)
    panel, rib = look("panel.paint", 0x7D657D, 0.42), look("rib.plate", 0x616161, 0.35, 0.8)
    run = shape == "run"
    m = Prop(name, joins="we" if run else "")
    lid = outline((-12, -6, 12, 6)) if run else outline((-6, -6, 6, 6), round="nw", r=5, steps=6)
    m.plate(lid, UNDER, TOP, edge, bevel=0.22, ends=(edge, top))
    w = 8.5 if run else 3.5
    m.block((-w, -3.5, 0), (w, 3.5, UNDER + 0.1), panel, bevel=0.3)
    for box in ((-7, -3.8, -5.8, 3.8), (5.8, -3.8, 7, 3.8)) if run else ((-0.7, -3.8, 0.7, 3.8), (-3.8, -0.7, 3.8, 0.7)):
        m.block((*box[:2], 0), (*box[2:], UNDER + 0.05), rib, bevel=0.12)
    m.finish()


MODELS = {
    "lime-counter-run": entry(lambda: counter("lime-counter-run", "run"), "10F52 10F54 10F55 10F57"),
    "lime-counter-corner": entry(lambda: counter("lime-counter-corner", "corner"), "10F51 10F53 10F56 10F58"),
}
