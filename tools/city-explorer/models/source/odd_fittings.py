"""Perforated frames of the large flyer factory, wall panels and small fittings.

Heights are measured from the foot of the storey, in steps of 20. Each part of
a frame belongs to its own tile, even where it stands on a separate upright.
"""

import base_friezes as trim
import base_stair_walls as stairs
from tabletop_parts import *
from wall_ladders import bar, rail

USES = [*trim.USES, "base_friezes.py", "base_stair_walls.py", "wall_ladders.py"]
MODELS = {}
TOP = 19.999


def model(name, tags, draw, *args, size=128, hidden="reverse and underside"):
    def build():
        k = Plan(name)
        k.place = lambda p: (p[0] - 12, p[1] - 12, p[2])
        draw(k, Finish(name, bevel=0), *args)
        k.done(size, occlusion=2, margin=3)
    MODELS[name] = entry(build, tags, hidden)


# ----------------------------------------------------------- factory frame

# 181 runs along y, 185 along x. Their axes are offset from the tile centre.
# The socket of 184 and both ends of every arch share this section.
X, Y = 10, 14
SOLE, BED, CROWN = 8.5, 10, 16.6
LEG = 10.5


class Casting:
    def __init__(self, f):
        self.gold = f.paint("bronze", 0x8D856C, 0.56, vary=(0x675D43, 0.38, 0.52))
        self.dark = f.paint("iron", 0x353D3D, 0.6, vary=(0x524438, 0.48, 0.45))
        self.top = f.steel("cap", 0x8893AF, 0.54, 0.26)
        self.edge = f.steel("flange", 0x648BA2, 0.45, 0.32)
        self.band = f.steel("band", 0x535768, 0.54, 0.28)
        self.lip = f.steel("brass", 0xD4AE87, 0.37, 0.48)
        self.bore = f.steel("copper", 0x9E6243, 0.52, 0.28)


def web(k, f, skin, end, a, b, low, high, radius, ends=()):
    """A rectangular web pierced right through, with flared bronze lips. Four
    arcs meet the corners of the rectangle, so adjacent webs share an edge."""
    x, z = (a + b) / 2, (low + high) / 2
    outside = []
    corners = [(b, high), (a, high), (a, low), (b, low)]
    for p, q in zip(corners, corners[1:] + corners[:1]):
        outside.extend((lerp(p[0], q[0], j / 4), lerp(p[1], q[1], j / 4)) for j in range(4))
    centre = (x, 0, z)
    mouth = [(x + radius * cos(i * pi / 8 + pi / 4), z + radius * sin(i * pi / 8 + pi / 4) / TALL) for i in range(16)]
    for s in (-1, 1):
        rings = [[(u, 3 * s, h) for u, h in outside]]
        for r, y in ((1, 3), (0.92, 3.22), (0.81, 2.65), (0.77, 0)):
            rings.append([(lerp(x, u, r), s * y, lerp(z, h, r)) for u, h in mouth])
        with k.part():
            for i, ink in enumerate((skin, f.lip, f.bore, f.lip)):
                for j in range(16):
                    n = (j + 1) % 16
                    face = [rings[i][j], rings[i][n], rings[i + 1][n], rings[i + 1][j]]
                    u, h = outside[j]
                    k.face(face, centre if i < 2 else (u, 3 * s, h), ink)
    for j in ends:
        p, q = corners[j], corners[(j + 1) % 4]
        k.face([(u, y, h) for (u, h), y in ((p, -3), (q, -3), (q, 3), (p, 3))],
               centre, f.top if j == 0 else end)


def flange(k, f, a, b, z):
    k.block((a, -6, z), (b, 6, z + 1.5),
            lambda i, j: f.edge if j == -1 else f.band)
    for y in (-6, 6):
        k.block((a, y - 0.08, z + 0.83), (b, y + 0.08, z + 1.35), f.edge)


