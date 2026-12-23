"""A floor-standing drip machine: a tall column carries the brewing head over
a round jug, on a rubber base with a steel rail."""

import household_parts
from household_parts import *

USES = household_parts.USES


def machine():
    look = Home("coffee-machine")
    steel = look.new("column.plate", 0xC7CBC7, 0.34, 0.35)
    frame = look.new("frame.plate", 0xDFE1E0, 0.3, 0.3)
    rubber = look.new("rubber.grip", 0x283030, 0.75, custom=bars(0, 0.9, 0, 0.45, 0x181E1E, 0.1), bevel=0.1)
    black = look.new("fitting.dark", 0x282828, 0.45)
    m = Mesh("machine")
    m.box((-11.6, -7.6, 0), (11.6, 7.6, 0.9), look.new("rail.trim", 0x9A9CA0, 0.35, 0.5), 0.3)
    m.box((-10.8, -6.8, 0.6), (10.8, 6.8, 1.35), rubber, 0.2)
    m.box((1.8, -2.5, 1.3), (10, 2.5, 21.4), steel, 0.6)
    # The brewing head hangs clear of the base, with a dark window on both sides.
    m.box((-10, -2.5, 10.9), (-2.4, 2.5, 21.4), frame, 0.6)
    glass = look.new("window.visor", 0x201815, 0.1, bevel=0)
    for back in (False, True):
        s = 1 if back else -1
        pane(m, glass, -9.2, -3.3, 11.8, 20.6, s * 2.54, back=back)
    m.lathe([(9.0, 2.1), (9.6, 2.5), (21.4, 2.5)], look.new("drum.trim", 0xDCDDD8, 0.22, 0.5), axis="z", at=(-0.2, 0, 0), sides=14)
    m.lathe([(10.95, 2.0), (9.4, 1.7), (8.8, 0.7), (7.9, 0.6)], black, axis="z", at=(-5.6, 0, 0), sides=10)
    # A ribbed rubber dome closes the top.
    skin(m, [(outline(10.5, 3.0, 1.2, 21.2, 2), rubber), (outline(10.5, 3.0, 1.2, 22.0, 2), rubber), (outline(9.6, 2.7, 1.2, 23.4, 2), rubber),
             (outline(7.6, 2.0, 1.0, 24.7, 2), rubber), (outline(4.6, 1.0, 0.7, 25.4, 2), rubber)])
    m.cap([m.v(p) for p in outline(10.5, 3.0, 1.2, 21.2, 2)], rubber, flip=True)
    # The jug: a white globe with a dark collar, a lid and a handle.
    jug = look.new("jug.paint", 0xEFEFEF, 0.12)
    m.lathe([(1.3, 1.6), (2.6, 2.6), (4.2, 2.75), (5.6, 2.2), (6.3, 1.7), (6.3, 1.7, black), (7.0, 1.85, black), (7.3, 1.4, black)], jug, axis="z", at=(-5.6, 0, 0), sides=14)
    m.tube([(-7.3, 0, 6.6), (-9.2, 0, 6.4), (-9.4, 0, 4.4), (-8.1, 0, 3.2)], 0.4, black, sides=6)
    finish(m.object())


MODELS = {"coffee-machine": prop(machine, "01F150 08F166", "the object itself, a guess from its place beside an oven")}
