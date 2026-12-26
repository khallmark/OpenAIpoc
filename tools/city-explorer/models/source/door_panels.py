"""Fittings of doors that the maps paint flat on a wall: the sign and push plate of
cubicle and house doors, the box with three lamps on concrete doors, and the warning
strips and pull bar of the blue hatch. The door keeps its own paint, and these stand
in front of it. Each covers its painted self, which would show from the side.

Shapes are drawn as one looks at the wall: x to the right and y up, both true
lengths, and z out of the wall in map steps, so that turned shapes stay round.
The wall's face is at z=0. In the file it is at x=0 and the room lies toward +x."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

BACK = -0.15  # Shapes start inside the wall, so no edge floats in front of it.


def out(*steps):
    """[(inset, true distance from the wall), ...] for a molding."""
    return [(i, d / TALL) for i, d in steps]


def disc(k, x, y, profile, ink, sides=12):
    k.lathe([(r, d / TALL) for r, d in profile], ink, (x, y), sides)


def screw(k, f, x, y, d):
    disc(k, x, y, [(0.3, d - 0.05), (0.26, d + 0.12), (0, d + 0.15)], f.steel("screw", 0x8C8C86, 0.4, 0.6), 7)


def finish(name, draw, size):
    def build():
        k, f = Plan("fitting"), Finish(name, bevel=0.08)
        with k.within(lambda p: (p[2] * TALL, -p[0], p[1] / TALL)):
            draw(k, f)
        k.done(size, occlusion=1.6, margin=4)
        for full, p in PAINT.items():
            # A lamp has no picture, so the bake leaves it alone.
            if p["glow"]:
                publish(bpy.data.materials[full], p, {})
    return build


# ------------------------------------------------------- signs and push plates


def figures(k, ink, d):
    """A man and a woman, as on the doors of washrooms."""
    for x, outline in ((-1.35, [(-0.75, 0.95), (0.75, 0.95), (0.62, -0.5), (0.45, -2.1), (-0.45, -2.1), (-0.62, -0.5)]),
                       (1.35, [(-0.45, 0.95), (0.45, 0.95), (1.0, -1.1), (0.4, -1.2), (0.35, -2.1), (-0.35, -2.1), (-0.4, -1.2), (-1.0, -1.1)])):
        ring = lambda z: [(x + a, b, z / TALL) for a, b in outline]
        k.loft([ring(d - 0.05), ring(d + 0.14)], ink)
        disc(k, x, 1.62, [(0.52, d - 0.05), (0.52, d + 0.14), (0, d + 0.14)], ink, 10)


def fittings(face, rim, plate, push, figure=None, stain=None):
    """push is how far the plate stands to the right of the sign's middle."""
    def draw(k, f):
        edge = f.steel("rim", rim, 0.6, 0.1)
        worn = {"vary": (stain, 0.8, 0.45)} if stain else {}
        k.molding(rect((-4.4, -3.15), (4.4, 3.15), 0.7), out((0, BACK), (0, 0.75), (0.2, 0.95), (0.6, 0.95), (0.75, 0.65)),
                  edge, top=f.paint("sign", face, 0.45, **worn))
        if figure:
            figures(k, f.paint("figure", figure, 0.45), 0.65)
        steel = f.steel("push", plate, 0.68, 0.1, wear=(0x82827C, 0.25))
        x, y = push, -9.0
        k.molding(rect((x - 2, y - 4.1), (x + 2, y + 4.1), 0.7), out((0, BACK), (0, 0.4), (0.2, 0.6)), steel, top=steel)
        for s in (-1, 1):
            screw(k, f, x, y + s * 3.2, 0.6)
        # The boss of the lock, with its slot.
        disc(k, x + 0.7, y - 1.6, [(0.75, 0.55), (0.7, 0.85), (0, 0.9)], f.steel("lock", 0x74746E, 0.4, 0.6))
        k.block((x + 0.6, y - 2.0, 0.8 / TALL), (x + 0.8, y - 1.2, 0.93 / TALL), f.dark("slot"))
    return draw


# --------------------------------------------------------- the box with lamps