def frame(k, finish, along_y, kind, reverse=False):
    f = Casting(finish)
    skin, end = (f.dark, f.gold) if along_y else (f.gold, f.dark)

    def locate(p):
        u, v, z = p
        if reverse:
            u = 24 - u
        return (X + v, u, z) if along_y else (u, Y + v, z)

    with k.within(locate):
        if kind == "beam":
            web(k, f, skin, end, 0, 12, BED, CROWN, 4.8, (0, 1))
            web(k, f, skin, end, 12, 24, BED, CROWN, 4.8, (0, 3))
            flange(k, f, 0, 24, SOLE)
        elif kind == "post":
            web(k, f, skin, end, 0, LEG, 2.25, 10, 4.65, (1, 3))
            web(k, f, skin, end, 0, LEG, 10, TOP, 4.65, (0, 1, 3))
            # The cast plinth flares only on the exposed side of the post.
            k.block((0, -3.4, 0), (12.4, 6, 2.25), lambda i, j: f.edge if j == -1 else f.band)
            k.block((0, 5.96, 1.25), (12.4, 6.08, 1.91), f.edge)
        else:
            web(k, f, skin, end, 0, LEG, 1.5, 8.4, 4.6, (1, 3))
            web(k, f, skin, end, 0, 13.5, 8.4, CROWN, 6.25, (0, 1))
            web(k, f, skin, end, 13.5, 24, BED, CROWN, 4.6, (0, 3))
            flange(k, f, 0, LEG, 0)
            # A quarter-round haunch sweeps up to the sole of the beam.
            arc = [(LEG + 12 * (1 - cos(i * pi / 16)), 1.5 + 7 * sin(i * pi / 16)) for i in range(9)]
            arc.append((24, SOLE))
            # Stop the infill below the large socket.
            for (a, h), (b, H) in zip(arc, arc[1:]):
                cuts = [a, 13.5, b] if a < 13.5 < b else [a, b]
                for u, v in zip(cuts, cuts[1:]):
                    top = 8.4 if v <= 13.5 else BED
                    low = lambda x: lerp(h, H, (x - a) / (b - a))
                    k.prism([(u, low(u)), (v, low(v)), (v, top), (u, top)], "y", -3, 3, skin)

            # The curved flange has the same section at its free end as
            # the straight flange on the next tile.
            def section(i, y, Y, lo, hi):
                t = min(i, 8) * pi / 16
                a, h = arc[i]
                return [(a - d * TALL * cos(t), v, h + d * sin(t))
                        for v, d in ((y, lo), (Y, lo), (Y, hi), (y, hi))]

            steps = range(len(arc))
            k.loft([section(i, -6, 6, 0, 1.5) for i in steps], lambda i, j: f.edge if j in (0, 2) else f.band)
            for y in (-6, 6):
                k.loft([section(i, y - 0.08, y + 0.08, 0.83, 1.35) for i in steps], f.edge)


def crosspiece(k, finish):
    f = Casting(finish)
    # One outline for each deck, without overlapping faces in the middle.
    for r, z, Z, cap in ((6, SOLE, BED, f.edge), (3, BED, CROWN, f.top)):
        l, h, b, t = X - r, X + r, Y - r, Y + r
        path = [(l, 0), (h, 0), (h, b), (24, b), (24, t), (h, t),
                (h, 24), (l, 24), (l, t), (0, t), (0, b), (l, b)]
        for height in (z, Z):
            k.face([(*p, height) for p in path], (X, Y, (z + Z) / 2), cap)
        for (a, b), (c, d) in zip(path, path[1:] + path[:1]):
            ink = f.dark if a == c else f.gold
            k.face([(a, b, z), (c, d, z), (c, d, Z), (a, b, Z)], (X, Y, z), f.band if r == 6 else ink)
            if r == 6 and not (a == c and a in (0, 24) or b == d and b in (0, 24)):
                if a == c:
                    k.block((a - 0.08, min(b, d), z + 0.83), (a + 0.08, max(b, d), z + 1.35), f.edge)
                else:
                    k.block((min(a, c), b - 0.08, z + 0.83), (max(a, c), b + 0.08, z + 1.35), f.edge)


