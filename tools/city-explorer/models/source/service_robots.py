"""Service robots of the Appliances and Robot Factories. A teal android and a pink
one with a woman's head each clean with a tank on the back or stand at a console.
Sprites 21F43 to 21F49. 21F46 and 21F50 are the pink tank cleaner and the helmet
cleaner of cleaning_robots.py."""

from prop_robot_parts import *
from cleaning_robots import TANK_PINK
from console_robots import machine

USES = ["prop_robot_parts.py", "cleaning_robots.py", "console_robots.py"]
CENTER = (0, 2.6)
ANDROID = {
    "skull": ("plate", 0x35A48E, 0.3, 0.15), "brow": ("plate", 0xDDE6E6, 0.3, 0.1), "eyes": ("visor", 0x123C40, 0.2), "torso": ("plate", 0xE6E8EC, 0.35, 0.05),
    "waist": ("trim", 0x4C8A78, 0.45, 0.1), "sleeve": ("trim", 0xBFC4D0, 0.4, 0.1), "joint": ("dark", 0x5E7486, 0.4, 0.2), "hand": ("trim", 0xD6DADC, 0.35, 0.1),
}
TANK_TEAL = {
    **ANDROID, "foot": ("plate", 0xD3D9DF, 0.35), "leg": ("paint", 0x12907A, 0.35), "stripe": ("paint", 0x349251, 0.4), "pack": ("paint", 0x26A08C, 0.35), "hose": ("grip", 0x344171, 0.6),
}
CONSOLE_TEAL = {
    **ANDROID, "keel": ("paint", 0x3F68AE, 0.35, 0.15), "tray": ("paint", 0x6A86C8, 0.35, 0.1), "rail": ("trim", 0x5FB5A8, 0.35, 0.1), "hood": ("plate", 0xF1F3F6, 0.35),
    "panel": ("dark", 0x3D5588, 0.45), "key": ("trim", 0xA9C4E4, 0.4), "light": ("glow", 0xDF8ABE), "knob": ("grip", 0x20201F, 0.3), "bar": ("trim", 0xD6DADC, 0.35, 0.2),
    "skirt": ("paint", 0x4468B0, 0.4, 0.1), "apron": ("paint", 0x7E98D4, 0.4, 0.1), "rim": ("paint", 0x35A48E, 0.4), "boss": ("paint", 0x3C9A5E, 0.4), "belt": ("paint", 0x18C414, 0.4),
}
CONSOLE_PINK = {
    "keel": ("paint", 0xD59DB4, 0.35, 0.05), "tray": ("paint", 0x71889C, 0.35, 0.1), "rail": ("trim", 0xE6D9C4, 0.35, 0.1), "hood": ("plate", 0xEEF2F6, 0.35),
    "panel": ("dark", 0x4B4246, 0.5), "key": ("trim", 0xE7E0BC, 0.4), "light": ("glow", 0xDF8ABE), "knob": ("grip", 0x6B6766, 0.3), "bar": ("trim", 0xD6DADC, 0.35, 0.2),
    "skirt": ("paint", 0xF2A0D2, 0.4), "apron": ("dark", 0x51555A, 0.45), "rim": ("trim", 0xC7A0B4, 0.4), "boss": ("paint", 0xFFB9E2, 0.4), "belt": ("trim", 0x7D657D, 0.45),
    "torso": ("suit", 0xE6E6E8, 0.4), "sleeve": ("trim", 0xC9C6CC, 0.4, 0.1), "joint": ("dark", 0x516979, 0.4), "hand": ("skin", 0xDBB68E, 0.5), "skin": ("skin", 0xDBB68E, 0.5), "hair": ("suit", 0x924134, 0.55),
}
# The sprites that face right show a colored front on the hood. Those that face left
# show it white, and the pink robot has a gray skirt and a pink peak on the hood.
TEAL_FRONT = {**CONSOLE_TEAL, "front": ("paint", 0x4A70B4, 0.4, 0.1)}
PINK_FRONT = {**CONSOLE_PINK, "front": ("dark", 0x55545A, 0.45)}
CONSOLE_GRAY = {**CONSOLE_PINK, "skirt": ("paint", 0x6F656B, 0.45), "apron": ("dark", 0x565A5C, 0.45), "peak": ("paint", 0xFFB0DE, 0.4)}


def android_head(bot, neck, crown):
    """A bald metal head: pale brow, a dark band for the eyes and flat ears."""
    z = lambda t: neck + (crown - neck) * t
    bot.turned([(0.95, z(-0.1)), (0.9, z(0.2))], "joint", sides=8, caps=False)
    bot.turned([(0, z(0.08)), (1.2, z(0.12)), (1.75, z(0.3)), (1.95, z(0.5)), (1.95, z(0.68)), (1.55, z(0.86)), (0.85, z(0.97)), (0, z(1))], "skull", sides=14, squash=(1, 1.1), caps=False)
    bot.visor((0, 0), 2.02, z(0.44), z(0.58), "eyes", reach=72, deep=1.12)
    rows = []
    for i in range(7):
        a = math.radians(90 + 24 * (i - 3))
        rows.append([(q * cos(a), 1.1 * q * sin(a), z(t)) for q, t in ((1.6, 0.62), (2.05, 0.62), (2.02, 0.72), (1.66, 0.88), (1.1, 0.97), (0.8, 0.9))])
    bot.loft(rows, "brow")
    for s in (-1, 1):
        bot.dial((s * 1.8, 0, z(0.5)), "x", s, [(0.6, 0), (0.6, 0.3), (0.35, 0.45), (0, 0.45)], "joint", sides=8, caps=False)


