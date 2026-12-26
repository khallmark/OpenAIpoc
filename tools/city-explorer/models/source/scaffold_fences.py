"""Fences of tall posts joined by thin rails, a storey high, and the square frames made
of the same parts.

Sprites 05F2 to 05F7, 10F4 to 10F22 and 28F40 to 28F49. The maps stand them side by side
in long runs, so a tile has few faces, and none inside a post.

A fence runs along x at the back of its tile, with a post in each corner. Posts lie
within their tile and are flat where they touch its edge. There the post of the next
tile meets them, so a run closes at joints and corners. A post fills its whole storey,
and the next storey's stands right on it. The maps have one sprite that starts on the
floor and one that starts two steps lower. Both use the same model, whose foot is hidden
in the floor."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# From the bottom of the storey, two steps under the top of the floor, to the next one.
FOOT, HEAD = -2, 17.99


def trim(poly, axis, limit):
    """The part of an outline that lies above a limit."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = p[axis] - limit, q[axis] - limit
        if a >= 0:
            out.append(p)
        if a * b < 0:
            out.append(tuple(u + (v - u) * a / (a - b) for u, v in zip(p, q)))
    return out


def log(middle, radius, sides):
    """A round post in the corner at 0, 0, cut flat at both edges of the tile."""
    ring = [(middle + radius * cos(a), middle + radius * sin(a)) for a in ((i + .5) * TAU / sides for i in range(sides))]
    return trim(trim(ring, 0, 0), 1, 0)


def beam(width, corner):
    """A square post in the corner at 0, 0."""
    return rect((0, 0), (width, width), corner)


class Fence:
    """outline: a post in the corner at 0, 0. axis: how far its middle is from the edge.
    rails: their heights over the floor."""

    def __init__(self, outline, axis, inks, rails=(), radius=0, sides=6, rung=0, collar=0):
        self.outline, self.axis, self.inks = outline, axis, inks
        self.rails, self.radius, self.sides, self.rung, self.collar = rails, radius, sides, rung, collar

    def post(self, k, x, y):
        side, top = self.inks[:2]
        ring = [(x * (E - a), y * (E - b)) for a, b in self.outline]
        k.loft([[(*p, z) for p in ring] for z in (FOOT, HEAD)], lambda _, face: top if face < 0 else side)

    def side(self, k):
        """The rails of the back edge, from the middle of one post to the other."""
        steel, y = self.inks[2] if self.rails else None, self.axis - E
        for z in self.rails:
            k.tube([(-E + self.axis, y, z), (E - self.axis, y, z)], self.radius, steel, self.sides, caps=False)
            if self.collar:
                # A sleeve holds the rail where it leaves the post.
                for s in (-1, 1):
                    out = s * (E - 2 * self.axis)
                    k.tube([(out + s * .6, y, z), (out - s * .75, y, z)], self.radius + self.collar, steel, 8)
        if self.rung:
            k.tube([(0, y, self.rails[0]), (0, y, self.rails[-1])], self.rung, steel, self.sides, caps=False)


def fence(name, kind, square=False):
    def build():
        k, f = Plan("fence"), Finish(name, bevel=0)
        part = kind(f)
        for x in (-1, 1):
            for y in (-1, 1) if square else (-1,):
                part.post(k, x, y)
        for turn in (0, 90, 180, 270) if square else (0,):
            with k.at((0, 0, 0), turn):
                part.side(k)
        k.done(512, occlusion=2.0, margin=4)
    return build


# -------------------------------------------------------------- materials


def aged(streak, patch, amounts):
    """Streaks along a post, and patches. Nothing tells one storey from the next."""
    def make(n, c, r):
        along = n.noise(1.0, 4, n.scaled((1.7, 1.7, .11)), .6, .3)
        c = n.mix(n.math("MULTIPLY", n.ramp(along, .4, .66), amounts[0]), c, rgb(streak))
        spots = n.noise(1.0, 3, n.scaled((.5, .5, .22)), .65)
        c = n.mix(n.math("MULTIPLY", n.ramp(spots, .5, .58), amounts[1]), c, rgb(patch))
        return c, n.math("ADD", r, n.math("MULTIPLY", along, .15)), (along, .05)
    return make


def logs(f):
    """Round logs with a steel bar between them, in the Rescue Station."""
    bark = f.paint("log", 0xC18451, .62, custom=aged(0x936032, 0xAF7459, (.65, .45)))
    cut = f.paint("log-end", 0x95714B, .7, vary=(0x72593B, .9, .5))
    steel = f.steel("bar", 0xB6BAB4, .4, .15, vary=(0x9298A2, .5, .5))
    return Fence(log(2.15, 2.6, 14), 2.15, (bark, cut, steel), (8.8,), .75, collar=.4)


def columns(rails):
    """Pale round columns with a gilt head, in the Astrodome. Some have two thin rails."""
    def make(f):
        stone = f.paint("column", 0xD7A76B, .4, custom=aged(0xC49440, 0xD6AD79, (.55, .5)))
        gilt = f.paint("column-head", 0xC49947, .35, vary=(0xB1827B, .8, .45))
        brass = f.paint("rail", 0xF0C48C, .4, vary=(0xD09A5C, .6, .5))
        return Fence(log(2.15, 2.6, 14), 2.15, (stone, gilt, brass), rails, .5)
    return make


def timbers(rails):
    """Square timbers with moss on them and a steel ladder of two rails and a rung, in the
    slums. The sprites have the ladder lower along y, and in the frames."""
    def make(f):
        wood = f.paint("timber", 0xA07441, .7, custom=aged(0x78522E, 0xA29E5F, (.6, .85)))
        cut = f.paint("timber-end", 0x987241, .75, vary=(0x664C2E, .9, .5))
        steel = f.steel("rail", 0xC6CECC, .45, .1, vary=(0x8C8C88, .5, .6))
        return Fence(beam(2.5, .25), 1.25, (wood, cut, steel), rails, .52, rung=.6)
    return make


MODELS = {name: entry(fence(name, *rest), tags, "far side") for name, tags, *rest in (
    ("log-fence", "05F4-7", logs),
    ("log-frame", "05F2 05F3", logs, True),
    ("column-pair", "10F4-7 10F8 10F9 10F11 10F12", columns(())),
    ("column-fence", "10F16-18 10F20-22", columns((3.3, 13.4))),
    ("timber-fence", "28F43 28F44 28F47 28F48", timbers((4.3, 14.3))),
    ("timber-fence-low", "28F42 28F45 28F46 28F49", timbers((2.1, 12.4))),
    ("slum-timber-frame", "28F40 28F41", timbers((2.1, 12.4)), True),
)}
