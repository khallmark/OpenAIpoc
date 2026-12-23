"""The long tanks that stand on a frame of radiator panels: an open trough and
four closed tanks that share its lower half.

A tank is three Ground tiles wide and four or five long. Its front faces
forward and its fittings are on its left. The maps make longer and wider tanks
by repeating the middle rows and the middle column, so every row between the
two ends has the same outline and every texture repeats after one tile."""

from vat_parts import *

USES = ["vat_parts.py"]
R = 28.5
UP = 31.6  # the closed top is a little taller than round
AXIS = 18 * TALL  # height of the middle of the barrel


def lifted(z):
    """A height over the axis, stretched for the upper half."""
    return z * UP / R if z > 0 else z


# ------------------------------------------------------------------ surfaces


def shaded(length, more=None, top=AXIS + 3):
    """A barrel turns black underneath, except at its front end."""
    def pattern(n, c, r):
        h = None
        if more:
            c, r, h = more(n, c, r)
        x = n.new("SeparateXYZ", {0: n.pos}).outputs
        low = n.math("SUBTRACT", 1.0, n.ramp(x[2], top - 17, top))
        rear = n.ramp(x[1], -length / 2 + 13, -length / 2 + 21)
        k = n.math("MULTIPLY", low, rear)
        return n.mix(k, c, rgb(0x1A1C1C)), n.math("ADD", r, n.math("MULTIPLY", k, 0.2)), h
    return pattern


def seams(n, c, r):
    """Pale welds that run the length of the gas tank."""
    x = n.new("SeparateXYZ", {0: n.pos}).outputs
    turn = n.math("ARCTAN2", n.math("SUBTRACT", x[2], AXIS), x[0])
    off = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", turn, pi / 10)), 0.5))
    k = n.math("SUBTRACT", 1.0, n.ramp(off, 0.035, 0.06))
    return n.mix(k, c, rgb(0xD0D2CA)), r, (k, 0.3)


def stained(n, c, r):
    """Old sheet steel: brown, green and blue tones that run down the sides."""
    wide = looped(n, 0.11, detail=4, rough=0.55)
    runs = looped(n, 0.42, up=0.25, detail=4, rough=0.6)
    c = n.mix(n.ramp(wide, 0.47, 0.62), c, rgb(0x635856))
    c = n.mix(n.math("MULTIPLY", n.ramp(wide, 0.46, 0.34), 0.9), c, rgb(0x4F5555))
    c = n.mix(n.math("MULTIPLY", n.ramp(runs, 0.52, 0.72), 0.4), c, rgb(0x5F6472))
    c = n.mix(n.math("MULTIPLY", n.ramp(runs, 0.44, 0.28), 0.3), c, rgb(0x403E3E))
    return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", wide, 0.5), 0.35)), (runs, 0.12)


def ribbed(n, c, r):
    """The steel tank's door: upright ribs under the same stains."""
    c, r, _ = stained(n, c, r)
    x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
    w = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", x, TAU / 3.1)), 0.5), 0.5)
    return n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, w), 0.35), c, rgb(0x3F4143)), r, (w, 0.35)


def louvres(n, c, r):
    """Slats of a radiator."""
    z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
    t = n.math("FRACT", n.math("DIVIDE", z, 1.45))
    k = n.ramp(t, 0.0, 0.75)
    return n.mix(k, rgb(0x141A1A), c), r, (k, 0.45)


def basin(floor):
    """The trough's lining is green on the walls and pale on the floor."""
    def pattern(n, c, r):
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        return n.mix(n.ramp(z, floor + 0.3, floor + 9), rgb(0xB9B4AF), c), r, None
    return pattern


# ------------------------------------------------------------------ the frame


