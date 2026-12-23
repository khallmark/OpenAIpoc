"""Tables that stand alone: side tables, round tables, cafe and lounge tables,
kitchen worktables, the display case, the laid dinner tables and the odd pieces
the original art keeps among them."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]


def table(size=512, bevel=0.12, **more):
    """A build that hands its body the finishes and the drawing board."""
    def wrap(draw):
        def make(name, *args, **kw):
            def build():
                f, k = Finish(name, bevel), Plan(name)
                draw(k, f, *args, **kw)
                k.done(size, **more)
            return build
        return make
    return wrap


def legs(k, w, d, z, thick, foot, ink):
    for x, y in corners(w, d):
        at = lambda r, h: [(*p, h) for p in rect((x - r, y - r), (x + r, y + r))]
        k.loft([at(foot, 0), at(thick, z)], ink)


def rails(k, w, d, z, Z, t, along, across):
    for s in (-1, 1):
        k.block((-w, s * d - t, z), (w, s * d + t, Z), along)
        k.block((s * w - t, -d, z), (s * w + t, d, Z), across)


def disc(k, r, z, Z, ink, edge, ease=0.4, sides=36):
    """A round top with a rounded rim."""
    h = ease / TALL
    k.lathe([(0, z), (r - ease * 1.6, z), (r - ease * 0.4, z + h * 0.6), (r, z + h * 1.4), (r - ease * 0.2, Z - h * 0.5), (r - ease, Z), (0, Z)],
            lambda i: ink if i == 5 else edge, sides=sides)


# ------------------------------------------------------------ four legs


@table()
def side_table(k, f, top, edge, frame):
    t, e, l = f.paint("top", top, 0.4), f.paint("edge", edge, 0.4), f.paint("frame", frame, 0.4)
    k.board((-7.8, -7.8), (7.8, 7.8), (7.4, 8.6), t, 0.6, 0.35, e)
    legs(k, 6, 6, 7.4, 1.05, 0.85, l)
    rails(k, 6, 6, 6.2, 7.4, 0.5, l, l)
    rails(k, 6, 6, 3, 3.9, 0.45, l, l)


@table()
def plank_table(k, f, pale, dark):
    boards, w = 5, 16.6 / 5
    light, deep = f.wood("board", pale, "x", 0.4), f.wood("board-dark", dark, "x", 0.4)
    frame, rail = f.paint("frame", 0xC7CBC7, 0.4), f.paint("rail", 0x8C9296, 0.45)
    for i in range(boards):
        lo, hi = (-8.3, -8.3 + i * w + 0.05), (8.3, -8.3 + (i + 1) * w - 0.05)
        ink = deep if i % 2 else light
        k.molding(rect(lo, hi), [(0, 8), (0, 8.98), (0.16, 9.1)], ink, top=ink, bottom=ink)
    legs(k, 6.9, 6.9, 8, 1.1, 1, frame)
    rails(k, 6.9, 6.9, 7, 8, 0.5, rail, rail)


def stain(n, c, r):
    """The bleached middle of a worn top."""
    d = n.new("VectorMath", {0: n.pos}, operation="LENGTH").outputs["Value"]
    w = n.math("ADD", d, n.math("MULTIPLY", n.noise(0.35, 3), 5.0))
    ring = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", w, 17.4)), 0.2, 1.4)), 0.35)
    return n.mix(ring, c, rgb(0xB89C7E)), r, None


@table()
def worn_table(k, f):
    edge, top = f.wood("edge", 0xBAA28A, "x", 0.3), f.new("top.paint", 0xDDCDBC, 0.6, custom=stain)
    leg, rail, side = f.wood("leg", 0x6A5236, "z"), f.wood("rail", 0x6A5236, "x"), f.wood("rail-side", 0x6A5236, "y")
    k.board((-7.8, -7.8), (7.8, 7.8), (8, 9), edge, 0.9, 0.4)
    k.molding(rect((-6.7, -6.7), (6.7, 6.7), 1.4), [(0, 8.99), (0.2, 9.07)], top, top=top)
    legs(k, 6.4, 6.4, 8, 1.05, 0.9, leg)
    rails(k, 6.4, 6.4, 7, 8, 0.4, rail, side)


@table()
def dark_table(k, f):
    k.board((-8.4, -5.6), (8.4, 5.6), (7.5, 8.5), f.wood("top", 0x2C2220, "x", 0.5, 0.25), 0.4, 0.3)
    leg = f.paint("frame", 0xA9A59F, 0.45)
    legs(k, 6.8, 4.1, 7.5, 1.3, 1.2, leg)
    rails(k, 6.8, 4.1, 6.6, 7.5, 0.4, leg, leg)


def starred(n, c, r):
    """Cracks that run out from one blow, and a ring round it."""
    v = n.new("SeparateXYZ", {0: n.pos}).outputs
    x, y = n.math("ADD", v[0], 0.8), n.math("ADD", v[1], -0.6)
    d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
    a = n.math("ADD", n.math("MULTIPLY", n.math("ARCTAN2", x, y), 9 / TAU), n.math("MULTIPLY", n.noise(0.45, 2), 1.1))
    # The distance to the nearest ray, as a length and not as an angle.
    ray = n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", a), 0.5)), n.math("MULTIPLY", d, TAU / 9))
    hoop = n.math("ABSOLUTE", n.math("SUBTRACT", d, n.math("ADD", 2.3, n.noise(0.8, 1))))
    line = n.math("SUBTRACT", 1.0, n.ramp(n.math("MINIMUM", ray, hoop), 0.05, 0.22))
    return n.mix(n.math("MULTIPLY", line, 0.8), c, rgb(0xE4F0F6)), n.math("ADD", r, n.math("MULTIPLY", line, 0.3)), (line, 0.03)


@table()
def card_table(k, f, cracked=False):
    frame, leg = f.paint("frame", 0xA8200F, 0.28), f.wood("leg", 0x8A6C3E, "z")
    pane = f.pane("glass", 0x4E90D8, custom=starred) if cracked else f.pane("glass", 0x2E98EE, vary=(0x62BEFA, 0.12, 0.8))
    k.molding(rect((-8.5, -8.5), (8.5, 8.5)), [(0.4, 5.6), (0, 5.9), (0, 6.5), (0.25, 6.78), (1.7, 6.8), (1.9, 6.62)], frame, top=pane, bottom=frame)
    legs(k, 6.6, 6.6, 5.7, 1, 0.85, leg)


@table()
def round_table(k, f):
    top, leg = f.glaze("top", 0x4F7C98), f.wood("leg", 0x8A6C3E, "z")
    disc(k, 8.4, 7.7, 8.9, top, top, 0.5)
    for i in range(4):
        with k.at((0, 0), i * 90 + 20):
            k.tube([(5.4, 0, 7.8), (6.8, 0, 0.12)], [0.9, 0.7], leg, 10)


@table()
def shelf_table(k, f):
    top, edge, shelf = f.paint("top", 0xA9B5B5, 0.42), f.paint("edge", 0x7E8E98, 0.42), f.paint("shelf", 0x5E788A, 0.45)
    k.board((-8.5, -15), (8.5, 15), (7.3, 8.5), top, 0.4, 0.3, edge)
    k.board((-6.8, -13.2), (6.8, 13.2), (3.2, 3.8), shelf, 0, 0.2, edge)
    legs(k, 7.5, 14, 7.4, 1, 0.9, f.wood("leg", 0x74482C, "z"))


# ---------------------------------------------------------- on one foot


@table()
def turned_table(k, f, top, edge, foot, ring, item=None):
    wood, rim = f.wood("top", top, "x"), f.wood("edge", edge, "x", 0.4)
    leg, band = f.wood("foot", foot, "z", 0.4), f.wood("ring", ring, "z", 0.3)
    disc(k, 9.4, 7.5, 8.8, wood, rim, 0.6)
    k.lathe([(4.9, 0), (5.1, 0.3), (5.0, 0.8), (4.4, 1.4), (3, 2.1), (1.8, 2.5), (2.0, 2.75), (2.0, 3.15), (1.7, 3.35), (1.45, 3.7), (1.45, 4.4),
             (1.7, 4.7), (2.0, 4.85), (2.0, 5.2), (1.6, 5.45), (1.6, 6), (1.9, 6.6), (2.7, 7.2), (3.4, 7.6)],
            lambda i: band if i in (5, 6, 7, 11, 12, 13) else leg, sides=18)
    if item == "phone":
        with k.at((0.9, -0.7, 8.8), -40, (1.35, 1.35, 1.45)):
            telephone(k, f, 0xC7CBC7, 0x3BB09E)
    if item == "picture":
        with k.at((2.4, 1.6, 8.8), -65, (1.15, 1.15, 1.2)):
            telephone(k, f, 0xC7CBC7, 0x3A3A34)
        with k.at((-5.2, -2.4, 8.8), -35):
            picture_frame(k, f, 2.7, 8.2, 0.2)


def scroll_leg(k, ink):
    """One scrolled leg, running out along +x and ending in a curl."""
    k.tube([(0.6, 0, 5.4), (2.0, 0, 5.5), (3.0, 0, 5.15), (3.75, 0, 4.3), (4.2, 0, 3.1), (4.5, 0, 1.9), (5.0, 0, 1.0), (5.7, 0, 0.6), (6.5, 0, 0.55), (7.0, 0, 0.85), (6.95, 0, 1.25), (6.55, 0, 1.35)],
           [0.95, 0.95, 0.92, 0.86, 0.78, 0.7, 0.67, 0.64, 0.58, 0.46, 0.36, 0.28], ink, 8)


@table()
def pedestal(k, f):
    top, edge, wood = f.wood("top", 0x8E6C40, "x"), f.wood("edge", 0x6E573A, "x", 0.4), f.wood("leg", 0xA07A58, "z", 0.4)
    disc(k, 7.75, 8.05, 9.15, top, edge, 0.5)
    k.lathe([(0, 3.7), (1.2, 3.9), (1.5, 4.4), (1.3, 4.75), (1.85, 5.5), (1.7, 6.05), (1.15, 6.65), (1.5, 6.95), (1.3, 7.2), (2.2, 7.7), (3.4, 8.1)], wood, sides=16)
    for a in (20, 140, 260):
        with k.at((0, 0), a):
            scroll_leg(k, wood)


@table()
def scroll_table(k, f, top, edge, broken=False):
    wood, rim, leg, dark = f.wood("top", top, "x", 0.45), f.wood("edge", edge, "x", 0.4), f.wood("leg", 0xA06238, "z", 0.4), f.wood("hub", 0x3A2A1E, "z", 0.3)

    def base():
        k.lathe([(0, 2.8), (1.3, 2.9), (1.5, 3.7), (1, 4.3), (1, 6.8), (1.6, 7.2), (3, 8.1)], dark, sides=14)
        for a in (20, 110, 200, 290):
            with k.at((0, 0), a, (1.05, 1, 0.82)):
                scroll_leg(k, leg)

    if not broken:
        disc(k, 10.9, 8.0, 9.15, wood, rim, 0.7)
        base()
        return
    with k.lean(31, (1.4, -0.6, 5.2)):
        disc(k, 10.9, -1.1, 0.05, wood, rim, 0.7)
    # The foot has snapped off and lies crushed under the top.
    with k.within(lambda p: (p[0] * 0.85 - 2, p[1] * 0.85 + 0.6, min(p[2], 4.6 + (p[2] - 4.6) * 0.08) * 0.62 + 0.1)):
        base()


@table()
def cafe(k, f, rim, panel, small=False):
    r, z, foot = (3.6, 7.8, 3.9) if small else (7.5, 11.2, 5.4)
    edge, top, stem = f.paint("rim", rim, 0.35), f.paint("panel", panel, 0.35), f.chrome("stem", 0xB0B2B6, 0.3)
    k.board((-r, -r), (r, r), (z - 0.7, z), edge, 0.35, 0.25)
    if not small:
        k.molding(rect((-4.4, -4.4), (4.4, 4.4)), [(0, z - 0.01), (0.1, z + 0.06)], top, top=top)
    k.lathe([(0.95, 1), (0.75, 1.7), (0.55, 2.3), (0.55, z - 1.7), (0.9, z - 1.2), (1.8, z - 0.7)], stem, sides=14)
    k.lathe([(0, 0.95), (0.95, 1), (1.05, 1.4), (0.75, 1.85)], stem, sides=14)
    for i in range(5):
        with k.at((0, 0), i * 72 + 45):
            k.tube([(0.2, 0, 1.55), (foot * 0.5, 0, 1.35), (foot * 0.85, 0, 0.75), (foot, 0, 0.28)], [0.6, 0.52, 0.44, 0.4], stem, 8)


@table()
def drum(k, f):
    top, rim, inlay = f.wood("top", 0xE0C452, "x", 0.25, 0.3), f.wood("edge", 0xC9A42E, "x", 0.25), f.wood("inlay", 0xB87C4A, "x", 0.25, 0.3)
    stave, gap = f.wood("stave", 0x36364E, "z", 0.3), f.dark("gap", 0x1C1A26, 0.7)
    disc(k, 11.9, 7.2, 8.2, top, rim, 0.5, 40)
    # Staggered inlays, laid flush across the whole top.
    with k.at((0, 0), -45):
        for row in range(-3, 4):
            for i in range(-2, 3):
                x, y = i * 5.4 + (2.7 if row & 1 else 0), row * 3.0
                shape = [(-2.0, -0.7), (-1.0, -1.1), (1.8, -1.0), (2.1, 0.6), (0.9, 1.1), (-1.8, 1.0)]
                if max(math.hypot(x + a, y + b) for a, b in shape) > 10.9:
                    continue
                k.face([(x + a, y + b, 8.225) for a, b in shape], (x, y, 0), inlay)
    n = 20
    ring = lambda z: [(r * cos(a), r * sin(a), z) for r, a in ((7.3 if i % 4 in (0, 1) else 6.9, (i // 4 + (0, 0.78, 0.82, 0.96)[i % 4]) * TAU / n) for i in range(n * 4))]
    k.loft([ring(0), ring(7.3)], lambda _, j: stave if j % 4 == 0 else gap, caps=False)


@table()
def lounge(k, f, item):
    stone, rim, foot = f.paint("top", 0x4E4C4A, 0.3, vary=(0x3E3C3A, 0.5, 0.6)), f.paint("edge", 0x55493E, 0.35), f.paint("foot", 0x45433F, 0.4)
    blue = f.glass("blue", 0x3E82E0, 0.82)
    disc(k, 10.7, 4.5, 5.8, stone, rim, 0.7, 40)
    k.lathe([(7, 0), (7.5, 0.4), (7.6, 1.3), (6.8, 2.1), (5, 2.7), (4.4, 3.2), (4.8, 3.9), (6.4, 4.6)], foot, sides=28)
    if item == "sculpture":
        # A tall blade of blue glass that sweeps out into its foot.
        n, rows = 20, []
        for a, b, z, x in ((3.7, 3.1, 0, 0), (3.6, 3.0, 0.4, 0), (3.0, 2.4, 0.9, -0.2), (2.7, 1.9, 1.6, -0.6), (2.45, 1.6, 2.6, -0.9), (2.35, 1.4, 4.2, -0.9), (2.2, 1.25, 5.6, -0.8)):
            rows.append([(x + a * cos(i * TAU / n), b * sin(i * TAU / n), z) for i in range(n)])
        rows.append([(-0.7 + 2.0 * cos(i * TAU / n), 1.1 * sin(i * TAU / n), 7.6 + 0.8 * cos(i * TAU / n)) for i in range(n)])
        with k.at((-0.4, -0.2, 5.8), -45):
            k.loft(rows, blue)
    with k.at((0, 0, 5.8)):
        if item == "bottle":
            k.lathe([(0, 0), (1.35, 0), (1.4, 0.3), (1.4, 2.4), (1.2, 2.85), (0.7, 3.2), (0.45, 3.5), (0.42, 4.7), (0.55, 4.75), (0.55, 5), (0, 5)], blue, (1.2, -2.2), 18)
            with k.at((-2.4, 0.4), 0, 1.15):
                goblet(k, blue, 0, 0)
        if item == "glasses":
            for x, y in ((-3.4, 2.4), (-1.2, 4.4), (-1.4, 1.6)):
                with k.at((x, y), 0, (1.35, 1.35, 1.25)):
                    goblet(k, blue, 0, 0)


# --------------------------------------------------------------- kitchen

WORKTOP = 9.8


@table()
def worktable(k, f, item):
    """Three of these stand in a row, so the top reaches the tile's border."""
    top, leg, rail = f.steel("top", 0xA2A1A2, 0.42, 0.4, bevel=0, scratch=0.12), f.steel("leg", 0x98989A, 0.45, 0.4), f.steel("rail", 0x5C6064, 0.5, 0.4)
    k.molding(rect((-E, -E), (E, E)), [(0, WORKTOP - 1.1), (0, WORKTOP)], top, top=top, bottom=rail)
    for x, y in corners(10.4, 10.4):
        k.block((x - 1, y - 1, 0), (x + 1, y + 1, WORKTOP - 1.1), leg)
    for s in (-10.6, 10.6):
        k.block((-9.4, s - 0.4, WORKTOP - 2.4), (9.4, s + 0.4, WORKTOP - 1.1), rail)
        k.block((s - 0.4, -9.4, WORKTOP - 2.4), (s + 0.4, 9.4, WORKTOP - 1.1), rail)
    with k.at((0, 0, WORKTOP)):
        if item == "coffee":
            with k.at((5, -4.9), 0, (1.35, 1.25, 0.97)):
                coffee_maker(k, f, 0x7C8830, 0x8E9A34)
        if item == "kettle":
            with k.at((3.6, 3.6), -45, (1.3, 1.3, 1.14)):
                kettle(k, f)
        if item == "pots":
            copper, inner, steel = f.new("copper.trim", 0xCB8A66, 0.3, 0.6), f.steel("lining", 0x8E8A86, 0.4), f.chrome("handle")

            def bar(at, z, r, long):
                with k.at(at, -45):
                    k.tube([(r - 0.2, 0, z), (r + long * 0.5, 0, z + 0.12), (r + long, 0, z + 0.15)], [0.42, 0.34, 0.38], steel, 8)
            pot(k, copper, 4.7, 4.7, (-0.6, 5.4), inner)
            bar((-0.6, 5.4), 3.6, 4.7, 5.2)
            for r, h, z, long in ((4.4, 4, 0, 5.6), (3.6, 3.3, 3.6, 4.6), (2.3, 2.9, 6.6, 0)):
                pot(k, copper, r, h, (2.6, -4.4, z), inner)
                if long:
                    bar((2.6, -4.4), z + h - 0.6, r, long)
            with k.at((2.6, -4.4, 6.6), -45):
                k.tube([(2.2, 0, 2.4), (3.0, 0, 2.45), (3.5, 0, 2.05), (3.5, 0, 1.0), (3.0, 0, 0.55), (2.2, 0, 0.6)], 0.3, copper, 8)


