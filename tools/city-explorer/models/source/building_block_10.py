"""The Astrodome's banks of brown earth, sprites 10F59 to 10F72.

The slope runs over two storeys. The lower storey falls from the middle of its tile
to the edge, and the upper one goes on from the edge behind to the middle. Every
bank falls to +x here, and a corner to +x and +y; the maps turn them.

The banks repeat in long runs beside plain blocks of the same earth, so they are as
plain: flat faces up to the edges of the tile, and nothing round where two of them meet."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
# The ground covers the lowest two steps. A tile ends below 20, where the next begins.
GROUND, UP = 2, 19.99
# Below the ground the sides stand back, clear of the sides of the floor tile.
BACK = 0.05


def earth(n, c, r):
    """Blotches of two browns with darker flecks, the same at every edge of a tile.

    Any bank may meet any other, at any turn: beside it, or along the ridge where the
    slope goes on in the next storey. So near those seams the pattern only asks how far a
    point lies from the middle and from the storey's end, which gives both neighbours the
    same answer. Everywhere else it runs free."""
    p = n.new("SeparateXYZ", {"Vector": n.pos})
    a, b, z = (p.outputs[i] for i in range(3))
    a, b = n.math("ABSOLUTE", a), n.math("ABSOLUTE", b)
    far, near = n.math("MAXIMUM", a, b), n.math("MINIMUM", a, b)
    end = n.math("MINIMUM", z, n.math("SUBTRACT", 20 * TALL, z))
    shared = n.new("CombineXYZ", {"X": far, "Y": near, "Z": end}).outputs[0]
    close = lambda v, reach: n.math("SUBTRACT", 1, n.ramp(v, 0, reach))
    edge = n.math("MAXIMUM", n.ramp(far, HALF - 2, HALF), n.math("MULTIPLY", close(end, 3), close(near, 1.6)))

    def noise(scale, detail):
        free, joint = n.noise(scale, detail), n.noise(scale, detail, shared)
        return n.math("ADD", n.math("MULTIPLY", free, n.math("SUBTRACT", 1, edge)), n.math("MULTIPLY", joint, edge))

    blotch, fleck = noise(0.34, 6), noise(0.9, 4)
    c = n.mix(n.ramp(blotch, 0.36, 0.62), c, rgb(0x855236))
    c = n.mix(n.math("MULTIPLY", n.ramp(fleck, 0.54, 0.72), 0.6), c, rgb(0x794930))
    return c, n.math("ADD", r, n.math("MULTIPLY", fleck, 0.08)), (noise(1.4, 3), 0.1)


def bank(name, shape):
    def build():
        k = Plan("bank")
        ink = f"{name}.earth.skin"
        material(ink, 0x976A49, 0.88, bevel=0, custom=earth)
        shape(lambda *points: k.face(points, (-6, -6, 5), ink))
        k.done(512, occlusion=2.0, margin=6)
    return build


def footing(face):
    """The part in the ground, down to the storey's zero."""
    rim, foot = [[(x, y, z) for x, y in corners(s, s)] for s, z in ((HALF, GROUND), (HALF - BACK, 0))]
    for i in range(4):
        j = (i + 1) % 4
        face(foot[i], foot[j], rim[j], rim[i])
    face(*foot)


def lower(face):
    h, g, t = HALF, GROUND, UP
    footing(face)
    face((h, -h, g), (h, h, g), (0, h, t), (0, -h, t))
    face((-h, -h, t), (0, -h, t), (0, h, t), (-h, h, t))
    face((-h, -h, g), (-h, h, g), (-h, h, t), (-h, -h, t))
    for y in (-h, h):
        face((-h, y, g), (h, y, g), (0, y, t), (-h, y, t))


def upper(face):
    h, t = HALF, UP
    face((0, -h, 0), (0, h, 0), (-h, h, t), (-h, -h, t))
    face((-h, -h, 0), (-h, h, 0), (-h, h, t), (-h, -h, t))
    face((-h, -h, 0), (0, -h, 0), (0, h, 0), (-h, h, 0))
    for y in (-h, h):
        face((-h, y, 0), (0, y, 0), (-h, y, t))


def both(face, *points):
    """A face, and its twin on the other side of the corner's diagonal."""
    face(*points)
    face(*((y, x, z) for x, y, z in points))


def corner(face):
    h, g, t = HALF, GROUND, UP
    footing(face)
    both(face, (h, -h, g), (h, h, g), (0, 0, t), (0, -h, t))
    both(face, (-h, -h, g), (-h, h, g), (-h, 0, t), (-h, -h, t))
    face((-h, -h, t), (0, -h, t), (0, 0, t), (-h, 0, t))


def inner(face):
    h, g, t = HALF, GROUND, UP
    footing(face)
    both(face, (0, 0, t), (0, h, t), (h, h, g))
    both(face, (h, -h, g), (h, h, g), (h, 0, t), (h, -h, t))
    both(face, (-h, -h, g), (-h, h, g), (-h, h, t), (-h, 0, t), (-h, -h, t))
    both(face, (0, -h, t), (h, -h, t), (h, 0, t), (0, 0, t))
    face((-h, -h, t), (0, -h, t), (0, 0, t), (-h, 0, t))


SIDES = ("sides away from the camera", "ends that a neighbour covers")
MODELS = {name: entry(bank(name, shape), tags, *SIDES) for name, shape, tags in (
    ("earth-bank-lower", lower, "10F59 10F60 10F61 10F62"),
    ("earth-bank-upper", upper, "10F63 10F64 10F65 10F66"),
    ("earth-bank-corner", corner, "10F67 10F68 10F69 10F70"),
    ("earth-bank-inner-corner", inner, "10F71 10F72"),
)}
