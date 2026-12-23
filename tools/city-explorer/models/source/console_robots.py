"""Robots at a console: a long keel with a tray in front and a white hood that
rises to a black knob. One robot has a domed helmet, the other is an android
with a woman's head. scenery.js draws the same machines on the assembly line."""

from prop_robot_parts import *
from cleaning_robots import dome

USES = ["prop_robot_parts.py", "cleaning_robots.py"]
CENTER = (0, 3.3)
DOMED = {
    "keel": ("paint", 0x6A86C8, 0.35, 0.15), "hood": ("plate", 0xEFEFEF, 0.35), "panel": ("dark", 0x3D5588, 0.45), "key": ("trim", 0xA9C4E4, 0.4), "light": ("glow", 0xDF8ABE),
    "knob": ("grip", 0x20201F, 0.3), "suit": ("paint", 0x5C80C0, 0.4, 0.1), "sleeve": ("paint", 0xB9CFEA, 0.35, 0.1),
    "glass": ("visor", 0xA2AEAE, 0.18, 0.1), "collar": ("trim", 0x7D657D, 0.4), "face": ("plate", 0xDBB68E, 0.5), "probe": ("trim", 0x82CBFF, 0.3),
}
HUMAN = {
    "keel": ("plate", 0xCFBAA6, 0.4), "tray": ("paint", 0x758ECF, 0.35, 0.1), "hood": ("plate", 0xEFEFEF, 0.35), "panel": ("dark", 0x654934, 0.5), "key": ("trim", 0xCFAA5D, 0.4),
    "light": ("glow", 0xBE8651), "knob": ("grip", 0x20201F, 0.3), "suit": ("suit", 0xA67961, 0.5), "sleeve": ("suit", 0xDCDCDC, 0.4),
    "joint": ("dark", 0x516979, 0.4), "skin": ("skin", 0xDBB68E, 0.5), "hair": ("suit", 0x924134, 0.55),
}


