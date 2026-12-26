"""The load bed inside the Autotrans that is parked in the weapons store.

Sprites 22F187 to 22F229. The hull in autotrans.glb is closed. Where the storey above
is cut away the sprites show a bright deck between dark walls, and this liner draws
them. It is a thin tray, in the plan of the map, around the middle
of the vehicle's 4 x 8 tiles. It fits inside the hull at the scale that
ground/props/enhanced/autotrans.js gives that file."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Half the width, the back, the front at the cab, the deck and the rim. The rim ends
# just inside the storey above. Any higher and its corners pierce the hull, which
# tapers: ground/levels.test.mjs measures it.
X, BACK, FRONT, DECK, RIM = 32.4, -67, 27.2, 8, 18.9


def worn(n, c, r):
    """Paint rubbed dull where loads slide, in streaks along the bed."""
    s = n.noise(1.0, 4, n.scaled((0.9, 0.06, 0.9)), 0.6)
    t = n.math("MULTIPLY", n.ramp(s, 0.42, 0.7), 0.08)
    return n.mix(t, c, n.mix(1.0, c, (0.55, 0.6, 0.55), "MULTIPLY")), n.math("ADD", r, n.math("MULTIPLY", t, 0.5)), (s, 0.02)


def build():
    k, f = Plan("bed"), Finish("autotrans-bed", 0.15)
    deck = f.paint("deck", 0x34FF3A, 0.4, custom=worn, grime=(0x12661A, 0.06))
    wall = f.paint("wall", 0x10380F, 0.5, grime=(0x061A08, 0.5))
    rib = f.paint("rib", 0x154A18, 0.45, wear=(0x3F8A46, 0.5))
    skid = f.paint("skid", 0x2ADB2F, 0.5, wear=(0x6FCB74, 0.6), grime=(0x0E4A14, 0.2))

    # A closed tray: the deck and walls face the load, and a thin shell behind them
    # stays inside the hull.
    T, LOW, mid = 0.25, DECK - 1, (0, -20, 14)
    inner = [(-X, BACK), (X, BACK), (X, FRONT), (-X, FRONT)]
    outer = [(-X - T, BACK - T), (X + T, BACK - T), (X + T, FRONT + T), (-X - T, FRONT + T)]
    with k.part():
        k.face([(x, y, DECK) for x, y in inner], (0, -20, LOW), deck)
        k.face([(x, y, LOW) for x, y in outer], mid, wall)
        for i in range(4):
            j = (i + 1) % 4
            (a, b), (c, d), (A, B), (C, D) = inner[i], inner[j], outer[i], outer[j]
            k.face([(a, b, DECK), (c, d, DECK), (c, d, RIM), (a, b, RIM)], ((A + C) / 2, (B + D) / 2, 14), wall)
            k.face([(A, B, LOW), (C, D, LOW), (C, D, RIM), (A, B, RIM)], mid, wall)
            k.face([(a, b, RIM), (c, d, RIM), (C, D, RIM), (A, B, RIM)], ((a + c) / 2, (b + d) / 2, 14), wall)

    # Pressed ribs stiffen the sides and the wall behind the cab. Every piece is set a
    # little into the tray, so that no two edges lie on each other.
    IN = 0.1
    for i in range(6):
        y = BACK + 9.6 + i * 15
        for s in (-1, 1):
            a, b = sorted((s * (X + IN), s * (X - 0.7)))
            k.block((a, y - 1.1, DECK - IN), (b, y + 1.1, RIM - 0.4), rib, 0.25)
    for x in (-16.2, 0, 16.2):
        k.block((x - 1.1, FRONT - 0.7, DECK - IN), (x + 1.1, FRONT + IN, RIM - 0.4), rib, 0.25)
    # A sill round the foot of the walls, and three skids for the load.
    for s in (-1, 1):
        a, b = sorted((s * (X + IN), s * (X - 1.3)))
        k.block((a, BACK - IN, DECK - IN), (b, FRONT + IN, DECK + 0.9), rib, 0.3)
    k.block((-X + 0.6, FRONT - 1.3, DECK - IN), (X - 0.6, FRONT + IN, DECK + 0.8), rib, 0.3)
    for x in (-18, 0, 18):
        k.block((x - 1.6, BACK + 2.5, DECK - IN), (x + 1.6, FRONT - 3.5, DECK + 0.3), skid, 0.2)
    k.done(512, occlusion=3.0, sharp=38, margin=6)


MODELS = {"autotrans-bed": entry(build, "22F198 22F214 22F215 22F216 22F217 22F218 22F219 22F220 22F221 22F222 22F223 22F224 22F225 22F226",
                                 "everything but the colours of the deck and the walls")}
