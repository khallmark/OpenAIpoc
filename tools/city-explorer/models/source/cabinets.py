"""Cabinets of flats and offices: the red lacquer cabinet (14F75, 15F143), the
marble vanity (14F81, 15F149), the glass-fronted cabinet (14F87), the bedside
cabinet (14F107) and the legged cabinet (14F116), with their slum copies."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]


def lacquer(p, M, name):
    """Gilt bands and a round lock plate. The sprites leave one side in shadow;
    it is taken to be the same red."""
    L, D = 17, 12.4
    M.own("red", "paint", 0x7E1522, 0.16, 0.0, vary=(0x5E0E18, 0.12, 0.25), grime=(0x1E0406, 0.4))
    M.own("felt", "suit", 0x617138, 0.9, 0.0, vary=(0x53622F, 0.9, 0.6))
    M.own("edge", "trim", 0xBA6128, 0.35, 0.7)
    M.own("gilt", "gold.trim", 0xD8B060, 0.26, 0.9, bevel=0.08)
    M.own("gap", "dark", 0x140C0A, 0.8, 0.0, bevel=0)
    p.board((-L, 0, 0), (L, D, 10.3), M.red, "bt")
    p.board((-L - 0.1, 0, 10.3), (L + 0.1, D + 0.8, 11), M.felt, "b")
    p.board((-L, D, 9.85), (L, D + 0.7, 10.3), M.edge, "kt")
    for s in (-1, 1):
        a, b = sorted((s * 11.6, s * (L + 0.2)))
        for z in (0.6, 2.3, 7.5, 9.1):
            p.board((a, D, z), (b, D + 0.2, z + 0.4), M.gilt, "k")
            c, d = sorted((s * L, s * (L + 0.2)))
            p.board((c, 0.5, z), (d, D, z + 0.4), M.gilt, "f" + ("r" if s < 0 else "l"))
        p.patch(s * 11.2 - 0.3, 0, s * 11.2 + 0.3, 9.85, D + 0.03, M.gap)
    # The doors stand proud of the frame, with a gilt border and a dark seam.
    p.front(-10.8, 0, 10.8, 9.8, D, M.red, 0.7)
    for z in (1.5, 8.8):
        p.board((-10.45, D + 0.7, z), (10.45, D + 0.9, z + 0.4), M.gilt, "k")
    for x in (-10.2, 10.2):
        p.board((x - 0.25, D + 0.7, 1.9), (x + 0.25, D + 0.9, 8.8), M.gilt, "kbt")
    p.patch(-0.12, 1.9, 0.12, 8.8, D + 0.74, M.gap)
    p.loft([[(a, D + y, b) for a, b in ring(14, r, 0, 5.4)] for y, r in ((0.7, 1.9), (0.95, 1.9), (1.2, 1.45))], M.gilt, (False, True))
    p.board((-0.85, D + 1.2, 5.15), (0.85, D + 1.45, 5.65), M.gap, "k")


def vanity(p, M, name):
    """A mosaic pedestal, a knee hole under the rounded end, a three-part arched
    mirror and a lamp at each end."""
    D = 13.6
    M.own("marble", "claw", 0xB2B4B0, 0.2, 0.0, custom=marble(0x6E6A66, 0x8C928E))
    M.own("dark", "dark", 0x283030, 0.7, 0.0, bevel=0)
    M.timber("case", 0x5C4230, 0x3E2A1D, "h")
    M.own("gilt", "gold.trim", 0xCFAA5D, 0.26, 0.9, bevel=0.08)
    M.own("tile", "paint", 0x2861D3, 0.15, 0.0, custom=mosaic(-1 if p.frames else 1), bevel=0)
    M.own("mirror", "visor", 0xB4C6D2, 0.05, 1.0, bevel=0)
    M.own("lamp", "claw", 0xF4F0E2, 0.25, 0.0, bevel=0)

    def plan(e):
        curve = [(12.5 + (10 - e) * sin(a), (D - e) * cos(a)) for a in (math.radians(v) for v in (18, 36, 54, 72, 90))]
        return [(-20.6 + e, 0), (-20.6 + e, D - 4), (-19.6 + e, D - 1.4), (-17 + e, D - e), (12.5, D - e), *curve]
    p.slice(plan(0.5), 0, 0.9, M.dark, "h", "lh")
    p.slice(plan(0.2), 0.9, 1.3, M.marble, "h", "l")
    p.board((-15, 0.6, 1.3), (12.4, D - 1, 7.7), M.case, "btf")
    p.patch(-15, 1.3, 12.4, 7.7, D - 1, M.tile)
    for x in (-15, -1.55, 11.9):
        p.board((x, D - 1, 1.3), (x + 0.5, D - 0.75, 7.7), M.gilt, "kbt")
    p.board((12.4, 0.6, 1.3), (21.4, 1.2, 7.7), M.dark, "lbt")
    p.slice(plan(0.5), 7.7, 8.1, M.dark, "h", "h")
    p.slice(plan(0), 8.1, 8.6, M.marble, "h", "l")
    # The mirror stands on the marble against the wall.
    rise = lambda x: 11.4 + 5.7 * math.sqrt(max(0, 1 - (x / 20.5) ** 2))
    arch = [(-20.2 * cos(pi * i / 8), rise(20.2 * cos(pi * i / 8))) for i in range(9)]
    outline = [(-20.2, 8.6), *arch, (20.2, 8.6)]
    p.face([(x, 1, z) for x, z in outline], (0, 0, 12), M.mirror)
    p.face([(x, 0.2, z) for x, z in outline], (0, 1, 12), M.case)
    p.bar([(x, 0.8, z) for x, z in outline], 0.6, M.gilt, 4, False)
    for x in (-7.5, 7.5):
        p.board((x - 0.45, 1, 8.6), (x + 0.45, 1.6, rise(x)), M.gilt, "kbt")
    for x in (-21.6, 21.6):
        p.board((x - 0.35, 1.05, 0), (x + 0.35, 1.75, 14.6), M.case, "bt")
        p.loft([[(x + r * cos(i * TAU / 8), 1.4 + r * sin(i * TAU / 8), z) for i in range(8)] for z, r in ((14.4, 0.6), (14.8, 1.3), (15.5, 1.35), (16, 0.7))],
               M.lamp, (False, True), True)


def mosaic(way):
    """Two inlaid squares, each with a gilt diamond round a pale one."""
    return lambda n, c, r: inlay(n, c, r, way)


def inlay(n, c, r, way):
    x = n.new("SeparateXYZ", {0: n.pos}).outputs
    # The two squares meet at x = -1.3 and are 13.7 wide.
    u = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", n.math("ADD", n.math("MULTIPLY", x[0], way), 15), 13.7)), 0.5))
    v = n.math("ABSOLUTE", n.math("DIVIDE", n.math("SUBTRACT", x[2], 4.5 * STEP), 6.4 * STEP))
    d = n.math("ADD", u, v)
    below = lambda a: n.math("LESS_THAN", d, a)
    edge = n.math("GREATER_THAN", n.math("MAXIMUM", u, v), 0.455)
    tone = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.5, 3), 0.35, 0.7), 0.5), c, rgb(0x1C47A8))
    for size, color in ((0.40, 0xCFAA5D), (0.32, 0xCFBAA6), (0.14, 0x2861D3)):
        tone = n.mix(below(size), tone, rgb(color))
    return n.mix(edge, tone, rgb(0xCFAA5D)), r, None


def glazed(short=0):
    """Sliding glass doors in a teal frame, left open at one end. Rows of them
    meet end to end; the short one stops before the wall beside it."""
    def draw(p, M, name):
        L, R, D = 11.6, 11.6 - short, 14.2
        M.own("marble", "claw", 0xB6B6B4, 0.22, 0.0, custom=marble(0x7C7F80, 0x9C9E9E))
        M.paintwork("frame", 0x38AA9A, 0x267F74, 0.35, bevel=0.1)
        M.paintwork("stile", 0x349251, 0x246B3A, 0.35, bevel=0.1)
        M.own("shelf", "claw", 0xA9B5B5, 0.3, 0.0, bevel=0.1)
        M.hollow("inside", 0x2A3434)
        M.own("pane", "visor", 0x758ECF, 0.08, 0.1, vary=(0x8FA6DE, 0.12, 0.7), bevel=0)
        p.casing((-L, 0, 0), (R, D, 8), M.marble, M.inside, [(-L + 0.8, 0.9, R - 0.8, 7.5, 13.2)], "tb")
        p.board((-L, 0, 8), (R, D + 0.3, 8.8), M.marble)
        for z, Z in ((0.35, 0.95), (7.4, 8)):
            p.board((-L + 0.1, D, z), (R - 0.1, D + 0.25, Z), M.frame, "k")
        for x in (-L + 0.1, R - 0.8):
            p.board((x, D, 0.95), (x + 0.7, D + 0.25, 7.4), M.frame, "kbt")
        end = R - 4.4
        half = (-L + 0.8 + end) / 2
        for x, X, y in ((-L + 0.8, half + 0.4, D - 0.5), (half - 0.4, end, D - 1)):
            p.board((x, y - 0.3, 0.9), (X - 0.5, y, 7.5), M.pane, "lrbt")
            p.board((X - 0.5, y - 0.3, 0.9), (X, y + 0.15, 7.5), M.stile, "bt")
        p.board((-L + 0.8, 1, 4), (R - 0.8, D - 2, 4.3), M.shelf, "lrk")
    return draw


def bedside(worn=False):
    """A frosted window above an open shelf. The red blur in the shelf is drawn
    as a clock."""
    def draw(p, M, name):
        W, D = 5.9, 11.6
        M.timber("wood", *((0x866138, 0x5C4024) if worn else (0xD8B28A, 0xB58A62)), "h")
        M.timber("top", *((0x966949, 0x674630) if worn else (0xCBA55A, 0xA17C3C)))
        M.hollow("inside", 0x1C2014 if worn else 0x553924)
        M.own("pane", "visor", 0xE2E2DE if worn else 0xA2AEAE, 0.3, 0.0, vary=(0xC6C8C4 if worn else 0xC0CACA, 0.4, 0.6), bevel=0)
        M.own("clock", "red.paint", 0x61513C if worn else 0x9E1C10, 0.3, 0.2, bevel=0.08)
        M.own("dial", "claw", 0xE6E0D0, 0.4, 0.0, bevel=0)
        p.casing((-W, 0, 0), (W, D, 9.5), M.wood, M.inside, [(-W + 1, 0.9, W - 1, 4.3, 8)], "tb")
        p.board((-W - 0.05, 0, 9.5), (W + 0.05, D + 0.3, 10.2), M.top)
        # The window is a pane behind a frame of four strips.
        p.patch(-W + 1, 5.3, W - 1, 8.7, D + 0.02, M.pane)
        for x, z, X, Z in ((-W, 8.7, W, 9.5), (-W, 5, -W + 1, 8.7), (W - 1, 5, W, 8.7)):
            p.board((x, D, z), (X, D + 0.25, Z), M.wood, "kbt" if Z < 9 else "kt")
        p.board((-W, D, 4.4), (W, D + 0.3, 5.2), M.top, "k")
        p.loft([[(a, D - 3.6 + y, b) for a, b in ring(14, r, 0, 2.6)] for y, r in ((0, 1.8), (1.3, 1.9))], M.clock, (True, False))
        p.loft([[(a, D - 3.6 + y, b) for a, b in ring(14, r, 0, 2.6)] for y, r in ((1.3, 1.9), (1.5, 1.6))], M.dial, (False, True))
        for x in (-1.2, 1.2):
            p.board((x - 0.3, D - 3.4, 0.9), (x + 0.3, D - 2.4, 1.7), M.clock, "bt")
    return draw


def legged(state="shut"):
    """Two doors on a thin frame, with a shelf slung near the floor. Against the
    west wall the right door is missing. The slum copy has a broken top, a
    snapped shelf and a door on one hinge."""
    def draw(p, M, name):
        L, D, broken = 13.6, 9.6, state == "broken"
        M.timber("frame", 0x634732, 0x42301F, "h", bevel=0.1)
        M.timber("wood", *((0x866138, 0x573D23) if broken else (0xBA9669, 0x8F6D45)), "h")
        M.timber("top", *((0x8A643B, 0x573D23) if broken else (0xD6B188, 0xAE8660)))
        M.hollow("inside", 0x1C2014 if broken else 0x2C2828)
        if broken:
            M.own("door", "paint", 0x5A5E5C, 0.6, 0.0, custom=chipped(0x7A5A3A, 0.4))
        else:
            M.timber("door", 0xBE9A6C, 0x8F6D45, "h")
        M.own("knob", "claw", 0xB4BEBE if broken else 0xBA6128, 0.25, 0.0, bevel=0)
        for x in (-L + 0.35, L - 0.35):
            for y in (0.35, D - 0.35):
                p.board((x - 0.35, y - 0.35, 0), (x + 0.35, y + 0.35, 10.4), M.frame, "bt")
            p.board((x - 0.3, 0.7, 0.2), (x + 0.3, D - 0.7, 0.65), M.frame, "kf")
        hole = {"shut": [], "open": [(0.3, 5.4, L - 1.1, 10, 7.5)], "broken": [(2.9, 5.4, L - 1.1, 10, 7.5)]}[state]
        p.casing((-L + 0.7, 0.3, 5), (L - 0.7, D - 0.5, 10.4), M.wood, M.inside, hole, "t")

        def door(x, X, at):
            p.front(x, 5.4, X, 10, D - 0.5, M.door, 0.4)
            p.knob(at, D - 0.1, 8.2, 0.95, M.knob)
        door(-L + 1, 2.6 if broken else -0.1, -L + 2.7)
        if state == "shut":
            door(0.1, L - 1, 6.6)
        if not broken:
            p.board((-L, 0, 10.4), (L, D + 0.2, 11), M.top)
            p.board((-L + 0.7, 0.5, 2.3), (L - 0.7, D - 0.4, 2.85), M.top, "lr")
            return
        # The front board of the top is whole. The one behind has lost a piece.
        p.board((-L, D / 2, 10.4), (L, D + 0.2, 11), M.top)
        p.slice([(-L, 0), (5, 0), (5.6, 1.2), (4.4, D / 2 - 0.08), (-L, D / 2 - 0.08)], 10.4, 11, M.top, "h")
        p.board((8.6, 0, 10.4), (L, D / 2 - 0.08, 11), M.top)
        for s in (-1, 1):
            p.slice([(s * (L - 0.7), 2.9), (s * (L - 0.7), 2.4), (s * (3.4 if s < 0 else 2), 0.05), (s * (2.2 if s < 0 else 0.8), 0.1), (s * (3 if s < 0 else 1.8), 0.6)],
                    0.8, D - 0.6, M.top)
        p.at(L - 1.2, D - 0.4, 166, lambda: p.board((0, -0.4, 4.2), (8.6, 0, 8.8), M.door))
    return draw


MODELS = models({
    "red-lacquer-cabinet": prop(lacquer, ["14F75", "14F76", "15F143", "15F144", "15F145"], ["back", "shadowed side"]),
    "marble-vanity": prop(vanity, ["14F81", "14F82"], ["back"]),
    "marble-vanity-mirrored": prop(vanity, ["15F149", "15F150"], ["back"], True),
    "glass-front-cabinet": prop(glazed(), ["14F88", "15F158"], ["back", "inside"]),
    "glass-front-cabinet-mirrored": prop(glazed(), ["14F89", "15F157"], ["back", "inside"], True),
    "glass-front-cabinet-short": prop(glazed(3), ["14F87"], ["back", "inside"], True),
    "bedside-cabinet": prop(bedside(), ["14F107", "50F125"], ["back", "clock"]),
    "bedside-cabinet-worn": prop(bedside(True), ["28F199"], ["back", "clock"]),
    "legged-cabinet": prop(legged(), ["14F118", "14F119"], ["back"]),
    "legged-cabinet-open": prop(legged("open"), ["14F116", "14F117"], ["back"]),
    "legged-cabinet-broken": prop(legged("broken"), ["28F187", "28F188"], ["back"]),
})
