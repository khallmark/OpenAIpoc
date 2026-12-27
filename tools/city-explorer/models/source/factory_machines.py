"""Factory machines: an old terminal on a ribbed stand, a gauge bench between two
towers, a roller press between two cheeks and a control kiosk on a T-shaped plan.

Sprites 21F111 to 21F115 are one terminal turned five ways, and 25F91 to 25F95 are
the same in the drab paint of the Flyer Factory. 23F51, 23F54 and 23F62 are the bench,
the press and the kiosk. The front is +y. The kiosk has two, +y and +x."""

from tabletop_parts import *
from tabletop_parts import _mean

USES = ["tabletop_parts.py"]

SIDES = {
    "front": lambda away: lambda p: (p[0], away + p[2], p[1]),
    "back": lambda away: lambda p: (-p[0], -away - p[2], p[1]),
    "right": lambda away: lambda p: (away + p[2], -p[0], p[1]),
    "left": lambda away: lambda p: (-away - p[2], p[0], p[1]),
}


def on(k, side, away):
    """Draw on an upright side: x to the right as seen from outside, y up, z out."""
    return k.within(SIDES[side](away))


def plate(k, x, y, X, Y, h, ink, sink=.06, ease=0):
    """A panel on the current side, without the back that nobody sees."""
    ring = lambda z, e: [(x + e, y + e, z), (X - e, y + e, z), (X - e, Y - e, z), (x + e, Y - e, z)]
    k.loft([ring(-sink, 0), ring(h, ease)], ink, caps=False)
    k.face(ring(h, ease), ((x + X) / 2, (y + Y) / 2, -1), ink)


def frame(k, x, y, X, Y, w, h, ink, v=None):
    """Four bars round an opening. The upright ones are w wide, the others v high."""
    v = v or w / TALL
    plate(k, x, y, x + w, Y, h, ink)
    plate(k, X - w, y, X, Y, h, ink)
    plate(k, x + w, y, X - w, y + v, h, ink)
    plate(k, x + w, Y - v, X - w, Y, h, ink)


def lamps(k, x, y, X, Y, rows, inks, h=.12, fill=.62):
    """Rows of small lights, the top row first. A space leaves a gap."""
    dx, dy, gap = (X - x) / len(rows[0]), (Y - y) / len(rows), (1 - fill) / 2
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            if c != " ":
                plate(k, x + (j + gap) * dx, Y - (i + 1 - gap) * dy, x + (j + 1 - gap) * dx, Y - (i + gap) * dy, h, inks[c])


def light(f, name, color, strength):
    full = f"{f.model}.{name}.glow"
    if full not in PAINT:
        material(full, color, glow=strength)
    return full


# ---------------------------------------------------------------- terminal

# The original stands 20 steps tall, which would reach into the storey above. The
# stand gives up the two steps that the floor takes.
FACE = ((5.3, 17.85), (10, 11.85))  # upper and lower edge of the screen's frame, y and z


def reflection(at, size, color):
    """The soft window that shines in the curved glass of the sprites."""
    def make(n, c, r):
        away = n.new("VectorMath", {0: n.pos, 1: (at[0], -at[1], at[2] * TALL)}, operation="SUBTRACT").outputs[0]
        far = n.new("VectorMath", {0: n.new("VectorMath", {0: away, 1: tuple(1 / s for s in size)}, operation="MULTIPLY").outputs[0]}, operation="LENGTH").outputs["Value"]
        near = n.math("SUBTRACT", 1.0, n.ramp(far, .35, 1.0))
        return n.mix(n.math("MULTIPLY", near, .92), c, rgb(color)), r, None
    return make


