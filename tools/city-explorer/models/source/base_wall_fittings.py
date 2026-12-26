"""What hangs on the dark walls of the X-COM base, and the cage of rods that
fences off its rooms. Drawn in map units from the corner of the tile: a right
wall lies along x with its face at y = 3, a left wall along y with its face at
x = 3, and the storey starts at z = 0."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

FACE = 3
WALL = 0x272D2C


def backing(name):
    """The bare wall between the fittings, as mottled as the painted walls beside it."""
    def mottled(n, c, r):
        streaks = n.noise(1.0, 3, n.scaled((0.9, 0.9, 0.35)), 0.6)
        return n.mix(n.math("MULTIPLY", n.ramp(streaks, 0.42, 0.6), 0.6), c, rgb(0x343534)), r, None
    material(name, WALL, 0.72, 0.05, custom=mottled, bevel=0)


def fitting(tags, draw, look, guesses=(), crease=34, size=512):
    def make(model):
        def build():
            coats(model, look)
            inks = {ink: f"{model}.{ink}.{slot}" for ink, (slot, *_) in look.items()}
            inks["wall"] = f"{model}.wall.plate"
            backing(inks["wall"])
            k = Canvas(model, crease=crease)
            plain = k.f
            k.f = lambda ids, ink, smooth=True: plain(ids, inks[ink], smooth)
            draw(k)
            bake([k.object()], size, occlusion=2.6, margin=8)
        return build
    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags.split(), "inferred": list(guesses)}


def bare(k):
    """Covers the painted fitting, which would show beside the real one."""
    k.slab((0, 2, 1), (24, FACE + 0.12, 19.98), "wall")


def relief(k, outline, q, Q, ink, ease=0.0):
    """A convex outline of (x, z) that stands from q to Q off a right wall."""
    x, z = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
    rings = [[(a, FACE + q, b) for a, b in outline]]
    if ease:
        rings.append([(a, FACE + Q - ease, b) for a, b in outline])
    grow = 1 - ease / 8
    rings.append([(x + (a - x) * grow, FACE + Q, z + (b - z) * grow) for a, b in outline])
    k.loft(rings, ink)


def sheet(k, outline, x, X, ink):
    """A convex outline of (y, z) in the plane of a left wall."""
    k.loft([[(a, y, z) for y, z in outline] for a in (x, X)], ink)


# ------------------------------------------------------------- right walls


def louvre(k):
    """A ribbed hood that leans out from the ceiling, over a pipe with brass collars."""
    bare(k)
    top, low = (19.95, 1.4), (13.0, 4.9)

    def ring(at, x, X, out, ease=0.0):
        z, p = at
        return [(x, FACE, z), (X, FACE, z), (X, FACE + p + out - ease, z), (X - ease, FACE + p + out, z), (x + ease, FACE + p + out, z), (x, FACE + p + out - ease, z)]

    k.loft([ring(top, 0, 24, -0.7), ring(low, 0, 24, -0.7)], "shade")
    for i in range(4):
        x = 2.2 + 6 * i
        k.loft([ring(top, x - 1.55, x + 1.55, 0.25, 0.6), ring(low, x - 1.55, x + 1.55, 0.25, 0.6)], "rib")
    # One groove in each tile has rusted.
    k.face([(22.2, FACE + 0.75, 19.9), (23.6, FACE + 0.75, 19.9), (23.6, FACE + 4.25, 13.05), (22.2, FACE + 4.25, 13.05)], (23, FACE, 14), "rust")
    k.slab((0, FACE, 9.6), (24, FACE + 0.6, 10.2), "shade")
    k.rod((0, FACE + 1.7, 3.5), (24, FACE + 1.7, 3.5), 1.1, "pipe", 8)
    for i in range(4):
        x = 2.8 + 6 * i
        k.turned((x - 1.3, FACE + 1.7, 3.5), (x + 1.3, FACE + 1.7, 3.5), [(1.1, 0), (1.55, 0.3), (1.55, 2.3), (1.1, 2.6)], "brass", 8)


def drops(k):
    """Four thin pipes that bend out from under a ledge and hang before the wall."""
    bare(k)
    k.slab((0, FACE, 17.9), (24, FACE + 1.9, 19.97), "ledge")
    for x, low, ink in ((3, 11.6, "rust"), (9, 12.2, "brass"), (15, 9, "brass"), (21, 8.8, "rust")):
        k.slab((x - 1.4, FACE, low - 1), (x + 1.4, FACE + 0.5, 17.9), "ledge")
        k.hose([(x, FACE + 0.6, 18.6), (x, FACE + 2.1, 18.4), (x, FACE + 2.6, 17.5), (x, FACE + 2.6, low)], 0.55, ink, 6)
        k.turned((x, FACE + 2.6, low + 0.8), (x, FACE + 2.6, low - 0.2), [(0.55, 0), (0.85, 0.2), (0.85, 1.3), (0, 1.6)], "brass", 6)


def funnel(k):
    """A brass loop over a stack of bars that narrows to a point."""
    bare(k)
    path = [(6, 14.2), (20, 13.6), (22.4, 14.8), (22.9, 17), (21.4, 18.9), (7, 19.4), (4.9, 18.4), (4.4, 15.6)]
    for (x, z), (X, Z) in zip(path, path[1:] + path[:1]):
        k.rod((x, FACE + 0.7, z), (X, FACE + 0.7, Z), 0.8, "brass", 6)
    k.rod((6, FACE + 1.1, 14.4), (13.5, FACE + 1.1, 14.1), 0.6, "bright", 6)
    relief(k, [(8, 13.2), (19.6, 12.8), (15, 3.4), (13.6, 3.4)], 0, 0.6, "hollow")
    for z, x, X in ((12.4, 8, 19.4), (10.4, 9.2, 18.5), (8.4, 10.4, 17.5), (6.4, 11.6, 16.5), (4.4, 12.7, 15.5)):
        relief(k, [(x, z - 0.45), (X, z - 0.45), (X, z + 0.45), (x, z + 0.45)], 0, 1.4, "bar", 0.3)


def steps(k):
    """Stepped bars on a panel that runs on into the next tile, and three uprights."""
    bare(k)
    relief(k, [(12, 16.2), (15.5, 19), (17.5, 19.97), (24, 19.97), (24, 1), (17.5, 1), (15.5, 2.4)], 0, 0.35, "panel")
    for z, x, X in ((15.6, 4.6, 24), (12.9, 8.6, 23.2), (10.2, 11.8, 21.2), (7.5, 15, 19.6)):
        relief(k, [(x, z - 0.8), (X, z - 0.8), (X, z + 0.8), (x, z + 0.8)], 0, 1.3, "bar", 0.35)
    for x, top in ((5.6, 11.4), (10.4, 7.8), (15.2, 5.2)):
        relief(k, [(x - 1.1, 2.1), (x + 1.1, 2.1), (x + 1.1, top), (x - 1.1, top)], 0, 0.9, "panel", 0.3)


def lamps(big, small):
    """Two round housings of different size in one shell."""
    def draw(k):
        bare(k)
        points = [(x + r * cos(i * TAU / 20), z + r * sin(i * TAU / 20) / TALL) for x, z, r in (big, small) for i in range(20)]
        hull = []
        for way in (sorted(points), sorted(points, reverse=True)):
            part = []
            for p in way:
                while len(part) > 1 and (part[-1][0] - part[-2][0]) * (p[1] - part[-2][1]) - (part[-1][1] - part[-2][1]) * (p[0] - part[-2][0]) <= 1e-6:
                    part.pop()
                part.append(p)
            hull += part[:-1]
        relief(k, hull, 0, 3, "shell", 0.3)
        for x, z, r in (big, small):
            rim = [(r - 0.3, 0), (r - 0.3, 0.6), (r - 0.8, 0.95), (r - 1.7, 0.95), (r - 2.2, 0.12), (r * 0.3, 0.12), (r * 0.24, 0.7), (0, 0.85)]
            k.turned((x, FACE + 2.95, z), (x, FACE + 4.2, z), rim, lambda band, side: "chrome" if band < 3 else "cup" if band < 5 else "bulb", 18)
    return draw


def sconce(k):
    """A bowl with a blue and a cream band, and two fins that lean back to the wall."""
    bare(k)
    half = (0, pi)
    k.upright((12, FACE, 0), [(0, 3), (5.5, 3.4), (9.2, 8)], "bowl", 14, sweep=half)
    k.upright((12, FACE, 0), [(9.2, 8), (10.6, 8), (10.6, 10.7), (9.6, 10.7)], "cream", 14, sweep=half)
    k.upright((12, FACE, 0), [(9.6, 10.7), (10.1, 10.9), (10.1, 13.3), (9.1, 13.3), (9.1, 11.4), (0, 11.4)], lambda band, side: "blue" if band < 3 else "bowl", 14, sweep=half)
    for x, X, out, top, ink in ((6.4, 12.6, 7.4, 17.4, "blue"), (13.6, 16.2, 8.2, 16.1, "cream")):
        w = 1.5
        low, high = [(x - w, FACE + 0.1, 11.4), (x + w, FACE + 0.1, 11.4), (x + w, FACE + out - 0.8, 11.4), (x, FACE + out, 11.4), (x - w, FACE + out - 0.8, 11.4)], []
        for dx, dy in ((-w, 0.1), (w, 0.1), (w, 0.7), (0, 1.3), (-w, 0.7)):
            high.append((X + dx * 0.7, FACE + dy, top))
        k.loft([low, high], ink, (False, True))


def shield(k):
    """A chrome shield with a blue V."""
    bare(k)
    edge = [(5, 18.6), (12.5, 19.6), (20.8, 18.6), (23.2, 16.4), (22.4, 9), (19, 2.6), (12.8, 1.4), (7.8, 3), (4.4, 9), (3, 16.4)]
    mid = (12.8, 10.8)
    inner = [(mid[0] + (x - mid[0]) * 0.8, mid[1] + (z - mid[1]) * 0.8) for x, z in edge]
    relief(k, edge, 0, 1.2, "plate")
    for i in range(len(edge)):
        j = (i + 1) % len(edge)
        ends = [[(edge[n][0], FACE, edge[n][1]), (edge[n][0], FACE + 1.7, edge[n][1]), ((edge[n][0] + inner[n][0]) / 2, FACE + 2.3, (edge[n][1] + inner[n][1]) / 2), (inner[n][0], FACE + 1.1, inner[n][1])] for n in (i, j)]
        k.loft(ends, "chrome", (False, False))
    for outline in ([(8.4, 15), (11.4, 15), (14.6, 4.8), (12.2, 4.8)], [(15, 15), (18, 15), (14.4, 4.8), (12, 4.8)], [(6.2, 15.7), (8, 15.9), (8, 17.2), (6.6, 17.2)]):
        relief(k, outline, 1, 1.6, "blue")


def arch(k):
    """The left end of a chrome arch over ribs. It runs on into the next tile."""
    bare(k)
    at = lambda t, grow: (24 - 21.4 * grow * cos(t), 1 + 15 * grow * sin(t))
    turns = [i * pi / 24 for i in range(13)]
    relief(k, [*(at(t, 0.9) for t in turns), (24, 1)], 0, 0.6, "hollow")
    rings = []
    for t in turns:
        (x, z), (X, Z) = at(t, 0.83), at(t, 1)
        rings.append([(x, FACE, z), (x, FACE + 2.3, z), ((x + X) / 2, FACE + 3.2, (z + Z) / 2), (X, FACE + 2.5, Z), (X, FACE, Z)])
    k.loft(rings, "chrome")
    for x, X in ((8.4, 11), (13.8, 16.4), (19.2, 21.8)):
        top = 1 + 15 * 0.86 * math.sqrt(1 - ((24 - X) / (21.4 * 0.86)) ** 2)
        k.rod((x, FACE + 1.1, 2), (X, FACE + 1.1, top), 1.9, "rib", 8, (False, False))
    k.block((2.8, FACE, 1), (24, FACE + 3.1, 3.3), "chrome", 0.4)


# -------------------------------------------------------------- left walls


def cage(posts=(18.3, 6.5)):
    """Posts and four rods. Brass caps join it to the next one."""
    def draw(k):
        for y in posts:
            k.slab((0.7, y - 0.8, 1), (2.3, y + 0.8, 19.2), "post", 0.3, (False, False))
            k.slab((0.4, y - 1.2, 2), (2.6, y + 1.2, 4.6), "foot", 0.4)
        for z in (2.9, 8.1, 13.5):
            k.rod((1.5, 0, z), (1.5, 24, z), 0.55, "rod", 6)
        k.slab((0.6, 4, 19), (2.4, 20, 19.85), "rod")
        k.slab((0.5, 0, 19), (2.5, 5.4, 19.97), "brass")
        k.slab((0.5, 19.6, 19), (2.5, 24, 19.97), "brass")
        k.slab((0.5, 0, 17.8), (2.5, 1.3, 19), "brass")
        k.slab((0.5, 22.7, 17), (2.5, 24, 19), "brass")
    return draw


def cage_bent(k):
    """One post has buckled away from a torn sheet at the end."""
    cage((6.5,))(k)
    k.hose([(1.5, 17.6, 19), (1.5, 18.1, 14.2), (1.5, 15.8, 9.6), (1.5, 13.4, 5.6), (1.5, 10.6, 2.2)], 0.85, "post", 6)
    k.slab((0.6, 22.6, 1), (2.4, 24, 17), "post")
    sheet(k, [(22.6, 1.2), (22.6, 12.6), (20.8, 10.6), (17.4, 5.6), (14.4, 1.8)], 1, 2, "burnt")


def cage_torn(k):
    """A bare steel post and a red cable hang off a burnt sheet at the end."""
    cage((18.3,))(k)
    k.hose([(1.5, 4.6, 19), (1.5, 5.6, 15.2), (1.5, 7.4, 12.4), (1.5, 10.4, 8.6), (1.5, 13, 4.6), (1.5, 14.4, 2)], 0.75, "steel", 6)
    k.hose([(2.4, 1.6, 17), (2.4, 2.4, 12.4), (2.4, 3.4, 9.4), (2.4, 4.3, 6), (2.4, 5.4, 2)], 0.45, "cable", 5)
    sheet(k, [(0, 1.2), (0, 18.9), (3.6, 18.9), (3.2, 10), (4.6, 1.4)], 0.8, 1.9, "burnt")


def cage_burnt(k):
    """Burnt sheets close the cage but for two holes at the top."""
    cage(())(k)
    k.slab((0.6, 22.6, 1), (2.4, 24, 17), "post")
    for outline in ([(1, 1.2), (1, 14.4), (22.6, 13.8), (22.6, 1.2)], [(1, 14.2), (1, 18.9), (8.4, 18.9), (10.8, 14.2)], [(12, 14.2), (13.2, 18.9), (15, 18.9), (16, 14.2)],
                    [(20.4, 14), (21, 18.9), (22.7, 18.9), (22.7, 14)]):
        sheet(k, outline, 0.9, 1.9, "burnt")
    k.slab((0.7, 12.4, 10), (2.5, 14, 19), "post", 0.3)
    k.slab((0.5, 11.6, 7.8), (2.8, 14.6, 10.6), "foot", 0.4)
    k.hose([(2.3, 13.4, 7.8), (2.3, 15.4, 6.2), (2.3, 17, 4), (2.3, 19, 2)], 0.7, "brass", 5)


# --------------------------------------------------------------- the family

BRASS = ("trim", 0x9C7434, "satin")
LOUVRE = {"rib": ("plate", 0x716F66, "satin"), "shade": ("dark", 0x26231F, "case"), "rust": ("paint", 0x34170F, "case"),
          "pipe": ("plate", 0x55565A, "satin"), "brass": ("trim", 0xB58A3A, "satin")}
DROPS = {"ledge": ("dark", 0x1B201E, "case"), "brass": ("trim", 0x5C4122, "satin"), "rust": ("paint", 0x44200F, "satin")}
FUNNEL = {"brass": ("trim", 0x553F20, "satin"), "bright": ("trim", 0x787430, "satin"), "bar": ("trim", 0x4A321A, "satin"), "hollow": ("dark", 0x1C201D, "case")}
STEPS = {"panel": ("plate", 0x42424A, "case"), "bar": ("paint", 0x45555C, "satin")}
LAMPS = {"shell": ("paint", 0xA9A389, "satin"), "chrome": ("trim", 0x91A5AC, "satin"), "cup": ("plate", 0x33332E, "steel"), "bulb": ("paint", 0x96917A, "satin")}
SCONCE = {"blue": ("paint", 0x7F95A1, "satin"), "cream": ("paint", 0xB5B094, "satin"), "bowl": ("plate", 0x4C5257, "satin")}
SHIELD = {"plate": ("plate", 0x6A7072, "satin"), "chrome": ("trim", 0x8C979C, "satin"), "blue": ("paint", 0x0A1570, "satin")}
ARCH = {"chrome": ("trim", 0x82959A, "satin"), "rib": ("plate", 0x74848A, "satin"), "hollow": ("dark", 0x474F53, "case")}
CAGE = {"post": ("plate", 0x1B201D, "satin"), "rod": ("plate", 0x1F221D, "satin"), "foot": ("plate", 0x2D2E31, "satin"), "brass": BRASS}
WRECK = {**CAGE, "burnt": ("dark", 0x060707, "case")}
TORN = {**WRECK, "steel": ("trim", 0x85837F, "satin"), "cable": ("paint", 0x5A2010, "satin")}

SIDE = ["the side away from the camera"]
MODELS = library(
    base_wall_louvre=fitting("37R2", louvre, LOUVRE),
    base_wall_drops=fitting("37R1", drops, DROPS),
    base_wall_funnel=fitting("37R3", funnel, FUNNEL),
    base_wall_steps=fitting("37R7", steps, STEPS),
    base_wall_lamps_left=fitting("37R9", lamps((7.2, 10.2, 6.3), (17.8, 10.8, 4.8)), LAMPS),
    base_wall_lamps_right=fitting("37R12", lamps((17.5, 9.9, 6.3), (7.2, 10.9, 4.8)), LAMPS),
    base_wall_sconce=fitting("37R10", sconce, SCONCE),
    base_wall_shield=fitting("37R11", shield, SHIELD),
    base_wall_arch=fitting("37R13", arch, ARCH),
    base_cage=fitting("37L88", cage(), CAGE, SIDE),
    base_cage_bent=fitting("37L87", cage_bent, WRECK, SIDE),
    base_cage_torn=fitting("37L89", cage_torn, TORN, SIDE),
    base_cage_burnt=fitting("37L86", cage_burnt, WRECK, SIDE),
)