model("flyer-frame-beam", "26F181", frame, True, "beam", size=256)
model("flyer-frame-cross", "26F184", crosspiece, size=256)
model("flyer-frame-rail", "26F185", frame, False, "beam", size=256)
model("flyer-frame-far", "26F183", frame, True, "arch", size=256)
model("flyer-frame-near", "26F180", frame, True, "arch", True, size=256)
model("flyer-frame-left", "26F188", frame, False, "arch", size=256)
model("flyer-frame-right", "26F187", frame, False, "arch", True, size=256)
model("flyer-frame-post-near", "26F239", frame, True, "post", True, size=256)
model("flyer-frame-pier-right", "26F182", frame, False, "post", True, size=256)
model("flyer-frame-post", "26F179", frame, True, "post", size=256)
model("flyer-frame-pier", "26F186", frame, False, "post", size=256)


# ------------------------------------------------------ ribbed metal walls

# The pressings continue up the storey above. The lower sprite carries a
# flared shoe with a light end plate and three bright catches along its lip.
def ribbed(k, f, colors, shoe):
    plate, seam, upright, side, boot, trim_color = colors
    panel = f.paint("panel", plate, 0.6, vary=(seam, 0.65, 0.24))
    shadow = f.dark("seam", seam)
    rib = f.steel("spine", upright, 0.48, 0.2)
    flank = f.paint("return", side, 0.59)
    edge = f.steel("edge", trim_color, 0.37, 0.35)
    z = 2 if shoe else 0
    k.block((0, 0, z), (1.15, 24, TOP), shadow)
    k.block((1.15, 0, z), (1.42, 24, TOP), panel)
    k.block((1.42, 0, z), (1.6, 6.9, TOP), shadow)
    k.block((1.42, 23.3, z), (2, 24, TOP), rib)
    k.prism([(1.42, 7), (5.6, 7), (6, 7.5), (6, 16.6), (5.5, 17.1), (1.42, 17.1)],
            "z", z, TOP, lambda i, j: flank if j == 2 else rib)
    k.block((6, 15.5, z), (6.25, 16.55, TOP), rib)
    for i in range(10):
        h = 1 + 2 * i
        if not shoe or h > 10:
            k.block((6.2, 15.72, h - 0.32), (6.36, 16.38, h + 0.32), edge)
    if shoe:
        sole = f.paint("shoe", boot, 0.47, vary=(side, 1.2, 0.25))
        k.prism([(1.2, 2), (8, 2), (7.2, 8.8), (6.65, 9.5), (1.2, 9.5)],
                "y", 4.8, 18.6, lambda i, j: edge if j in (-1, 2, 3) else sole)
        for y in (5.6, 11.6, 17.6):
            k.block((6.6, y - 0.52, 8.3), (7.55, y + 0.52, 9.55), edge)


SLATE = (0x363F40, 0x14131B, 0x8996AC, 0x30383A, 0x464650, 0xAFBABA)
GREY = (0x414041, 0x221D1B, 0xA1ACAE, 0x383738, 0x45434B, 0xBCC8C9)
BLUE = (0x99ADC5, 0x777F8C, 0x323739, 0x8295B8, 0xC4CBC8, 0xEBEDE9)
GREEN = (0xB0BABA, 0x768081, 0x103D30, 0xABB1AF, 0xBEBDA8, 0xD4D8D8)
for tone, colors, upper, lower in (
    ("slate", SLATE, "02L38 05L30 26L22 27L23 30L18", "02L39 05L31 26L23 27L24 30L19"),
    ("grey", GREY, "21L30 23L30 25L23", "21L31 23L31 25L24"),
    ("blue", BLUE, "02R38 05R34", "02R39 05R35"),
    ("green", GREEN, "23R30", "23R31 26R25"),
):
    model("pressed-wall-" + tone, upper, ribbed, colors, False)
    model("pressed-wall-foot-" + tone, lower, ribbed, colors, True)


# ------------------------------------------------------------- X-COM base

