"""Treatment Bed and Operating Table of the hospital maps.

Wards repeat both many times, so they are light: seams, vents and soft edges
are in the textures, and pads that rest on a frame have no underside. Faces
that overhang the floor are closed, or light would leak through their shadow.
The foot of each is towards -Y.
The pedestals are satin, because polished ones mirror the map viewer's ceiling
lights as pleats.
"""

from item_parts import *

USES = ["item_parts.py"]


def block(m, mat, lo, hi, top=None):
    """An upright box. top may be another material."""
    (x, y, z), (X, Y, Z) = lo, hi
    ring = lambda h: [(x, y, h), (X, y, h), (X, Y, h), (x, Y, h)]
    loft(m, mat, [ring(z), ring(Z)], smooth=False, caps=(True, top is None))
    if top:
        m.f([m.v(p) for p in ring(Z)], top, False)


def octagon(lo, hi, cut, inset, z):
    x, y, X, Y = lo[0] + inset, lo[1] + inset, hi[0] - inset, hi[1] - inset
    return [(x + cut, y, z), (X - cut, y, z), (X, y + cut, z), (X, Y - cut, z),
            (X - cut, Y, z), (x + cut, Y, z), (x, Y - cut, z), (x, y + cut, z)]


def cushion(m, mat, lo, hi, cut=1.2, edge=0.9, floor=False):
    """A pad with cut corners and a sloped upper edge."""
    loft(m, mat, [octagon(lo, hi, cut, 0, lo[2]), octagon(lo, hi, cut, 0, hi[2] - edge), octagon(lo, hi, cut * 0.7, edge, hi[2])],
         smooth=False, caps=(floor, True))


def sheet(m, mat, points):
    m.f([m.v(p) for p in points], mat, False)


def line(m, mat, points, half, place):
    """A flat stroke through (x, z) points, set on a face by place."""
    for (x, z), (X, Z) in zip(points, points[1:]):
        sheet(m, mat, [place(x, z - half), place(X, Z - half), place(X, Z + half), place(x, z + half)])


def within(n, lo, hi, axes=(0, 1), soft=0.04):
    """1 inside a rectangle on two of the axes."""
    p, keep = split(n), 1.0
    for a, u, v in zip(axes, lo, hi):
        d = n.math("SUBTRACT", n.math("ABSOLUTE", n.math("SUBTRACT", p[a], (u + v) / 2)), (v - u) / 2)
        keep = n.math("MULTIPLY", keep, n.math("SUBTRACT", 1.0, n.ramp(d, -soft, soft)))
    return keep


def stitched(*pads):
    """A sewn seam just inside the edge of each (lo, hi) pad."""
    def make(n, c, r):
        seams = 0.0
        for (x, y), (X, Y) in pads:
            ring = n.math("SUBTRACT", within(n, (x, y), (X, Y), soft=0.09), within(n, (x + 0.2, y + 0.2), (X - 0.2, Y - 0.2), soft=0.09), clamp=True)
            seams = n.math("MAXIMUM", seams, ring)
        return n.mix(n.math("MULTIPLY", seams, 0.45), c, n.mix(1.0, c, (0.45, 0.45, 0.45), "MULTIPLY")), r, (n.math("MULTIPLY", seams, -1.0), 0.12)
    return make


# ------------------------------------------------------------- treatment bed


def tray_paint(n, c, r):
    """Blue sides over a teal underside."""
    return n.mix(n.ramp(split(n)[2], 11.95, 12.1), rgb(0x206171), c), r, None


