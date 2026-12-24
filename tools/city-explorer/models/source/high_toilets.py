"""Toilets under a high cistern, in three looks: blue, ivory, and white with a
wooden seat and lids. The cream one of the hotel is in toilets.py."""

import sanitary_parts
from sanitary_parts import *

USES = sanitary_parts.USES


WALL = 4.4


def high(name, seat_color, dish_color, tank_color, cap_color, chain_color, wood=False):
    """A white pan under a panelled tank, with a lever and a pull chain. The lid is
    hollow, and its dish has a tone of its own, as in the sprites.

    The sprites fix where the pan stands, but the walls of the maps are 3 deep. So the
    lid stands upright and the tank hangs over it: nothing but the outlet may pass WALL."""
    def build():
        look = Home(name)
        white = look.new("glaze.paint", 0xEFEFEF, 0.15)
        rough = 0.45 if wood else 0.25
        seat, dish = look.new("seat.paint", seat_color, rough), look.new("dish.paint", dish_color, rough)
        tank = look.new("tank.paint", tank_color, 0.2)
        cap = look.new("cap.paint", cap_color, rough)
        chain = look.new("chain.trim", chain_color, 0.3, 0.4, bevel=0)
        pipe = look.new("pipe.plate", 0x9A9A96, 0.3, 0.6, bevel=0)
        water = look.new("water.visor", 0xC3DBEB, 0.05, bevel=0)
        m = Mesh("toilet")
        oval = dict(axis="z", at=(0, -2.3, 0), sides=20, squash=(1, 1.15), caps=False)
        # One skin runs from the flared foot over the rolled rim into the trap.
        m.lathe([(0, 3.05), (0.2, 3.2), (0.5, 3.05), (1.4, 2.45), (2.3, 2.2), (3.4, 2.3), (4.5, 2.75), (5.5, 3.45), (6.3, 4.0), (6.95, 4.35),
                 (7.35, 4.45), (7.55, 4.35), (7.58, 4.05), (7.25, 3.55), (6.6, 3.05), (5.9, 2.6), (5.1, 2.15)], white, flow=1, **oval)
        m.lathe([(5.1, 2.2), (5.1, 0)], water, flow=-1, **oval)
        m.lathe([(7.5, 4.25), (7.58, 4.8), (7.87, 4.95), (8.15, 4.7), (8.3, 4.0), (8.15, 3.45), (7.85, 3.25), (7.6, 3.5)], seat, flow=1, **oval)
        # The outlet bends down behind the pedestal and swells where it meets the floor.
        m.tube([(0, -1.0, 3.0), (0, 1.4, 3.8), (0, 2.8, 3.4), (0, 3.4, 2.1), (0, 3.5, 0)], lambda t: 1.1 + 0.25 * t, white, sides=10, caps=False)
        with moved(m, (0, 2.9, 8.1), (-3, "X"), (0, 0, 5.0)):
            lid = dict(axis="y", sides=20, squash=(1, 1.15), caps=False, flow=1)
            m.lathe([(-0.02, 0), (-0.06, 2.4), (-0.3, 3.3)], dish, **lid)
            m.lathe([(-0.3, 3.3), (-0.38, 3.6), (-0.36, 4.05), (-0.14, 4.3), (0.12, 4.25), (0.36, 3.9), (0.42, 0)], seat, **lid)
        for x in (-1.7, 1.7):
            m.box((x - 0.55, 2.3, 7.3), (x + 0.55, 3.25, 7.8), look.chrome, 0.15)
            m.tube([(x - 0.5, 2.75, 8.2), (x + 0.5, 2.75, 8.2)], 0.36, look.chrome, sides=8)
        # The tank has a raised panel in front and a lid with two steps.
        m.box((-4.3, WALL - 3.3, 21.6), (4.3, WALL, 27.9), tank, 0.5)
        door(m, tank, -3.6, 3.6, 22.5, 26.9, WALL - 3.3, 0.25, 0.2)
        m.box((-4.6, WALL - 3.6, 27.7), (4.6, WALL, 28.7), cap, 0.3)
        m.box((-4.35, WALL - 3.35, 28.6), (4.35, WALL, 29.1), cap, 0.22)
        # The flush pipe drops from a nut and bends into the pan.
        m.lathe([(21.0, 0.6), (21.2, 0.85), (21.7, 0.85)], pipe, axis="z", at=(0, 3.55, 0), sides=6, caps=False)
        m.tube([(0, 3.9, 21.2), (0, 3.9, 8.2), (0, 3.8, 7.0), (0, 3.4, 6.1), (0, 2.7, 5.7), (0, 0.9, 5.7)], 0.5, pipe, sides=8, caps=False)
        m.tube([(4.1, 2.8, 26.4), (4.6, 2.8, 26.4)], 0.5, chain, sides=8)
        m.tube([(4.4, 2.8, 26.4), (6.6, 2.8, 26.5), (7.0, 2.8, 26.2), (7.0, 2.8, 25.7)], 0.24, chain, sides=6)
        pull_chain(m, chain, chain, (7.0, 2.8, 25.8), 14.5)
        finish(m.object())
    return build


MODELS = {
    "blue-high-toilet": prop(high("blue-high-toilet", 0x82CBFF, 0x8AAEDB, 0x758ECF, 0x758ECF, 0x4D8ADB),
                             "01F136 01F137 02F110 02F111 03F96 05F41 07F75 08F24 10F102 10F103 11F51 12F59 14F58 15F125", "back", "tank panel"),
    "ivory-high-toilet": prop(high("ivory-high-toilet", 0xC3C3BB, 0xAEAEA6, 0x9EA69E, 0xA6A69E, 0xB6B6B6), "04F33 04F34 06F68 06F69 15F70 15F71 21F20 23F44", "back", "tank panel"),
    "wooden-high-toilet": prop(high("wooden-high-toilet", 0x967159, 0x654934, 0xDFDFDF, 0x5D3820, 0x8E8E8E, wood=True),
                               "19F60 19F61 30F196 30F197", "back", "tank panel", "surface without its dirt"),
}
