"""Fridges and cookers of the two flat kitchens, one blue and one tan."""

import household_parts
from household_parts import *

USES = household_parts.USES
BLUE, TAN = 0x8AAEDB, 0xCFAA5D


def condenser(m, look, w, d, z0, z1):
    """The coil and the compressor grille on a fridge's back."""
    pane(m, look.new("coil.dark", 0x55585E, 0.6, 0.2, custom=bars(2, 1.9, 0, 0.5, 0x25272B)), -w, w, z0, z1, d + 0.04, back=True)


def blue_fridge():
    look = Home("blue-fridge")
    blue = look.new("enamel.paint", BLUE, 0.3)
    seal = look.new("seal.grip", 0x206171, 0.5)
    m = Mesh("fridge")
    # The foot slopes in under the case.
    skin(m, [(outline(4.1, 6.7, 1.0, 0, 2), look.new("foot.paint", 0x809FD6, 0.4)), (outline(5, 7.6, 1.4, 4.2, 2), look.new("foot.paint", 0x809FD6, 0.4))], close=False)
    case(m, blue, 5, 7.6, 4.2, 26.2, 1.4, 1.5)
    pane(m, seal, -4.6, 4.6, 4.9, 24.3, -7.64)
    door(m, blue, -4.3, 4.3, 5.3, 23.9, -7.6, 1.0, 0.45)
    handle(m, look.brass, (-3.0, 11.6), (-3.0, 19.4), -8.5, 0.9, 0.42)
    m.box((0.2, -8.95, 20.2), (3.3, -8.4, 21.9), look.brass, 0)
    condenser(m, look, 3.8, 7.6, 5.2, 22)
    finish(m.object())


def tan_fridge():
    look = Home("tan-fridge")
    tan = look.new("enamel.paint", TAN, 0.32)
    seal = look.new("seal.dark", 0x65381C, 0.6)
    m = Mesh("fridge")
    for x in (-1, 1):
        for y in (-1, 1):
            m.lathe([(0, 0.6), (3.2, 0.95)], tan, axis="z", at=(x * 5.7, y * 4.3, 0), sides=4, caps=False)
    case(m, tan, 7, 5.6, 2.9, 27.8, 1.3, 1.6)
    pane(m, seal, -6.6, 6.6, 3.5, 26.1, -5.64)
    door(m, tan, -6.8, 6.8, 3.3, 16.0, -5.6, 1.1, 0.5)
    door(m, tan, -6.8, 6.8, 16.8, 26.3, -5.6, 1.1, 0.5)
    handle(m, look.chrome, (-5.2, 9.2), (-5.2, 14.8), -6.6, 0.95)
    handle(m, look.chrome, (-5.2, 19.6), (-5.2, 24.6), -6.6, 0.95)
    for x in (0.6, 3.4):
        m.lathe([(-6.6, 0.85), (-7.2, 0.6)], look.chrome, axis="y", at=(x, 0, 21.8), sides=5)
    condenser(m, look, 5.4, 5.6, 4.2, 23)
    finish(m.object())


def body(m, mat, plinth, w, d, h, foot):
    m.box((0.7 - w, 0.7 - d, 0), (w - 0.7, d - 0.7, foot + 0.2), plinth, 0)
    m.box((-w, -d, foot), (w, d, h - 1.0), mat, 0)


def blue_cooker():
    look = Home("blue-cooker")
    blue = look.new("enamel.paint", BLUE, 0.3)
    white = look.new("panel.paint", 0xEFEFEF, 0.18)
    w, d, h, at = 7, 6.4, 14.7, 3.15
    hob = look.new("hob.paint", 0xEFEFEF, 0.18, custom=burners(at, at * 0.92, 2.3, 0xBA6128))
    m = Mesh("cooker")
    body(m, blue, look.new("plinth.dark", 0x181818, 0.6), w, d, h, 1.8)
    m.box((-w - 0.2, -d - 0.2, h - 1.15), (w + 0.2, d + 0.2, h - 0.15), look.new("edge.paint", 0x758ECF, 0.3), 0)
    m.box((0.6 - w, 0.6 - d, h - 0.4), (w - 0.6, d - 0.6, h + 0.1), hob, 0)
    door(m, white, 0.5 - w, w - 0.5, 11.2, 13.4, -d, 0.25, 0.1)
    for i in range(4):
        m.lathe([(-d - 0.2, 0.75), (-d - 0.85, 0.6)], look.new("knob.paint", 0xBA6128, 0.35), axis="y", at=(-4.8 + i * 3.2, 0, 12.3), sides=5)
    door(m, blue, 0.5 - w, w - 0.5, 2.5, 10.7, -d, 0.8, 0.35)
    handle(m, look.brass, (-5.4, 9.2), (0.2, 9.2), -d - 0.7, 0.95, 0.4)
    finish(m.object())


def tan_cooker():
    look = Home("tan-cooker")
    tan = look.new("enamel.paint", TAN, 0.32)
    w, d, h, at = 7.3, 6.7, 14.4, 3.3
    m = Mesh("cooker")
    body(m, tan, look.new("plinth.dark", 0x65381C, 0.6), w, d, h, 1.0)
    m.box((-w - 0.2, -d - 0.2, h - 1.15), (w + 0.2, d + 0.2, h - 0.15), look.new("rim.trim", 0xE4E6E8, 0.25, 0.2), 0)
    # A pale ring and a hub mark each burner on the blue glass.
    glass = look.new("hob.paint", 0x758ECF, 0.14, custom=burners(at, at * 0.95, 0, 0xE4E6E8, inks=((-1, 0.8), (1.75, 2.45))))
    m.box((0.5 - w, 0.5 - d, h - 0.4), (w - 0.5, d - 0.5, h + 0.1), glass, 0)
    vents = look.new("vent.paint", TAN, 0.35, custom=bars(0, 1.6, -6.4, 0.5, 0x2A1810, 0.4, 10.7, 12.7))
    pane(m, vents, -6.4, 6.4, 10.4, 13.0, -d - 0.04)
    door(m, tan, 0.25 - w, w - 0.25, 1.4, 10.0, -d, 0.8, 0.4)
    handle(m, look.chrome, (-5.4, 3.6), (-5.4, 8.6), -d - 0.7, 0.95)
    finish(m.object())


MODELS = {
    "blue-fridge": prop(blue_fridge, "14F53 15F120 50F115", "back", "colour of the door in full light"),
    "tan-fridge": prop(tan_fridge, "14F102 14F103 15F104 15F105", "back"),
    "blue-cooker": prop(blue_cooker, "14F54 14F55 15F121 15F122", "back"),
    "tan-cooker": prop(tan_cooker, "14F104 14F105 15F106", "back"),
}
