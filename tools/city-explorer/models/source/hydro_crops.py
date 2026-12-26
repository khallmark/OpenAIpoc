"""The planted soil of the Hydro Farm, sprites 18G14 to 18G21: four beds of
seedlings and four of grown plants. A bed fills one Ground tile and stands up to
several hundred times on a map, in any order. So the soil of every bed has the same
flat rim and the same looped texture, and each keeps to about a thousand triangles.

Sixteen plants stand in four rows that run on evenly into the next bed.
`far` holds the heights of the seven plants along the two far edges, from the left
corner of the sprite to the right. They make its outline."""

from garden_parts import *
from vat_parts import TILE, axes

USES = ["garden_parts.py", "item_parts.py", "vat_parts.py"]
SOIL = 2.0  # the top of a floor, in Ground steps
ROWS = (2.6, 8.6, 14.6, 20.6)  # six apart, also across the edge of a tile
STEPS = (0, 3.5, 7.5, 12, 16.5, 20.5, 24)
GOLDEN = pi * (3 - math.sqrt(5))


def crumbs(n, scale):
    """Noise that repeats after a tile both ways, and also changes with the height."""
    x, y, z = axes(n)
    turn = lambda f, v: n.math("MULTIPLY", n.math(f, n.math("MULTIPLY", v, TAU / TILE)), scale)
    deep = n.math("ADD", turn("COSINE", y), n.math("MULTIPLY", z, scale * TAU / TILE))
    at = n.new("CombineXYZ", {0: turn("COSINE", x), 1: turn("SINE", x), 2: deep}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": turn("SINE", y), "Scale": 1.0, "Detail": 3}, noise_dimensions="4D").outputs[0]


def earth(n, c, r):
    """Dark crumbs, pale dust and a few gray grains."""
    broad, mid, fine = crumbs(n, 1.6), crumbs(n, 5.5), crumbs(n, 13)
    c = n.mix(n.ramp(broad, .36, .64), rgb(0x5C4734), rgb(0x85695A))
    c = n.mix(n.math("MULTIPLY", n.ramp(mid, .50, .58), .9), c, rgb(0x22150F))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .53, .61), .9), c, rgb(0xC8AA8E))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .42, .32), .7), c, rgb(0x2A1B13))
    return c, r, (n.math("ADD", mid, n.math("MULTIPLY", fine, .6)), .55)


def blade(dark, light):
    """A leaf from its root, mask 0, to its tip, mask 1."""
    def make(n, c, r):
        c = n.mix(n.ramp(n.attr(), .1, .75), rgb(dark), c)
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(.55, 2), .5, .68), .8), c, rgb(light))
        return c, r, None
    return make


class Bed(Garden):
    """Points are given from the low corner of the tile."""

    def g(self, p, mask=None):
        return super().g((p[0] - 12, p[1] - 12, p[2]), mask)

    def splinter(self, corners, masks, mat):
        """A closed shape of four corners, kept inside the tile and seen from every side."""
        corners = [(max(0, min(24, x)), max(0, min(24, y)), z) for x, y, z in corners]
        mid = [sum(p[k] for p in corners) / 4 - (12 if k < 2 else 0) for k in range(3)]
        q = [point(p[0] - 12, p[1] - 12, p[2]) for p in corners]
        for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)):
            out = (q[b] - q[a]).cross(q[c] - q[a]).dot(q[a] - point(*mid)) > 0
            ids = [self.g(corners[i], masks[i]) for i in ((a, b, c) if out else (a, c, b))]
            self.f(ids, mat, False)

    def leaf_at(self, root, turn, reach, rise, half, mat, droop=.25):
        """A folded leaf. Its sides hang a little below its middle line."""
        c, s = cos(turn), sin(turn)
        at = lambda along, side, up: (root[0] + c * along - s * side, root[1] + s * along + c * side, root[2] + up)
        self.splinter([at(0, 0, 0), at(reach * .55, -half, rise * .8 - droop), at(reach, 0, rise), at(reach * .55, half, rise * .8 - droop)],
                      (0, .6, 1, .6), mat)


