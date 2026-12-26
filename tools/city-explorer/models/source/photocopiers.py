"""The office photocopier on four legs: a white body in three slabs with dark
seams between them, a ledge for the operator along +x, the tray for copies low
on the +y end and the feeder for originals standing up from the -y end.

Sprites 01F151, 04F82, 06F7, 06F8, 06F10, 08F167 and 11F63 show the feeder raised.
06F9 shows it folded down, with a pale tray."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]
BASE = 5.4
LID = BASE + 6.4


def slab(k, ends, half, thick, ink):
    """A flat board between two (y, z) ends, as wide as 2 * half."""
    k.loft([[(-half, y, z), (half, y, z), (half, y, z + thick), (-half, y, z + thick)] for y, z in ends], ink)


def copier(name, feeder, tray_color):
    def build():
        f, k = Finish(name), Plan(name)
        shell = f.paint("shell", 0xE2E2E4, 0.34, vary=(0xC9CCCE, 0.6, 0.2))
        low = f.paint("base", 0xC9CBCD, 0.4)
        leg, foot = f.paint("leg", 0xB4B8B6, 0.4), f.dark("foot", 0x3A3C3E)
        dark, panel = f.dark("seam", 0x242828), f.paint("panel", 0x8A8D96, 0.45)
        tray, flap = f.paint("tray", tray_color, 0.5), f.paint("feeder", 0x7C7E7E, 0.5)
        sheet, steel = f.paper("paper"), f.chrome("roller")
        for x in (-7.4, 7.4):
            for y in (-7.6, 7):
                k.block((x - .75, y - .75, .3), (x + .75, y + .75, BASE + .2), leg, taper=.15)
                k.block((x - .65, y - .65, 0), (x + .65, y + .65, .3), foot)
        # Three slabs, the middle one a ledge on the operator's side.
        k.board((-8.2, -9.3), (8.2, 8.8), (BASE, BASE + 2.75), low, corner=.7, ease=.3)
        k.block((-7.9, -9, BASE + 2.7), (7.9, 8.5, BASE + 3.15), dark)
        k.board((-8.9, -9.4), (9.6, 9.2), (BASE + 3.1, BASE + 4.6), shell, corner=.8, ease=.3)
        k.block((-8.5, -9.4, BASE + 4.55), (8.6, 8.8, BASE + 5.1), dark)
        k.board((-8.9, -9.8), (8.9, 9.2), (BASE + 5, LID), shell, corner=1, ease=.4)
        # The cover of the glass, with a grip at the operator's edge.
        k.board((-6.4, -6.8), (5.8, 6), (LID - .05, LID + .12), f.paint("cover", 0xCFD2D0, 0.4), corner=.5, ease=.1)
        k.block((6.1, -2, LID - .05), (6.8, 2, LID + .2), panel)
        # Keys and a lit panel on the front of the ledge.
        k.block((9.55, -1.5, BASE + 3.35), (9.72, 6.5, BASE + 4.35), dark)
        k.block((9.7, 2.6, BASE + 3.5), (9.77, 6.1, BASE + 4.2), f.new("screen-panel.glow", 0x65C3AA, 0.4, glow=0.9))
        for i, color in enumerate((0x0C9E38, 0xEFEFEF, 0xEFEFEF, 0xCB1C0C)):
            k.block((9.7, -1 + i * .85, BASE + 3.6), (9.82, -.45 + i * .85, BASE + 4.1), f.paint(f"key-{color:06x}", color, 0.3))
        # Two paper drawers below it, each with a grip.
        for z in (BASE + .3, BASE + 1.5):
            k.block((8.15, -8, z), (8.35, 7.6, z + 1.05), shell)
            k.block((8.3, -2, z + .35), (8.5, 2, z + .72), dark)
        # Louvres on the far side.
        k.block((-8.35, -5, BASE + .5), (-8.15, 5, BASE + 2.5), dark)
        for i in range(4):
            k.block((-8.5, -4.8, BASE + .65 + i * .47), (-8.3, 4.8, BASE + .9 + i * .47), low)
        # Copies leave a dark mouth past a roller onto the tray.
        k.block((-6.3, 8.75, BASE + 1), (6.3, 9.3, BASE + 4.4), panel)
        k.block((-5.6, 9.25, BASE + 1.3), (5.6, 9.38, BASE + 2.8), dark)
        k.tube([(-5.5, 9.4, BASE + 2.4), (5.5, 9.4, BASE + 2.4)], .3, steel, 6)
        high = BASE + (.7 if feeder else 2)
        run = ((8.6, high), (11.7, high + .45))
        slab(k, run, 5.8, .3, tray)
        for s in (-1, 1):
            k.loft([[(s * 5.8 - .2, y, z), (s * 5.8 + .2, y, z), (s * 5.8 + .2, y, z + .75), (s * 5.8 - .2, y, z + .75)] for y, z in run], tray)
        slab(k, ((9.2, high + .36), (11.2, high + .65)), 4.6, .12, sheet)
        # The feeder for originals, empty as in the sprites, at the other end.
        rise = ((-9, LID - .7), (-11.7, LID + 2.8)) if feeder else ((-9, LID - .3), (-11.7, LID + .5))
        slab(k, rise, 5.8, .3, flap)
        (y, z), (Y, Z) = rise
        for s in (-1, 1):
            k.loft([[(s * 5.5 - .2, a, b + .3), (s * 5.5 + .2, a, b + .3), (s * 5.5 + .2, a, b + .6), (s * 5.5 - .2, a, b + .6)]
                    for a, b in ((y - .4, z + (Z - z) * .15), (Y, Z))], flap)
        k.done(512)
    return build


MODELS = {
    "photocopier": entry(copier("photocopier", True, 0x2E3434), "01F151 04F82 06F7 06F8 06F10 08F167 11F63", "underside", "rear louvres", "keys"),
    "photocopier-folded": entry(copier("photocopier-folded", False, 0x8A9090), "06F9", "underside", "rear louvres", "keys"),
}
