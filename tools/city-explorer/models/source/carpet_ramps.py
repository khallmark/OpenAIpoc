"""Carpeted ramps of the Space Port's lounges: a carpet between two blue borders, on a
solid base.

Sprites 08F125 to 08F132. A ramp climbs a storey over two tiles, and the maps
lay two side by side. The lower tile climbs from the top of the floor slab, 2 steps up,
to 12, the upper one from there to the next floor. Units stand on exactly these planes.

A ramp climbs along x and fills its tile, so that it meets the next one without a gap.
The original paints every panel that looks along y blue and every one that looks along
x nearly black, on the ramps and on the platforms beside them. So the color of the sides
goes with the way a ramp climbs, and both sides of it are the same."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
FOOT, MIDDLE = 2, 12
# A tile ends below 20, where the next one begins.
HEAD = 19.99
# The carpet folds this far over the edge where the tiles meet. The rubble under it would
# show there as a dark line.
FOLD = 0.6

BLUE, DARK, ROCK = "blue", "dark", "rock"
# The carpet and its flecks, then the outer and the inner stripe of a border with the
# width of each.
OCHRE = (0xBE8950, 0x8A6238), (0x4672CE, 2.9), (0x35609C, 0.9)
GOLD = (0xDEDA68, 0xFAF8AC), (0x72C2FA, 1.7), (0x4796E4, 1.6)


def ramp(name, colors, sides, upper):
    def build():
        k, f = Plan("ramp"), Finish(name, bevel=0)
        (pile, fleck), (edge, wide), (line, thin) = colors
        carpet = f.felt("carpet", pile, vary=(fleck, 0.42, 0.95))
        border = f.felt("border", edge, vary=(line, 0.5, 0.35))
        stripe = f.felt("stripe", line)
        panels = {
            BLUE: lambda: f.paint("panel-blue", 0x4E88D9, 0.6, vary=(0x456DCF, 0.5, 0.45)),
            DARK: lambda: f.paint("panel-dark", 0x102025, 0.6, vary=(0x0C383C, 0.45, 0.6)),
            ROCK: lambda: f.paint("rubble", 0x453A2C, 0.9, vary=(0x1C1810, 0.35, 0.8)),
        }
        low, high = (MIDDLE, HEAD) if upper else (FOOT, MIDDLE)
        rows = [-HALF, -HALF + wide, -HALF + wide + thin, HALF - wide - thin, HALF - wide, HALF]
        inside = (0, 0, low / 2)
        joint = -HALF if upper else HALF
        for y, Y, ink in zip(rows, rows[1:], (border, stripe, carpet, stripe, border)):
            k.face([(-HALF, y, low), (HALF, y, high), (HALF, Y, high), (-HALF, Y, low)], inside, ink)
            k.face([(joint, y, MIDDLE), (joint, Y, MIDDLE), (joint, Y, MIDDLE - FOLD), (joint, y, MIDDLE - FOLD)], inside, ink)
        side = panels[sides]()
        for y in (-HALF, HALF):
            line = [(-HALF, y, 0), (HALF, y, 0), (HALF, y, high), (-HALF, y, low)]
            line.insert(4 if upper else 2, (joint, y, MIDDLE - FOLD))
            k.face(line, inside, side)
        # Where the two tiles meet, the sprites show the rubble inside. The far end of the
        # upper tile is a panel like those of the platform, which looks the other way.
        head = panels[(DARK if sides == BLUE else BLUE) if upper else ROCK]()
        foot = panels[ROCK]() if upper else border
        for x, z, ink in ((-HALF, low, foot), (HALF, high, head)):
            top = z - FOLD if x == joint else z
            k.face([(x, -HALF, 0), (x, HALF, 0), *((x, y, top) for y in reversed(rows))], inside, ink)
        k.face([(-HALF, -HALF, 0), (HALF, -HALF, 0), (HALF, HALF, 0), (-HALF, HALF, 0)], inside, panels[ROCK]())
        k.done(256, occlusion=2.0, margin=4)
    return build


MODELS = {name: entry(ramp(name, *look), covers, "underside", *more) for name, look, covers, more in (
    ("carpet-ramp-lower", (OCHRE, BLUE, False), "08F125 08F132", ("far side",)),
    ("carpet-ramp-upper", (OCHRE, BLUE, True), "08F126 08F131", ("far side",)),
    ("carpet-ramp-dark-lower", (OCHRE, DARK, False), "08F130", ("far side",)),
    ("carpet-ramp-dark-upper", (OCHRE, DARK, True), "08F129", ("far side",)),
    ("carpet-ramp-gold-lower", (GOLD, DARK, False), "08F127", ("far side",)),
    ("carpet-ramp-gold-upper", (GOLD, DARK, True), "08F128", ("far side", "head")),
)}
