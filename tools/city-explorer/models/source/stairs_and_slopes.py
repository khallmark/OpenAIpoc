"""Stairs, stepped seating and the walls beside them.

Each piece belongs to one map cell. Flights climb along +x, and a wall runs
along x with its thickness centred on y=0. Heights start at the storey base.
"""

from tabletop_parts import *
from base_stair_walls import slab
from senate_stairs import marble

USES = ["tabletop_parts.py", "base_stair_walls.py", "senate_stairs.py"]
MODELS = {}
UP = 19.99


def model(name, tags, draw, *args):
    def build():
        k, f = Plan(name), Finish(name, bevel=0)
        draw(k, f, *args)
        k.done(256, occlusion=1.3, margin=4)
    MODELS[name] = entry(build, tags, "reverse and underside")


# Office stair partitions. The low strip continues either level or up the
# steps, and the triangular ends stand on top of the full panels.
def brass_leaf(light):
    def make(n, c, r):
        cloud = n.noise(.19, 4, n.scaled((1, 1, .7)), distort=.9)
        fleck = n.noise(1.15, 3)
        c = n.mix(n.ramp(cloud, .46, .68), c, rgb(0xF9DF87 if light else 0xAA8647))
        c = n.mix(n.math("MULTIPLY", n.ramp(fleck, .51, .68), .6), c, rgb(0xA98261 if light else 0x644545))
        return c, r, (fleck, .035)
    return make


def office(k, f, light, foot, left, right):
    leaf = f.paint("leaf", 0xD8AA64 if light else 0x845E40, .49, metal=.14, custom=brass_leaf(light))
    edge = f.paint("edge", 0x91251D if light else 0x843C1F, .4)
    end = f.dark("end", 0x341611)

    # The red capping is wider than the sheet, with a fine rolled top.
    def section(x, h):
        cap = min(.65, (h - foot) * .45)
        roll = min(.09, cap / 3)
        return [(x, y, z) for y, z in (
            (-.97, foot), (.97, foot), (.97, h-cap), (1.1, h-cap+roll/2),
            (1.1, h-roll), (.98, h), (-.98, h), (-1.1, h-roll),
            (-1.1, h-cap+roll/2), (-.97, h-cap))]

    a, b = section(-12, left), section(12, right)
    with k.part():
        for ring in (a, b):
            k.face(ring, (0, 0, foot), end)
        # Under the overhanging lip the outside faces down.
        for i in range(len(a)):
            j = (i+1) % len(a)
            _, y, z = a[i]
            _, Y, Z = a[j]
            k.face([a[i], a[j], b[j], b[i]], (-12, y+z-Z, z+Y-y),
                   leaf if i in (0, 1, 9) else edge)


for side, light, full, base, top, low, high, lifted, flat in (
    ("bronze", False, "06L79", "06L82", "06L84", "06L80 06L83", "06L113 06L114", "06L78 06L81", None),
    ("gold", True, "06R74", "06R77", "06R82", "06R73 06R76", "06R83 06R84", None, "06R89"),
):
    for suffix, tags, foot, a, b in (
        ("panel", full, 2, UP, UP), ("full", base, .6, UP, UP),
        ("low", top, 0, 8.5, 8.5), ("slope", low, 0, UP, 8.5),
        ("rise", high, 2, UP, 8.5), ("tip", lifted, 0, 8.5, .025),
        ("rail", flat, 2, 8.5, 8.5),
    ):
        if tags:
            model(f"office-{side}-{suffix}", tags, office, light, foot, a, b)


