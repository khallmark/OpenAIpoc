"""Tracker Gun Clip (W28) and Medi-kit (W55)."""

from item_parts import *

USES = ["item_parts.py"]


def bottle():
    look = Look("tracker-gun-clip")
    m = begin("clip", 0.0145, (0, 0, 120))
    m.lathe([(0, 30), (3, 36), (9, 39), (155, 39), (178, 37), (198, 32), (214, 25), (226, 17), (231, 13)], look.leather, axis="z", sides=20)
    thread = [(250, 11), (250, 11)] + [s for k in range(5) for s in ((251 + 5.4 * k, 10.5), (253.5 + 5.4 * k, 13.5))] + [(278, 10.5), (279, 7)]
    m.lathe([(229, 14), (231, 16), (247, 16), (250, 14)], look.brass, axis="z", sides=16)
    m.lathe(thread, look.brass, axis="z", sides=14)
    done(m.object())


def medikit():
    look = Look("medi-kit")
    putty, black = look.putty, look.black
    m = begin("kit", 0.0184, (0, 135, 170))
    # Side profiles, front to rear, extruded across.
    m.prism([(0, 0), (270, 0), (270, 78), (0, 78)], -65, 65, putty, bevel=7)
    m.prism([(8, 72), (262, 72), (262, 128), (212, 142), (212, 292), (200, 304), (78, 304), (64, 292), (62, 226), (8, 152)], -62, 62, putty, bevel=6)
    m.prism([(96, 298), (190, 298), (172, 340), (116, 340)], -15, 15, putty, bevel=5)
    # Black belt; it climbs over a tab on each flank.
    side = [(0, 88), (70, 88), (86, 90), (88, 126), (170, 126), (172, 90), (190, 88), (270, 88)]
    loop = [(67, y, z) for y, z in side] + [(-67, y, z) for y, z in side[::-1]]
    m.tube([(0, -4, 88), *loop, (0, -4, 88)], 9, black, sides=6, caps=False)
    # Screen in a bright frame, and the keypad on the slope below it.
    with moved(m, (0, 63, 262)):
        m.box((-44, -9, -31), (44, 6, 31), look.ivory, 4)
        m.box((-33, -11, -21), (33, 0, 21), look.new("screen.visor", 0x20262C, 0.12, 0.3, vary=(0x4A5058, 1.0, 0.8)), 2)
    lean = math.degrees(math.atan2(54, 74))
    with moved(m, (0, 35, 189), (-lean, "X")):
        m.box((-46, -5, -38), (46, 4, 38), look.steel, 3)
        key = look.new("key.paint", 0xE0123C, 0.35, 0.0)
        for i in range(4):
            for j in range(3):
                x, z = (i - 1.5) * 21, (j - 1) * 23
                m.prism([(x - 7, z - 7), (x + 7, z - 7), (x + 7, z + 7), (x - 7, z + 7)], -9, 0, key, axis="y", bevel=0)
    cross = [(-9, -27), (9, -27), (9, -9), (27, -9), (27, 9), (9, 9), (9, 27), (-9, 27), (-9, 9), (-27, 9), (-27, -9), (-9, -9)]
    for s in (-1, 1):
        lo, hi = sorted((s * 60, s * 65))
        m.prism([(y + 128, z + 214) for y, z in cross], lo, hi, look.new("cross.paint", 0x8E0606, 0.4), axis="x", bevel=0)
    # Phials in a green block behind, held by a hooked cover.
    m.box((-40, 204, 168), (40, 236, 262), look.new("phial.visor", 0x2C9A3C, 0.15, 0.1, custom=corrugated(0, 9.0, 0x86E08A, 0x0E4A1A)), 3)
    m.prism([(232, 160), (276, 132), (262, 176), (262, 268), (232, 268)], -46, 46, putty, bevel=4)
    done(m.object())


MODELS = {
    "tracker-gun-clip": entry(bottle, "TRACKER_GUN_CLIP", "underside"),
    "medi-kit": entry(medikit, "MEDI-KIT", "underside", "face of the rear cover"),
}