@table()
def display_case(k, f):
    box, rim, side = f.wood("box", 0xB9945F, "x", 0.35), f.wood("rim", 0xCFAA5D, "x", 0.3), f.chrome("leg", 0xB6B9BE)
    pane = f.pane("glass", 0x7DA2D2, vary=(0xC2D8EE, 0.35, 0.75))
    k.block((-7.8, -4, 2.8), (7.8, 4, 6), box)
    for z in (3.3, 4.2, 5.1):
        k.block((-7.95, -4.15, z), (7.95, 4.15, z + 0.3), rim)
    k.molding(rect((-9.2, -5.2), (9.2, 5.2)), [(1.3, 5.6), (0, 5.9), (0, 6.6), (0.25, 6.8), (1.2, 6.82), (1.4, 6.6)], rim, top=pane, bottom=rim)
    for x, y in corners(6.7, 3):
        k.tube([(x, y, 0), (x, y, 2.9)], 0.45, side, 10)


# ------------------------------------------------------------ laid tables


def cloth(k, ink, outline, top):
    """Walk an outline of (x, y, outward x, outward y). Folds deepen to the hem."""
    def ring(z, fold, out):
        rows = []
        for i, (x, y, u, v) in enumerate(outline):
            g = out + fold * sin(i * TAU / 4 + 0.4)
            rows.append((x + u * g, y + v * g, z))
        return rows
    k.loft([ring(0.25, 0.5, -0.1), ring(top * 0.5, 0.34, -0.15), ring(top - 1.1, 0.14, -0.2), ring(top - 0.3, 0, -0.2), ring(top, 0, -0.55)], ink, caps=False)
    k.face(ring(top, 0, -0.55), (0, 0, 0), ink)