def stair_panel(k, f, light, style):
    colors = stairs.LIGHT if light else stairs.SHADE
    paint = f.paint("panel", colors["panel"], 0.66, vary=(colors["stain"], 0.55, 0.64))
    stone = f.paint("brace", colors["stone"], 0.6, vary=(colors["fleck"], 0.43, 0.6))
    edge = f.steel("edge", colors["edge"], 0.46, 0.23)
    band = f.paint("strap", 0x9A9285 if light else 0x574C43, 0.5)
    foot = 0 if style in ("upper", "full", "down-full", "up-full") else 2
    style = style.removesuffix("-full")
    k.block((0, 0, foot), (1.5, 24, TOP), paint)
    # Raised diagonal braces at the head of a flight meet the sloping band
    # on the base stair wall. Along the wall, y=24 is the left of the image.
    if style in ("up", "down"):
        with k.within(lambda p: (p[0], p[1] if style == "down" else 24 - p[1], p[2])):
            for outline in ([(0, 3.2), (24, 9), (24, 12.6), (0, 6.8)],
                            [(0, 10.8), (14, 14.3), (8, 16.6), (0, 14.5)],
                            [(11, TOP), (24, TOP), (24, 14.4)]):
                k.prism(outline, "x", 1.5, 2.65, stone)
    else:
        k.prism([(1.5, 9.8), (2.8, 10), (2.8, 13.8), (1.5, 14.2)], "y", 0, 24,
                lambda i, j: edge if j == 2 else band)
        if style != "upper":
            for h in (3.4, 5):
                k.tube([(2, 0, h), (2, 24, h)], 0.93, edge)


for side, light, tags in (("shade", False, ("37L24", "37L23", "37L31", "37L20", "37L29")),
                          ("light", True, ("37R24", "37R23", "37R31", "37R19", "37R20"))):
    for style, covers in zip(("lower", "upper", "full", "down", "up"), tags):
        model(f"stair-cladding-{style}-{side}", covers, stair_panel, light, style)


model("stair-cladding-down-full", "37L30", stair_panel, False, "down-full")
model("stair-cladding-up-full", "37R30", stair_panel, True, "up-full")


def frieze(name, tag, relief=None, light=False, upper=False):
    """The same carvings as the opposite wall, set into a complete panel."""
    def grit(n, c, r):
        h = n.noise(1.6, 3)
        flecks = n.ramp(h, 0.53, 0.72)
        tone = n.mix(flecks, c, rgb(0x938875 if light else 0x40413B))
        return tone, r, (h, 0.025)

    look = {"panel": ("paint", 0x586262 if light else 0x222E2E, grit),
            "stone": ("paint", 0x9D9A8C if light else 0x51514C, "case"),
            "groove": ("dark", 0x151818, "case"), "sand": ("paint", 0x77735E, "case"),
            "shade": ("paint", 0x454438, "case")}
    if relief == trim.lantern:
        look.update({ink: recipe for ink, recipe in trim.LAMP.items() if ink != "stone"})

    def draw(k, lamp):
        z = 0 if upper else 2
        k.slab((0, 0, z), (1.45, 24, TOP), "panel")
        if relief == trim.lantern:
            k.slab((0, 0, 0), (0.4, 24, 2), "panel")

        def place(p):
            # Compress the sill into the visible space above the floor.
            # Keep its interior above the sole so its underside faces down.
            a, d, h = p
            height = lerp(z, 3.8, h / 3.8) if h < 3.8 else h
            return (1.45 + d, 24 - a, height)

        with k.within(place), lamp.within(place):
            if relief:
                relief(k, lamp)
            elif not upper:
                trim.sill(k)

    recipe, info = trim.fitting(tag, draw, look, size=128, guesses=["reverse and depth of relief"])
    MODELS[name] = recipe(name), info


frieze("base-sill-shade", "37L53")
frieze("base-sill-light", "37R54", light=True)
frieze("base-sill-upper-shade", "37L59", upper=True)
frieze("base-sill-upper-light", "37R60", light=True, upper=True)
frieze("base-relief-rise", "37L56", trim.rising)
frieze("base-relief-fall", "37L52", trim.falling)
frieze("base-relief-lantern", "37L54", trim.lantern)
frieze("base-relief-pier", "37L55", trim.pilaster)


