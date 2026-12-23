"""Pieces shared by washbasins and toilets: the pan with its seat and lid, the
lever mixer, the pull chain and staggered tiles."""

import household_parts
from household_parts import *

USES = ["sanitary_parts.py", *household_parts.USES]


def pan(m, bowl, seat, metal, water, wide=1.0, tall=1.0, sides=16, hinges=True):
    """A pedestal pan under a hinged seat, its lid raised against the back.
    The hinge lies at y = 2.7 and the seat is 8.2 high, before scaling."""
    base = m.xf.copy()
    m.xf = m.xf @ Matrix.Diagonal((wide, wide, tall, 1))
    oval = dict(axis="z", at=(0, -2.3, 0), sides=sides, squash=(1, 1.15), caps=False)
    # One skin runs from the flared foot over the rolled rim into the trap.
    m.lathe([(0, 3.1), (2.4, 2.25), (4.4, 2.8), (7.0, 4.4), (7.6, 4.1), (7.2, 3.3), (5.1, 2.15)], bowl, **oval)
    m.lathe([(5.1, 2.2), (5.1, 0)], water, flow=-1, **oval)
    m.lathe([(7.5, 4.3), (7.8, 4.95), (8.3, 4.3), (8.1, 3.3), (7.5, 3.4)], seat, flow=1, **oval)
    m.tube([(0, 0.6, 3.2), (0, 2.8, 3.8), (0, 4.5, 2.6), (0, 4.75, 0.15)], lambda t: 1.2 + 0.25 * t, bowl, sides=7, caps=False)
    with moved(m, (0, 2.9, 8.1), (-13, "X"), (0, 0, 5.0)):
        m.lathe([(-0.36, 0), (-0.36, 3.7), (-0.05, 4.3), (0.25, 4.25), (0.42, 0)], seat, axis="y", sides=sides, squash=(1, 1.15), caps=False)
    for x in (-1.7, 1.7) if hinges else ():
        m.lathe([(x - 0.55, 0.42), (x + 0.55, 0.42)], metal, axis="x", at=(0, 2.75, 8.2), sides=6)
    m.xf = base


def mixer(m, mat, at, size=1.0):
    """A tapered body with a swan neck and a paddle lever behind it."""
    with moved(m, at):
        s = size
        m.lathe([(0, 1.15 * s), (0.7 * s, 0.62 * s), (2.7 * s, 0.5 * s)], mat, axis="z", sides=7)
        m.tube([(0, 0, 1.4 * s), (0, -0.9 * s, 2.9 * s), (0, -2.6 * s, 3.2 * s), (0, -3.5 * s, 1.9 * s)], lambda t: (0.5 - 0.12 * t) * s, mat, sides=5)
        m.prism([(-0.3 * s, 2.5 * s), (0.4 * s, 2.5 * s), (1.3 * s, 4.1 * s), (0.9 * s, 4.3 * s)], -0.28 * s, 0.28 * s, mat, axis="x", bevel=0)


def pull_chain(m, chain, grip, at, drop=15.5):
    """Beads on a line from a lever's tip at `at` down to a turned handle."""
    x, y, z = at
    n = 9
    beads = [(z, 0.12)]
    for i in range(n):
        top = z - drop * i / n
        beads += [(top - drop / n * 0.3, 0.34), (top - drop / n * 0.7, 0.34), (top - drop / n, 0.12)]
    m.lathe(beads, chain, axis="z", at=(x, y, 0), sides=4, caps=False)
    low = z - drop
    m.lathe([(low, 0.2), (low - 0.6, 0.4), (low - 1.6, 0.62), (low - 2.4, 0.4), (low - 2.6, 0)], grip, axis="z", at=(x, y, 0), sides=7, caps=False)


def tiles(high, wide, tone, grout, joint=0.17):
    """Tiles laid in a running bond, each a slightly different shade."""
    def make(n, c, r):
        x, y, z = split(n)[:3]
        nx = n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[0])
        side = n.math("GREATER_THAN", nx, 0.7)
        u = n.math("ADD", n.math("MULTIPLY", y, side), n.math("MULTIPLY", x, n.math("SUBTRACT", 1.0, side)))
        row = n.math("FLOOR", n.math("DIVIDE", z, high))
        shift = n.math("MULTIPLY", n.math("PINGPONG", row, 1.0), 0.5)
        v = n.math("ADD", n.math("DIVIDE", u, wide), shift)
        far = lambda t, size: n.math("MULTIPLY", n.math("SUBTRACT", 0.5, n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", t), 0.5))), size)
        d = n.math("MINIMUM", far(v, wide), far(n.math("DIVIDE", z, high), high))
        body = n.ramp(d, joint * 0.7, joint * 1.5)
        spot = n.new("CombineXYZ", {0: n.math("FLOOR", v), 1: row, 2: n.math("ADD", n.math("MULTIPLY", side, 7.0), 0.5)}).outputs[0]
        shade = n.new("TexWhiteNoise", {"Vector": spot}, noise_dimensions="3D").outputs["Value"]
        c = n.mix(shade, c, rgb(tone))
        soft = n.ramp(d, joint * 0.8, joint * 1.8)
        return n.mix(body, rgb(grout), c), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, body), 0.45)), (soft, 0.1)
    return make
