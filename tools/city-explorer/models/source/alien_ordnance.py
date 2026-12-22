"""Thrown and fired alien weapons: Boomeroid (W43), Vortex Mine (W49) and
Dimension Missile (W48)."""

from item_parts import *

USES = ["item_parts.py"]


def boomeroid():
    look = Look("boomeroid")

    def sinew(n, c, r):
        """Lilac gristle that runs into cream, or into red on the handle arm."""
        x, y, z = split(n)[:3]
        far = n.math("MAXIMUM", n.math("ABSOLUTE", x), n.math("ABSOLUTE", y))
        s = n.noise(3.2, 4, rough=0.6, distort=0.6)
        t = n.ramp(n.math("ADD", far, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 1.1)), 1.15, 1.85)
        red = n.math("GREATER_THAN", y, 0.8)
        c = n.mix(n.ramp(s, 0.4, 0.62), rgb(0x84609A), c)
        return n.mix(t, c, n.mix(red, rgb(0xD0A064), rgb(0x8E1420))), r, (s, 0.05)

    arm = look.new("sinew.skin", 0xC8A4D4, 0.24, 0.0, custom=sinew, grime=(0x24102C, 0.5))
    cream = look.new("pod.skin", 0xDCB070, 0.5, 0.0, custom=fleshy(8.0, 0xB07C40, 0.05), grime=(0x3E2408, 0.6))
    red = look.new("handle.hide", 0xB02030, 0.3, 0.0, custom=fleshy(7.0, 0x5E0A14, 0.05), grime=(0x200206, 0.6))
    blade = look.new("blade.plate", 0xB8B0B4, 0.22, 1.0, vary=(0x8A6A6E, 1.2, 0.7), wear=(0xF4F4F8, 0.6), grime=(0x2A1C20, 0.5))
    m = begin("boomeroid", 0.0074)
    for k in range(4):
        grip = k == 0
        with moved(m, (90 * k, "Z")):
            # Arm along +Y in this frame: square gristle, then the pod.
            m.tube([(0, 0, 0), (0, 70, 0), (0, 140, 0), (0, 200, 0), (0, 262, 0)], lambda t: lerp(35, 42, t) + 12 * smoothstep(0.7, 1, t), arm, sides=8, caps=False)
            if grip:
                rows = [(236, 40), (248, 57), (264, 61), (290, 50), (318, 60), (346, 63), (372, 52), (398, 60), (424, 60), (442, 48), (450, 0)]
                m.lathe(rows, red, sides=14, caps=False)
                for y, r in ((262, 62), (344, 64), (420, 61)):
                    hoop(m, look.chrome, r, 4, y, axis="y", sides=12, seg=4)
            else:
                m.lathe([(232, 44), (240, 60), (252, 63), (262, 58), (276, 62), (320, 65), (370, 62), (405, 50), (428, 30), (438, 0)], cream, sides=14, caps=False)
                m.ball((0, 434, 0), 17, look.black, sides=7, rings=5)
            # Crescent blade beside the pod, ending in a hooked, notched tip.
            outline = [(4, 446), (-44, 440), (-88, 414), (-116, 372), (-126, 322), (-120, 268), (-104, 218), (-92, 246), (-100, 268), (-82, 262), (-80, 286), (-62, 276), (-50, 300), (-48, 380), (-22, 424), (4, 432)]
            m.prism(outline, -3.5, 3.5, blade, axis="z", bevel=0)
    done(m.object(), (0, 2.55, 0))


def vortex():
    look = Look("vortex-mine")
    core = look.new("core.dark", 0x2C2422, 0.38, 0.2, custom=waffled)
    pill = look.new("pill.paint", 0xC81430, 0.2, 0.0, vary=(0x9A0A20, 1.0, 0.7), grime=(0x240408, 0.5))
    m = begin("mine", 0.0206)
    # Carried on edge with the hub facing ahead, as the held sprites show.
    with moved(m, (90, "X")):
        m.ball((0, 0, 0), (65, 65, 44), core, sides=20, rings=12)
        for k in range(6):
            with moved(m, (60 * k + 90, "Z")):
                m.lathe([(52, 19), (88, 23), (101, 26), (104, 24)], look.hide, sides=11, caps=False)
                m.lathe([(98, 23), (99, 26.5), (108, 27), (128, 25), (145, 19), (155, 10), (158, 4)], pill, sides=12, caps=False)
                m.lathe([(158, 4), (153, 0)], look.void, sides=12, caps=False, flow=1)
    done(m.object())


def missile():
    look = Look("dimension-missile")

    def rind(n, c, r):
        """Orange bark with raw red sores."""
        s = n.noise(9.0, 5, n.scaled((1.0, 1.0, 0.45)), 0.6, 0.8)
        d = n.cells(2.3, vector=n.scaled((1.0, 1.0, 0.55)))
        c = n.mix(n.ramp(s, 0.38, 0.62), rgb(0x8E4C20), c)
        return n.mix(n.math("SUBTRACT", 1.0, n.ramp(d, 0.24, 0.42)), c, rgb(0xB01008)), r, (s, 0.02)

    bark = look.new("bark.hide", 0xD89A62, 0.32, 0.0, custom=rind, grime=(0x2A0C04, 0.5))
    moss = look.new("moss.skin", 0x64825A, 0.5, 0.0, custom=carved(6.5, 0x2E2014), grime=(0x140E08, 0.6))
    m = begin("missile", 0.0040, (0, 0, 190))
    m.lathe([(30, 34), (24, 46), (24, 46), (60, 50), (110, 50), (200, 56), (262, 66), (310, 64), (370, 52), (430, 35), (490, 16), (540, 0)], bark, axis="z", sides=18, caps=False, flow=1)
    m.lathe([(30, 34), (52, 26), (52, 0)], look.void, axis="z", sides=12, caps=False, flow=1)
    for k in range(5):
        with moved(m, (72 * k, "Z"), (0, -58, 158), (4, "X")):
            m.ball((0, 0, 0), (37, 33, 92), moss, sides=12, rings=9)
    fin = look.new("fin.hide", 0x6E4222, 0.45, 0.0, vary=(0x3A1E0C, 4.0, 0.7))
    for k in range(5):
        with moved(m, (72 * k + 36, "Z")):
            m.prism([(-40, 150), (-60, 70), (-72, 4), (-62, 0), (-40, 34)], -4, 4, fin, axis="x", bevel=0)
    done(m.object())


MODELS = {
    "boomeroid": entry(boomeroid, "BOOMEROID", "blade of the arm the plate cuts off"),
    "vortex-mine": entry(vortex, "VORTEX_MINE", "underside of the hub"),
    "dimension-missile": entry(missile, "DIMENSION_MISSILE", "inside of the tail"),
}