def quilt(k, f, light, style):
    """Dark diagonal joints in the green wall, with clamps along the sill."""
    enamel = f.paint("sheet", 0x5F7365 if light else 0x303132, 0.58)
    joint = f.paint("joint", 0x8D9D84 if light else 0x42483C)
    edge = f.steel("clip", 0xADB3AC if light else 0x747B72, 0.45, 0.35)
    black = f.dark("slot", 0x15181A)
    blue = f.paint("column", 0x141C38)
    foot = 0 if style == "upper" else 2
    k.block((0, 0, foot), (1.6, 24, TOP), enamel)
    for z in (6, 14):
        for y in (0, 12):
            for sign in (-1, 1):
                k.prism([(y, z - sign * 3.9 - 0.1), (y + 12, z + sign * 3.9 - 0.1),
                         (y + 12, z + sign * 3.9 + 0.1), (y, z - sign * 3.9 + 0.1)], "x", 1.55, 1.74, joint)
    if style != "upper":
        for i in range(6):
            y = 2 + 4 * i
            k.block((1.55, y - 1.8, 2), (2.1, y + 1.8, 5.2), black)
            k.board((1.9, y - 0.77), (3.15, y + 0.77), (2.2, 5.5), edge, ease=0.23)
    if style != "plain":
        k.block((1.56, 7, foot), (2.25, 17, TOP), blue)
        k.block((2.22, 11.7, foot), (2.54, 12.4, TOP), edge)
    if style == "vent":
        k.block((2, 6.95, 2.1), (3.35, 17.05, 13.5), black)
        for h in (3, 6.5, 10):
            k.prism([(3.3, h), (4, h + 1.6), (3.8, h + 2), (3.3, h + 2)], "y", 7.4, 16.6, joint)
        k.tube([(2.1, 12, 14.3), (3.5, 12, 14.3)], 2.4, edge, 12)
        k.tube([(3.45, 12, 14.3), (3.7, 12, 14.3)], 1.12, black, 8)


model("base-clips-vent", "37L45", quilt, False, "vent")
model("base-clips-shade", "37L44", quilt, False, "plain")
model("base-clips-light", "37R46", quilt, True, "plain")
model("base-clips-upper", "37L49", quilt, False, "upper")


def recess(k, f):
    """Deep black service bay, with metal cheeks and two warm reflectors."""
    black = f.dark("cavity", 0x101112)
    steel = f.steel("shell", 0x494C42, 0.57, 0.25)
    rim = f.steel("rim", 0x777669, 0.46, 0.32)
    lens = f.glaze("lens", 0xE7DFAC)
    k.block((0, 0, 2), (0.9, 24, TOP), black)
    for y in (3, 21):
        k.prism([(0.85, 6), (2, 7), (3.3, 13.9), (2.5, 16.2), (0.85, 16.2)], "y", y - 2, y + 2, steel)
        k.tube([(2, y, 7), (3.5, y, 14.5)], 0.48, rim)
    for h in (4.5, 17.4):
        with k.within(lambda p: (0.88 + p[2], 9 + p[0], h + p[1] / TALL)):
            k.lathe([(3.9, 0), (3.4, 1.25), (2.3, 2), (1.6, 1.8), (0, 2.2)],
                    lambda i: (steel, rim, black, lens)[i], sides=10)


model("base-service-bay", "37L81", recess)


# --------------------------------------------------------------- space port