LINEN = dict(grime=(0x5A5A60, 0.55), grime_size=1.6)


@table(1024)
def dinner_round(k, f, meat):
    n, t = 88, 6.4
    linen, leg = f.felt("cloth", 0xEDEDEB, **LINEN), f.wood("leg", 0x866138, "z")
    cloth(k, linen, [(11 * cos(a), 11 * sin(a), cos(a), sin(a)) for a in (i * TAU / n for i in range(n))], t)
    for x, y in corners(6.8, 6.8):
        k.block((x - 0.7, y - 0.7, 0), (x + 0.7, y + 0.7, 1), leg)
    crystal = f.glass("crystal", 0xC3DBEB, 0.55)
    with k.at((0, 0, t)):
        with k.at((-3.4, 4.2), -45, (1.25, 1.25, 1.15)):
            roast(k, f, (0, 0), 0, meat)
        with k.at((4.4, -4.4), -45, (1.25, 1.25, 1.15)):
            roast(k, f, (0, 0), 0, meat)
        plate(k, f, -5.3, -4.0, 2)
        plate(k, f, 5.0, 3.6, 2)
        goblet(k, crystal, -1.8, -3.4)
        goblet(k, crystal, 1.2, 1)
        k.lathe([(0, 0), (0.85, 0), (0.9, 0.2), (0.9, 1.5), (0.75, 1.8), (0.38, 2.15), (0.35, 2.9), (0, 2.9)], f.glass("bottle", 0x6A4024, 0.85), (-5.0, -7.4), 14)