def machine(bot, tray):
    # Keel from the turned-up tail to the toe under the tray.
    keel = ((-7.6, 0.5, 2.3, 3), (-6.2, 1, 1.2, 2.7), (-4, 1.9, 0, 2.6), (2.5, 2, 0, 2.4), (6, 1.3, 0, 1.9), (8.5, 1.1, 0, 1.7))
    bot.loft([[(-w, y, z), (w, y, z), (w, y, Z - 0.4), (w - 0.35, y, Z), (-w + 0.35, y, Z), (-w, y, Z - 0.4)] for y, w, z, Z in keel], "keel")
    toe = ((7.4, 1.2, 1.7), (8.8, 2.1, 1.9), (11.5, 2.5, 1.4), (13.6, 2, 0.8), (14.2, 1.2, 0.5))
    bot.loft([[(-w, y, 0), (w, y, 0), (w, y, Z * 0.5), (w * 0.6, y, Z), (-w * 0.6, y, Z), (-w, y, Z * 0.5)] for y, w, Z in toe], "hood")
    post = ((1.3, 1.4, 8, 1), (1, 1.1, 8.2, 2.4), (1.5, 1.5, 8.4, 3.4), (4, 2.6, 8.4, 3.9))
    bot.loft([[(-w, y - d, z), (w, y - d, z), (w, y + d, z), (-w, y + d, z)] for w, d, y, z in post], "keel")
    bot.loft([[(-9.9 + e, 4.7 + e, z), (9.9 - e, 4.7 + e, z), (9.9 - e, 12 - e, z), (-9.9 + e, 12 - e, z)] for z, e in ((3.7, 0.3), (3.9, 0), (5.2, 0), (5.4, 0.3))], tray)
    # The hood, with its controls on the face away from the robot.
    hood = ((5.4, 9.4, 5.2, 11.5), (12.2, 0.9, 8.2, 9.8), (12.6, 0.6, 8.5, 9.5))
    bot.loft([[(-w, y, z), (w, y, z), (w, Y, z), (-w, Y, z)] for z, w, y, Y in hood], "hood", caps=(False, True))

    def slab(x, z, X, Z, squeeze, out, ink):
        face = lambda o: [(a, 11.5 - (h - 5.4) * 0.25 + o, h) for a, h in ((x, z), (X, z), (X - squeeze, Z), (x + squeeze, Z))]
        bot.loft([face(-0.1), face(out)], ink, caps=(False, True))

    slab(-5, 6.2, 5, 8.6, 1.5, 0.15, "panel")
    for z, n in ((6.55, 3), (7.55, 2)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2.2
            slab(x - 0.7, z, x + 0.7, z + 0.6, 0, 0.4, "key" if (i + n) % 4 else "light")
    bot.bar([(0, 9, 12.4), (0, 9, 13.4)], 0.45, "knob", sides=5)
    bot.bead((0, 9, 14), 1.5, "knob")


def limbs(bot, x, h, sleeve, joint, hand):
    """One hand on the knob, the other at the waist."""
    for s in (-1, 1):
        bot.bead((s * x, 0, h), 1.2, sleeve, 7, 5)
    bot.arm([(-x, 0, h), (-x - 1.6, 2.6, h - 1), (-1.6, 7.4, 13.6)], 0.62, sleeve, joint)
    bot.bead((-1.3, 8, 13.9), 0.85, hand, 6, 4)
    bot.arm([(x, 0, h), (x + 1.7, 0.6, h - 3), (x + 0.7, 3.4, h - 4.4)], 0.62, sleeve, joint)
    bot.bead((x + 0.6, 3.8, h - 4.5), 0.85, hand, 6, 4)


def domed(name, mirrored):
    def run():
        bot = Bot(name, DOMED, squeeze=0.93, mirrored=mirrored, at=CENTER)
        machine(bot, "keel")
        bot.turned([(3.1, 2.3), (3.3, 2.8), (2.6, 7.6)], "suit", squash=(1, 0.85), caps=False)
        bot.turned([(2.5, 7.3), (3.1, 7.7), (2.4, 8.2)], "key", squash=(1, 0.85), caps=False)
        bot.turned([(2.6, 7.9), (3.4, 9), (3.6, 11), (3.2, 12.7), (2.3, 13.4)], "suit", squash=(1, 0.85), caps=False)
        # Two pale plates cross the front, below a panel.
        for z in (8.9, 10):
            bot.pad((-2.1, 1.8, z), (2.1, 3.35, z + 0.75), "hood", edge=0.2)
        bot.pad((-1.6, 1.8, 11.1), (1.6, 3.3, 12.3), "panel", edge=0.2)
        dome(bot, 13.3)
        limbs(bot, 3.5, 12.3, "sleeve", "suit", "hood")
        bot.finish()
    return run


def human(name, mirrored):
    def run():
        bot = Bot(name, HUMAN, squeeze=0.94, mirrored=mirrored, at=CENTER)
        machine(bot, "tray")
        bot.turned([(3.1, 2.3), (3.3, 2.8), (2.6, 7.6)], "suit", squash=(1, 0.85), caps=False)
        bot.turned([(2.5, 7.3), (3, 7.7), (2.2, 8.2)], "key", squash=(1, 0.85), caps=False)
        bot.turned([(2.3, 7.9), (2, 9.2), (2.8, 11.6), (2.9, 13), (0.9, 14)], "sleeve", squash=(1, 0.75), caps=False)
        for s in (-1, 1):
            bot.bead((s * 1.2, 1.25, 11.9), 1.3, "sleeve")
        human_head(bot, 14.1, 18, ((0.12, 1.75, -0.3), (0.44, 2.15, -0.1), (0.74, 2.25, 0.7), (0.93, 1.9, 1.3), (1.09, 1.0, 0.7)), "panel")
        bot.bead((0, -1.9, 17), 1.1, "hair", 6, 4)
        limbs(bot, 2.9, 12.7, "sleeve", "joint", "skin")
        bot.finish()
    return run


HIDDEN = ("rear of the robot", "far side of the tray", "controls on the hood")
MODELS = {
    "domed-console-robot": prop(domed("domed-console-robot", False), ["14F62", "15F115"], *HIDDEN),
    "domed-console-robot-mirrored": prop(domed("domed-console-robot-mirrored", True), ["14F63"], *HIDDEN),
    "console-android": prop(human("console-android", False), ["14F99"], *HIDDEN),
    "console-android-mirrored": prop(human("console-android-mirrored", True), ["14F106", "15F109"], *HIDDEN),
}
