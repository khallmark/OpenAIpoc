"""The Astrodome's stands: two bent-wood chairs on a tier, one tile wide.

A stand climbs one tile at a time: chairs on the floor, then on tiers of 5.5, 10.5
and 15.5 steps. The chairs of the top tier reach into the storey above. The sprites
paint the sides of a tier by the way they face, blue across and gray down, and the
rows in different browns. So there are three sets:

  across  rows that face +x: blue front, gray ends, dark upright backs, light seats
  away    the same rows facing -x, with darker backs that lean
  down    rows that face -y: gray front, blue ends, light backs, dark seats

z=0 is the storey's zero, 2 steps under the top of the floor, as the tiers have it."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

FLOOR = 2
TIERS = {"floor": 0, "low": 5.5, "middle": 10.5, "high": 15.5}
THICK = .36  # half the thickness of a chair's board
# Measured on the sprites: where the middle of the pair is, how far each chair is from
# it, half the width of one, how far the seat reaches to the front and to the back, how
# far the back leans and how high it is, and the height of the seats on each tier. The highest
# seats stay just inside their storey, or a cut under the next one would leave bare legs.
SETS = {
    "across": ((-.3, 0), 6.5, 4.5, 4.6, 4.15, .1, 6.3, (5.1, 10.55, 15.1, 19.6)),
    "away": ((-1.25, .7), 6.1, 4.3, 4.5, 4, 1.3, 6.5, (5.4, 10.5, 15, 19.6)),
    "down": ((.4, 1.2), 5.95, 4.5, 5.2, 4.6, .2, 7.8, (5.1, 10.2, 14.6, 19.6)),
}


def line(front, rear, lean, high):
    """The board's middle line from the lip of the seat to the top of the back, above the
    seat, and the number of the first point that belongs to the back."""
    seat = [(front, -.75), (front - .1, -.4), (front - .5, -.1), (front - 1.4, 0), (0, -.12), (.9 - rear, -.08), (.35 - rear, .15)]
    back = [(-rear - lean * t, .6 + (high - .6) * t) for t in (0, .15, .5, .94, 1)]
    return seat + back, len(seat)


LIGHT, WARM, PINK, PALE = 0xE6BC8C, 0xD8AD52, 0xCB8F86, 0xEEDDCB


def run_on(n, scale, detail=4):
    """Noise that meets itself at the far side of the tile, whichever tile is next."""
    x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    ring = []
    for v in (x, y):
        a = n.math("MULTIPLY", v, TAU / 24)
        ring += [n.math("MULTIPLY", n.math(op, a), scale * 24 / TAU) for op in ("COSINE", "SINE")]
    at = n.new("CombineXYZ", dict(zip("XYZ", ring))).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": ring[3], "Scale": 1.0, "Detail": detail, "Roughness": .6}, noise_dimensions="4D").outputs[0]


def stone(n, c, r):
    """Dark slate with green and pale patches, as on top of every tier."""
    patch, fleck = run_on(n, .3), run_on(n, .8, 2)
    c = n.mix(n.ramp(patch, .4, .56), rgb(0x202722), c)
    c = n.mix(n.math("MULTIPLY", n.ramp(fleck, .56, .7), .55), c, rgb(0x4C5252))
    return c, n.math("ADD", r, n.math("MULTIPLY", patch, .1)), (fleck, .05)


def studs(middle, spread, depth=None, height=None):
    """Rows of small rose dots on the warm middle of a pale board: a seat around this
    depth, or a back around this height, whose foot is pale where the board bends."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
        # Each chair counts from its own middle.
        x = n.math("SUBTRACT", n.math("ABSOLUTE", n.math("SUBTRACT", x, middle)), spread)
        v, reach = (n.math("ADD", y, depth), 3.9) if height is None else (n.math("SUBTRACT", z, height), 4.4)
        off = [n.math("ABSOLUTE", p) for p in (x, v)]
        field = n.math("MULTIPLY", n.math("SUBTRACT", 1, n.ramp(off[0], 2.9, 3.5)), n.math("SUBTRACT", 1, n.ramp(off[1], reach - .7, reach)))
        c = n.mix(field, c, rgb(WARM))
        spots = None
        for shift in (0, .5):
            d = [n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("DIVIDE", p, 2.1), shift + 10)), .5) for p in (x, v)]
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", d[0], d[0]), n.math("MULTIPLY", d[1], d[1])))
            spot = n.math("SUBTRACT", 1, n.ramp(far, .17, .25))
            spots = spot if spots is None else n.math("MAXIMUM", spots, spot)
        spots = n.math("MULTIPLY", spots, field)
        if height is not None:
            c = n.mix(n.math("SUBTRACT", 1, n.ramp(v, -5.4, -4.6)), c, rgb(PALE))
        return n.mix(spots, c, rgb(PINK)), r, (n.math("SUBTRACT", 1, spots), .05)
    return make


