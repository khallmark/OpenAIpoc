"""Construction blocks and pipes, freestanding columns and corner posts.

The horizontal pipe fits the trunk bends. All stacked pieces start at storey
zero, including the shafts which disappear into floor slabs at their feet.
"""

from tabletop_parts import *
import building_blocks_07 as blocks
from building_blocks_10_27 import chips, tiled
import cast_housings as cast
import trunk_pipes as pipes

USES = ["tabletop_parts.py", "building_blocks_07.py", "building_blocks_10_27.py",
        "cast_housings.py", "trunk_pipes.py", "vat_parts.py"]

TOP = 19.9998
BACK = "sides away from the camera"


def site_concrete():
    """27CONSTR records 219 through 222 all have shape 26, solid on all 20
    layers. They stack up to six high. Keep the lip of 07F217 over the walls
    behind the block, but lay the exposed net across the top here."""
    f = Finish("site-concrete", bevel=0)
    x, y = (0, (-7.25, 4.75), 24), (1, (7.25, -4.75), 24)
    z = (2, tuple(h * TALL for h in (4.55, 9.55, 14.55, 19.55)), blocks.HIGH)

    def pour(name, along, up, rise, **more):
        return f.paint(name, 0xBEBDB8, 0.85, custom=blocks.concrete(along, up, rise, **more))

    east = pour("east", 1, 2, blocks.HIGH, ends=[(y, z)], deep=0.9)
    south = pour("south", 0, 2, blocks.HIGH, ends=[(x, z)], deep=0.5)
    net = pour("net", 0, 1, 24, bars=[x, y])
    k = Plan("concrete")
    # 458 of the 500 horizontal contacts have no intervening wall. Return
    # both recessed faces to the tile boundary along all four edges.
    with k.part():
        for turn, ink in enumerate((east, south, east, south)):
            with k.at((0, 0), turn * 90):
                def panel(inset, trim):
                    return [(12 - inset, y, h) for y, h in rect((-12 + trim, trim), (12 - trim, TOP - trim))]

                edge = panel(0, 0)
                if turn >= 2:
                    inner = panel(blocks.BACK, 0.12)
                    for i in range(4):
                        k.face([edge[i - 1], edge[i], inner[i], inner[i - 1]], (0, 0, 10), ink)
                    edge = inner
                k.face(edge, (0, 0, 10), ink)
        for h in (0, TOP):
            k.face([(x, y, h) for x, y in corners(12, 12)], (0, 0, 10), net)
    k.done(512, occlusion=0.01, sharp=5, margin=6)


def free_pipe():
    """The same steel tube as 21F136, suspended between fittings without a leg."""
    m = pipes.Pipe("pipe")
    f = pipes.finish("trunk-pipe-free", "steel")
    path = pipes.straight((12, 0, pipes.MID), (12, 24, pipes.MID), (1, 0, 0), (0, 0, 1))
    m.hollow(path, f.shell, f.bore, f.rim)
    bake([m.object()], 256, occlusion=4, margin=4)


def housing(name, end):
    """West side of the cast housing. The side sets in three units above
    the plinth on 38 and 39 and flares out again at the front of 35.
    The other edge follows the rolled lip of 27F34 and 27F37 exactly."""
    def build():
        k, f = Plan("housing"), Finish(name, bevel=0)
        ink = cast.cast(f, 0x838B8C)

        def ring(z, inset, roll=0):
            x = -12 + inset
            y = -12 + (roll if end < 0 else 0)
            Y = 12 - (roll if end > 0 else 0)
            return [(x, y, z), (12, y, z), (12, Y, z), (-12 if end > 0 else x, Y, z)]

        rings = [ring(0, 0), ring(2.5, 2.8)]
        for i in range(cast.STEPS + 1):
            a = i * pi / 2 / cast.STEPS
            z = cast.UP - cast.ROUND * (1 - sin(a)) / TALL
            roll = cast.ROUND * (1 - cos(a))
            rings.append(ring(z, 2.8 + roll * 0.14, roll))
        k.loft(rings, ink)
        k.done(256, occlusion=0.01, sharp=35, margin=6)
    return build


