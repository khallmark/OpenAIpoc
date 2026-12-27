"""The clipped trees, climbers and shrubs in the halls of the People Tubes, sprites
35F163 to 35F171.

Sprays hang from a leafy core, each over those below, so the outline is ragged like
that of the sprites. The outlines are measured from the sprites, whose widths at every
height give the radius. Trees and climbers are stacked, so they run from storey to
storey. The sprites use the palette of the People Tubes, not that of the other maps."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
RED = 0x5A100C
REACH = 10.9  # the mound stands 11 from two edges of its tile


def paint(leaves, dead, cap):
    """Leaves with a few dead ones, and new growth of another color on top."""
    grown = leafy(leaves, (RED, dead), 0.9)
    if not cap:
        return grown
    color, low, high = cap

    def make(n, c, r):
        c, r, bump = grown(n, c, r)
        up = n.ramp(split(n)[2], low * T, high * T)
        return n.mix(n.math("MULTIPLY", up, 0.65), c, rgb(color)), r, bump
    return make


def plant(name, seed, line, spray, leaves, dead, cap=None):
    """line holds the radius at each height, from the floor up. A spray is so long, in
    true units."""
    def build():
        rnd = random.Random(seed)
        mix = lambda a, b: lerp(a, b, rnd.random())
        core, leaf = f"{name}.core.skin", f"{name}.leaf.skin"
        material(core, leaves[0], 0.95, bevel=0, custom=paint((leaves[0], leaves[0], leaves[1]), dead, cap))
        material(leaf, leaves[1], 0.9, bevel=0, custom=paint(leaves, dead, cap))
        m, h = Garden(name), line[-1][0]

        def wide(z):
            for (y, q), (v, w) in zip(line, line[1:]):
                if z <= v:
                    return lerp(q, w, max(0, (z - y) / (v - y)))
            return line[-1][1]

        # The core closes the plant wherever two sprays part.
        sides, m.mask = 10, .6
        rings = [[(r * .84 * cos(a) * k, r * .84 * sin(a) * k, z * .98) for a, k in
                  [((j + i * .5) * TAU / sides, mix(.92, 1)) for j in range(sides)]] for i, (z, r) in enumerate(line)]
        m.loft(rings, core, smooth=True)

        def hold(p):
            far = max(1e-6, math.hypot(p.x, p.y))
            pull = min(1, REACH / far)
            return p.x * pull, p.y * pull, max(0, min(h, p.z / T))

        # Equal areas get equal numbers of sprays, each a golden turn from the last.
        bands = [(q + w) * pi * math.hypot((v - y) * T, w - q) for (y, q), (v, w) in zip(line, line[1:])]
        whole = sum(bands)
        count = round(whole / spray ** 2 * 1.9)
        for i in range(count):
            s, band = (i + .5) / count * whole, 0
            while s > bands[band]:
                s -= bands[band]
                band += 1
            z = lerp(line[band][0], line[band + 1][0], s / bands[band])
            # The lowest sprays start high enough to hang.
            z = min(h * .955, max(z + mix(-.6, .6), spray * .45 / T))
            a, long = i * pi * (3 - math.sqrt(5)) + mix(-.25, .25), spray * mix(.75, 1.3)
            out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
            root = out * wide(z) * .74 + Vector((0, 0, z * T))
            # It leaves the core sideways and hangs down past the outline.
            fall, sway = long * mix(.4, .85), mix(-.3, .3)
            edge = wide(max(0, z - fall / T)) * mix(.96, 1.24)
            for k in (-1, 0, 1):
                tip = out * (edge - abs(k) * long * .16) + side * (k * .5 + sway) * long
                tip.z = z * T - fall * mix(.7, 1.15)
                along = tip - root
                across = (side - out * k * .4).normalized() * long * mix(.15, .23)
                knee = root + along * .5 + (out + Vector((0, 0, .8))) * long * .12
                m.leaf(hold(root), hold(knee - across), hold(tip), hold(knee + across), (0, 0, max(0, z - spray)), leaf)
        # Two rings of leaves lie across a flat top, or hang over a round one.
        r, sag = line[-1][1], .9
        if 1 < r < 2:
            r, sag = spray * .85, 1.8
        for n, start, end, high in ((9, .35, 1.12, -.15), (5, -.1, .72, 0)) if r > 1 else ():
            for j in range(n):
                a = (j + mix(-.2, .2)) * TAU / n
                out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
                at = lambda d, s, z: hold(out * r * d + side * r * s + Vector((0, 0, (h + high + z) * T)))
                mid = (start + end) / 2
                m.leaf(at(start, 0, -.1), at(mid, -.3, -.2), at(end, mix(-.1, .1), -sag * end), at(mid, .3, -.2), (0, 0, 0), leaf)
        finish(m, 512, 2.0)
    return build


# name: sprite, seed, outline, length of a spray, leaves, rarity of the dead ones, and the
# color of the top with the heights where it starts and covers all
GREEN = (0x001A00, 0x004C00, 0x006A00), .975
CROWN = (0x527A39, 17.6, 19.2)
PLANTS = {
    "station-hedge": ("35F164", 17, [(0, 9), (5, 9), (9, 9.3), (13, 9.8), (17, 9.4), (19.9, 8.4)], 5, *GREEN),
    "station-hedge-ragged": ("35F163", 16, [(0, 8.4), (3, 9.4), (7, 10.2), (10, 9.6), (15, 9.3), (18, 8.7), (19.9, 7.8)], 5.4, *GREEN),
    "station-climber": ("35F165", 5, [(0, 4.2), (3, 4.5), (12, 4.8), (18, 4.8), (19.9, 4)], 3.2,
                        (0x3E4A30, 0x6A8C46, 0xBDBC78), .95, CROWN),
    "station-climber-ragged": ("35F166", 6, [(0, 4), (3, 4.4), (8, 4.9), (13, 4.4), (16, 4.1), (18.6, 4.4), (19.9, 4)], 3.4,
                               (0x3E382A, 0x628642, 0xBEC078), .93, CROWN),
    "station-climber-tip": ("35F168", 4, [(0, 3.9), (3, 3.7), (7, 3.1), (9.5, 1.9), (11, .7), (14, .3)], 2.8,
                            (0x444F31, 0x778F52, 0xBEBE78), .96),
    "station-ball": ("35F169", 8, [(0, 5), (2.4, 8.4), (5, 10), (7.5, 10.4), (10.5, 9.6), (13, 7.8), (14.6, 5), (15.4, 1.8)], 4.4,
                     (0x37342A, 0x4A6050, 0x7A9A6C), .95, (0x424C52, 10.5, 14)),
    "station-mound": ("35F170", 12, [(0, 8.4), (2.5, 9.4), (4.5, 9), (6.5, 8), (8.5, 6), (9.5, 3.8), (10, 1.5)], 4.4,
                      (0x34221A, 0x2C4632, 0x2E8238), .94, (0x2A3A33, 6.5, 9.5)),
    "station-shrub": ("35F171", 10, [(0, 4.6), (2, 6.2), (4.5, 6.7), (6.8, 5.8), (8.3, 3.8), (8.9, 1.4)], 3.4,
                      (0x3A3E34, 0x50753F, 0x80946E), .96, (0x464C48, 6, 8.4)),
}
MODELS = {name: prop(plant(name, *how), [sprite], inferred=["far side"]) for name, (sprite, *how) in PLANTS.items()}
