"""Broad stairs of the Senate and the Luxury Apartments: a red carpet, and at each
end marble steps on both sides of a stepped parapet.

Sprites 01F100 to 01F117 and 15F210 to 15F217. A flight climbs a storey over two
tiles, ten steps of two units, and the maps set several side by side. So every tile is
one closed body without a face too many. What divides a surface is painted, not built.

A flight climbs along x and is centred on y. Every part is painted at its place in the
flight, so that the veins of the marble run on from one part into the next, and then
moved to the middle of its own tile. The heights count from the bottom of the storey."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF, STEP, RISE = 12, 4.8, 2
# The first tread lies in the plane of the floor and the last in that of a wall's top.
# Both stand this hair over them, or the two would flicker. What a cap covers stays
# below the storey's end instead.
HAIR, UP = 0.02, 19.999
# Half the thickness of the parapet, and its blocks: each is two steps long and four
# units higher than the one before. The last three reach into the storey above.
THICK = 4
BLOCKS = [(-HALF + 9.6 * i, 13 + 4 * i) for i in range(5)]


def share(n, value, size):
    """How far a node's value is past the last multiple of a size."""
    return n.math("SUBTRACT", value, n.math("MULTIPLY", n.math("FLOOR", n.math("DIVIDE", value, size)), size))


def spot(n):
    """Along the flight from its foot, across it, and up, in units of the map."""
    p = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
    return n.math("ADD", p[0], HALF), p[1], n.math("DIVIDE", p[2], TALL)


def either(n, *tests):
    out = tests[0]
    for t in tests[1:]:
        out = n.math("MAXIMUM", out, t)
    return out


def pile(face, edge=0x7D3C20):
    """Carpet with a brown hem along the nose of each step and at both ends."""
    def make(n, c, r):
        along, across, up = spot(n)
        nap = n.noise(4.5, 3)
        c = n.mix(n.math("MULTIPLY", n.ramp(nap, 0.3, 0.7), 0.22), c, n.mix(1.0, c, (0.5, 0.45, 0.45), "MULTIPLY"))
        nose = (n.math("LESS_THAN", share(n, along, STEP), 0.3) if face == "tread"
                else n.math("GREATER_THAN", share(n, up, RISE), RISE - 0.55))
        hem = either(n, nose, n.math("GREATER_THAN", n.math("ABSOLUTE", across), HALF - 0.45))
        return n.mix(hem, c, rgb(edge)), r, (nap, 0.02)
    return make


def marble(amount=1.0):
    """Cream stone with broad grey and tan bands, and a few pink flecks."""
    def make(n, c, r):
        drift = n.noise(0.16, 4, n.scaled((1, 1, 0.7)), 0.6, 1.2)
        band = n.math("MULTIPLY", n.ramp(drift, 0.5, 0.64), 0.75 * amount)
        c = n.mix(band, c, rgb(0xCFBAA6))
        c = n.mix(n.math("MULTIPLY", n.ramp(drift, 0.58, 0.7), 0.8 * amount), c, rgb(0xA6A69E))
        vein = n.noise(0.3, 5, distort=1.8)
        line = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", vein, 0.5)), 0.0, 0.02))
        c = n.mix(n.math("MULTIPLY", line, 0.35), c, rgb(0xBE9A86))
        return c, r, None
    return make


def string(edge):
    """The wall under the steps. Its rim has the colour of the steps, or it would show
    as a line where two flights meet."""
    def make(n, c, r):
        along, _, up = spot(n)
        fleck = n.noise(0.3, 4)
        c = n.mix(n.math("MULTIPLY", n.ramp(fleck, 0.45, 0.75), 0.14), c, n.mix(1.0, c, (0.62, 0.58, 0.55), "MULTIPLY"))
        top = n.math("MULTIPLY", n.math("ADD", n.math("FLOOR", n.math("DIVIDE", along, STEP)), 1), RISE)
        under = n.math("SUBTRACT", top, up)
        rim = either(n, n.math("LESS_THAN", under, 0.3),
                     n.math("MULTIPLY", n.math("LESS_THAN", share(n, along, STEP), 0.4), n.math("LESS_THAN", under, RISE + 0.3)))
        return n.mix(rim, c, rgb(edge)), r, None
    return make


def paints(f, stone, wall):
    pale = 0xE7E3B6
    ink = {"wall": f.paint("string", wall, 0.6, custom=string(0xCFBAA6 if stone else 0x651818))}
    if stone:
        ink["tread"] = f.paint("tread", pale, 0.3, custom=marble())
        ink["riser"] = f.paint("riser", 0xB4AE9C, 0.4, custom=marble())
        ink["parapet"] = f.paint("parapet", pale, 0.32, custom=marble(0.4))
    else:
        ink["tread"] = f.new("tread.suit", 0x9E180C, 0.95, custom=pile("tread"))
        ink["riser"] = f.new("riser.suit", 0x651818, 0.95, custom=pile("riser"))
    return ink


def finish(k, far, size, storey=0):
    """Bake at the place in the flight, then move to the middle of the tile."""
    ob = k.mesh.object()
    ob.data.set_sharp_from_angle(angle=math.radians(38))
    bake([ob], size, occlusion=1.5, margin=4)
    for v in ob.data.vertices:
        v.co -= Vector((far, 0, 20 * TALL * storey))