def aggregate_slab():
    """Short version of 27F30. Its foot meets the slab or the crates 27F113 and 114 below."""
    k, f = Plan("slab"), Finish("aggregate-slab", bevel=0)
    with tiled():
        lid = f.paint("top", 0x778691, 0.8, custom=chips(0x69748A, 0x8E9A9C, 0xB4BAB6, 0xC4AC94))
        side = f.paint("side", 0xE0E0D8, 0.8, custom=chips(0xB7C0BE, 0xF4F2EA, 0xFFFEFA))
    k.prism(corners(12, 12), "z", 0, 10, lambda _, edge: lid if edge < 0 else side)
    k.done(256, occlusion=0.01)


# ---------------------------------------------------------- thin supports


def support(name, silver, foot):
    def build():
        k, f = Plan("support"), Finish(name, bevel=0)
        shaft = f.steel("rod", 0x87969E if silver else 0x111113, 0.47, 0.42)
        # The black supports end on the little post under the trunk pipe.
        stem = 0.72 if silver else 0.75
        low = 2 if foot else 0
        k.lathe([(0, low), (stem, low), (stem, TOP), (0, TOP)], shaft, sides=12, phase=0)
        if foot:
            boot = f.steel("shoe", 0xDDE2E4 if silver else 0x636564, 0.34, 0.4)
            r = 3.55 if silver else 3.2
            k.lathe([(0, 1.9), (r, 1.9), (r, 2.27), (r - 0.5, 2.5), (1.4, 3),
                     (1, 3.65), (1, 4.35), (stem, 4.55)], boot, sides=16)
            if silver:
                k.lathe([(stem, 6.2), (0.94, 6.3), (0.94, 6.78), (stem, 6.9)], boot, sides=12)
        k.done(128, occlusion=0.6, margin=3)
    return build


# --------------------------------------------------------- recovery sites


def stem():
    """Dark knotted hide over a straight core, with a swollen foot at each joint."""
    k, f = Plan("stem"), Finish("ufo-stem", bevel=0)
    hide = f.new("stem.hide", 0x383327, 0.73, vary=(0x181912, 0.6, 0.75), custom=soft(1.1, 0.05))
    scar = f.new("scar.hide", 0x75452E, 0.56, vary=(0x312324, 0.7, 0.7))
    knot = f.new("knot.hide", 0x51423E, 0.48, vary=(0x261F21, 0.8, 0.7))
    rows = []
    for z, radius in ((0, 2.65), (0.5, 3.45), (1.6, 3.5), (2.6, 2.6), (6, 2.45),
                      (7.3, 2.9), (9, 2.6), (13, 2.5), (14.3, 2.85), (18, 2.7), (TOP, 2.65)):
        ring = []
        for i in range(16):
            a = i * TAU / 16
            r = radius + 0.15 * sin(5 * a + TAU * z / 20) + 0.1 * cos(3 * a)
            ring.append((r * cos(a), r * sin(a), z))
        rows.append(ring)
    k.loft(rows, lambda i, j: knot if i < 3 or j in (4, 12) else scar if (i, j) in
           ((4, 3), (5, 4), (5, 3), (7, 5), (7, 10), (4, 13)) else hide)
    k.done(256, occlusion=0.8, margin=4)


