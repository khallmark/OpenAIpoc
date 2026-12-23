"""Two cleaning robots on vacuum feet: one with a domed helmet and two probes,
and an android with a tank on her back. A hose runs from the body to the foot."""

from prop_robot_parts import *

USES = ["prop_robot_parts.py"]
HELMET = {
    "foot": ("plate", 0xE8EAEE, 0.35), "post": ("paint", 0x4D8ADB, 0.35, 0.1), "torso": ("plate", 0xC4CCD8, 0.35, 0.1), "panel": ("dark", 0x2861D3, 0.4), "light": ("glow", 0xDF8ABE),
    "collar": ("trim", 0x7D657D, 0.4), "face": ("plate", 0xDBB68E, 0.5), "glass": ("visor", 0x9AA59E, 0.18, 0.1), "probe": ("trim", 0x82CBFF, 0.3), "hose": ("grip", 0x206171, 0.6),
}
HELMET_TEAL = {**HELMET, "foot": ("plate", 0xDCEBEE, 0.35), "torso": ("plate", 0xB9D6DC, 0.35, 0.1), "panel": ("dark", 0x4D69A6, 0.4), "collar": ("trim", 0x798686, 0.4),
               "face": ("plate", 0xC07FA0, 0.5), "glass": ("visor", 0x5FA9B0, 0.18, 0.1), "hose": ("grip", 0x516979, 0.6)}
TANK = {
    "foot": ("plate", 0xE8EAEE, 0.35), "leg": ("paint", 0xDBC7B6, 0.35), "joint": ("dark", 0x696971, 0.4, 0.2), "torso": ("suit", 0xEFEFEF, 0.4), "skin": ("skin", 0xDBB68E, 0.5),
    "hair": ("suit", 0x924134, 0.55), "sleeve": ("trim", 0x758ECF, 0.4, 0.1), "hose": ("grip", 0x344171, 0.6),
}
TANK_PINK = {**TANK, "foot": ("plate", 0xC7CBC7, 0.35), "leg": ("paint", 0xF5AED8, 0.35), "torso": ("suit", 0xDDE3E8, 0.4), "skin": ("skin", 0xC7928A, 0.5)}


def dome(bot, z):
    """Helmet, face opening and two probes on a collar at height z."""
    bot.turned([(2.4, z), (3, z + 0.4), (3, z + 1.7)], "collar", caps=False)
    bot.visor((0, 0), 3.2, z + 0.4, z + 1.45, "face", reach=34, deep=1)
    bot.turned([(2.8, z + 1.5), (3.35, z + 1.9), (3.25, z + 3), (2.7, z + 4.2), (1.5, z + 5.15), (0, z + 5.55)], "glass", caps=False)
    for s in (-1, 1):
        bot.bar([(s * 3, 0, z + 2), (s * 5.6, 0, z + 2.3)], 0.32, "collar", sides=5)
        bot.bead((s * 6, 0, z + 2.35), 1.05, "probe", 7, 5)


def helmet_cleaner(name, look):
    def run():
        bot = Bot(name, look, squeeze=0.92)
        # The foot reaches forward like a vacuum head.
        bot.loft([[(w * cos(i * TAU / 14), y + d * sin(i * TAU / 14), z) for i in range(14)]
                  for z, w, d, y in ((0, 3.8, 4.5, 0.6), (0.9, 3.9, 4.6, 0.6), (2.6, 2.8, 3.1, 0.3), (4.4, 1.5, 1.5, 0))], "foot", smooth=True, caps=(False, True))
        bot.turned([(1.5, 4.2), (1.75, 7.6), (2.3, 8.3)], "post", sides=8, caps=False)
        bot.turned([(2.2, 8.1), (3.3, 8.7), (3.4, 9.5), (3.05, 9.7), (3.5, 9.95), (3.5, 12.5), (2.3, 13.6)], "torso", squash=(1, 0.9), caps=False)
        bot.pad((-1.7, 2.1, 10.9), (1.7, 3.5, 12.4), "panel", edge=0.2)
        for x in (-0.9, 0, 0.9):
            bot.dial((x, 3.4, 11.6), "y", 1, [(0.36, 0), (0.3, 0.3), (0, 0.35)], "probe" if x else "light", sides=5)
        dome(bot, 13.5)
        for s in (-1, 1):
            bot.bead((s * 3.3, 0, 12.6), 1.2, "torso", 7, 5)
        bot.arm([(-3.4, 0, 12.6), (-5.6, 2.2, 12.3), (-6.4, 5.4, 11.2)], 0.62, "torso", "collar")
        bot.claw((-6.4, 5.3, 11.2), (-0.25, 0.97), 2.4, "torso")
        bot.arm([(3.4, 0, 12.6), (4.8, 0.4, 10), (4.2, 1.8, 7.7)], 0.62, "torso", "collar")
        bot.claw((4.2, 1.7, 7.7), (0, 1), 1.6, "torso")
        bot.bar([(1.6, -2.4, 9.2), (3.4, -4.4, 8.8), (4.4, -5.3, 6.8), (4.1, -5, 4.6), (2.9, -3.6, 2.9), (1.7, -2, 2.2)], 0.62, "hose", sides=6)
        bot.finish()
    return run


