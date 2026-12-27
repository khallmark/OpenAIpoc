"""Alien Assault Ship below half health: the brow split open over the face, a
second breach behind, windows dead or smashed, the sacs drained, the muscle of
the neck ripped to the bone and the foot torn off short on one side. The ship
itself is in alien_assault_ship.py."""

import alien_assault_ship as ship
from alien_capital_damage_parts import *

R = ship.R
USES = ["alien_assault_ship.py", "alien_capital_damage_parts.py", "saucer_parts.py"]
K = ship.K
HITS = [
    {"at": (20, 3.0 * K), "size": (4.9, 3.8, 3.8), "turn": 25, "burn": 8},
    {"at": (-150, 3.9 * K), "size": (4.4, 3.2, 3.4), "turn": -20, "burn": 7.5},
    {"at": (-22, 8.9 * K), "size": (3.0, 4.2, 2.6), "turn": 15, "burn": 6.5},
    {"at": (120, 12.2 * K), "size": (3.4, 3.4, 3.2), "burn": 6},
    {"at": (-75, 3.6 * K), "burn": 6, "dent": (6, 1.8)},
    {"at": (95, 6.0 * K), "burn": 5.5, "dent": (5, 1.3)},
]


def build():
    m, hull = assemble(ship, 64)
    low, high = bounds(m)
    lamp, bag, wall, cavity, bone, dead = (f"{R}.{k}" for k in ("window.glow", "sac.gill", "torn.gill", "cavity.gill", "bone.claw", "window.visor"))
    char(list(PAINT), 0.9)
    PAINT[lamp]["glow"] = 2.5
    fade(bag, 0.6)
    inside(cavity, bone)
    torn(wall, (0x966248, 0x761810, 0x1A0504), 0x8A1C12)
    material(dead, 0x1C180C, 0.35, 0.0, vary=(0x3A3216, 1.2, 0.7), bevel=0)

    # Windows go round from the left of the face; most of them are out.
    for k, part in enumerate(p for p in pieces(m) if m.slots[m.mats[p[0]]] == lamp):
        if k in (0, 4, 5, 7, 9, 10):
            paint(m, part, dead)

    dent(m, hull, HITS)
    tear(m, hull, HITS, wall, cavity, (0.88, 0.94, -4.0))

    for path, size, snapped in (
        ([(-12, 2.6), (6, 2.9), (24, 2.9), (48, 2.6)], 0.42, False),
        ([(-8, 3.7), (6, 3.7), (18, 3.6)], 0.42, True),
        ([(-176, 3.4), (-160, 3.6), (-144, 3.6), (-126, 3.3)], 0.42, False),
        ([(-128, 4.3), (-140, 4.3), (-149, 4.3)], 0.4, True),
        ([(-28, 7.2), (-27, 8.4), (-26, 9.6), (-26, 10.8)], 0.42, False),
        ([(-12, 7.2), (-14, 8.2), (-16, 9.0)], 0.4, True),
    ):
        rib(m, hull, [(d, v * K) for d, v in path], size, bone, 0.95, snapped)
    settle(m, low, high, hull, HITS)


MODELS = {R + ".damaged": (build, {**ship.MODELS[R][1], "variantOf": R})}