class Stand(Finish):
    def __init__(self, model, way, spot, spread, seat):
        super().__init__(model)
        across = way != "down"
        blue, gray = (self.new(f"{name}.paint", color, .6, bevel=0) for name, color in (("blue", 0x344171), ("gray", 0xA6A6A6)))
        self.front, self.end = (blue, gray) if across else (gray, blue)
        self.top = self.new("top.dark", 0x363938, .7, bevel=0, custom=stone)
        dark = self.wood("dark", {"across": 0x54483A, "away": 0x453420, "down": 0x3C2A16}[way], "x", .3, .75)
        light = lambda name, **at: self.new(f"{name}.paint", LIGHT, .4, custom=studs(spot[0], spread, **at))
        self.seat = light("seat", depth=spot[1] + .3) if across else dark
        self.back = dark if across else light("back", height=(seat + 4.6) * TALL)
        self.under = self.wood("under", 0x7D5A34, "y", .4)
        self.edge = self.new("edge.paint", PALE, .4)
        self.leg = self.new("leg.trim", 0xC3CBC8, .32, .35, bevel=0)


def tier(k, f, high):
    """A box over the whole tile. Its sides meet those of the next one."""
    side = corners(12, 12)
    for i, p in enumerate(side):
        q = side[(i + 1) % 4]
        k.face([(*p, 0), (*q, 0), (*q, high), (*p, high)], (0, 0, high / 2), f.end if i % 2 else f.front)
    k.face([(*p, high) for p in side], (0, 0, 0), f.top)
    k.face([(*p, 0) for p in side], (0, 0, high), f.end)


def shell(k, f, half, points, back):
    """Seat and back from one board. Its corners are cut and its edge is pale."""
    real, rings = [Vector((y, z * TALL)) for y, z in points], []
    for i, p in enumerate(real):
        way = (real[min(i + 1, len(real) - 1)] - real[max(i - 1, 0)]).normalized()
        out = Vector((way.y, -way.x)) * THICK  # up from the seat, forward from the back
        w = half - {0: .7, 1: .25, len(real) - 1: .7, len(real) - 2: .2}.get(i, 0)
        ring = []
        for x, side in ((-w, -.5), (-w + .3, -1), (w - .3, -1), (w, -.5), (w, .5), (w - .3, 1), (-w + .3, 1), (-w, .5)):
            q = p + out * side
            ring.append((x, q.x, q.y / TALL))
        rings.append(ring)

    def ink(band, side):
        if side not in (1, 5) or band < 2 or band > len(points) - 3:
            return f.edge
        return f.back if band >= back else f.seat if side == 5 else f.under
    k.loft(rings, ink)


def frame(k, f, half, front, rear, foot):
    """On each side one bent tube is both legs and the rail under the seat."""
    x, rail = half - .85, -.62
    path = [(x + .5, front, foot), (x + .4, front - .3, -2), (x + .25, front - .6, -1.15), (x, front - 1.3, rail),
            (x, 1.4 - rear, rail), (x + .25, .6 - rear, -1.15), (x + .4, .2 - rear, -2), (x + .5, -rear - .3, foot)]
    for s in (-1, 1):
        k.tube([(s * x, y, z) for x, y, z in path], .4, f.leg, 6)


def stand(name, way, place):
    high, (spot, spread, half, front, rear, lean, tall, seats) = TIERS[place], SETS[way]
    seat = seats[list(TIERS).index(place)]

    def build():
        k, f = Plan("stand"), Stand(name, way, spot, spread, seat)
        if high:
            tier(k, f, high)
        for s in (-1, 1):
            with k.at((spot[0] + s * spread, spot[1], seat)):
                shell(k, f, half, *line(front, rear, lean, tall))
                # Without a tier the chairs stand on the floor.
                frame(k, f, half, front, rear, (high or FLOOR) - seat)
        k.done(512, occlusion=2.5, sharp=50, margin=4)
    return build


COVERS = {
    "across": {"floor": "10F212", "low": "10F213", "middle": "10F214", "high": "10F215 10F216"},
    "away": {"high": "10F219"},
    "down": {"floor": "10F217", "low": "10F218", "middle": "10F220", "high": "10F221"},
}
MODELS = {
    f"stadium-seats-{way}-{place}": entry(stand(f"stadium-seats-{way}-{place}", way, place), tags, "underside", "the far sides of a tier")
    for way, places in COVERS.items() for place, tags in places.items()
}