def terminal(name, hues):
    def build():
        k, f = Plan(name), Finish(name, .14)
        speck = dict(vary=(hues["speck"], 1.1, .55), grime=(hues["dark"], .5))
        shell = f.paint("shell", hues["shell"], .5, **speck)
        stand = f.paint("stand", hues["stand"], .6, **speck)
        rib = f.steel("rib", hues["rib"], .5, .5, vary=(hues["speck"], 1.4, .5))
        rim = f.steel("rim", hues["rim"], .42, .3, vary=(hues["fleck"], .8, .5))
        foot = f.steel("foot", hues["foot"], .55, .25, vary=(hues["speck"], 1.2, .35))
        tread = f.chrome("tread", 0xC6CCCC, .25)
        dark = f.dark("recess", hues["dark"], .7)
        glass = f.pane("screen", hues["glass"], custom=reflection((3.4, 7.3, 15), (2.6, 4, 3.4), hues["shine"]))

        # A wedge of a foot runs out under the screen.
        k.prism([(-7.8, 0), (5, 0), (5, .7), (1.2, 1.7), (-7.8, 1.7)], "x", -10, 10, foot)
        with k.within(lambda p: (p[0], 5 - p[1] * 3.8, .7 + p[1] + p[2])):
            plate(k, -2.8, .08, 1.2, .92, .22, tread)
        # The stand, with ribs round its sides and back.
        k.block((-9, -7.1, 1.7), (9, 1.3, 10.6), stand)
        for z in (2.7, 4.5, 6.3, 8.1):
            k.block((-9.7, -7.7, z), (9.7, .7, z + .55), rib)
        with on(k, "front", 1.3):
            plate(k, -8.6, 1.9, -3, 10.3, .45, stand, ease=.15)
            plate(k, 3.2, 1.9, 8.6, 10.3, .45, stand, ease=.15)
            plate(k, 1.5, 1.7, 3.0, 10.4, .05, dark)
        k.tube([(-.75, 1.3, 1.6), (-.75, 1.3, 10.6)], 1.9, rib, 12)

        # The head leans back and falls away to the rear.
        (y0, top), (y1, low) = FACE
        body = [(y1 - 1.9, low + .25), (6, 10.7), (1.5, 9.9), (-9.1, 6.8), (-9.6, 7.4), (-9.6, 13.4), (-9, 14.2), (y0 - 1.9, top - .4)]
        ring = lambda x, e: [(x, y + (e if y < -5 else 0), z + (-e if z > 13 else e if z < 11 else 0) * .5) for y, z in body]
        k.loft([ring(-9.9, .35), ring(-9.5, 0), ring(9.5, 0), ring(9.9, .35)], shell)
        # Grooves in the lid, seen as raised bands between them.
        lid = lambda y: 14.2 + (y + 9) * (top - .4 - 14.2) / (y0 - 1.9 + 9)
        band = lambda y, Y, x, X, h: k.prism([(y, lid(y) - .1), (y, lid(y) + h), (Y, lid(Y) + h), (Y, lid(Y) - .1)], "x", x, X, shell)
        for y in (1.1, 2.4):
            band(y, y + .7, -9.5, 9.5, .22)
        for s in (-1, 1):
            for x in (6.6, 8.2):
                band(-8.7, .6, *sorted((s * x, s * (x + .7))), .22)
        band(-6.6, -1.2, -4.4, 4.4, .16)

        # The screen's frame. Local y runs up the slope from its lower edge.
        dy, dz = y0 - y1, top - low
        run = math.hypot(dy, dz * TALL)
        up, out = (dy / run, dz * TALL / run), (dz * TALL / run, -dy / run)
        with k.within(lambda p: (p[0], y1 - .75 + p[1] * up[0] + p[2] * out[0], low - .45 + .75 / TALL * .6 + (p[1] * up[1] + p[2] * out[1]) / TALL)):
            H, W = run - .35, 10
            for lo, hi in (((-W, 0), (W, 1.5)), ((-W, H - 1.5), (W, H)), ((-W, 1.5), (-W + 1.5, H - 1.5)), ((W - 1.5, 1.5), (W, H - 1.5))):
                k.block((lo[0], lo[1], -1.3), (hi[0], hi[1], .45), rim)
            for s in (-1, 1):
                for v in (.75, H - .75):
                    with k.at((s * (W - .75), v, .45)):
                        k.lathe([(.34, 0), (.24, .16), (0, .18)], dark, sides=6)
            # A shallow dome of glass, set back in the frame.
            n, m = 8, 5
            at = lambda i, j: (-W + 1.4 + i * (2 * W - 2.8) / n, 1.4 + j * (H - 2.8) / m, -.45 + .65 * sin(pi * i / n) ** .6 * sin(pi * j / m) ** .6)
            with k.part():
                for i in range(n):
                    for j in range(m):
                        k.face([at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], (0, H / 2, -40), glass)

        # The back: a sunken panel above three slats.
        with on(k, "back", 9.6):
            plate(k, -7.4, 8, 7.4, 13, .05, dark)
            frame(k, -8, 7.6, 8, 13.3, .8, .28, shell)
            plate(k, -1.6, 9, 2.4, 11.4, .16, rib)
        with on(k, "back", 7.1):
            for z in (2.0, 3.6, 5.3):
                plate(k, -8, z, 8, z + .5, .1, dark)
        for side in ("left", "right"):
            with on(k, side, 9.9):
                plate(k, -3 if side == "right" else -5, 9.6, 5 if side == "right" else 3, 12.6, .06, dark)
                for i in range(4):
                    plate(k, -2.6 if side == "right" else -4.6, 9.95 + i * .66, 4.6 if side == "right" else 2.6, 10.25 + i * .66, .18, shell)
        k.done(512, occlusion=4, margin=4)
    return build