def tank_cleaner(name, look):
    def run():
        bot = Bot(name, look, squeeze=0.99)

        def foot(z, w, back, front):
            return [(-w + 0.4, back, z), (w - 0.4, back, z), (w, back + 0.4, z), (w * 0.85, front, z), (-w * 0.85, front, z), (-w, back + 0.4, z)]

        bot.loft([foot(0, 3.9, -3.4, 4.6), foot(0.8, 3.9, -3.4, 4.5), foot(1.9, 2.9, -2.7, 2.8), foot(3, 1.9, -1.9, 1.7)], "foot", caps=(False, True))
        bot.turned([(1.9, 2.9), (1.9, 3.3), (1.9, 3.3), (1.55, 3.4), (1.55, 8.9)], "leg", sides=8, caps=False)
        bot.turned([(1.6, 8.8), (2.3, 9.2), (2.2, 10), (1.7, 10.8)], "joint", sides=8, caps=False)
        bot.turned([(1.6, 10.6), (2.8, 12.5), (2.8, 13.4), (0.9, 14.4)], "torso", squash=(1, 0.8), caps=False)
        for s in (-1, 1):
            bot.bead((s * 1.15, 1.3, 12.6), 1.35, "torso")
            bot.bead((s * 2.9, 0, 13.4), 1.05, "torso", 7, 5)
        human_head(bot, 14.2, 17.8, ((0.2, 1.7, -0.3), (0.44, 2.1, -0.2), (0.72, 2.2, 0.7), (0.92, 1.85, 1.3), (1.07, 1.0, 0.7)), "joint")
        # Tank with a white cap, on two brackets.
        bot.turned([(0, 8.6), (1.5, 8.75), (2.1, 9.3), (2.1, 15.2)], "leg", at=(0.6, -5), caps=False)
        bot.turned([(2.1, 15.1), (2.25, 15.3), (2.1, 16.4), (1.3, 17.4), (0, 17.75)], "torso", at=(0.6, -5), caps=False)
        for z in (10.3, 13.2):
            bot.block((-0.6, -3.6, z), (1.4, -1.1, z + 0.6), "joint")
        bot.arm([(-3, 0, 13.3), (-3.9, 0.6, 10.8), (-6, 5.2, 10.1)], 0.48, "sleeve", "joint")
        bot.claw((-6, 5.1, 10.1), (-0.35, 0.94), 2.4, "skin")
        bot.arm([(3, 0, 13.3), (4, -0.2, 10.9), (3.3, 1.8, 9.2)], 0.48, "sleeve", "joint")
        bot.claw((3.3, 1.7, 9.2), (0, 1), 1.5, "skin")
        bot.bar([(0.9, -5, 8.9), (1.6, -5.4, 7.4), (2, -5.4, 5), (1.8, -4.3, 2.9), (1.2, -2.5, 1.8)], 0.5, "hose", sides=6)
        bot.finish()
    return run


MODELS = {
    "helmet-cleaner": prop(helmet_cleaner("helmet-cleaner", HELMET), ["15F119", "50F114"], "rear of the robot"),
    "helmet-cleaner-teal": prop(helmet_cleaner("helmet-cleaner-teal", HELMET_TEAL), ["35F9"], "rear of the robot"),
    "tank-cleaner": prop(tank_cleaner("tank-cleaner", TANK), ["14F97", "15F108"], "rear of the robot", "how the tank is held"),
    "tank-cleaner-pink": prop(tank_cleaner("tank-cleaner-pink", TANK_PINK), ["50F119"], "rear of the robot", "how the tank is held"),
}
