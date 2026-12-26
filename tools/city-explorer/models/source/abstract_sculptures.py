"""The polished abstract sculptures of the offices and the Temple, each on a
low stone plinth: three in black and six in bronze.

Limbs are read off the sprites and lie across the diagonal the art looks
along: (right, down, nearer, radius) in sprite pixels from the middle of the
plinth's foot. A plinth is (half width, half depth, map height). The maps set
where a piece stands in its tile and the size of the three large ones, so each
is checked against its tile at that size. 36F31 is the crook on a taller plinth,
like 35F87 and 35F88 in the People Tubes, which are in gallery_sculptures.py.

The sprites paint a plinth's left side in light and its right side near black.
That is light, not two stones, so all four sides get the color of the lit one."""

from flesh_parts import *
from sculpture_parts import *
from statue_parts import *

ROOT2 = math.sqrt(2)
# Top, its darker clouds, the rounded upper edge and the sides. None is as the top.
GREEN = (0x4A6452, 0x26342A)
EDGED, RIMMED, PLAIN = (*GREEN, 0xD6D8D8, 0xCACCCC), (*GREEN, 0xD6D8D8, 0x56705F), (*GREEN, None, None)
DARK, WARM, BROWN = (0x414941, 0x20261F, None, None), (0xC6C2A2, 0x8A8468, 0xE6E3CC, 0x3C3C40), (0x2E2E27, 0x181814, 0xA8A8A6, 0x5A431F)
PIECES = {
    "curl": ("black", EDGED, (7.5, 7.5, 1.3), [[(8, -9.5, -1.5, 4.4), (3.5, -8.8, 0, 6), (-3, -10, 2, 7.4), (-7, -15.8, 2, 4.2), (-9, -21, 2, 5.7),
                                                (-5.5, -24.3, 1, 3.8), (-.5, -25.5, 0, 4.6), (3.8, -21.5, -2, 3.4), (3.5, -16.5, -3, 3.6), (1, -12, -2, 4)]]),
    "crook": ("black", EDGED, (5.3, 5.3, 1.3), [[(-2, -3.4, 0, 3.6), (-3, -7, 0, 5), (-.8, -12.5, 0, 3.4), (-1.2, -17, 0, 3), (1.5, -22, -1, 3.7), (4, -25.5, -1, 4.6),
                                                 (-1, -29, 0, 5.3), (-5, -27.3, .5, 3.8), (-8.5, -25.5, 1, 4.8)]]),
    "lovers": ("black", DARK, (7.6, 7.6, 1.8), [[(-4, -3.5, 1, 3.4), (-7, -9, 2, 5.8), (-8, -15.5, 2, 6.3), (-7.8, -22, 1, 4.4), (-6.3, -27, 0, 2.9), (-5.7, -31.5, 0, 3.4), (-5.5, -36.5, 0, 4.9),
                                                  (-1.6, -38.8, -1, 3.1), (1.6, -34.5, -1, 2.8), (3, -28.5, -1, 3.6), (3.4, -22, 0, 4.8), (.5, -13.5, 1, 4.8), (-2, -7, 1, 3.8), (-3.6, -3.5, 1, 3.2)]]),
    "leap": ("patina", PLAIN, (10.3, 5.3, 2.2), [[(-5.5, -5.6, -1, 3.8), (-3.3, -8.3, -1, 3.8), (.3, -13.2, 0, 5.9), (.6, -17.6, 0, 3.5), (-.4, -21.5, 0, 2.8)],
                                                 [(-5.8, -19.3, 0, 2.5), (-2.5, -21.5, 0, 3.8), (2.5, -23.8, 0, 3.6), (7.5, -24.9, 0, 1.8)]]),
    "embrace": ("bronze", RIMMED, (10.5, 10.5, 1.6), [[(-8.5, -4.2, -1, 2.4), (-8.7, -8.5, -1, 2.2), (-5.5, -16, -1, 4.6), (-3, -22, -2, 3.9), (2.5, -29, -3, 3.7), (6, -34.5, -3, 5)],
                                                     [(10, -5, -2, 3.1), (8.5, -11.5, -1, 4.9), (5, -19.5, 0, 4.6), (1.5, -26, 1, 3.7), (-1, -32.5, 1, 5.4)]]),
    "arch": ("bronze", EDGED, (6.2, 6.2, 1.1), [[(-6, -3, 1, 2.4), (-6.5, -7, 1, 4), (-6.3, -13, 1, 2.3), (-5.5, -19.5, 1, 4.9), (-.8, -21, 0, 3), (4.6, -18.5, -1, 4.5), (6, -13, -1, 3.4),
                                                 (4, -7.5, -1, 3.6), (3, -3.5, -1, 2.9)]]),
    "reach": ("bronze", EDGED, (10.7, 10.7, 1.3), [[(-9.5, -5.5, -.5, 3.7), (-7, -7.8, 0, 4.3), (-2, -12, 0, 3.9), (3.4, -14.8, 0, 4.6), (6.2, -19, 0, 3.7), (3, -23, 0, 2.4), (-2, -25.4, 0, 1.9),
                                                   (-6.5, -28, 0, 2), (-11.3, -31, 0, 4.4)]]),
    "torso": ("bronze", EDGED, (6.2, 6.2, 1.3), [[(1.8, -3.8, 0, 3.8), (1.8, -7.8, 0, 5.6), (.6, -12.6, 0, 3.2), (-.8, -15.8, 0, 2), (-2.5, -20.5, 0, 5.2), (-3, -25, 0, 6.1), (-2.4, -30, 0, 5.6), (-1.6, -34, 0, 6.4)],
                                                 [(-5.8, -34.6, 1, 5), (-1.8, -35.8, 0, 6.4), (2.8, -33.8, -1, 5)]]),
    "spheres": ("bronze", WARM, (10.7, 10.7, 1.5), [[(-3.5, -5.5, 1, 5.2), (-4, -8.9, 1, 3.7), (-4.8, -13.5, 1, 6.2), (-2.6, -18.2, .5, 3.7), (2.2, -23.3, 0, 8)]]),
}
PIECES["crook-tall"] = ("black", BROWN, (5.3, 5.3, 2.5), PIECES["crook"][3])
# Tag, piece, where it stands in the tile, size on the map.
PLACES = (("06F38", "curl", (11.3, 11.7), 1), ("06F49", "crook", (12, 13), 1), ("36F31", "crook-tall", (12, 13), 1), ("06F50", "lovers", (12.9, 14.9), .86), ("06F42", "leap", (11.5, 11.5), 1),
          ("06F45", "embrace", (10.7, 12.1), .94), ("06F46", "arch", (12, 13), 1), ("06F47", "reach", (12, 13), 1), ("06F48", "torso", (12.3, 13.3), .82),
          ("36F28", "spheres", (11.5, 12.8), 1))


