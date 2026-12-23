"""Burnt scrap from fires and crashes: torn, curled metal sheets on a bent frame.

Each piece is (surface, whether it is a single narrow strip, how far down its
foot lies if something in front hides it, outline), measured as wreck_parts.py
says. The largest pieces are ribbed. How the pieces lie in depth is a guess."""

from functools import partial

from wreck_parts import *

USES = ["wreck_parts.py"]
SHAPES = {
    "mast": [
        ("ash", True, None, [(11.8, 30.5), (12.9, 28.9), (14, 29.1), (14, 41.2), (13.7, 51.3), (8.7, 51.3), (9.7, 43.2), (11, 35.9)]),
        ("soot", False, None, [(30.3, 40.6), (32.3, 38), (36.6, 38.8), (39, 43.9), (41.7, 45.5), (41.7, 49), (39, 52.3), (35.6, 54), (32.3, 53.6), (29.3, 46.6)]),
        ("dust", False, None, [(13.4, 46.9), (17.5, 43.9), (29.3, 45), (30.9, 48), (32, 53.3), (30.7, 57.6), (22.6, 59.4), (17.5, 56)]),
        ("ember", False, None, [(12.9, 50.6), (18.8, 50.1), (22.2, 54.7), (22.1, 59), (17.5, 58), (15.1, 56)]),
        ("soot", False, 46, [(13.4, 42.3), (15.9, 43.2), (15.6, 46.9), (13.7, 49.3)]),
    ],
    "knot": [
        ("ember", False, 48, [(28.9, 37.2), (31.1, 30.2), (33.2, 29.9), (37, 32.4), (37, 38.8), (32.9, 40.6), (29.6, 39.6)]),
        ("ash", False, 50, [(22.2, 38.5), (24.9, 36.1), (28.9, 37.9), (30.3, 43.9), (27.6, 48.6), (23.5, 47.7), (21.9, 43.2)]),
        ("char", False, 51, [(29.6, 39.2), (36.4, 38.8), (37, 45.3), (31.6, 46.9), (29.7, 45.3)]),
        ("soot", False, None, [(37, 41.9), (41, 39.9), (44.4, 40.6), (45.9, 45.5), (42.4, 48), (38.3, 47.4)]),
        ("ember", False, None, [(23.9, 47.1), (28.2, 48), (30, 51.3), (26, 53.9), (24.3, 52.3)]),
        ("dust", False, None, [(29.7, 48), (32.9, 45.3), (38.3, 45.9), (39.4, 50.6), (37.7, 53.6), (32.3, 54.4), (30, 51.7)]),
        ("soot", False, None, [(19, 51.2), (20.6, 50.9), (21.1, 52.5), (19.5, 53.1)]),
    ],
    "dome": [
        ("ash", False, None, [(7, 38.7), (8.3, 34.7), (12.4, 31.3), (17.5, 31.2), (19.1, 32.2), (19.1, 42.7), (17.5, 50.1), (12.1, 50.8), (7.8, 46.8)]),
        ("soot", True, None, [(18, 30.1), (18.8, 30.2), (22.1, 32.2), (22.1, 39.4), (26.1, 40), (26.1, 48.1), (20.2, 49.4), (18.3, 42.7)]),
        ("dust", False, None, [(3.2, 45.4), (6.7, 41.1), (10.8, 42.1), (12.1, 49.4), (8.1, 51.1), (3.2, 48.8)]),
        ("ash", False, None, [(26.9, 42.7), (30.9, 42.2), (33.9, 44.7), (33.6, 47.4), (30.3, 46.8), (27.6, 46.8)]),
        ("ember", False, None, [(35.2, 44.9), (37.7, 43.8), (40.1, 44.9), (39.5, 48.4), (36.3, 48.9)]),
        ("ash", False, None, [(26.9, 49.2), (29.9, 48.9), (29.9, 51.1), (27.2, 51.1)]),
        ("dust", False, None, [(18, 50.1), (22.2, 49.2), (24.7, 51.5), (22.2, 54.8), (18.3, 56.8)]),
    ],
    "crag": [
        ("ash", False, None, [(16.1, 36), (18.2, 28.2), (24.2, 25.2), (28.1, 26.6), (28.4, 40), (24.9, 45.4), (19.5, 47), (16.1, 42.7)]),
        ("char", True, None, [(27.3, 25.5), (30, 27.7), (30, 40.7), (24.9, 45.1), (20.2, 47.3), (19.5, 46.2), (24.9, 42.7), (27.3, 38.7)]),
        ("dust", False, None, [(3.1, 46.8), (10.1, 42.7), (16.1, 39.4), (19.2, 46.8), (12.8, 50.1), (3.4, 49.4)]),
        ("ash", False, None, [(30.9, 40), (33.8, 40.8), (33.8, 43), (31.6, 42.7)]),
        ("soot", False, None, [(16.1, 51.3), (18.8, 51.1), (18.4, 54), (16.8, 53.8)]),
    ],
    "cone": [
        ("soot", False, 50, [(10.1, 34.7), (12.9, 25.9), (14.5, 25), (18, 26.3), (19.9, 32.6), (19.5, 40), (13.4, 42.7), (10.5, 41.4)]),
        ("char", False, None, [(18.2, 34.7), (22.2, 33), (25.8, 34.4), (26.9, 41.4), (29, 45.1), (28, 48.8), (22.9, 45.7), (18.8, 41.4)]),
        ("ember", False, None, [(3, 43.4), (4.7, 40.3), (10.5, 40), (10.8, 46.8), (6.7, 47.8), (3.8, 45.7)]),
        ("ash", False, None, [(11.4, 42.7), (16.1, 40.7), (19.9, 41.4), (19.9, 49.4), (16.8, 51.9), (13.4, 48.8)]),
        ("soot", False, None, [(9.1, 50.5), (11.6, 50.1), (11.8, 52.1), (10, 52.8)]),
        ("soot", False, None, [(20.8, 46.5), (23.7, 46.1), (23.9, 48.5), (21.5, 48.8)]),
        ("char", False, None, [(29.9, 46.5), (32, 47.3), (31.5, 48.6), (30.1, 48.4)]),
    ],
    "horn": [
        ("ash", False, 52, [(6.1, 24.6), (7.7, 24.2), (13.4, 27.3), (15.5, 32.6), (15.5, 42.5), (8.1, 42.7), (4.7, 36)]),
        ("char", True, 51, [(11.7, 25.9), (14.9, 29.3), (16, 33.3), (16, 42.7), (12, 42.7)]),
        ("ember", False, 51, [(4.2, 34.7), (6.1, 29.9), (9.8, 32.6), (10.8, 42.7), (5.4, 44.1), (3.1, 40.7)]),
        ("dust", False, None, [(5.4, 42.7), (12.1, 41.4), (19.5, 42.1), (23.5, 45.4), (25.7, 50.1), (23.5, 57.5), (15.5, 55.5), (7.4, 51.5)]),
        ("soot", False, None, [(21.5, 44.7), (25.1, 45.7), (28, 50.1), (26, 58.9), (22.5, 58.6), (20.8, 50.8)]),
        ("dust", False, None, [(30.9, 51.1), (32.9, 50.8), (32.9, 52.7), (31.3, 52.9)]),
    ],
    "glow": [
        ("ember", False, None, [(20.2, 42.9), (22.2, 41.3), (26.9, 41.1), (29, 44.9), (29.9, 52.3), (27.6, 57.7), (19.5, 57.7), (19.1, 49.6)]),
        ("soot", False, None, [(30.3, 49.9), (35.2, 46.9), (40.3, 42.6), (45.1, 41.8), (46.8, 46.9), (45.1, 50.3), (39, 52), (32.3, 52.6)]),
        ("dust", False, None, [(28.5, 52.3), (35.6, 51.2), (35.2, 55), (29.6, 57.9)]),
        ("ember", False, None, [(16.1, 53.6), (18.8, 52.3), (27.6, 53.6), (29.6, 56.6), (26.9, 59.7), (22.2, 59.8), (16.4, 55.6)]),
        ("ember", False, None, [(10.8, 52.3), (12.9, 52), (13.2, 53.9), (11.3, 54.2)]),
    ],
    "nail": [
        ("soot", True, None, [(26.5, 29.7), (28, 29.2), (28.1, 37.5), (28.1, 48.3), (24.9, 48.3), (24.3, 42.2), (25.1, 35.5)]),
        ("soot", False, None, [(21.1, 41.8), (24.9, 41.5), (26, 46.2), (22.9, 48.9), (20.6, 48.3)]),
        ("ember", False, None, [(19.5, 48.9), (23.5, 46.6), (24.2, 50.9), (22.6, 53.9), (19, 53.4)]),
        ("ember", False, None, [(28.2, 40.9), (31.9, 41), (35.6, 44.9), (37, 50.3), (35, 53.6), (30.3, 55), (27.8, 48.9)]),
        ("dust", False, None, [(37, 44.5), (39.4, 42.1), (43.4, 42.6), (45.1, 45.6), (43, 49.9), (39, 50.9), (36.7, 48.3)]),
        ("ember", False, None, [(25.1, 53), (28.2, 50.9), (30.3, 52.3), (28.9, 55.6), (26, 55.6)]),
        ("soot", False, None, [(16.1, 46.6), (18.6, 46.2), (18.8, 48.5), (16.8, 48.9)]),
    ],
    "sail": [
        ("ash", False, 50, [(28.2, 28.1), (30.9, 24), (35.8, 23.2), (36.8, 32.1), (37.4, 39.5), (33.6, 42.9), (28, 41.5), (26.9, 36.1)]),
        ("dust", False, 47, [(22.1, 34.8), (25.6, 32.8), (28.5, 34.1), (28.9, 41.5), (24.2, 40.2), (22.2, 38.2)]),
        ("ember", True, 50, [(34.2, 33.5), (35.8, 23), (36.8, 23.5), (37.1, 31.8), (38.2, 38.8), (39.7, 41.5), (34.7, 43.5)]),
        ("soot", False, None, [(24.9, 41.8), (31.6, 40.9), (33.6, 43.1), (30.3, 45.6), (26.2, 46.2)]),
        ("ember", False, None, [(33.6, 41.8), (40.1, 39.5), (45.1, 41.3), (46.8, 45.3), (45.1, 48.5), (39.7, 50.7), (37.7, 47.6)]),
        ("dust", False, None, [(25, 47.7), (27.6, 46.6), (29.6, 47.6), (29, 50.9), (25.8, 51.5)]),
    ],
    "teeth": [
        ("ash", True, None, [(12.1, 31.4), (17.6, 32.1), (17.9, 44.2), (15.5, 46.9), (12.2, 42.9)]),
        ("soot", False, 48, [(20.6, 34.8), (23.8, 30.5), (26, 33.5), (28.2, 38.8), (25.1, 40.9), (20.8, 38.8)]),
        ("ash", False, 50, [(30.3, 34.8), (32.9, 28.1), (38.1, 26.2), (39.7, 33.5), (39.4, 40.9), (32.9, 41.5), (29.7, 39.5)]),
        ("soot", False, None, [(26, 40.9), (30.3, 37.8), (38.3, 38.8), (39, 44.9), (35, 49.9), (29.6, 50.3), (26, 48.3)]),
        ("dust", False, None, [(25.1, 48.3), (30.3, 46.2), (32.9, 49.6), (28.9, 53.6), (25.1, 54.7)]),
        ("ember", False, None, [(38.6, 41.5), (43, 41.3), (46.4, 44.2), (45.1, 46.2), (40.3, 45.3)]),
    ],
    "pyre": [
        ("ash", False, None, [(32, 30.4), (34.6, 28), (39.9, 28.6), (43.6, 35.4), (44.9, 46.9), (43.9, 49.7), (39.6, 51.4), (33.1, 47.6), (31.9, 38.3)]),
        ("char", False, None, [(10.6, 39.7), (12.4, 35.1), (16, 38.3), (17, 45.4), (12.4, 47.4), (10.7, 45.1)]),
        ("wine", False, 50, [(16, 38.3), (20.3, 33.1), (26.7, 33.3), (27.4, 39.7), (23.9, 46.1), (18.1, 47.1)]),
        ("soot", False, 50, [(25.3, 34.3), (31.3, 32.6), (32.1, 41.1), (29.6, 45.4), (26, 43.3)]),
        ("ash", False, None, [(3.1, 45.4), (7.4, 43.3), (11, 44.7), (10.3, 47.4), (3.6, 47.6)]),
        ("ember", False, None, [(7, 48.9), (12.4, 46.9), (17.4, 47.7), (16.7, 51.4), (8.1, 51.9)]),
        ("dust", False, None, [(26.4, 44), (30.3, 42.3), (34.1, 46.1), (35.3, 51.9), (31, 55.7), (27.4, 53.3)]),
        ("ember", False, None, [(16.1, 49), (21, 45.1), (26, 46.1), (28.9, 54.7), (22.4, 56), (16.7, 54.3)]),
        ("ash", False, None, [(21, 54), (25.6, 53.3), (26, 57.6), (23.1, 58.9)]),
        ("ember", False, None, [(12.9, 53), (15, 53), (15, 54.9), (13, 55)]),
    ],
    "blade": [
        ("wine", False, 52, [(21.7, 25.4), (24.9, 23), (30.3, 26.1), (32.7, 39.7), (31.3, 46.9), (24.9, 49), (18.9, 46.1), (19.9, 34)]),
        ("soot", False, None, [(6.3, 37.6), (10.6, 36.6), (19.1, 38.3), (19.1, 49.7), (13.4, 51.9), (7, 46.1)]),
        ("char", False, None, [(31.3, 39), (36.3, 37.1), (38.4, 43.3), (39.9, 50.4), (32, 54.3), (27.7, 54.6)]),
        ("wine", False, None, [(38, 43.3), (43.7, 46.1), (41.7, 51.9), (38.4, 51.4)]),
        ("ember", False, None, [(16.6, 48.3), (20.6, 42.9), (30.9, 42.3), (29.4, 50.4), (24.9, 57.1), (20.6, 56.9)]),
        ("ash", False, None, [(2, 46.9), (6.3, 44.9), (7.4, 48.6), (3.1, 49.7)]),
        ("ash", False, 53, [(22, 24.9), (24.9, 23.1), (29.7, 26.3), (28.9, 31.9), (22.6, 31.1)]),
    ],
    "bank": [
        ("ash", False, 49, [(16.1, 29), (20.9, 23.3), (27.3, 24.7), (33, 29.7), (32.7, 37.6), (25.9, 40.4), (16.6, 39)]),
        ("char", False, 52, [(16.6, 38.3), (28, 37.6), (29, 47.6), (22.3, 50.4), (17.3, 46.1)]),
        ("dust", False, None, [(6.7, 44.7), (15.9, 38.3), (21.6, 41.1), (23.3, 49.7), (20.1, 56.1), (13, 54.3), (8.4, 50)]),
        ("ember", False, None, [(27.3, 40.4), (33, 36.9), (37, 39.4), (34.4, 46.9), (30.1, 49.4), (26.7, 47.9)]),
        ("ember", False, None, [(30.9, 49.7), (37, 42.9), (40.9, 43.3), (41.3, 50), (34.4, 54.9), (30.4, 53.3)]),
        ("ash", False, None, [(2, 46.1), (6.6, 45.1), (6.7, 48), (3, 49.3)]),
        ("dust", False, None, [(24.4, 52.6), (28.1, 51.9), (28.4, 55.4), (25, 56)]),
        ("soot", False, None, [(43.3, 47.7), (45.9, 46.9), (45.6, 49.4), (43.9, 49.7)]),
    ],
    "stack": [
        ("ash", False, 51, [(19.3, 34.1), (21.1, 22.1), (26.9, 22), (28.6, 31.3), (30.3, 41.3), (27.1, 47.7), (18.6, 47), (17.1, 41.3)]),
        ("char", True, None, [(12.1, 34.1), (14, 34.3), (16.9, 41.3), (17.4, 49.9), (11.4, 50.1)]),
        ("soot", False, None, [(2.1, 45.6), (7.1, 42.7), (12.1, 42), (13.1, 49.9), (7.1, 51.9), (2.6, 48.4)]),
        ("soot", False, None, [(30.9, 35.6), (34, 32), (40, 33.4), (42.9, 39.9), (42.9, 47), (37.9, 49.6), (31.7, 44.1)]),
        ("ember", False, None, [(36.4, 37), (40.7, 34.9), (42.9, 41.3), (44, 49.9), (40, 50), (36.4, 44.9)]),
        ("dust", False, None, [(20, 49.9), (25, 44.9), (32.9, 42.4), (37.4, 49.6), (32.9, 54.1), (26.4, 58.1), (20.7, 56.3)]),
        ("soot", False, None, [(13.1, 52.4), (15.1, 52), (14.9, 54.7), (13.4, 54.9)]),
    ],
    "arch": [
        ("ash", False, 46, [(17.9, 33.4), (19.6, 28.4), (25.3, 26.1), (27.9, 26.7), (28.9, 34.1), (28.4, 40.6), (18.1, 41.3)]),
        ("dust", False, None, [(12.7, 41.6), (17.9, 36.7), (28.1, 37.7), (29, 42.7), (21, 43.3)]),
        ("char", True, None, [(27.4, 26.3), (28.1, 28.4), (31, 36.3), (29.9, 49.1), (26, 48.4), (25.3, 42.7), (27.4, 39.9)]),
        ("ash", False, None, [(31, 34.9), (36.9, 34.1), (37.7, 45.6), (35.3, 48.7), (31.9, 46.3)]),
        ("ember", False, None, [(9, 42), (11.7, 39.6), (14.6, 40.6), (11.3, 45), (9.3, 45.6)]),
        ("soot", False, None, [(22.1, 49.6), (28.1, 46.3), (29, 49.6), (23.1, 54.1)]),
        ("dust", False, None, [(12.9, 48.4), (15.6, 47.9), (15.7, 50.1), (13.6, 50.6)]),
    ],
    "shards": [
        ("ash", False, 50, [(6.1, 37.3), (8.9, 31.3), (13.1, 31.6), (15.7, 35.9), (16, 43.3), (12.4, 45.9), (6.7, 43)]),
        ("wine", False, None, [(3.3, 45.1), (6.7, 40.9), (16, 41.6), (17.4, 49.4), (12.4, 53.7), (8.1, 49.4)]),
        ("char", True, None, [(15.6, 40.9), (21.7, 41.9), (21.4, 46.6), (17.4, 46.7)]),
        ("dust", False, None, [(24.7, 33.3), (29.9, 33), (30, 45.9), (27.4, 49.9), (24.6, 46.6)]),
        ("ember", False, 52.6, [(25, 33.3), (29.9, 33), (29.6, 39.4), (25.3, 39.9)]),
        ("soot", False, None, [(32.1, 45.1), (33.9, 43.3), (36, 48), (34.6, 51.6), (32.1, 51.9)]),
        ("dust", False, None, [(18.9, 50.1), (21.7, 47.7), (26, 50.9), (27, 56.6), (19.3, 57)]),
        ("ember", False, 55, [(6.1, 44.1), (11.9, 43.3), (13.9, 48), (11.9, 52.4), (8.4, 49)]),
    ],
}