# A curtain has five pleats all the way from the head to the hem.
# The outer panels draw in to half width under a pair of gold ties.
def curtain(k, f, style):
    velvet = f.felt("velvet", 0x811422)
    shade = f.felt("shadow", 0x530B16)
    gold = f.new("braid.trim", 0xE5AD55, .38, .35, custom=soft(4, .02))
    tied = style == "tied"
    bottom = 1.48 if style in ("hem", "tied") else 0
    # Height, width, relief of the braid and material up to the next ring.
    rows = [(bottom, 24, .05, gold), (bottom+.6, 24, 0, velvet)] if bottom else [(0, 24, 0, velvet)]
    if tied:
        rows += [(8, 19, 0, velvet), (15.3, 12.9, 0, velvet),
                 (15.65, 12.6, .16, gold), (16.4, 12.2, .16, velvet),
                 (16.6, 12, 0, velvet), (17.45, 12, .16, gold),
                 (18.05, 12, .16, velvet), (18.25, 12, 0, velvet)]
    if style == "head":
        rows += [(15.9, 24, 0, velvet), (16.2, 24, .18, gold),
                 (16.95, 24, .18, velvet), (17.2, 24, 0, velvet)]
    rows.append((UP, 12 if tied else 24, 0, velvet))

    def point(i, j, side):
        z, width, trim, _ = rows[i]
        t, a = j / 30, j * pi / 3
        fold = sin(a) * (.9 if not tied else .9 * width / 24)
        if tied and 0 < i < len(rows)-1:
            z -= (.2 if i == 1 else .52) * sin(t*pi)
        return (-12 + width*t, fold + side*(.28+trim), z)

    with k.part():
        for i, (_, _, _, ink) in enumerate(rows[:-1]):
            for side in (-1, 1):
                for j in range(30):
                    face = [point(a, b, side) for a, b in ((i, j), (i, j+1), (i+1, j+1), (i+1, j))]
                    c = shade if ink == velvet and side*sin((j+.5)*pi/3) < -.7 else ink
                    k.face(face, point(i, j, 0), c)
                j = 0 if side < 0 else 30
                k.face([point(a, j, b) for a, b in ((i, -1), (i, 1), (i+1, 1), (i+1, -1))],
                       point(i, 15, 0), ink)
        for i in (0, -1):
            for j in range(30):
                k.face([point(i, a, b) for a, b in ((j, -1), (j+1, -1), (j+1, 1), (j, 1))],
                       (0, 0, 10), velvet)


model("stage-curtain-tied", "36L80 36L85 36R73 36R82", curtain, "tied")
model("stage-curtain-hem", "36L79 36R69 36R77", curtain, "hem")
model("stage-curtain-plain", "36L83 36R80", curtain, "plain")
model("stage-curtain-head", "36L84 36R81", curtain, "head")


# School and stage. Four treads on each half, ending at the landing.
# At the school a second handrail follows the first.
def school_rail(k, f, upper):
    enamel = f.paint("enamel", 0xF4F1ED, .28)
    metal = f.steel("socket", 0x999693, .4, .45)
    post_top = lambda x: min(19.45, 10.7 + (x+12+24*upper)*.41)
    for x, foot in ([(-3, 16.45)] if upper else [(-10, 3.3), (1.3, 8.2), (9.5, 11)]):
        h = post_top(x)
        k.lathe([(0, foot), (1.35, foot), (1.35, foot+.45), (.94, foot+.65),
                 (.94, h-.65), (1.1, h-.5), (1.1, h), (0, h)],
                lambda i: metal if i < 3 else enamel, (x, 0), 8)
        z = min(h+.32, UP-.95)
        k.lathe([(0, z-.94), (1.19, z-.61), (1.59, z), (1.18, z+.67), (0, z+.94)],
                enamel, (x, 0), 10)
    for offset, width in ((.84, 1.24), (3.05, .77)):
        rings = []
        for x in ((-12, -3) if upper else (-10, 9.5, 12)):
            h = post_top(x) - offset
            rings.append([(x, width*cos(a), h+width*sin(a)/TALL) for a in (j*pi/4 for j in range(8))])
        k.loft(rings, enamel)


