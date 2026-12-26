"""Square planter boxes with six house plants, in the colors of the offices and
the warehouse.

Sprites 06F176 to 06F182 and 30F112 to 30F119. A box stands on the middle of its
file; ground/props/plants.js moves, turns and scales it to where its sprite stands.
That turn was chosen for the plant, so each box is drawn turned back by it and then
to the angle its own sprite shows. Seven models stand square to the tile. The leafy,
flower and slim ones stand turned and show one broad side; models/validate.test.mjs
holds the angles. A leaf is a thin closed wedge, so it shows from above and below."""

from garden_parts import weathered
from tabletop_parts import *

USES = ["tabletop_parts.py", "garden_parts.py", "item_parts.py"]
GOLDEN = pi * (3 - math.sqrt(5))


def dice(seed):
    """The scatter of ground/props/plants.js, so every plant keeps the habit it had."""
    state = [seed]

    def roll():
        state[0] = (state[0] * 1103515245 + 12345) % 2147483648
        return state[0] / 2147483648
    return roll


def blade(dark, light):
    """A leaf darkens towards its stalk and has a few lighter streaks."""
    def make(n, c, r):
        root = n.math("SUBTRACT", 1.0, n.ramp(n.attr(), 0.0, 0.75))
        c = n.mix(n.math("MULTIPLY", root, 0.55), c, rgb(dark))
        streak = n.ramp(n.noise(2.6, 3), 0.45, 0.72)
        return n.mix(n.math("MULTIPLY", streak, 0.4), c, rgb(light)), n.math("ADD", r, n.math("MULTIPLY", streak, -0.12)), None
    return make


def crumbly(dark):
    """Loose earth: clods of two tones."""
    def make(n, c, r):
        clod = n.cells(2.4)
        c = n.mix(n.ramp(clod, 0.1, 0.6), rgb(dark), c)
        return c, r, (clod, 0.08)
    return make


