"""Blue double doors with a pale emblem, brass jambs and a split ring to pull.

Sprites 07L91 to 07L97, 07R64 to 07R70, 04L59, 04L60, 04R43, 04R44, 08L9, 08L10 and
08R9. The tall door with the wave is two storeys high, so each of its leaves is two
files. A door in a right wall shows the other face of the same leaf: both faces are
alike, and a turn puts it there.

A leaf stands in a left wall: x is 0 to 3 through the painted wall, which stays, and
the room lies toward +x. u runs from the left jamb at 0 to the right one at 24 as seen
from the room, so y = 12 - u. The leaves meet where one ends at u = 24 and the next
begins at u = 0."""

from mathutils.geometry import tessellate_polygon

from tabletop_parts import *

USES = ["tabletop_parts.py"]

FACE, BACK = 3.22, -0.22  # just clear of the painted wall
TOP = 19.99
JAMB, STILE = 2.2, 2.3

# Emblems from the seam outward: how far from it, and how high. Curves are smoothed.
WAVE_WIDE_LOW = [(18.4, 20), (18.1, 17.9), (12, 17.5), (13.9, 15.4), (14.5, 13.6), (13.8, 12.3), (8, 11.2), (9.3, 9.7), (10.5, 7.2), (9.6, 5.8), (8.2, 4.2), (7.8, 2.8), (5.9, 1.8), (STILE, 1.6)]
WAVE_WIDE_HIGH = [(STILE, 19), (7, 18.8), (9, 17.6), (9.7, 16.3), (9, 15.4), (6.2, 15.2), (7, 13.7), (10.6, 12.3), (12.7, 10.5), (13.7, 8.7), (13.2, 6.3), (11.4, 4.7), (10, 4), (14, 3.7), (16.5, 2), (17.8, .8), (18.4, 0)]
WAVE_SLIM_LOW = [(13.4, 20), (12.8, 19.2), (10.6, 18.2), (7, 17.2), (9.3, 15.6), (10, 14), (9.4, 12.4), (6.2, 10.7), (4.8, 9.7), (5.7, 7.8), (5.7, 5.3), (4.7, 2.8), (3.3, 1.5), (STILE, 1.2)]
WAVE_SLIM_HIGH = [(STILE, 19), (4.4, 18.7), (5.8, 17.6), (6, 15.5), (4.8, 13.8), (4.1, 11.6), (7.3, 11.3), (9.6, 10.3), (10, 8), (8.6, 5.7), (6.2, 2.7), (8.6, 2.6), (11, 3.3), (12.5, 1.8), (13.4, 0)]
BURST_WIDE = [(STILE, 18.6), (5.5, 18.3), (6, 16.3), (9, 16.8), (9.5, 14.8), (12.5, 15.2), (14.4, 13.1), (16.4, 11.4), (18.7, 10.6), (20.9, 10.2), (18.2, 9.7), (14.8, 8.4), (15.6, 5.5), (12.7, 5.8), (11.8, 3.9), (7.1, 3.4), (6.6, 1.8), (STILE, 1.5)]
BURST_SLIM = [(STILE, 18.3), (3.9, 18.3), (4.1, 15.4), (6.3, 16.5), (7.7, 16.3), (8.1, 14.6), (10.7, 14.6), (13, 13.9), (13.2, 12), (15.4, 10.9), (18.9, 10.2), (16, 9.5), (13.2, 7.9), (12.7, 6), (8.2, 5.4), (7.3, 3.5), (4.3, 3.5), (3.7, 1.8), (STILE, 1.6)]

# The glass of 08R9, as painted on its pane.
PANE_STILE = 3
BURST_PANE = [(PANE_STILE, 18.2), (5.7, 18.2), (5.8, 15.6), (10, 16), (10.2, 14.3), (14, 14.5), (14.8, 12.6), (16.5, 11.6), (18.8, 10.6), (20.9, 10.4), (20.9, 9.2), (17, 9.3), (14.8, 7.4), (13.6, 6), (10.2, 5.8), (9.8, 3.7), (6.5, 3.4), (5.8, 1.9), (PANE_STILE, 1.9)]


def smooth(line):
    """Cut the corners of an open line once. Its ends stay."""
    out = [line[0]]
    for (a, b), (c, d) in zip(line, line[1:]):
        out += [(a * .75 + c * .25, b * .75 + d * .25), (a * .25 + c * .75, b * .25 + d * .75)]
    return [out[0], *out[2:-2], line[-1]]


def area(poly):
    return sum(a * d - c * b for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1])) / 2


def grown(poly, by):
    """Move the outline out, without long points at the tips, and not past the tile."""
    out, way = [], 1 if area(poly) > 0 else -1
    for (a, b), (c, d), (e, f) in zip(poly[-1:] + poly, poly, poly[1:] + poly[:1]):
        n = Vector((way * (d - b), -way * (c - a))).normalized() + Vector((way * (f - d), -way * (e - c))).normalized()
        step = n.normalized() * by * min(1.7, 2 / max(.1, n.length))
        flush = d < .01 or d > 19.98
        out.append((c + step.x, d if flush else min(TOP, max(0, d + step.y / TALL))))
    return out


