"""Worn brown counters with ringed posts at their open corners."""

from counter_parts import *

USES = ["counter_parts.py"]
UNDER, TOP = 9.4, 10.7
# Where the sprites show dirt on the wood: x and y on the map's tile, and the reach.
DIRT = {
    "across": [(3, 0.3, 1.2), (4.6, 1, 1.5), (-5, 2, 0.9), (9.9, 7.2, 1.4), (9.2, 8.6, 1), (0.5, 7, 0.7), (7, 0, 0.6)],
    "right": [(9, -2.5, 0.8), (6.6, 0.8, 1.7), (5.4, 2.6, 1.4), (7, 5, 1.8), (0.6, 7, 1.3), (0, 10, 1.9), (4, 10.4, 1.5), (9.4, 7.4, 0.8)],
    "left": [(2.5, -9.6, 1.7), (5, -8.4, 1.3), (4.5, -7, 1), (-1, -3.3, 1.2), (-2.2, -2, 0.7), (4.4, -1.4, 0.7), (-0.5, 6, 0.9), (-1, 10, 0.7)],
}


def dirty(shape):
    """The counter's grain with patches of dirt, ragged at the rim."""
    wood = grain(0x614A30, even=True, pitch=0.7, amount=0.35)
    turn = -1 if shape == "left" else 1  # the map turns this one half round

    def make(n, c, r):
        c, r, bump = wood(n, c, r)
        x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
        near = 99
        for u, v, reach in DIRT[shape]:
            far = [n.math("POWER", n.math("SUBTRACT", a, b), 2) for a, b in ((x, u * turn), (y, -v * turn))]
            near = n.math("MINIMUM", near, n.math("SUBTRACT", n.math("SQRT", n.math("ADD", *far)), reach))
        rim = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 3)
        t = n.math("MULTIPLY", n.math("SUBTRACT", 1, n.ramp(n.math("ADD", near, rim), -0.25, 0.35)), 0.9)
        return n.mix(t, c, rgb(0x6E5738)), n.math("ADD", r, n.math("MULTIPLY", t, 0.2)), bump
    return make


def counter(name, shape):
    look = Look(name)
    top, edge = look("top.paint", 0x514934, 0.42, custom=dirty(shape)), look("edge.dark", 0x1C1810, 0.6)
    side, board = look("side.dark", 0x1C2014, 0.6), look("board.paint", 0xB6B2AE, 0.5)
    pole, ring = look("post.paint", 0x412414, 0.5), look.chrome("ring")
    across = shape == "across"
    m = Prop(name, joins="we" if across else "n", mirror=shape == "left")
    block = lambda x, y, X, Y, mat: m.block((x, y, 0), (X, Y, UNDER + 0.1), mat, bevel=0.12)

    def post(x, y):
        m.turned((x, y), [(1, 0), (1, UNDER + 0.05)], pole, 10)
        for z in (0, 2.9, 5.8, 8.7):
            m.turned((x, y), [(1.35, z), (1.5, z + 0.12), (1.5, z + 0.55), (1.35, z + 0.67)], ring, 10)

    if across:
        m.plate(outline((-12, -4, 12, 12)), UNDER, TOP, edge, bevel=0.22, ends=(edge, top))
        # White boards face the room and the rest is dark.
        block(-12, -2.6, 8, 9.9, side)
        block(-12, 9.8, 8, 10.4, board)
        post(10, 9.6)
    else:
        # The end of a run along y, with the open corner to the south-east.
        # Drawn in the same turn when mirrored, so the cut edge takes the dark color on both ends.
        lid = outline((-4, -12, 12, 12), round="se", r=4, steps=4)
        m.plate(lid[::-1] if shape == "left" else lid, UNDER, TOP, edge, bevel=0.22, ends=(edge, top))
        block(-2.8, -12, 4.5, 8.8, side)
        block(-2.8, 8.7, 4.4, 9.3, board)
        block(4.4, -12, 10.4, 3.4, side)
        block(4.4, 3.3, 10.6, 4, board)
        post(8, 8)
    m.finish()


BACK = "plain backs"
MODELS = {
    "slum-counter-across": entry(lambda: counter("slum-counter-across", "across"), "28F145", BACK),
    "slum-counter-right": entry(lambda: counter("slum-counter-right", "right"), "28F143", BACK),
    # Turned half round, the left end is the north end of a run.
    "slum-counter-left": entry(lambda: counter("slum-counter-left", "left"), "28F144", BACK),
}
