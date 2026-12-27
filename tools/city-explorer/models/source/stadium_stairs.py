"""Solid stairs of the Astrodome's stands, with a lattice railing down the middle.

Sprites 10F85 to 10F96, one flight in four directions. A flight climbs a storey over
two tiles, toward y=-12 here, in ten steps of 4.8 by 2. The lower and the upper tile
hold five each. The last step and the end of the railing reach the next storey, where
the maps use a third part. Flights stand side by side, one behind another and against
walls, so nothing is rounded where two of them meet, and the paint repeats across x.

Where the lower and the upper tile touch, the original shows rough fill. It is seen when
one of them is gone, or when the storey above is cut away."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF, STEP, RISE = 12, 4.8, 2
# The floor under the stairs is two units thick, and a storey ends just below 20.
FLOOR, UP = 2, 19.99
SLOPE = 10 / 24
# Height of the handrail's middle over the slope, its radius, and half a bar's width.
HAND, GRIP, POST, BAR = 12.3, 0.85, 0.4, 0.27


def around(shift, upright=False):
    """Blotches that meet themselves at the next flight: x runs round a circle. An
    upright side has one x, and takes them from its own two directions."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        turn = n.math("MULTIPLY", x, TAU / 24)
        along = n.math("ADD", n.math("ADD", y, n.math("MULTIPLY", z, 0.8)), shift)
        at = n.pos if upright else n.new("CombineXYZ", {0: n.math("MULTIPLY", n.math("COSINE", turn), 24 / TAU), 1: n.math("MULTIPLY", n.math("SINE", turn), 24 / TAU), 2: along}).outputs[0]
        broad, fine = n.noise(0.35, 4, at), n.noise(2.2, 3, at)
        c = n.mix(n.math("MULTIPLY", n.ramp(broad, 0.38, 0.66), 0.45), c, n.mix(1.0, c, (0.55, 0.60, 0.72), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.55, 0.75), 0.3), c, n.mix(1.0, c, (1.35, 1.3, 1.25), "MULTIPLY"))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.2)), (fine, 0.05)
    return make


def fill(n, c, r):
    """Broken stone in earth."""
    size = n.scaled((0.55, 0.55, 0.55))
    stone, edge = n.cells(1.0, vector=size, out="Color"), n.cells(1.0, "DISTANCE_TO_EDGE", size)
    pick = n.new("SeparateColor", {0: stone}).outputs[0]
    c = n.mix(n.ramp(pick, 0.2, 0.9), c, rgb(0x8A7A5C))
    return n.mix(n.ramp(edge, 0.02, 0.16), rgb(0x2C1C14), c), r, (n.ramp(edge, 0.0, 0.25), 0.25)


def bar(k, a, b, ink, floor, ceiling, ends=(True, True)):
    """A straight bar between two outlines, cut level at a floor and a ceiling."""
    low, high = [], []
    for p, q in zip(a, b):
        rise = q[2] - p[2]
        cuts = [min(1, max(0, (v - p[2]) / rise)) for v in (floor, ceiling)] if abs(rise) > 1e-6 else [0, 1]
        for t, out in zip(sorted(cuts), (low, high)):
            point = [u + (v - u) * t for u, v in zip(p, q)]
            out.append((*point[:2], min(ceiling, max(floor, point[2]))))
    if max(math.dist(p, q) for p, q in zip(low, high)) < 0.05:
        return
    with k.part():
        k.loft([low, high], ink, caps=False)
        for ring, other, seen, whole in ((low, high, ends[0], a), (high, low, ends[1], b)):
            # A cut end lies against the next storey, but shows when that is hidden.
            if seen or any(math.dist(p, q) > 1e-6 for p, q in zip(ring, whole)):
                k.face(ring, _middle(other), ink)


def _middle(ring):
    return [sum(p[i] for p in ring) / len(ring) for i in range(3)]