def coil(name, bud):
    """A fleshy rib winds up the stem. On the short stem a pale pod lies across the lower turn."""
    def build():
        k, f = Plan("coil"), Finish(name, bevel=0)
        core = f.new("heart.hide", 0x241524, 0.69, vary=(0x161318, 0.6, 0.9))
        fold = f.new("fold.hide", 0x622737, 0.53, vary=(0x381628, 0.6, 0.78))
        ridge = f.new("ridge.hide", 0x90502E, 0.46, vary=(0x431C20, 0.36, 0.85))
        low = 4 if bud else 0
        k.lathe([(0, low), (1.65, low), (2.1, 9), (1.38, 16), (1.65, TOP), (0, TOP)], core, sides=12)
        # A narrow neck above the bulge, or below the high, bare coil.
        if bud:
            turns, start, bottom = 2.65, 0.07, 5.8
            reach, width = (4, 2.45, 2.75), (2.25, 1.3, 1.8)
        else:
            turns, start, bottom = 3.6, 0.79, 3.25
            reach, width = (2.85, 3.65, 2), (2.2, 2.35, 2.05)
        path, radii = [], []
        for i in range(57):
            t = i / 56
            a = (turns * t + start) * TAU
            bulge = (0.3 if bud else 1.6) * sin(pi * t) ** 6
            between = lambda p: lerp(p[0], p[1], t * 2) if t < 0.5 else lerp(p[1], p[2], t * 2 - 1)
            r = between(reach)
            path.append((r * cos(a) + bulge, r * sin(a) - bulge, lerp(bottom, 18.45, t)))
            radii.append(between(width))
        k.tube(path, radii, lambda i, j: ridge if j in (2, 3) else fold, sides=8)
        if bud:
            shell = f.new("pod.hide", 0x726571, 0.47, vary=(0x3B303B, 0.5, 0.65))
            pearl = f.new("pearl.hide", 0xBA9CAE, 0.25, vary=(0x655B65, 0.7, 0.6))
            with k.at((0, 0, 8.55), -67):
                k.lathe([(0, -2.9), (2.6, -2.6), (3.8, -1.1), (3.9, 0.5), (3.2, 1.8),
                         (2.4, 2), (2.1, 1.6), (1.6, 2.2), (0, 2.65)],
                        lambda i: pearl if i >= 6 else shell, sides=18, squash=(2.1, 1))
        k.done(256, occlusion=1.8, margin=3)
    return build


# ----------------------------------------------------------- People Tubes


def spindle(name, foot):
    """Four slim tubes around a fluted central shaft. Pairs at different
    depths line up in the sprite. A low, ribbed skirt closes the bottom."""
    def build():
        k, f = Plan("spindle"), Finish(name, bevel=0)
        peach = f.paint("peach", 0xDFB486)
        lilac = f.paint("lilac", 0xAD82BE)
        sage = f.paint("sage", 0x768A76)
        ochre = f.paint("ochre", 0xC3792C)
        olive = f.paint("olive", 0x646D34)
        seam = f.dark("seam", 0x361D20)
        lid = f.paint("end", 0xA16332)
        # The shaft has broad, light ribs with dark grooves between them.
        ring = []
        for i in range(8):
            for offset, r in ((-0.5, 3), (-0.36, 3.53), (0, 3.7), (0.36, 3.53)):
                a = (i + offset) * TAU / 8
                ring.append((r * cos(a), r * sin(a)))
        bands = (olive, ochre, olive, seam, lilac, peach, peach, lilac, sage, sage, olive, seam, ochre, sage, lilac, seam)
        k.loft([[(x, y, z) for x, y in ring] for z in (0, TOP)],
               lambda i, j: lid if j < 0 else bands[j % len(bands)])
        for turn in range(0, 360, 90):
            with k.at((0, 0), turn):
                at = (10.15, 0)
                # Vertical enamel strips, a dark socket below the cap, and a collar.
                def section(z, recessed=False):
                    points = []
                    for i in range(10):
                        a = i * TAU / 10
                        r = 1.38 if recessed and i in (1, 2, 4, 5, 7, 8) else 1.72
                        points.append((at[0] + r * cos(a), r * sin(a), z))
                    return points

                stripes = (ochre, olive, sage, lilac, peach, lilac, ochre, olive, sage, peach)
                k.loft([section(0), section(14.8), section(15.4, True), section(19.1, True),
                        section(19.38), section(TOP)],
                       lambda i, j: lilac if j < 0 or i >= 3 else peach if i == 1 else
                       seam if i == 2 and j % 3 == 1 else stripes[j])
                k.lathe([(1.58, 14.72), (1.81, 14.88), (1.81, 15.29), (1.58, 15.46)], lilac, at, 10, phase=0)
        if foot:
            plum = f.paint("skirt", 0x502432, 0.54)
            blue = f.paint("blue", 0x4F6897)
            k.lathe([(0, 1.8), (11.85, 1.8), (11.85, 2.6), (4.15, 7.85), (2.96, 7.95)],
                    plum, sides=24, phase=0)
            for i in range(8):
                with k.at((0, 0), 22.5 + i * 45):
                    k.prism([(3.6, 7.6), (11.8, 2.08), (11.8, 3.05), (4.25, 8.1), (3.6, 8.1)],
                            "y", -0.56, 0.56, (sage, peach, olive, blue)[i % 4])
        k.done(512, occlusion=1.2, margin=5)
    return build


