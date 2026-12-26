"""Tiled washroom counters, one basin to a tile, in the five colourings of the
public buildings.

Sprites 01F140 to 01F141, 02F112 to 02F113, 03F97 to 03F98, 04F35 to 04F36, 05F43,
06F70, 07F77, 08F25, 10F104 to 10F105 and 11F53 to 11F54. The wall is behind +y and
the counter fills its tile from x = -12 to 12, so that neighbours make one worktop:
its ends are square, and the tiles are laid from the same line in every copy."""

import sanitary_parts
from sanitary_parts import *

USES = sanitary_parts.USES

E = 11.996          # the end of the counter, just inside the tile
FRONT, BACK = -7.7, 7.95
TOP, WALL = 14.5, 12.7
COLUMN, ROW = 8.0, WALL / 3
DRAIN = -1.35        # the middle of the bowl


def rect(x, y0, y1, r, z, steps=2, at=0.0):
    """A rounded rectangle from y0 to y1, anticlockwise from above like outline()."""
    points, r = [], max(0.02, r)
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(steps + 1):
            a = (q + i / steps) * pi / 2
            points.append((at + sx * (x - r) + r * cos(a), (y1 - r if sy > 0 else y0 + r) + r * sin(a), z))
    return points


def squares(tone, grout, joint=0.16):
    """Square-laid tiles with cushioned edges. The joints of the long sides fall on
    x = -12, -4, 4 and 12, those of the ends halfway and at both corners."""
    def make(n, c, r):
        x, y, z = split(n)[:3]
        nx = n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[0])
        side = n.math("GREATER_THAN", nx, 0.7)
        along = n.math("DIVIDE", n.math("ADD", x, 12.0), COLUMN)
        across = n.math("DIVIDE", n.math("SUBTRACT", y, FRONT), (BACK - FRONT) / 2)
        u = n.math("ADD", n.math("MULTIPLY", across, side), n.math("MULTIPLY", along, n.math("SUBTRACT", 1.0, side)))
        v = n.math("DIVIDE", z, ROW)
        far = lambda t, size: n.math("MULTIPLY", n.math("SUBTRACT", 0.5, n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", t), 0.5))), size)
        d = n.math("MINIMUM", far(u, 7.8), far(v, ROW))
        body = n.ramp(d, joint * 0.6, joint * 1.3)
        spot = n.new("CombineXYZ", {0: n.math("FLOOR", u), 1: n.math("FLOOR", v), 2: n.math("ADD", n.math("MULTIPLY", side, 7.0), 0.5)}).outputs[0]
        shade = n.new("TexWhiteNoise", {"Vector": spot}, noise_dimensions="3D").outputs["Value"]
        c = n.mix(shade, c, rgb(tone))
        return n.mix(body, rgb(grout), c), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, body), 0.45)), (n.ramp(d, joint * 0.5, joint * 2.6), 0.14)
    return make