# ------------------------------------------------------------- gauge bench


def bench(name):
    def build():
        k, f = Plan(name), Finish(name, .14)
        k.place = lambda p: (p[0], p[1], p[2] * .78)
        steel = f.steel("tower", 0x8FA5C4, .36, .45, vary=(0xB9C0C4, .35, .6), grime=(0x596878, .35))
        cap = f.steel("cap", 0x93BEE6, .28, .4, vary=(0xC4D4E0, .5, .5))
        edge = f.steel("edge", 0xA7ACA8, .3, .6)
        navy = f.paint("navy", 0x34437A, .45)
        dark, vent = f.dark("recess", 0x23292B), f.paint("vent", 0x6C6660, .6, vary=(0x4C4A3C, 1.2, .6))
        green, teal = f.pane("screen", 0x3E8C70, vary=(0x55B090, .7, .6)), f.paint("teal", 0x12463C, .4)
        inks = {"g": f.paint("green", 0x2E8A6A, .3), "b": f.paint("blue", 0x5C84C4, .3), "k": teal, "o": f.paint("orange", 0xC87038, .35),
                "y": f.paint("gold", 0xD0A45C, .35), "w": f.paint("pale", 0xA9B6C2, .3)}
        red = f.pane("red", 0x5A0C08)

        for s in (-1, 1):
            a, b = sorted((s * 5.2, s * E))
            k.block((a, -4.2, 0), (b, 3.9, 11.3), steel)
            k.board((a, -4.2), (b, 4.2), (11.3, 12), cap, ease=.3)
            with on(k, "front", 3.9):
                frame(k, a, .3, b, 11.3, .7, .3, edge)
                plate(k, a + .7, 8.7, b - .7, 10.9, .1, vent)
                for z in (9.0, 9.6, 10.2):
                    plate(k, a + 1.1, z, b - 1.1, z + .32, .22, dark)
                plate(k, a + .7, .75, b - .7, 8.4, .12, navy)
                lamps(k, a + 1, 3.6, a + 4, 8.1, ("kgk", "gkb", "kbg", "bkk"), inks, .2)
                # A lit tube beside the lamps, and pilot lights at its foot.
                plate(k, a + 4.4, 3.2, a + 5.5, 8.1, .28, inks["b"])
                plate(k, a + 4.7, 3.5, a + 5.2, 6.9, .36, inks["w"])
                lamps(k, a + .9, 1.0, b - .9, 2.7, ("o yy", "gok "), inks, .24)
        # The bench between the towers stands back, under a sloping panel.
        k.block((-5.2, -4.2, 0), (5.2, .4, 3), navy)
        k.prism([(-4.2, 3), (.9, 3), (.9, 3.5), (-1.6, 7.5), (-2, 9.6), (-4.2, 9.6)], "x", -5.2, 5.2, vent)
        with k.within(lambda p: (p[0], .9 - p[1] * .53 + p[2] * .93, 3.5 + p[1] * .85 + p[2] * .33)):
            plate(k, -4.7, .2, 4.7, 4.4, .1, navy)
            plate(k, -1.8, .5, 4, 4, .3, edge)
            plate(k, -1.4, .75, 3.6, 3.75, .36, green)
            lamps(k, -4.4, .5, -2.1, 4, ("kg", "bk", "gw"), inks, .3)
        with on(k, "front", -1.6):
            for x in (-3.4, -1.1, 1.2, 3.5):
                plate(k, x - .8, 7.7, x + .8, 9.2, .35, dark)
        with on(k, "front", .4):
            plate(k, -4.6, .5, 4.6, 2.6, .12, dark)
            lamps(k, -4.4, .7, 4.4, 2.4, ("kbkgkbk",), inks, .2)
        k.block((-3.2, -3.4, 9.6), (.8, -2.1, 10.3), red)
        k.block((-5, -3.8, 9.6), (-3.8, -2, 10), edge)
        # A service panel closes the back.
        with on(k, "back", 4.2):
            plate(k, -10.8, .9, 10.8, 9, .08, vent)
            for z in range(5):
                plate(k, -4.6, 3 + z, 4.6, 3.45 + z, .22, dark)
            for x in (-10.2, 10.2):
                for z in (1.5, 8.4):
                    plate(k, x - .3, z - .18, x + .3, z + .18, .2, edge)
        k.done(512, occlusion=4, margin=4)
    return build