#           ash       dust      soot      char      ember     wine
LOOKS = {
    "slum": (0x4C4945, 0x54483E, 0x2B2B26, 0x1A1B15, 0x6F5332, 0x6F5332),
    "scorched": (0x413F3C, 0x4B4237, 0x2A2A26, 0x191A15, 0x703923, 0x703923),
    "base": (0x494540, 0x463E38, 0x282423, 0x171412, 0x73492F, 0x4E2A2D),
    "office": (0x3F3F3F, 0x4C4135, 0x242525, 0x1B1711, 0x794A27, 0x59351C),
    "port": (0x474948, 0x3E3932, 0x252524, 0x151514, 0x6D4327, 0x543823),
    "ufo": (0x3F3936, 0x40352D, 0x25221F, 0x171411, 0x543924, 0x4B301F),
}
NAMES = ("ash.plate", "dust.claw", "soot.dark", "char.trim", "ember.paint", "wine.hide")


def burnt(name, base, ribbed):
    """Scorched sheet metal: soot in broad patches, pale ash and bare edges."""
    dark = sum(int((base >> s & 255) * 0.36) << s for s in (16, 8, 0))

    def paint(n, c, r):
        soot = n.ramp(n.noise(0.3, 3, rough=0.55), 0.42, 0.62)
        ash = n.ramp(n.noise(0.5, 3), 0.55, 0.75)
        c = n.mix(n.math("MULTIPLY", ash, 0.4), c, rgb(0x8C867C))
        c = n.mix(n.math("MULTIPLY", soot, 0.7), c, rgb(dark))
        r = n.math("ADD", r, n.math("MULTIPLY", soot, 0.25))
        if not ribbed:
            return c, r, None
        across = n.new("VectorMath", {0: n.pos, 1: (1, 1, 0)}, operation="DOT_PRODUCT").outputs["Value"]
        rib = n.ramp(n.math("SINE", n.math("MULTIPLY", across, TAU / 1.7)), -0.6, 0.6)
        return n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, rib), 0.6), c, rgb(dark)), r, (rib, 0.35)
    material(name, base, 0.5, 0.45, custom=paint, wear=(0xA39C90, 0.6), bevel=0)
    return name


