"""The ring bench of ring_benches.py as it lies broken in the slums and the scrapyard.

Two wrecks, read from the sprites. In one the frame has twisted: the back leans on
its rail and the arm ring still stands on its foot. In the other the seat has
tipped forward and the back lies flat behind it.

x runs along the bench, y to its front and z up, from the middle of the tile. A left
end meets a right one at x = 12 and x = -12, with the same profile there."""

import ring_benches
from seat_parts import *

USES = ["seat_parts.py"]
J = 11.99999  # a hair short of the tile's edge, so that a turned copy cannot cross it


def along(points):
    """A line through (x, y, z) points as a function of x."""
    points = sorted(points)

    def at(x):
        for a, b in zip(points, points[1:]):
            if x <= b[0]:
                break
        t = max(0, min(1, (x - a[0]) / (b[0] - a[0])))
        return lerp(a[1], b[1], t), lerp(a[2], b[2], t)
    return at


def pad(k, low, high, x, way, length, cloth, whole=False):
    """An oval cushion between two lines, bound with a gold rim: half of one from
    the joint at x, or a whole one round x. Both faces are padded."""
    n = 14 if whole else 9
    turn = [math.radians(-90 + i * (360 / n if whole else 180 / (n - 1))) for i in range(n)]
    edge = [tuple(0 if abs(v) < 1e-9 else math.copysign(abs(v) ** 0.85, v) for v in (cos(t), sin(t))) for t in turn]

    def put(u, v, h):
        X = max(-J, min(J, x + way * length * u))
        (y, z), (Y, Z) = low(X), high(X)
        d = Vector((Y - y, (Z - z) * TALL)).normalized()
        t = (1 + v) / 2
        return X, lerp(y, Y, t) + d.y * h, lerp(z, Z, t) - d.x * h / TALL
    ring = lambda f, h: [put(f * u, f * v, h) for u, v in edge]
    count = n if whole else n - 1
    for side in (1, -1):
        rows = [ring(1, 0), ring(0.95, 0.5 * side), ring(0.86, 0.6 * side), ring(0.52, 1.15 * side)]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j in range(count):
                q = (j + 1) % n
                inside = put(0.5 * edge[j][0], 0.5 * edge[j][1], -2 * side)
                k.face([a[j], a[q], b[q], b[j]], inside, k.gold if i < 2 else cloth)
        top = put(0, 0, 1.3 * side)
        for j in range(count):
            k.face([rows[-1][j], rows[-1][(j + 1) % n], top], put(0, 0, -2 * side), cloth)
    if not whole:
        # The cut through the cushion shows where no other section carries on.
        cut = [(1, 0), (0.95, 0.5), (0.86, 0.6), (0.52, 1.15), (0, 1.3), (-0.52, 1.15), (-0.86, 0.6), (-0.95, 0.5)]
        k.face([put(0, v, h) for v, h in [*cut, *[(-v, -h) for v, h in cut]]], put(0.3, 0, 0), cloth)


def bar(k, path, r=0.6):
    """A bar of the frame. It runs straight for a moment at a joint, so that its
    round end lies in the edge of the tile."""
    path = [(max(-J, min(J, x)), y, z) for x, y, z in path]
    for at, end in ((1, path[0]), (len(path), path[-1])):
        if abs(end[0]) == J:
            path.insert(at, (end[0] * 0.95, *end[1:]))
    k.rod(path, r, k.gold, 6)


def legs(k, *stumps):
    """What is left of the feet holds the seat up. The sprites hide it."""
    for path in stumps:
        bar(k, path, 0.42)