@table(1024)
def dinner_square(k, f, meat):
    t, h, n = 6.7, 16, 22
    linen, leg = f.felt("cloth", 0xEDEDEB, **LINEN), f.wood("leg", 0x866138, "z")
    side, outline = [-h + 1 + (i + 0.5) * (2 * h - 2) / n for i in range(n)], []
    for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        outline += [(u * h - v * p, v * h + u * p, u, v) for p in side]
        # Two points round each corner keep the count of folds even.
        for a in (0.25, 0.75):
            c, s = cos(a * pi / 2), sin(a * pi / 2)
            d = (u * c - v * s, v * c + u * s)
            outline.append(((u - v) * (h - 1) + d[0], (u + v) * (h - 1) + d[1], *d))
    cloth(k, linen, outline, t)
    for x, y in corners(13, 13):
        k.block((x - 0.8, y - 0.8, 0), (x + 0.8, y + 0.8, 1), leg)
    silver, crystal, gilt = f.chrome("silver"), f.glass("crystal", 0xC3DBEB, 0.55), f.brass("gilt")
    with k.at((0, 0, t)):
        for x, y, yaw in ((9.6, 0, 90), (0, 9.6, 0), (-9.6, 0, 90), (0, -9.6, 0)):
            with k.at((x, y), yaw):
                with k.at((0, 0), 0, (1.3, 1.3, 1.15)):
                    roast(k, f, (0, 0), 0, meat)
                for s in (-1, 1):
                    k.block((s * 4.6 - 0.16, -1.7, 0.02), (s * 4.6 + 0.16, 0.6, 0.12), silver)
                    k.block((s * 4.6 - 0.32, 0.6, 0.02), (s * 4.6 + 0.32, 1.7, 0.12), silver)
        for x, y in corners(6, 6):
            goblet(k, crystal, x, y)
        k.lathe([(0, 0), (1.5, 0), (1.5, 0.2), (0.5, 0.5), (0.3, 0.9), (0.42, 2.1), (0.3, 2.4), (0.3, 4), (0.8, 4.3), (0.8, 4.5), (0, 4.5)], gilt, sides=16)
        k.lathe([(0.4, 4.5), (0.4, 6.2), (0, 6.25)], f.paper("candle"), sides=10)
        k.lathe([(0, 6.15), (0.28, 6.6), (0.18, 7.0), (0, 7.5)], f.new("flame.glow", 0xFFB050, 0.4, glow=2.0), sides=8)