class Tank:
    """One tank in the making. Each style adds its own materials and fittings."""

    def __init__(self, name, rows, foot=0xE6E6E2, frame=0xB4B8B4):
        self.name, self.rows, self.length = name, rows, rows * TILE
        self.end = self.length / 2 - 6  # the flat ends of the barrel
        self.m = Mesh("tank")
        self.frame = self.coat("frame.plate", frame, 0.42, 0.35, edge=0xE4E6E2)
        self.fin = self.coat("fin.dark", 0x36403E, 0.6, 0.3, pattern=louvres, bevel=0)
        self.under = self.coat("under.dark", 0x1E2222, 0.6, 0.3, tint=0x282C2C, edge=0x4A5050)
        self.foot = self.coat("foot.paint", foot, 0.5, 0.05, edge=0xFFFFFF)

    def coat(self, slot, *look, **more):
        return coat(f"{self.name}.{slot}", *look, **more)

    def stations(self, inset=0.0):
        """[(y, share of the radius)] from front to back: rounded ends, straight between."""
        depth = 11.0
        turn = [(t, 0.68 + 0.32 * (1 - (1 - t) ** 2.4) ** (1 / 2.4)) for t in (0, 0.02, 0.08, 0.2, 0.4, 0.66, 1)]
        e = self.end - inset
        front = [(-e + depth * t, s) for t, s in turn]
        return front + [(-y, s) for y, s in reversed(front)]

    def radiators(self):
        """A panel on a strut and a foot in every tile of both sides."""
        m = self.m
        for row in range(self.rows):
            y = -self.length / 2 + TILE * (row + 0.5)
            for s in (-1, 1):
                m.xf = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(0 if s > 0 else pi, 4, "Z")
                self.panel(28.0, 31.4, 6.0, high(8.5), high(19.9))
                m.prism([(20, high(7.0)), (30, high(9.2)), (34, 1.2), (27.6, 1.2)], -4.6, 4.6, self.under, axis="y", bevel=0)
                pad = [(27, -4.6), (28.6, -6), (34, -6), (35.6, -4.4), (35.6, 4.4), (34, 6), (28.6, 6), (27, 4.6)]
                m.prism(pad, 0, 1.5, self.foot, axis="z", bevel=0)
        m.xf = Matrix()

    def panel(self, x0, x1, half, z0, z1, rim=1.3, deep=0.8):
        """A slab with a sunken grille on its outer face."""
        m = self.m
        ring = lambda x, e: [m.v((x, y, z)) for y, z in ((-half + e, z0 + e), (half - e, z0 + e), (half - e, z1 - e), (-half + e, z1 - e))]
        def join(a, b):
            for i in range(4):
                j = (i + 1) % 4
                m.f((a[i], a[j], b[j], b[i]), self.frame, False)
        m.f(ring(x0, 0)[::-1], self.frame, False)
        join(ring(x0, 0), ring(x1, 0))
        join(ring(x1, 0), ring(x1, rim))
        join(ring(x1, rim), ring(x1 - deep, rim))
        m.f(ring(x1 - deep, rim), self.fin, False)

    def cradle(self):
        """The front skid, and a bracket that holds the barrel on each side."""
        m, y = self.m, -self.end
        m.box((-33, y - 1, 0), (33, y + 8, 1.7), self.foot, 0.4)
        r = R * 0.86
        inner = [(r * cos(a), AXIS + r * sin(a)) for a in (math.radians(d) for d in (-22, -35, -48, -62))]
        for s in (-1, 1):
            outline = [*inner, (14, 1.6), (32, 1.6), (30.5, 4.5), (27.5, 11), (26.4, 20.6)]
            m.prism([(s * x, z) for x, z in outline], y - 0.8, y + 2.4, self.foot, axis="y", bevel=0)

    def plates(self, mat, top):
        """The upright plate on each end."""
        e = self.end
        self.m.box((-18.5, -e - 3, high(7.4)), (18.5, -e + 1, top), mat, 0.6)
        self.m.box((-18.5, e - 1, high(7.4)), (18.5, e + 3, top), self.under, 0.6)

    def barrel(self, body, cap=None):
        """The closed barrel. cap is the material of its rounded front."""
        line = self.stations()
        first = len(self.m.verts)
        self.m.lathe([(y, R * s, cap if cap and i < 6 else body) for i, (y, s) in enumerate(line)], body, at=(0, 0, AXIS), sides=36)
        for v in self.m.verts[first:]:
            v.z = AXIS + lifted(v.z - AXIS)

    def band(self, y0, y1, out, mat, sides=18):
        """A strap over the top half of the barrel."""
        arc = lambda r, y: [self.m.v((r * cos(pi * i / sides), y, AXIS + lifted(r * sin(pi * i / sides)))) for i in range(sides + 1)]
        for a, b in (((R - 0.3, y0), (R + out, y0)), ((R + out, y0), (R + out, y1)), ((R + out, y1), (R - 0.3, y1))):
            self.m.grid([arc(*a), arc(*b)], mat, flip=True)

    def strokes(self, place, lines, width, mat):
        """Flat strokes on a sign. place(a, b) gives the point a to the right and b up."""
        for a, b, c, d in lines:
            run = Vector((c - a, d - b)).normalized() * width / 2
            corners = [(a - run.x + run.y, b - run.y - run.x), (c + run.x + run.y, d + run.y - run.x),
                       (c + run.x - run.y, d + run.y + run.x), (a - run.x - run.y, b - run.y + run.x)]
            self.m.f([self.m.v(place(*p)) for p in corners], mat, False)

    def done(self):
        bake([self.m.object()], 1024, occlusion=6, margin=16)


