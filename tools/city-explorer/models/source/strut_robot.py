"""Strut robot: a thin robot in mid-step with a smooth barrel chest and red
lamps for ears. Its sprite is taller than a floor, so it is scaled to fit."""

from prop_robot_parts import *

USES = ["prop_robot_parts.py"]
LOOK = {"shell": ("plate", 0xAEB8B8, 0.28, 0.35), "joint": ("dark", 0x565B60, 0.4, 0.3), "lamp": ("paint", 0xCB1C0C, 0.3), "spark": ("glow", 0xF3AA55)}


def build():
    bot = Bot("strut-robot", LOOK, scale=0.62)
    bot.turned([(0, 22.3), (1.4, 22.5), (2.2, 23.8), (2.5, 25), (2.4, 26.5), (1.7, 27.8), (0, 28.4)], "shell", sides=14, squash=(1, 1.15), caps=False)
    bot.visor((0, 0), 2.68, 24.6, 25.6, "joint", reach=50, deep=1.12)
    bot.turned([(1, 20), (1, 22.7)], "joint", sides=8, caps=False)
    for s in (-1, 1):
        at = (s * 2.1, 0.3, 25)
        bot.dial(at, "x", s, [(0.6, 0), (0.6, 0.7)], "joint", caps=False)
        bot.dial(at, "x", s, [(0.5, 0.65), (1.5, 0.7), (1.5, 1.2), (0.8, 1.5), (0, 1.5)], "lamp", sides=10)
        bot.dial(at, "x", s, [(0.7, 1.4), (0.55, 1.7), (0, 1.8)], "spark")
    # Shoulder yoke over the chest, a bare spine, and the pelvis.
    bot.turned([(0, 15.1), (1.4, 15.3), (2.8, 16.2), (3.7, 17.6), (3.8, 18.9), (3, 20), (1.6, 20.6), (0, 20.8)], "shell", sides=16, squash=(1, 0.85), caps=False)
    bot.bar([(-4.4, 0, 19.6), (4.4, 0, 19.6)], 1.5, "shell", sides=10)
    bot.bar([(0, -0.3, 13), (0, -0.6, 15.8)], 0.8, "joint", sides=8)
    for z in (13.9, 14.55, 15.2):
        bot.turned([(0.8, z - 0.2), (1.35, z - 0.1), (1.35, z + 0.1), (0.8, z + 0.2)], "shell", at=(0, -0.5), sides=10, caps=False)
    bot.turned([(0, 11.4), (2.6, 11.6), (3.9, 12.3), (3.9, 13.1), (2.6, 13.7), (0, 13.8)], "shell", sides=16, squash=(1, 0.8), caps=False)
    # The leg on the robot's right leads.
    for hip, knee, ankle in (((-2.4, 0.3, 12), (-2.6, 2.4, 6.9), (-2.6, 3.2, 1.8)), ((2.4, -0.3, 12), (2.8, -1.6, 7), (2.9, -5, 2))):
        bot.bar([hip, knee, ankle], 0.85, "shell", sides=8)
        bot.bead(hip, 1.5, "joint", 10, 6)
        z = knee[2]
        bot.turned([(0.8, z - 1), (1.7, z - 0.7), (1.7, z + 0.5), (0.8, z + 0.8)], "shell", at=knee[:2], sides=10, caps=False)
        bot.bead((ankle[0], ankle[1], ankle[2] + 0.3), 1.3, "joint", 8, 5)
        foot = ((-2.2, 1, 1), (-0.8, 1.6, 2), (1, 1.7, 2.2), (3.4, 1.8, 1.2), (5, 1.3, 0.7))
        bot.loft([[(ankle[0] + x, ankle[1] + y, z) for x, z in ((-w, 0), (w, 0), (w, h * 0.45), (w * 0.55, h), (-w * 0.55, h), (-w, h * 0.45))] for y, w, h in foot], "shell")
    for s in (-1, 1):
        bot.bead((s * 4.8, 0, 19.5), 1.75, "shell", 12, 8)
    for path, size in (([(-5, 0, 19.3), (-5.4, -0.4, 13.9), (-5.2, 8, 12.6)], 4), ([(5, 0, 19.3), (5.6, -0.8, 14), (5.4, 1.6, 9.6)], 2.4)):
        bot.bar(path, 0.8, "shell", sides=8)
        bot.bead(path[1], 1.15, "joint", 8, 6)
        bot.bead(path[2], 1, "joint", 8, 6)
        x, y, z = path[2]
        bot.claw((x, y + 0.2, z), (0, 1), size, "shell")
    bot.finish()


MODELS = {"strut-robot": prop(build, ["33F214"], "far arm", "rear of the robot")}