def stairs(k, f, stage, upper, rail=False):
    if stage:
        tread = f.felt("carpet", 0x41304E)
        riser = f.felt("riser", 0x241731)
        lip = f.paint("binding", 0xC67A30, .44)
        sides = [f.felt("skirt", 0x372842), f.wood("skirting", 0x271613, "z")]
        stone = f.paint("stone", 0x67574C, .73, custom=veined(0xB0997D, .8), vary=(0x251C14, .85, .45))
        heights = (13, 15.5, 18, UP) if upper else (3, 5.5, 8, 10.5)
    else:
        tread = f.wood("tread", 0x72412E, "y", .7, .55, vary=(0x481929, .65, .36))
        riser = f.wood("riser", 0x502732, "y")
        lip = f.wood("nosing", 0xB17A47, "y")
        sides = [f.wood("oak", 0xAB6D38), f.paint("skirt", 0x3B382F, .7)]
        stone = f.paint("stone", 0x8A887E, .48, custom=veined(0xD8CDCB, .95), vary=(0x2D351C, .95, .35))
        heights = (14, 16.5, 18.9, UP) if upper else (3.4, 6, 8.5, 11.3)
    foot = 1.55 if stage else 1.78
    join = 10.5 if stage else 11.3
    # Draw the walk and two edge strips with the same section. The stage
    # has a binding down the sides, the school a pale lip across the nose.
    profile = [(-12, .25 if upper and not stage else foot)]
    materials = []

    def to(x, z, body, edge=None):
        profile.append((x, z))
        materials.append((body, edge or body))

    if upper:
        to(-12, join, stone)
    for i, z in enumerate(heights):
        x = -12 + i*6
        to(x, z-.52, riser, lip if stage else riser)
        to(x, z-.08, tread if stage else lip, lip)
        to(x+.14, z, tread if stage else lip, lip)
        to(x+.72, z, tread if stage else lip, lip)
        to(x+6, z, tread, lip if stage else tread)
    # The cut stone faces continue into the floor below the wooden skirt.
    if not stage:
        to(12, 1.65 if upper else .25, stone)
        to(11, foot, stone)
    else:
        to(12, foot, stone)
    if upper and not stage:
        to(-11, foot, sides[1])
    to(*profile[0], sides[1])
    with k.part():
        for (x, z), (X, Z), (ink, edge) in zip(profile, profile[1:], materials):
            for a, b, m in ((-12, -10, edge), (-10, 10, ink), (10, 12, edge)):
                k.face([(x, a, z), (x, b, z), (X, b, Z), (X, a, Z)],
                       ((x+X)/2 + Z-z, 0, (z+Z)/2 + x-X), m)
        for y, ink in zip((-12, 12), sides):
            k.face([(x, y, z) for x, z in profile[:-1]], (0, 0, 4), ink)
    if rail:
        school_rail(k, f, upper)


model("school-steps-low", "04F174 04F177 04F181 04F183", stairs, False, False)
model("school-steps-high", "04F176 04F179 04F180 04F182", stairs, False, True)
model("school-steps-rail-low", "04F162 04F165 04F170 04F173", stairs, False, False, True)
model("school-steps-rail-high", "04F164 04F167 04F169 04F172", stairs, False, True, True)
model("stage-steps-low", "36F118 36F120 36F122", stairs, True, False)
model("stage-steps-high", "36F119 36F121 36F123", stairs, True, True)


# Senate seating. At a diagonal, one half of the tile is the landing of
# the course below. The three tall ends beside the seats rise a full storey.
def seating(k, f, course, reverse=False):
    stone = f.paint("seat", 0xAD9EAA, .4, custom=marble(.38), vary=(0x83898C, .45, .25))
    light = f.paint("front", 0xC4BCB4, .48, custom=marble(.6))
    dark = f.paint("flank", 0x67696C, .52, custom=veined(0x8E8889, .4))
    levels = (1.45, 6, 11, 16, UP) if reverse else (1.45, 6, 10, 15, UP)
    low = levels[course] if course < 4 else levels[0]
    high = levels[course+1] if course < 4 else UP
    bottom = ((0, 5.1, 10.1, 15) if reverse else (0, 4.1, 9.3, 14.35, 0))[course]
    # Two triangles share their diagonal. Only its exposed part has a face.
    a, b, c, d = corners(12, 12)
    with k.part():
        for triangle, z in (((a, b, d), high), ((d, b, c), low)):
            k.face([(*p, z) for p in triangle], (0, 0, bottom), stone)
        k.face([(*p, bottom) for p in (a, b, c, d)], (0, 0, high), dark)
        for p, q, z, ink in ((a, b, high, light if reverse else dark), (b, c, low, dark),
                             (c, d, low, light), (d, a, high, dark if reverse else light)):
            k.face([(*p, bottom), (*q, bottom), (*q, z), (*p, z)], (0, 0, low), ink)
        k.face([(*b, low), (*d, low), (*d, high), (*b, high)], (*a, low), light)


for i, tags in enumerate(("01F43 01F47 01F51", "01F44 01F48 01F52",
                          "01F45 01F49 01F53", "01F46 01F50 01F54", "01F36 01F38 01F39")):
    model(f"senate-seat-{i+1}", tags, seating, i)
    if i < 4:
        model(f"senate-seat-back-{i+1}", f"01F{55+i}", seating, i, True)