def bed(name, seed, far, grown, shades, blooms=0):
    """shades: dark, main and light green, the share of teal leaves, the color of
    young leaves and their share. blooms: how many each plant carries."""
    def build():
        rnd = random.Random(seed * 7919 + 5)
        mix = lambda a, b: lerp(a, b, rnd.random())
        dark, green, light, teal, young, fresh = shades
        look = lambda part: f"{name}.{part}.skin"
        material(look("soil"), 0x6D5551, .95, bevel=0, custom=earth)
        material(look("stone"), 0x8A8078, .8, bevel=0, vary=(0xB59A80, .5, .8))
        material(look("leaf"), green, .75, bevel=0, custom=blade(dark, light))
        material(look("teal"), 0x66CBA9, .75, bevel=0, custom=blade(dark, 0x7CDDBC))
        material(look("young"), young, .7, bevel=0, custom=blade(green, young))
        m = Bed(name)

        # The soil: a flat rim that meets every neighbor, and clods inside it.
        last = len(STEPS) - 1
        lift = [[0 if i in (0, last) or j in (0, last) else mix(-.05, .5) for j in range(last + 1)] for i in range(last + 1)]
        rows = [[m.g((x, y, SOIL + lift[i][j])) for j, y in enumerate(STEPS)] for i, x in enumerate(STEPS)]
        m.grid(rows, look("soil"), smooth=True)
        for a, b in (((0, 0), (24, 0)), ((24, 0), (24, 24)), ((24, 24), (0, 24)), ((0, 24), (0, 0))):
            m.face([(*a, 0), (*b, 0), (*b, SOIL), (*a, SOIL)], (0, 0, 1), look("soil"))
        m.face([(0, 0, 0), (24, 0, 0), (24, 24, 0), (0, 24, 0)], (0, 0, 1), look("soil"))
        for _ in range(11):
            x, y, w = mix(1.5, 22.5), mix(1.5, 22.5), mix(.45, .95)
            turn = rnd.random() * TAU
            foot = [(x + w * cos(turn + k * TAU / 3), y + w * sin(turn + k * TAU / 3), SOIL - .05) for k in range(3)]
            m.splinter([*foot, (x, y, SOIL + w * mix(.6, .9))], (0, 0, 0, 0), look("stone"))

        def paint():
            pick = rnd.random()
            return look("teal" if pick < teal else "young" if pick < teal + fresh else "leaf")

        for i, x in enumerate(ROWS):
            for j, y in enumerate(ROWS):
                # The far edges run from the left corner, y = 24, over x = y = 0.
                top = far[3 - j] if i == 0 else far[3 + i] if j == 0 else mix(min(far), max(far) - .2)
                px, py, turn = x + mix(-.7, .7), y + mix(-.7, .7), rnd.random() * TAU
                high = top - .1 - SOIL
                if not grown:
                    # A rosette: low leaves lie out, the inner ones stand up.
                    for k in range(11):
                        t = k / 10
                        m.leaf_at((px, py, SOIL + .1), turn + k * GOLDEN, lerp(3.9, 1.2, t) * mix(.85, 1.1),
                                  high * lerp(.35, 1, t) * mix(.9, 1), mix(.8, 1.15), paint())
                    continue
                lean = (mix(-.7, .7), mix(-.7, .7))
                stem = lambda t: (px + lean[0] * t, py + lean[1] * t, SOIL + high * t * .85)
                count = 19
                for k in range(count):
                    t = k / (count - 1)
                    root = stem(lerp(.02, .82, t))
                    reach = (lerp(3.0, 3.8, t / .4) if t < .4 else lerp(3.8, 1.1, (t - .4) / .6)) * mix(.85, 1.1)
                    rise = (SOIL + high - root[2]) * lerp(.22, 1, t ** 2) * mix(.85, 1)
                    m.leaf_at(root, turn + k * GOLDEN, reach, rise, mix(.85, 1.25), paint(), .35)
                for k in range(int(blooms + rnd.random())):
                    t, a = mix(.45, 1), rnd.random() * TAU
                    d, w = lerp(3.3, .5, t) * mix(.8, 1.1), mix(.5, .75)
                    bx, by, bz = stem(t)
                    bx, by, bz = bx + d * cos(a), by + d * sin(a), min(bz + high * .15, SOIL + high - w * .6)
                    ring = [(bx + w * cos(a + q * TAU / 3), by + w * sin(a + q * TAU / 3), bz) for q in range(3)]
                    m.splinter([*ring, (bx, by, bz + w * .8)], (1, 1, 1, 1), look("bloom"))
        for _ in range(0 if grown else 26):
            # Creeping leaves between the plants.
            m.leaf_at((mix(.5, 23.5), mix(.5, 23.5), SOIL + .35), rnd.random() * TAU, mix(1.8, 2.8), mix(.3, .9), mix(.6, .9), paint(), .3)
        if blooms:
            material(look("bloom"), 0xE4F070, .6, bevel=0, vary=(0xEBC244, .35, .5))
        # Many small leaves share the picture of a grown bed, so it needs the larger one.
        bake([m.object()], 1024 if grown else 512, occlusion=2.5, margin=4)
    return build


SPROUT = (0x2E5A37, 0x51E47F, 0x60F78D, .36, 0x64F44C, .04)
YELLOW = (0x325F2A, 0x57DB7B, 0xB4EE5D, .22, 0xEDFF57, .34)
GREEN = (0x2E5A2A, 0x4FE378, 0x6FDE5D, .16, 0xCFED5B, .14)
DUSKY = (0x2F5435, 0x5DC276, 0x83CA6F, .30, 0xCAEA6B, .18)
BEDS = {
    "hydro-sprouts-1": ("18G14", 1, (4.3, 4.6, 4.7, 5, 4.6, 4.1, 4.4), False, SPROUT),
    "hydro-sprouts-2": ("18G15", 2, (4.6, 4.2, 4.6, 4.1, 3.6, 3.2, 3.8), False, SPROUT),
    "hydro-sprouts-3": ("18G16", 3, (4.8, 4.8, 4.8, 5, 4.6, 4.4, 4.4), False, SPROUT),
    "hydro-sprouts-4": ("18G17", 4, (5, 4.5, 4.5, 4.6, 4.2, 4.4, 4.4), False, SPROUT),
    "hydro-crop-yellow-1": ("18G18", 5, (7.9, 7.8, 7.8, 8, 7.8, 7.5, 7.9), True, YELLOW, 4.4),
    "hydro-crop-green": ("18G19", 6, (7.3, 7.3, 7.1, 7.4, 6.9, 7.5, 6.9), True, GREEN, 1.3),
    "hydro-crop-yellow-2": ("18G20", 7, (7.4, 8.2, 7.6, 8.5, 7.9, 8, 8.3), True, YELLOW, 4.2),
    "hydro-crop-dusky": ("18G21", 8, (7.3, 7.8, 7.8, 8, 7.8, 7.8, 7.7), True, DUSKY, 1.2),
}
MODELS = {name: prop(bed(name, *plan), [tag], inferred=["far side"]) for name, (tag, *plan) in BEDS.items()}
