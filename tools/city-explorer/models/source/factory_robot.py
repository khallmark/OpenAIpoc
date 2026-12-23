"""Factory robot: a worker made of polished balls, one arm held out to its side.
Its sprite is taller than a floor, so it is scaled to stand under the next one."""

from prop_robot_parts import *

USES = ["prop_robot_parts.py"]
LOOK = {"shell": ("plate", 0xDBDFE7, 0.22, 0.35), "trim": ("trim", 0x8A9AA2, 0.35, 0.4), "joint": ("dark", 0x515555, 0.4, 0.3), "lamp": ("glow", 0xCB1C0C)}


def foot(bot, x, y):
    """A long ball cut off flat at the floor."""
    rings, low = [], 0.35 * TALL / 1.7
    for i in range(6):
        t = lerp(-math.asin(low), 1.35, i / 5)
        rings.append([(x + 1.6 * cos(t) * cos(a * TAU / 14), y + 2.9 * cos(t) * sin(a * TAU / 14), max(0, 0.35 + 1.7 * sin(t) / TALL)) for a in range(14)])
    bot.loft(rings, "shell", smooth=True)


def build():
    bot = Bot("factory-robot", LOOK, at=(4.7, 1.5))
    # Bullet head with a seam above the jaw.
    bot.turned([(0, 14.75), (1.35, 14.8), (2.05, 15.1), (2.38, 15.5), (2.4, 15.62)], "shell", sides=18, caps=False)
    bot.turned([(2.4, 15.62), (2.26, 15.65), (2.26, 15.74), (2.4, 15.77)], "joint", sides=18, caps=False)
    bot.turned([(2.4, 15.77), (2.32, 16.15), (2.02, 16.65), (1.5, 17.1), (0.8, 17.45), (0, 17.61)], "shell", sides=18, caps=False)
    bot.turned([(1.1, 13.9), (1.1, 14.8)], "joint", sides=8, caps=False)
    # Barrel chest over a segmented waist and a lit belt.
    bot.turned([(2.35, 11.15), (2.95, 11.8), (3.25, 12.6), (3.2, 13.3), (2.7, 13.95), (1.7, 14.32), (0, 14.4)], "shell", sides=18, squash=(1, 0.86), caps=False)
    bot.turned([(2.15, 10.2), (2.4, 10.4), (2.15, 10.6), (2.4, 10.8), (2.15, 11), (2.35, 11.15)], "joint", sides=18, squash=(1, 0.86), caps=False)
    bot.turned([(1.8, 9.3), (2.7, 9.5), (2.85, 9.7), (2.85, 10), (2.75, 10.2), (2.15, 10.25)], "trim", sides=18, squash=(1, 0.9), caps=False)
    for i in range(8):
        a = (i + 0.5) * pi / 4
        bot.bead((2.82 * cos(a), 2.54 * sin(a), 9.85), 0.42, "lamp", 6, 4)
    # A pack where the sprite shows a dark back.
    bot.pad((-1.5, -3.7, 11.5), (1.5, -2.3, 13.8), "trim")
    for z in (12.1, 12.7, 13.3):
        bot.block((-1.1, -3.85, z), (1.1, -3.6, z + 0.2), "joint")

    bot.bar([(-3.1, 0, 8.9), (3.1, 0, 8.9)], 1.05, "joint", sides=10)
    bot.turned([(0, 7.9), (1.7, 8.2), (2.5, 9), (2.3, 9.35), (0, 9.4)], "shell", sides=18, squash=(1, 0.85), caps=False)
    for s in (-1, 1):
        bot.bar([(s * 2.4, 0, 13.7), (s * 3.6, 0, 13.9)], 0.9, "joint", sides=8)
        bot.bead((s * 3.75, 0, 13.85), 1.95, "shell", 14, 9)
    # Each leg is four balls on a dark rod. The left one steps forward.
    for x, joints, toe in ((-3.2, ((0, 8.6, 1.95), (1.1, 6.4, 1.85), (2.4, 4.3, 1.8), (3.6, 2.3, 1.75)), 4.6),
                           (3.2, ((0, 8.6, 1.95), (-0.2, 6.3, 1.85), (-0.5, 4.1, 1.8), (-0.9, 2.1, 1.75)), 0.1)):
        y = joints[-1][0]
        bot.bar([*((x, a, z) for a, z, _ in joints), (x, y, 0.7)], 0.75, "joint", sides=8)
        for a, z, r in joints:
            bot.bead((x, a, z), r, "shell", 14, 9)
        foot(bot, x, toe + 0.5)
        bot.turned([(1.25, 1), (1.25, 1.35)], "joint", at=(x, y), sides=10)

    def arm(path):
        bot.bar(path, 0.42, "shell", sides=8)
        for q in path[1:-1]:
            bot.bead(q, 0.68, "joint", 8, 6)

    arm([(4.6, 0, 13.3), (7, 0.1, 11.9), (9.9, 0.3, 11.9), (12.6, 0.4, 12.6)])
    bot.bead((13, 0.4, 12.75), 1, "shell", 10, 7)
    for y, z in ((-0.45, 0.35), (0.45, 0.35), (0, -0.35)):
        bot.rod([(13.5, 0.4 + y, 12.75 + z * 0.6), (14.5, 0.4 + y * 1.4, 12.95 + z), (15.1, 0.4 + y * 0.8, 13 + z * 0.6)], [0.24, 0.24, 0.16], "joint", sides=6)
    arm([(-4.6, -0.3, 13.2), (-5.1, -2.4, 11.4), (-3.4, -4.3, 10.5), (-1.4, -4.1, 10.3)])
    bot.bead((-1.1, -4, 10.3), 0.9, "shell", 10, 7)
    bot.finish()


MODELS = {"factory-robot": prop(build, ["27F108"], "back of the robot", "left arm, which rests behind the waist")}
