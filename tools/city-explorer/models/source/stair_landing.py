"""The marble landing at the head of the Luxury Apartments' stairs, sprite 15F204.

It lies in the carpet of the storey and fills its tile, two steps high, so its top is
the surface that people stand on. The last four units are the stairs' red runner, which
folds over the edge as the highest riser.

The floor's own slab lies in exactly the same place. It only stays hidden from every
distance when both have the same triangles, so the body is a plain box with the slab's
diagonals, and all that lies on it is paint."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The runner starts here, and the landing is this high.
FOLD, HIGH = 8, 2


def axes(n):
    """Across the landing from its back to the stairs, along the stairs' width, and up."""
    split = n.new("SeparateXYZ", {"Vector": n.pos})
    return [split.outputs[i] for i in "XYZ"]


def around(n, scale):
    """Coordinates that meet themselves at the next tile across the stairs."""
    x, y, z = axes(n)
    turn, ring = n.math("MULTIPLY", y, TAU / 24), 24 / TAU
    across, along = (n.math("MULTIPLY", n.math(op, turn), ring) for op in ("COSINE", "SINE"))
    spot = n.new("CombineXYZ", {"X": x, "Y": across, "Z": n.math("ADD", along, z)}).outputs[0]
    return n.new("VectorMath", {0: spot, 1: (scale,) * 3}, operation="MULTIPLY").outputs[0]


def marble(n, c):
    """Gray stone with warm clouds and a few mauve ones."""
    cloud = lambda scale, low, high, distort: n.ramp(n.noise(1.0, 5, around(n, scale), 0.6, distort), low, high)
    c = n.mix(n.math("MULTIPLY", cloud(0.16, 0.47, 0.6, 0.8), 0.7), c, rgb(0xC6B59D))
    c = n.mix(n.math("MULTIPLY", cloud(0.27, 0.5, 0.6, 1.2), 0.75), c, rgb(0x9C919C))
    return n.mix(n.math("MULTIPLY", cloud(0.6, 0.55, 0.7, 0.5), 0.45), c, rgb(0xD0CDCA))


def runner(n, red, brown):
    """Red pile. The stairs' brown binding runs near both sides and along the edge."""
    x, y, z = axes(n)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5.0, 2), 0.35, 0.7), 0.16), rgb(red), n.mix(1.0, rgb(red), (0.6, 0.6, 0.6), "MULTIPLY"))
    edge = n.math("MULTIPLY", n.math("GREATER_THAN", x, 11.2), n.math("GREATER_THAN", z, (HIGH - 0.4) * TALL))
    side = n.math("COMPARE", n.math("ABSOLUTE", y), 9.4, 0.65)
    return n.mix(n.math("MAXIMUM", edge, side), c, rgb(brown))


def top(n, c, r):
    fold = n.math("GREATER_THAN", axes(n)[0], FOLD)
    return n.mix(fold, marble(n, c), runner(n, 0xB21E11, 0x7D3C20)), n.math("ADD", r, n.math("MULTIPLY", fold, 0.43)), None


def riser(n, c, r):
    return runner(n, 0x6C1C1A, 0x65381C), r, None


def side(n, c, r):
    """Slate, and cream under the runner. The rim shows the edge of what lies on it, or a
    line of the side's own color would run along the joint of two tiles."""
    x, _, z = axes(n)
    fold = n.math("GREATER_THAN", x, FOLD)
    lip = n.math("MAXIMUM", n.math("GREATER_THAN", z, (HIGH - 0.3) * TALL), n.math("GREATER_THAN", x, 11.5))
    return n.mix(lip, n.mix(fold, c, rgb(0xD8CDA8)), n.mix(fold, rgb(0xB0ACAB), rgb(0x651818))), r, None


def landing():
    k, f = Plan("landing"), Finish("stair-landing", bevel=0)
    inks = {(2, 1): f.new("top.plate", 0xB0ACAB, 0.42, custom=top), (0, 1): f.new("riser.suit", 0x6C1C1A, 0.88, custom=riser)}
    plain = f.new("side.plate", 0x504F4E, 0.7, custom=side)
    low, high = (-12, -12, 0), (12, 12, HIGH)
    with k.part():
        for axis in range(3):
            for end in (0, 1):
                def corner(u, v):
                    p = [(low, high)[end][axis]] * 3
                    for i, far in (((axis + 1) % 3, u), ((axis + 2) % 3, v)):
                        p[i] = (low, high)[far][i]
                    return tuple(p)
                # The two triangles of a slab's side in ground/model.js.
                for ring in (((0, 0), (1, 0), (0, 1)), ((0, 1), (1, 0), (1, 1))):
                    k.face([corner(*c) for c in ring], (0, 0, HIGH / 2), inks.get((axis, end), plain))
    k.done(256, occlusion=2.0, margin=4)


MODELS = {"stair-landing": entry(landing, "15F204", "far sides and underside")}
