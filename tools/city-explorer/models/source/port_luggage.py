"""Suitcases and soft bags waiting at the port, alone or in piles (08F212-221).

Straps, stitching and corner patches are in the texture, because the port
holds hundreds of bags. Sizes are true lengths."""

from shop_parts import *

USES = ["shop_parts.py"]
# hide, strap, patch
TAN, TWEED, SKY, DARK = (0xC7928A, 0x8A654D, 0xA8705F), (0x68543A, 0xCFBAA6, 0x4A3D2A), (0x758ECF, 0x3A5FC0, 0x5570B4), (0x414141, 0x5C6262, 0x2C2C2E)


def hide(look, woven):
    """Two straps, a stitched edge and patched ends. The mask runs along the
    bag: from -1 at one end to 1 at the other."""
    _, strap, patch = look

    def make(n, c, r):
        u = n.math("ABSOLUTE", n.attr())
        off = n.math("ABSOLUTE", n.math("SUBTRACT", u, 0.54))
        belt = n.math("SUBTRACT", 1.0, n.ramp(off, 0.075, 0.09))
        end = n.ramp(u, 0.86, 0.875)
        if woven:
            c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5.0, 2), 0.4, 0.6), 0.5), c, rgb(0x8A5538))
        c = n.mix(end, c, rgb(patch))
        c = n.mix(belt, c, rgb(strap))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", belt, 0.12)), (n.math("ADD", belt, n.math("MULTIPLY", end, 0.6)), 0.12)

    return make


def bag(m, skin_, x, y, z=0.0, turn=0, size=(14, 5, 12), flat=False, soft=False, handle=True, buckles=True, rolled=True):
    """size is length, depth and height when standing on the long edge."""
    long, deep, high = size
    with stood(m, x, y, z / T, turn), framed(m, TRUE):
        lay = Matrix.Translation((0, high / 2, deep / 2)) @ Matrix.Rotation(pi / 2, 4, "X") if flat else Matrix()
        with framed(m, lay):
            roll = min(deep, high) * (0.34 if soft else 0.16)
            a, b, pull = long / 2, deep / 2, roll * (0.6 if soft else 0.3)
            rows = []
            for w, inset, end in ((0, 0, 0), (high - roll, 0, 0), (high, roll, pull)) if rolled else ((0, 0, 0), (high, 0, 0)):
                rows.append([m.v((s * (a - end), t * (b - inset), w), mask=s * (a - end) / a) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            m.grid(rows, skin_, wrap=True, smooth=False)
            m.cap(rows[-1], skin_)
            if flat:
                m.cap(rows[0], skin_, flip=True)
            for s in (-1, 1) if buckles else ():
                u = s * long * 0.27
                m.f([m.v(p) for p in ((u + 0.8, b + 0.12, high * 0.6), (u - 0.8, b + 0.12, high * 0.6), (u - 0.8, b + 0.12, high * 0.6 + 1.5), (u + 0.8, b + 0.12, high * 0.6 + 1.5))], ink(169), False)
            if handle:
                m.f([m.v(p) for p in ((-1.9, -0.4, high + 0.1), (1.9, -0.4, high + 0.1), (1.6, 0.4, high + 0.35), (-1.6, 0.4, high + 0.35))], ink(119, "plastic"), False)


def pile(x, y, *layers):
    """Each bag lies flat on the one below; the top one is soft."""
    bags, z = [], 0
    for i, (turn, long, high, deep, *shift) in enumerate(layers):
        bags.append(dict(x=x, y=y, z=z, turn=turn, size=(long, deep, high), flat=True, soft=i == len(layers) - 1, handle=i == len(layers) - 1, buckles=False, rolled=i == len(layers) - 1))
        z += deep - 0.05
    return bags


def up(x, y, turn, *size, **more):
    return dict(x=x, y=y, turn=turn, size=size, **more)


def luggage(name, tag, look, *bags):
    def build():
        m = begin(name)
        material(f"{name}.goods.hide.paint", look[0], 0.72 if look is TWEED else 0.46, custom=hide(look, look is TWEED), bevel=0.45)
        for b in bags:
            bag(m, f"{name}.goods.hide.paint", **b)
        finished(m, 256)

    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [tag], "inferred": ["far sides", "handles", "buckles"]}


BAGS = [
    ("tan-suitcase", "08F212", TAN, up(0.5, 0.3, -69, 14, 5, 12)),
    ("tan-luggage-pile", "08F213", TAN, *pile(-0.5, -1.5, (-56, 15, 9.6, 5), (-22, 13.4, 9, 5), (-50, 10.5, 7, 4.8))),
    ("tan-suitcase-turned", "08F214", TAN, up(1, -2, 13, 13.4, 5, 12)),
    ("black-holdall", "08F215", DARK, dict(x=0, y=0, turn=-45, size=(8.6, 3.2, 11), flat=True, soft=True, buckles=False)),
    ("tweed-luggage-pile", "08F216", TWEED, *pile(0, 0, (-45, 15, 10, 5.6), (-58, 13, 8.6, 4.8), (-40, 10.4, 7, 4.8))),
    ("tweed-suitcase-pair", "08F217", TWEED, up(-2.3, 3.2, 7, 12.6, 4.6, 12.2), up(-1.4, -3.2, 4, 11.4, 4.4, 11)),
    ("tweed-luggage-pile-turned", "08F218", TWEED, *pile(-1.4, 0.8, (10, 13, 10, 5), (22, 12, 8.6, 5), (14, 9.6, 7, 4.8))),
    ("blue-suitcase-pair", "08F219", SKY, up(1.6, -1.4, -14, 16, 4.6, 12.2), up(1.6, 6, -13, 10.8, 4.4, 8.6)),
    ("blue-luggage-pile", "08F220", SKY, *pile(0.4, 2, (-35, 13.4, 10, 5.2), (8, 12, 8.6, 4.8), (0, 10, 7, 4.6))),
    ("blue-suitcase", "08F221", SKY, up(-2, 8.4, 5, 11, 3, 7)),
]
MODELS = {name: luggage(name, *rest) for name, *rest in BAGS}