# ------------------------------------------------------------- odd pieces


@table()
def plank_coffee(k, f):
    boards, w = 6, 21 / 6
    a, b, leg = f.wood("board", 0xD2B06A, "x", 0.4), f.wood("board-pale", 0xDCBD88, "x", 0.4), f.wood("leg", 0x966949, "x", 0.4)
    for i in range(boards):
        lo, hi, ink = (-22.6, -10.5 + i * w + 0.05), (22.6, -10.5 + (i + 1) * w - 0.05), b if i % 2 else a
        k.molding(rect(lo, hi), [(0, 4.8), (0, 5.74), (0.16, 5.85)], ink, top=ink, bottom=ink)
    for x, y in corners(20.9, 8.9):
        k.block((x - 1.1, y - 1.1, 0), (x + 1.1, y + 1.1, 4.8), leg)
    for s in (-1, 1):
        k.block((-19.8, s * 8.9 - 0.5, 3.5), (19.8, s * 8.9 + 0.5, 4.8), leg)


@table()
def tub(k, f):
    """Staved sides between a foot rail and a broad rim, filled with red."""
    rim, side, stave = f.wood("rim", 0xAD8066, "x", 0.35), f.wood("side", 0x9A755E, "z", 0.4), f.wood("stave", 0x8C6A52, "z", 0.4)
    red = f.felt("fill", 0xA01C0E)
    k.molding(rect((-6.9, -6.9), (6.9, 6.9)), [(0, 0), (0, 0.9), (0.6, 1.2)], rim)
    n, w = 5, 12.6 / 5
    for yaw in (0, 90, 180, 270):
        with k.at((0, 0), yaw):
            for i in range(n):
                x = -6.3 + i * w
                k.prism([(x, 5.7), (x + w, 5.7), (x + w - 0.2, 6.3), (x + 0.2, 6.3)], "z", 1, 6.4, stave if i % 2 else side)
    k.molding(rect((-7.1, -7.1), (7.1, 7.1)), [(0.6, 6), (0, 6.3), (0, 7.2), (0.25, 7.45), (1.9, 7.5), (2.05, 6.8)], rim, top=red)


