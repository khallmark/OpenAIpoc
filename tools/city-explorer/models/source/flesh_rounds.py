"""Quarter rounds and the rolled underside of the alien floors.

F14, F15, F16 and F21 are four cuts of a pillar. The same arc bounds the
ceiling of F49, F51, F53 and F54. Between those corners the underside runs
straight. Its profile is also the section at either end of every corner.
"""

from alien_block import ARC
from alien_flesh import Block, H, LEDGE, SKIN, T, around, toward, turns
from tabletop_parts import Finish, cos, entry, pi, rgb, sin

USES = ["tabletop_parts.py", "alien_block.py", "alien_flesh.py"]

# Lit skin, shaded skin and the flecks in it. Several sets share the same
# reverse cuts. Their unseen side carries the dark plum of the cut flesh.
TONES = {
    "red": (0xA44F38, 0x60170F, 0xD29664),
    "gold": (0xA67A46, 0x5E302F, 0xDDB77A),
    "dark": (0x7D3726, 0x330807, 0xB48452),
    "plum": (0x683448, 0x371923, 0x956279),
}


def grain(tint):
    lit, shade, light = map(rgb, TONES[tint])

    def make(n, c, r):
        normal = n.new("NewGeometry").outputs["Normal"]
        x = n.new("SeparateXYZ", {0: normal}).outputs[0]
        side = n.ramp(n.math("ABSOLUTE", x), 0.35, 0.85)
        fine = around(n, 1.15, 3, rough=0.7)
        c = n.mix(side, lit, shade)
        c = n.mix(n.ramp(fine, 0.5, 0.37), c, (0.35, 0.23, 0.25), "MULTIPLY")
        gleam = n.math("MULTIPLY", n.ramp(fine, 0.52, 0.65), n.math("SUBTRACT", 0.7, n.math("MULTIPLY", side, 0.52)))
        return n.mix(gleam, c, light), r, (fine, 0.1)
    return make


def corner(k, x, y, low):
    """The cut planes meet at (x, y). A full pillar keeps its section up
    the stack. A hanging corner turns down to a point under the two cuts."""
    # The facing turn is slightly fuller, as on the plain round block.
    power = {(0, 0): 0.73, (T, T): 0.92}.get((x, y), 0.84)
    arc = [(cos(t * pi / 2) ** power, sin(t * pi / 2) ** power) for t in ARC]
    arc[-1] = (0, 1)
    columns = []
    for t, (a, b) in zip(ARC, arc):
        steps = profile(t)[:-1] if low else [(1, H), (1, 0)]
        columns.append([(x + (T - 2 * x) * a * radius, y + (T - 2 * y) * b * radius, z)
                        for radius, z in steps])
    rows = list(zip(*columns))
    inside = (T / 2, T / 2, H - 1)
    k.face([(x, y, H), *rows[0]], inside, k.top)
    tip = (x, y, H - LEDGE if low else 0)
    with k.part():
        k.skin(rows, toward(x, y, H) if low else lambda p: (x - p[0], y - p[1], 0))
        if low:
            for a, b in zip(rows[-1], rows[-1][1:]):
                k.face([a, b, tip], (x, y, H), k.wall)
    if not low:
        k.face([tip, *rows[-1]], inside, k.cut)
    for i, ink in ((0, k.cut), (-1, k.dark)):
        k.face([(x, y, H), *(row[i] for row in rows), tip], inside, ink)


def profile(t):
    """Reach and height along the roll. The middle sags a little. At both
    tile edges all eight points match the ends of alien_flesh.ledge."""
    power = 1 - 0.21 * sin(pi * t) ** 2
    return [(cos(a) ** power, H - LEDGE * sin(a) ** power) for a in turns(7)]


def roll(k, x, y):
    """The straight run between corners, with its back on x or y."""
    def point(run, reach, z):
        if x is None:
            return (run, y + (T - 2 * y) * reach, z)
        return (x + (T - 2 * x) * reach, run, z)

    rows = [[point(run, r, z) for r, z in profile(run / T)] for run in (0, 3, 7.5, 12, 16.5, 21, T)]
    k.skin(rows, lambda p: toward(*point(p[0] if x is None else p[1], 0, H))(p))
    inside = (T / 2, T / 2, H - 1)
    a, b = point(0, 0, H), point(T, 0, H)
    for end, row in ((a, rows[0]), (b, rows[-1])):
        k.face([end, *row], inside, k.dark if x is None else k.cut)
    k.face([a, b, *(row[-1] for row in reversed(rows))], inside, k.cut if x is None else k.dark)
    k.face([a, b, *(row[0] for row in reversed(rows))], inside, k.top)


# The corner or the line that the skin curves away from, in map coordinates.
CUTS = {14: (T, 0), 15: (0, 0), 21: (T, T),
        49: (T, 0), 50: (None, 0), 51: (0, 0), 52: (0, None),
        54: (T, T), 55: (T, None), 56: (None, T)}


def make(name, tint, number):
    def build():
        k = Block(name, tint if tint in SKIN else None)
        if not k.wall:
            k.wall = Finish(name, bevel=0).new("wall.skin", 0, 0.5, custom=grain(tint))
        x, y = CUTS[number]
        if x is None or y is None:
            roll(k, x, y)
        else:
            corner(k, x, y, number >= 49)
        k.done(256, occlusion=2.0, sharp=40, margin=4)
    return build


# Opposite turns share a mesh when their cuts and colour agree.
MODELS = {}
for tint, pieces in {
    "plum": {21: "39F21", 55: "39F55", 56: "39F56", 54: "39F54"},
    "green": {14: "44F14 44F16", 50: "45F50", 52: "45F52", 49: "44F49 45F53", 15: "44F15", 51: "45F51"},
    "mauve": {14: "43F14 43F16", 50: "43F50 43F56", 15: "43F15", 21: "43F21", 52: "43F52 43F55",
              49: "43F49 43F53", 51: "43F51", 54: "43F54"},
    "gold": {14: "40F14 40F16", 15: "40F15"},
    "dark": {49: "42F49 42F53", 51: "42F51", 52: "42F52", 50: "42F50", 15: "42F15", 14: "42F14"},
    "red": {50: "39F50", 52: "39F52", 14: "39F14 39F16", 15: "39F15", 49: "39F49 39F53", 51: "39F51"},
}.items():
    for number, covers in pieces.items():
        name = f"alien-round-{tint}-{number}"
        MODELS[name] = entry(make(name, tint, number), covers, "the skin and cuts behind the block")