def middle(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


def tint(color, by):
    return tuple(max(0, min(255, round((color >> s & 255) * by))) for s in (16, 8, 0))


def shade(color, by):
    r, g, b = tint(color, by)
    return r << 16 | g << 8 | b


class Look(Finish):
    """The materials of one planter: a box in four tones and a plant."""

    def __init__(self, model, box, plant):
        super().__init__(model)
        for part, color in box.items():
            if part == "soil":
                self.soil = self.new("soil.skin", color, 0.95, bevel=0.05, custom=crumbly(shade(color, 0.55)))
            else:
                setattr(self, part, self.new(f"{part}.skin", color, 0.82, custom=weathered(shade(color, 1.22), shade(color, 0.98), 0.5)))
        self.pebble = self.new("pebble.skin", box["rim"], 0.7, bevel=0.05)
        for part, color in plant.items():
            if part in ("stem", "cane"):
                setattr(self, part, self.new(f"{part}.grip", color, 0.75, bevel=0, vary=(shade(color, 1.5), 2.0, 0.5)))
            elif part == "heart":
                self.heart = self.new("heart.skin", color, 0.6, bevel=0)
            else:
                # A little lighter, because the shade baked between the leaves darkens them again.
                setattr(self, part, self.new(f"{part}.skin", shade(color, 1.12), 0.62, bevel=0, custom=blade(shade(color, 0.5), shade(color, 1.45))))


# ------------------------------------------------------------------ leaves


def facet(k, corners, inside, ink):
    """One flat face of [(point, mask)] turned away from a point inside."""
    ps = [k.real(p) for p, _ in corners]
    mid = sum(ps, Vector()) / len(ps)
    normal = sum(((a - mid).cross(b - mid) for a, b in zip(ps, ps[1:] + ps[:1])), Vector())
    ids = [k.mesh.v(p, mask=m) for p, (_, m) in zip(ps, corners)]
    k.mesh.f(ids if normal.dot(mid - k.real(inside)) >= 0 else ids[::-1], ink, False)


def leaf(k, at, turn, rise, l, w, ink, sag=.25):
    """A leaf growing from a point. Rise and lengths are real, not in the taller
    vertical unit. A narrow one is four faces folded two ways; a broad one is
    dished around its midrib."""
    x, y, z = at
    c, s, a, b = cos(turn), sin(turn), cos(rise), sin(rise)
    p = lambda d, side, up: (x + c * (d * a - up * b) - s * side, y + s * (d * a - up * b) + c * side, z + (d * b + up * a) / TALL)
    root, tip = (at, 0), (p(l, 0, -l * sag), 1)
    if w < 1.6:
        left, right = (p(l * .45, -w, w * .4), .5), (p(l * .45, w, w * .4), .5)
        four = [root, left, tip, right]
        inside = middle([q for q, _ in four])
        for face in ((root, left, tip), (root, tip, right), (left, right, root), (left, tip, right)):
            facet(k, face, inside, ink)
        return
    rim = [root, (p(l * .3, -w * .85, w * .3), .3), (p(l * .65, -w * .8, w * .15), .65), tip,
           (p(l * .65, w * .8, w * .15), .65), (p(l * .3, w * .85, w * .3), .3)]
    over, under = p(l * .55, 0, -w * .1), p(l * .55, 0, -w * .1 - .3)
    inside = middle([over, under])
    for q, r in zip(rim, rim[1:] + rim[:1]):
        facet(k, [(over, .55), q, r], inside, ink)
        facet(k, [(under, .55), q, r], inside, ink)


GREENS = ["leaf", "leaf", "young", "shade"]


def ficus(k, f, rnd):
    """A bushy ficus on a clean trunk."""
    mix = lambda a, b, t: a + (b - a) * t
    k.tube([(0, 0, 5.6), (.3, .2, 7.6), (-.2, .1, 9.6), (0, 0, 14)], [.5, .42, .36, .15], f.stem, 5)
    for i in range(100):
        t = (i + .5) / 100
        z, r = mix(8.2, 16.6, t), 4.7 * sin(pi * min(1, .2 + t * .78)) * mix(.35, 1, rnd())
        a = i * GOLDEN
        leaf(k, (cos(a) * r, sin(a) * r, z), a + rnd() - .5, mix(-.7, .5, t) + rnd() * .4, mix(2.2, 3, rnd()), mix(.65, .95, rnd()), getattr(f, GREENS[i % 4]))
    for i in range(7):
        leaf(k, (0, 0, 6.6), i * GOLDEN, .5, 2.6, .8, getattr(f, GREENS[i % 4]))


def leafy(k, f, rnd):
    """A tall climber, dense from the soil to the tip."""
    mix = lambda a, b, t: a + (b - a) * t
    k.tube([(0, 0, 5.6), (.5, -.3, 9), (-.3, .3, 12.5), (.1, 0, 17.2)], [.6, .5, .4, .12], f.stem, 5)
    for i in range(84):
        t, a = (i + .5) / 84, i * GOLDEN
        r = mix(3, .4, t) * mix(.3, 1, rnd())
        leaf(k, (cos(a) * r, sin(a) * r, mix(7, 17, t)), a, mix(-.3, .2, rnd()), mix(3.8, 2.4, t) * mix(.8, 1.1, rnd()), mix(1.3, .85, t),
             f.pale if i % 7 == 3 else getattr(f, GREENS[i % 4]), .35)
    for a in (2.2, 3.1, 5.4):
        leaf(k, (cos(a), sin(a), 9), a, .3, 5, 1.8, f.pale, .4)


def sparse(k, f, rnd):
    """One thin cane with a few long leaves on their own stalks."""
    mix = lambda a, b, t: a + (b - a) * t
    k.tube([(0, 0, 5.6), (.4, .2, 9), (-.2, -.1, 13), (.1, 0, 17.4)], [.36, .32, .24, .1], f.stem, 5)
    for i in range(26):
        t = (i + .5) / 26
        a = i * GOLDEN + rnd() * .5
        z, r = mix(7, 16.6, t), mix(2.4, .7, t) * mix(.6, 1.1, rnd())
        end = (cos(a) * r, sin(a) * r, z + r * .35)
        k.tube([(0, 0, z - .3), end], .1, f.stem, 3)
        leaf(k, end, a, mix(-.7, .1, rnd()), mix(3.8, 2.3, t), mix(1.25, .7, t), f.pale if i % 5 == 1 else getattr(f, GREENS[i % 4]), .3)
    for a in (.8, 2.6, 4.4):
        leaf(k, (cos(a) * .3, sin(a) * .3, 7), a, .5, 4, 1.6, f.leaf, .5)


def slim(k, f, rnd):
    """Fine drooping leaves close to a supporting cane."""
    mix = lambda a, b, t: a + (b - a) * t
    k.tube([(0, 0, 5.6), (.1, 0, 17.8)], .2, f.cane, 5)
    k.tube([(.7, .4, 5.6), (-.4, .5, 8.5), (.4, -.4, 11.5), (-.2, .2, 15.5)], [.28, .24, .18, .08], f.stem, 4)
    for i in range(86):
        t, a = (i + .5) / 86, i * GOLDEN
        r = mix(2.9, .2, t) * mix(.15, 1, rnd())
        leaf(k, (cos(a) * r, sin(a) * r, mix(6.8, 16.8, t)), a, mix(-1.1, -.1, rnd()), mix(1.7, 2.5, rnd()), mix(.4, .6, rnd()),
             f.pale if i % 9 == 4 else getattr(f, GREENS[i % 4]), .2)


def twigs(k, f, rnd):
    """A dying plant: a stake, bare forked twigs and a few curled leaves."""
    mix = lambda a, b, t: a + (b - a) * t
    k.tube([(0, 0, 5.6), (0, 0, 12), (.1, 0, 17.8)], [.34, .3, .22], f.cane, 5)
    k.tube([(1.4, .9, 5.6), (.6, .5, 9), (.4, .1, 13), (-.3, .3, 16.6)], [.3, .26, .18, .08], f.stem, 4)
    for i in range(20):
        t = (i + .5) / 20
        a = i * GOLDEN + rnd() * .6
        z, r = mix(6.6, 15.6, t), mix(4, 1.6, t) * mix(.7, 1.1, rnd())
        p = lambda q: (cos(a + q * .25) * r * q, sin(a + q * .25) * r * q, z + r * (q * .62 - q * q * .25))
        k.tube([p(0), p(.55), p(1)], [.14, .1, .05], f.stem if i % 3 else f.cane, 3)
        leaf(k, p(1), a + .4, -1, 1.9, .5, getattr(f, GREENS[i % 4]), .5)
        if i % 2:
            leaf(k, p(.55), a - .7, -.8, 1.7, .45, f.pale if i % 4 == 1 else f.shade, .5)


def flower(k, f, rnd):
    """Big pale leaves above one white flower."""
    mix = lambda a, b, t: a + (b - a) * t
    k.tube([(0, 0, 5.6), (-.4, .3, 9), (.4, -.2, 13), (.1, 0, 17.6)], [.45, .4, .3, .12], f.stem, 5)
    for i in range(13):
        t = (i + .5) / 13
        a, z, r = i * GOLDEN + .6, mix(9.6, 16.2, t), mix(1.7, .6, t)
        end = (cos(a) * r, sin(a) * r, z + .5)
        k.tube([(0, 0, z - .4), end], .13, f.stem, 3)
        leaf(k, end, a, mix(-.1, .35, rnd()), mix(5.4, 3.1, t), mix(2.3, 1.25, t), f.leaf if i % 3 == 1 else f.pale, .45)
    for i in range(22):
        t, a = (i + .5) / 22, i * GOLDEN
        leaf(k, (cos(a) * .7, sin(a) * .7, mix(7.4, 16.4, t)), a, mix(-.5, .3, rnd()), mix(3.4, 2.2, t), .8, getattr(f, GREENS[i % 4]), .3)
    bloom = (2.1, 2.3, 7.7)
    k.tube([(.4, .4, 5.7), (1.5, 1.5, 6.9), bloom], .16, f.leaf, 4)
    for i in range(7):
        leaf(k, bloom, i * TAU / 7, .55, 2.7, 1.15, f.petal, .15)
    k.lathe([(0, .02), (.36, .12), (.45, .35), (.3, .62), (0, .75)], f.heart, at=bloom, sides=6)


# --------------------------------------------------------------------- box


def box(k, f, rnd, wide):
    """Paneled sides between four posts with turned finials, and pebbles on the soil.
    `wide` is half the width over the posts; the sprites differ in it."""
    g = wide / 5.35
    s, post = 4.6 * g, .75 * g
    k.block((-s, -s, .8), (s, s, 5.6), f.panel)
    k.block((-4.2 * g, -4.2 * g, 5.4), (4.2 * g, 4.2 * g, 5.68), f.soil)
    for x in (-s, s):
        for y in (-s, s):
            # The posts reach the floor and lift the box off it.
            k.block((x - post, y - post, 0), (x + post, y + post, 6), f.post)
            k.lathe([(post, 6), (post * 1.23, 6.12), (post * .75, 6.28), (post * .93, 6.5), (post * .75, 6.75), (0, 6.9)], f.post, at=(x, y), sides=6)
    for yaw in (0, 90, 180, 270):
        with k.at((0, 0), yaw):
            k.block((-3.9 * g, 4.0 * g, 5.15), (3.9 * g, 5.25 * g, 6.1), f.rim)
            k.block((-3.9 * g, 4.4 * g, .7), (3.9 * g, 5.15 * g, 1.3), f.rim)
            k.block((-3.2 * g, 4.5 * g, 1.9), (3.2 * g, 4.9 * g, 4.55), f.panel, taper=.12)
    k.lathe([(4.25 * g, 5.66), (3.1 * g, 5.86), (1.6 * g, 6), (0, 6.06)], f.soil, sides=10)
    for i in range(6):
        a, r, size = i * 2.4 + .5, (1.7 + rnd() * 1.8) * g, .3 + rnd() * .22
        k.lathe([(size, 5.7), (size * .9, 5.9), (size * .4, 6.04), (0, 6.08)], f.pebble, at=(r * cos(a), r * sin(a)), sides=5)


TERRACOTTA = dict(panel=0x967159, post=0xA67961, rim=0x61513C, soil=0x453420)
MUSTARD = dict(panel=0x8E7928, post=0x967149, rim=0x696130, soil=0x453420)
GREEN = dict(panel=0x418A71, post=0x349251, rim=0x007969, soil=0x453420)
TEAL = dict(panel=0x38AA9A, post=0x2C828E, rim=0x418A71, soil=0x512830)
OLIVE = dict(panel=0x8A9245, post=0x86863C, rim=0x8A654D, soil=0x512830)
DUSKY = dict(leaf=0x0C3C28, young=0x20614D, shade=0x495141, pale=0x55695D, stem=0x201818, cane=0x8A654D)
FRESH = dict(leaf=0x206D08, young=0x20614D, shade=0x143010, pale=0x55695D, stem=0x201818, cane=0x8A654D)
GREY, SILVER, STEEL, BLOOM = 0x8A968E, 0x9EA69E, 0x717171, dict(petal=0xEFEFEF, heart=0xC37528)


def planter(name, plant, tub, leaves, turn, stand, wide, sprites):
    def build():
        k, f = Plan("planter"), Look(name, tub, leaves)
        with k.at((0, 0), stand - turn):
            box(k, f, dice(41), wide)
        plant(k, f, dice(len(plant.__name__) * 991 + ord(plant.__name__[0])))
        k.done(512, occlusion=2.2, margin=4)
    return entry(build, sprites, "far side")


# name: plant, box, leaves, the turn of its sprites in plants.js, the angle its box has on the
# tile, half the box's width before the scale plants.js gives it, sprites. Angle and width fit
# the foot of the box in the sprite: its two outer edges and the line between them.
MODELS = {name: planter(name, *row) for name, row in {
    "planter-ficus": (ficus, TERRACOTTA, DUSKY, 30, 0, 4.55, "06F176"),
    "planter-ficus-fresh": (ficus, TERRACOTTA, FRESH, 30, 0, 4.55, "30F112"),
    "planter-leafy": (leafy, TERRACOTTA, DUSKY, 60, 54, 5.55, "06F177"),
    "planter-leafy-fresh": (leafy, TERRACOTTA, FRESH, 60, 54, 5.55, "30F113"),
    "planter-sparse": (sparse, TERRACOTTA, {**DUSKY, "leaf": 0x55695D, "pale": GREY}, 0, 0, 5.4, "06F178"),
    "planter-sparse-green": (sparse, GREEN, {**DUSKY, "leaf": 0x55695D, "pale": SILVER}, 0, 0, 5.1, "06F181 30F118"),
    "planter-sparse-teal": (sparse, TEAL, {**FRESH, "pale": SILVER}, 0, 0, 5.7, "30F115"),
    "planter-slim": (slim, {**TERRACOTTA, "rim": 0x696130}, {**DUSKY, "leaf": 0x596130, "young": 0x206D08, "cane": 0x967159}, 75, 62, 5.65, "06F179"),
    "planter-slim-olive": (slim, OLIVE, {**FRESH, "pale": SILVER}, 0, 72, 5.4, "30F116"),
    "planter-twigs": (twigs, MUSTARD, {**DUSKY, "leaf": 0x495141, "young": 0x0C3C28, "shade": 0x1C2828, "pale": STEEL}, 0, 0, 5.45, "06F180"),
    "planter-twigs-fresh": (twigs, MUSTARD, {**FRESH, "pale": STEEL}, 0, 0, 5.45, "30F117"),
    "planter-flower": (flower, GREEN, {**DUSKY, "pale": SILVER, **BLOOM}, 60, 54, 5.55, "06F182"),
    "planter-flower-fresh": (flower, GREEN, {**FRESH, "pale": SILVER, **BLOOM}, 60, 54, 5.55, "30F119"),
}.items()}