@table()
def stools(k, f):
    """Three seats in a pile: a padded blue one, a square one and a small round one."""
    pad, steel = f.leather("pad", 0x4668B4), f.steel("leg", 0x8C8674, 0.4)
    seat, small = f.wood("seat", 0xB07A52, "x"), f.wood("disc", 0xA8965A, "x")
    k.lathe([(0, 7.6), (8.4, 7.6), (9, 7.9), (9.2, 8.5), (8.9, 9.2), (8.2, 9.65), (6.4, 9.85), (0, 9.95)], pad, sides=32)
    for i in range(4):
        with k.at((0, 0), i * 90):
            k.tube([(5.4, 0, 7.8), (10, 0, 0.2)], [0.62, 0.55], steel, 8)
            k.tube([(0, 0, 2.9), (8.4, 0, 2.9)], 0.38, steel, 6)
    for x, y in corners(5, 5):
        k.tube([(x, y, 9.6), (x * 0.95, y * 0.95, 12.8)], 0.42, steel, 8)
    k.lathe([(0.9, 9.8), (0.9, 16.4)], steel, sides=12)
    k.molding(rect((-7.1, -7.1), (7.1, 7.1), 0.8), [(0.8, 12.2), (0, 12.7), (0, 13.6), (0.45, 14), (0.9, 14.05), (1.3, 13.85)], seat, top=seat, bottom=seat)
    disc(k, 6.5, 16.2, 17.6, small, small, 0.6, 28)