def lamp_box(side, lit):
    """side is +1 where the painted front lies to the right of the box, on left walls."""
    def draw(k, f):
        shell, tray = f.paint("shell", 0xA6A69E, 0.5, wear=(0xD7D7D2, 0.5)), f.paint("tray", 0x8E9188, 0.55)
        backing = f.steel("backing", 0x2A2C2A, 0.7, 0.3)
        # The sprite's box stands out of the wall, so its paint reaches past the foot.
        lo, hi = sorted((-3.2 * side, (6.6 if side > 0 else 5.9) * side))
        k.molding(rect((lo, -9.0 if side > 0 else -8.1), (hi, 6.3), 0.8), out((0, BACK), (0, 0.15), (0.1, 0.25)), backing, top=backing)
        k.molding(rect((-3.2, -6.1), (3.2, 6.1), 0.7), out((0, 0.2), (0, 2.3), (0.3, 2.6), (0.65, 2.6), (0.8, 2.4)), shell, top=tray)
        bezel = f.steel("bezel", 0xE4E4E0, 0.3, 0.3)
        lamps = ((3.7, f.glaze("red", 0xB8401A)),
                 (0.25, f.new("green.glow", 0x18CF18, 0.3, glow=0.9) if lit else f.glaze("green", 0x2C6E62)),
                 (-3.3, f.glaze("blue", 0x2A56B0)))
        for y, lens in lamps:
            disc(k, 0, y, [(1.62, 2.35), (1.62, 2.75), (1.45, 2.9), (1.2, 2.9), (1.15, 2.7)], bezel, 14)
            disc(k, 0, y, [(1.2, 2.7), (1.05, 3.1), (0.6, 3.4), (0, 3.5)], lens, 14)
    return draw


# ------------------------------------------------------------ the blue hatch


def stripes(n, c, r):
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    t = n.math("FRACT", n.math("MULTIPLY", n.math("ADD", y, n.math("MULTIPLY", z, 0.8)), 1 / 2.7))
    red = n.math("MULTIPLY", n.ramp(t, 0.44, 0.48), n.math("SUBTRACT", 1.0, n.ramp(t, 0.95, 0.99)))
    return n.mix(red, c, rgb(0x9A3A28)), r, None


def hatch(k, f):
    board, warning = f.wood("board", 0xA8703C, "y"), f.new("warning.paint", 0xE4E2DC, 0.5, custom=stripes)
    for x, y, half in ((-0.8, 2.45, 6.1), (0.8, -2.45, 5.7)):
        # A strip of wood with the stripes on its face.
        k.molding(rect((x - half, y - 1.75), (x + half, y + 1.75)), out((0, BACK), (0, 1.1), (0.15, 1.25)), board, top=warning)
    grip, foot = f.steel("grip", 0xB09478, 0.4, 0.4), f.paint("foot", 0x7D3C20, 0.5)
    x, top, low = -0.8, -5.6, -15.0
    for y in (top, low):
        k.molding(rect((x - 1, y - 0.8), (x + 1, y + 0.8), 0.25), out((0, BACK), (0, 0.45), (0.15, 0.6)), foot, top=foot)
    k.tube([(x, top, 0.4 / TALL), (x, top, 1.0 / TALL), (x, top - 0.5, 1.6 / TALL), (x, low + 0.5, 1.6 / TALL), (x, low, 1.0 / TALL), (x, low, 0.4 / TALL)], 0.5, grip, 8)


MODELS = {name: entry(finish(name, draw, size), covers, *guesses) for name, draw, size, covers, *guesses in (
    ("door-fittings-olive", fittings(0x4D4138, 0x967159, 0x494949, -5.2, 0x67672F), 128, "28L11", "the two figures"),
    ("door-fittings-blank", fittings(0x514941, 0x967159, 0x4D4D4D, -5.2), 128, "19L12"),
    ("door-fittings-red", fittings(0x5D2C34, 0x967159, 0x494951, -5.2, stain=0x514934), 128, "33L15"),
    ("door-fittings-scarlet", fittings(0xCC3434, 0xCA8B5B, 0x3D3B45, 5.5, 0xFFD070), 128, "35R28", "the two figures"),
    ("lamp-box-left", lamp_box(1, False), 128, "21L24 26L24", "backing plate"),
    ("lamp-box-right", lamp_box(-1, False), 128, "21R24 26R26", "backing plate"),
    ("lamp-box-green-left", lamp_box(1, True), 128, "22L30", "backing plate"),
    ("lamp-box-green-right", lamp_box(-1, True), 128, "22R30", "backing plate"),
    ("hatch-warning-strips", hatch, 128, "26R4"),
)}