def woman_head(bot, neck, crown):
    human_head(bot, neck, crown, ((0.2, 1.7, -0.3), (0.44, 2.1, -0.2), (0.72, 2.2, 0.7), (0.92, 1.85, 1.3), (1.07, 1.0, 0.7)), "joint")


def tank_robot(name, look, mirrored=False):
    """The tank cleaner of cleaning_robots.py, its lower hand held out in front."""
    teal = "skull" in look
    pack, hand = ("pack", "hand") if teal else ("leg", "skin")
    # The teal robot carries its tank farther out.
    x, y = (1.3, -5.9) if teal else (0.6, -5)

    def run():
        bot = Bot(name, look, squeeze=0.99, mirrored=mirrored)

        def foot(z, w, back, front):
            return [(-w + 0.4, back, z), (w - 0.4, back, z), (w, back + 0.4, z), (w * 0.85, front, z), (-w * 0.85, front, z), (-w, back + 0.4, z)]

        bot.loft([foot(0, 3.9, -3.4, 4.6), foot(0.8, 3.9, -3.4, 4.5), foot(1.9, 2.9, -2.7, 2.8), foot(3, 1.9, -1.9, 1.7)], "foot", caps=(False, True))
        bot.turned([(1.9, 2.9), (1.9, 3.3), (1.55, 3.4), (1.55, 8.9)], "leg", sides=10, caps=False)
        bot.turned([(1.6, 8.8), (2.3, 9.2), (2.2, 10), (1.7, 10.8)], "waist" if teal else "joint", sides=10, caps=False)
        if teal:
            bot.visor((0, 0), 1.7, 3.6, 8.7, "stripe", reach=24, deep=1)
            bot.turned([(1.6, 10.6), (2.5, 11.3), (3, 12.6), (2.8, 13.5), (1.8, 14.2), (0.9, 14.4)], "torso", sides=14, squash=(1, 0.85), caps=False)
            android_head(bot, 14.4, 17.8)
        else:
            bot.turned([(1.6, 10.6), (2.8, 12.5), (2.8, 13.4), (0.9, 14.4)], "torso", squash=(1, 0.8), caps=False)
            for s in (-1, 1):
                bot.bead((s * 1.15, 1.3, 12.6), 1.35, "torso")
            woman_head(bot, 14.2, 17.8)
        for s in (-1, 1):
            bot.bead((s * 2.9, 0, 13.4), 1.05, "torso", 8, 5)
        # Tank with a white cap, on two brackets.
        bot.turned([(0, 8.6), (1.5, 8.75), (2.1, 9.3), (2.1, 15.2)], pack, at=(x, y), sides=12, caps=False)
        bot.turned([(2.1, 15.1), (2.25, 15.3), (2.1, 16.4), (1.3, 17.4), (0, 17.75)], "torso", at=(x, y), sides=12, caps=False)
        for z in (10.3, 13.2):
            bot.block((x - 1.2, y + 1.4, z), (x + 0.8, -1.1, z + 0.6), "joint")
        bot.arm([(-3, 0, 13.3), (-3.9, 0.6, 10.6), (-6, 5.8, 10)], 0.48, "sleeve", "joint")
        bot.claw((-6, 5.7, 10), (-0.3, 0.95), 2.4, hand)
        bot.arm([(3, 0, 13.3), (4.2, -0.6, 9.3), (2.4, 4, 8)], 0.48, "sleeve", "joint")
        bot.claw((2.4, 3.9, 8), (-0.35, 0.94), 2, hand)
        bot.bar([(x + 0.3, y, 8.9), (x + 1, y - 0.4, 7.4), (2, -5.4, 5), (1.8, -4.3, 2.9), (1.2, -2.5, 1.8)], 0.5, "hose", sides=6)
        bot.finish()
    return run