# ------------------------------------------------------------------ the styles


def trough():
    t = Tank("frame-tank-trough", 4)
    m, deep = t.m, AXIS - high(7)
    floor = AXIS - deep
    body = t.coat("paint", 0xEDEDEA, 0.35, 0.05, edge=0xFFFFFF, pattern=shaded(t.length, top=AXIS + 17))
    rim = t.coat("rim.paint", 0xD9DAE0, 0.35, 0.05, edge=0xFFFFFF)
    lining = t.coat("lining.paint", 0x7E9184, 0.32, 0.05, bevel=0.6, pattern=basin(floor), soot=0.15)
    n = 20
    outer = [[m.v((R * s * cos(pi * i / n), y, AXIS - R * s * sin(pi * i / n))) for i in range(n + 1)] for y, s in t.stations()]
    m.grid(outer, body)
    m.cap(outer[0], body, flip=True)
    m.cap(outer[-1], body)
    # Each wall drops straight from the rim and curves into a level floor.
    side = [(0, 0)] + [(12 * (1 - cos(a)), deep - 15 * (1 - sin(a))) for a in (pi / 2 * i / 5 for i in range(6))]
    inner = []
    for y, s in t.stations(3.2):
        w = (R - 3) * s
        half = [(w - x, AXIS - z) for x, z in side]
        inner.append([m.v((x, y, z)) for x, z in half + [(-x, z) for x, z in reversed(half)]])
    m.grid(inner, lining, flip=True)
    m.cap(inner[0], lining)
    m.cap(inner[-1], lining, flip=True)
    # The rim joins the lining to the shell.
    loop = lambda rows: [m.verts[r[0]] for r in rows] + [m.verts[r[-1]] for r in reversed(rows)]
    a, b = ([m.v(p) for p in loop(rows)] for rows in (outer, inner))
    m.grid([a, b], rim, wrap=True, smooth=False)
    # A low step across the back of the floor.
    m.box((-11.5, t.end - 11, floor - 0.4), (11.5, t.end - 3.6, floor + 0.7), lining, 0.2)
    t.radiators()
    t.cradle()
    t.plates(t.coat("door.paint", 0xF2F2EF, 0.35, 0.05, edge=0xFFFFFF), AXIS - 0.4)
    t.done()


def copper():
    t = Tank("frame-tank-copper", 5)
    m = t.m
    body = t.coat("trim", 0x74480F, 0.46, 0.35, tint=0x6C4412, edge=0xB07C30, pattern=shaded(t.length))
    cap = t.coat("cap.trim", 0xB87418, 0.24, 0.6, tint=0xA8641A, edge=0xF0C04A)
    door = t.coat("door.trim", 0xAE5E26, 0.4, 0.4, tint=0xA1562A, edge=0xE08A3C)
    pane = t.coat("pane.visor", 0x0E1010, 0.12, 0.2, bevel=0)
    t.barrel(body, cap)
    t.plates(door, high(30.5))
    # The square housing over the middle, with dark windows on both sides.
    y0, y1, x, top = -20.0, 16.0, 31.5, high(39.7)
    m.box((-x, y0, AXIS - 0.4), (x, y1, top), t.coat("house.trim", 0x71480F, 0.5, 0.3, tint=0x6A4412, edge=0xA87028), 0.6)
    for s in (-1, 1):
        for a, b in ((-18.6, -13.4), (-10.6, 10.6), (13.0, 15.0)):
            z0, z1 = high(22), high(36.4)
            lo, hi = sorted((s * (x - 0.5), s * (x + 0.5)))
            for box in (((a - 0.9, z0 - 0.9), (b + 0.9, z0)), ((a - 0.9, z1), (b + 0.9, z1 + 0.9)), ((a - 0.9, z0), (a, z1)), ((b, z0), (b + 0.9, z1))):
                m.box((lo, box[0][0], box[0][1]), (hi, box[1][0], box[1][1]), door, 0)
            lo, hi = sorted((s * (x - 0.5), s * (x + 0.12)))
            m.box((lo, a, z0), (hi, b, z1), pane, 0)
    t.radiators()
    t.cradle()
    t.done()