# ------------------------------------------------------------ film studio


def studio(name, rose, foot):
    """Shallow paired grooves in the rose shaft, deeper copper ribs on the dark one."""
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        if rose:
            body = f.paint("rose", 0xB678A4, 0.43, vary=(0xA585BE, 0.6, 0.45))
            groove = f.paint("groove", 0x602D50, 0.56)
            lip = f.paint("lip", 0xC78BAF)
            profile = [(-45, 6.42), (-32, 6.42), (-18, 6.42), (-14, 6.42), (-11, 5.75),
                       (-7, 5.75), (-6, 6.5), (6, 6.5), (7, 5.75), (11, 5.75),
                       (14, 6.42), (18, 6.42), (32, 6.42)]
            colors = [body] * 3 + [groove] * 3 + [lip] + [groove] * 3 + [body] * 3
        else:
            body = f.steel("iron", 0x281D19, 0.53, 0.32, vary=(0x110F0D, 0.54, 0.65))
            copper = f.steel("copper", 0x945338, 0.42, 0.55, vary=(0x623E31, 0.6, 0.55))
            edge = f.steel("edge", 0x8D7C74, 0.38, 0.55)
            profile = [(-45, 6), (-39, 5.7), (-34, 5.22), (-24, 4.75), (-14, 4.62),
                       (-9, 5.75), (-5, 6.1), (5, 6.1), (9, 5.75), (14, 4.62),
                       (24, 4.75), (34, 5.22), (39, 5.7)]
            colors = [body] * 4 + [copper, copper, edge, copper, copper] + [body] * 4
        angles = ((math.radians(i * 90 + (45 if rose else 0) + angle), r) for i in range(4) for angle, r in profile)
        outline = [(r * cos(a), r * sin(a)) for a, r in angles]
        low = (6.55 if rose else 1) if foot else 0
        k.loft([[(x, y, z) for x, y in outline] for z in (low, TOP)],
               lambda i, j: body if j < 0 else colors[j % len(profile)])
        if rose and foot:
            base = f.paint("plinth", 0x732E54, 0.53, vary=(0x552544, 0.6, 0.55))
            k.molding(rect((-6, -6), (6, 6), 0.25), [(0, 0), (0, 6.35), (0.2, 6.7)], base, top=base, bottom=base)
            for turn in range(0, 360, 90):
                with k.at((0, 0), turn):
                    k.board((5.8, 5), (6.3, 5.95), (0, 6.5), lip, ease=0.08)
        elif foot:
            # The copper rises between the four ribs in pointed scallops.
            base = f.steel("boot", 0x80462D, 0.52, 0.38, vary=(0xBA805D, 0.34, 0.55))
            rows = []
            for r, z, point in ((7, 0, 0), (7, 2.3, 0), (6.55, 3.8, 0.6), (5.4, 5.5, 2), (4.5, 6.4, 2.5)):
                rows.append([(r * cos(a), r * sin(a), z + point * cos(4 * a)) for a in (i * TAU / 32 for i in range(32))])
            k.loft(rows, base, caps=False)
            k.face(rows[0], (0, 0, 1), base)
        k.done(256, occlusion=0.75, sharp=32, margin=4)
    return build


# ------------------------------------------------------------- base posts