def figure(R, finish):
    if finish == "black":
        return black_polish(f"{R}.figure.trim")
    if finish == "patina":
        return coat(f"{R}.figure.trim", 0x6E4618, 0.3, 1.0, vary=(0x2A180A, 1.1, 0.75), bevel=0)
    return coat(f"{R}.figure.trim", 0xC08A2C, 0.2, 1.0, vary=(0x8A5D20, 0.6, 0.4), bevel=0)


ROUND = 0.35  # how far a plinth's upper edge is rounded


def edged(x, y, top, rim, side):
    """Paint the sides and the upper edge of a plinth in stones of their own."""
    def paint(n, c, r):
        at = n.new("SeparateXYZ", {0: n.pos}).outputs
        out = n.math("MAXIMUM", *(n.math("SUBTRACT", n.math("ABSOLUTE", at[i]), half) for i, half in ((0, x), (1, y))))
        cloud = n.math("MULTIPLY", n.ramp(n.noise(0.9, 4), 0.35, 0.68), 0.2)
        stone = lambda h: n.mix(cloud, rgb(h), n.mix(1.0, rgb(h), (0.6, 0.6, 0.6), "MULTIPLY"))
        c = n.mix(n.math("GREATER_THAN", out, -1.5 * ROUND), c, stone(rim))
        return n.mix(n.math("LESS_THAN", at[2], top - 1.3 * ROUND), c, stone(side)), r, None
    return paint


def sculpture(R, piece, at, size):
    def build():
        finish, (top, shade, rim, side), (x, y, h), limbs = PIECES[piece]
        skin = figure(R, finish)
        slab = coat(f"{R}.plinth.plate", top, 0.24, vary=(shade, 0.9, 0.7), grime=(shade, 0.5), bevel=0.3, grime_size=1.2,
                    custom=edged(x, y, h * T, rim, side) if side else None)
        foot = coat(f"{R}.foot.dark", 0x383830, 0.6, bevel=0)
        m = Prop()
        m.box((-x + .4, -y + .4, 0), (x - .4, y - .4, .45 * T), foot, 0.05)
        m.box((-x, -y, .25 * T), (x, y, h * T), slab, ROUND)
        body = Flesh(0.35)
        for limb in limbs:
            keys = [(i, right / ROOT2, near, (near / ROOT2 - down) / 2 * T, r / ROOT2) for i, (right, down, near, r) in enumerate(limb)]
            line = [curve(keys, i / 6) for i in range((len(limb) - 1) * 6 + 1)]
            body.limb([p[:3] for p in line], [p[3] for p in line], "figure")
        with m.at(turn=-45):
            body.skin(m, skin, 0.3, 1300)
        obs = crisp(m, angle=60)
        spots = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
        lo, hi = ([f(p[i] for p in spots) for i in range(3)] for f in (min, max))
        # Blender's y runs away from the viewer of the sprite.
        west, east, north, south = at[0] + lo[0] * size, at[0] + hi[0] * size, at[1] - hi[1] * size, at[1] - lo[1] * size
        print("LIMITS", R, " ".join(f"{v:.2f}" for v in (west, east, north, south, lo[2] * size, hi[2] * size)))
        if min(west, north) < -.01 or max(east, south) > 24.01 or lo[2] < -.01 or hi[2] * size > FLOOR - SLAB:
            raise ValueError("The sculpture leaves its tile")
        bake(obs, 512, occlusion=2.5)
    return build


USES = ["statue_parts.py", "sculpture_parts.py", "flesh_parts.py", "creature_parts.py"]
MODELS = {f"abstract-sculpture-{piece}": prop(sculpture(f"abstract-sculpture-{piece}", piece, at, size), tags.split(), ["back"]) for tags, piece, at, size in PLACES}