def barrier(k, f):
    """Half-tile plinth. The legs rake out to the feet under a continuous rail."""
    foot = f.paint("base", 0xD2D5D2, 0.55)
    white = f.paint("legs", 0xB5B4B5, 0.47)
    dark = f.steel("brace", 0x696565, 0.51, 0.28)
    bolt = f.glaze("bolt", 0x365BCC)
    brass = f.steel("handrail", 0xA18E4D, 0.43, 0.5)
    k.prism([(0, 0), (12, 0), (12, 1.45), (11.4, 1.85), (0, 1.85)], "x", 0, 24, foot)
    for x in (5.35, 18.65):
        k.prism([(2.3, 1.8), (8.2, 1.8), (7.3, 4), (6.6, 7), (4.3, 7)], "x", x - 1.38, x + 1.38, white)
        k.tube([(x, 5.6, 2.4), (x, 8.4, 2.4)], 1.05, bolt, 8)
    k.block((5.2, 4.7, 4), (18.8, 5.9, 5.1), dark)
    k.block((0, 4.5, 6.25), (24, 6.75, 7.25), white)
    k.tube([(0, 5.7, 7.65), (24, 5.7, 7.65)], 1.43, brass, 10)


model("port-brass-barrier", "08F109 08F110 08F111 08F112", barrier)


# ----------------------------------------------------------- masonry returns

def blocks(k, f, light, style):
    """Glazed blocks laid in staggered courses, with a flared bottom course
    or an overhanging upper course. The dark niche has a sloping sill."""
    face = 0xF2E8CC if light else 0x9A9893
    brick = f.paint("block", face, 0.63, vary=(0xCFB6A6 if light else 0x827971, 0.72, 0.6))
    grout = f.paint("joint", 0xCFC2AB if light else 0x706863, 0.8)
    edge = f.paint("edge", 0xFFFFF6, 0.52)
    dark = f.dark("well", 0x241814)
    niche, upper = style == "niche", style == "upper"
    z, Z = (2, TOP) if niche else (0, TOP if upper else 18)
    k.block((0, 0, z), (0.7, 24, Z - 0.08), dark if niche else grout)
    for i in range(5):
        h, H = lerp(z, Z, i / 5), lerp(z, Z, (i + 1) / 5)
        deep = 4.2 if upper and i >= 3 else 2.3
        cuts = (0, 4, 12, 20, 24) if i % 2 else (0, 8, 16, 24)
        for a, b in zip(cuts, cuts[1:]):
            if niche and i < 3:
                if a < 8:
                    b = min(8, b)
                elif b > 16:
                    a = max(16, a)
                else:
                    continue
            k.board((0.6, a), (deep, b), (h, min(H, Z - 0.07)), brick, ease=0.22)
    k.block((0, 0, Z - 0.08), (4.1 if upper else 2.15, 24, Z), edge)
    if not upper:
        for y, Y in (((0, 8), (16, 24)) if niche else ((0, 24),)):
            k.prism([(1.4, z), (4, z), (4, z + 2.1), (2.25, z + 3), (1.4, z + 3)], "y", y, Y, brick)
    if niche:
        k.prism([(0.65, 2), (3.8, 2), (3.8, 4.1), (0.65, 5)], "y", 8, 16, brick)
        k.prism([(0.65, 12), (2.35, 12.7), (2.35, 13.1), (0.65, 13.1)], "y", 8, 16, edge)


model("masonry-skirting", "02L34", blocks, False, "foot")
model("masonry-recess", "01L32", blocks, False, "niche")
model("masonry-recess-light", "01R33", blocks, True, "niche")
model("masonry-overhang", "01L33", blocks, False, "upper")
model("masonry-overhang-light", "01R34", blocks, True, "upper")


# ------------------------------------------------------------ water works

def screen(k, f, low):
    """Four raked steel screens in a channel. The second view has the slats
    lower in the water, with the tall end cheek on the near bank."""
    water = f.glaze("water", 0x5087DA, vary=(0x9ABDEF, 0.57, 0.65))
    blue = f.paint("deep", 0x446AC5, 0.39)
    pale = f.paint("shallow", 0x8EAEDD, 0.39)
    slat = f.steel("grate", 0x7085AC, 0.48, 0.24, vary=(0x4C71B4, 0.9, 0.45))
    edge = f.paint("rim", 0x394979)
    k.block((0, 0, 0), (24, 24, 15.5), lambda i, j: water if j == -1 else blue if j in (1, 3) else pale)
    with k.within(lambda p: (p[1], p[0], p[2]) if low else p):
        for i in range(4):
            y = 1.9 + 3 * i
            z = (17.45 - 0.57 * i) if low else (19.94 - 1.26 * i)
            k.prism([(y, z), (y + 2.4, z - 0.48), (y + 2.4, z - 1.05), (y, z - 0.3)],
                    "x", 0, 24, lambda band, j: slat if j == 0 else edge)
        # The cheeks rise to the first blade. Only the near cheek of
        # the lower screen continues up to the top of the channel.
        for x in (0.1, 23.25):
            head = 17.5 if low and x < 1 else TOP
            k.prism([(0, 15.3), (13.4, 15.3), (13.4, 15.8), (2.5, head), (0, head)],
                    "x", x, x + 0.65, edge)