class Leaf:
    def __init__(self, name, side, worn=None):
        """side is 1 for the leaf right of the seam and -1 for the one left of it."""
        # Leaves meet their neighbours on every edge, where a baked bevel would show as a groove.
        self.k, f, self.side = Plan("leaf"), Finish(name, bevel=0), side
        stains = scuffs(side, worn) if worn else None
        self.skin = f.paint("skin", 0x00168E, 0.46, vary=(0x061272, 1.3, 0.7), custom=stains)
        self.stile = f.paint("stile", 0x0226A2, 0.42, vary=(0x061272, 2.2, 0.5))
        self.rim = f.new("rim.trim", 0x305D92, 0.34, 0.5)
        self.emblem = f.new("emblem.visor", 0x6A88C8, 0.24, bevel=0, vary=(0x5874B2, 0.35, 0.5))
        self.brass = f.new("jamb.trim", 0xE2AC3E, 0.34, 0.5, vary=(0xC98238, 1.6, 0.5))
        self.wood = f.wood("reveal", 0x7A4A24, "z")
        self.ring = f.new("ring.trim", 0xD39B2E, 0.26, 0.85)

    def at(self, x, s, z):
        """s is the distance from the seam."""
        return (x, 12 - s if self.side > 0 else s - 12, z)

    def box(self, xs, ss, zs, ink):
        a, b = self.at(xs[0], ss[0], zs[0]), self.at(xs[1], ss[1], zs[1])
        self.k.block([min(p) for p in zip(a, b)], [max(p) for p in zip(a, b)], ink)

    def slab(self, base, top, x, X, ink, side=None):
        """A plate between two outlines, base at x and top at X."""
        k, way = self.k, 1 if X > x else -1
        with k.part():
            for outline, at, inward in ((base, x, way), (top, X, -way)):
                for tri in tessellate_polygon([[Vector((s, z * TALL, 0)) for s, z in outline]]):
                    p = [self.at(at, *outline[i]) for i in tri]
                    m = [sum(c) / 3 for c in zip(*p)]
                    k.face(p, (m[0] + inward, m[1], m[2]), ink)
        turn = 1 if area(base) > 0 else -1
        n = len(base)
        with k.part():
            for i in range(n):
                j = (i + 1) % n
                (a, b), (c, d) = base[i], base[j]
                size = math.hypot(c - a, d - b)
                p = [self.at(x, *base[i]), self.at(x, *base[j]), self.at(X, *top[j]), self.at(X, *top[i])]
                m = self.at((x + X) / 2, (a + c) / 2 - turn * (d - b) / size * .5, (b + d) / 2 + turn * (c - a) / size * .5)
                k.face(p, m, side or ink)

    def jamb(self):
        """A brass strip on both faces, beside a wooden reveal."""
        # A hair past the tile, or the end of the painted wall would lie in front.
        edge = 24.04
        self.box((BACK - .5, FACE + .5), (24 - JAMB + .75, edge), (0, TOP), self.brass)
        self.box((BACK - .2, FACE + .2), (24 - JAMB, 24 - JAMB + .75), (0, TOP), self.wood)

    def inlay(self, outline):
        """The emblem stands a little proud of both faces, in a beveled rim."""
        for x, way in ((FACE, 1), (BACK, -1)):
            self.slab(grown(outline, .34), grown(outline, .1), x - way * .1, x + way * .1, self.rim)
            self.slab(outline, outline, x - way * .05, x + way * .17, self.emblem, self.rim)

    def handle(self, tall):
        """Half of a ring that straddles the seam, on both faces."""
        high, low, up, down = (16.9, 8.2, 15, 10) if tall else (12.8, 8, 11.3, 9.4)
        for x, way in ((FACE, 1), (BACK, -1)):
            out = x + way * 1.25
            path = [(x - way * .1, .95, high), (out - way * .3, .95, high), (out, 1.5, high - .25), (out, 4.6, up),
                    (out, 5, up - .6), (out, 5, down + .6), (out, 4.6, down), (out, 1.5, low + .25), (out - way * .3, .95, low), (x - way * .1, .95, low)]
            self.k.tube([self.at(*p) for p in path], .44, self.ring, 7)
            for z in (high, low):
                self.box((min(x, x + way * .2), max(x, x + way * .2)), (.35, 1.6), (z - .42, z + .42), self.ring)

    def solid(self):
        self.box((BACK, FACE), (STILE, 24 - JAMB), (0, TOP), self.skin)
        # A fine gap stays between the leaves.
        self.box((BACK - .12, FACE + .12), (.09, STILE), (0, TOP), self.stile)

    def done(self):
        self.k.done(512, occlusion=2.0, margin=6)


