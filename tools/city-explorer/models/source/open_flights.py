"""Open metal flights: six treads of studded plate between two stringers.

Sprites 10F154 and 18F138 (blue), 22F85 (gray), 19F179 (khaki) and 25F178 (green).
Each is the lower half of a flight and climbs ten units toward -y. The maps draw the
upper half from its own sprite and lay flights side by side, so treads and stringers
end on the border of the tile where the next part takes them up.

A tread rests in the stringers. Its front stands out above them and its back hangs out
below. The outline of a stringer follows both, so that no two faces lie on each other.

Sprite 10F159 is a low metal sill along one side of a tile."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
STEPS, DEEP, RISE, THICK = 6, 4, 10 / 6, 0.85
# Width of a stringer, how far its top lies above the line of the climb, and the slope
# of its foot, which starts on the floor and falls behind that line.
SIDE, OVER, FOOT = 1.2, 0.9, 0.375
# How far a tread shows above the stringers, back from its front.
PROUD = (RISE - OVER) * DEEP / RISE
# The ends of a tread lie hidden this far inside the tile.
TUCK = 1.0


def _within(n, x, a, b, soft=0.05):
    """1 between a and b."""
    return n.math("MULTIPLY", n.ramp(x, a - soft, a + soft), n.math("SUBTRACT", 1.0, n.ramp(x, b - soft, b + soft)))


def _axes(n):
    """Across the flight, up its run from the foot, and the height, all in model units."""
    s = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
    return n.math("ADD", s[0], HALF), n.math("ADD", s[1], HALF), s[2]


def _dots(n, x, y, wide, high, radius, shift=0.0):
    """Round dots in rows, every other row half a step along."""
    row = n.math("FLOOR", n.math("DIVIDE", y, high))
    along = n.math("ADD", n.math("DIVIDE", x, wide), n.math("ADD", n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5), shift))
    a = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", along), 0.5), wide)
    b = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", y, high)), 0.5), high)
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
    return n.math("SUBTRACT", 1.0, n.ramp(far, radius * 0.7, radius * 1.3))


def _studded(n, c, r, x, y, field, stud, hole, shown=0.85, punched=0.65, raised=1.0):
    """Studs with a punched hole between each two."""
    studs = n.math("MULTIPLY", _dots(n, x, y, 1.5, 1.1, 0.27), field)
    holes = n.math("MULTIPLY", _dots(n, x, y, 1.5, 1.1, 0.2, 0.5), field)
    c = n.mix(n.math("MULTIPLY", studs, shown), c, rgb(stud))
    c = n.mix(n.math("MULTIPLY", holes, punched), c, rgb(hole))
    return c, n.math("SUBTRACT", r, n.math("MULTIPLY", studs, 0.08)), (n.math("SUBTRACT", n.math("MULTIPLY", studs, raised), holes), 0.09)


def tread(stud, hole, below=False):
    """Slip-resistant plate behind a worn nosing. From below the holes go on, and the
    studs are dimples."""
    def make(n, c, r):
        x, u, _ = _axes(n)
        v = n.math("FLOORED_MODULO", u, float(DEEP))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(v, 0.3, 0.42)), 0.2 if below else 0.5), c, rgb(stud))
        rows = n.math("SUBTRACT", v, 0.55)
        return _studded(n, c, r, x, rows, _within(n, v, 0.55, 3.85), stud, hole, *((0.35, 0.6, -0.5) if below else ()))
    return make


def rim(stud, dark):
    """The front and back of a tread, in shade like the sprites and worn along the upper edge."""
    def make(n, c, r):
        _, _, z = _axes(n)
        v = n.math("FRACT", n.math("SUBTRACT", n.math("DIVIDE", z, RISE * TALL), 0.002))
        c = n.mix(0.3, c, rgb(dark))
        return n.mix(n.math("MULTIPLY", n.ramp(v, 0.84, 0.9), 0.35), c, rgb(stud)), r, None
    return make


def channel(light, dark, plate):
    """A rolled channel: two flanges, a sunk web, and a bolt at every tread. What stands
    out above and below it is the end of a tread."""
    def make(n, c, r):
        _, u, z = _axes(n)
        z = n.math("DIVIDE", z, TALL)
        foot = n.math("MULTIPLY", u, FOOT)
        top = n.math("ADD", n.math("MULTIPLY", u, RISE / DEEP), OVER)
        over, under = n.math("SUBTRACT", z, foot), n.math("SUBTRACT", top, z)
        web = n.math("MULTIPLY", n.ramp(over, 0.2, 0.32), n.ramp(under, 0.26, 0.38))
        a = n.math("SUBTRACT", n.math("FLOORED_MODULO", u, float(DEEP)), DEEP / 2)
        b = n.math("MULTIPLY", n.math("SUBTRACT", over, under), TALL / 2)
        far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
        bolt = n.math("SUBTRACT", 1.0, n.ramp(far, 0.26, 0.38))
        c = n.mix(n.math("MULTIPLY", web, 0.55), c, rgb(dark))
        c = n.mix(n.math("MULTIPLY", _within(n, under, 0.08, 0.24, 0.04), 0.3), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", bolt, 0.6), c, rgb(light))
        inside = n.math("MULTIPLY", n.ramp(over, -0.04, 0.0), n.ramp(under, -0.04, 0.0))
        c = n.mix(inside, rgb(plate), c)
        return c, r, (n.math("SUBTRACT", bolt, web), 0.1)
    return make


def flight(name, plate, stud, dark, rail):
    """The colors of the treads, of their studs and worn edges, of holes and dirt, and
    of the stringers."""
    def build():
        k, f = Plan("flight"), Finish(name, bevel=0)
        dusty = dict(vary=(dark, 0.4, 0.3), grime=(dark, 0.45))
        top = f.paint("tread", plate, 0.42, custom=tread(stud, dark), **dusty)
        under = f.paint("underside", plate, 0.5, custom=tread(stud, dark, True), **dusty)
        front = f.paint("nosing", plate, 0.42, custom=rim(stud, dark), **dusty)
        beam = f.paint("stringer", rail, 0.42, custom=channel(stud, dark, plate), **dusty)
        near, far = -HALF, HALF
        at = lambda x, u, z: (x, HALF - u, z)

        # Where a tread comes out below the stringers, up the run. The fifth does so by
        # less than can be seen, and the last not at all.
        hang = {i: at_foot for i in range(STEPS) if (at_foot := ((i + 1) * RISE - THICK) / FOOT) < (i + 1) * DEEP - 0.1}

        for i in range(STEPS):
            u, z = i * DEEP, (i + 1) * RISE
            low, seat, U = z - THICK, z - RISE + OVER, u + DEEP
            middle = at(0, u + DEEP / 2, z - THICK / 2)
            both = lambda *half: [at(near + x, *p) for x, *p in half] + [at(far - x, *p) for x, *p in reversed(half)]
            k.face(both((TUCK, U, z), (0, u + PROUD, z), (0, u, z)), middle, top)
            k.face(both((0, u, z), (0, u, seat), (TUCK, u, low)), middle, front)
            back, down = [(TUCK, U, z), (TUCK, U, low)], [(TUCK, U, low), (TUCK, u, low)]
            if i in hang:
                back = [(TUCK, U, z), (0, U, U * FOOT), (0, U, low)]
                down = [(0, U, low), (0, hang[i], low), (TUCK, u, low)]
            k.face(both(*back), middle, front)
            k.face(both(*down), middle, under)

        run = STEPS * DEEP
        line = lambda u: OVER + u * RISE / DEEP
        # The edges of a stringer show between the treads; elsewhere they lie inside them.
        above = [[(u, line(u)) for u in (i * DEEP + PROUD, (i + 1) * DEEP)] for i in range(STEPS)]
        cuts = [0, *(u for i in hang for u in (hang[i], (i + 1) * DEEP)), run]
        below = [[(u, u * FOOT) for u in span] for span in zip(cuts[::2], cuts[1::2])]
        inner = [(0, line(0)), *(p for span in above for p in span), *(p for span in reversed(below) for p in reversed(span))]
        outer = [p for i, span in enumerate(above) for p in ((i * DEEP, line(i * DEEP)), (i * DEEP, (i + 1) * RISE), (span[0][0], (i + 1) * RISE))]
        outer.append((run, line(run)))
        for i, span in reversed([*enumerate(below)]):
            outer += reversed(span)
            if i:
                outer += [(span[0][0], i * RISE - THICK), (hang[i - 1], i * RISE - THICK)]
        # Drop the corner that the tread's bottom shares with the edge of the stringer.
        outer = list(dict.fromkeys(tuple(round(c, 6) for c in p) for p in outer))
        for out in (-1, 1):
            a, b = out * HALF, out * (HALF - SIDE)
            inside = at((a + b) / 2, run / 2, line(run / 2) - 1)
            k.face([at(a, *p) for p in outer], inside, beam)
            k.face([at(b, *p) for p in inner], inside, beam)
            for p, q in (*above, *below, ((0, 0), (0, line(0))), ((run, run * FOOT), (run, line(run)))):
                k.face([at(a, *p), at(b, *p), at(b, *q), at(a, *q)], inside, beam)
        k.done(512, occlusion=2.0, margin=4)
    return build


def sill():
    """Three units wide and two high. Its ends meet the next tile's."""
    k, f = Plan("sill"), Finish("flight-sill", bevel=0)
    dusty = dict(vary=(0x344171, 0.4, 0.3), grime=(0x344171, 0.4))

    def studs(n, c, r):
        # The rows run along the sill, two in its width.
        x, u, _ = _axes(n)
        return _studded(n, c, r, u, n.math("SUBTRACT", x, 0.4), _within(n, x, 0.4, 2.6), 0x8E98B4, 0x344171)

    ink = f.paint("sill", 0x4D69A6, 0.42, **dusty)
    plate = f.paint("plate", 0x4D69A6, 0.42, custom=studs, **dusty)
    edge = f.paint("edge", 0x79829E, 0.38, vary=(0x4D69A6, 0.5, 0.5))
    x, X, ease = -HALF, -HALF + 3, 0.25
    outline = [(x, 0), (X, 0), (X, 2 - ease), (X - ease, 2), (x + ease, 2), (x, 2 - ease)]
    ring = lambda y: [(a, y, z) for a, z in outline]
    k.loft([ring(-HALF), ring(HALF)], lambda _, side: (ink, ink, edge, plate, edge, ink)[side])
    k.done(256, occlusion=2.0, margin=4)


MODELS = {name: entry(flight(name, *colors), tags, "underside") for name, tags, colors in (
    ("open-flight-blue", "10F154 18F138", (0x4D69A6, 0x8590AE, 0x344171, 0x495D8C)),
    ("open-flight-gray", "22F85", (0x717171, 0x969696, 0x4D4D4D, 0x5F5D5D)),
    ("open-flight-khaki", "19F179", (0x716D59, 0x929286, 0x4D4138, 0x5F5849)),
    ("open-flight-green", "25F178", (0x20614D, 0x7E8A92, 0x185151, 0x43595B)),
)}
MODELS["flight-sill"] = entry(sill, "10F159", "underside")
