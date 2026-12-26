"""A low dark stool between the tub armchairs of a rich flat, sprite 15F44: a broad
round pad on a turned foot. The dots round the foot are its painted shadow."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]


def drum_stool():
    k, f = Plan("stool"), Finish("dark-drum-stool", bevel=0.2)
    pad = f.leather("pad", 0x393735, wear=(0x5A5048, 0.3))
    welt = f.leather("welt", 0x4C413A)
    foot = f.paint("foot", 0x343230, 0.4, wear=(0x5E524A, 0.4))
    k.lathe([(3.1, 4.05), (7.6, 4.2), (9.7, 4.5), (10.3, 4.8)], pad, sides=32)
    k.lathe([(10.3, 4.8), (10.62, 4.85), (10.68, 5), (10.62, 5.15), (10.4, 5.2)], welt, sides=32)
    k.lathe([(10.4, 5.2), (10.3, 5.45), (9.8, 5.68), (8.8, 5.78), (0, 5.82)], pad, sides=32)
    k.lathe([(6.2, 0), (6.5, 0.2), (6.5, 0.85), (6.1, 1.4), (4.9, 2), (3.8, 2.6), (3.3, 3.3), (3.1, 4.05)], foot, sides=24)
    k.done()


MODELS = {"dark-drum-stool": entry(drum_stool, "15F44", "underside")}