def treatment_bed(name, mirrored=False):
    def build():
        look = Look(name)
        steel = look.new("drum.plate", 0xBEBEC2, 0.6, 0.2, bevel=0.3)
        blue = look.new("tray.paint", 0x305D92, 0.38, 0.1, custom=tray_paint, bevel=0.12)
        frame = look.new("frame.plate", 0x93A3AB, 0.42, 0.3, bevel=0.14)
        chrome = look.new("rail.trim", 0xA9C8B4, 0.25, 0.9, bevel=0)
        dark = look.new("base.dark", 0x343436, 0.75, bevel=0)
        pad = look.new("pad.suit", 0xA6A69E, 0.72, custom=stitched(((-3.7, -14.3), (5.5, 5.3))), bevel=0.45)
        pillow = look.new("pillow.suit", 0xDFDFDC, 0.8, bevel=0.6)
        screen = look.new("screen.visor", 0x2F7A62, 0.16, bevel=0)
        trace = look.glow("trace", 0x7FE0C4, 1.0)
        m = Mesh("bed")
        if mirrored:
            m.xf, m.mirror = Matrix.Scale(-1, 4, (1, 0, 0)), True

        m.lathe([(0, 7.3), (1.0, 7.0), (3.4, 5.5), (10.8, 5.0)], steel, axis="z", sides=14, caps=False)
        ring = lambda x, y, z: [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        loft(m, blue, [ring(7.2, 16.2, 10.1), ring(8, 17, 12.1), ring(8, 17, 15)], smooth=False, caps=(True, False))
        loft(m, frame, [ring(8, 17, 15), ring(7.1, 16.1, 15)], smooth=False, caps=(False, False))
        loft(m, blue, [ring(7.1, 16.1, 15), ring(7.1, 16.1, 13.9)], smooth=False, caps=(False, True))
        block(m, dark, (-4.4, -15, 13.9), (6.2, 15, 15.7))
        cushion(m, pad, (-5, -15.6, 15.5), (6.8, 6.6, 16.9))
        cushion(m, pillow, (-5, 7, 15.5), (6.8, 15.6, 17.6), cut=1.6, edge=1.0)

        # The console leans out over the foot, so its screen faces up a little.
        m.prism([(-16.6, 9.15), (-17.4, 8), (-19.2, 8), (-17.6, 15.2), (-16.6, 15.2)], -8, 8, frame, bevel=0)
        face = lambda out: lambda x, z: (x, -19.2 + (z - 8) * 1.6 / 7.2 - out, z)
        panel = lambda mat, out, x, z, X, Z: sheet(m, mat, [face(out)(*p) for p in ((x, z), (X, z), (X, Z), (x, Z))])
        for x, z, X, Z in ((-7.1, 9.0, 2.6, 14.5), (4.6, 9.2, 7.4, 12.1)):
            panel(blue, 0.05, x, z, X, Z)
            panel(screen, 0.1, x + 0.6, z + 0.6, X - 0.6, Z - 0.6)
        panel(blue, 0.05, 3.3, 8.4, 3.9, 14.8)
        line(m, trace, [(-6, 11.4), (-4.4, 11.4), (-3.7, 13.2), (-2.9, 10.3), (-2.2, 11.4), (1.5, 11.4)], 0.16, face(0.15))

        for y, Y in ((1.4, 16.4), (-15.4, -0.4)):
            m.tube([(-7.55, y, 14.8), (-7.55, y, 18.1), (-7.55, y + 0.8, 18.9), (-7.55, Y - 0.8, 18.9), (-7.55, Y, 18.1), (-7.55, Y, 14.8)], 0.36, chrome, sides=5, caps=False)
        # A shelf on a bracket at the head, with a jar on it.
        outline = [(2.5, 10.2), (4.4, 10.2), (10.8, 17.4), (10.6, 20.8), (2.5, 20.8)]
        rows = [[m.v((x, y, z)) for x, y in outline] for z in (8, 8.65)]
        m.grid(rows, blue, wrap=True, smooth=False)
        m.cap(rows[1], frame)
        m.cap(rows[0], blue, flip=True)
        block(m, blue, (2.8, 13, 8.5), (4.4, 15.6, 10.3))
        m.lathe([(8.65, 1.1), (10.9, 1.1), (11.4, 0.75)], chrome, axis="z", at=(8.6, 17.2, 0), sides=6, caps=False)
        m.lathe([(11.4, 0.85), (12.0, 0.85), (12.0, 0)], pillow, axis="z", at=(8.6, 17.2, 0), sides=6, caps=False)
        bake([m.object()], 512, occlusion=3)
    return build


# ----------------------------------------------------------- operating table


def vented(n, c, r):
    """Three slots and a small panel on the outer face of the control box."""
    marks = 0.0
    for z in (12.4, 13.5, 14.6):
        marks = n.math("MAXIMUM", marks, within(n, (22.5, z), (27.2, z + 0.5), (1, 2)))
    marks = n.math("MAXIMUM", marks, within(n, (25.2, 8.4), (27.1, 10.8), (1, 2)))
    return n.mix(marks, c, rgb(0x1C1C1E)), r, (n.math("MULTIPLY", marks, -1.0), 0.12)


def operating_table():
    look = Look("operating-table")
    steel = look.new("column.plate", 0xC7CBC7, 0.6, 0.2, bevel=0.2)
    bright = look.new("fittings.trim", 0xB4BEBE, 0.28, 0.85, bevel=0)
    dark = look.new("frame.dark", 0x3A3A3C, 0.6, bevel=0.1)
    box = look.new("control.paint", 0x515555, 0.5, 0.2, custom=vented, bevel=0.15)
    pad = look.new("pad.suit", 0xBEBA9A, 0.6, custom=stitched(((-8.6, 0.4), (8.6, 20.6)), ((-8.6, 23.4), (8.6, 30.2))), bevel=0.45)
    gray = look.new("slope.suit", 0x86867D, 0.7, bevel=0.3)
    seat = look.new("seat.suit", 0xB2AEA8, 0.75, bevel=0)
    strap_ = look.new("strap.suit", 0x717986, 0.75, bevel=0.1)
    inner = look.new("inner.suit", 0x69716A, 0.75, bevel=0.2)
    white = look.new("case.paint", 0xDEE0DC, 0.45, bevel=0.2)
    screen = look.new("screen.visor", 0x2F7A62, 0.16, bevel=0)
    hose = look.new("hose.grip", 0x2C828E, 0.5, bevel=0)
    trace = look.glow("trace", 0x7FE0C4, 1.0)
    lamp = look.glow("lamp", 0xD2621E, 0.7)
    m = Mesh("table")

    for y in (11, -13):
        m.lathe([(0, 5.1), (1.3, 4.6), (6.9, 4.4), (7.8, 3.5, pad), (16, 3.5, pad)], steel, axis="z", at=(0, y, 0), sides=12, caps=False)

    # Padded top. The head cushion tips up toward the rail behind it.
    block(m, dark, (-9.6, -17, 15.3), (9.6, 22.6, 16.6))
    cushion(m, pad, (-10, -1, 16.5), (10, 22, 18.8), cut=1.4)
    with moved(m, (0, 22.3, 16.5), (17.2, "X")):
        block(m, dark, (-9.4, 0.4, -1), (9.4, 9.3, 0.2))
        cushion(m, pad, (-10, 0, 0), (10, 9.8, 2.5), cut=1.4)
    m.tube([(-9, 30, 19.4), (-8.8, 33.9, 22.2), (-7.9, 34.6, 22.7), (7.9, 34.6, 22.7), (8.8, 33.9, 22.2), (9, 30, 19.4)], 0.42, white, sides=5, caps=False)

    # Each leg support rises toward the foot.
    side = [(-0.4, 16.2), (-0.4, 18.3), (-9.4, 21.6), (-17, 21.9), (-17.9, 21.1), (-17.9, 16.2)]
    for x, X in ((5.8, 11.6), (-11.6, -5.8)):
        for (y, z), (Y, Z), mat in zip(side, side[1:], (inner, gray, pad, white, white)):
            sheet(m, mat, [(X, y, z), (X, Y, Z), (x, Y, Z), (x, y, z)][::-1])
        sheet(m, inner, [(x, y, z) for y, z in side][::-1])
        sheet(m, inner, [(X, y, z) for y, z in side])
        sheet(m, inner, [(x, -17.9, 16.2), (x, -0.4, 16.2), (X, -0.4, 16.2), (X, -17.9, 16.2)])
    sheet(m, seat, [(-5.8, -16.6, 17), (5.8, -16.6, 17), (5.8, -0.4, 17), (-5.8, -0.4, 17)])
    # The foot cushion lies across both, with a strap over it.
    cushion(m, pad, (-11.6, -24.4, 14.8), (11.6, -15.6, 17.5), cut=1.4, floor=True)
    block(m, strap_, (-11.7, -22.4, 15.4), (11.7, -20.4, 17.7))

    # A post at the far edge holds a small screen and a rack.
    m.tube([(-10.6, 15.4, 15.6), (-10.6, 15.4, 21.2), (-8.6, 14.8, 23.2)], 0.6, bright, sides=5, caps=False)
    with moved(m, (-8.1, 14.6, 0), (45, "Z")):
        front = lambda out: lambda x, z: (x, -1.0 - out, z)
        panel = lambda mat, out, x, z, X, Z: sheet(m, mat, [front(out)(*p) for p in ((x, z), (X, z), (X, Z), (x, Z))])
        m.box((-3.7, -1.0, 22.4), (3.7, 1.7, 29.05), white, 0.4)
        m.prism([(1.6, 23), (2.7, 23.8), (2.7, 27.4), (1.6, 28.2)], -2.6, 2.6, white, bevel=0)
        panel(box, 0.04, -3.2, 24, 3.2, 28.4)
        panel(screen, 0.08, -2.8, 24.4, 2.8, 28)
        line(m, trace, [(-2.5, 26.1), (-0.6, 26.1), (0, 27.4), (0.6, 25), (1.1, 26.1), (2.5, 26.1)], 0.15, front(0.12))
        for x, mat in ((-2.6, look.new("button.paint", 0xDF75BA, 0.4, bevel=0)), (-1.8, dark), (2, dark)):
            panel(mat, 0.04, x, 22.9, x + 0.6, 23.5)
    m.tube([(-10.6, 15.4, 20.6), (-10.6, 9, 20.9), (-9.8, 7.6, 22.2)], 0.4, bright, sides=4, caps=False)
    with moved(m, (-9.3, 7.3, 0), (45, "Z")):
        block(m, pad, (-2.3, -0.8, 21.9), (2.3, 0.9, 26))
        for x in (-1.5, -0.5, 0.5, 1.5):
            sheet(m, white, [(x - 0.32, -0.86, 22.5), (x + 0.32, -0.86, 22.5), (x + 0.32, -0.86, 25.3), (x - 0.32, -0.86, 25.3)])

    # An instrument tray is fixed to the head column.
    block(m, dark, (3.6, 6.2, 8.2), (11.5, 19.8, 10.1), top=bright)
    sheet(m, pad, [(4.1, 6.7, 10.2), (11, 6.7, 10.2), (11, 19.3, 10.2), (4.1, 19.3, 10.2)])
    m.lathe([(10.2, 1.1), (12.1, 2.0), (10.8, 0)], bright, axis="z", at=(8, 17, 0), sides=8, caps=False)
    for x, y, turn in ((5.6, 12.6, -8), (7, 12.2, 6)):
        with moved(m, (x, y, 10.35), (turn, "Z")):
            sheet(m, box, [(-0.24, -1, 0), (0.24, -1, 0), (0.24, 2.2, 0), (-0.24, 2.2, 0)])
            sheet(m, white, [(-0.3, -1, 0), (0, -2.5, 0), (0.3, -1, 0)])
    block(m, white, (5, 7.2, 10.2), (10, 9.4, 11.6))
    block(m, strap_, (8.6, 10.6, 10.2), (10.4, 13.6, 10.7))

    # A control box hangs under the head, with its cable looped to the tray.
    block(m, box, (8.9, 21.6, 7), (11.2, 28, 16.5))
    m.lathe([(11.2, 0.95), (11.6, 0.7), (11.7, 0)], lamp, axis="x", at=(0, 23.6, 9.6), sides=6, caps=False, flow=1)
    m.tube([(10.1, 23.6, 7.2), (10.2, 22.6, 3.6), (10.1, 20.6, 3.3), (10, 18.6, 8.3)], 0.26, dark, sides=4, caps=False)

    # A floor pedal and its hose.
    lo, hi = (6.4, -0.4, 0), (11.7, 8, 2.45)
    cushion(m, white, lo, hi, cut=1.2, edge=0.6)
    for x in (7.1, 9.3):
        m.prism([(6.8, 2.4), (6.8, 3.75), (2.2, 2.9), (2.2, 2.4)], x, x + 1.7, box, bevel=0)
    m.tube([(3.4, 6.6, 0.7), (1.2, 5, 0.5), (0.4, 2.4, 0.5), (1.5, 0.2, 0.5), (4, -0.4, 0.5), (7, 1.2, 0.7)], 0.38, hose, sides=4, caps=False)
    bake([m.object()], 1024, occlusion=3)


def entry(build, tags, *inferred):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags, "inferred": list(inferred)}


BED = ("side under the rails", "head end", "shelf bracket", "jar", "trace on the screen")
MODELS = {
    "treatment-bed": entry(treatment_bed("treatment-bed"), ["03F249", "03F250"], *BED),
    "treatment-bed-mirrored": entry(treatment_bed("treatment-bed-mirrored", True), ["03F251", "03F252"], *BED),
    "operating-table": entry(operating_table, ["03F253", "03F254", "03F255"], "far side", "back of the monitor and its arm",
                             "rack", "instruments", "pedal and hose", "trace on the screen"),
}
