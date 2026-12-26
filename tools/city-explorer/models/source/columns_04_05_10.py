"""Columns of the School, the Rescue Station and the Astrodome.

Sprites 04F54, 04F55, 04F59, 05F44, 05F45, 10F111 and 10F112 are one square column with
a groove in each face, a bronze inlay in the groove and a bronze foot. 04F88, 04F148,
05F103 and 05F104 are a tiled pillar, and 05F108 is a thin pole.

They stand on each other through many storeys. So a piece fills its storey from floor to
floor, the outline at its top is the outline at its foot, and the paint repeats with the
storey. Heights count from the bottom of the storey, and the floor lies at 2."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A tile ends below 20, where the next one begins.
UP = 19.99
FLOOR = 2
STOREY = 20 * TALL
# Half the width of the column, and the cut of its corners.
SIDE, CUT = 4.35, 0.7
# Across a face: a light fillet, the inlay, and the open groove beside it.
FILLET, INLAY, OPEN, RIB = -1.65, -0.65, 0.2, 1.15
DEEP = 0.9


def faces():
    """A transform for each face, from (across, out) to the plan. Two sides are the
    mirror of the other two, as the sprites show on either side of the front corner."""
    return [lambda u, v: (u, v), lambda u, v: (v, u), lambda u, v: (-u, -v), lambda u, v: (-v, -u)]


def around(k, outline, z, Z, caps):
    """Walls over a closed outline of (x, y, ink). An ink belongs to the wall that
    starts there. The outline runs with its body on the left."""
    with k.part():
        for (x, y, ink), (X, Y, _) in zip(outline, outline[1:] + outline[:1]):
            behind = ((x + X) / 2 - (Y - y), (y + Y) / 2 + (X - x), (z + Z) / 2)
            k.face([(x, y, z), (X, Y, z), (X, Y, Z), (x, y, Z)], behind, ink)
        for h, inner in ((z, Z), (Z, z)):
            k.face([(x, y, h) for x, y, _ in outline], (0, 0, inner), caps)


def section(stone, fillet, inlay, shade):
    """The outline of the shaft, counterclockwise."""
    end = SIDE - CUT
    half = [(-end, SIDE, stone), (FILLET, SIDE, fillet), (INLAY, SIDE, inlay), (OPEN, SIDE, inlay),
            (OPEN, SIDE - DEEP, shade), (RIB, SIDE - DEEP, stone), (RIB, SIDE, stone), (end, SIDE, stone)]
    # Each wall takes the ink of its first point, so a list that runs back shifts them by one.
    back = [(u, v, half[i - 1][2]) for i, (u, v, _) in enumerate(half)][::-1]
    out = []
    for n, turn in ((1, lambda u, v: (v, u)), (0, lambda u, v: (u, v)), (3, lambda u, v: (-v, -u)), (2, lambda u, v: (-u, -v))):
        run = half if n in (1, 3) else back
        out += [(*turn(u, v), ink) for u, v, ink in run]
    return out


def veins(other, amount, lines):
    """Clouded stone whose pattern repeats with the storey, so no joint shows."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        turn = n.math("MULTIPLY", z, TAU / STOREY)

        def cloud(scale, shift):
            around = scale * STOREY / TAU
            at = [n.math("ADD", n.math("MULTIPLY", p, scale), n.math("MULTIPLY", n.math(way, turn), around)) for p, way in ((x, "COSINE"), (y, "SINE"))]
            side = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", x, y), scale * 0.7), shift)
            return n.noise(1.0, 4, n.new("CombineXYZ", {0: at[0], 1: at[1], 2: side}).outputs[0])

        soft = n.ramp(cloud(0.3, 0), 0.38, 0.66)
        c = n.mix(n.math("MULTIPLY", soft, amount), c, rgb(other))
        fine = cloud(1.1, 7)
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.42, 0.7), lines), c, n.mix(1.0, c, (0.45, 0.42, 0.4), "MULTIPLY"))
        return c, n.math("ADD", r, n.math("MULTIPLY", fine, 0.12)), (fine, 0.02)
    return make


class Paints:
    def __init__(self, model, stone, cloud, fillet, inlay, shade, bronze):
        f = Finish(model, bevel=0)
        dirt = dict(grime=(0x2A2622, 0.55), grime_size=1.0)
        self.stone = f.paint("stone", stone, 0.42, custom=veins(cloud, 0.5, 0.3), **dirt)
        self.fillet = f.paint("fillet", fillet, 0.36, custom=veins(stone, 0.35, 0.15))
        self.inlay = f.steel("inlay", inlay, 0.4, 0.3, custom=veins(0x7D3C20, 0.4, 0.3))
        self.shade = f.paint("groove", shade, 0.6, custom=veins(shade, 0, 0.2))
        self.bronze = f.steel("bronze", bronze, 0.42, 0.3, custom=veins(0x5E3820, 0.6, 0.5), grime=(0x2E1A10, 0.5), grime_size=1.0)


GRAY = (0x7B7A78, 0x6A6968, 0x9A7C64, 0x9C6A42, 0x4A4A4E, 0x925A38)
TAN = (0xAE927B, 0xBA9680, 0xC2BC9C, 0x7A5638, 0x584838, 0x8A6036)


