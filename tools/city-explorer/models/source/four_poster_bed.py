"""Canopied double bed. The sprite shows the foot, one long side and the top; the
other two sides mirror them, and the headboard follows the few blue pixels under
the canopy. Heights are in map units, 20 to a floor, and H turns them to scale."""

from kit import *

R = "four-poster-bed"
WOOD, FRAME, CLOTH, CORD, DARK, FRINGE, CHECK, GROUND, SHEET, STRIPE, HEM, PILLOW, TRIM, PAD, UNDER = (
    f"{R}.{s}" for s in ("wood.paint", "frame.paint", "canopy.suit", "cord.suit", "scallop.suit", "fringe.suit", "check.suit", "ground.suit",
                         "sheet.suit", "stripe.suit", "hem.suit", "pillow.suit", "seam.suit", "pad.suit", "base.dark"))
W, L = 16, 22
H = lambda z: z * 1.633
SIDES = (-1, 1)


def materials():
    def grain(way):
        def draw(n, c, r):
            s = n.noise(1.0, 5, n.scaled(way), 0.6, 0.4)
            return n.mix(n.ramp(s, 0.35, 0.7), n.mix(1.0, c, (0.55, 0.5, 0.5), "MULTIPLY"), c), n.math("ADD", r, n.math("MULTIPLY", s, 0.12)), (s, 0.03)
        return draw
    material(WOOD, 0x7E1A26, 0.32, custom=grain((2.4, 2.4, 0.22)), bevel=0.12)
    material(FRAME, 0x7E1A26, 0.32, custom=grain((1.5, 0.22, 1.5)), bevel=0.12)
    # Plain cloth: at this size any pattern in the weave looks like dirt.
    for name, color in ((CLOTH, 0x7A1624), (CORD, 0xA82314), (DARK, 0x24141A), (FRINGE, 0x2861D3), (CHECK, 0x10359E), (GROUND, 0x2A7383),
                        (SHEET, 0x3A6FDB), (STRIPE, 0x6B8FE4), (HEM, 0x0F63F2), (PILLOW, 0x3D6FA6), (TRIM, 0x14208A), (PAD, 0x10359E)):
        material(name, color, 0.85, bevel=0.1)
    material(UNDER, 0x1C1810, 0.9, bevel=0)


def rod(m, a, b, r, mat, sides=8):
    m.tube([a, b], r, mat, sides=sides)


def block(m, lo, hi, mat, bevel=0.25):
    """A box from two corners in map units, in any order."""
    a, b = zip(*(sorted(p) for p in zip(lo, hi)))
    m.box((a[0], a[1], H(a[2])), (b[0], b[1], H(b[2])), mat, bevel)


def post(m, x, y):
    block(m, (x - 1, y - 1, 0), (x + 1, y + 1, 1.2), WOOD)
    block(m, (x - 1, y - 1, 2), (x + 1, y + 1, 6.7), WOOD)
    m.lathe([(H(z), r) for z, r in ((1.1, .95), (1.45, .6), (1.75, .6), (2.1, .95))], WOOD, axis="z", at=(x, y, 0), sides=8)
    m.lathe([(H(z), r) for z, r in ((6.6, .95), (7.1, .55), (7.6, .9), (8.2, .62), (11, .8), (14.2, .55), (17, .55))],
            WOOD, axis="z", at=(x, y, 0), sides=8)


def hanging(m, along, out, top, edge, mat, thick=0.12):
    """A strip of cloth with thickness. along and edge list its stations and lower
    edge; out(i) is how far each hangs from the middle; both faces are closed."""
    turn = lambda u, v, z: (v, u, H(z)) if along[1] == "y" else (u, v, H(z))
    rows = []
    for (u, low), v in zip(edge, out):
        s = math.copysign(thick, v)
        rows.append([m.v(turn(u, v, top)), m.v(turn(u, v, low)), m.v(turn(u, v - s, low)), m.v(turn(u, v - s, top))])
    flip = (along[1] == "y") != (out[0] > 0)
    m.grid(rows, mat, wrap=True, flip=flip)
    m.f(rows[0][::1 if flip else -1], mat, False)
    m.f(rows[-1][::-1 if flip else 1], mat, False)


def valance(m, axis, reach, count, top, high, low, out, mat, shift=0.0, steps=3):
    pitch, edge, bows = 2 * reach / count, [], []
    for i in range(count * steps + 1):
        bow = sin(pi * ((i / steps + shift) % 1))
        edge.append((-reach + i * pitch / steps, high - (high - low) * bow))
        bows.append(math.copysign(abs(out) + 0.3 * bow, out))
    hanging(m, ("along", axis), bows, top, edge, mat)


def pillow(m, x):
    """A squared cushion with a piped seam, leaning back on the pad."""
    square = lambda v: math.copysign(abs(v) ** 0.55, v)
    lean = Matrix.Translation((x, 16.6, H(9.75))) @ Matrix.Rotation(math.radians(-38), 4, "X")
    m.xf = lean
    sides, rings = 12, 6
    rows = []
    for j in range(rings + 1):
        t = pi * j / rings
        ends = j in (0, rings)
        rows.append([m.v((6.3 * sin(t) * square(cos(i * TAU / sides)), 3.4 * sin(t) * square(sin(i * TAU / sides)), 1.45 * cos(t))) for i in range(1 if ends else sides)] * (sides if ends else 1))
    m.grid(rows, PILLOW, wrap=True, flip=True)
    seam = [(6.3 * square(cos(i * TAU / 16)), 3.4 * square(sin(i * TAU / 16)), 0) for i in range(17)]
    m.tube(seam, 0.16, TRIM, sides=4, caps=False)
    m.xf = Matrix()