def parapet(k, f, end):
    cap = f.paint("coping", 0xB49E93, .35, custom=marble(.5))
    pale = f.paint("pale", 0xC4C0BD, .46, custom=marble(.46))
    grey = f.paint("grey", 0x747071, .46, custom=veined(0xA49D98))
    outline = [(-12, .95), (-12, 7.15)]
    if end:
        outline += [(-1.5, 7.15), (-.4, 7), (.6, 6.6), (7.55, 1.1), (7.55, .95)]
    else:
        outline += [(12, 7.15), (12, .95)]
    with k.part():
        for y, ink in ((-2, grey), (2, pale)):
            k.face([(x, y, z) for x, z in outline], (0, 0, 3), ink)
        for i, ((x, z), (X, Z)) in enumerate(zip(outline, outline[1:] + outline[:1])):
            k.face([(x, -2, z), (x, 2, z), (X, 2, Z), (X, -2, Z)], (0, 0, 3),
                   cap if 0 < i < len(outline)-2 else pale)


model("senate-parapet", "01L7 01R8", parapet, False)
model("senate-parapet-end", "01L8 01L10 01R9 01R10", parapet, True)


# Stage parapets. The wide cap crosses the floor cut, leaving a small
# triangle on the full-height panel below it.
def stage_wall(k, f, light, part):
    facing = f.paint("panel", 0x53485B if light else 0x241F22, .64,
                     vary=(0x716453 if light else 0x150E0A, .65, .47))
    rail = f.paint("rail", 0xC6A06B if light else 0x756458, .42, wear=(0xE5B874, .45))
    trim = f.paint("rim", 0xD8AA68, .36, metal=.22)

    def panel(poly):
        slab(k, poly, .85, facing)

    def cap(poly):
        k.prism(poly, "y", -1.3, 1.3, lambda i, j: trim if j == 0 else rail)

    if part in ("level", "stop"):
        x = 12 if part == "level" else -10.1
        panel([(-12, 2), (x, 2), (x, 7.75), (-12, 7.75)])
        cap([(-12, 12.25), (x, 12.25), (x, 7.75), (-12, 7.75)])
    elif part == "foot":
        # The cap crosses the floor cut at the joint with the slope.
        panel([(-12, 0), (2.4, 0), (-12, 6.75)])
        cap([(-12, 11.25), (12, 0), (2.4, 0), (-12, 6.75)])
    elif part == "high":
        panel([(-12, 2.2), (12, 2.2), (12, 15.5), (2.4, UP), (-12, UP)])
        cap([(2.4, UP), (12, UP), (12, 15.5)])
    else:
        post_top = lerp(15.5, 7.75, 17.5/24)
        cap([(-12, UP), (12, 12.25), (12, 7.75), (-12, 15.5)])
        panel([(-12, 2.2), (5.5, 2.2), (5.5, post_top), (-12, 15.5)])
        cap([(5.5, post_top), (12, 7.75), (12, 2.2), (5.5, 2.2)])


for side, light, tags in (("shade", False, ("36L63", "36L66 36L61", "36L71", "36L64 36L65")),
                          ("light", True, ("36R59", "36R61", "36R67", "36R63"))):
    for piece, covers in zip(("level", "foot", "high", "slope"), tags):
        model(f"stage-wall-{side}-{piece}", covers, stage_wall, light, piece)
model("stage-wall-stop", "36L72", stage_wall, False, "stop")


# Port doorways. Each half has one recessed leaf. Only the first half
# carries the battered return, including its horizontal warning stripe.
def port(k, f, left, wing):
    shell = f.paint("shell", 0x595B5A if left else 0xC2C0BE, .51, vary=(0x898989, .24, .6))
    end = f.paint("end", 0xC6C5C3 if left else 0x4B4949, .55)
    frame = f.paint("frame", 0x97938B, .38)
    leaf = f.paint("door", 0x663919 if left else 0xD29723, .47, vary=(0x50331E, .23, .45))
    stripe = f.paint("band", 0xD39724 if left else 0x6C4024)
    seal = f.dark("seal", 0x291F19)
    # A local length from 0 to 24 and depth measured into the tile.
    with k.within(lambda p: (p[1]-12, p[0]-12, p[2]) if left else (p[0]-12, p[1]-12, p[2])):
        with k.at((0 if wing else 24, 0), scale=(1 if wing else -1, 1, 1)):
            k.block((0, 0, .2), (24, 3, UP), lambda i, j: end if j in (1, 3, -1) else shell)
            # The raised surround and narrow joint between sliding leaves.
            k.block((11.5, 3, .2), (24, 3.15, 16.7), seal)
            k.block((12, 3.15, .2), (23.85, 3.36, 16.2), leaf)
            k.block((11.45, 3.14, .2), (12.2, 3.66, 16.85), frame)
            k.block((12.2, 3.12, 16.18), (24, 3.65, 16.85), frame)
            k.block((18.5, 3.34, .25), (19, 3.51, 16.17), seal)
            k.block((19, 3.34, .25), (22, 3.55, 16.17), shell)
            k.block((22, 3.34, .25), (22.7, 3.62, 16.17), frame)
        if wing:
            reach = lambda z: 24 - (z-.2)*.65
            for a, b, ink in ((.2, 7.6, end), (7.6, 10.9, stripe), (10.9, UP, end)):
                k.prism([(3, a), (reach(a), a), (reach(b), b), (3, b)], "x", 0, 2.95,
                        lambda i, j: shell if j == 1 else ink)


