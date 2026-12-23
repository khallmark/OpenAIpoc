"""Three one-off fittings: the port's louvered reception counter (08F133), the
uniform in its display case (07F27, 07F28) and the flower trellis that hangs
outside the corporate offices (07F29, 07F30)."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]


def counter(p, M, name):
    """A wide top over a front of tilted slats. The body leans in toward the top
    at the back."""
    L = 23.7
    M.hollow("dark", 0x161616)
    M.paintwork("body", 0x3E6CA4, 0x305D92, 0.4)
    M.paintwork("slat", 0x1C2C6A, 0x121C44, 0.35, bevel=0.08)
    M.paintwork("end", 0x4D8ADB, 0x3A70C0, 0.35)
    M.paintwork("strip", 0x456DCF, 0x3658B4, 0.25, bevel=0)
    back, front = [(2, 0), (8.6, 11.4)], [(11.4, 11.4), (11.4, 0)]
    inside = (0, 9, 4)
    p.face([(-L + 0.8, *back[0]), (L - 0.8, *back[0]), (L - 0.8, *back[1]), (-L + 0.8, *back[1])], inside, M.body)
    p.face([(-L + 0.8, *front[0]), (L - 0.8, *front[0]), (L - 0.8, *front[1]), (-L + 0.8, *front[1])], inside, M.dark)
    for s in (-1, 1):
        p.slice([(1.6, 0), (13.6, 0), (13.6, 11.4), (8.4, 11.4)], *sorted((s * L, s * (L - 0.8))), M.end, "x")
    for i in range(5):
        z = 0.1 + i * 2.3
        p.slice([(11.4, z + 1), (11.4, z + 1.35), (13.7, z + 0.35), (13.7, z)], -L + 0.8, L - 0.8, M.slat, "x", "lh")
    p.board((-L, 0, 11.4), (L, 14.2, 12.3), M.body, "f")
    p.board((-L, 14.2, 11.3), (L, 14.8, 12.45), M.end)
    for y in (0.5, 11.9):
        p.face([(-L + 0.2, y, 12.33), (L - 0.2, y, 12.33), (L - 0.2, y + 1.1, 12.33), (-L + 0.2, y + 1.1, 12.33)], (0, y, 0), M.strip)


class Panes(Prop):
    """Clear glass. It does not darken the corners behind it."""
    def object(self):
        ob = super().object()
        ob.visible_shadow = False
        return ob


def display(back, coat, collar, bar):
    """A wooden case, glazed on three sides, with a uniform on a stand."""
    def draw(p, M, name):
        W = 6.1
        M.timber("frame", 0x94652A, 0x65431A, "h")
        M.timber("cap", 0x866138, 0x5C4024)
        M.own("back", "suit", back, 0.85, 0.0, vary=(back, 1, 0), bevel=0)
        M.own("bar", "bar.trim", bar, 0.4, 0.5, bevel=0.08)
        M.own("coat", "coat.suit", coat, 0.8, 0.0, custom=folds, bevel=0)
        M.own("collar", "collar.suit", collar, 0.7, 0.0, bevel=0)
        M.own("badge", "gold.trim", 0xD8B060, 0.26, 0.9, bevel=0)
        p.board((-W, -W, 0), (W, W, 1.1), M.frame, "b")
        p.board((-W, -W, 16.4), (W, W, 17.4), M.frame)
        p.board((-W + 0.6, -W + 0.6, 17.4), (W - 0.6, W - 0.6, 17.85), M.cap, "b")
        for x in (-W, W - 0.9):
            for y in (-W, W - 0.9):
                p.board((x, y, 1.1), (x + 0.9, y + 0.9, 16.4), M.frame, "bt")
        p.board((-W + 0.9, -W + 0.1, 1.1), (W - 0.9, -W + 0.5, 16.4), M.back, "lrbt")
        # The jacket hangs on a post, with its sleeves at its sides.
        disc = lambda r, z, n=10: [(r * cos(i * TAU / n), r * sin(i * TAU / n), z) for i in range(n)]
        p.loft([disc(2.4, 1.1), disc(2.2, 1.45)], M.bar, (False, True))
        p.bar([(0, 0, 1.4), (0, 0, 5.8)], 0.35, M.bar, 5, False)
        ring = lambda a, b, z: [(a * cos(i * TAU / 12), b * sin(i * TAU / 12), z) for i in range(12)]
        p.loft([ring(2.9, 1.8, 5.6), ring(2.5, 1.6, 8.2), ring(3, 1.8, 11), ring(3.2, 1.7, 12.2), ring(1.9, 1.2, 13), ring(1, 1, 13.3)], M.coat, (True, False), True)
        p.loft([ring(1.05, 1.05, 13.2), ring(1.2, 1.15, 13.9)], M.collar, (False, True), True)
        for s in (-1, 1):
            path = [(s * 2.7, 0, 12.4), (s * 3.7, 0.1, 11.2), (s * 4, 0.4, 8.8), (s * 3.8, 1, 6.7)]
            p.tube([p.world(q) for q in path], lambda t: 0.98 - 0.22 * t, M.coat, 7)
        for z in (7.4, 9, 10.6):
            p.board((-0.22, 1.5, z), (0.22, 1.95, z + 0.3), M.badge, "k")
        p.board((1.2, 1.3, 11), (2.2, 1.85, 11.5), M.badge, "k")
        # Each pane is one face that looks out, so only one layer lies over the uniform.
        M.own("pane", "glass", 0xA2AEAE, 0.08, 0.0, alpha=0.15, bevel=0)
        glass = Panes("panes")
        for turn in (0, 90, -90):
            glass.at(0, 0, turn, lambda: glass.patch(-W + 0.9, 1.1, W - 0.9, 16.4, W - 0.3, M.pane))
            p.at(0, 0, turn, lambda: p.board((-0.28, W - 0.55, 1.1), (0.28, W - 0.05, 16.4), M.bar, "bt"))
        return [glass]
    return draw


def folds(n, c, r):
    """Cloth with soft upright folds."""
    s = n.noise(1.0, 4, n.scaled((0.7, 0.7, 0.12)), 0.5)
    return n.mix(n.math("MULTIPLY", n.ramp(s, 0.35, 0.65), 0.6), c, n.mix(1.0, c, (0.45, 0.45, 0.5), "MULTIPLY")), r, (s, 0.25)


def trellis(p, M, name):
    """White panels between posts, with flowers under an arched top rail."""
    crest = lambda x: 9 + 2.3 * cos(pi * x / 21)
    M.timber("post", 0x94652A, 0x65431A, "h")
    M.timber("rail", 0x94652A, 0x65431A)
    M.paintwork("panel", 0xEAE8E2, 0xD6D3CB, 0.5)
    M.own("leaf", "vein", 0x55695D, 0.7, 0.0, custom=petals, bevel=0)
    for x in (-9.2, -3.1, 3.1, 9.2):
        p.board((x - 0.4, 0.1, 0), (x + 0.4, 0.9, crest(x) + 0.3), M.post, "t")
    for x in (-6.15, 0, 6.15):
        p.board((x - 2.65, 0.2, 0.5), (x + 2.65, 0.7, 5.7), M.panel, "lr")
    xs = (-10, -6.5, -2.5, 2.5, 6.5, 10)
    p.loft([[(x, 0, crest(x)), (x, 2, crest(x)), (x, 2, crest(x) + 1), (x, 0, crest(x) + 1)] for x in xs], M.rail)
    # Six bunches of blooms, each set in leaves.
    for i, (x, tone) in enumerate(((-8, 0), (-5, 1), (-1.7, 0), (1.6, 2), (4.7, 0), (7.8, 3))):
        z = crest(x) - 1 + i % 2 * 0.3
        p.loft([[(x + 1.5 * s * cos(a + i), 1.2 + s * sin(a + i), z + h) for a in (k * TAU / 6 for k in range(6))]
                for h, s in ((-0.95, 0.35), (0, 1), (0.8, 0.6))], M.leaf, (True, False), True, tone)


def petals(n, c, r):
    """Small overlapping petals, with leaves showing between the blooms."""
    bloom, r, _ = pieces(0xD98C92, 0xE8DCC0, 0x3E8FA8)(n, c, r)
    d = n.cells(1.5)
    leafy = n.ramp(n.noise(0.9, 2), 0.52, 0.6)
    tone = n.mix(leafy, bloom, c)
    return n.mix(n.ramp(d, 0.25, 0.75), n.mix(0.25, tone, (1, 1, 0.9)), n.mix(1.0, tone, (0.35, 0.4, 0.35), "MULTIPLY")), r, (n.math("SUBTRACT", 1.0, d), 0.35)


MODELS = models({
    "louvered-counter": prop(counter, ["08F133", "08F134"], ["inside"]),
    "uniform-display-case": prop(display(0x349251, 0x59829A, 0xB0B0B0, 0x596130), ["07F28"], ["uniform", "back"]),
    "uniform-display-case-navy": prop(display(0x1A2A84, 0x305D92, 0xB0B0B0, 0x596130), ["07F27"], ["uniform", "back"]),
    "flower-trellis": prop(trellis, ["07F29", "07F30"], ["flowers"]),
})