def sagging(k, kind):
    if kind == "middle":
        rail = [(-12, -2.5, 5.8), (-6, -1.5, 5.0), (0, -1, 4.7), (6, 1, 6.8), (12, 2, 8.2)]
        back, front = along([(-12, -1.8, 1.9), (12, 0, 2.3)]), along([(-12, 6.6, 0.7), (12, 7.8, 0.8)])
        bar(k, bend([rail[0], *((*p, 3) for p in rail[1:-1]), rail[-1]], 2))
        bar(k, [(x, *front(x)) for x in (-12, 12)], 0.42)
        for x, way in ((-J, 1), (J, -1)):
            pad(k, back, front, x, way, 5.6, k.pad)
            pad(k, back, along(rail), x, way, 5.2, k.mould)
        pad(k, back, front, 0, 1, 4.9, k.pad, True)
        # The middle cushion of the back has dropped behind the rail.
        pad(k, along([(-12, -1.6, 2.0), (12, -1.2, 2.2)]), along([(-12, -4.2, 5.6), (12, -3.6, 6.0)]), -1, 1, 4.6, k.mould, True)
        legs(k, [(-7, -1.2, 1.9), (-8, -2.4, 0.3)], [(7, -0.4, 2.0), (8, -2, 0.3)])
        return
    s = -1 if kind == "left" else 1
    back, front = along([(-12, -0.3, 2.3), (12, -0.3, 2.3)]), along([(-12, 7.8, 0.8), (12, 7.8, 0.8)])
    if kind == "left":
        # The ring has straightened into a post on the bar that was its foot.
        rail = [(12, 1.4, 8.1), (5, 0.6, 8.6), (-1, -1, 8.0)]
        arm = bend([rail[0], (*rail[1], 3), (*rail[2], 2), (-3.7, -2.1, 7.3, 2), (-3.8, -2.2, 0.5)])
        foot = bend([(-7.0, -5.4, 0.45), (-3.8, -2.2, 0.45, 2), (-5.2, 8.4, 0.45)])
    else:
        rail = [(-12, 1.4, 8.1), (-6, -0.4, 7.9), (1, -1, 8.5)]
        arm = bend([rail[0], (*rail[1], 3), (*rail[2], 2), (6.4, -0.2, 8.6, 3), (7.4, 5.6, 6.6, 3.5), (7, 4.2, 2.8, 3), (5.6, -0.6, 0.45)])
        foot = [(5.2, -0.8, 0.45), (8.6, 1.6, 0.45), (11.2, 10.2, 0.8)]
    bar(k, arm)
    bar(k, foot, 0.55)
    pad(k, back, front, J * -s, s, 16.6, k.pad)
    pad(k, back, along(rail), J * -s, s, 13, k.mould)
    legs(k, [(-7 * s, 0.2, 1.8), (-7.4 * s, -1.6, 0.3)])


