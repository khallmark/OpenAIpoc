"""Wooden desks in two halves, an end with a deep drawer and an end on two legs.

Sprites 01F234 to 01F236, 02F59 to 02F65, 04F192 to 04F199 and 19F74 to 19F75. The
halves meet at x = 12 of the drawer end and x = -12 of the leg end. The front is +y.
Where the sprites show the drawer pulled out, it stands past the top."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

TOP = 13
# The boards of the top from back to front: where each ends, and its color.
BOARDS = ((-6.4, 0x874C3D), (-2.7, 0x7F472D), (.9, 0x844A36), (3.7, 0x945444), (6.6, 0xA26E44), (8.6, 0xAC7662), (10, 0x9C6546))


def boards(shift):
    """The boards run on into the other half, whose grain starts where this one ends."""
    def make(n, c, r):
        at = n.new("VectorMath", {0: n.pos, 1: (shift, 0, 0)}, operation="ADD").outputs[0]
        y = n.math("MULTIPLY", n.new("SeparateXYZ", {0: at}).outputs[1], -1.0)
        c, seam = rgb(BOARDS[0][1]), None
        for (edge, _), (_, color) in zip(BOARDS, BOARDS[1:]):
            c = n.mix(n.math("GREATER_THAN", y, edge), c, rgb(color))
            near = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", y, edge)), 0.03, 0.16)
            seam = near if seam is None else n.math("MINIMUM", seam, near)
        fine = n.new("VectorMath", {0: at, 1: (0.10, 1.5, 1.5)}, operation="MULTIPLY").outputs[0]
        s = n.noise(1.0, 4, fine, 0.6, 0.35)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.36, 0.66), 0.5), c, n.mix(1.0, c, (0.50, 0.42, 0.36), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, seam), 0.55), c, rgb(0x3A1A0E))
        return c, n.math("ADD", r, n.math("MULTIPLY", s, 0.12)), (seam, 0.03)
    return make


class Desk(Finish):
    def __init__(self, model, joint):
        super().__init__(model)
        self.top = self.new("top.paint", 0x844A36, 0.38, bevel=0, custom=boards(12 - 12 * joint))
        self.leg = self.wood("leg", 0x925440, "z")
        self.rail = self.wood("rail", 0x784430)
        self.cross = self.wood("cross", 0x784430, "y")
        self.side = self.wood("side", 0xA36F4A, "y")
        self.face = self.wood("face", 0x8F503C)
        self.panel = self.wood("panel", 0x834A36)
        self.lining = self.wood("lining", 0x563427, "y")
        self.foot = self.dark("foot")
        self.edge = self.steel("edge", 0x9AA59E, 0.4, 0.6)
        self.grip = self.chrome("grip")


def table(k, f, joint):
    """The top, with an eased edge on three sides and a flat one at the joint."""
    side = [(9.75, 11.6), (10, 11.8), (10, 12.75), (9.8, 13)]
    outline = [*side, *[(-y, z) for y, z in side[::-1]]]
    ring = lambda x, cut: [(x * joint, max(cut - 10, min(10 - cut, y)), max(11.6 + cut * .6, min(TOP - cut * .6, z))) for y, z in outline]
    k.loft([ring(.1 - E, .3), ring(.35 - E, 0), ring(E, 0)], f.top)


def leg(k, f, x, y):
    k.block((x - .7, y - .7, .35), (x + .7, y + .7, 11.6), f.leg)
    k.block((x - .5, y - .5, 0), (x + .5, y + .5, .35), f.foot)


def drawer(k, f):
    """An open box behind a front with a metal edge and a bow handle."""
    x, X, y, Y, z, Z = -7.0, 4.3, -6.7, 7.0, 1.7, 9.4
    for lo, hi in (((x, y, z), (x + .4, Y, Z)), ((X - .4, y, z), (X, Y, Z))):
        k.block(lo, hi, f.side)
    k.block((x + .4, y, z), (X - .4, y + .4, Z), f.side)
    k.block((x + .4, y + .4, z), (X - .4, Y, z + .3), f.lining)
    k.board((x - .1, Y), (X + .1, Y + .6), (z - .2, 10.4), f.face, ease=.12)
    for lo, hi in (((x - .15, z - .2), (x + .2, 10.45)), ((X - .2, z - .2), (X + .15, 10.45)), ((x + .2, 10.15), (X - .2, 10.45))):
        k.block((lo[0], Y - .05, lo[1]), (hi[0], Y + .72, hi[1]), f.edge)
    mid = (x + X) / 2
    k.tube([(mid - 2.2, Y + .5, 8.4), (mid - 2.1, Y + 1.0, 8.4), (mid + 2.1, Y + 1.0, 8.4), (mid + 2.2, Y + .5, 8.4)], .24, f.grip, 6)


def drawer_end(pulled=0):
    def draw(k, f):
        table(k, f, 1)
        for x in (-7.8, 5.3):
            for y in (-7.2, 7.2):
                leg(k, f, x, y)
        # A back, a wall beside the knees, and rails under the top.
        k.block((-7.1, -7.5, 1.5), (4.6, -7.1, 11.6), f.panel)
        k.block((4.75, -6.5, 1.5), (5.15, 6.5, 11.6), f.lining)
        k.block((-8.1, -6.5, 10.3), (-7.5, 6.5, 11.6), f.cross)
        k.block((-7.1, 6.9, 10.75), (4.6, 7.5, 11.6), f.rail)
        for y in (-7.2, 7.2):
            k.block((6, y - .35, 10.4), (E, y + .35, 11.6), f.rail)
        with k.at((0, pulled, 0)):
            drawer(k, f)
    return draw, 1


def leg_end():
    def draw(k, f):
        table(k, f, -1)
        for y in (-7.2, 7.2):
            leg(k, f, 7.8, y)
            k.block((-E, y - .35, 10.4), (7.1, y + .35, 11.6), f.rail)
        k.block((7.45, -6.5, 10.4), (8.15, 6.5, 11.6), f.cross)
        k.block((7.45, -6.5, 2.6), (8.15, 6.5, 3.4), f.cross)
    return draw, -1


# ------------------------------------------------------- what stands on them


def lying(k, f, spot, yaw, name, color, size):
    with k.at(spot, yaw):
        book(k, f, name, color, size)


def open_book(k, f, w, d, cover, pages):
    """Two rounded heaps of pages on open covers."""
    k.block((-w - .15, -d - .15, 0), (w + .15, d + .15, .12), cover)
    for s in (-1, 1):
        arch = [(.02, .3), (.25, .5), (.55, .5), (.85, .36), (1, .22)]
        ring = lambda y: [(s * w * a, y, .12 + h) for a, h in arch] + [(s * w, y, .12), (s * w * .02, y, .12)]
        k.loft([ring(-d), ring(d)], pages)


def folders(k, f):
    white, blue, gray, teal = f.paper("binder", 0xDDCDBE), f.paper("print", 0x3D6FCB), f.leather("binder-gray", 0x8A8D90), f.leather("binder-teal", 0x1F8583)
    page, label = f.paper("page"), f.paper("label", 0xEFEFEA)
    x = -9.3
    for w, high, cover in ((1.5, 3.6, teal), (1.5, 4.5, white), (1.3, 4.4, white), (1.2, 4.7, gray), (1.4, 4.3, gray)):
        k.block((x + .12, -8.4, TOP + .08), (x + w - .12, -4.5, TOP + high - .15), page)
        for a in (x, x + w - .16):
            k.block((a, -8.5, TOP), (a + .16, -4.3, TOP + high), cover)
        k.block((x + .16, -4.5, TOP), (x + w - .16, -4.25, TOP + high), cover)
        if cover == white:
            for row in range(4):
                k.block((x + .3 + row % 2 * .4, -4.27, TOP + .8 + row * .85), (x + .75 + row % 2 * .4, -4.2, TOP + 1.3 + row * .85), blue)
        else:
            k.block((x + .3, -4.27, TOP + high * .55), (x + w - .3, -4.18, TOP + high * .85), label)
        x += w + .06
    with k.at((-4.0, -.3, TOP), -14):
        open_book(k, f, 3.9, 2.7, f.leather("cover", 0x9A6A55), f.paper("pages", 0xC4AE98))


def papers(k, f):
    with k.at((8.2, -6.4, TOP), 8):
        folder(k, f, "green", 0x0B8A3C, 2.4, 2.6)
    page = f.paper("page")
    for spot, yaw in (((8.6, -.9, TOP), -24), ((8.3, -1.1, TOP + .12), -8)):
        with k.at(spot, yaw):
            k.block((-1.9, -2.5, 0), (1.9, 2.5, .1), page)
    lying(k, f, (2.4, -6.6, TOP), 14, "brown", 0x7A3426, (4, 5, .9))
    lying(k, f, (2.5, -6.5, TOP + .9), -8, "red", 0x9C4634, (3.6, 4.6, .7))
    with k.at((1.3, -1, TOP), 32):
        folder(k, f, "blue", 0x2B68CF, 2.5, 2.9)


def books(k, f):
    lying(k, f, (2, -6.4, TOP), 20, "green", 0x3C7424, (3.6, 4.6, 1.3))
    lying(k, f, (7.6, -4.6, TOP), -15, "maroon", 0x82301F, (4.2, 5.4, .9))
    lying(k, f, (7.7, -4.7, TOP + .9), 8, "red", 0x9C4634, (3.8, 4.8, .7))
    lying(k, f, (5.6, 2.6, TOP), 82, "scarlet", 0xC4200F, (3.6, 4.8, 1))
    lying(k, f, (5.5, 2.7, TOP + 1), 70, "orange", 0xCB6A2A, (3.2, 4.4, .6))


def stack(k, f):
    lying(k, f, (0, -4, TOP), 5, "maroon", 0x6A1C18, (4.6, 6, 1.1))
    lying(k, f, (.1, -4, TOP + 1.1), -6, "moss", 0x47503E, (4.4, 5.8, .9))
    lying(k, f, (0, -4.1, TOP + 2), 10, "scarlet", 0xC82A18, (4.2, 5.6, 1))


FAN, TURN, HUB = (-1, -4.6), -25, TOP + 4.5 / TALL


def upright(high):
    """Lays the axis of a turned shape along +y, at this height."""
    return lambda p: (p[0], p[2] * TALL, high + p[1] / TALL)


def fan(k, f):
    pale, dark, wire = f.paint("fan", 0xDCCDB8, 0.4), f.dark("motor", 0x3A3C40), f.steel("guard", 0xC4C0BA, 0.3, 0.6)
    with k.at((*FAN, 0), TURN):
        k.board((-2.7, -1.9), (2.7, 3.3), (TOP, TOP + .5), pale, corner=.5, ease=.2)
        k.tube([(0, -1, TOP + .4), (0, -1.5, TOP + 1.7), (0, -1.6, HUB)], [.55, .42, .42], dark, 7)
        with k.within(upright(HUB)):
            k.lathe([(0, -1.65), (.7, -1.6), (1.1, -1.2), (1.2, -.6), (.9, -.35), (0, -.35)], dark, sides=12)
            # The rim of the cage is a broad pale band.
            k.lathe([(3.2, -.3), (3.45, -.3), (3.5, 0), (3.45, .35), (3.2, .35), (3.2, -.3)], pale, sides=20)
            for r, z in ((2.2, .62), (2.2, -.42)):
                with k.at((0, 0, z)):
                    k.ring(r, .08, wire, 16, 3)
            for i in range(8):
                a = (i + .5) * TAU / 8
                at = lambda r, z: (r * cos(a), r * sin(a), z)
                k.tube([at(.6, .7), at(2.2, .62), at(3.3, .3)], .08, wire, 3, caps=False)
                k.tube([at(3.3, -.25), at(2.2, -.42), at(.8, -.45)], .08, wire, 3, caps=False)
            k.lathe([(.75, .62), (.75, .78), (.5, .88), (0, .9)], f.paint("badge", 0xCF4A22), sides=10)


def blades(f):
    """A node of its own around the hub. The viewer turns a node called spin about
    the way it faces."""
    k, blade = Plan("spin"), f.paint("blade", 0x8F8A84, 0.4)
    with k.within(upright(0)):
        k.lathe([(0, -.3), (.55, -.3), (.55, .5), (0, .5)], f.dark("motor", 0x3A3C40), sides=8)
        for i in range(4):
            with k.at((0, 0, 0), i * 90):
                flat = [(.4, -.4), (1.4, -.85), (2.7, -.75), (3.0, .15), (2.4, 1.2), (1.1, .9), (.4, .35)]
                k.loft([[(x, y, .1 + y * .17 + lift) for x, y in flat] for lift in (0, .05)], blade)
    ob = k.mesh.object()
    x, y = FAN
    ob.matrix_world = Matrix.Translation((x, -y, HUB * TALL)) @ Matrix.Rotation(math.radians(-TURN), 4, "Z")
    return ob


def desk(name, end, tags, item=None, turning=None):
    draw, joint = end

    def build():
        k, f = Plan("desk"), Desk(name, joint)
        draw(k, f)
        if item:
            item(k, f)
        parts = [k.mesh.object(), *([turning(f)] if turning else [])]
        for ob in parts:
            ob.data.set_sharp_from_angle(angle=math.radians(38))
        bpy.context.view_layer.update()
        bake(parts, 512, occlusion=3.0, margin=4)
    return entry(build, tags, "underside")


OUT = 3.7  # the handle just stays inside the tile
MODELS = {name: desk(name, *rest) for name, *rest in (
    ("desk-drawer", drawer_end(), "01F236 02F59 02F63 02F65"),
    ("desk-drawer-open", drawer_end(OUT), "01F235 02F60 19F74"),
    ("desk-drawer-fan", drawer_end(), "04F193 04F199", fan, blades),
    ("desk-drawer-papers", drawer_end(), "04F194", papers),
    ("desk-drawer-books", drawer_end(OUT), "04F195", books),
    ("desk-legs", leg_end(), "01F234 02F61 02F62 02F64 19F75"),
    ("desk-legs-folders", leg_end(), "04F192", folders),
    ("desk-legs-stack", leg_end(), "04F196", stack),
)}
