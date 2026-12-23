"""A long bench of padded ovals in a gold tube frame.

The frame bends round each end into an open ring for an arm. A large oval sits
across every joint, so an end and a middle section each hold half of it. The
slums and the scrapyard have the same bench broken, with its frame bent."""

from seat_parts import *

USES = ["seat_parts.py"]
J = 11.99999  # a hair short of the tile's edge, so that a turned copy cannot cross it
RAIL, FRONT = (-6, 8.2), (6, 2.75)


def oval(n, start=-90):
    out = []
    for i in range(n + 1):
        t = math.radians(start + i * (180 if start == -90 else 360) / n)
        out.append(tuple(0 if abs(v) < 1e-9 else math.copysign(abs(v) ** 0.85, v) for v in (cos(t), sin(t))))
    return out


def pad(k, put, a, b, whole=False, flat=False):
    """Half an oval from the joint outward, or a whole one, bound with gold.
    put maps length, width and height above the pad. A flat one has no underside."""
    edge = oval(8, 0) if whole else oval(7 if a > 10 else 5)
    ring = lambda f, h: [put(a * f * u, b * f * v, h) for u, v in edge]
    rim = ring(1.06, 0)
    for side in (1,) if flat else (1, -1):
        inner, top = ring(0.9, 0.6 * side), put(0, 0, 1.3 * side)
        for j in range(1, len(edge)):
            inside = put(a * edge[j][0] * 0.5, b * edge[j][1] * 0.5, -2 * side)
            k.face([rim[j - 1], rim[j], inner[j], inner[j - 1]], inside, k.gold)
            k.face([inner[j - 1], inner[j], top], inside, k.pad)


def seat_pad(x, s):
    return lambda u, v, n: (x + s * u, 0.7 + v, 2.95 - 0.012 * v + n / TALL)


def back_pad(x, s):
    return lambda u, v, n: (x + s * u, -5.2 - 0.25 * v + n, 5.75 + v / TALL)


def middle(k, steps=1):
    # The front rail stops at the joint, so its ends are closed.
    for at, r, sides, shut in ((RAIL, 0.6, 5, False), (FRONT, 0.42, 4, True)):
        k.rod([(J * (2 * i / steps - 1), *at) for i in range(steps + 1)], r, k.gold, sides, (shut, shut))
    for s in SIDES:
        pad(k, seat_pad(-J * s, s), 6, 4.9, flat=True)
        pad(k, back_pad(-J * s, s), 6, 3.3)
    pad(k, seat_pad(0, 1), 4.7, 4.7, whole=True, flat=True)
    pad(k, back_pad(0, 1), 4.4, 3.2, whole=True)


def outward(s):
    return lambda p: (s * (p[0] - J), *p[1:])


def end(k, s, arm="feet"):
    pad(k, seat_pad(-J * s, s), 16, 4.9, flat=True)
    pad(k, back_pad(-J * s, s), 12.8, 3.3)
    if not arm:
        return
    at = outward(s)
    k.rod([at(p) for p in [*bend([(0, *RAIL), (17, *RAIL, 5), (17.2, 7, 7.8, 6.5), (17.2, 6.8, 3.4)]), (16.4, 3.8, 2.2)]], 0.6, k.gold, caps=(False, True))
    if arm == "feet":
        # Both feet are one bent bar that passes under the seat.
        k.rod([at(p) for p in [(16.3, 7.8, 0.45), (15.8, 4.2, 2.2), (15.8, -4.2, 2.2), (16.3, -7.8, 0.45)]], 0.48, k.gold)


def stumps(k, kind, s):
    """The pads that end at a joint are closed here, as nothing carries them on."""
    for side in SIDES if kind == "middle" else (s,):
        for put, b in ((seat_pad, 4.9), (back_pad, 3.3)):
            at = put(-J * side, side)
            low = [] if put is seat_pad else [(-0.9, -0.6), (0, -1.3), (0.9, -0.6)]
            k.face([at(0, b * v, n) for v, n in [(1.06, 0), (0.9, 0.6), (0, 1.3), (-0.9, 0.6), (-1.06, 0), *low]], at(3, 0, 0), k.pad)


def inside(x):
    return max(-J, min(J, x))


def wreck(k, kind, how):
    s = -1 if kind == "left" else 1
    if how == "sagging":
        low = (lambda x: 3 * math.exp(-(((x + 3) / 6) ** 2))) if kind == "middle" else (lambda x: 2.4 * max(0, 1 - abs(x + J * s) / 11))

        def sag(p):
            x, y, z = p
            h = max(0, z - 3) / 5.2
            return inside(x), y + h * (0.8 - 0.3 * low(x)), max(0.35, z - 1.9 - h * low(x) - 0.05 * max(0, y))
        with k.within(sag):
            middle(k, 6) if kind == "middle" else end(k, s, "ring")
            stumps(k, kind, s)
        return

    # The back has folded behind the seat, and the arm ring lies on the ground.
    def fold(p):
        x, y, z = p
        h = max(0, z - 3.2)
        return inside(x), y + 1 - h * 0.62, max(0.4, 1.6 + h * 0.36 if z > 3.2 else z - 1.6)
    with k.within(fold):
        middle(k) if kind == "middle" else end(k, s, None)
        stumps(k, kind, s)
    if kind == "middle":
        k.rod([(2, -6.5, 3), (7, -5, 2.6), (11.4, -3.2, 1.6)], 0.55, k.gold)
        return
    at = outward(s)
    k.rod([at(p) for p in [(0, -8.1, 3.3), (11, -8.1, 3.3), (14, -6.6, 2.2)]], 0.6, k.gold)
    ring = [(13.5, -3, 1), (18, -5.5, 2, 3), (22.6, -3.5, 0.6)] if kind == "left" else [(14, -6.6, 2.2), (21, -6, 1.4, 3.5), (22.8, 5.4, 0.6, 4), (15, 7.6, 0.6, 3), (12.5, 4, 0.9)]
    k.rod([at(p) for p in bend(ring)], 0.6, k.gold)


def bench(name, kind, how=None, paint=(0x2861D3, 0xDDBB62)):
    def build():
        k = Seat()
        k.pad = cloth(f"{name}.pad", paint[0], section=True)
        k.gold = metal(f"{name}.frame", paint[1], 0.8 if how else 0.3, 0.35 if how else 0.9)
        if how:
            wreck(k, kind, how)
        elif kind == "middle":
            middle(k)
        else:
            end(k, -1 if kind == "left" else 1)
        k.finish()
    return build


MODELS = {
    f"ring-bench-{kind}": entry(bench(f"ring-bench-{kind}", kind), *tags)
    for kind, tags in {
        "left": ("01F74", "01F79", "01F71", "01F82"),
        "middle": ("01F75", "01F78", "01F72", "01F81"),
        "right": ("01F76", "01F77", "01F73", "01F80"),
    }.items()
}
FADED, RUSTED = (0x59829A, 0x71593C), (0x2C828E, 0x866138)
for prefix, paint, wrecks in (
    ("slum", FADED, {"28F64": "middle sagging", "28F65": "right sagging", "28F66": "left sagging", "28F67": "middle folded", "28F68": "left folded", "28F69": "right folded"}),
    ("scrap", RUSTED, {"33F174": "middle sagging", "33F176": "left sagging", "33F177": "middle folded", "33F178": "left folded"}),
):
    for tag, shape in wrecks.items():
        kind, how = shape.split()
        name = f"{prefix}-ring-bench-{how}-{kind}"
        MODELS[name] = entry(bench(name, kind, how, paint), tag, guessed=["how the frame is bent"])
