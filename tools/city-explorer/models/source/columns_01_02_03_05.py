"""Columns, piers, poles and posts that carry the storeys of human buildings.

The maps stack one tile of a column on another, up to eight storeys high, and place
3,200 of them. So a tile is a plain shaft of few triangles that ends on the storey's
edge, with the same outline and the same paint at both ends. Streaks run the full height
without a change, and blotches fade out before the edge, so that no joint shows.

The sprites show two sides. Every shaft looks the same after a quarter turn, so the far
sides carry on the material and none of them is the black of a painted shadow.

A shaft has no underside: it stands on a floor or on its own next tile."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A tile ends below 20, where the next one begins.
UP = 19.99


def quarters(points):
    """Repeat the outline of one side for all four, a quarter turn each."""
    out = []
    for _ in range(4):
        out += points
        points = [(-y, x) for x, y in points]
    return out


def at(outline, z):
    return [(x, y, z) for x, y in outline]


def shaft(k, rings, ink, top):
    """Counterclockwise rings from the foot up, closed at the top. A ledge has to rise a
    little. Each face turns away from its own edge, as a groove's walls face each other."""
    n = len(rings[0])
    with k.part():
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for j in range(n):
                p, q = a[j], a[(j + 1) % n]
                band = [p, q, b[(j + 1) % n], b[j]]
                x, y, z = (sum(v[axis] for v in band) / 4 for axis in range(3))
                k.face(band, (x - (q[1] - p[1]) * 0.01, y + (q[0] - p[0]) * 0.01, z), ink(i, j) if callable(ink) else ink)
    k.face(rings[-1], (0, 0, 0), top)


# ----------------------------------------------------------------- paint


def spots(n, scale, lo=0.4, hi=0.66, detail=3):
    """Blotches that fade out towards both ends of a storey."""
    z = n.math("DIVIDE", n.new("SeparateXYZ", {0: n.pos}).outputs[2], TALL)
    end = n.math("MULTIPLY", n.ramp(z, 0.2, 3), n.math("SUBTRACT", 1.0, n.ramp(z, 17, 19.8)))
    return n.math("MULTIPLY", n.ramp(n.noise(scale, detail), lo, hi), end)


def streaks(n, scale, lo=0.38, hi=0.64, detail=2):
    """Stripes along the shaft, the same at every height."""
    return n.ramp(n.noise(scale, detail, n.scaled((1, 1, 0))), lo, hi)


def worn(streak, spot, fine=1.1, coarse=0.35, amount=0.45):
    """Paint for a shaft: streaks in one color and blotches in another."""
    def make(n, c, r):
        s, b = streaks(n, fine), spots(n, coarse)
        c = n.mix(n.math("MULTIPLY", s, amount), c, rgb(streak))
        c = n.mix(n.math("MULTIPLY", b, amount), c, rgb(spot))
        return c, n.math("ADD", r, n.math("MULTIPLY", b, 0.12)), None
    return make


