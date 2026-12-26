"""A fern in a glazed pot on a turned pedestal table with three scrolled feet.

Sprites 06F1 and 07F23, which are the same picture. The table stands on the
middle of its file; ground/props/plants.js moves and turns it. A frond is a thin
stalk with pairs of leaflets, each a closed wedge, so it shows from both sides."""

from planters import blade, crumbly, dice, facet, middle, shade
from tabletop_parts import *

USES = ["planters.py", "tabletop_parts.py", "garden_parts.py", "item_parts.py"]
GOLDEN = pi * (3 - math.sqrt(5))
NAME = "table-fern"


# The sprites stand 4 and 3 units further down the tile than plants.js puts them.
# After its turn of 45 degrees that is this far across the file.
SHIFT = (4.95, -.71)


def fern():
    k, f = Plan("fern"), Finish(NAME)
    top = f.wood("top", 0x7A5C3A, "x", 0.5)
    edge, stem = f.wood("edge", 0x6A5038, "y"), f.wood("stem", 0x80603C, "z")
    foot = f.wood("foot", 0xC49A72, "z", 0.4)
    glaze = f.new("pot.paint", 0x76877A, 0.18, vary=(0xB4C0B6, 1.4, 0.5))
    soil = f.new("soil.skin", 0x453420, 0.95, bevel=0.05, custom=crumbly(0x2A1E12))
    greens = [f.new(f"{part}.skin", color, 0.6, bevel=0, custom=blade(shade(color, 0.5), shade(color, 1.4)))
              for part, color in (("frond", 0x2FA64A), ("deep", 0x0C9E38), ("bright", 0x2CBC2C), ("shade", 0x18874D))]
    with k.at(SHIFT):
        # The top's edge is an ovolo over a fillet.
        k.lathe([(0, 8.1), (6.6, 8.1), (7.45, 8.36), (7.78, 8.74), (7.5, 9.02), (7.2, 9.15), (0, 9.15)],
                lambda band: edge if 0 < band < 5 else top, sides=20)
        # Knob, rings, a vase and a collar flaring up under the top.
        k.lathe([(0, 3.7), (1.25, 3.95), (1.55, 4.45), (1.3, 4.75), (1.85, 5.5), (1.7, 6.05), (1.15, 6.65), (1.5, 7.1), (3.4, 8.12)], stem, sides=8)
        # Three scrolled legs, each ending in a curl.
        for a in (20, 140, 260):
            with k.at((0, 0), a):
                k.tube([(.8, 0, 5.4), (2.4, 0, 5.4), (3.6, 0, 4.4), (4.3, 0, 2.6), (4.8, 0, 1.2), (5.7, 0, .5), (6.6, 0, .5), (7, 0, .9), (6.85, 0, 1.3)],
                       [.95, .95, .88, .75, .68, .64, .55, .42, .3], foot, 4)
        # A glazed pot: foot ring, round belly, a rolled rim and soil inside.
        k.lathe([(0, 9.14), (1.75, 9.16), (1.75, 9.45), (2.6, 9.85), (3.2, 10.5), (3.25, 11.2), (2.8, 11.9), (2.3, 12.3),
                 (2.65, 12.58), (2.55, 12.8), (2.2, 12.75), (2.1, 12.4), (0, 12.38)],
                lambda band: soil if band > 10 else glaze, sides=12)
        rnd, mix = dice(77), lambda a, b, t: a + (b - a) * t
        for i in range(13):
            # The outer fronds arch over the rim and the inner ones stand up.
            t, a = i / 12, i * GOLDEN
            l, w, high = mix(8.4, 5.2, t) * mix(.9, 1.08, rnd()), mix(3.1, 2.5, t), mix(2.3, 4.6, t)
            c, s, drop, ink = cos(a), sin(a), mix(3.6, 1.1, t), greens[i % 4]

            def p(q, side=0, up=0):
                d = .5 + l * q * mix(1, .72, t)
                return (c * d - s * side, s * d + c * side, min(17.9, 12.3 + high * 2.1 * q - (high * 1.1 + drop) * q * q + up))

            k.tube([p(0), p(.35), p(.7), p(1)], [.13, .11, .08, .03], ink, 3)
            for n in range(5):
                # Pairs of leaflets, longest in the middle and swept toward the tip.
                q = .14 + n * .19
                long = w * sin(pi * mix(.16, 1, q)) * mix(.9, 1.1, rnd())
                for side in (-1, 1):
                    wedge = [(p(q - .1), .1), (p(q + .1), .2), (p(q + .16, side * long, -.18 * long), 1), (p(q + .02, side * long * .5, .3), .6)]
                    inside = middle([corner for corner, _ in wedge])
                    for face in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)):
                        facet(k, [wedge[n] for n in face], inside, ink)
    k.done(512, occlusion=2.0, margin=4)


MODELS = {NAME: entry(fern, "06F1 07F23", "underside")}