def sheet(m, place, mat, cols, rows, gone=(), thick=0.4):
    """A thin smooth sheet through place(across, down), both 0 to 1. The cells
    in `gone` are torn out."""
    room = EDGE - thick
    inside = lambda p: Vector((min(room, max(-room, p.x)), min(room, max(-room, p.y)), p.z))
    grid = [[inside(place(i / cols, j / rows)) for j in range(rows + 1)] for i in range(cols + 1)]
    cells = [(i, j) for i in range(cols) for j in range(rows) if (i, j) not in gone]
    # Cells bent too sharply to be shaded as one surface keep hard edges.
    way = {}
    for i, j in cells:
        a, b, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
        way[i, j] = [(q - p).cross(r - p).normalized() for p, q, r in ((a, b, c), (a, c, d), (a, b, d), (b, c, d))]
    around = lambda i, j: sum((n for a in (i - 1, i) for b in (j - 1, j) for n in way.get((a, b), ())), Vector()).normalized()
    soft = {(i, j): min(n.dot(around(i + a, j + b)) for n in way[i, j] for a in (0, 1) for b in (0, 1)) > 0.35 for i, j in cells}
    sides = []
    for back in (False, True):
        ids = {}
        for i, j in ((i + a, j + b) for i, j in cells for a in (0, 1) for b in (0, 1)):
            if (i, j) in ids:
                continue
            p = grid[i][j].copy()
            if back:
                u = grid[min(cols, i + 1)][j] - grid[max(0, i - 1)][j]
                v = grid[i][min(rows, j + 1)] - grid[i][max(0, j - 1)]
                p += u.cross(v).normalized() * thick
            ids[i, j] = m.v((min(EDGE, max(-EDGE, p.x)), min(EDGE, max(-EDGE, p.y)), max(0, p.z)))
        sides.append(ids)
        for i, j in cells:
            q = [ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]]
            m.f(q if back else q[::-1], mat, soft[i, j])
    # The torn rim has points of its own, so its edges stay crisp.
    rim = {}
    for i, j in cells:
        corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            rim.pop((b, a), None) or rim.setdefault((a, b), True)
    for a, b in rim:
        m.f([m.v(m.verts[ids[k]]) for ids, k in ((sides[0], a), (sides[0], b), (sides[1], b), (sides[1], a))], mat, False)


