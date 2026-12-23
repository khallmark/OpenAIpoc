"""Shelves: the wall units of flats and offices, and the open warehouse racks.

Sprites 05F124 to 05F127 and their copies in the apartments, and 30F163 to
30F167. The wall unit has two sets of contents, one for each facing."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]

# ------------------------------------------------------------- wall shelving
L, TIP, D, TOP = 18, 21.2, 9.3, 17.2
LEVELS = [1.4, 6.5, 10.5, 13.2, 15.2]
TEAL, NAVY, STEEL, BLUE, MOSS, RED, PLUM, PINK = range(8)
BOOKS = (0x206171, 0x1A2470, 0x516979, 0x344171, 0x495141, 0x9E2018, 0x49384D, 0xB0486E)


def binding(n, c, r):
    """Cloth in eight colors, with two gilt lines at each shelf's height."""
    c, r, h = pieces(*BOOKS[1:])(n, c, r)
    z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
    k = None
    for level in LEVELS[:3]:
        for up in (0.9, 2.2 if level != 10.5 else 1.5):
            line = n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", z, (level + 0.45 + up) * STEP)), 0.13)
            k = line if k is None else n.math("MAXIMUM", k, line)
    return n.mix(n.math("MULTIPLY", k, 0.8), c, rgb(0xCFAA5D)), r, None


def wall_shelving(contents):
    def draw(p, M, name):
        M.timber("wood", 0xA1705A, 0x74452F, "h")
        M.timber("shelf", 0xA8765E, 0x7A4B35, "x")
        M.timber("back", 0x6E472C, 0x4A2C1A, "h")
        M.own("cloth", "suit", BOOKS[0], 0.7, 0.0, custom=binding, bevel=0.1)
        M.own("vase", "claw", 0xA2AEAE, 0.25, 0.0, vary=(0x7C8A90, 0.8, 0.6), bevel=0)

        p.board((-TIP, 0, TOP), (TIP, D + 0.4, 17.9), M.shelf)
        p.board((-L - 0.35, 0.1, LEVELS[0]), (L + 0.35, 0.5, TOP), M.back, "lrbt")
        for x in (-L, -6, 6, L):
            p.board((x - 0.35, 0.1 if abs(x) == L else 0.5, LEVELS[0]), (x + 0.35, D - 0.2, TOP), M.wood, "kbt")
        for x in (-L, L):
            for y in (1, D - 1):
                p.board((x - 0.5, y - 0.5, 0), (x + 0.5, y + 0.5, LEVELS[0]), M.wood, "bt")
        # Each shelf is one board whose cut corners carry on past the case.
        half = [(TIP, 0.2), (TIP, D - 1.8), (TIP - 1.6, D - 0.1)]
        plan = [*half, *[(-x, y) for x, y in half[::-1]]]
        for z in LEVELS:
            p.slice(plan, z, z + 0.45, M.shelf, "h")
        for x, i in ((-12, 3), (0, 3), (12, 3), (-12, 4), (2, 4)):
            p.board((x - 0.2, 0.5, LEVELS[i] + 0.45), (x + 0.2, D - 0.5, (LEVELS + [TOP])[i + 1]), M.wood, "kbt")
        contents(p, M)
    return draw


def books(p, M, x, level, row):
    """A row of books from x, each (width, height, color). Every other one stands
    back, and a side is drawn only where it shows past the next book."""
    z = LEVELS[level] + 0.45
    front = [(-9, 0), *[(-0.45 * (i % 2), h) for i, (_, h, _) in enumerate(row)], (-9, 0)]
    covers = lambda other, book: other[0] >= book[0] and other[1] >= book[1]
    for i, (w, h, color) in enumerate(row):
        book = front[i + 1]
        hide = "kb" + "l" * covers(front[i], book) + "r" * covers(front[i + 2], book)
        p.board((x, D - 5.7, z), (x + w - 0.05, D - 1 + book[0], z + h), M.cloth, hide, color)
        x += w


def vase(p, M, x, level, r, h):
    z = LEVELS[level] + 0.45
    p.loft([[(a, D - 3.5 + (b - z) * STEP, z + h * t) for a, b in ring(6, r * s, x, z)] for s, t in ((0.6, 0), (1, 0.42), (0.38, 0.85), (0.55, 1))],
           M.vase, (False, True), True)