def counter(name, tile, tone, grout, top, bowl, soap, water=None, pot=False):
    def build():
        look = Home(name)
        wall = look.new("tile.paint", tile, 0.3, custom=squares(tone, grout), bevel=0)
        slab = look.new("counter.paint", top, 0.42, bevel=0.1)
        glaze = look.new("bowl.paint", bowl, 0.3)
        metal = look.new("tap.trim", 0xC2C6CC, 0.26, 0.8, bevel=0.06)
        m = Mesh("basin")
        # The walls are open above and below, under the counter.
        # Each is shaded flat, or its corners would tint the first tiles at every join.
        m.grid([[m.v(p) for p in rect(E, FRONT, BACK, 0.02, z, 1)] for z in (0, WALL + 0.05)], wall, wrap=True, smooth=False)
        # Counter and bowl are one skin, so the hole is real. Only the front edge is
        # eased: the ends stay square to meet the next basin, the back meets the wall.
        edge = lambda front, z: rect(E, -7.98 + front, 7.98, 0.02, z)
        hole = lambda i, z: rect(7.5 - i, -5.4 + i, 2.7 - i, max(0.5, 1.9 - i * 0.5), z)
        rows = [(edge(0.25, WALL), slab), (edge(0, WALL + 0.3), slab), (edge(0, TOP - 0.35), slab), (edge(0.3, TOP), slab), (edge(0.3, TOP), slab),
                (hole(-0.3, TOP), slab), (hole(-0.3, TOP), glaze), (hole(0.15, TOP - 0.45), glaze)]
        if water:
            wet = look.new("water.paint", water, 0.24, bevel=0)
            rows += [(hole(0.5, TOP - 1.25), glaze), (hole(0.5, TOP - 1.25), wet)]
        else:
            rows += [(hole(0.75, TOP - 2.6), glaze), (hole(1.9, TOP - 3.7), glaze), (hole(3.0, TOP - 3.95), glaze)]
        skin(m, rows)
        if not water:
            m.lathe([(TOP - 3.97, 0.95), (TOP - 3.8, 0.8)], metal, axis="z", at=(0, DRAIN, 0), sides=8)
            m.lathe([(TOP - 3.79, 0.5), (TOP - 3.78, 0)], look.new("drain.dark", 0x1C1E20, 0.6, bevel=0), axis="z", at=(0, DRAIN, 0), sides=8, flow=1)
        # The wall of the room fills the tile from y = 5, and in a corner another one
        # ends at x = -9. The stem of the soap stands clear of both.
        mixer(m, metal, (0, 4.2, TOP))
        at = (-8.3, 3.1) if pot else (-8.0, 3.3)
        if pot:
            # A squat jar of soap with a lid.
            jar = look.new("soap.paint", soap, 0.4, bevel=0)
            m.lathe([(TOP, 1.25), (TOP + 1.9, 1.7), (TOP + 2.1, 1.85), (TOP + 2.5, 1.85), (TOP + 2.75, 1.4)], jar, axis="z", at=(*at, 0), sides=10)
        else:
            m.lathe([(TOP, 1.2), (TOP + 0.5, 0.45), (TOP + 1.7, 0.45), (TOP + 2.0, 1.15)], metal, axis="z", at=(*at, 0), sides=6, caps=False)
            m.ball((*at, TOP + 3.3), 1.75, look.new("soap.paint", soap, 0.25, bevel=0), sides=10, rings=6)
        finish(m.object())
    return build


OLIVE, WHITE, MINT = 0x929A61, 0xEFEFEF, 0xBCD2C6
MODELS = {
    "washbasin-white": prop(counter("washbasin-white", WHITE, 0xDCDFE1, 0x9EA2A4, 0xF1F1F1, MINT, OLIVE),
                            "01F140 01F141 03F97 03F98 06F70 08F25", "back", "running water of 03F97, 03F98, 06F70 and 08F25 left out"),
    "washbasin-blue-grout": prop(counter("washbasin-blue-grout", 0xD6DCE2, 0xC4CCD4, 0x5E8ED2, 0xF1F1F1, 0xC6D6CE, OLIVE), "02F112 02F113 05F43", "back"),
    "washbasin-blue-top": prop(counter("washbasin-blue-top", 0xB6BABA, 0xA4A8AA, 0x74787C, 0x3F7CDD, 0xD6DAD8, 0xD2A24C), "10F104 10F105", "back"),
    "washbasin-full": prop(counter("washbasin-full", 0xF0EEEA, 0xE2DED8, 0xB49C8A, 0xF1F1F1, 0xE9EEF2, 0xA89C8C, water=0x3D79DD, pot=True), "04F35 04F36 07F77", "back", "soap jar"),
    "washbasin-full-pale": prop(counter("washbasin-full-pale", WHITE, 0xDCDFE1, 0x9EA2A4, 0xF1F1F1, 0xE9EEF2, OLIVE, water=0xA6D6F2), "11F53 11F54", "back"),
}
