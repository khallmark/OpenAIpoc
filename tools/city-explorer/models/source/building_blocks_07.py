"""Solid blocks that fill a whole tile and storey: the core of walls, piers and
embankments in the Corporate HQ and the slums, sprites 07F216 and 07F217.

The maps stack them by the thousand, in every direction, so a block is six flat faces.
All of its detail is in the picture, which repeats after a tile and after a storey: it
is drawn on a ring for each direction, in four dimensions, where the end of a tile is
its beginning. The sides carry the same picture, so it also goes round every corner.

The maps often put a wall into the block's own tile, on its low x or low y edge: the
brick or glass on the far side of a building, which the original camera never saw. The
two far faces stand back a little, so that this wall shows. The top still reaches the
edge, so a run of blocks has no slits.

07F216 is packed rubble. 07F217 is concrete that shows its reinforcement: a net of
rods lies in the near and far face, a second one in the middle, and their ends come out
at the other sides and on top."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]
HALF, HIGH = 12, 20 * TALL
# A tile ends below 20, where the next one begins. A lower top would lie under the top
# edge of the walls in the same tile.
UP = 19.9998
# How far the far faces stand back, and where they come forward to the top.
BACK, LIP = 0.05, 19.9
# Rods, from the middle of the tile: upright ones along x, level ones up from the floor
# of the storey, and the two nets across y. A net repeats halfway through the tile.
UPRIGHT, LEVEL, NET = (-7.25, 5.25), (0.9, 5.9, 10.9, 15.9), (-0.9, 11.1)


class Ring:
    """Patterns over one face that go on without a seam in the next tile."""

    def __init__(self, n, along, up, rise):
        self.n = n
        part = n.new("SeparateXYZ", {0: n.pos}).outputs
        look = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs
        # The sides run on round the block, so that no corner mirrors its picture.
        way = n.math("SUBTRACT", look[0], look[1]) if up == 2 else 1
        circle = []
        for place, length in ((n.math("MULTIPLY", part[along], n.math("SIGN", way)), 2 * HALF), (part[up], rise)):
            r = length / TAU
            angle = n.math("DIVIDE", place, r)
            circle += [n.math("MULTIPLY", n.math(f, angle), r) for f in ("COSINE", "SINE")]
        self.at = n.new("CombineXYZ", dict(zip((0, 1, 2), circle))).outputs[0]
        self.w = circle[3]

    def _sized(self, kind, scale, inputs, **props):
        return self.n.new(kind, {"Vector": self.at, "W": self.w, "Scale": scale, **inputs}, **props).outputs

    def noise(self, scale, detail=3, rough=0.55):
        return self._sized("TexNoise", scale, {"Detail": detail, "Roughness": rough}, noise_dimensions="4D")[0]

    def stones(self, scale, feature="F1"):
        return self._sized("TexVoronoi", scale, {}, voronoi_dimensions="4D", feature=feature)


def tint(n, value, stops):
    """A color from a list of (place, hex)."""
    ramp = n.new("ValToRGB", {0: value})
    line = ramp.color_ramp.elements
    while len(line) < len(stops):
        line.new(0.5)
    for e, (at, ink) in zip(line, stops):
        e.position, e.color = at, (*rgb(ink), 1)
    return ramp.outputs[0]


def rubble(along, up, rise, light):
    """Small stones of many colors, pressed into brown earth."""
    def make(n, c, r):
        ring = Ring(n, along, up, rise)
        height, paint = 0.0, c
        # Two sizes of broken stone. The larger ones take some of the room of the smaller.
        for scale, share in ((1.25, 1), (0.7, 0.4)):
            cell, seam = ring.stones(scale), ring.stones(scale, "DISTANCE_TO_EDGE")[0]
            pick = n.new("SeparateColor", {0: cell["Color"]}).outputs
            stone = tint(n, pick[0], [(0, 0x4F453A), (.18, 0x7C6552), (.38, 0x6A6358), (.56, 0x757468), (.74, 0x876E5A), (.9, 0x898678), (1, 0xA89F92)])
            here = n.math("MULTIPLY", n.ramp(seam, .02, .1), n.math("LESS_THAN", pick[1], share))
            paint = n.mix(here, paint, stone)
            height = n.math("MAXIMUM", height, n.math("MULTIPLY", here, n.math("ADD", .5, n.math("MULTIPLY", pick[2], .5))))
        fine = ring.noise(1.7, 4, .7)
        shade = n.math("ADD", light - .3, n.math("MULTIPLY", fine, .6))
        paint = n.mix(1, paint, n.new("CombineColor", {0: shade, 1: shade, 2: shade}).outputs[0], "MULTIPLY")
        return paint, r, (n.math("ADD", height, n.math("MULTIPLY", fine, .4)), 0.35)
    return make


def block(name, side_x, side_y, top):
    """Six faces. Each takes the material of the way it looks."""
    k = Plan(name)
    ring = lambda back, z: [(x, y, z) for x, y in rect((back - HALF, back - HALF), (HALF, HALF))]
    k.loft([ring(BACK, 0), ring(BACK, LIP), ring(0, UP)],
           lambda band, side: top if side < 0 else (side_y, side_x)[side % 2])
    # Even the lip keeps a face of its own, or it would bend the light on the whole side.
    k.done(512, occlusion=0.01, sharp=5, margin=6)


def rubble_block():
    f = Finish("rubble-block", bevel=0)
    earth = lambda name, light, *way: f.paint(name, 0x43372A, 0.9, custom=rubble(*way, light))
    block("rubble", earth("east", 1.2, 1, 2, HIGH), earth("south", 1.2, 0, 2, HIGH), earth("top", 1.25, 0, 1, 2 * HALF))


def concrete(along, up, rise, bars=(), ends=(), deep=0):
    """Poured concrete. bars: (axis, places, period) of rods that lie in the face. ends:
    the places along both ways where a rod comes out, with their periods. deep: how dark
    the cut end of a rod is."""
    def make(n, c, r):
        ring = Ring(n, along, up, rise)
        part = n.new("SeparateXYZ", {0: n.pos}).outputs

        def off(axis, places, period):
            """How far a point is from the nearest of these lines, in any tile."""
            near = 99.0
            for p in places:
                d = n.math("SUBTRACT", part[axis], p)
                near = n.math("MINIMUM", near, n.math("ABSOLUTE", n.math("WRAP", d, period / 2, -period / 2)))
            return near

        fine, wide = ring.noise(1.9, 3, .7), ring.noise(.16, 3)
        grit = n.new("SeparateColor", {0: ring.stones(.9)["Color"]}).outputs[0]
        paint = n.mix(n.math("MULTIPLY", n.ramp(wide, .4, .66), .5), c, rgb(0x9C9A90))
        paint = n.mix(n.math("MULTIPLY", n.ramp(grit, .66, .72), .5), paint, rgb(0x8C857B))
        shade = n.math("ADD", .62, n.math("MULTIPLY", fine, .72))
        paint = n.mix(1, paint, n.new("CombineColor", {0: shade, 1: shade, 2: shade}).outputs[0], "MULTIPLY")
        height = n.math("MULTIPLY", fine, .3)
        for d, half in [(off(*bar), .5) for bar in bars] + [(n.math("SQRT", n.math("ADD", n.math("POWER", off(*u), 2), n.math("POWER", off(*v), 2))), .95) for u, v in ends]:
            # Rust has run a little way into the concrete.
            paint = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1, n.ramp(d, half, half + 1.1)), .45), paint, rgb(0x8E6B4A))
            rod = n.math("SUBTRACT", 1, n.ramp(d, half - .1, half + .1))
            paint = n.mix(rod, paint, n.mix(n.ramp(fine, .35, .65), rgb(0x6E4128), rgb(0x8A5230)))
            round_ = n.math("SQRT", n.math("MAXIMUM", 0, n.math("SUBTRACT", 1, n.math("POWER", n.math("DIVIDE", d, half), 2))))
            height = n.math("ADD", height, n.math("MULTIPLY", round_, 1.2))
            if deep:
                paint = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1, n.ramp(d, .35, .6)), deep), paint, rgb(0x1C1810))
        return paint, r, (height, 0.35)
    return make


def reinforced_block():
    f = Finish("reinforced-block", bevel=0)
    pour = lambda name, *way, **more: f.paint(name, 0xB9B8B2, 0.85, custom=concrete(*way, **more))
    # Blender's y runs the other way.
    across = tuple(-y for y in NET)
    level = (2, tuple(z * TALL for z in LEVEL), HIGH)
    upright, net = (0, UPRIGHT, 24), (1, across, 24)
    block("reinforced", pour("ends", 1, 2, HIGH, ends=[(net, level)], deep=.85),
          pour("net", 0, 2, HIGH, bars=[level, upright]),
          pour("top", 0, 1, 2 * HALF, ends=[(upright, net)]))


MODELS = {
    "rubble-block": entry(rubble_block, "07F216", "far sides"),
    "reinforced-block": entry(reinforced_block, "07F217", "far sides"),
}