model("channel-screen", "20F245", screen, False)
model("channel-screen-low", "20F246", screen, True)


# -------------------------------------------------------- ladders and grips

def rack(k, f):
    """The factory ladder stacks in pairs. Both side rails run floor to floor."""
    steel = f.steel("rail", 0x8A9AA2, 0.44, 0.34)
    rung = f.steel("rung", 0x817272, 0.55, 0.24)
    panel = f.dark("back", 0x172323)
    for y in (4.3, 18.7):
        k.block((10.1, y - 1, 0), (12.9, y + 1, TOP), steel)
    k.block((10.8, 4.4, 0.8), (11.45, 18.6, 18.5), panel)
    for i in range(6):
        bar(k, 5, 18.1, 12.6, 1.75 + i * 3.2, 2.3, 0.94, rung)
    k.block((10.4, 5.25, 17.95), (12.95, 17.75, 18.75), steel)


def grille(k, f):
    wall = f.paint("concrete", 0x666665, 0.74, vary=(0x464954, 0.4, 0.53))
    black = f.dark("recess", 0x151718)
    edge = f.steel("frame", 0xB6BDBD, 0.5, 0.2)
    shutter = f.steel("slat", 0x414848, 0.57, 0.3)
    k.block((0, 0, 1.25), (1.25, 24, TOP), wall)
    k.block((1.23, 4.6, 6), (1.55, 23.6, 15.8), black)
    for y in (5.1, 23.3):
        rail(k, y, 1.25, 2.65, 1.25, edge, 5.7, 15.6)
    for h in (6.8, 9.1, 11.4, 13.7):
        k.prism([(1.54, h + 0.6), (2.8, h), (2.8, h + 0.8), (1.54, h + 1.28)], "y", 5.4, 23, shutter)
    bar(k, 4.8, 23.6, 2.15, 15.6, 1.6, 0.72, edge)


def grips(k, f, deck):
    pipe = f.steel("rail", 0xDDCDC3, 0.32, 0.48)
    if deck:
        stone = f.paint("stone", 0xB1ABAD, 0.68, vary=(0x917F99, 0.47, 0.51))
        k.block((0, 0, 0), (24, 24, 1.85), stone)
        for x, y in corners(6, 6):
            k.board((6 + x, 6 + y), (18 + x, 18 + y), (1.78, 2.05), stone, ease=0.15)
    # Match the rails of 04L37 and split both bent grips on the boundary
    # between 04F147 and 04L36, exactly where the curve is horizontal.
    for y in (5.5, 21.5):
        if deck:
            path = [(16.8, y, 2), (16.8, y, 11.6), (17.4, y, 12.9), (19.3, y, 13.7), (21.5, y, 13.55), (23, y, 13.25), (24, y, 13.25)]
            k.lathe([(1.45, 2), (1.45, 2.35), (0.7, 2.6)], pipe, (16.8, y), 10)
        else:
            path = [(0, y, 13.25), (1.3, y, 13.25), (3.3, y, 12.55), (4.4, y, 11.45), (4.4, y, 0)]
        k.tube(path, 0.88, pipe, 10)


model("factory-rung-panel", "23F232", rack)
model("pool-grip-deck", "04F147", grips, True)
model("pool-grip-return", "04L36", grips, False)
model("pool-wall-grille", "15L45", grille)
