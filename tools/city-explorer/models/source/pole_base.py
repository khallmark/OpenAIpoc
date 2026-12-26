"""The foot of the tall poles in the rescue station: a drum on a bolted flange, with
the pole through its middle. Sprite 05F107. The pole is as thin as in the sprite and
ends at the storey above, where the maps put a length of plain pole, 05F108."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

TOP = 17.99  # just below the next storey


def pole_base():
    k, f = Plan("pole-base"), Finish("pole-base", bevel=0.2)
    worn = dict(grime=(0x5E6A60, 0.45), grime_size=1.8)
    flange = f.paint("flange", 0xB6BDB2, 0.45, vary=(0xA5AFA2, 0.5, 0.5), **worn)
    drum = f.paint("drum", 0xC2C6BE, 0.36, vary=(0xB2B8AE, 0.4, 0.5), **worn)
    pole = f.steel("pole", 0xC2C5C2, 0.38, 0.35)
    bolt = f.steel("bolt", 0x82888E, 0.4, 0.6)
    k.lathe([(11.95, 0), (11.95, 0.35), (11.75, 0.6), (11.2, 0.72), (9.1, 0.72), (8.9, 0.95), (8.9, 1.35), (8.6, 1.6), (8, 1.7), (6.7, 1.7), (6.25, 1.95)],
            flange, sides=32)
    k.lathe([(6.25, 1.95), (6.25, 6.6), (6.1, 6.88), (5.8, 7), (2, 7), (1.75, 7.35), (1.42, 7.45)], drum, sides=24)
    k.lathe([(1.42, 7.45), (1.42, TOP), (0, TOP)], pole, sides=10)
    for i in range(8):
        a = (i + 0.5) * TAU / 8
        k.lathe([(0.55, 0.7), (0.55, 1), (0.4, 1.08), (0, 1.08)], bolt, (10.15 * cos(a), 10.15 * sin(a)), 6)
    k.done()


MODELS = {"pole-base": entry(pole_base, "05F107", "bolts")}
