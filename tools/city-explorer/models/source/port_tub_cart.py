"""An open blue tub on two white runners, left in crowds outside the spaceports.

One port section holds 91, so every triangle counts: faces that the floor or
another part hides are left out, and the lamp on the hub is painted on."""

from chair_parts import *

USES = ["chair_parts.py"]
HUB = (6.2, 1.5)


def lamp(n, c, r):
    """A blue lens in the outer face of the left hub."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    a, b = n.math("ADD", y, HUB[0]), n.math("SUBTRACT", z, HUB[1] * TALL)
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
    t = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 1.15, 1.25)), n.math("GREATER_THAN", x, 8.45))
    return n.mix(t, c, rgb(0x2C828E)), n.math("SUBTRACT", r, n.math("MULTIPLY", t, 0.2)), (t, 0.0)


def runner(k, s):
    """A bar with a round hub at the front that sweeps up to a fin at the back."""
    out, in_ = (s, 0, 0), (-s, 0, 0)
    flat = lambda x, outline, way: k.sheet([(s * x, y, z) for y, z in outline], way, "runner")
    edge = lambda x, far, a, b, way: k.sheet([(s * x, *a), (s * far, *a), (s * far, *b), (s * x, *b)], way, "runner")
    sweep = [(5, 1.6), (-2, 2), (-5, 3.6), (-8.1, 4.8)]
    flat(8.3, [(-8.1, 0), (5, 0), *sweep], out)
    for a, b in zip(sweep, sweep[1:]):
        edge(7, 8.3, a, b, (0, 0, 1))
    edge(7, 8.3, sweep[-1], (-8.1, 0), (0, -1, 0))
    # The tub covers the rest of the inner side.
    flat(7, [(-8.1, 0), (-6, 0), (-6, 3.99), (-8.1, 4.8)], in_)
    n = 8
    ring = [(HUB[0] + 2.4 * cos(a), HUB[1] + 2.4 * sin(a) / TALL) for a in [(i + 0.5) * TAU / n - pi / 2 for i in range(n)]]
    flat(8.5, ring, out)
    flat(6.9, [q for q in ring if q[0] > HUB[0] - 1], in_)
    for a, b in zip(ring, ring[1:]):
        middle = ((a[0] + b[0]) / 2 - HUB[0], (a[1] + b[1]) / 2 - HUB[1])
        if middle[0] > -1 or middle[1] > 0:
            edge(6.9, 8.5, a, b, (0, *middle))


def cart(k):
    # Up the outside, over the lip and down into the hollow. The walls curve
    # through the corners, so eight sides are enough.
    at = lambda half, z: [(x, y, z) for x, y in [(half * a, half * b) for a, b in
                          ((1, -0.68), (1, 0.68), (0.68, 1), (-0.68, 1), (-1, 0.68), (-1, -0.68), (-0.68, -1), (0.68, -1))]]
    k.skin([at(6.9, 0.35), at(7.1, 6.5), at(8.6, 7.3), at(7.3, 7.9), at(5.8, 1.4)], lambda band, i: "lip" if band == 2 else "tub", False, (False, True))
    for s in SIDES:
        runner(k, s)


MODELS = {"port-tub-cart": model("port-tub-cart", cart, {
    "tub": ("paint", "plastic", 0x758ECF, {"bevel": 0.4, "grime": None}), "lip": ("paint", "plastic", 0x8AAEDB), "runner": ("trim", "plastic", 0xEFEFEF, {"custom": lamp, "bevel": 0.3})},
    "08F46 08F47 08F48 08F49 08F50 08F51 08F52 08F53", ["underside", "purpose", "which end is the front"])}
