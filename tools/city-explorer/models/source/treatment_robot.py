"""Treatment robot: a small gilt robot at one end of a sled, tending a pink
couch at the other. The two sprites show it from opposite ends."""

from prop_robot_parts import *

USES = ["prop_robot_parts.py"]
LOOK = {
    "gilt": ("plate", 0xE7D06A, 0.32, 0.2), "well": ("dark", 0x5A4A30, 0.55), "post": ("trim", 0x456DCF, 0.35, 0.1), "under": ("grip", 0x34344D, 0.6),
    "pad": ("suit", 0xCB5992, 0.5), "cap": ("paint", 0x8AAEDB, 0.35, 0.1),
}


def build():
    # Drawn along x in the sprites, from the robot to the couch; turned to face +y.
    bot = Bot("treatment-robot", LOOK)
    bot.m.xf = bot.m.xf @ Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Diagonal((1, -1, 1, 1))
    bot.m.mirror = not bot.m.mirror

    # Sled: a gilt rim round a dark well.
    corner = ((-10.8, -3.4), (-9.6, -4.6), (9.6, -4.6), (10.8, -3.4), (10.8, 3.4), (9.6, 4.6), (-9.6, 4.6), (-10.8, 3.4))
    rim = lambda e, z: [(x - math.copysign(e, x), y - math.copysign(e, y), z) for x, y in corner]
    bot.loft([rim(0.5, 0), rim(0, 0.4), rim(0, 1.1), rim(0.5, 1.5), rim(1.1, 1.5), rim(1.3, 1.0)], "gilt", caps=(False, False))
    bot.loft([rim(1.2, 0.6), rim(1.2, 1.1)], "well", caps=(False, True))
    bot.turned([(2.6, 0.9), (2.6, 1.4), (1.9, 1.9), (1, 2.1), (1, 2.6), (0, 2.65)], "gilt", at=(6.2, 0), caps=False)
    bot.bar([(6.2, 0, 2.3), (6.2, 0, 5.8)], 0.75, "post", sides=8)
    bot.bar([(6, 0, 2.4), (2.6, 0, 5.8)], 0.45, "post", sides=6)

    # Couch: a level pad and a lower one that leans back toward the robot.
    bot.block((1.9, -3.9, 5.7), (10.6, 3.9, 6.25), "under")
    bot.pad((1.8, -4, 6.2), (10.7, 4, 7), "pad", edge=0.5)
    lean = lambda u, v, w: (-1.2 - w * 0.75, v, 1.9 + w * 0.6 + u * 0.4)
    slab = lambda u, e, wide, top: [lean(u, -wide + e, e), lean(u, wide - e, e), lean(u, wide - e, top - e), lean(u, -wide + e, top - e)]
    bot.loft([slab(-0.75, 0, 3.1, 4.6), slab(-0.1, 0, 3.1, 4.6)], "under")
    bot.loft([slab(-0.15, 0, 3.2, 4.7), slab(0.6, 0, 3.2, 4.7), slab(0.9, 0.4, 3.2, 4.7)], "pad")
    bot.bar([(-4.3, 0, 1.0), (-3.7, 0, 3.2)], 0.6, "post", sides=6)

    # Robot, facing the couch.
    x = -7.4
    for s in (-1, 1):
        bot.pad((x - 1.2, s * 1.1 - 0.8, 1), (x + 1.8, s * 1.1 + 0.8, 1.8), "gilt", edge=0.3)
        bot.rod([(x, s * 1.1, 1.6), (x + 0.1, s * 1.1, 4), (x, s * 0.9, 6)], [0.75, 0.8, 1], "post", sides=7, caps=False)
        bot.bead((x + 0.15, s * 1.1, 3.9), 1.15, "gilt", 8, 5)
    bot.turned([(1.3, 5.5), (1.9, 5.8), (2, 6.3), (1.4, 6.7), (1.5, 7.4), (2.2, 8.6), (2.3, 9.4), (1.7, 10), (0.7, 10.2), (0.7, 10.8)], "gilt", at=(x, 0), squash=(0.8, 1), caps=False)
    bot.turned([(0, 10.4), (0.9, 10.5), (1.35, 11.2), (1.4, 11.9)], "gilt", at=(x, 0), caps=False)
    bot.turned([(1.4, 11.55), (1.62, 11.7), (1.6, 12.1), (1.2, 12.7), (0, 13.05)], "cap", at=(x, 0), caps=False)
    bot.dial((x + 1.1, 0, 11.3), "x", 1, [(0.75, 0), (0.65, 0.35), (0, 0.4)], "under", sides=6)
    for s in (-1, 1):
        bot.bead((x, s * 2.4, 9.4), 1, "gilt", 7, 5)
    bot.arm([(x, 2.5, 9.4), (x + 2.6, 3.3, 8.2), (x + 6.8, 2.4, 7.6)], 0.48, "gilt", "post")
    bot.claw((x + 6.7, 2.4, 7.6), (1, 0), 1.7, "gilt")
    bot.arm([(x, -2.5, 9.4), (x + 1.4, -3.4, 7.4), (x + 4.2, -2.6, 6.3)], 0.48, "gilt", "post")
    bot.claw((x + 4.1, -2.6, 6.3), (1, 0), 1.5, "gilt")
    bot.finish()


MODELS = {"treatment-robot": prop(build, ["03F101", "03F102"], "far side of the couch", "what the couch is for")}