@table()
def console(k, f):
    """A quarter ring that opens to the room: marble on a bowed wooden apron."""
    marble, panel, post = f.new("top.paint", 0xC4C4C2, 0.18, custom=veined(0x84848A)), f.wood("panel", 0x4E3A24, "z", 0.4), f.wood("post", 0x71593C, "z", 0.4)

    def arc(r, n=18):
        return [(9 + r * cos(a), 9 + r * sin(a)) for a in (pi + i / n * pi / 2 for i in range(n + 1))]

    def strip(r, R, z, Z, ink, ease=0.0):
        rows, h = [], ease / TALL
        for (x, y), (X, Y) in zip(arc(r), arc(R)):
            u, v = (X - x) / (R - r) * ease, (Y - y) / (R - r) * ease
            rows.append([(x + u, y + v, z), (x, y, z + h), (x, y, Z - h), (x + u, y + v, Z), (X - u, Y - v, Z), (X, Y, Z - h), (X, Y, z + h), (X - u, Y - v, z)]
                        if ease else [(x, y, z), (x, y, Z), (X, Y, Z), (X, Y, z)])
        k.loft(rows, ink)
    strip(6.6, 14.6, 7.6, 8.9, marble, 0.35)
    strip(10.6, 13.4, 0.3, 7.6, panel)
    for x, y in (arc(8.9)[0], arc(8.9)[-1], arc(12.9)[0], arc(12.9)[-1]):
        k.lathe([(1.1, 0), (1.1, 0.5), (0.9, 0.8), (0.9, 7), (1.1, 7.6)], post, (min(x, 10.6), min(y, 10.6)), 14)


# Where the blanket is pinched: spot, reach, number of folds, turn and depth.
PINCHES = ((-7.0, -3.0, 21, 9, 0.4, 1.25), (8.5, 10.0, 14, 7, 1.7, 0.9))


def creased(n, c, r):
    """Darkens the valleys that camp_bed's folds make."""
    x, y, _ = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
    for px, py, reach, count, turn, _ in PINCHES:
        u, v = n.math("SUBTRACT", x, px), n.math("SUBTRACT", n.math("MULTIPLY", y, -1), py)
        d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))
        wave = n.math("ADD", n.math("MULTIPLY", n.math("ARCTAN2", v, u), count / 2), n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", d, 0.35)), 0.5), turn))
        valley = n.ramp(n.math("ABSOLUTE", n.math("SINE", wave)), 0.72, 1.0)
        near = n.math("MULTIPLY", n.ramp(d, 0.5, 4.0), n.math("SUBTRACT", 1.0, n.ramp(d, reach * 0.55, reach)))
        c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", valley, near), 0.72), c, rgb(0x4A2A10))
    return c, r, None


@table(1024)
def camp_bed(k, f):
    """A thrown blanket over a wire frame. Its folds run from one pinched spot at
    the side, as in the original."""
    blanket = f.new("blanket.suit", 0xC27826, 0.9, custom=creased, bevel=0)
    under, wire = f.felt("under", 0x2A2C22), f.dark("wire", 0x26272A, 0.4)
    W, L, nx, ny = 10.2, 22.6, 18, 36

    def height(x, y):
        rim = 1 - max(abs(x) / W, 0) ** 6
        head = 1.7 * math.exp(-(((y + 16) / 5) ** 2)) * rim
        folds = 0
        for px, py, reach, count, turn, deep in PINCHES:
            d, a = math.hypot(x - px, y - py), math.atan2(y - py, x - px)
            ridge = 1 - abs(sin(a * count / 2 + turn + 0.5 * sin(d * 0.35)))
            folds += deep * (ridge ** 1.6 - 0.3) * smoothstep(0.5, 4, d) * (1 - smoothstep(reach * 0.55, reach, d))
        return 6.2 + head + folds * (0.35 + 0.65 * rim)

    at = lambda i, j: (lambda x, y: (x, y, height(x, y)))(-W + 2 * W * i / nx, -L + 2 * L * j / ny)
    edge = [(at(i, 0), 0, -1) for i in range(nx)] + [(at(nx, j), 1, 0) for j in range(ny)]
    edge += [(at(nx - i, ny), 0, 1) for i in range(nx)] + [(at(0, ny - j), -1, 0) for j in range(ny)]
    drop = lambda out, z, wave: [(p[0] + u * out, p[1] + v * out, z + wave * (sin(i * 0.9) + sin(i * 0.37))) for i, (p, u, v) in enumerate(edge)]
    outer, inner = drop(0.5, 4.5, 0.16), drop(-0.1, 4.6, 0.16)
    with k.part():
        for i in range(nx):
            for j in range(ny):
                a, b, c, d = at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)
                for t in ((a, b, c), (a, c, d)):
                    k.face(t, (t[0][0], t[0][1], 0), blanket)
        for i, (p, u, v) in enumerate(edge):
            j = (i + 1) % len(edge)
            mid = ((p[0] + edge[j][0][0]) / 2 - u * 2, (p[1] + edge[j][0][1]) / 2 - v * 2, 5)
            k.face([p, edge[j][0], outer[j], outer[i]], mid, blanket)
            k.face([outer[i], outer[j], inner[j], inner[i]], (mid[0], mid[1], 9), blanket)
    k.block((-9.7, -22.1, 4.75), (9.7, 22.1, 5.3), under)
    for s in (-1, 1):
        k.tube([(s * 9.6, -22, 4.3), (s * 9.6, 22, 4.3)], 0.38, wire, 6)
        k.tube([(-9.6, s * 22, 4.3), (9.6, s * 22, 4.3)], 0.38, wire, 6)
        k.tube([(s * 9.6, -22, 2), (s * 9.6, 22, 2)], 0.28, wire, 6)
    for x, y in corners(9.6, 22):
        k.tube([(x, y, 4.9), (x, y, 0.02)], 0.48, wire, 8)