def drawer(p, M, x, X, level):
    z, Z = LEVELS[level] + 0.55, LEVELS[level + 1] - 0.1
    p.board((x, D - 0.9, z), (X, D - 0.3, Z), M.plum, "kb")
    p.loft([[(a, y, b) for a, b in ring(5, r, (x + X) / 2, (z + Z) / 2)] for y, r in ((D - 0.3, 0.65), (D + 0.35, 0.5))], M.shelf, (False, True), True)


def reading(p, M):
    books(p, M, -16.6, 1, [(2.4, 3.3, TEAL), (1.1, 3.2, NAVY), (1.1, 3.2, STEEL), (1.1, 3.1, NAVY), (1.2, 3.2, STEEL), (1.2, 3.1, NAVY), (1.3, 3.2, BLUE)])
    books(p, M, 8.4, 2, [(1, 2, NAVY), (1.2, 2, STEEL), (1, 2.1, BLUE), (1.2, 1.9, TEAL), (1.2, 2, BLUE), (1.2, 2, STEEL)])
    books(p, M, 12, 0, [(1.4, 3.8, TEAL), (1.1, 3.6, STEEL), (1.3, 3.8, TEAL), (1, 3.7, STEEL)])
    vase(p, M, 9, 1, 1.7, 2.7)
    vase(p, M, 14.2, 1, 1.4, 3.1)


def keeping(p, M):
    M.paintwork("plum", 0x67324F, 0x452036)
    for x, X, level in ((-17.5, -12.1, 0), (-11.9, -6.5, 0), (6.5, 11.9, 1), (12.1, 17.5, 1), (12.1, 17.5, 0)):
        drawer(p, M, x, X, level)
    books(p, M, -17.3, 1, [(1.4, 3.3, TEAL), (1.3, 3.2, MOSS), (1.1, 3.3, RED), (1.4, 3, PLUM), (1.3, 3.2, TEAL), (1.2, 3.1, MOSS), (1.5, 3.2, PINK)])
    books(p, M, 9.8, 2, [(1, 2, PINK), (1, 1.9, RED), (1.2, 2, TEAL)])
    vase(p, M, 8.2, 2, 0.9, 2.1)
    vase(p, M, 15, 2, 1.2, 1.9)


# -------------------------------------------------------------------- racks


def rack(wide, high, shelves, side, board, steel=False):
    """Two uprights and open shelves. The turned sprites show daylight between
    the shelves, so there is no back."""
    def draw(p, M, name):
        if steel:
            M.own("side", "plate", side, 0.42, 0.6, wear=(0xD8DAD8, 0.2), bevel=0.1)
            M.own("board", "shelf.plate", board, 0.45, 0.55, wear=(0xB4B8BC, 0.2), bevel=0.1)
        else:
            M.timber("side", side[0], side[1], "h", 0.65)
            M.timber("board", board[0], board[1], "x", 0.65)
        x, t, deep = wide / 2, 0.65, 8
        for a, b in ((-x, -x + t), (x - t, x)):
            p.board((a, 0, 0), (b, deep, high), M.side)
        for i in range(shelves):
            z = i * (high - 0.55) / (shelves - 1)
            p.board((-x + t, 0.12, z), (x - t, deep - 0.12, z + 0.55), M.board, "lr")
            if i:
                # A lip stiffens the front of each raised shelf.
                p.board((-x + t, deep - 0.6, z - 0.35), (x - t, deep - 0.12, z), M.board, "lrt")
    return draw


HIDDEN = ["back"]
MODELS = models({
    "wall-shelving-books": prop(wall_shelving(reading), ["05F124", "05F125", "14F30", "14F31", "15F184"], HIDDEN),
    "wall-shelving-drawers": prop(wall_shelving(keeping), ["05F126", "05F127", "14F32", "14F33"], HIDDEN),
    "warehouse-rack": prop(rack(21.6, 17.9, 5, (0xA67961, 0x7A513D), (0x9C735B, 0x6E4A38)), ["30F163"], []),
    "warehouse-rack-oak": prop(rack(21.6, 17.9, 5, (0x9A7058, 0x6A4934), (0x8A654D, 0x5C3E2B)), ["30F165"], []),
    "warehouse-rack-maroon": prop(rack(20.3, 17.9, 5, (0x54363A, 0x342024), (0x5E3C41, 0x3C2529)), ["30F164"], []),
    "warehouse-rack-low": prop(rack(20.4, 9.4, 3, 0x5C6064, 0x7A8290, True), ["30F167"], []),
    "warehouse-rack-low-pale": prop(rack(20.4, 9.4, 3, 0xC2C6C2, 0x6A6C6C, True), ["30F166"], []),
})