def quilt(m):
    """Checked, squares from the pillows to the light sheet, hanging down
    both long sides to the foot. -Y is the foot."""
    across = [(-14.85, 6.1), (-14.85, 7.5), (-14.1, 8.2), *((-12 + i * 2, 8.3) for i in range(13)), (14.1, 8.2), (14.85, 7.5), (14.85, 6.1)]
    head, foot, end, count = 19.6, -20.4, -10, 20
    step = (head - foot) / count
    for j in range(count):
        y0 = head - j * step
        y1 = y0 - step
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(across, across[1:])):
            side = i in (0, len(across) - 2)
            if not side and y1 < end - 0.01:
                continue
            mat = CHECK if (i + j) % 2 else GROUND
            ring = [(x0, y0, H(z0)), (x1, y0, H(z1)), (x1, y1, H(z1)), (x0, y1, H(z0))]
            m.f([m.v(p) for p in reversed(ring)], mat, False)
    m.tube([(-14.7, end + .4, H(7.5)), (-14.1, end + .4, H(8.25)), (14.1, end + .4, H(8.25)), (14.7, end + .4, H(7.5))], 0.32, TRIM, sides=6)


def canopy(m):
    rows = []
    for inset, z in ((.35, 17.0), (.35, 17.45), (1, 17.64), (3, 17.7), (5, 17.74), (11, 17.79)):
        x, y = W - inset, L - inset
        rows.append([m.v(p) for p in ((-x, -y, H(z)), (x, -y, H(z)), (x, y, H(z)), (-x, y, H(z)))])
    m.grid(rows, CLOTH, wrap=True, smooth=False)
    m.f(rows[-1], CLOTH, False)
    m.f(rows[0][::-1], CLOTH, False)
    for s in SIDES:
        block(m, (s * (W - .55), -L, 17.22), (s * W, L, 17.56), CORD, 0)
        block(m, (.55 - W, s * (L - .55), 17.22), (W - .55, s * L, 17.56), CORD, 0)
        block(m, (s * 14.4, -20, 16.4), (s * 15.4, 20, 17.1), FRAME, 0)
        block(m, (-14, s * 20.4, 16.4), (14, s * 21.4, 17.1), WOOD, 0)
        # Long sides: dark scallops over a lighter fringe. Ends: patterned blue.
        valance(m, "y", 20, 10, 17.2, 16.3, 14.9, s * 15.6, DARK)
        valance(m, "y", 20, 10, 17.1, 14.7, 13.7, s * 15.2, FRINGE, 0.5)
        valance(m, "x", 14, 7, 17.2, 14.3, 13.7, s * 21.5, FRINGE)
        for row in range(2):
            for i in range(9):
                u, z = -12.6 + i * 3 + row * 1.2, 14.7 + row
                face = [m.v((x, s * 21.92, H(h))) for x, h in ((u - .4, z), (u + .4, z), (u + .4, z + .6), (u - .4, z + .6))]
                m.f(face[::-s], CHECK, False)


def build():
    materials()
    m = Mesh("bed")
    for s in SIDES:
        for t in SIDES:
            post(m, s * (W - 1), t * (L - 1))
        # Rails with a bright molding along the top.
        block(m, (s * 14.4, -20, 2.3), (s * 15.5, 20, 5.9), FRAME)
        block(m, (s * 14.3, -20, 5.9), (s * 15.75, 20, 6.25), CORD, 0)
    block(m, (-14, -21.5, 2.3), (14, -20.4, 5.9), WOOD)
    block(m, (-14, -21.75, 5.9), (14, -20.3, 6.25), CORD, 0)
    for x0, x1 in ((-13, -.6), (.6, 13)):
        block(m, (x0, -21.7, 3), (x1, -21.4, 5.2), WOOD, 0.12)
    block(m, (-14.4, -20.4, 2.6), (14.4, 20.4, 3.2), UNDER, 0)

    # The mattress ends in a striped sheet that hangs over the foot.
    block(m, (-14.3, -20, 5.4), (14.3, 19.8, 8.05), SHEET, 0.8)
    for i in range(5):
        block(m, (-13.4, -11.2 - i * 1.6, 7.9), (13.4, -11.6 - i * 1.6, 8.07), STRIPE, 0)
    block(m, (-14.2, -20.38, 6.1), (14.2, -19.9, 7.6), HEM, 0)
    quilt(m)

    # A wooden headboard with a channelled pad on the bed side.
    block(m, (-14, 20.6, 2.3), (14, 21.5, 11.2), WOOD)
    wide = 27.8 / 7
    for i in range(7):
        x = -13.9 + (i + .5) * wide
        m.xf = Matrix.Translation((x, 20.6, 0))
        rows = []
        for z, k in ((6, 1), (10.6, 1), (11.1, .8), (11.35, .3)):
            rows.append([m.v((wide / 2 * cos(a), -0.8 * k * sin(a) ** .6 if 0 < a < pi else 0, H(z))) for a in (pi * j / 4 for j in range(5))])
        m.grid(rows, PAD, wrap=True, flip=True)
        m.f(rows[-1][::-1], PAD)
        m.f(rows[0], PAD, False)
        m.xf = Matrix()
    rod(m, (-14, 20.8, H(11.4)), (14, 20.8, H(11.4)), 0.32, TRIM)
    for s in SIDES:
        pillow(m, s * 7)
    canopy(m)
    bake([m.object()], 1024, occlusion=4)


MODELS = {R: (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": ["14F83", "14F84", "14F85", "14F86"],
                      "inferred": ["headboard", "underside", "far long side"]})}
