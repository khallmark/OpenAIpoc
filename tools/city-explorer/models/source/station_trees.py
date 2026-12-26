"""The trees, columns and bushes of the People Tubes stations: long pointed leaves
that hang over each other, with red tips. A tree and a column fill one storey and
end in a pointed top in the next, so both parts keep the same axis and the lower
one is closed under the skirt of the upper one."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
clamp = lambda v, lo, hi: max(lo, min(hi, v))
GOLDEN = pi * (3 - math.sqrt(5))
STOREY = 19.95
# Dark, middle and light leaves, then red tips.
GREEN = (0x001200, 0x005C00, 0x047200), 0x8A1212
STRAW = (0x2A2E22, 0x4E6A30, 0xA39A6C), 0x941A14
DUSKY = (0x2A1C10, 0x264E30, 0x347C38), 0x7A1A12


def hanging(shades, tip, share):
    """Leaves with a pale rib tone each, dark at the root. Some end in red."""
    dark, mid, light = map(rgb, shades)

    def make(n, c, r):
        cell = n.new("TexVoronoi", {"Vector": n.scaled((1, 1, 0.55)), "Scale": 0.55}, feature="F1")
        tone = n.new("SeparateColor", {"Color": cell.outputs["Color"]}).outputs
        c = n.mix(n.ramp(tone[0], 0.05, 0.6), dark, mid)
        c = n.mix(n.ramp(tone[1], 0.45, 0.95), c, light)
        streak = n.noise(1.0, 3, n.scaled((3.2, 3.2, 0.5)))
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.45, 0.75), 0.4), c, n.mix(1.0, c, (0.45, 0.5, 0.45), "MULTIPLY"))
        root = n.math("SUBTRACT", 1.0, n.ramp(n.attr(), 0.05, 0.7))
        c = n.mix(n.math("MULTIPLY", root, 0.75), c, n.mix(1.0, c, (0.22, 0.25, 0.22), "MULTIPLY"))
        red = n.math("MULTIPLY", n.ramp(tone[2], 1 - share, 1 - share + 0.02), n.ramp(n.attr(), 0.7, 0.85))
        return n.mix(red, c, rgb(tip)), r, (streak, 0.08)
    return make


def plant(name, line, at, paint, seed, leaves, long, *, reach=99, lean=(0, 0), boughs=(), trunk=False, droop=1, share=0.12):
    """line lists (height, radius) from the ground up, in Ground cells. at is the place
    of the stem in the tile, which the leaves must not leave. reach holds them within a
    circle instead, for a plant that is turned. lean moves the top. boughs are single
    long leaves as (angle, height, reach). droop is how far the leaves hang."""
    def build():
        shades, tip = paint
        rnd = random.Random(seed)
        mix = lambda a, b: lerp(a, b, rnd.random())
        core, leaf, wood = f"{name}.core.skin", f"{name}.leaf.skin", f"{name}.trunk.grip"
        material(core, shades[0], 0.95, bevel=0, custom=hanging((shades[0], shades[0], shades[1]), tip, 0.0))
        material(leaf, shades[1], 0.85, bevel=0, custom=hanging(shades, tip, share))
        m = Garden(name)
        low, high = line[0][0], line[-1][0]
        axis = lambda z: tuple(v * (max(0, z - low) / (high - low)) for v in lean)

        def wide(z):
            i = max(1, next((i for i, (v, _) in enumerate(line) if v >= z), len(line) - 1))
            (y, q), (v, w) = line[i - 1], line[i]
            return lerp(q, w, clamp((z - y) / (v - y), 0, 1))

        def hold(p):
            x, y, z = p
            far = math.hypot(x, y)
            if far > reach:
                x, y = x * reach / far, y * reach / far
            return (clamp(x, .06 - at[0], 23.94 - at[0]), clamp(y, .06 - at[1], 23.94 - at[1]), clamp(z, max(.02, low - .6), min(STOREY, high + .5)))

        # The dark inside, a little smaller than the plant.
        sides, fill = 10, .8
        m.mask, rings = 1.0, []
        for i, (z, w) in enumerate(line):
            x, y = axis(z)
            rings.append([hold((x + cos(a) * d, y + sin(a) * d, z)) for a, d in
                          [((j + i * .5) * TAU / sides, max(.12, w * fill * mix(.9, 1))) for j in range(sides)]])
        m.loft(rings, core, True)

        def hang(a, z, w, size, half, droop, lift):
            """One leaf from the inside of the plant, out over the edge and down."""
            c, e, (x, y) = cos(a), sin(a), axis(z)
            spot = lambda out, side, up: hold((x + c * out - e * side, y + e * out + c * side, z + up / T))
            root, end = w * fill * .8, w + lift
            m.leaf(spot(root, 0, size * .3), spot(lerp(root, end, .62), -half, -size * droop * .3),
                   spot(end, mix(-.3, .3) * half, -size * droop), spot(lerp(root, end, .62), half, -size * droop * .3),
                   (x, y, max(0, z - 3)), leaf)

        # Equal areas get equal numbers of leaves.
        bands = [(q + w) * math.hypot((z - y) * T, w - q) for (y, q), (z, w) in zip(line, line[1:])]
        whole = sum(bands)
        for k in range(leaves):
            s, i = (k + .5) / leaves * whole, 0
            while s > bands[i]:
                s -= bands[i]
                i += 1
            z = lerp(line[i][0], line[i + 1][0], s / bands[i])
            size = long * mix(.8, 1.25)
            # Every fifth leaf stands out, which breaks up the outline.
            hang(k * GOLDEN + mix(-.3, .3), z + size * .25 / T, wide(z), size, long * mix(.17, .25), mix(.6, .95) * droop,
                 mix(1, 2.4) if k % 5 == 0 else mix(-.6, .5))
        for a, z, out in boughs:
            for side in (-.13, .1):
                hang(a + side, z + side * 3, out - 1.2, long * 1.2, long * .24, .45, 1.2 + side * 4)
        if line[-1][1] > 2:
            # A rosette lies over the flat top.
            (x, y), r = axis(high), line[-1][1]
            for count, near, far, up in ((11, .45, 1.06, .1), (7, -.05, .7, .45)):
                for j in range(count):
                    a, half = (j + near) * TAU / count + mix(-.15, .15), r * mix(.13, .18)
                    c, e = cos(a), sin(a)
                    spot = lambda out, side, rise: hold((x + c * out * r - e * side, y + e * out * r + c * side, high + rise))
                    m.leaf(spot(near, 0, up), spot(lerp(near, far, .55), -half, up), spot(far, 0, -.35), spot(lerp(near, far, .55), half, up),
                           (x, y, high - 9), leaf)
        if trunk:
            material(wood, 0x7A5A51, 0.9, bevel=0, vary=(0x827F56, 1.2, 0.6))
            m.mask = 0.0
            m.rod([(0, 0, .02), (0, 0, low + 2.5)], [1, .8], wood, 7)
        finish(m, 512, 3.0)
    return build


# Where each stem stands in its tile.
WIDE, SLIM, THIN = (13.75, 10.25), (10.25, 13.75), (10.75, 13.25)
LEFT, RIGHT = pi * .75, -pi * .25  # as the sprites show it


def entry(name, covers, *args, **more):
    return name, prop(plant(name, *args, **more), covers.split(), inferred=["far side"])


MODELS = dict((
    entry("station-tree-wide", "35F155",
          [(3.4, 1.6), (5.2, 4), (7.3, 6.2), (9.2, 8), (12.5, 9.2), (16.5, 9.2), (STOREY, 9)], WIDE, GREEN, 3, 220, 6.4,
          boughs=[(LEFT, 18.6, 12.6), (LEFT - .5, 16.4, 10.8), (RIGHT, 18.6, 12.8), (RIGHT + .4, 13, 11.8)], trunk=True),
    entry("station-tree-wide-top", "35F156",
          [(.02, 9.5), (1.8, 9.3), (3.6, 7.9), (7.3, 6), (10.4, 4.4), (13, .5)], WIDE, GREEN, 4, 150, 6.2,
          lean=(-1.7, 1.7), boughs=[(RIGHT, 2.4, 12.8), (RIGHT + .7, 9, 7.2)]),
    entry("station-tree-slim", "35F157",
          [(3.2, 1.6), (4.8, 3.6), (7, 5.6), (10, 7.8), (13.5, 9.2), (17, 9.6), (STOREY, 8.6)], SLIM, GREEN, 5, 210, 6.4,
          boughs=[(RIGHT, 15, 11), (LEFT, 16.6, 11)], trunk=True),
    entry("station-tree-slim-top", "35F158",
          [(.02, 9.3), (2, 9.1), (5, 7.7), (8, 6), (11.2, 3.8), (14, .5)], SLIM, GREEN, 6, 150, 6.2,
          lean=(.9, -.9), boughs=[(LEFT, 3.6, 11.4)]),
    entry("station-column", "35F159",
          [(.02, 3.7), (2, 4.6), (6, 5), (12, 5), (17, 5), (STOREY, 4.4)], THIN, STRAW, 7, 170, 4.2, share=.24),
    entry("station-column-top", "35F160",
          [(.02, 4.6), (2.4, 4.1), (5.5, 3.2), (8, 2.2), (10.3, .4)], THIN, STRAW, 8, 80, 3.8, share=.24),
    # Its two sprites are one bush, turned.
    entry("station-bush", "35F161 35F162",
          [(1.4, 2), (2.6, 4.6), (4.8, 7.2), (8, 8.4), (11, 8), (13, 6.3), (14.2, 3.6)], (12, 12), DUSKY, 9, 200, 4.2, reach=9.7, droop=.45, share=.24),
))