def sides(n):
    """Distance along a side from its middle, and height in map steps."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    return n.math("MINIMUM", n.math("ABSOLUTE", x), n.math("ABSOLUTE", y)), n.math("DIVIDE", z, TALL)


def line(n, value, middle, half, soft=0.15):
    """1 where the value is near the middle and 0 elsewhere."""
    return n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", value, middle)), half, half + soft))


# --------------------------------------------------- pillars with four arms


def cross(reach, half, inner):
    """Four arms with a small square step in each corner between them."""
    return quarters([(reach, -half), (reach, half), (inner, half), (inner, inner), (half, inner)])


def steel_pillar(name, dark, light, foot=False):
    """Of the two walls in a corner one is bright and one dark, as on polished steel."""
    def build():
        k, f = Plan("pillar"), Finish(name, bevel=0)
        steel = f.steel("shaft", 0xA3B3BB, 0.4, 0.2, custom=worn(0x8C98AC, 0xB4BCB6, amount=0.35))
        groove = f.steel("groove", dark, 0.32, 0.2)
        lid = f.steel("lid", 0x868AA0, 0.55, 0.15)
        walls = lambda bright, deep: lambda _, side: deep if side % 5 in (2, 4) else bright
        plan = cross(9, 3.25, 5.75)
        low = 9.3 if foot else 0
        shaft(k, [at(plan, low), at(plan, UP)], walls(steel, groove), lid)
        if foot:
            block = f.steel("foot", light, 0.45, 0.15, custom=worn(0xA2AEAE, 0xD0D4D0, amount=0.4))
            shade = f.steel("foot-groove", 0x3A4246, 0.45, 0.25)
            weld = f.steel("weld", 0xD7DBDB, 0.3, 0.3, custom=beads)
            wide, narrow = cross(11.95, 6.3, 7.4), cross(10.25, 4.75, 6.6)
            k.loft([at(wide, 0), at(wide, 2.4), at(narrow, 8.6)], walls(block, shade), caps=False)
            k.loft([at(narrow, 8.6), at(cross(10.05, 4.55, 6.5), 9.1), at(plan, low)], weld, caps=False)
        k.done(512, occlusion=2.0, margin=4)
    return build


def beads(n, c, r):
    """A row of weld beads along edges that run along x or y."""
    x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
    step = n.math("FRACT", n.math("ADD", n.math("DIVIDE", n.math("ADD", x, y), 1.6), 100))
    bead = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", step, 0.5)), 0.2, 0.42))
    return n.mix(bead, rgb(0x717986), c), r, (bead, 0.2)


def blue_pillar():
    """Four broad arms with eased edges, in veined blue stone."""
    k, f = Plan("pillar"), Finish("blue-stone-pillar", bevel=0)

    def stone(n, c, r):
        c = n.mix(n.math("MULTIPLY", streaks(n, 0.8), 0.6), c, rgb(0x516979))
        c = n.mix(n.math("MULTIPLY", streaks(n, 1.3, 0.47, 0.6), 0.75), c, rgb(0x93A6B8))
        return n.mix(n.math("MULTIPLY", spots(n, 0.9), 0.4), c, rgb(0x59829A)), r, None

    face, edge = f.paint("stone", 0x5676B4, 0.4, custom=stone), f.paint("edge", 0xA0B4CC, 0.35, custom=worn(0x758ECF, 0x59829A))
    deep = f.paint("corner", 0x2F6288, 0.45, custom=worn(0x206171, 0x305D92))
    # The end of an arm, an eased edge, two walls that meet in the corner, and the next edge.
    plan = quarters([(9.9, -3.9), (9.9, 3.9), (9.2, 4.7), (4.7, 4.7), (4.7, 9.2)])
    inks = (face, edge, deep, deep, edge)
    shaft(k, [at(plan, 0), at(plan, UP)], lambda _, side: inks[side % 5], f.paint("lid", 0x4D69A6, 0.5, custom=worn(0x516979, 0x516979)))
    k.done(512, occlusion=2.0, margin=4)


# ---------------------------------------------------------- fluted columns

FLUTES = 20


def fluted(ridge=10.1, valley=9.2):
    ring = [(ridge if i % 2 else valley, i * TAU / FLUTES / 2) for i in range(2 * FLUTES)]
    return [(r * cos(a), r * sin(a)) for r, a in ring]


def patina(n, c, r):
    """Grey-green bronze, bright on the ridges and dark in the flutes, with gilt left in places."""
    x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
    c = n.mix(n.math("MULTIPLY", streaks(n, 0.9, 0.42, 0.56), 0.85), c, rgb(0x9A9250))
    c = n.mix(n.math("MULTIPLY", spots(n, 1.3, 0.47, 0.57), 0.7), c, rgb(0xA6A85E))
    c = n.mix(n.math("MULTIPLY", n.ramp(far, 9.7, 10.05), 0.65), c, rgb(0xAECDB6))
    c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 9.25, 9.6)), 0.7), c, rgb(0x414941))
    return c, r, None


def gilt_lid(n, c, r):
    x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
    gilt = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 5, 8)), n.ramp(n.noise(0.9, 3), 0.35, 0.6))
    return n.mix(n.math("MULTIPLY", gilt, 0.7), c, rgb(0x929A61)), r, None


def fluted_column(name, foot=False):
    def build():
        k, f = Plan("column"), Finish(name, bevel=0)
        bronze, lid = f.paint("bronze", 0x949F92, 0.42, custom=patina), f.paint("lid", 0x8A968E, 0.5, custom=gilt_lid)
        shaft(k, [at(fluted(), 9.2 if foot else 0), at(fluted(), UP)], bronze, lid)
        if foot:
            stone = f.paint("stone", 0x8C827C, 0.6, custom=worn(0x716D59, 0x8E8A82, 0.7, 0.5))
            slab = f.paint("slab", 0xA296A2, 0.6, custom=worn(0x8E8E8E, 0xB6B2AE, 0.5, 0.6, 0.4))
            joint = f.dark("joint", 0x33343A)
            eight = lambda r: [(r / cos(pi / 8) * cos((i + 0.5) * TAU / 8), r / cos(pi / 8) * sin((i + 0.5) * TAU / 8)) for i in range(8)]
            drum = [(11.4, 2.7), (11.4, 5.7), (10.9, 5.8), (10.9, 6.1), (10.9, 8.8), (10.2, 9.4)]
            inks = (stone, joint, joint, stone, stone)
            k.loft([at(eight(r), z) for r, z in drum], lambda band, _: inks[band], caps=False)
            # The flutes rise from a level ledge. It lies a hair higher than the drum's edge.
            k.face(at(eight(10.2), 9.4), (0, 0, 0), stone)
            square = [(-E, -E), (E, -E), (E, E), (-E, E)]
            shaft(k, [at(square, 0), at(square, 2.9)], slab, slab)
        k.done(512, occlusion=2.5, margin=4)
    return build


# ------------------------------------------------------------ slender poles


def pole(name, radius, look, lid):
    """A round pole. Its lid is only seen where a storey is cut open."""
    def build():
        k, f = Plan("pole"), Finish(name, bevel=0)
        ring = [(radius * cos((i + 0.5) * TAU / 10), radius * sin((i + 0.5) * TAU / 10)) for i in range(10)]
        shaft(k, [at(ring, 0), at(ring, UP)], look(f), f.paint("lid", lid, 0.5))
        k.done(256, occlusion=1.5, margin=4)
    return build


def chrome(f):
    """Bands of light and dark, as polished steel mirrors a room."""
    def bands(n, c, r):
        x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
        turn = n.math("FRACT", n.math("ADD", n.math("DIVIDE", n.math("ARCTAN2", y, x), TAU / 4), 10))
        c = n.mix(line(n, turn, 0.2, 0.05, 0.08), c, rgb(0x74747C))
        return n.mix(line(n, turn, 0.62, 0.12, 0.14), c, rgb(0xAEB4B4)), r, None
    return f.new("chrome.trim", 0xEDEFEF, 0.26, 0.25, custom=bands)


def painted(color, streak, spot, amount):
    return lambda f: f.paint("coat", color, 0.42, custom=worn(streak, spot, 0.9, 0.55, amount))


# ------------------------------------------------------ masts, piers, posts


# The storeys above and below, 05F13 and 01F16, carry the same rhythm on.
PITCH = 20 / 3.5
COLLAR = 2
BOX = PITCH - COLLAR
FIRST = 4.0


def box_mast():
    """Concrete boxes between wider dark collars, seven of each in two storeys."""
    def concrete(n, c, r):
        along, z = sides(n)
        # A square window in the middle of each box.
        level = n.math("FRACT", n.math("DIVIDE", n.math("SUBTRACT", z, FIRST - BOX / 2 - PITCH / 2), PITCH))
        off = n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", level, 0.5)), PITCH * TALL)
        near = n.math("MAXIMUM", along, off)
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.9, 3), 0.4, 0.65), 0.35), c, rgb(0xBAC0BA))
        hole = n.math("SUBTRACT", 1.0, n.ramp(near, 1.1, 1.3))
        rim = n.math("SUBTRACT", 1.0, n.ramp(near, 1.45, 1.8))
        c = n.mix(n.math("MULTIPLY", rim, 0.6), c, rgb(0x7D7979))
        return n.mix(hole, c, rgb(0x26282A)), r, (n.math("SUBTRACT", 1.0, hole), 0.3)

    k, f = Plan("mast"), Finish("box-mast", bevel=0)
    pale, dark = f.paint("box", 0xD6D6D2, 0.7, custom=concrete), f.dark("collar", 0x565654, 0.7, vary=(0x6A6664, 0.8, 0.5))
    steps, inks = [(1, 0)], []
    for i in range(3):
        z = FIRST + i * PITCH
        steps += [(1, z), (0, z), (0, z + COLLAR), (1, z + COLLAR)]
        inks += [pale, dark, dark, dark]
    steps.append((1, UP))
    k.molding(corners(4.5, 4.5), steps, lambda band: (inks + [pale])[band], top=f.paint("lid", 0xACACAC, 0.7))
    k.done(256, occlusion=2.0, margin=4)


def grooved(half, slot=0.6, depth=0.7):
    """A square with a groove down the middle of each side."""
    return quarters([(half, -half), (half, -slot), (half - depth, -slot), (half - depth, slot), (half, slot)])


def timber_post(name, foot=False):
    def oak(n, c, r):
        grain = n.noise(1.0, 3, n.scaled((1.6, 1.6, 0)), 0.65)
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.42, 0.64), 0.6), c, rgb(0x955F3E))
        c = n.mix(n.math("MULTIPLY", spots(n, 0.7, 0.48, 0.58), 0.5), c, rgb(0xCDBF9C))
        if foot:
            # Damp has climbed the wood, higher in some places.
            _, z = sides(n)
            wet = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.45, 3), 0.5), 11))
            c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(wet, 6, 8.5)), 0.75), c, rgb(0x7E4E2E))
        return c, n.math("ADD", r, n.math("MULTIPLY", grain, 0.15)), (grain, 0.05)

    def build():
        k, f = Plan("post"), Finish(name, bevel=0)
        wood, slot = f.new("oak.paint", 0xC4946A, 0.62, custom=oak), f.dark("slot", 0x5E4430, 0.75)
        lid = f.new("end.paint", 0xA8957C, 0.7, custom=worn(0x8A7058, 0xAEAE9A, 0.9, 0.8))
        rings = [at(grooved(4.25), z) for z in ((4.6, UP) if foot else (0, UP))]
        if foot:
            rings = [at(grooved(5.25, 0.6, 0.2), 0), at(grooved(5.15, 0.6, 0.2), 1.8), at(grooved(4.65, 0.6, 0.3), 3.4), *rings]
        shaft(k, rings, lambda _, side: slot if side % 5 in (1, 2, 3) else wood, lid)
        k.done(512, occlusion=1.5, margin=4)
    return build


def sandstone(n, c, r):
    along, _ = sides(n)
    c = n.mix(n.math("MULTIPLY", streaks(n, 0.7), 0.3), c, rgb(0xC4A482))
    c = n.mix(n.math("MULTIPLY", spots(n, 1.6, 0.52, 0.62), 0.4), c, rgb(0xE0CDB6))
    groove = line(n, along, 2.6, 0.28, 0.25)
    return n.mix(n.math("MULTIPLY", groove, 0.2), c, rgb(0x9A8470)), r, (n.math("SUBTRACT", 1.0, groove), 0.04)


def arches(n, c, r):
    """Two pointed moldings on each side, one inside the other, that spring from the foot."""
    c, r, _ = sandstone(n, c, r)
    along, z = sides(n)
    height = None
    for width, spring, rise in ((4.7, 9.5, 7.5), (2.5, 5.5, 6.5)):
        over = n.math("DIVIDE", n.math("MAXIMUM", n.math("SUBTRACT", z, spring), 0.0), rise)
        far = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("DIVIDE", along, width), 2.0), n.math("MULTIPLY", over, over)))
        c = n.mix(n.math("MULTIPLY", line(n, far, 1.03, 0.03, 0.06), 0.8), c, rgb(0x6D5541))
        c = n.mix(n.math("MULTIPLY", line(n, far, 0.92, 0.03, 0.05), 0.7), c, rgb(0xDBC7B0))
        step = n.math("SUBTRACT", 1.0, n.ramp(far, 0.94, 1.02))
        height = step if height is None else n.math("ADD", height, step)
    return c, r, (height, 0.35)


def pier(name, arched=False):
    """Square above. An arched foot swells into a round one, with its corners in the same place."""
    half = 5.75

    def ring(z, roundness):
        out = []
        for i in range(16 if arched else 4):
            a = (i + (0 if arched else 0.5)) * TAU / (16 if arched else 4)
            square = half / max(abs(cos(a)), abs(sin(a)))
            r = lerp(square, half * math.sqrt(2) * 0.97, roundness)
            out.append((r * cos(a), r * sin(a), z))
        return out

    def build():
        k, f = Plan("pier"), Finish(name, bevel=0)
        stone = f.paint("stone", 0xE2B684, 0.7, custom=arches if arched else sandstone)
        lid = f.paint("lid", 0xBAA28A, 0.7, custom=worn(0xAA9A86, 0xBAA28A, 0.5, 0.5, 0.5))
        rings = [ring(0, 1), ring(7, 0.85), ring(12, 0.4), ring(17, 0), ring(UP, 0)] if arched else [ring(0, 0), ring(UP, 0)]
        shaft(k, rings, stone, lid)
        k.done(512, occlusion=2.0, margin=4)
    return build


def tiled_pier():
    """White stone tiles on all four sides, three across and eight up in a storey."""
    def tiles(n, c, r):
        along, z = sides(n)
        across = n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", n.math("ADD", along, 2.0), 4.0)), 0.5)), 4.0)
        up = n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", z, 2.5)), 0.5)), 2.5 * TALL)
        tile = n.math("SUBTRACT", 1.0, n.ramp(n.math("MAXIMUM", across, up), 1.25, 1.6))
        joint = n.mix(n.ramp(n.noise(0.6, 3), 0.4, 0.6), rgb(0xA8A29C), rgb(0xC9B6A5))
        return n.mix(tile, joint, c), r, (tile, 0.35)

    k, f = Plan("pier"), Finish("tiled-pier", bevel=0)
    lid = f.paint("lid", 0xC7BDB2, 0.6, custom=worn(0xDBC7B6, 0xB6B2AE, 0.6, 0.5, 0.8))
    square = corners(5.95, 5.95)
    shaft(k, [at(square, 0), at(square, UP)], f.paint("tiles", 0xF6ECDC, 0.4, custom=tiles), lid)
    k.done(512, occlusion=2.0, margin=4)


FAR = "both far sides"
MODELS = {name: entry(build, tags, FAR) for name, build, tags in (
    ("steel-pillar", steel_pillar("steel-pillar", 0x2A2C30, 0xBBC7C7), "02F86 05F105"),
    ("steel-pillar-foot", steel_pillar("steel-pillar-foot", 0x2A2C30, 0xBBC7C7, True), "02F87 05F106"),
    ("green-steel-pillar", steel_pillar("green-steel-pillar", 0x0F4028, 0xB8C8D0), "21F109"),
    ("green-steel-pillar-foot", steel_pillar("green-steel-pillar-foot", 0x0F4028, 0xB8C8D0, True), "21F110"),
    ("bronze-column", fluted_column("bronze-column"), "01F62"),
    ("bronze-column-foot", fluted_column("bronze-column-foot", True), "01F61"),
    ("chrome-pole", pole("chrome-pole", 2.85, chrome, 0x383838), "01F63 15F1"),
    ("yellow-pole", pole("yellow-pole", 2.85, painted(0xE8BC4E, 0xF4DA62, 0xD39A78, 0.45), 0xCFAA5D), "23F225"),
    ("brown-pole", pole("brown-pole", 2.85, painted(0xA9724C, 0x9A6442, 0xBA8462, 0.5), 0x966949), "23F226"),
    ("box-mast", box_mast, "03F34"),
    ("blue-stone-pillar", blue_pillar, "01F93"),
    ("sandstone-pier", pier("sandstone-pier"), "01F143 15F73"),
    ("sandstone-pier-arched", pier("sandstone-pier-arched", True), "01F142 15F72"),
    ("tiled-pier", tiled_pier, "01F193"),
    ("timber-post", timber_post("timber-post"), "02F45 23F110"),
    ("timber-post-foot", timber_post("timber-post-foot", True), "02F44 23F109"),
)}