def console_robot(name, look, mirrored=False):
    """An android in a flared stand on the keel of console_robots.py."""
    teal = "skull" in look

    def run():
        bot = Bot(name, look, squeeze=1.02, scale=0.95, mirrored=mirrored, at=CENTER)
        machine(bot, "tray")
        # The tail sweeps up past the keel, and a pale rail follows both edges.
        bot.loft([[(-w, y, z), (w, y, z), (w, y, Z), (-w, y, Z)] for y, w, z, Z in ((-9, 0.25, 3.1, 3.4), (-7.4, 0.65, 2.1, 3.12), (-6, 1.15, 1.2, 2.8))], "rail")
        for s in (-1, 1):
            bot.rod([(s * 1.1, -6.1, 2.6), (s * 1.9, -4, 2.4), (s * 2, 2.5, 2.2), (s * 1.35, 6, 1.7)], [0.3, 0.3, 0.3, 0.2], "rail", sides=5)
        # The tray is the rim of a hull that narrows toward the keel.
        bot.loft([[(-w, y, z), (w, y, z), (w, Y, z), (-w, Y, z)] for z, w, y, Y in ((2.1, 3.6, 5.6, 9), (3.9, 9.5, 5, 11.7))], "tray")
        if "front" in look:
            bot.loft([[(-w, y - 0.3, z), (w, y - 0.3, z), (w, y + 0.08, z), (-w, y + 0.08, z)] for z, w, y in ((5.6, 8.6, 11.45), (11.2, 1.7, 10.05))], "front")
        if "peak" in look:
            bot.loft([[(-w, y, z), (w, y, z), (w, Y, z), (-w, Y, z)] for z, w, y, Y in ((10.3, 3.42, 7.27, 10.38), (12.2, 1.02, 8.1, 9.9), (12.68, 0.68, 8.42, 9.58))], "peak")
        bot.bar([(-4.7, 9, 12.9), (4.7, 9, 12.9)], 0.3, "bar", caps=True)

        bot.turned([(3.2, 2.3), (3.4, 2.8), (2.9, 6), (3, 8.4)], "skirt", sides=14, squash=(1, 0.85), caps=False)
        bot.visor((0, 0), 3.55, 2.9, 8.2, "apron", reach=36, deep=0.86)
        bot.turned([(2.9, 8.2), (3.4, 8.4), (3.3, 8.9), (1.5, 9.25)], "rim", sides=14, squash=(1, 0.85), caps=False)
        for s in (-1, 1):
            bot.dial((s * 2.5, 0.2, 6), "x", s, [(1.75, 0), (1.75, 0.75), (1.3, 1.1), (0, 1.15)], "boss", sides=12, caps=False)
        bot.turned([(2.1, 9), (1.75, 10), (1.9, 10.9)], "waist" if teal else "torso", sides=12, squash=(1, 0.8), caps=False)
        bot.turned([(1.6, 10.8), (2.25, 10.95), (2.25, 11.5), (1.6, 11.65)], "belt", sides=12, squash=(1, 0.82), caps=False)
        if teal:
            bot.turned([(1.9, 11.5), (2.7, 12.3), (3, 13.4), (2.6, 14.3), (0.9, 14.9)], "skull", sides=14, squash=(1, 0.8), caps=False)
            bot.visor((0, 0), 3.15, 12, 14.2, "torso", reach=44, deep=0.82)
            android_head(bot, 14.9, 18.3)
        else:
            bot.turned([(1.9, 11.5), (2.7, 12.6), (2.8, 13.6), (0.9, 14.6)], "torso", sides=12, squash=(1, 0.78), caps=False)
            for s in (-1, 1):
                bot.bead((s * 1.15, 1.25, 12.8), 1.3, "torso")
            woman_head(bot, 14.6, 18.2)
        # One hand on the knob. The other arm hangs down to the boss at the hip.
        x, h = 3.1, 13.6
        for s in (-1, 1):
            bot.bead((s * x, 0, h), 1.15, "skull" if teal else "torso", 8, 5)
        bot.arm([(-x, 0, h), (-x - 1.5, 2.8, h - 1), (-1.5, 7.5, 13.7)], 0.55, "sleeve", "joint")
        bot.bead((-1.3, 8, 13.9), 0.85, "hand", 6, 4)
        bot.arm([(x, 0, h), (x + 1.5, -0.7, h - 3.5), (x + 1.5, 0.3, 7.4)], 0.55, "sleeve", "joint")
        bot.bead((x + 1.45, 0.4, 7), 0.85, "hand", 6, 4)
        bot.finish()
    return run


CLEANER = ("rear of the robot", "how the tank is held")
CONSOLE = ("rear of the robot", "far side of the tray", "controls on the hood")
MODELS = {
    "tank-cleaner-teal": prop(tank_robot("tank-cleaner-teal", TANK_TEAL), ["21F43"], *CLEANER),
    "tank-cleaner-pink-mirrored": prop(tank_robot("tank-cleaner-pink-mirrored", TANK_PINK, True), ["21F47"], *CLEANER),
    "console-android-teal": prop(console_robot("console-android-teal", CONSOLE_TEAL), ["21F44"], *CONSOLE),
    "console-android-teal-mirrored": prop(console_robot("console-android-teal-mirrored", TEAL_FRONT, True), ["21F45"], *CONSOLE),
    "console-android-pink": prop(console_robot("console-android-pink", CONSOLE_GRAY), ["21F48"], *CONSOLE),
    "console-android-pink-mirrored": prop(console_robot("console-android-pink-mirrored", PINK_FRONT, True), ["21F49"], *CONSOLE),
}