def frame(m, place, mat, side):
    """What is left of the frame: a bent post behind the sheet that place gives
    and a strut that fell against its front."""
    def by(a, d, near, up=0.0, across=0.0):
        p = place(a, d) + Vector((near + across, across - near, up)) * 0.7071
        return Vector((min(EDGE - 0.5, max(0.5 - EDGE, p.x)), min(EDGE - 0.5, max(0.5 - EDGE, p.y)), max(0.3, p.z)))
    foot = by(0.45, 1, -2.0)
    foot.z = 0.0
    m.tube([foot, by(0.45, 0.5, -1.2), by(0.5, 0, -0.9, 1.0), by(0.5, 0, 0.6, 1.6, 2.6 * side)], 0.42, mat, sides=4)
    a, b = (0.12, 0.85) if side > 0 else (0.88, 0.15)
    end = by(b, 1, 2.0, 0, 3.0 * side)
    end.z = 0.3
    m.tube([by(a, 0.2, -0.4, 0.8), by(0.5, 0.55, 0.9), end], 0.36, mat, sides=4)


def scrap(name, look, shape):
    m = Mesh(name)
    size = lambda o: (max(u for u, _ in o) - min(u for u, _ in o)) * (max(v for _, v in o) - min(v for _, v in o))
    pieces = SHAPES[shape]
    largest = max(pieces, key=lambda p: size(p[3]))
    made = {}
    for slot, base in zip(NAMES, LOOKS[look]):
        kind = slot.split(".")[0]
        if kind == "char" or any(p[0] == kind for p in pieces):
            made[kind] = burnt(f"{name}.{slot}", base, kind in (largest[0], "ash"))
    for i, (kind, narrow, foot, outline) in enumerate(pieces):
        q = lambda k: rand(i * 1.7 + len(shape) * 3.7 + ord(shape[1]) * 0.31, k)
        low = foot or max(v for _, v in outline)
        left, right = min(u for u, _ in outline), max(u for u, _ in outline)
        wide, tall = right - left, low - min(v for _, v in outline)
        small = wide < 6 or tall < 6
        cols, rows = (2, 1) if small else (3, 3) if narrow else (4, 3)
        foot_at = 2 * (low - FLOOR)
        # Tall sheets stand, low ones lie against the heap.
        lean = 0.35 + 0.25 * q(1) if tall > 14 else 0.75 + 0.35 * q(1)
        bow, bend, curl = (0.2 + 0.4 * q(2)) * wide, 0.25 + 0.5 * q(3), (q(4) - 0.35) * min(9, tall) * 0.9
        slant = 0.5 * (q(5) - 0.5) * wide

        def front(a, d):
            k, j = round(a * cols), round(d * rows)
            # Points inside the sheet wander, so that holes tear unevenly.
            if 0 < k < cols and 0 < j < rows:
                a += (q(40 + k * 7 + j) - 0.5) * 0.7 / cols
                d += (q(80 + k * 7 + j) - 0.5) * 0.7 / rows
            u = left + wide * (0.02 + 0.96 * a)
            top, end = span(outline, u)
            top += (end - top) * 0.24 * q(10 + k) * (1 if k % 2 else 0.3)
            end -= (end - top) * 0.14 * q(20 + k) * (1 if k % 2 else 0)
            v = lerp(top, end, d)
            s = foot_at - lean * (low - v) - bow * (2 * abs(a - bend)) ** 1.6 + curl * (1 - d) ** 3 + slant * (a - 0.5)
            s += 0.12 * wide * (q(120 + k * 7 + j) - 0.5)
            return spot(u, v, s)
        gone = set()
        if not small:
            # A corner is torn off and a hole shows what lies behind.
            gone.add((cols - 1 if q(6) > 0.5 else 0, 0))
            if not narrow:
                gone.add((1 + int(q(7) * 2), 1))
        sheet(m, front, made[kind], cols, rows, gone)
        if outline is largest[3]:
            frame(m, front, made["char"], 1 if left + right < 49 else -1)
        if small or narrow:
            continue

        def behind(a, d):
            # From just under the front sheet's top down to the floor behind it.
            t = front(min(0.92, max(0.08, a)), 0.12 + 0.12 * (round(a * 2) % 2))
            away = (0.8 + tall * 0.42 * d + 0.25 * bow * sin(pi * d)) * 0.7071
            away = max(0.6, min(away, t.x + EDGE - 0.5, EDGE - 0.5 - t.y))
            return t + Vector((-away, away, -t.z * d ** 1.4))
        sheet(m, behind, made["char" if q(12) > 0.4 else kind], 2, 2, {(1 if q(13) > 0.5 else 0, 1)} if tall > 10 else ())
    bake([m.object()], 512, occlusion=4)