def shaft(name, colors):
    def build():
        k, p = Plan("column"), Paints(name, *colors)
        around(k, section(p.stone, p.fillet, p.inlay, p.shade), 0, UP, p.stone)
        k.done(512, occlusion=2.0, margin=4)
    return build


def footed(name, colors):
    """The same shaft in a bronze shoe: a collar on the floor, and on each face two
    plates beside the fillet, of which the wide one climbs over the inlay."""
    def build():
        k, p = Plan("column"), Paints(name, *colors)
        around(k, section(p.stone, p.fillet, p.inlay, p.shade), FLOOR, UP, p.stone)
        wide, thick = 5.15, SIDE + 0.42
        k.molding(rect((-wide, -wide), (wide, wide), 1.0), [(0, FLOOR), (0, 3.2), (wide - thick, 4.9), (wide - SIDE + 0.2, 5.1)], p.bronze, bottom=p.bronze)
        for turn in faces():
            # The wide plate ends short of the front corner, whose stone shows above the collar.
            for plate in ([(INLAY, 4.8), (2.75, 4.8), (2.75, 7.4), (1.4, 8.7), (OPEN, 10.3), (INLAY, 10.3)],
                          [(-SIDE - 0.3, 4.8), (FILLET, 4.8), (FILLET, 7.9), (-SIDE - 0.3, 7.5)]):
                ring = lambda out: [(*turn(u, out), z) for u, z in plate]
                k.loft([ring(SIDE - 0.2), ring(thick)], p.bronze)
            # The fillet runs down between them and over the collar to the floor.
            rib = [(wide, FLOOR), (wide, 3.2), (thick, 4.9), (thick, 7.8)]
            k.loft([[(*turn(u, v), z) for u, v in ((FILLET, SIDE - 0.2), (INLAY, SIDE - 0.2), (INLAY, out + 0.07), (FILLET, out + 0.07))] for out, z in rib], p.fillet)
        k.done(512, occlusion=2.0, margin=4)
    return build


# Three tiles to a side and eight to a storey, with half a joint along every edge.
HALF, WIDE, HIGH = 6, 4, 2.5 * TALL


def tiles(light, warm, joint):
    def make(n, c, r):
        place, normal = (n.new("SeparateXYZ", {0: v}).outputs for v in (n.pos, n.new("NewGeometry").outputs["True Normal"]))
        gap, cells = None, []
        for p, facing, size, shift in zip(place, normal, (WIDE, WIDE, HIGH), (HALF, HALF, 0)):
            step = n.math("DIVIDE", n.math("ADD", p, shift), size)
            cells.append(n.math("FLOOR", step))
            near = n.math("MULTIPLY", n.math("PINGPONG", step, 0.5), size)
            # A face doesn't count the joints that lie in its own plane.
            near = n.math("ADD", near, n.math("MULTIPLY", n.math("GREATER_THAN", n.math("ABSOLUTE", facing), 0.6), 9))
            gap = near if gap is None else n.math("MINIMUM", gap, near)
        chance = n.new("TexWhiteNoise", {"Vector": n.new("CombineXYZ", dict(enumerate(cells))).outputs[0]}).outputs["Value"]
        up = n.ramp(gap, 0.34, 0.62)
        body = n.mix(n.math("MULTIPLY", chance, 0.7), rgb(light), rgb(warm))
        edge = n.mix(n.ramp(gap, 0.6, 1.2), n.mix(1.0, body, (0.82, 0.82, 0.82), "MULTIPLY"), body)
        return n.mix(up, rgb(joint), edge), n.math("SUBTRACT", 0.75, n.math("MULTIPLY", up, 0.45)), (up, 0.12)
    return make


def pillar(name, light, warm, joint):
    def build():
        k, f = Plan("pillar"), Finish(name, bevel=0)
        tile = f.paint("tiles", light, 0.3, custom=tiles(light, warm, joint))
        k.prism(rect((-HALF, -HALF), (HALF, HALF), 0.25), "z", 0, UP, tile)
        k.done(512, occlusion=1.0, margin=4)
    return build


def pole():
    k, f = Plan("pole"), Finish("thin-pole", bevel=0)
    enamel = f.paint("pole", 0xC6CAC6, 0.34)
    ring = lambda z: [(1.45 * cos(i * TAU / 10), 1.45 * sin(i * TAU / 10), z) for i in range(10)]
    k.loft([ring(0), ring(UP)], enamel)
    k.done(64, occlusion=1.0, margin=2)


BACK = "sides away from the camera"
MODELS = {
    "inlaid-column-gray": entry(shaft("inlaid-column-gray", GRAY), "05F45 10F112", BACK),
    "inlaid-column-gray-foot": entry(footed("inlaid-column-gray-foot", GRAY), "04F54 05F44 10F111", BACK),
    "inlaid-column-tan": entry(shaft("inlaid-column-tan", TAN), "04F55", BACK),
    "inlaid-column-tan-foot": entry(footed("inlaid-column-tan-foot", TAN), "04F59", BACK),
    "tiled-pillar-white": entry(pillar("tiled-pillar-white", 0xF0F0EF, 0xE0E0DF, 0xC0BDAA), "05F103 05F104", BACK),
    "tiled-pillar-cream": entry(pillar("tiled-pillar-cream", 0xEADFD4, 0xDAC3B0, 0xBFB9A2), "04F88 04F148", BACK),
    "thin-pole": entry(pole, "05F108", BACK),
}