def scuffs(side, spots):
    """Dark scuffs around some places, as distance from the seam, height and size."""
    def make(n, c, r):
        away = n.new("SeparateXYZ", {0: n.pos})
        total = 0.0
        for s, z, wide, high in spots:
            # Blender's y is minus the map's.
            y = s - 12 if side > 0 else 12 - s
            a = n.math("DIVIDE", n.math("SUBTRACT", away.outputs[1], y), wide)
            b = n.math("DIVIDE", n.math("SUBTRACT", away.outputs[2], z * TALL), high * TALL)
            near = n.math("SUBTRACT", 1.0, n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b))), clamp=True)
            total = n.math("MAXIMUM", total, near)
        patchy = n.math("ADD", total, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.7, 4), 0.5), 0.9))
        t = n.math("MULTIPLY", n.ramp(patchy, 0.22, 0.42), n.ramp(total, 0.0, 0.12))
        return n.mix(n.math("MULTIPLY", t, 0.9), c, rgb(0x2E2C40)), n.math("ADD", r, n.math("MULTIPLY", t, 0.35)), None
    return make


def solid(name, side, outline, tall=None, worn=None):
    """tall says whether the leaf has the long ring of the tall door, a short one or none."""
    def build():
        leaf = Leaf(name, side, worn)
        leaf.solid()
        leaf.jamb()
        leaf.inlay(outline)
        if tall is not None:
            leaf.handle(tall)
        leaf.done()
    return build


def glazed(name, side, hole):
    """A thin leaf cut open along the emblem. The painted wall of this door is a single pane
    at x = 3 once turned into place. It shows through the opening, so the glass stays its own."""
    def build():
        leaf, front, back = Leaf(name, side), 3.35, 2.65
        full = 24 - JAMB
        leaf.box((back, front), (.09, PANE_STILE), (0, TOP), leaf.stile)
        skin = [(PANE_STILE, 0), (full, 0), (full, TOP), (PANE_STILE, TOP), *hole]
        leaf.slab(skin, skin, back, front, leaf.skin, leaf.rim)
        bead = [*grown(hole, .34)[1:-1], *hole[1:-1][::-1]]
        leaf.slab(bead, bead, back - .15, front + .15, leaf.rim)
        leaf.jamb()
        # The pane has a ring painted on it. This one is let into the glass around it.
        ring = [(1.4, 12.9), (3.2, 12.4), (6.1, 11.5), (7.6, 10.4), (7.6, 9), (6.3, 8.2), (3.2, 7.6), (1.4, 7.4)]
        leaf.k.tube([leaf.at(3, *p) for p in ring], .72, leaf.ring, 8)
        leaf.done()
    return build


def closed(line, curved):
    """Join the ends of an emblem along the stile, or at the storey's edge and the stile."""
    line = smooth(line) if curved else list(line)
    for spot, end in ((0, line[0]), (len(line), line[-1])):
        if end[0] > STILE:
            line.insert(spot, (STILE, end[1]))
    return [(s, min(z, TOP)) for s, z in line]


def leaf(build, covers):
    return entry(build, covers, "far face")


STAINS_WIDE = ((16.5, 3.6, 6.5, 4.5), (20, 6.5, 3, 5))
STAINS_SLIM = ((20.5, 14.5, 4.5, 6), (19.5, 5, 5.5, 7), (12, 1.5, 9, 4))
MODELS = {
    "wave-door-wide-low": leaf(solid("wave-door-wide-low", 1, closed(WAVE_WIDE_LOW, True), True), "07L91 07R68"),
    "wave-door-wide-high": leaf(solid("wave-door-wide-high", 1, closed(WAVE_WIDE_HIGH, True)), "07L93 07R70"),
    "wave-door-slim-low": leaf(solid("wave-door-slim-low", -1, closed(WAVE_SLIM_LOW, True), True), "07L95 07R64"),
    "wave-door-slim-high": leaf(solid("wave-door-slim-high", -1, closed(WAVE_SLIM_HIGH, True)), "07L97 07R66"),
    "burst-door-wide": leaf(solid("burst-door-wide", 1, closed(BURST_WIDE, False), False), "08L9 04R43"),
    "burst-door-slim": leaf(solid("burst-door-slim", -1, closed(BURST_SLIM, False), False), "08L10 04R44"),
    "burst-door-wide-scuffed": leaf(solid("burst-door-wide-scuffed", 1, closed(BURST_WIDE, False), False, STAINS_WIDE), "04L59"),
    "burst-door-slim-scuffed": leaf(solid("burst-door-slim-scuffed", -1, closed(BURST_SLIM, False), False, STAINS_SLIM), "04L60"),
    "burst-door-wide-glazed": leaf(glazed("burst-door-wide-glazed", 1, BURST_PANE), "08R9"),
}