model("port-entry-left", "08L41", port, True, True)
model("port-entry-right", "08R37", port, False, True)
model("port-entry-left-leaf", "08L43", port, True, False)
model("port-entry-right-leaf", "08R39", port, False, False)


# Exposed brickwork at the crash sites. Alternate half-bonds, and leave
# the top of each broken course uneven.
def brickwork(k, f, grey, low):
    colors = (0x433D35, 0x575141, 0x3E392B, 0x6D5A41) if grey else (0x915938, 0x996E4E, 0x885336, 0x71534B)
    bricks = [f.paint(f"brick{i}", c, .83, vary=(0x2B211B, .55, .64), wear=(0xA49B88, .68)) for i, c in enumerate(colors)]
    mortar = f.paint("mortar", 0x34312E if grey else 0x69544B, .94)
    chip = f.paint("chip", 0x8D8171, .88, vary=(0x57402B, .7, .75))
    if grey:
        heights = (5.4, 5.45, 4.9, 7.4, 11.7, 10.8) if low else (10, 10.6, 13.1, 16.5, UP, UP)
    else:
        heights = (3.7, 5.3, 5.5, 3.4, 2.8, 2.95) if low else (13, 15.5, 16, 14.4, 12.7, 12)
    foot = (1 if low else 2.85) if grey else (0 if low else 2)
    for row in range(8):
        z = foot + row*2.55
        for j in range(-(row%2), 6, 2):
            a, b = max(j, 0), min(j+2, 6)
            x, X = a*4-12, b*4-12
            if grey and row:
                x = max(-8, x)
                if X <= x:
                    continue
            # A short toe meets the next piece even where the top is gone.
            if grey and not row and low and a == 0:
                k.block((-12, -.87, z), (-8, .87, z+2.45), mortar)
                x = -8
            h = min(z+2.55, sum(heights[a:b])/(b-a))
            if h-z < .42:
                continue
            brick = bricks[(row*3 + j//2) % 4]
            depth = 1.37 + .07*((j+row*2) % 4)
            k.block((x, -1.21, z), (X, 1.21, h-.32), mortar)
            cut = h+.5 > min(heights[a:b])
            k.molding(rect((x+.07, -depth), (X-.07, depth), .18),
                      [(.13, z+.04), (0, z+.14), (0, h-.28), (.25 if cut else .12, h-.04)],
                      lambda i: chip if cut and i == 2 else brick, top=chip if cut else brick, bottom=brick)


model("broken-brick-ochre", "52R36", brickwork, False, False)
model("broken-brick-ochre-low", "52R37", brickwork, False, True)
model("broken-brick-grey", "58L41", brickwork, True, False)
model("broken-brick-grey-low", "58L42", brickwork, True, True)


# The cut ends in the Offices occupy only the first two units of a wall.
# L92 goes above L93, and the short post finishes the low partitions.
def office_post(k, f, high):
    bronze = f.paint("bronze", 0x895E3F, .48, metal=.14, custom=brass_leaf(False))
    gold = f.paint("gold", 0xDBB879, .42, metal=.16, custom=brass_leaf(True))
    rim = f.paint("rim", 0x942B23, .42)
    h = UP if high else 8.5
    k.block((-1, -1, 0), (1, 1, h-.65), lambda i, j: bronze if j in (1, 3) else gold)
    k.molding(rect((-1.1, -1.1), (1.1, 1.1), .12),
              [(.1, h-.65), (0, h-.54), (0, h-.1), (.1, h)], rim, top=rim)


model("office-bronze-rail", "06L107", office, False, 2, 8.5, 8.5)
model("office-partition-post", "06L92 06L93", office_post, True)
model("office-partition-post-low", "06L91 06L157", office_post, False)