def flight(name, upper, wall, stone=False):
    """Half a flight, one tile long."""
    def build():
        k, ink = Plan("stairs"), paints(Finish(name, bevel=0), stone, wall)
        first, far = 5 * upper, 2 * HALF * upper
        low, start, end = first * RISE, far - HALF, far + HALF
        xs = [start + STEP * i for i in range(5)] + [end]
        tops = [low + RISE * (i + 1) for i in range(5)]
        tops[4 * upper] += HAIR
        inside = (far, 0, low / 2 + 1)

        def across(x, z, X, Z, surface, clear):
            """A face over the whole width, or only on both sides of the parapet."""
            for y, Y in ((-HALF, -THICK), (THICK, HALF)) if clear else ((-HALF, HALF),):
                k.face([(x, y, z), (x, Y, z), (X, Y, Z), (X, y, Z)], (x + 1, y, z - 1), surface)

        # The parapet stops at the top of the storey. Its cap stands in the next one.
        walls = [(max(x, start), min(z, UP)) for x, z in BLOCKS if x < end and x + 9.6 > start] if stone else []
        walls = [w for i, w in enumerate(walls) if not i or w[1] > walls[i - 1][1]]
        with k.part():
            for i, h in enumerate(tops):
                if stone and i == 0:
                    # The foot of the parapet stands on the first riser.
                    k.face([(start, -HALF, low), (start, HALF, low), (start, HALF, h), (start, THICK, h), (start, -THICK, h), (start, -HALF, h)], inside, ink["riser"])
                else:
                    across(xs[i], tops[i - 1] if i else low, xs[i], h, ink["riser"], stone)
                across(xs[i], h, xs[i + 1], h, ink["tread"], stone and h < 20)
            if upper:
                k.face([(start, y, z) for y, z in ((-HALF, 0), (HALF, 0), (HALF, low), (-HALF, low))], inside, ink["wall"])
            k.face([(end, y, z) for y, z in ((-HALF, 0), (HALF, 0), (HALF, tops[4]), (-HALF, tops[4]))], inside, ink["wall"])
            k.face([(x, y, 0) for x, y in ((start, -HALF), (end, -HALF), (end, HALF), (start, HALF))], inside, ink["wall"])
            steps = [p for i, h in enumerate(tops) for p in ((xs[i], h), (xs[i + 1], h))]
            for y in (-HALF, HALF):
                k.face([(start, y, 0), *([(start, y, low)] if upper else []), *((x, y, z) for x, z in steps), (end, y, 0)], inside, ink["wall"])
            if upper and stone:
                # It ends in the last step, which stands a hair higher.
                k.face([(xs[4], y, z) for y, z in ((-THICK, UP), (THICK, UP), (THICK, tops[4]), (-THICK, tops[4]))], (end, 0, 19), ink["riser"])
                blocks(k, walls, xs[4], tops[0], steps[:-2], ink["parapet"], False)
            elif stone:
                blocks(k, walls, end, tops[0], steps, ink["parapet"])
        finish(k, far, 512)
    return build


def blocks(k, walls, stop, base, foot, ink, ends_free=True):
    """Blocks of the parapet: (start, top). foot is the line that they stand on."""
    ends = [x for x, _ in walls[1:]] + [stop]
    line, before = [], base
    for (x, z), X in zip(walls, ends):
        k.face([(x, -THICK, before), (x, THICK, before), (x, THICK, z), (x, -THICK, z)], (x + 1, 0, z), ink)
        k.face([(x, -THICK, z), (X, -THICK, z), (X, THICK, z), (x, THICK, z)], (x, 0, z - 1), ink)
        line += [(x, z), (X, z)]
        before = z
    for y in (-THICK, THICK):
        k.face([(x, y, z) for x, z in line + foot[::-1]], (stop, 0, base), ink)
    if ends_free:
        k.face([(stop, -THICK, foot[-1][1]), (stop, THICK, foot[-1][1]), (stop, THICK, before), (stop, -THICK, before)], (stop - 1, 0, base), ink)


def cap(name, upper):
    """The part of the parapet in the storey above."""
    def build():
        k, f = Plan("parapet"), Finish(name, bevel=0)
        ink = f.paint("parapet", 0xE7E3B6, 0.32, custom=marble(0.4))
        far = 2 * HALF * upper
        start, stop = far - HALF, far + HALF
        walls = [(max(x, start), z) for x, z in BLOCKS if z > 20 and x < stop and x + 9.6 > start]
        with k.part():
            blocks(k, walls, stop, 20, [(walls[0][0], 20), (stop, 20)], ink)
            k.face([(x, y, 20) for x, y in ((walls[0][0], -THICK), (stop, -THICK), (stop, THICK), (walls[0][0], THICK))], (stop - 1, 0, 21), ink)
        finish(k, far, 256, 1)
    return build


CREAM, SLATE = 0xE7E3B6, 0x494951
HIDDEN = ("upright ends", "underside")
MODELS = {
    "carpet-stairs-lower": entry(flight("carpet-stairs-lower", 0, CREAM), "01F103 01F107 01F109", *HIDDEN),
    "carpet-stairs-upper": entry(flight("carpet-stairs-upper", 1, CREAM), "01F105 01F106 01F108", *HIDDEN),
    "carpet-stairs-slate-lower": entry(flight("carpet-stairs-slate-lower", 0, SLATE), "01F100", *HIDDEN),
    "carpet-stairs-slate-upper": entry(flight("carpet-stairs-slate-upper", 1, SLATE), "01F102", *HIDDEN),
    "marble-stairs-lower": entry(flight("marble-stairs-lower", 0, SLATE, True), "01F111 01F115 15F211 15F215", *HIDDEN),
    "marble-stairs-upper": entry(flight("marble-stairs-upper", 1, SLATE, True), "01F113 01F117 15F213 15F217", *HIDDEN),
    "marble-parapet-lower": entry(cap("marble-parapet-lower", 0), "01F110 01F114 15F210 15F214", "underside"),
    "marble-parapet-upper": entry(cap("marble-parapet-upper", 1), "01F112 01F116 15F212 15F216", "underside"),
}