# ---------------------------------------------------------------- library

HIDDEN, BACK = "underside", "back"


def one(name, make, covers, *args, notes=(HIDDEN,), **kw):
    return name, entry(make(name, *args, **kw), covers, *notes)


OAK = (0x7A5236, 0x966949, 0x966949, 0x614128)
MODELS = dict([
    one("painted-side-table", side_table, "14F59 15F97 15F126", 0xDADADC, 0xB9B9B9, 0xC7CBC7),
    one("cream-side-table", side_table, "50F118", 0xC2BE9E, 0xA67961, 0xC7CBC7),
    one("plank-topped-table", plank_table, "14F109", 0xCFAA5D, 0xBE8651),
    one("plank-topped-table-orange", plank_table, "15F96", 0xCFAA5D, 0xC37528),
    one("worn-square-table", worn_table, "28F197 28F198"),
    one("dark-side-table", dark_table, "50F237"),
    one("glass-card-table", card_table, "03F200"),
    one("glass-card-table-cracked", card_table, "33F203", True),
    one("blue-round-table", round_table, "04F57"),
    one("shelf-table", shelf_table, "02F216 02F217"),
    one("turned-wood-table", turned_table, "05F15", *OAK),
    one("turned-wood-table-dark", turned_table, "26F36", 0x61513C, 0x8A654D, 0x61513C, 0x453420),
    one("turned-wood-table-phone", turned_table, "04F197", *OAK, "phone"),
    one("turned-wood-table-picture", turned_table, "04F198", *OAK, "picture", notes=(HIDDEN, "what the frame shows")),
    one("scroll-leg-side-table", pedestal, "06F2"),
    one("scroll-leg-table", scroll_table, "05F173", 0x9A5C36, 0xA07A52),
    one("scroll-leg-table-broken", scroll_table, "33F209", 0x924A34, 0x79551C, True, notes=(HIDDEN, "how the wreck lies")),
    one("cafe-table-teal", cafe, "08F225", 0x38AA9A, 0xD7D7DB),
    one("cafe-table-grey", cafe, "10F199", 0x6D8271, 0xEAEAEA),
    one("cafe-stand", cafe, "10F198", 0x6D8271, 0xEAEAEA, True),
    one("inlaid-drum-table", drum, "12F119 15F98"),
    one("lounge-table-sculpture", lounge, "15F54", "sculpture", notes=(HIDDEN, "the blue shape is taken as a glass sculpture")),
    one("lounge-table-bottle", lounge, "15F55", "bottle"),
    one("lounge-table-glasses", lounge, "15F56", "glasses"),
    one("kitchen-worktable-coffee", worktable, "04F188", "coffee", notes=(HIDDEN, "back of the coffee machine")),
    one("kitchen-worktable-kettle", worktable, "04F189", "kettle"),
    one("kitchen-worktable-pots", worktable, "04F190", "pots", notes=(HIDDEN, "the pots are lower than drawn, to stay under the ceiling")),
    one("display-case-table", display_case, "05F158 05F159 08F188 08F189 10F209 12F144 30F187", notes=(HIDDEN, "what lies under the glass")),
    one("dinner-table-round", dinner_round, "15F187", 0xB57C2C, notes=("the food and glasses are read from a few pixels",)),
    one("dinner-table-round-dark", dinner_round, "50F126", 0x96602A, notes=("the food and glasses are read from a few pixels",)),
    one("dinner-table-square", dinner_square, "15F196 15F197 15F198 15F199", 0xB57C2C, notes=("the food and glasses are read from a few pixels",)),
    one("plank-coffee-table", plank_coffee, "14F124 14F125"),
    one("red-topped-tub", tub, "06F74"),
    one("stacked-stools", stools, "02F133"),
    one("corner-console-table", console, "15F99", notes=(BACK, "how the apron curves")),
    one("camp-bed-blanket", camp_bed, "28F179 28F180 28F181 28F182"),
])