def folded(k, kind):
    if kind == "middle":
        rail = [(-12, -0.5, 3.6), (-7, 1, 4.1), (0, 0, 3.2), (5, -1, 2.6), (12, -2, 2.6)]
        back, front = along([(-12, 6.6, 4.7), (12, 6.6, 4.7)]), along([(-12, 11.2, 1.3), (12, 11.2, 1.3)])
        bar(k, bend([rail[0], *((*p, 3) for p in rail[1:-1]), rail[-1]], 2))
        bar(k, [(x, *front(x)) for x in (-12, 12)], 0.42)
        for x, way in ((-J, 1), (J, -1)):
            pad(k, back, front, x, way, 5.6, k.pad)
        pad(k, back, front, 0, 1, 4.9, k.pad, True)
        # One cushion of the back is left. It hangs between the seat and the rail.
        pad(k, along([(-12, 5.4, 3.4), (12, 5.4, 3.0)]), along([(-12, 0.8, 3.2), (12, -0.8, 2.4)]), 2.5, 1, 4.4, k.mould, True)
        legs(k, [(-7, 0.9, 3.9), (-7.4, 6.4, 4.5)], [(7.5, -1.3, 2.6), (8, 6.4, 4.5)], [(-8, 6.5, 4.4), (-8.6, 4.2, 0.3)], [(8, 6.5, 4.4), (8.6, 4, 0.3)], [(-7, 0.6, 3.8), (-7.8, -3, 0.3)], [(8, -1.6, 2.5), (8.8, -3.4, 0.3)])
        return
    if kind == "left":
        back = along([(-4, 5.6, 6.6), (12, 6.4, 4.8)])
        front = along([(-4, 9.6, 3.6), (12, 11.2, 1.3)])
        rail = [(12, -0.9, 3.5), (5, -0.2, 5.1), (-2, 0, 5.5)]
        bar(k, bend([rail[0], (*rail[1], 3), rail[2]]))
        # A bent length of the ring still hangs from the tip of the seat.
        bar(k, bend([(-3.4, 7.4, 5.0), (-7.6, 8.6, 4.7, 3), (-10.4, 10.6, 3.2, 2), (-11.2, 11.3, 2.4)]))
        pad(k, back, front, J, -1, 15.6, k.pad)
        pad(k, along([(-12, 5.2, 5.6), (12, 5.6, 4.0)]), along(rail), J, -1, 13.4, k.mould)
        legs(k, [(5, 5.9, 5.0), (4.6, 3.6, 0.3)], [(3, -0.1, 5.2), (2.4, -2.2, 0.3)], [(-2.6, 7.6, 4.8), (-3.6, 6.6, 0.3)])
        return
    back = along([(-12, 6.4, 4.8), (4, 6.6, 3.2)])
    front = along([(-12, 11.2, 1.3), (4, 10, 1.8)])
    rail = [(-12, -0.9, 3.5), (-2, 0, 3.6), (4.6, -2.6, 2.2)]
    # The whole ring lies on the ground, from the end of the rail to the seat.
    bar(k, bend([rail[0], (*rail[1], 3), (*rail[2], 2), (7.8, -3.6, 0.5, 2.5), (9.4, 8.4, 0.5, 4), (2.2, 9.0, 0.5, 2.5), (1.4, 7.6, 1.8)], 4))
    pad(k, back, front, -J, 1, 15.6, k.pad)
    pad(k, along([(-12, 5.6, 4.0), (12, 5.4, 2.4)]), along(rail), -J, 1, 13.4, k.mould)
    legs(k, [(-5, 6.2, 4.0), (-4.6, 3.8, 0.3)], [(-5, -0.5, 3.4), (-4.4, -2.4, 0.3)])


def stained(stain, joint, low=0.52):
    """Patches of another color. They run on from a left end into a right one."""
    def make(n, c, r):
        at = n.new("VectorMath", {0: n.pos, 1: (joint, 0, 0)}, operation="ADD").outputs[0]
        t = n.ramp(n.noise(0.16, 2, at), low, low + 0.10)
        return n.mix(n.math("MULTIPLY", t, 0.85), c, rgb(stain)), r, None
    return make


def bench(name, kind, wreck, look):
    def build():
        k, joint = Seat(), {"left": -12, "middle": 0, "right": 12}[kind]
        k.pad = cloth(f"{name}.pad", look["pad"], stained(look["stain"], joint), section=True)
        k.mould = cloth(f"{name}.mould", look["mould"], stained(look["damp"], joint), section=True)
        k.gold = metal(f"{name}.frame", look["frame"], 0.8, 0.35)
        wreck(k, kind)
        k.finish()
    return build


SLUM = dict(pad=0x59829A, stain=0x418A71, mould=0x164026, damp=0x495D55, frame=0x71593C)
SCRAP = dict(pad=0x2C828E, stain=0x26707C, mould=0x0F3F44, damp=0x1E5A66, frame=0x866138)
MODELS = {}
for prefix, look, wrecks in (
    ("slum", SLUM, {"28F64": "middle sagging", "28F65": "right sagging", "28F66": "left sagging", "28F67": "middle folded", "28F68": "left folded", "28F69": "right folded"}),
    ("scrap", SCRAP, {"33F174": "middle sagging", "33F176": "left sagging", "33F177": "middle folded", "33F178": "left folded"}),
):
    for tag, shape in wrecks.items():
        kind, how = shape.split()
        name = f"{prefix}-ring-bench-{how}-{kind}"
        MODELS[name] = entry(bench(name, kind, sagging if how == "sagging" else folded, look), tag, guessed=["how the frame is bent", "the stumps under the seat"])
        # ring_benches.py also lists its first try at these. Its digest covers the
        # intact benches too, so it goes when those are next rebuilt.
        ring_benches.MODELS.pop(name, None)
