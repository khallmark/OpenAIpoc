"""Open frames of posts and thin bars that hold up decks: white steel with cross
braces, round timber poles, and rusty scaffolds.

Sprites 18F93 to 18F122, 20F221 to 20F236, 50F134 to 50F138, 08F245 and 08F246. The
maps line them up and stack them, so a post fills its corner of the tile, touches the
post of the next tile and runs from the foot of the storey to its top. The sprites have
one drawing for a frame on a floor and one for a frame on another frame. They differ in
what the floor hides, so one file serves both.

Zero height is the foot of the storey, not the top of its floor."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
# A tile ends below 20, where the next one begins.
TOP = 19.99
# Keeps a post off the edge of its floor, which lies on the edge of the tile.
GAP = 0.02


def corner(half):
    """Where the middle of a post stands, across and along."""
    return HALF - GAP - half


def round_post(k, x, y, r, side, end, sides=10):
    """A pole with plain ends, so that one on top of another goes on without a seam."""
    k.lathe([(0, 0), (r, 0), (r, TOP), (0, TOP)], lambda i: end if i == 2 else side, at=(x, y), sides=sides)


def square_post(k, x, y, half, ink):
    c = .3
    outline = rect((x - half, y - half), (x + half, y + half), c)
    k.loft([[(*p, z) for p in outline] for z in (0, TOP)], ink)


def bar(k, a, b, r, ink):
    """A round bar between two posts. It ends just under their skin: the viewer shades
    corners only, so ends deep inside a post would darken the whole bar."""
    k.tube([a, b], r, ink, 6, caps=False)


# ----------------------------------------------------------------- white steel


def steel(k, name, corners, braced):
    f = Finish(name, bevel=0)
    tube = f.paint("tube", 0xDCDACB, 0.34, vary=(0xAEAE9A, 0.5, 0.45), grime=(0x514941, 0.4))
    rod = f.paint("rod", 0xCCCBBF, 0.4, vary=(0x9A9C90, 0.6, 0.45))
    end = f.dark("end", 0x303838, 0.7)
    p = corner(1.5)
    for x, y in corners:
        round_post(k, x * p, y * p, 1.5, tube, end)
    if braced:
        # The two rods cross in the middle, one before the other.
        for way in (-1, 1):
            at = lambda x: (x, p + way * .4, 10.7 + way * .75 * x)
            bar(k, at(.8 - p), at(p - .8), .55, rod)


# ---------------------------------------------------------------- timber poles


def timber(k, name):
    """Four thick poles, and two thin ones along each side."""
    f = Finish(name, bevel=0)
    log = f.wood("log", 0xE6B78A, "z", 0.35, 0.4, vary=(0xE9C468, 0.3, 0.4), grime=(0x9A6A48, 0.4))
    end = f.wood("end", 0xDBB68E, "x", 0.3, 0.55)
    p = corner(2.4)
    for x, y in ALL:
        round_post(k, x * p, y * p, 2.4, log, end)
    for axis in "xy":
        pole = f.wood(f"pole-{axis}", 0xF2CDA0, axis, 0.25, 0.45, vary=(0xD9A269, 0.4, 0.35))
        for s in (-1, 1):
            for z in (5.1, 15.2):
                a, b = (2.1 - p, s * p, z), (p - 2.1, s * p, z)
                bar(k, *((a, b) if axis == "x" else ((a[1], a[0], z), (b[1], b[0], z))), .65, pole)


# ------------------------------------------------------------- rusty scaffolds


RUST = dict(post=0xA2694F, worn=0x7C5C3A, patch=0x93492A, bar=0xB9B4B2)
PORT = dict(post=0xA87C4C, worn=0x7A6238, patch=0xC08048, bar=0xB6BCB4)


def scaffold(k, name, ink, whole):
    """Square posts, two rails along a side and an upright between them. A whole
    frame has four such sides, a single one only the front."""
    f = Finish(name, bevel=0)
    post = f.paint("post", ink["post"], 0.62, vary=(ink["worn"], 0.16, 0.7), grime=(0x3A2216, 0.4), custom=patched(ink["patch"]))
    rail = f.steel("rail", ink["bar"], 0.42, 0.35, vary=(0x6D6969, 0.6, 0.6))
    p = corner(1.25)
    for x, y in ALL if whole else FRONT:
        square_post(k, x * p, y * p, 1.25, post)
    low, high = (4.6, 15) if whole else (5.9, 16.4)
    # Where the uprights stand on each side: off the middle, so that a near one and the
    # far one behind it are both seen, as in the sprites.
    for turn, u in enumerate((-1.2, -.7, .7, 2.2) if whole else (.6,)):
        with k.at((0, 0, 0), 90 * turn):
            for z in (low, high):
                bar(k, (1.1 - p, p, z), (p - 1.1, p, z), .55, rail)
            bar(k, (u, p, low), (u, p, high), .5, rail)


def patched(hexa):
    """Broad patches of another rust, with a fine rough skin over all."""
    def make(n, c, r):
        t = n.math("MULTIPLY", n.ramp(n.noise(0.22, 3), 0.5, 0.62), 0.7)
        h = n.noise(2.4, 4)
        c = n.mix(t, c, rgb(hexa))
        return n.mix(n.math("MULTIPLY", n.ramp(h, 0.45, 0.7), 0.3), c, n.mix(1.0, c, (0.6, 0.55, 0.5), "MULTIPLY")), r, (h, 0.04)
    return make


ALL = [(x, y) for x in (-1, 1) for y in (-1, 1)]
FRONT = [(-1, 1), (1, 1)]


def model(draw, name, size, *rest):
    def build():
        k = Plan("frame")
        draw(k, name, *rest)
        k.done(size, occlusion=2.0, margin=4)
    return build


MODELS = {name: entry(model(draw, name, size, *rest), tags, *inferred) for name, draw, size, rest, tags, inferred in (
    ("steel-brace", steel, 256, (FRONT, True), "18F115 18F116 18F117 18F120 18F121 18F122 20F235 20F236", ("far side",)),
    ("steel-posts", steel, 256, (ALL, False), "20F221", ()),
    ("timber-frame", timber, 512, (), "18F93 18F94", ()),
    ("rusty-scaffold", scaffold, 512, (RUST, True), "50F134 50F135", ()),
    ("rusty-scaffold-side", scaffold, 256, (RUST, False), "50F136 50F138", ("far side",)),
    ("port-scaffold", scaffold, 512, (PORT, True), "08F245 08F246", ()),
)}
