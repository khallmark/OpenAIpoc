"""Ring-base robot: a slim robot on a post in a round base, one arm held out."""

from prop_robot_parts import *

USES = ["prop_robot_parts.py"]
BLUE = {
    "body": ("paint", 0x7C98D4, 0.32, 0.2), "bright": ("trim", 0xB4CDEE, 0.25, 0.3), "post": ("plate", 0x6E7274, 0.45, 0.15),
    "seam": ("dark", 0x2B3040, 0.5), "lamp": ("glow", 0xEF7D34), "hand": ("grip", 0x4C9AA6, 0.4),
}
TEAL = {**BLUE, "body": ("paint", 0x59829A, 0.32, 0.2), "bright": ("trim", 0x9CC0DC, 0.25, 0.3), "post": ("plate", 0x5A4E60, 0.45, 0.15), "hand": ("grip", 0x4D8ADB, 0.45)}


def build(name, look, mirrored):
    def run():
        bot = Bot(name, look, squeeze=0.88, mirrored=mirrored)
        bot.turned([(5.3, 0), (5.85, 0.7), (5.4, 1.7), (4.2, 2.1), (4.2, 2.1), (3.6, 1.7), (2.6, 1.6)], "body", sides=14, caps=False)
        bot.turned([(2.5, 1.5), (2.5, 6.8)], "post", sides=10, caps=False)
        bot.turned([(3.05, 6.6), (3.05, 7.3), (2.3, 8.5), (1.2, 9.2), (1.5, 10.3), (2.9, 12.4), (3, 13.8), (1, 14.8), (0.9, 15.8)],
                   "body", squash=(1, 0.88), caps=False)
        # A bright yoke carries the shoulders.
        bot.bar([(-4.9, 0, 13.6), (4.9, 0, 13.6)], 1.15, "bright", sides=8)
        bot.dial((0, 2, 11.9), "y", 1, [(1.35, -0.4), (1.25, 0.55), (0.9, 0.55)], "seam", caps=False)
        bot.dial((0, 2, 11.9), "y", 1, [(0.95, 0.45), (0.6, 0.75), (0, 0.85)], "lamp")
        bot.turned([(0, 15.3), (1.2, 15.4), (2.3, 17), (2.35, 18.2), (1.7, 19.4), (0, 20)], "body", squash=(1, 1.05))
        bot.visor((0, 0), 2.5, 17, 18.3, "seam")
        for s in (-1, 1):
            bot.dial((s * 0.72, 2.4, 17.65), "y", 1, [(0.5, 0), (0.35, 0.25), (0, 0.3)], "lamp", sides=6)
            bot.dial((s * 2.1, 0, 17.5), "x", s, [(1.3, 0), (1.15, 0.5), (0, 0.65)], "bright")
            bot.bead((s * 5.3, 0, 13.6), 1.65, "hand")
        for path, wrist in (([(-5.5, 0.2, 13.4), (-7.6, 3.4, 11.7), (-7.3, 7.1, 10.3)], (-7.3, 7.3, 10)),
                            ([(5.5, 0, 13.4), (7, 0.4, 9.2), (6.7, 1.1, 6.2)], (6.6, 1.1, 5.8))):
            bot.arm(path, 0.62, "bright", "body")
            bot.bead(wrist, 1.15, "hand", 6, 4)
            bot.claw((wrist[0], wrist[1] + 0.5, wrist[2] - 0.2), (0, 1), 1.8, "hand")
        bot.finish()
    return run


HIDDEN = ("rear of the robot",)
MODELS = {
    "ring-base-robot": prop(build("ring-base-robot", BLUE, False), ["04F95", "05F74", "26F27", "50F57"], *HIDDEN),
    "ring-base-robot-mirrored": prop(build("ring-base-robot-mirrored", BLUE, True), ["04F96", "05F75"], *HIDDEN),
    "ring-base-robot-teal": prop(build("ring-base-robot-teal", TEAL, False), ["35F12"], *HIDDEN),
    "ring-base-robot-teal-mirrored": prop(build("ring-base-robot-teal-mirrored", TEAL, True), ["35F13"], *HIDDEN),
}
