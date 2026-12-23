"""Tables that the maps lay in runs: meeting and council tables, the leather
counter, the folding table and the glass coffee table.

A piece fills one tile and every edge that meets a neighbour is the same, so
the maps can join them in any order. Those pieces have no bevel in their
texture and no wear, which would draw a line along each joint."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]
FULL = rect((-E, -E), (E, E))

# ---------------------------------------------------------- meeting table

TOP = 11.25


def report(k, f):
    with k.at((-4, -1.6, TOP), -40):
        folder(k, f, "blue", 0x4D8ADB, 4, 3)
    with k.at((-4.8, -2.9, TOP + 0.42), -48):
        book(k, f, "cover", 0xB45A2A, (8.4, 5, 0.7))
    # A spray of green pens.
    pen, tip = f.paint("pen", 0x2EB444, 0.3), f.dark("nib")
    for x, y, yaw in ((4.4, -5, 40), (5.6, -4.2, 75), (6.6, -5.6, 15)):
        with k.at((x, y, TOP + 0.2), yaw):
            k.tube([(-2.6, 0, 0), (1.9, 0, 0), (2.1, 0, 0)], [0.32, 0.32, 0.2], pen, 8)
            k.tube([(2.1, 0, 0), (2.7, 0, 0)], [0.18, 0.06], tip, 6)


def tray(k, f):
    page, wire = f.paper("page"), f.dark("tray", 0x4A3A2C, 0.45)
    with k.at((3.5, -3.8, TOP)):
        for z in (0, 1.15):
            k.block((-2.7, -3.5, z + 0.1), (2.7, 3.5, z + 0.28), wire)
            k.block((-2.4, -3.2, z + 0.28), (2.4, 3.2, z + 0.62), page)
        for x in (-2.7, 2.35):
            for y in (-3.5, 3.15):
                k.block((x, y, 0), (x + 0.35, y + 0.35, 1.9), wire)
    with k.at((-2.4, -1, TOP), 12):
        k.block((-2, -2.7, 0), (2, 2.7, 0.08), f.paper("sheet", 0xC9D2D2))
    # Reading glasses.
    with k.at((0.2, 6.8, TOP + 0.3), -40):
        for s in (-1, 1):
            k.tube([(s * 1.15 + 0.8 * cos(i * TAU / 10), 0, 0.12 + 0.45 * sin(i * TAU / 10)) for i in range(11)], 0.12, wire, 5)
            k.tube([(s * 1.93, 0, 0.2), (s * 1.85, -1.8, 0.15), (s * 1.7, -2.5, -0.12)], 0.11, wire, 5)
        k.tube([(-0.4, 0, 0.25), (0, 0, 0.32), (0.4, 0, 0.25)], 0.11, wire, 5)


def loose_folder(k, f):
    with k.at((0.3, 0, TOP), -45):
        folder(k, f, "blue", 0x4D8ADB, 4.6, 3.4)
        k.block((-2, -0.5, 0.42), (2, 0.5, 0.47), f.paper("label", 0xE4E4E0))


def coffee(k, f):
    # The machine would reach through the ceiling at its full size.
    with k.at((3.6, 2.6, TOP), 0, (1.1, 1.1, 0.65)):
        coffee_maker(k, f, 0x5C5024, 0xB88A44)


def meeting(name, end=False, base=False, item=None):
    def build():
        f, k = Finish(name, bevel=0), Plan(name)
        top, edge, post = f.paint("top", 0xD2D3D3, 0.4), f.paint("edge", 0x74787E, 0.5), f.paint("post", 0xC7CBC7, 0.4)
        k.molding(oval(E, 16, 20) if end else FULL, [(0.35, 10.2), (0, 10.45), (0, TOP - 0.12), (0.2, TOP)], edge,
                  [20] if end else [0, 1, 2, 3], top, edge)
        if base:
            ring = [(6 * cos((i + 0.5) * TAU / 8), 6 * sin((i + 0.5) * TAU / 8)) for i in range(8)]
            k.molding(ring, [(0, 0), (0, 0.9), (1.1, 2.1), (1.1, 9.2), (0.2, 10.2)], post)
        if item:
            item(k, f)
        k.done(margin=8 if item else 16)
    return build


# ---------------------------------------------------------- council table


def council(name, end=False, base=False):
    """A thick felt slab with a lighter line round its edge."""
    def build():
        f, k = Finish(name, bevel=0), Plan(name)
        felt, edge, line = f.felt("top", 0x028070), f.felt("edge", 0x08703F), f.felt("line", 0x57A07E)
        steel = f.steel("frame", 0x7C8186, bevel=0.12)
        poly = [(-E, -E), (E, -E), (E, -3.5), (5, 3.99), (-5, 3.99), (-E, -3.5)] if end else FULL
        k.molding(poly, [(0.5, 9), (0, 9.35), (0, 10.15), (0, 10.45), (0, 10.85), (0.25, 11)], lambda s: line if s == 2 else edge,
                  [0] if end else [0, 1, 2, 3], felt, steel)
        if not end:
            k.block((-9, -9, 8.4), (9, 9, 9), steel)
        if base:
            # A square column on four rounded feet, with a band where they meet.
            toe = f.chrome("toe", 0xBCC0C4, 0.3, bevel=0.2)
            k.molding(rect((-6, -6), (6, 6), 1.4), [(0, 1.2), (0.5, 4), (1.2, 8.4)], steel, bottom=steel)
            for yaw in (0, 90, 180, 270):
                with k.at((0, 0), yaw):
                    rows = []
                    for y, z, h in ((4, 0, 2.6), (6, 0, 2.55), (7.2, 0, 2.25), (8.0, 0.02, 1.6), (8.4, 0.1, 0.7)):
                        rows.append([(-3, y, z), (3, y, z), (3, y, h * 0.6), (2.6, y, h * 0.85), (1.7, y, h), (-1.7, y, h), (-2.6, y, h * 0.85), (-3, y, h * 0.6)])
                    k.loft(rows, toe)
                    k.block((-3.1, 4.6, 2.65), (3.1, 6.3, 3.3), line)
        k.done(margin=16)
    return build


# ---------------------------------------------------------------- counter

DEPTH = 3
RUN = [(-E, -E), (E, -E), (E, DEPTH), (-E, DEPTH)]
CORNER = [(DEPTH, DEPTH), (DEPTH, E), (-E, E), (-E, -E), (E, -E), (E, DEPTH)]
TURN = {"north": 0, "east": 90, "south": 180, "west": 270, "north-west": 0, "north-east": 90, "south-east": 180, "south-west": 270}


def counter(name, run, *items):
    """run says which side of the tile the piece hugs, or which corner it fills."""
    def build():
        f, k = Finish(name, bevel=0), Plan(name)
        yaw = TURN[run]
        poly, joints = (CORNER, [1, 4]) if "-" in run else (RUN, [1, 3])
        top, lip, dark = f.leather("top", 0x92412F), f.brass("lip", 0xB07A3C), f.dark("plinth", 0x202020, 0.8)
        chrome, gap = f.new("band.trim", 0xC2C5C9, 0.34, 0.45), f.dark("gap", 0x55565C, 0.7)
        base = f.wood("base", 0x8A4524, "y" if yaw in (90, 270) and "-" not in run else "x", 0.3)
        with k.at((0, 0), yaw):
            k.molding(poly, [(1.2, 0), (1.2, 1.25)], dark, joints)
            k.molding(poly, [(0.25, 1.25), (0.25, 3.5), (0, 3.55), (0, 4.05), (0.3, 4.15), (0.3, 4.7), (0, 4.8), (0, 5.4), (0.12, 5.5), (0.12, 5.8), (0.4, 6)],
                      lambda s: [base, chrome, chrome, chrome, gap, chrome, chrome, chrome, lip, lip][s], joints, top, dark)
        for draw, spot, turn, scale, more in items:
            with k.at((*spot, 6), turn, scale):
                draw(k, f, *more)
        k.done(margin=8 if items else 16)
    return build


FAN, PHONE, PRINTER = (1.25, 1.25, 1.25), (1.3, 1.3, 1.35), (1.12, 1.22, 1.05)

# ---------------------------------------------------------- folding table


def reflections(pale, amount, joint=0):
    """Slanting pale streaks on a pane. They mirror about the middle of the joint,
    so they run on into a half that is turned around."""
    def make(n, c, r):
        x, y, _ = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
        s = n.math("ABSOLUTE", n.math("ADD", x, n.math("MULTIPLY", n.math("SUBTRACT", y, joint), 0.55)))
        wave = n.math("ADD", n.math("SINE", n.math("ADD", n.math("MULTIPLY", s, 0.52), 2.2)), n.math("SINE", n.math("ADD", n.math("MULTIPLY", s, 1.37), 0.6)))
        return n.mix(n.math("MULTIPLY", n.ramp(wave, 0.5, 1.3), amount), c, rgb(pale)), r, None
    return make


def folding(name, books=False):
    """A glass top in a grey tube frame, over crossed and bowed chrome legs. One
    stretcher runs on into the other half."""
    def build():
        f, k = Finish(name, bevel=0), Plan(name)
        w, t = 11, 11.4
        frame, chrome = f.steel("frame", 0x7F8C8E, 0.5, 0.2), f.chrome("leg", 0xA8ACB0, 0.3)
        outer = [(-w, -E), (w, -E), (w, 9.4), (w - 1.2, 10.6), (-w + 1.2, 10.6), (-w, 9.4)]
        # The frame turns under itself and holds the pane.
        steps = [(1.5, t - 0.3), (1.5, t - 1), (0.9, t - 1.05), (0.15, t - 0.85), (0, t - 0.55), (0.15, t - 0.2), (0.6, t), (1.5, t), (1.5, t - 0.3)]
        k.molding(outer, steps, frame, [0], hollow=True)
        pane = inset(outer, 1.45, [0])
        # The maps draw glass solid, so its gray already has the floor in it.
        glass = f.pane("pane", 0x82898B, custom=reflections(0xB4BABB, 0.55, E))
        k.molding(pane, [(0, t - 0.55), (0, t - 0.25)], glass, [0], glass, glass)
        for s in (-1, 1):
            k.tube([(x * s, 7 + s * 0.5, z) for x, z in ((-6.4, t - 0.9), (-5.7, 8.6), (-4.2, 6.7), (-1.6, 5.6), (1.6, 4.6), (4.4, 3.4), (6.6, 1.9), (7.8, 0.17))], 0.5, chrome, 6)
        k.tube([(0, 7.5, 5.1), (0, -E, 5.1)], 0.42, chrome, 6, caps=False)
        if books:
            with k.at((-1, 0.3, t), -20):
                book(k, f, "blue", 0x305D92, (4.6, 5.4, 0.6))
            with k.at((1, -8.4, t), 24):
                book(k, f, "red", 0x924134, (4.6, 4.4, 0.6))
        k.done()
    return build


# ----------------------------------------------------- glass coffee table


def rim(k, half, long, z, wood, side, glass, n=18, joined=False):
    """Half the table: a wooden rim swept round an oval, with a pane inside. A
    joined half leaves out the faces where the other half meets it."""
    out, inner = oval(half, long, n, 2.8), oval(half - 2.3, long - 2.3, n, 2.8)
    rows = []
    for (x, y), (u, v) in zip(out, inner):
        at = lambda t, h: (x + (u - x) * t, y + (v - y) * t, h)
        rows.append([at(0.12, z - 1.1), at(0, z - 0.75), at(0, z - 0.3), at(0.14, z), at(0.9, z), at(1, z - 0.15), at(1, z - 1.1)])
    k.loft(rows, lambda _, j: side if j < 2 or j > 4 else wood, caps=not joined)
    k.molding(inner, [(0.02, z - 0.65), (0.02, z - 0.3)], glass, [n], glass, glass, hollow=joined)


def coffee_finish(f, wood, side, leg, joint=0):
    return (f.wood("rim", wood, "y", 0.35), f.wood("side", side, "y", 0.3), f.pane("pane", 0x98A1A6, custom=reflections(0xC6CDD0, 0.55, joint)), f.wood("leg", leg, "z", 0.3))


def coffee_half():
    name = "glass-coffee-table-half"
    f, k = Finish(name, bevel=0), Plan(name)
    wood, side, glass, leg = coffee_finish(f, 0x8A4A28, 0xA5825E, 0x8E8A4C, E)
    rim(k, 11.2, 23.3, 5.4, wood, side, glass)
    for x in (-7.4, 7.4):
        k.tube([(x, 6, 4.4), (x * 1.03, 6.3, 2.4), (x * 1.07, 6.6, 0.12)], [1.3, 1.05, 0.8], leg, 10)
    k.done()


def wreck(name, tipped):
    """The slum tables have lost legs. One lies with its far end on the floor, the
    other has rolled onto a long side."""
    def build():
        f, k = Finish(name), Plan(name)
        wood, side, glass, leg = coffee_finish(f, 0xB4702C if not tipped else 0xAE8A5E, 0xBA9669 if not tipped else 0x79551C, 0xA88254)

        def whole(half, long):
            for yaw in (0, 180):
                with k.at((0, 0), yaw), k.within(lambda p: (p[0], p[1] + E, p[2])):
                    rim(k, half, long, 0, wood, side, glass, joined=True)

        def stump(*path):
            k.tube(path, [1.05, 0.8], leg, 10)

        if tipped:
            a = math.radians(-14)

            def roll(p):
                h = p[2] * TALL
                return (p[0] * cos(a) - h * sin(a), p[1], 3.6 + (h * cos(a) - p[0] * sin(a)) / TALL)
            with k.within(roll):
                whole(9.6, 22.6)
                stump((6.2, 14, -0.8), (7, 14.6, -5))
                stump((6.2, -14, -0.8), (8.8, -17, -4))
        else:
            with k.within(lambda p: (p[1], -p[0], p[2] + 1.2 + (22 - p[1]) * 0.1)):
                whole(10.8, 23.3)
                for x in (-6, 6):
                    stump((x, -13, -0.8), (x * 1.05, -13.6, -4.6))
        k.done(1024)
    return build


# ---------------------------------------------------------------- library

HIDDEN = "underside"
MODELS = {
    "meeting-table-middle": entry(meeting("meeting-table-middle"), "03F118 07F106", HIDDEN),
    "meeting-table-post": entry(meeting("meeting-table-post", base=True), "03F115 03F117", HIDDEN),
    "meeting-table-end": entry(meeting("meeting-table-end", end=True), "03F119 03F120 03F121 03F122 06F111", HIDDEN),
    "meeting-table-report": entry(meeting("meeting-table-report", item=report), "06F128", HIDDEN, "the blue shape is taken as a folder under a book, the green lines as pens"),
    "meeting-table-tray": entry(meeting("meeting-table-tray", item=tray), "06F129", HIDDEN, "the pale shapes are taken as a paper tray, a sheet and reading glasses"),
    "meeting-table-coffee": entry(meeting("meeting-table-coffee", item=coffee), "06F130 36F87", HIDDEN, "back of the coffee machine", "the machine is lower than drawn, to stay under the ceiling"),
    "meeting-table-folder": entry(meeting("meeting-table-folder", item=loose_folder), "06F131", HIDDEN),
    "council-table-middle": entry(council("council-table-middle"), "01F166 01F169", HIDDEN),
    "council-table-post": entry(council("council-table-post", base=True), "01F167 01F168", HIDDEN),
    "council-table-end": entry(council("council-table-end", end=True), "01F162 01F163 01F164 01F165", HIDDEN),
    "leather-counter-straight": entry(counter("leather-counter-straight", "north"), "06F55 06F56 06F57 06F58 36F37", "back"),
    "leather-counter-corner": entry(counter("leather-counter-corner", "north-west"), "06F59 06F60 06F61 06F62 36F39 36F40", "back"),
    "leather-counter-fan": entry(counter("leather-counter-fan", "north", (fan, (-3.2, -5.2), -72, FAN, ())), "06F116 36F75", "back"),
    "leather-counter-fan-side": entry(counter("leather-counter-fan-side", "south", (fan, (5.0, 5.5), -95, FAN, ())), "06F118", "back"),
    "leather-counter-phone": entry(counter("leather-counter-phone", "west", (telephone, (-3.5, -3.5), -90, PHONE, (0x303028, 0x414141))), "06F117", "back"),
    "leather-counter-printer": entry(counter("leather-counter-printer", "west", (printer, (-5.4, 1), 0, PRINTER, ())), "06F119", "back of the printer"),
    "leather-counter-printer-east": entry(counter("leather-counter-printer-east", "east", (printer, (3.4, 1), 0, PRINTER, ())), "36F77", "back of the printer"),
    "leather-counter-corner-phone": entry(counter("leather-counter-corner-phone", "south-east", (telephone, (2.6, 2.6), -10, (1.2, 1.2, 1.3), (0xBE8651, 0xA2AEAE)), (picture_frame, (-4, -7.6), -30, (1, 1, 1), ())), "06F120 36F78", "what the frame shows"),
    "leather-counter-corner-letters": entry(counter("leather-counter-corner-letters", "south-west", (letter_rack, (-4, 5.6), 0, (1, 1, 1), ())), "06F121 36F79", "the blue and white shapes are taken as letters in a rack"),
    "folding-table-half": entry(folding("folding-table-half"), "05F60 05F61 05F62 05F63", HIDDEN),
    "folding-table-books": entry(folding("folding-table-books", books=True), "06F114", HIDDEN),
    "glass-coffee-table-half": entry(coffee_half, "01F67 01F68 01F69 01F70 05F138 05F139 05F140 05F141 14F44 14F46 15F173 15F175 15F176", HIDDEN),
    "glass-coffee-table-slumped": entry(wreck("glass-coffee-table-slumped", False), "28F26 28F27", "how the wreck lies", HIDDEN),
    "glass-coffee-table-tipped": entry(wreck("glass-coffee-table-tipped", True), "28F28 28F29", "how the wreck lies", HIDDEN),
}
