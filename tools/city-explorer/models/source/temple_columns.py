"""Amber stone columns of the Temple of Sirius, sprites 36F107 and 36F108.

A square column with a round groove down the middle of each side and a dark red
rod in each groove. On 36F108 a glowing tube between two black sockets breaks the
rod. The maps stack up to four of them, one storey each, so both have the same
section from the floor of their tile to the next one, and no edge is eased there."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Half the column, the groove and the rod, as measured on the sprites.
HALF, GROOVE, ROD = 9, 3.6, 2.25
BENDS = 6
# A tile ends below 20, where the next one begins. A larger gap would show as a line. The
# ends of the rods lie a little lower, so that the top of a wall in the same tile covers them.
UP, SUNK = 19.9999, 19.99
# The sockets, up the rod: the lower one, the tube between them and the upper one.
LOW, TUBE, END, HIGH = 4.0, 6.2, 12.2, 14.4


def section():
    """The outline, and for each of its edges the middle of the groove it lies in."""
    points, grooves = [], []
    for turn in range(4):
        co, si = [(1, 0), (0, 1), (-1, 0), (0, -1)][turn]
        put = lambda x, y: (co * x - si * y, si * x + co * y)
        points.append(put(HALF, -HALF))
        grooves.append(None)
        for i in range(BENDS + 1):
            a = pi * i / BENDS
            points.append(put(HALF - GROOVE * sin(a), -GROOVE * cos(a)))
            grooves.append(put(HALF, 0) if i < BENDS else None)
    return points, grooves


def speckled(lamps):
    """Fine grains only: broad stains would break off where two storeys meet."""
    def make(n, c, r):
        for scale, low, high, color, amount in ((.8, .55, .62, 0xE0A850, .5), (.95, .56, .63, 0xA8602A, .6), (1.5, .55, .64, 0xC4804A, .5)):
            shifted = n.new("VectorMath", {0: n.pos, 1: (scale * 7, 0, 0)}, operation="ADD").outputs[0]
            c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(scale, 2, shifted), low, high), amount), c, rgb(color))
        return (lit(n, c) if lamps else c), r, None
    return make


def lit(n, c):
    """The red light that the sprite paints on the stone around each tube."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    far = lambda a, b: n.math("SQRT", n.math("ADD", n.math("POWER", a, 2.0), n.math("POWER", b, 2.0)))
    # The tubes stand on both axes, so the nearest is found on a folded plan.
    x, y = n.math("ABSOLUTE", x), n.math("ABSOLUTE", y)
    aside = far(n.math("SUBTRACT", n.math("MAXIMUM", x, y), HALF), n.math("MINIMUM", x, y))
    rise = n.math("MULTIPLY", n.math("SUBTRACT", z, (TUBE + END) / 2 * TALL), .62)
    near = n.math("SUBTRACT", 1.0, n.ramp(far(aside, rise), 2.8, 10))
    return n.mix(n.math("MULTIPLY", near, .85), c, rgb(0xD8300F))


def column(name, lamps):
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        stone = f.new("stone.plate", 0xD07A26, .5, custom=speckled(lamps))
        groove = f.new("groove.plate", 0x6E4118, .6, custom=(lambda n, c, r: (lit(n, c), r, None)) if lamps else None)
        rod = f.paint("rod", 0x4C0A06, .32)
        points, grooves = section()
        with k.part():
            for i, (p, middle) in enumerate(zip(points, grooves)):
                q = points[(i + 1) % len(points)]
                mid = [(a + b) / 2 for a, b in zip(p, q)]
                # The wall of a groove looks at its middle, a side away from the column's.
                inside = [2 * a - b for a, b in zip(mid, middle)] if middle else (0, 0)
                k.face([(*p, 0), (*q, 0), (*q, UP), (*p, UP)], (*inside, UP / 2), groove if middle else stone)
            for z in (0, UP):
                k.face([(*p, z) for p in points], (0, 0, UP / 2), stone)
        socket = f.dark("socket", 0x202020, .4)
        spots = [(HALF, 0), (0, HALF), (-HALF, 0), (0, -HALF)]
        wide = ROD + .35
        for spot in spots:
            with k.part():
                if lamps:
                    for a, b, c, d in ((0, LOW, TUBE, 0), (UP, HIGH, END, 1)):
                        path = [(ROD, a), (ROD, b), (wide, b), (wide, c), (0, c)]
                        inks = [rod, socket, socket, socket]
                        k.lathe(path[::-1] if d else path, lambda i, inks=inks[::-1] if d else inks: inks[i], spot, 8)
                else:
                    k.lathe([(ROD, 0), (ROD, UP)], rod, spot, 8)
            for z, inside in ((0, 1), (SUNK, 0)):
                k.face([(spot[0] + ROD * cos((j + .5) * TAU / 8), spot[1] + ROD * sin((j + .5) * TAU / 8), z) for j in range(8)], (*spot, inside), rod)
        k.done(512, occlusion=3.0, sharp=46, margin=4)
        if lamps:
            glow = material(f"{name}.tube.glow", 0xF0401C, .3, glow=1).name
            publish(bpy.data.materials[glow], PAINT[glow], {})
            t = Plan("tubes")
            for spot in spots:
                t.lathe([(ROD - .25, TUBE), (ROD - .25, END)], glow, spot, 8)
            t.mesh.object().data.set_sharp_from_angle(angle=math.radians(46))
    return build


MODELS = {
    "temple-column": entry(column("temple-column", False), "36F107", "the two far sides", "underside"),
    "temple-column-lamps": entry(column("temple-column-lamps", True), "36F108", "the lamps of the two far sides", "underside"),
}