def railing(k, f, base, floor, ceiling):
    """The part of the railing between two heights. base: height of the slope at the foot."""
    green = f.paint("railing", 0x39806A, 0.42, vary=(0x1F5C55, 0.6, 0.55), grime=(0x0C3C28, 0.5))
    pale = f.paint("handrail", 0x8E9B9A, 0.6, vary=(0x6E7F80, 0.5, 0.6))
    at = lambda u, x, z: (x, HALF - u, z)
    slope = lambda u: base + u * SLOPE
    tread = lambda u: base + RISE * (int(u / STEP) + 1)
    ring = lambda u: [at(u, GRIP * cos(t), slope(u) + HAND + GRIP * 1.18 * sin(t) / TALL) for t in ((j + .5) * TAU / 8 for j in range(8))]
    bar(k, ring(0), ring(24), pale, floor, ceiling)

    top = lambda u: slope(u) + HAND - .2
    for u in (POST, 10.7, 13.3, 24 - POST):
        square = lambda z: [at(u + a * POST, b * POST, z(u + a * POST)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bar(k, square(lambda _: tread(u)), square(top), green, floor, ceiling, (False, False))
    for lo, hi in ((POST * 2, 10.7 - POST), (13.3 + POST, 24 - POST * 2)):
        # A bar under the handrail, and two that cross, one on either side of the middle.
        flat = lambda u, z, side: [at(u, x + side * BAR, z + h) for x, h in ((-BAR, -.42), (BAR, -.42), (BAR, .42), (-BAR, .42))]
        bar(k, flat(lo, slope(lo) + 10.3, 0), flat(hi, slope(hi) + 10.3, 0), green, floor, ceiling, (False, False))
        foot, head = lambda u: slope(u) + 2.6, lambda u: slope(u) + 9.7
        for side, z, Z in ((-1, foot(lo), head(hi)), (1, head(lo), foot(hi))):
            bar(k, flat(lo, z, side), flat(hi, Z, side), green, floor, ceiling, (False, False))


def paints(f, shift):
    coat = around(shift)
    return (f.paint("tread", 0x725F7B, 0.6, custom=coat), f.paint("riser", 0x2F3A69, 0.6, custom=coat),
            f.paint("side", 0x363658, 0.65, custom=around(shift, True)))


def body(k, f, base, shift):
    """Five steps on a solid block."""
    tread, riser, side = paints(f, shift)
    core = f.paint("fill", 0x5E4A32, 0.9, custom=fill)
    near, far = HALF, -HALF + .04
    inside = (0, 0, FLOOR + 1)
    edge, profile = near, [(near, FLOOR)]
    height = FLOOR
    for i in range(5):
        top = min(UP, base + RISE * (i + 1))
        end = far if i == 4 else HALF - STEP * (i + 1)
        if top > height:
            # Below the first step of an upper tile lies the back of the lower one.
            for z, Z, ink in ((height, base, core), (max(height, base), top, riser)):
                if Z - z > 1e-6:
                    k.face([(-HALF, edge, z), (HALF, edge, z), (HALF, edge, Z), (-HALF, edge, Z)], (0, edge - 1, z), ink)
            profile += [(edge, height), (edge, top)] if height > FLOOR else [(edge, top)]
        k.face([(-HALF, edge, top), (HALF, edge, top), (HALF, end, top), (-HALF, end, top)], (0, edge, top - 1), core if base + RISE * (i + 1) > 20 else tread)
        edge, height = end, top
    profile += [(far, height), (far, FLOOR)]
    for x in (-HALF, HALF):
        k.face([(x, y, z) for y, z in profile], (0, 0, FLOOR + 1), side)
    k.face([(-HALF, far, FLOOR), (HALF, far, FLOOR), (HALF, far, height), (-HALF, far, height)], inside, core if base < 10 else side)
    k.face([(x, y, FLOOR) for x, y in ((-HALF, near), (HALF, near), (HALF, far), (-HALF, far))], (0, 0, FLOOR + 1), core)


def stairs(name, base, floor, ceiling):
    def build():
        k, f = Plan("stairs"), Finish(name, bevel=0)
        if base >= 0:
            body(k, f, base, 0 if base < 10 else 4.3)
        else:
            # The tenth step, on the block of the storey below.
            tread, riser, side = paints(f, 4.3)
            y, Y = -HALF + .04, STEP - HALF
            ring = lambda z: [(-HALF, y, z), (HALF, y, z), (HALF, Y, z), (-HALF, Y, z)]
            k.loft([ring(0), ring(FLOOR)], lambda _, j: {0: side, 1: side, 2: riser, 3: side}.get(j, side), caps=False)
            k.face(ring(FLOOR), (0, y, 0), tread)
            k.face(ring(0), (0, y, FLOOR), side)
        railing(k, f, base, floor, ceiling)
        k.done(512, occlusion=2.5, margin=4)
    return build


MODELS = {name: entry(stairs(name, *size), tags, *hidden) for name, size, tags, hidden in (
    # The railing of the lower tile stands up into the storey above, which is open there.
    ("stadium-stairs-lower", (2, 0, 40), "10F85 10F90 10F93 10F94", ("underside",)),
    ("stadium-stairs-upper", (12, 0, UP), "10F86 10F89 10F92 10F95", ("underside",)),
    ("stadium-stairs-head", (-8, 0, 40), "10F87 10F88 10F91 10F96", ("underside",)),
)}