def entry(look, shape, *covers):
    name = f"{look}-scrap-{shape}"
    return name, (partial(scrap, name, look, shape), prop(*covers))


MODELS = dict([
    entry("slum", "mast", "28F223"), entry("slum", "knot", "28F224"), entry("slum", "dome", "28F225"), entry("slum", "crag", "28F226"),
    entry("slum", "cone", "28F227"), entry("slum", "horn", "28F228"), entry("scorched", "glow", "28F229"), entry("scorched", "nail", "28F230"),
    entry("scorched", "sail", "28F231"), entry("scorched", "teeth", "28F232"),
    entry("base", "teeth", "37F213"), entry("base", "pyre", "37F214"), entry("base", "blade", "37F215"), entry("base", "bank", "37F216"),
    entry("base", "stack", "37F217"), entry("base", "arch", "37F218"), entry("base", "mast", "37F219"), entry("base", "knot", "37F220"),
    entry("base", "dome", "37F221"), entry("base", "crag", "37F222"), entry("base", "cone", "37F223"), entry("base", "horn", "37F224"),
    entry("base", "shards", "37F225"), entry("office", "pyre", "06F193"), entry("office", "nail", "06F195"),
    entry("port", "arch", "08F5"), entry("port", "glow", "08F9"), entry("port", "nail", "08F10"), entry("ufo", "stack", "58F93"),
])
