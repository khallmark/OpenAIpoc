"""A small glossy cash desk with one round corner and a till on top."""

from counter_parts import *

USES = ["counter_parts.py"]


def desk():
    look = Look("cash-desk")
    low, mid = look("low.paint", 0x59829A, 0.16), look("shell.paint", 0x758ECF, 0.14)
    groove, top = look("groove.dark", 0x344171, 0.4), look("top.paint", 0xD7D7DB, 0.26)
    till, pad = look("till.paint", 0xDBC7B6, 0.5), look("pad.dark", 0x515555, 0.6)
    key, screen = look("key.paint", 0x008A30, 0.45), look("screen.visor", 0x282020, 0.12)
    m = Prop("cash-desk")
    shell = lambda profile, mat, ends: m.loft([[(*p, z) for p in outline((-11, -8, 10.5, 8), round="se", r=10, steps=10, inset=d)] for d, z in profile], mat, ends)
    # The front swells below a dark groove.
    shell([(1.6, 0), (0.6, 1.2), (0.12, 2.4), (0, 3.6), (0.1, 5), (0.45, 6.2), (0.9, 6.8), (0.9, 7.1), (0.3, 7.2), (0.1, 8.2)],
          lambda j, i: low if i < 1 else groove if i == 6 else mid, (low, mid))
    shell([(0.05, 8.15), (-0.2, 8.35), (-0.2, 8.7), (0.05, 8.9)], lambda j, i: top, top)
    # The till faces east: keys on a low step, then a leaning display.
    m.block((1.2, -6.2, 8.85), (8.6, 0.8, 9.7), till, bevel=0.2)
    m.extrude([(1.4, 9.6), (5.4, 9.6), (4.2, 12.6), (2, 12.6)], "y", -6, 0.6, till, bevel=0.2)
    m.extrude([(5.3, 9.65), (8.4, 9.65), (8.4, 9.9), (5.3, 10.4)], "y", -5.8, 0.4, pad, bevel=0.05)
    for i in range(2):
        for j in range(4):
            x, y = 5.7 + i * 1.35, -5.4 + j * 1.45
            drop = lambda x: 10.4 - (x - 5.3) * 0.16
            face = lambda d, h: [(p, q, drop(p) + h) for p, q in outline((x + d, y + d, x + 1 - d, y + 1.1 - d))]
            m.loft([face(0, -0.05), face(0.12, 0.18)], key)
    # The window lies on the slope of the display.
    on = lambda z, out: 5.4 - (z - 9.7) * 1.2 / 2.9 + out
    m.loft([[(on(z, out), y, z) for y, z in ((-5, 11), (-0.4, 11), (-0.4, 12.2), (-5, 12.2))] for out in (-0.1, 0.05)], screen)
    m.finish()


MODELS = {"cash-desk": entry(desk, "12F136", "plain hidden sides")}