def steel():
    t = Tank("frame-tank-steel", 5, foot=0x4A4A52, frame=0x9A9C9C)
    m = t.m
    body = t.coat("plate", 0x5A5655, 0.6, 0.25, edge=0x7E7E82, pattern=shaded(t.length, stained))
    door = t.coat("door.plate", 0x5E5A5A, 0.55, 0.3, edge=0x8A8A90, pattern=ribbed)
    strap = t.coat("strap.plate", 0x474952, 0.55, 0.3, tint=0x43464E, edge=0x6A6E7C)
    lamp = f"{t.name}.glow"
    material(lamp, 0xF4F4F0, glow=1.0)
    t.barrel(body)
    t.plates(door, high(30.5))
    t.band(-11.5, -5.2, 0.8, strap)
    t.band(-2.4, 3.9, 0.8, strap)
    # A low rail runs along the top on the right side.
    e = t.end
    m.tube([(-14.5, -e + 8, high(36.9)), (-14.5, e - 5, high(36.9))], 0.8, t.frame, sides=6)
    for k in range(t.rows):
        y = -t.length / 2 + TILE * (k + 0.5)
        m.box((-15, y - 0.5, high(33)), (-14, y + 0.5, high(36.9)), t.frame, 0)
    # The door's bright bar and the frame around its lower hatch.
    m.box((-12, -e - 3.7, high(20.4)), (11, -e - 2.9, high(21.2)), lamp, 0)
    for x0, x1, z0, z1 in ((-14, 14, 18.2, 18.7), (-14, -13.2, 9, 18.2), (13.2, 14, 9, 18.2), (-0.4, 0.4, 9, 18.2)):
        m.box((x0, -e - 3.5, high(z0)), (x1, -e - 2.8, high(z1)), strap, 0)
    t.radiators()
    t.cradle()
    t.done()


N2O = [(-7.6, 1, -7.6, 8), (-7.6, 8, -3.8, 1), (-3.8, 1, -3.8, 8), (-1.9, 8, 0.6, 8), (0.6, 8, 0.6, 6), (0.6, 6, -1.9, 4), (-1.9, 4, 0.6, 4),
       (2.8, 1, 2.8, 8), (2.8, 8, 6.6, 8), (6.6, 8, 6.6, 1), (6.6, 1, 2.8, 1), (0, -2, 0, -9), (0, -9, -2, -6.4), (0, -9, 2, -6.4)]


def gas():
    t = Tank("frame-tank-gas", 4)
    m = t.m
    body = t.coat("paint", 0x86A491, 0.42, 0.2, tint=0x829F8E, edge=0xC4D2C8, pattern=shaded(t.length, seams))
    cap = t.coat("cap.trim", 0xC6DCEC, 0.16, 0.65, tint=0xAFC6E4, edge=0xFFFFFF)
    door = t.coat("door.paint", 0x9ABEA6, 0.45, 0.1, edge=0xC8E0CE)
    ink = t.coat("ink.dark", 0x17181A, 0.5, 0.0, bevel=0)
    t.barrel(body, cap)
    t.plates(door, high(30.5))
    # The hazard sign on the door.
    y, mid = -t.end - 3, high(19.2)
    diamond = lambda w: [(-w, mid), (0, mid - w * 1.12), (w, mid), (0, mid + w * 1.12)]
    m.prism(diamond(15.6), y - 0.5, y + 0.2, ink, axis="y", bevel=0)
    m.prism(diamond(13.6), y - 0.8, y - 0.2, t.coat("sign.paint", 0xEBD718, 0.4, 0.0, edge=0xF6EA70, bevel=0.1), axis="y", bevel=0)
    t.strokes(lambda a, b: (a, y - 0.95, mid + b), N2O, 1.1, ink)
    t.radiators()
    t.cradle()
    t.done()


