"""Plinth robot: a robot's upper body on a cabinet that flares to the front.

The sprites that face left hold the baton level. Those that face right raise it
and have a tan beam across the lap. Transport tubes have a teal one."""

from prop_robot_parts import *

USES = ["prop_robot_parts.py"]
TOP = 8.3
BLUE = {
    "cabinet": ("plate", 0x5E86BE, 0.42, 0.15), "panel": ("dark", 0x305D92, 0.5), "edge": ("trim", 0xA9C4E4, 0.35, 0.2),
    "body": ("paint", 0x8AAEDB, 0.35, 0.2), "band": ("glow", 0x2F6FE0), "gilt": ("trim", 0xBA6128, 0.4, 0.3), "wood": ("grip", 0x967159, 0.6),
    "beam": ("grip", 0xBAA28A, 0.6),
}
TEAL = {**BLUE, "cabinet": ("plate", 0x6F9DB4, 0.42, 0.15), "body": ("paint", 0x59829A, 0.35, 0.2), "edge": ("trim", 0x8FB4C4, 0.35, 0.2),
        "gilt": ("trim", 0xCB1C0C, 0.4, 0.1), "wood": ("grip", 0xA67961, 0.6), "beam": ("grip", 0xB58D7A, 0.6), "band": ("glow", 0xC78A20)}


def outline(t):
    return -4.7, 4.7 - 3 * t, 6 - 1.3 * t


def ring(t, out=0.0):
    b, f, w = outline(t)
    z = 0.7 + (TOP - 0.7) * t
    return [(-w - out, b - out, z), (w + out, b - out, z), (w + out, f + out, z), (-w - out, f + out, z)]


def cabinet(bot):
    bot.block((-6.3, -5, 0), (6.3, 5, 0.8), "gilt")
    bot.loft([ring(0), ring(1)], "cabinet", caps=(False, False))
    bot.loft([ring(1, 0.25), ring(1.06, 0.25), ring(1.09, -0.2)], "edge")

    def slab(x, t, X, T, out, ink):
        """A plate on the sloping front, or on a side when x and X are the same."""
        face = lambda o: [(a, outline(s)[1] + o, 0.7 + (TOP - 0.7) * s) for a, s in ((x, t), (X, t), (X, T), (x, T))]
        bot.loft([face(-0.1), face(out)], ink, caps=(False, True))

    # A pale shelf splits the front into two framed panels with a dial on each.
    slab(-5.2, 0.4, 5.2, 0.52, 0.75, "edge")
    for t, T, w in ((0.07, 0.33, 4.6), (0.59, 0.94, 3.5)):
        slab(-w, t, w, T, 0.2, "edge")
        slab(-w + 0.45, t + 0.035, w - 0.45, T - 0.035, 0.36, "panel")
        mid = (t + T) / 2
        bot.dial((0, outline(mid)[1] + 0.2, 0.7 + (TOP - 0.7) * mid), "y", 1, [(1.15, 0), (1.05, 0.4), (0.7, 0.4), (0.55, 0.2), (0, 0.2)], "edge", sides=8)


def build(name, look, raised):
    def run():
        bot = Bot(name, {k: v for k, v in look.items() if raised or k != "beam"}, squeeze=0.885, mirrored=raised)
        cabinet(bot)
        back = -1.3
        bot.turned([(2.9, 8.7), (3.1, 9.3), (2, 9.85)], "gilt", at=(0, back), squash=(1, 0.85))
        bot.turned([(2, 9.5), (1.95, 10.8), (2.9, 12.6), (3.3, 13.6), (3.05, 14.6), (1, 15.4), (0.9, 16.4)], "body", at=(0, back), squash=(1, 0.75), caps=False)
        bot.dial((0, back + 2.1, 12.4), "y", 1, [(1.2, -0.2), (1.1, 0.35), (0.6, 0.45), (0, 0.45)], "panel")
        # Head with a dark band for eyes and round ears.
        bot.turned([(0, 15.9), (1.3, 16.05), (1.95, 17.3), (1.95, 18.4), (1.4, 19.45), (0, 19.95)], "body", at=(0, back), squash=(1, 1.1))
        bot.visor((0, back), 2.12, 17.35, 18.25, "panel", deep=1.1)
        for s in (-1, 1):
            bot.dial((s * 1.75, back, 17.7), "x", s, [(0.95, 0), (0.85, 0.4), (0, 0.5)], "edge")
            bot.bead((s * 3.8, back, 14.1), 1.4, "body")
        # One hand rests on the cabinet, the other holds the baton.
        bot.arm([(3.9, back, 14), (5, back - 0.3, 11.8), (4.2, back + 1.6, 9.4)], 0.62, "body", "edge")
        bot.bead((4, back + 1.9, 9.3), 0.9, "gilt", 6, 4)
        bot.arm([(-3.9, back, 14), (-5.3, back + 0.3, 12.2), (-4.6, back + 2.6, 11.2)], 0.62, "body", "edge")
        bot.bead((-4.6, back + 2.7, 11.2), 1.0, "gilt", 6, 4)
        hand, tip = (-4.6, 1.4, 11.2), (-10.2, 5, 17.2) if raised else (-12, 5.4, 12.3)
        along = lambda t: tuple(lerp(a, b, t) for a, b in zip(hand, tip))
        bot.rod([along(t) for t in (-0.12, 0.27, 0.32, 0.86, 1)], [0.45, 0.45, 0.85, 1, 0.5], "wood", sides=6)
        bot.rod([along(0.78), along(0.86)], [1.12, 1.12], "band", sides=6)
        if raised:
            bot.pad((-8, 2, 9.4), (3.4, 3.7, 10.9), "beam", edge=0.35)
        bot.finish()
    return run


HIDDEN = ("back of the robot and the cabinet", "what the baton is")
MODELS = {
    "plinth-robot": prop(build("plinth-robot", BLUE, False), ["03F151", "04F94", "06F133", "08F198", "50F56"], *HIDDEN),
    "plinth-robot-raised": prop(build("plinth-robot-raised", BLUE, True), ["04F93", "32F85", "50F55"], *HIDDEN, "what the beam is"),
    "plinth-robot-teal": prop(build("plinth-robot-teal", TEAL, True), ["35F10"], *HIDDEN, "what the beam is"),
}
