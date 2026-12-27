"""Posts of the battle maps whose foot is wider than the shaft.

Most fill the corner where two walls meet, which come from -x and from -y, so the
shaft stands in the low corner of its tile and its foot runs round the outside. The
splayed post is four units wide at the top, like the plain posts that stand on it.

A post is a stack of square rings, and fills its storey. Where the tile has a floor,
only what rises over its top at a height of 2 shows of the foot."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]
FOOT, UP = 0.005, 19.985
WEDGE = ((-0.6, 19.2), (3.7, 19.2), (3.1, 17.2), (1.9, 14.6), (1.2, 14.6), (0, 17.2))


def square(lo, hi, z):
    return [(lo, lo, z), (hi, lo, z), (hi, hi, z), (lo, hi, z)]


def stack(k, rings, inks):
    """inks has one material for each band, or a pair of them: for the outside of the
    corner and for its back. A step out or in is a band too."""
    pairs = [ink if isinstance(ink, tuple) else (ink, ink) for ink in inks]
    with k.part():
        k.loft([square(*r) for r in rings], lambda band, side: pairs[band][side in (0, 3)])


def courses(step, depth):
    """Joints that run round the shaft."""
    def make(n, c, r):
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        far = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", z, step * TALL), step * TALL / 2))
        joint = n.ramp(far, step * TALL * 0.36, step * TALL * 0.5)
        return n.mix(n.math("MULTIPLY", joint, 0.75), c, n.mix(1.0, c, (0.36, 0.33, 0.32), "MULTIPLY")), r, (n.math("SUBTRACT", 1.0, joint), depth)
    return make


def splayed(name, steel, back, stain):
    """The pier at the corner of a colonnade. A foot runs out along both sides. The back
    has a darker coat, like the back of the plain post that stands on it."""
    def build():
        k, f = Plan("post"), Finish(name, bevel=0.2)
        ink, dark = (f.steel(part, tone, 0.55, 0.35, vary=stain, wear=(0x9A9E9C, 0.6), grime=(0x26282A, 0.45))
                     for part, tone in (("pier", steel), ("back", back)))
        stack(k, [(0, 4, UP), (0, 4, 7), (0, 3.3, 6.2), (0, 3.3, FOOT)], [(ink, dark)] * 3)
        # The outline of a foot, from the shaft out to its toe and back along the floor.
        spur = [(3, 5.9), (4.3, 4.3), (6.2, 3.3), (9, 2.75), (9.2, 1.5), (3, 1.5)]
        for turned in (False, True):
            swap = (lambda p: (p[1], p[0], p[2])) if turned else (lambda p: p)
            wide = (1.9, 1.7, 1.55, 1.3, 1.3, 1.9)
            with k.part():
                near, far = ([swap((x, 1.75 + s * w / 2, z)) for (x, z), w in zip(spur, wide)] for s in (-1, 1))
                inside = swap((4.4, 1.75, 2.6))
                k.face(near, inside, ink)
                k.face(far, inside, ink)
                for i in range(4):
                    k.face([near[i], near[i + 1], far[i + 1], far[i]], inside, ink)
        k.done(256, occlusion=2.5, margin=6)
    return build


def truss(name, shaft, headed=False):
    """A dark post on a pale foot. Some carry a pale joint for the girders at the head."""
    def build():
        k, f = Plan("post"), Finish(name, bevel=0.15)
        dark = f.steel("shaft", shaft, 0.5, 0.4, vary=(0x23282A, 0.5, 0.5), grime=(0x14181A, 0.4))
        pale = f.steel("foot", 0xC8CBCA, 0.45, 0.3, grime=(0x4A4E50, 0.5))
        stack(k, [(0, 3.1, UP), (0, 3.1, 4.6), (-1, 4.1, 3), (-1, 4.1, FOOT)], [dark, pale, pale])
        if headed:
            # A wedge on each outer side, narrow below, as the girders come together.
            for turned in (False, True):
                swap = (lambda p: (p[1], p[0], p[2])) if turned else (lambda p: p)
                with k.part():
                    k.loft([[swap((x, y, z)) for x, z in WEDGE] for y in (3.1, 3.6)], pale)
        k.done(256, occlusion=2.5, margin=6)
    return build


def garden():
    k, f = Plan("post"), Finish("garden-post", bevel=0.2)
    stone = f.paint("stone", 0xC9BEB2, 0.75, custom=courses(2.45, 0.35), vary=(0xB08E70, 0.9, 0.5), grime=(0x5A544E, 0.3))
    foot = f.paint("foot", 0xCFCAC4, 0.8, vary=(0x9A958E, 0.7, 0.5), grime=(0x4C4A44, 0.5))
    stack(k, [(0.6, 2.9, UP), (0.6, 2.9, 5.8), (-0.05, 3.55, 5.4), (-0.05, 3.55, FOOT)], [stone, foot, foot])
    k.done(256, occlusion=2.5, margin=6)


MODELS = {
    "splayed-post": entry(splayed("splayed-post", 0x6A6D6C, 0x4C4E4D, (0x4E5254, 0.35, 0.5)), "19L40", "back"),
    "splayed-post-mossy": entry(splayed("splayed-post-mossy", 0x6C7470, 0x4E5451, (0x3F4C42, 0.6, 0.8)), "20L39", "back"),
    "truss-post": entry(truss("truss-post", 0x3C4242), "05L49 21L43 27L50 02L59", "back"),
    "truss-post-headed": entry(truss("truss-post-headed", 0x434846, True), "05L48 21L42", "back"),
    "garden-post": entry(garden, "18L32", "back"),
}