# DANGER in straight strokes, each letter 4 wide and 7 high.
LETTERS = {
    "D": [(0, 0, 0, 7), (0, 7, 2.6, 7), (2.6, 7, 4, 5.4), (4, 5.4, 4, 1.6), (4, 1.6, 2.6, 0), (2.6, 0, 0, 0)],
    "A": [(0, 0, 0, 5.4), (0, 5.4, 2, 7), (2, 7, 4, 5.4), (4, 5.4, 4, 0), (0, 3, 4, 3)],
    "N": [(0, 0, 0, 7), (0, 7, 4, 0), (4, 0, 4, 7)],
    "G": [(4, 7, 0, 7), (0, 7, 0, 0), (0, 0, 4, 0), (4, 0, 4, 3.2), (4, 3.2, 2.2, 3.2)],
    "E": [(4, 7, 0, 7), (0, 7, 0, 0), (0, 0, 4, 0), (0, 3.6, 3, 3.6)],
    "R": [(0, 0, 0, 7), (0, 7, 4, 7), (4, 7, 4, 3.6), (4, 3.6, 0, 3.6), (1.6, 3.6, 4, 0)],
}


def silver():
    t = Tank("frame-tank-silver", 5)
    m = t.m
    body = t.coat("plate", 0x8A8F8C, 0.42, 0.35, tint=0x80888A, edge=0xC8CACB, pattern=shaded(t.length))
    cap = t.coat("cap.trim", 0xD2D4D8, 0.16, 0.7, tint=0xC2C6D0, edge=0xFFFFFF)
    door = t.coat("door.paint", 0x9ABEA6, 0.45, 0.1, edge=0xC8E0CE)
    teal = t.coat("notice.paint", 0x18715F, 0.45, 0.05, bevel=0)
    ink = t.coat("ink.dark", 0x55575E, 0.5, 0.1, bevel=0)
    t.barrel(body, cap)
    t.plates(door, high(30.5))
    for k in range(t.rows):
        y = t.length / 2 - TILE * k - 12
        t.band(y - 0.6, y + 0.6, 0.45, t.frame)
    t.band(-26, -23, 0.8, t.frame)
    # The danger notice leans against the left side.
    y0, y1, z0, z1 = -21.0, 19.0, high(21), high(33.4)
    lean = Vector((-5.4, 0, z1 - z0)).normalized()
    out = Vector((lean.z, 0, -lean.x))
    corner = Vector((33.4, 0, z0))
    m.prism([(33.4, z0), (33.4 - 5.4, z1), (20, z1), (25, z0)], y0, y1, t.frame, axis="y", bevel=0.35)
    lift = lambda by: lambda a, b: corner + Vector((0, a, 0)) + lean * b + out * by
    t.strokes(lift(0.15), [(y0 + 4, 2.5, y0 + 4, 18.6), (y1 - 4, 2.5, y1 - 4, 18.6), (y0 + 7, 3.4, y1 - 7, 3.4)], 3.2, teal)
    for k, letter in enumerate("DANGER"):
        a = y0 + 7.2 + k * 4.45
        t.strokes(lift(0.15), [(a + p * 0.8, 7.6 + q * 1.25, a + r * 0.8, 7.6 + s * 1.25) for p, q, r, s in LETTERS[letter]], 0.75, ink)
    # A loose strap hangs from its front corner past the panels.
    m.prism([(33.2, 6), (34.4, 6), (34.2, z0 + 1), (32.6, z0 + 1)], -12, -9.4, t.frame, axis="y", bevel=0)
    # The grab rail near the back, on the right side.
    m.box((-14.6, 36.3, high(35)), (-12.2, 53, high(39.8)), t.frame, 0.3)
    t.radiators()
    t.cradle()
    t.done()


# covers names the Ground sprites, as tileset, F for feature, and number.
MODELS = {
    "frame-tank-trough": (trough, prop(["05F119-123", "05F252-255", "19F114", "20F105", "23F187", "23F191"], "back", "right side", "underside")),
    "frame-tank-copper": (copper, prop(["22F131-151", "22F153", "25F148"], "back", "right side", "underside")),
    "frame-tank-steel": (steel, prop(["19F45-48", "19F100-107", "19F109-113", "19F168-169", "19F171"], "back", "right side", "underside", "door hatch")),
    "frame-tank-gas": (gas, prop(["20F98", "20F100-104", "20F106", "20F108-112"], "back", "right side", "underside")),
    "frame-tank-silver": (silver, prop(["33F11-23", "33F25-28", "33F31", "33F33"], "back", "right side", "underside")),
}
