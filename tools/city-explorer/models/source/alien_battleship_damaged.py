"""Alien Battleship below half health: a great bite out of the rim, the dome
broken open beside the star, a second hole at the back, a torn petal, a dull eye,
a bent edge beside the bite and gaps in the row of teeth. The ship itself is in alien_battleship.py."""

import alien_battleship as ship
from alien_capital_damage_parts import *

R = ship.R
USES = ["alien_battleship.py", "alien_capital_damage_parts.py", "saucer_parts.py"]
K = ship.K
HITS = [
    {"at": (30, 7.3 * K), "size": (13, 8, 11), "turn": 8, "burn": 20},
    {"at": (-48, 3.9 * K), "size": (7.5, 5.5, 4.5), "turn": 30, "burn": 14, "dent": (15, 2.0)},
    {"at": (-150, 6.6 * K), "size": (8, 6, 6.5), "turn": -12, "burn": 16},
    {"at": (66, 7.5 * K), "bend": (15, 4.0)},
    {"at": (118, 3.4 * K), "burn": 12, "dent": (12, 3.2)},
    {"at": (-85, 7.5 * K), "burn": 11, "dent": (9, 2.2)},
    {"at": (-68, 11.6 * K), "size": (6, 5, 4.5), "turn": 20, "burn": 11},
]


def build():
    m, hull = assemble(ship, 56)
    low, high = bounds(m)
    red, pale, gem, wall, cavity, bone = (f"{R}.{k}" for k in ("vein", "claw", "visor", "torn.gill", "cavity.gill", "bone.claw"))
    char(list(PAINT), 2.2)
    fade(gem, 0.85)
    fade(red, 0.35, 0x2A0A0A)
    torn(wall, (0x9A5A50, 0x7A1614, 0x1A0406), 0x7A1614)
    inside(cavity, bone)

    # Teeth beside the hits are knocked out or broken off short.
    teeth = [p for p in pieces(m) if m.slots[m.mats[p[0]]] == pale and len(p) < 8]
    out = [p for k, p in enumerate(teeth) if k in (1, 2, 11, 12, 13, 14, 24, 25, 40, 41, 50, 51, 56, 57, 59, 60)]
    drop(m, out)

    dent(m, hull, HITS)
    tear(m, hull, HITS, wall, cavity, (0.94, 0.86, 1.0))

    # The frame of the shell, bare in the holes.
    for path, size, snapped in (
        ([(12, 5.6), (13, 6.6), (14, 7.1)], 0.8, True),
        ([(24, 5.2), (25, 6.3), (26, 7.2)], 0.8, True),
        ([(35, 5.2), (35, 6.2), (34, 6.9)], 0.8, True),
        ([(46, 5.5), (46, 6.6), (45, 7.0)], 0.8, True),
        ([(-70, 3.4), (-55, 3.6), (-42, 3.4), (-28, 3.1)], 0.6, False),
        ([(-68, 4.5), (-56, 4.4), (-47, 4.3)], 0.6, True),
        ([(-163, 5.3), (-162, 6.4), (-161, 7.0)], 0.75, True),
        ([(-150, 5.0), (-150, 6.0), (-151, 6.9)], 0.75, True),
        ([(-139, 5.3), (-139, 6.4), (-140, 6.9)], 0.75, True),
    ):
        rib(m, hull, [(d, v * K) for d, v in path], size, bone, 1.7, snapped)
    settle(m, low, high, hull, HITS)


MODELS = {R + ".damaged": (build, {**ship.MODELS[R][1], "variantOf": R})}