# ------------------------------------------------------------ roller press


def press(name):
    def build():
        k, f = Plan(name), Finish(name, .16)
        k.place = lambda p: (p[0], p[1], p[2] * .87)
        teal = f.paint("cheek", 0x2F7F8C, .42, vary=(0x5A8298, .8, .5), grime=(0x1C4650, .4))
        edge = f.paint("edge", 0x7E98D0, .3, vary=(0x9ABCE2, .5, .6))
        slate = f.paint("frame", 0x4F6674, .5, vary=(0x57828F, .7, .5), grime=(0x2A3840, .5))
        blue, liner = f.paint("blue", 0x3450CC, .3), f.paint("liner", 0x2D74E8, .3)
        felt = f.paint("web", 0x3A9A8E, .5, vary=(0x2C7C62, 1.0, .6))
        roller = f.chrome("roller", 0xDDE6EC, .16)
        dark, seam = f.dark("recess", 0x2A2F38), f.paint("seam", 0x33456F, .4, vary=(0x0A7A68, 1.2, .8))
        gray, pale = f.steel("gray", 0x969A9A, .4, .5), f.paint("pale", 0x8FA6C8, .35)

        for s in (-1, 1):
            a, b = sorted((s * 8.9, s * 11.3))
            k.board((a, -4.3), (b, 4.9), (1, 16), teal, ease=.35)
            k.board((a - .15, -4.7), (b + .15, 5.2), (14.9, 16.1), edge, ease=.4)
            a, b = sorted((s * 8.5, s * E))
            for y, Y in ((-5.7, -3), (3.2, 5.9)):
                k.board((a, y), (b, Y), (0, 1.5), edge, ease=.35)
            with on(k, "right" if s > 0 else "left", 11.3):
                # Two sunken panels with a dark band between them.
                lo, hi = (-4.7, 4.1) if s > 0 else (-4.1, 4.7)
                frame(k, lo, 1.6, hi, 14.6, .7, .3, edge)
                plate(k, lo + .4, 5.9, hi - .4, 6.9, .42, seam)
        # The bed: a blue trough with a polished roller along its front.
        k.prism([(-4.1, 9.6), (3.4, 9.6), (3.9, 10.4), (3.2, 11.6), (-4.1, 11.6)], "x", -8.9, 8.9, slate)
        k.block((-8.9, -4.1, 11.6), (8.9, -2.6, 13.2), edge)
        k.block((-8.9, 1.6, 11.6), (8.9, 2.4, 12.5), blue)
        with k.within(lambda p: (p[0], p[1], 11.6 + p[2])):
            k.block((-8.9, -2.6, 0), (8.9, 1.6, .3), liner)
            k.block((-7, -2.0, .3), (5.6, .9, .7), felt)
            for i in range(5):
                k.block((-6.4 + i * 2.6, -2.2, .7), (-5.7 + i * 2.6, 1.1, .95), blue)
        k.tube([(-8.9, 3.5, 11.7), (8.9, 3.5, 11.7)], 1.55, roller, 16)
        # Under it an open bay, with the drive on a low chest.
        k.block((-8.9, -4.1, 7.2), (8.9, -2.6, 9.6), dark)
        k.block((-8.9, -4.1, 0), (8.9, 3.1, 6.2), slate)
        k.block((-8.9, -2.6, 6.2), (8.9, 2.8, 6.45), dark)
        k.tube([(-6.6, 0, 7.45), (-.4, 0, 7.45)], 1.75, pale, 12)
        k.tube([(-.4, 0, 7.45), (1.4, 0, 7.45)], 1.2, gray, 10)
        k.block((1.4, -1.8, 6.45), (4.4, 2.0, 8.6), teal)
        k.tube([(5.4, .2, 6.4), (5.4, .2, 9.6)], .8, gray, 8)
        k.tube([(7.2, .2, 6.4), (7.2, .2, 9.6)], .8, gray, 8)
        with on(k, "front", 3.1):
            frame(k, -8.6, .8, 8.6, 6, .6, .35, edge)
            plate(k, -7.7, 2.3, -4.7, 5.2, .3, gray, ease=.2)
            plate(k, -4.2, 2.3, 1.2, 5.2, .2, teal)
            plate(k, -3.6, 3.7, .6, 4.8, .34, dark)
            plate(k, 1.7, 3.6, 4.6, 5.2, .3, pale, ease=.2)
            plate(k, 5.1, 2.3, 7.7, 5.2, .3, gray, ease=.2)
            plate(k, 5.6, 3.1, 7.2, 4.5, .4, dark)
            lamps(k, -7.6, 1.35, 7.6, 2.1, ("b wb  b w b",), {"b": blue, "w": gray}, .3, .7)
        with on(k, "back", 4.1):
            plate(k, -8.2, .8, 8.2, 11.4, .12, slate)
            for z in range(6):
                plate(k, -6, 3 + z, 6, 3.5 + z, .3, dark)
            for x in (-7.4, 7.4):
                plate(k, x - .35, 9.6, x + .35, 10.1, .3, gray)
        k.done(512, occlusion=4, margin=4)
    return build


