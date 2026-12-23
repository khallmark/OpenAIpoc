"""Toilets: a cream one under a high cistern, a low one with its tank on the
pan, and the base's bronze one under a strapped steel drum."""

import sanitary_parts
from sanitary_parts import *

USES = sanitary_parts.USES


def cream():
    look = Home("cream-high-toilet")
    white = look.new("glaze.paint", 0xEFEFEF, 0.15)
    seat = look.new("seat.paint", 0xDDDC9C, 0.3)
    pipe = look.new("pipe.dark", 0x3A3028, 0.4, 0.4, bevel=0)
    chain = look.new("chain.trim", 0x516979, 0.3, 0.6, bevel=0)
    m = Mesh("toilet")
    pan(m, white, seat, look.chrome, look.new("water.visor", 0xC3DBEB, 0.05, bevel=0))
    m.box((-4.4, 4.0, 21.4), (4.4, 7.4, 27.7), white, 0)
    m.box((-4.7, 3.7, 27.4), (4.7, 7.5, 28.9), white, 0)
    m.tube([(0, 5.9, 21.6), (0, 5.9, 7.2), (0, 4.6, 5.8), (0, 1.9, 5.8)], 0.5, pipe, sides=6, caps=False)
    m.tube([(4.2, 5.8, 26.4), (6.6, 5.8, 26.5), (7.1, 5.8, 25.9)], 0.28, chain, sides=5)
    pull_chain(m, chain, chain, (7.1, 5.8, 26.0))
    finish(m.object())


def low(name, china, seat_color, tank_color, cap_color, lever):
    def build():
        look = Home(name)
        glaze = look.new("glaze.paint", china, 0.16)
        tank = look.new("tank.paint", tank_color, 0.3)
        metal = look.new("lever.trim", lever, 0.25, 0.6, bevel=0)
        m = Mesh("toilet")
        pan(m, glaze, look.new("seat.paint", seat_color, 0.3), metal, look.new("water.visor", 0xC3DBEB, 0.05, bevel=0), wide=1.15, tall=1.15, sides=12, hinges=False)
        m.box((-2.2, 3.9, 4.9), (2.2, 8.3, 10.6), glaze, 0)
        ring = lambda w, d, z: outline(w, d, 1.0, z, 1, (0, 7.9))
        skin(m, [(ring(4.7, 2.0, 9.8), tank), (ring(5.4, 2.4, 19.7), tank)], close=False)
        m.cap([m.v(p) for p in ring(4.7, 2.0, 9.8)], tank, flip=True)
        cap = look.new("cap.paint", cap_color, 0.3)
        skin(m, [(ring(5.8, 2.75, 19.7), cap), (ring(5.8, 2.75, 20.7), cap), (ring(5.2, 2.2, 21.5), cap)])
        m.tube([(3.9, 5.6, 18.1), (3.7, 4.7, 18.0), (1.7, 4.6, 17.4)], lambda t: 0.5 - 0.18 * t, metal, sides=4)
        finish(m.object())
    return build


def drum(name, side, chained):
    def build():
        look = Home(name)
        bronze = look.new("pan.plate", 0x6E6A58, 0.35, 0.4)
        lid = look.new("seat.plate", 0x495559, 0.35, 0.3)
        steel = look.new("drum.plate", 0x59829A, 0.3, 0.45)
        band = look.new("strap.trim", 0xCFBAA6, 0.4, 0.2)
        paper = look.new("roll.suit", 0xEAE6D2, 0.9, bevel=0)
        core = look.new("core.dark", 0x514941, 0.8, bevel=0)
        m = Mesh("toilet")
        with moved(m, (0, -0.6, 0)):
            pan(m, bronze, lid, band, look.new("water.visor", 0x5A5444, 0.08, bevel=0), wide=1.35, tall=1.25)
        # The drum lies on its side over the pan, held by four straps.
        c, r = (0, 4.4, 24.6), 3.5
        m.lathe([(-10, 0), (-9.9, 2.0), (-9.4, 3.0), (-8.8, r), (8.8, r), (9.4, 3.0), (9.9, 2.0), (10, 0)], steel, axis="x", at=c, sides=14, caps=False)
        for x in (-8.3, -2.9, 2.9, 8.3):
            m.lathe([(x - 0.55, r), (x - 0.45, r + 0.26), (x + 0.45, r + 0.26), (x + 0.55, r)], band, axis="x", at=c, sides=14, caps=False)
        pipe = look.new("pipe.plate", 0x6D6D66, 0.35, 0.5, bevel=0)
        for x in (-1.6, 1.6):
            m.tube([(x, 6.2, 22), (x, 6.2, 8.4), (x * 0.6, 5.0, 6.4)], 0.45, pipe, sides=6, caps=False)
        if chained:
            pull_chain(m, pipe, band, (side * 9.6, 4.4, 22.4), 14)
        # Two spare paper rolls; one lies on its side.
        spool = [(0, 1.9), (0.15, 2.05), (4.5, 2.05), (4.7, 1.9), (4.7, 0.8), (4.7, 0.8, core), (3.4, 0.75, core)]
        m.lathe(spool, paper, axis="z", at=(side * 9.2, 1.6, 0), sides=12)
        m.lathe([(p[0] - 2.35, *p[1:]) for p in spool], paper, axis="x", at=(side * 8.6, -2.6, 2.05), sides=12)
        finish(m.object())
    return build


MODELS = {
    "cream-high-toilet": prop(cream, "35F17 35F18", "back"),
    "tan-low-toilet": prop(low("tan-low-toilet", 0xEFEFEF, 0xCFAA5D, 0xCFAA5D, 0xDBB68E, 0xB6B6B6), "14F108 15F111", "back"),
    "drab-low-toilet": prop(low("drab-low-toilet", 0xDBC7B6, 0xCFBAA6, 0xCFBAA6, 0xDBC7B6, 0x717171), "28F195", "back", "surface without its dirt"),
    # The two sprites are mirror images, and only one shows a chain.
    "drum-toilet": prop(drum("drum-toilet", -1, True), "37F192", "back"),
    "drum-toilet-unchained": prop(drum("drum-toilet-unchained", 1, False), "37F193", "back"),
}