def upright(name, color, style="plain"):
    """The collars belong to the lower piece. Their rods meet at the storey boundary."""
    def build():
        k, f = Plan("post"), Finish(name, bevel=0)
        rod = f.steel("shaft", color, 0.53, 0.3)
        if style == "jamb":
            k.prism(rect((-1.55, -1.55), (1.55, 1.55), 0.22), "z", 0, TOP, rod)
        else:
            top = 9 if style == "stub" else TOP
            k.lathe([(0, 0), (0.74, 0), (0.74, top), (0, top)], rod, sides=10)
        if style in ("stub", "copper", "clamps"):
            shell = f.steel("socket", 0x847F76, 0.42, 0.38)
            z = 8.2 if style == "stub" else 10.45
            k.lathe([(0.7, z), (1.28, z), (1.46, z + 0.3), (1.46, z + 3.65), (1.25, z + 4),
                     (0 if style == "stub" else 0.7, z + 4)], shell, sides=12)
            if style == "clamps":
                for h in (3.35, 4.95):
                    k.lathe([(0.7, h), (1.4, h), (1.4, h + 0.53), (0.7, h + 0.6)], shell, sides=12)
        if style in ("foot", "shoe", "brass"):
            dark = f.steel("boot", 0x3D494C, 0.48, 0.36)
            band = dark if style == "shoe" else f.steel("band", 0xA8A697, 0.42, 0.46)
            h = 3.45 if style == "brass" else 2
            k.lathe([(0.72, 0.1), (0.85, 0.1), (0.85, h), (1.45, h), (1.45, h + 1),
                     (1.12, h + 1.3), (0.7, h + 1.3)], lambda i: dark if i < 2 else band, sides=10)
        k.done(128, occlusion=0.48, margin=3)
    return build


MODELS = {
    "site-concrete": entry(site_concrete, "27F219", BACK),
    "trunk-pipe-free": entry(free_pipe, "22F174 22F175", BACK),
    "site-housing-back": entry(housing("site-housing-back", -1), "27F39", BACK),
    "site-housing-side": entry(housing("site-housing-side", 0), "27F38", BACK),
    "site-housing-front": entry(housing("site-housing-front", 1), "27F35", BACK),
    "site-prop": entry(support("site-prop", True, False), "27F45", BACK),
    "ufo-stem": entry(stem, "51L32 52L32", BACK),
    "station-spindle-foot": entry(spindle("station-spindle-foot", True), "35F146", BACK),
    "site-prop-foot": entry(support("site-prop-foot", True, True), "27F53", BACK),
    "studio-copper": entry(studio("studio-copper", False, False), "50F35", BACK),
    "pipe-support": entry(support("pipe-support", False, False), "19F92 22F184", BACK),
    "studio-copper-foot": entry(studio("studio-copper-foot", False, True), "50F34", BACK),
    "station-spindle": entry(spindle("station-spindle", False), "35F147", BACK),
    "pipe-support-foot": entry(support("pipe-support-foot", False, True), "19F93 22F183 23F237", BACK),
    "studio-rose": entry(studio("studio-rose", True, False), "50F2", BACK),
    "studio-rose-foot": entry(studio("studio-rose-foot", True, True), "50F1", BACK),
    "ufo-coil-bud": entry(coil("ufo-coil-bud", True), "51L33 52L33", BACK),
    "ufo-coil": entry(coil("ufo-coil", False), "51L34 55L34", BACK),
    "aggregate-slab": entry(aggregate_slab, "27F78", BACK),
}
for suffix, tags, color, style in (
    ("black-post", "37L90 37L91", 0x171619, "plain"),
    ("jamb", "37L93 37L94", 0x1D2325, "jamb"),
    ("copper-stub", "37L96", 0x963D23, "stub"),
    ("steel-post", "37L99", 0x505D5E, "plain"),
    ("copper-foot", "37L92", 0x963D23, "clamps"),
    ("copper-post", "37L95", 0x963D23, "copper"),
    ("steel-foot", "37L98", 0x505D5E, "foot"),
    ("steel-shoe", "37L97", 0x505D5E, "shoe"),
    ("brass-post", "37L101", 0x766A52, "plain"),
    ("brass-foot", "37L100", 0x766A52, "brass"),
    ("blue-post", "37L103", 0x506A79, "plain"),
):
    name = "base-" + suffix
    MODELS[name] = entry(upright(name, color, style), tags, BACK)
