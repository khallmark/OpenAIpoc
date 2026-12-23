"""The armored cable ducts of the X-COM base workshops, and the round pillars
they join. The maps lay them tile by tile in any order, so each tile is a
finished piece. Ducts run along the middle of a tile and meet at its edges."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

# Half a cross-section: (distance from the middle, height).
DUCT = [(9, 0), (9, 1.7), (8.2, 2.1), (8.2, 7.3), (9, 7.7), (9, 9), (7.4, 10.4), (3.7, 10.4), (3.2, 9.9), (2.5, 11), (0, 11)]
REACH = 11.99  # a hair short of the edge, so that no turn pushes an end out of its tile
swap = lambda p: (p[1], p[0], p[2])


def ink_of(band):
    return "band" if band > 8 else "panel" if band == 2 else "shell"


def rib(k, x, X, out):
    """A raised panel across the y axis, with a small lamp cover at the bottom."""
    k.loft([[(x, y, 2.3), (X, y, 2.3), (X, y, 7.2), (x, y, 7.2)] for y in (out - 1, out)], "rib", (False, True))
    k.quad(x + 0.5, X - 0.5, 2.6, 3.8, out + 0.05, "spot", 3)


def run(k, a, b, sides=(-1, 1), ends=(True, True)):
    """A straight length along the x axis, about the middle."""
    for s in (-1, 1):
        with k.joined():
            for i, ((y, z), (Y, Z)) in enumerate(zip(DUCT, DUCT[1:])):
                k.face([(a, s * y, z), (b, s * y, z), (b, s * Y, Z), (a, s * Y, Z)], ((a + b) / 2, s * (y + Y) / 2 - s * (Z - z) * TALL, (z + Z) / 2 + (Y - y)), ink_of(i))
        for x, d, wanted in ((a, 1, ends[0]), (b, -1, ends[1])):
            if wanted:
                k.face([(x, 0, 0), *[(x, s * y, z) for y, z in DUCT]], (x + d, s * 3, 5), "end")
    for s in sides:
        for x in (-7, 1):
            if x >= a:
                with k.within(lambda p, s=s: (p[0], s * p[1], p[2])):
                    rib(k, x, x + 6, 9.05)


def straight(k):
    with k.at(12, 12):
        run(k, -REACH, REACH)


def junction(k):
    with k.at(12, 12):
        run(k, -REACH, REACH, (-1,))
        with k.at(0, 0, 0, 90):
            run(k, 3, REACH, (), (False, True))


def bend(k):
    """A quarter turn about the corner of the tile, with a low hub inside it."""
    ring = [*[(12 + d, z) for d, z in DUCT], *[(12 - d, z) for d, z in reversed(DUCT[:-1])]]
    last = len(ring) - 2
    k.turn(ring, lambda band, side: ink_of(min(band, last - band)), 5, (0, pi / 2))
    hub = [(3, 0), (3, 7.6), (1.4, 8.2), (0, 8.2)]
    k.turn(hub, "rib", 2, (0, pi / 2))
    for move in (lambda p: p, swap):
        k.face([move(p) for p in [(12, 0, 0), *[(r, 0, z) for r, z in ring]]], move((12, 1, 5)), "end")
        k.face([move(p) for p in [(0, 0, 0), *[(r, 0, z) for r, z in hub]]], move((1, 1, 4)), "rib")
    for a in (-30, 0, 30):
        if a:
            with k.at(0, 0, 0, a - 45):
                rib(k, -3, 3, 21.03)
    # A pointed lamp hood on the diagonal, lower than the one on the pillars.
    with k.at(0, 0, 0, -45):
        for s in (-1, 1):
            k.face([(s * 4.4, 21.06, 1.9), (s * 2, 21.06, 1.9), (0, 21.06, 5.4), (0, 21.06, 8.4)], (0, 15, 4), "glow" if s < 0 else "hood")


def pillar(k):
    """A quarter of a round pillar, one floor tall. Floors stack without a gap."""
    side = [(20, 0), (20, 1.6), (19.2, 2.1), (19.2, 17), (20, 17.4), (20, 18.8), (18.4, 19.95), (13, 19.95), (12.4, 19.3), (11.6, 19.95), (6.6, 19.95), (5.6, 18.9), (2.6, 18.9), (2, 19.7), (0, 19.7)]
    k.turn(side, lambda band, side: "panel" if band == 2 else "band" if band in (8, 9) else "shell", 5, (0, pi / 2))
    for move in (lambda p: p, swap):
        k.face([move(p) for p in [(0, 0, 0), *[(r, 0, z) for r, z in side]]], move((10, 1, 9)), "end")
    for i in (0, 1, 3, 4):
        with k.at(0, 0, 0, (i + 0.5) * 18 - 90):
            k.loft([[(-2.1, y, 2.4), (2.1, y, 2.4), (2.1, y, 16.8), (-2.1, y, 16.8)] for y in (18.6, 19.9)], "rib", (False, True))
            for z in (2.8, 13.8):
                k.quad(-1.5, 1.5, z, z + 1.6, 19.96, "spot", 3)
    # A pointed lamp hood on the diagonal.
    with k.at(0, 0, 0, -45):
        for s in (-1, 1):
            k.loft([[(s * 4.6, y, 2.2), (s * 2.2, y, 2.2), (0, y, 9.6), (0, y, 14)] for y in (18.6, 20.1)], "glow" if s < 0 else "hood", (False, True))


LOOK = {
    "shell": ("plate", 0x363C3A, "steel"), "panel": ("dark", 0x221D16, "paint"), "rib": ("paint", 0x412820, "satin"), "spot": ("paint", 0x9A9440, "satin"),
    "band": ("paint", 0x757945, "satin"), "end": ("dark", 0x3A3022, "paint"), "glow": ("paint", 0xA8A65C, "satin"), "hood": ("paint", 0x7C8640, "satin"),
}
duct = {n: LOOK[n] for n in ("shell", "panel", "rib", "spot", "band", "end")}
MODELS = library(
    base_duct_straight=prop((73, 74), straight, duct, size=256, guesses=["the plain cut ends"]),
    base_duct_junction=prop((53, 54, 55, 56), junction, duct, size=256, guesses=["the plain cut ends"]),
    base_duct_bend=prop((65, 66, 67, 68), bend, LOOK, size=256, guesses=["the plain cut ends"]),
    base_pillar_quarter=prop((57, 58, 59, 60), pillar, LOOK, size=512, guesses=["the plain cut sides"]),
)
