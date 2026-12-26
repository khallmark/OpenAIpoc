"""Diner tables on one foot: a thick round top with a bright rim, a slim steel
column and a low dark foot.

Sprites 01F159, 27F101 and 30F58 are gray, 02F95, 03F202 and 30F56 blue, and
10F197, 22F25 and 30F67 tan. The top lies at 9.4, where the maps put what stands
on it."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]
TOP = 9.4


def table(name, top, rim, under, bright):
    def build():
        f, k = Finish(name), Plan(name)
        face = f.paint("top", top, 0.6, vary=(under, 0.35, 0.06))
        edge = f.chrome("rim", rim, 0.22) if bright else f.paint("rim", rim, 0.2)
        below = f.paint("under", under, 0.55)
        column, foot, ring = f.steel("column", 0x6F8DA6, 0.25, 1.0), f.dark("foot", 0x2B3740, 0.3), f.steel("ring", 0x7F97A8, 0.3, 0.9)
        # The foot: a rolled edge under a shallow dome.
        k.lathe([(0, 0), (5.0, 0), (5.3, .15), (5.3, .42)], ring, sides=24)
        k.lathe([(5.3, .42), (4.9, .72), (3.7, 1.05), (2.3, 1.4), (1.4, 1.85), (1.05, 2.3), (0, 2.3)], foot, sides=24)
        k.lathe([(0, 2.1), (.82, 2.1), (.82, 7.3), (1.05, 7.7), (2.3, 8.05), (0, 8.05)], column, sides=12)
        k.lathe([(0, 8.0), (7.7, 8.0), (8.55, 8.15), (8.9, 8.45), (8.9, 8.95), (8.7, 9.25), (8.25, TOP), (0, TOP)],
                lambda i: below if i < 2 else face if i == 6 else edge, sides=32)
        k.done(512)
    return build


MODELS = {name: entry(table(name, *look), tags, "underside") for name, tags, look in (
    ("round-table-gray", "01F159 27F101 30F58", (0x717B79, 0xC4CCD2, 0x4A5252, True)),
    ("round-table-blue", "02F95 03F202 30F56", (0x2861D3, 0x5C9CEA, 0x1A3F96, False)),
    ("round-table-tan", "10F197 22F25 30F67", (0xBA9669, 0xDCC64E, 0x7A5E3C, True)),
)}
