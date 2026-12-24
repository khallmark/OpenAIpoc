"""Bookcases: open oak cases of three shelves, in straight pieces and in corners.

Sprites 01F195 to 01F210 and 07F143 to 07F152. A double case is two halves whose
open ends meet in the middle. The end of a case that looks along +x is stained
dark, as in the sprites, and so are the books of the cases that front that way."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]

HALF, DEEP = 11.999, 10.7
LEG = DEEP - HALF
SHELVES = (11.9, 6.8, 1.75)
SET, END, LIP = .3, 1.1, .45  # how far the ends start and stop, and the shelves stand back

# Width, height, tone, and degrees of lean to the left. A lone width is a gap, and
# a list of tones is a pile lying flat.
ROWS = (
    ((2.2, 3.7, 0), (2.2, 3.7, 0), (1.6, 3.2, 1), (2.6, 4, 1), (1.5, 3.6, 2), (1.5, 3.6, 2), (1.5, 3.3, 3, 11), (.8,), (2.2, 3.9, 3), (2.2, 3.9, 3), (1.8, 3.4, 2)),
    ((1.9, 3.9, 0), (2.6, 3.5, 0), (1.8, 3.9, 1), (1.8, 3.9, 1), (1.8, 3.9, 1), (1,), (1.5, 3.1, 2), (2.2, 4, 2), (1.7, 3.6, 3), (1.7, 3.6, 3), (1.7, 3.6, 3), (1.4, 3.2, 2, 9)),
    ((1.9, 3.8, 0), (2.7, 4, 1), (1.5, 3.3, 0), (2.1, 3.7, 1), (1.5, 3.4, 2, 12), (2, 3.9, 2), (2, 3.9, 2), (.4,), (5, (3, 4, 3)), (1.7, 3.8, 1)),
)

# The label, the pages and the last book of each shelf at an open end, then the tones
# of each shelf from the top down.
PALE, WORN = (0xC7CBC7, 0xCFBAA6, 0x305D92, 0x8A8E92, 0x4A5048), (0x967149, 0x928669, 0x453A52, 0x651818, 0x46202E)
BRIGHT = PALE, (0x2861D3, 0x305D92, 0xCB1C0C, 0x9E180C), (0x305D92, 0xBEBA9A, 0x713C61, 0xBEBEBE), (0x305D92, 0x9E180C, 0xCB1C0C, 0xEFEFEF, 0x65C3AA)
SWAPPED = PALE, (0x9E180C, 0xCB1C0C, 0x305D92, 0x2861D3), (0x928669, 0xBEBEBE, 0x514941, 0xBEBA9A), (0xEFEFEF, 0xCB1C0C, 0x9E180C, 0x305D92, 0x65C3AA)
NAVY = PALE, (0x456DCF, 0x344171, 0x3449CB, 0xA66555), (0x344171, 0xBAA28A, 0x49384D, 0xA26D82), (0x344171, 0x0C1879, 0xA66555, 0xEFEFEF, 0x65C3AA)
BURGUNDY = WORN, (0x1C1810, 0x651818, 0x495D55, 0x512830), (0x494951, 0x5D2C34, 0x651818, 0x495D55), (0x101010, 0x410804, 0x494951, 0x5D2C34, 0x1C1810)
INKY = WORN, (0x34344D, 0x101010, 0x0C1879, 0x512830), (0x495D55, 0x101010, 0x382C41, 0x495141), (0x651818, 0x1C1810, 0x495141, 0x595151, 0x651818)
FOREST = WORN, (0x34344D, 0x410804, 0x512830, 0x344171), (0x512830, 0x0C3C28, 0x651818, 0x495D55), (0x492030, 0x410804, 0x185151, 0x344171, 0x410804)
GILT = 0xB8944E


def corner(kinds):
    """The edges of an L, starting at the notch: front, back, closed end or open end."""
    return [(p, k) for p, k in zip(((LEG, LEG), (LEG, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF), (HALF, LEG)), kinds)]


def straight(left, right):
    d = DEEP / 2
    return [((-HALF, -d), "b"), ((HALF, -d), right), ((HALF, d), "f"), ((-HALF, d), left)]


def bookcase(outline, looks=(), stained=None, stain=0x7A4548, mirror=False):
    """`looks` holds the books of each front, and `stained` is the edge with a dark end."""
    n = len(outline)
    edges = []
    for i, (p, kind) in enumerate(outline):
        q = outline[(i + 1) % n][0]
        length = math.dist(p, q)
        t = ((q[0] - p[0]) / length, (q[1] - p[1]) / length)
        edges.append(SimpleNamespace(p=p, kind=kind, length=length, t=t, n=(-t[1], t[0])))
    for i, e in enumerate(edges):
        e.last, e.next = edges[i - 1], edges[(i + 1) % n]
        e.notch = e.last.t[0] * e.t[1] - e.last.t[1] * e.t[0] < 0
    # The grain follows each leg of a corner.
    leg = lambda i: "dx"[(i > 2) != mirror] if n == 6 else "x"

    def draw(p, M, name):
        for along in "xd" if n == 6 else "x":
            M.timber("board_" + along, 0x9C6F49, 0x764F31, along)
        for across in "xd" if n == 6 else "d":
            for kind, light, dark in (("oak", 0x9A6D46, 0x704A2D), ("dark", stain, 0x4A262B)):
                M.own(f"{kind}_{across}", "paint", light, .55, 0.0, custom=planks(light, dark, 2.7, across, "h", -HALF), bevel=.12)
        M.own("lining", "paint", 0x2E2118, .8, 0.0, custom=wood(0x1C130C, "h"), bevel=0)
        colors = [GILT, *[c for look in looks for row in look for c in row]]
        if looks:
            M.own("cloth", "suit", colors[0], .62, 0.0, custom=pieces(*colors[1:]), bevel=.12)
        if mirror:
            p.frames.append(lambda q: (q[1], q[0], q[2]))

        def along(e, make):
            p.within(lambda q: (e.p[0] + q[0] * e.t[0] + q[1] * e.n[0], e.p[1] + q[0] * e.t[1] + q[1] * e.n[1], q[2]), make)

        def clear(e, size, notch):
            return notch if e.notch else size[e.last.kind], e.length - (notch if e.next.notch else size[e.next.kind])

        def slab(rings, back, end, wrap="f", face=None):
            """A board of the whole footprint. The edges in `wrap` follow each ring's
            setback, and `face` covers its top and bottom."""
            def at(z, cut):
                inset = lambda e: cut if e.kind in wrap else {"b": back, "c": end, "o": 0}[e.kind]
                return [(e.p[0] + inset(e.last) * e.last.n[0] + inset(e) * e.n[0], e.p[1] + inset(e.last) * e.last.n[1] + inset(e) * e.n[1], z) for e in edges]
            rows = [at(*r) for r in rings]
            for a, b in zip(rows, rows[1:]):
                for i, e in enumerate(edges):
                    j = (i + 1) % n
                    m = [(a[i][k] + b[j][k]) / 2 for k in range(3)]
                    p.face([a[i], a[j], b[j], b[i]], (m[0] + e.n[0], m[1] + e.n[1], m[2]), getattr(M, "board_" + leg(i)))
            for r, z in ((rows[0], 9), (rows[-1], -9)):
                for i in (0, 3) if n == 6 else (0,):
                    ids = {0: (0, 1, 2, 3), 3: (0, 3, 4, 5)}[i]
                    p.face([r[k] for k in ids], (r[ids[1]][0], r[ids[1]][1], r[0][2] + z), face or getattr(M, "board_" + leg(i)))

        # A kick board, three shelves, dark inside when they are empty, and a thick top that covers the ends.
        slab([(0, .85), (1, .85)], .5, SET + .4)
        for z in SHELVES:
            slab([(z - .75, LIP), (z, LIP)], .5, SET + .4, face=None if looks else M.lining)
        slab([(16.3, .1), (16.42, 0), (17.6, 0), (17.8, .2)], 0, 0, "fc")

        for i, e in enumerate(edges):
            across = "d" if (abs(e.t[1]) > .5) != mirror else "x"
            if e.kind == "c":
                a, b = clear(e, {"f": SET, "b": 0}, 0)
                along(e, lambda: p.board((a, SET, 0), (b, END, 16.3), getattr(M, ("dark_" if i == stained else "oak_") + across), "bt"))
            elif e.kind == "b":
                a, b = clear(e, {"c": END, "o": 0, "b": .3, "f": LIP}, -.65)
                # Books hide what reaches through the back. Without them it has to stand in
                # front of the globe of a wall lamp, which ends 6.65 from the wall.
                along(e, lambda: p.board((a, .3, 0), (b, .65 if looks else 6.9, 16.3), M.lining, "bt"))

        # Seen from the front, a row starts at the far end of its edge. At an outside
        # corner the first row stops behind the end of the second.
        for row, e in enumerate([e for e in edges if e.kind == "f"] if looks else ()):
            face = 1 - row if mirror else row
            first = 1 + sum(len(r) for look in looks[:face] for r in look)
            a, b = clear(e, {"c": END + .05, "o": .05, "b": .75, "f": 1.1 if row else 8.1}, -1.1 if e.last.kind == "f" else .05)
            shown = [e.next.kind not in "cb", e.last.kind not in "cb"]
            along(e, lambda: p.within(lambda q: (b - q[0], q[1], q[2]), lambda: fill(p, M.cloth, looks[face], first, row * 5, b - a, shown)))
    return draw


def fill(p, mat, look, first, skip, room, shown):
    """The three shelves of one front. `first` is the tone of its label."""
    tone = first + len(look[0])
    for level, (z, row, colors) in enumerate(zip(SHELVES, ROWS, look[1:])):
        x, stand = 0, []
        for i, (w, *rest) in enumerate(row[skip:] + row[:skip]):
            if not rest:
                x += w
                continue
            h, *more = rest
            if isinstance(h, tuple):
                if x + w <= room:
                    for j, t in enumerate(h):
                        p.board((x + .1 + j % 2 * .3, 1.2 + j % 3 * .3, z + j * .72), (x + w - .15 - j % 3 * .35, 7.6, z + j * .72 + .7), mat, "fb", tone + t)
                    x += w
                continue
            t, lean = more[0], math.radians(more[1] if len(more) > 1 else 0)
            tip = h * STEP * sin(lean)
            wide = w * cos(lean) + tip
            if x + wide <= room:
                stand.append((x, x + wide, tip, lean, w - .05, h, 1.05 + i * 7 % 5 * .14, t, i % 3 != 1))
                x += wide + .01
        if room - x > .6:
            w = min(room - x, 1.5)
            stand.append((room - w, room, 0, 0, w - .05, 3.5, 1.2, 3, False))
        for i, (x, X, tip, lean, w, h, d, t, titled) in enumerate(stand):
            # A side is drawn only where it shows past the next book.
            def bare(j, gap):
                if not 0 <= j < len(stand):
                    return shown[j >= 0]
                other = stand[j]
                return gap(other) > .1 or lean or other[3] or h > other[5] + .1 or d < other[6] - .2
            sides = bare(i - 1, lambda o: x - o[1]), bare(i + 1, lambda o: o[0] - X)
            move = lambda q: (x + tip + q[0] * cos(lean) - q[2] * STEP * sin(lean), q[1], z + q[0] * sin(lean) / STEP + q[2] * cos(lean))
            last = i == 0 and shown[0] or i == len(stand) - 1 and shown[1]
            p.within(move, lambda: book(p, mat, w, h, d, first + 2 + level if last else tone + t, first, sides, titled))
        tone += len(colors)


def book(p, mat, w, h, d, tone, label, sides, titled):
    """A rounded spine, the page edges on top, and one gilt line under a pasted label."""
    plan = [(0, d + .26), (w * .2, d), (w * .8, d), (w, d + .26)]
    inside = (w / 2, 5, h / 2)
    levels = [0, h * .14, h * .14 + .16, h * .58, h * .82, h] if titled else [0, h]
    for k, (z, Z) in enumerate(zip(levels, levels[1:])):
        for j, ((a, c), (b, e)) in enumerate(zip(plan, plan[1:])):
            ink = 0 if titled and k == 1 else label if titled and k == 3 and j == 1 else tone
            p.face([(a, c, z), (b, e, z), (b, e, Z), (a, c, Z)], inside, mat, ink)
    for side, x in zip(sides, (0, w)):
        if side:
            p.face([(x, d + .26, 0), (x, 7.7, 0), (x, 7.7, h), (x, d + .26, h)], inside, mat, tone)
    p.face([(0, 7.7, h), *[(x, y, h) for x, y in plan], (w, 7.7, h)], inside, mat, label + 1)


HIDDEN = ["back", "book titles"]
RIGHT = 1  # the end of a straight case that looks along +x on a south wall
MODELS = models({
    "bookcase-bright": prop(bookcase(straight("c", "c"), [SWAPPED], RIGHT), ["01F196", "07F145"], HIDDEN),
    "bookcase-bright-left": prop(bookcase(straight("c", "o"), [BRIGHT]), ["01F204", "01F210"], HIDDEN),
    "bookcase-bright-right": prop(bookcase(straight("o", "c"), [BRIGHT], RIGHT), ["01F203", "01F209"], HIDDEN),
    "bookcase-navy-right": prop(bookcase(straight("o", "c"), [NAVY], RIGHT, 0x1E1916), ["07F147"], HIDDEN),
    "bookcase-dark": prop(bookcase(straight("c", "c"), [INKY]), ["01F201", "07F144"], HIDDEN),
    "bookcase-burgundy": prop(bookcase(straight("c", "c"), [BURGUNDY]), ["07F143"], HIDDEN),
    "bookcase-burgundy-right": prop(bookcase(straight("o", "c"), [BURGUNDY]), ["01F206", "07F150"], HIDDEN),
    "bookcase-green-left": prop(bookcase(straight("c", "o"), [FOREST]), ["01F205", "07F149"], HIDDEN),
    "bookcase-empty-left": prop(bookcase(straight("c", "o")), ["07F151"], ["back"]),
    "bookcase-empty-right": prop(bookcase(straight("o", "c")), ["07F152"], ["back"]),
    "bookcase-corner-inside": prop(bookcase(corner("fcbbcf"), [BURGUNDY, BRIGHT], 4), ["01F195"], HIDDEN),
    "bookcase-corner-outside": prop(bookcase(corner("bcffcb"), [BURGUNDY, BRIGHT]), ["01F197"], HIDDEN),
    "bookcase-corner-west": prop(bookcase(corner("bcfbcf"), [BRIGHT, BURGUNDY], mirror=True), ["01F198"], HIDDEN),
    "bookcase-corner-east": prop(bookcase(corner("bcfbcf"), [BRIGHT, BURGUNDY], 1), ["01F199"], HIDDEN),
})