# ----------------------------------------------------------- control kiosk

BAR, STEM = ((-9.5, -11.4), (10.5, -3.5)), ((-3.5, -3.5), (2.5, 7.5))


def tee(e=0):
    """The plan of the kiosk, grown by e, counterclockwise from the far left."""
    (x, y), (X, Y) = BAR
    (a, _), (b, B) = STEM
    return [(x - e, y - e * .8), (X + e, y - e * .8), (X + e, Y + e), (b + e, Y + e), (b + e, B + e), (a - e, B + e), (a - e, Y + e), (x - e, Y + e)]


def kiosk(name):
    def build():
        k, f = Plan(name), Finish(name, .14)
        roof = f.paint("roof", 0x57543E, .75, vary=(0x5C6257, 1.3, .8), grime=(0x33291F, .4))
        plinth = f.paint("plinth", 0x4D3F2E, .75, vary=(0x57543E, 1.2, .8), grime=(0x241E18, .5))
        steel = f.steel("frame", 0x58809A, .42, .3, vary=(0x4D6CA0, .5, .5))
        blue, slate = f.paint("blue", 0x4166CC, .35), f.paint("slate", 0x4E6678, .5)
        panel, fleck = f.steel("panel", 0x86949C, .45, .4), f.paint("fleck", 0x6C88CC, .4)
        grille = f.paint("grille", 0x7A7E98, .5, vary=(0x5A829A, 1.2, .8))
        dark, brown = f.dark("recess", 0x23211E), f.paint("brown", 0x45301C, .6)
        rust, red = f.paint("rust", 0x8A6652, .6, vary=(0x7A3A20, .7, .9)), f.paint("red", 0x7C2616, .5, vary=(0x40200E, .8, .9))
        orange, navy = f.paint("orange", 0xBC622A, .4), f.pane("navy", 0x12209A)
        cream, green = f.paint("cream", 0xD6C8AC, .4), f.paint("green", 0x4A8A5C, .4)
        lamp, gold = light(f, "lamp", 0xF6E9BC, 1.0), light(f, "amber", 0xD8A860, .7)

        def layer(steps, ink, top=None):
            """Bands round the plan: a T is not convex, so its lid is two boards."""
            rings = [tee(e) for e, _ in steps]
            with k.part():
                for (p, (_, z)), (q, (_, Z)) in zip(zip(rings, steps), zip(rings[1:], steps[1:])):
                    for i in range(8):
                        j = (i + 1) % 8
                        band = [(*p[i], z), (*p[j], z), (*q[j], Z), (*q[i], Z)]
                        dx, dy = p[j][0] - p[i][0], p[j][1] - p[i][1]
                        run, flat = math.hypot(dx, dy), abs(Z - z) < 1e-6
                        m = _mean(band)
                        # Inward is to the left of a counterclockwise edge; a flat step faces up or down.
                        grows = abs(q[0][0]) > abs(p[0][0])
                        inner = (m[0], m[1], m[2] + (1 if grows else -1)) if flat else (m[0] - dy / run, m[1] + dx / run, m[2])
                        k.face(band, inner, ink)
            if top:
                (e, z), (a, b) = steps[-1], (STEM[0][0], STEM[1][0])
                q = rings[-1]
                k.face([(*c, z) for c in (q[0], q[1], q[2], q[3], q[6], q[7])], (0, -7, z - 1), top)
                k.face([(*c, z) for c in (q[3], q[4], q[5], q[6])], (0, 0, z - 1), top)

        layer([(0, 0), (0, 2.9), (-.25, 3.1)], plinth)
        layer([(-.25, 3.1), (-.05, 3.4), (-.05, 5), (-.7, 5.6), (-.7, 12.6), (-.05, 13.1), (-.05, 15.9)], steel)
        layer([(-.05, 15.9), (.15, 15.9), (.15, 17.6), (-.05, 17.8)], roof, top=roof)

        def window(x, X, art, side="steel"):
            """An opening in the waist, with what stands behind it."""
            plate(k, x, 5.9, X, 12.4, .04, dark)
            art()
            frame(k, x - .5, 5.6, X + .5, 12.7, .55, .32, steel if side == "steel" else blue)

        def shelf(x, X):
            def art():
                w = X - x
                plate(k, x + .2, 10.9, X - .2, 12.2, .12, brown)
                plate(k, x + .2, 6.1, X - .2, 6.9, .14, brown)
                plate(k, x + .4, 7, x + w * .28, 9.7, .18, slate)
                plate(k, x + w * .3, 7, x + w * .5, 10.3, .2, grille)
                plate(k, x + w * .16, 8.2, x + w * .34, 9.4, .26, green)
                plate(k, x + w * .56, 6.7, x + w * .8, 11.2, .22, navy)
                plate(k, x + w * .86, 7, X - .3, 10.6, .16, slate)
            return art

        def slim(x, X):
            def art():
                w = X - x
                plate(k, x + w * .08, 6.1, x + w * .4, 12.2, .12, slate)
                for z, ink in ((6.3, cream), (7.7, green), (9.2, grille), (10.6, cream)):
                    plate(k, x + w * .42, z, x + w * .72, z + 1.1, .2, ink)
                plate(k, x + w * .76, 6, X - .05, 12.3, .26, orange)
            return art

        def strip(x, X):
            """The instruments under the roof."""
            plate(k, x, 13.5, X, 15.6, .12, grille)
            n = max(3, round((X - x) / 1.1))
            lamps(k, x + .1, 13.7, X - .1, 15.4, ["".join("wsb s"[(i * 2 + j * 3) % 5] for i in range(n)) for j in range(2)], {"w": cream, "s": slate, "b": blue}, .24, .56)

        (x0, y0), (x1, y1), (a, _), (b, y2) = *BAR, *STEM
        # The end of the stem, with a wide lamp in the edge of the roof.
        with on(k, "front", y2 - .7):
            window(a + 1.2, b - 1.2, lambda: (plate(k, a + 1.25, 8.8, b - 1.25, 12.35, .1, rust), plate(k, a + 1.25, 5.95, b - 1.25, 8.7, .14, red)))
        with on(k, "front", y2 - .05):
            plate(k, a + .9, 13.7, b - .9, 15.5, .12, blue)
            plate(k, a + .8, 3.6, b - .8, 4.8, .12, blue)
        with on(k, "front", y2 + .15):
            plate(k, a + .5, 16.1, b - 1, 17.4, .3, lamp, ease=.15)
        # Its long sides.
        for side, away, lo, hi in (("right", b, -y2, -y1), ("left", -a, y1, y2)):
            inner, outer = (hi, lo) if side == "right" else (lo, hi)
            s = 1 if outer > inner else -1
            u, v = sorted((inner + s * .6, outer - s * 1.4))
            with on(k, side, away - .7):
                window(u + .3, v, shelf(u + .3, v))
            with on(k, side, away - .05):
                strip(u, v)
        # The front of the bar on both sides of the stem.
        for lo, hi in ((b, x1), (x0, a)):
            with on(k, "front", y1 - .7):
                window(lo + 1.7, hi - 1.7, slim(lo + 1.7, hi - 1.7), "blue")
            with on(k, "front", y1 - .05):
                plate(k, lo + 3.4, 13.6, hi - .8, 15.6, .12, blue)
                plate(k, lo + 1, 3.7, hi - .8, 4.8, .12, blue)
            with on(k, "front", y1 + .15):
                plate(k, lo + 2.6, 15.9, lo + 4.2, 17.0, .3, lamp, ease=.12)
                plate(k, lo + 5, 16.4, lo + 6.6, 17.4, .3, gold, ease=.12)
        # Plain panels close its ends and its back.
        for side, away in (("right", x1), ("left", -x0)):
            lo, hi = (-y1, -y0) if side == "right" else (y0, y1)
            with on(k, side, away - .7):
                plate(k, lo + 1.2, 6, hi - 1.2, 12.3, .2, panel)
                lamps(k, lo + 1.4, 6.3, hi - 1.4, 12, ("f f ", " f f", "f f ", " f f", "f f ", " f  "), {"f": fleck}, .26, .5)
            with on(k, side, away - .05):
                plate(k, lo + .9, 13.6, hi - .9, 15.6, .2, panel)
        with on(k, "back", -y0 - .56):
            for lo, hi in ((-10, -3.4), (-3, 2.6), (3, 9)):
                plate(k, lo + .4, 6, hi - .2, 12.3, .16, slate)
                for z in range(5):
                    plate(k, lo + 1.2, 6.9 + z, hi - 1, 7.35 + z, .3, dark)
        k.done(512, occlusion=4, margin=4)
    return build


GRAY = dict(shell=0x5A5F55, stand=0x55534A, rib=0x5F6462, rim=0xA3A9A9, foot=0x74797A, dark=0x1B2A1C, glass=0x4B4F4A, shine=0xE8E6C8, speck=0x54432F, fleck=0xA98A6C)
DRAB = dict(shell=0x4B5048, stand=0x444640, rib=0x57594F, rim=0xA9ABA8, foot=0x79776A, dark=0x201C1B, glass=0x45463F, shine=0xE6D8C8, speck=0x6E6A56, fleck=0x86888C)

MODELS = {
    "factory-terminal": entry(terminal("factory-terminal", GRAY), "21F111 21F112 21F113 21F114 21F115"),
    "factory-terminal-drab": entry(terminal("factory-terminal-drab", DRAB), "25F91 25F92 25F93 25F94 25F95"),
    "factory-gauge-bench": entry(bench("factory-gauge-bench"), "23F51", "back"),
    "factory-roller-press": entry(press("factory-roller-press"), "23F54", "back"),
    "factory-control-kiosk": entry(kiosk("factory-control-kiosk"), "23F62", "back", "left side"),
}
