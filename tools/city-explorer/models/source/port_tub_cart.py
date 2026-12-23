"""An open blue tub on two white runners, left in crowds outside the spaceports.

One port section holds 91, so every triangle counts: faces that the floor or
another part hides are left out, and the lamp on the hub is painted on."""

from chair_parts import *

USES = ["chair_parts.py"]
HUB = (6.2, 1.2)


def lamp(n, c, r):
    """A blue lens in the outer face of the left hub."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    a, b = n.math("ADD", y, HUB[0]), n.math("SUBTRACT", z, HUB[1] * TALL)
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
    t = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 1.05, 1.15)), n.math("GREATER_THAN", x, 8.45))
    return n.mix(t, c, rgb(0x2C828E)), n.math("SUBTRACT", r, n.math("MULTIPLY", t, 0.2)), (t, 0.0)


def runner(k, s):
    """A bar with a round hub at the front that sweeps up to a fin at the back."""
    out, in_ = (s, 0, 0), (-s, 0, 0)
    flat = lambda x, outline, way: k.sheet([(s * x, y, z) for y, z in outline], way, "runner")
    edge = lambda x, far, a, b, way: k.sheet([(s * x, *a), (s * far, *a), (s * far, *b), (s * x, *b)], way, "runner")
    sweep = [(5, 1.7), (-3, 2.1), (-8.1, 4.8)]
    flat(8.3, [(-8.1, 0), (5, 0), *sweep], out)
    for a, b in zip(sweep, sweep[1:]):
        edge(7, 8.3, a, b, (0, 0, 1))
    edge(7, 8.3, sweep[-1], (-8.1, 0), (0, -1, 0))
    # The tub covers the rest of the inner side, and the bar the back of the hub.
    flat(7, [(-8.1, 0), sweep[1], sweep[2]], in_)
    ring = [(HUB[0] + 2.25 * cos(a), HUB[1] + 2.25 * sin(a) / TALL) for a in [i * TAU / 6 - pi / 3 for i in range(6)]]
    flat(8.5, ring, out)
    flat(6.9, ring[:3], in_)
    for a, b in zip(ring[:4], ring[1:]):
        edge(6.9, 8.5, a, b, (0, (a[0] + b[0]) / 2 - HUB[0], (a[1] + b[1]) / 2 - HUB[1]))


def cart(k):
    # Up the outside, over the lip and down into the hollow. The corners are cut
    # at the lip and run out to a square at the floor, inside and out.
    cut = ((1, -0.68), (1, 0.68), (0.68, 1), (-0.68, 1), (-1, 0.68), (-1, -0.68), (-0.68, -1), (0.68, -1))
    square = ((1, -1), (1, 1), (1, 1), (-1, 1), (-1, 1), (-1, -1), (-1, -1), (1, -1))
    at = lambda half, z, shape=cut: [(half * x, half * y, z) for x, y in shape]
    k.skin([at(6.9, 0.35, square), at(7.1, 6.5), at(8.6, 7.3), at(7.3, 7.9), at(5.4, 1.4, square)],
           lambda band, i: "lip" if band == 2 else "tub", False, (False, False))
    k.sheet([(5.4 * x, 5.4 * y, 1.4) for x, y in corners(1, 1)], (0, 0, 1), "tub")
    for s in SIDES:
        runner(k, s)


# Worn edges and shade in the corners smear on faces this large.
PLAIN = {"bevel": 0, "grime": None, "wear": None}

MODELS = {"port-tub-cart": model("port-tub-cart", cart, {
    "tub": ("paint", "plastic", 0x758ECF, PLAIN), "lip": ("paint", "plastic", 0x8AAEDB, PLAIN), "runner": ("trim", "plastic", 0xEFEFEF, {"custom": lamp, "bevel": 0.3})},
    "08F46 08F47 08F48 08F49 08F50 08F51 08F52 08F53", ["underside", "purpose", "which end is the front"])}
