"""The webs of stretched flesh that close the openings inside the alien ships.

Two kinds are whole and repeat along a wall. The others are what is left at the
sides of a hole. Sprites 53R18 to 53R21, 54R22, 54R23, 58L22 and 58L23.

A web is drawn on the plane of its wall: u runs along the wall, 24 to a tile, and
heights count the map's 20 steps a floor. A strand is a line of (u, height,
radius), and strands that meet flow into each other. Every strand that leaves a
tile does so at one of four heights, so any two webs join. It crosses the edge
square, and the skin is cut flat there."""

from ufo_fitting_parts import *

USES = SHARED
DEEP = 1.0  # the middle of the skin, into the room from the wall's plane
THICK = 0.95  # half of the thickest skin
SEEN = 1.25  # The camera sees what stands this deep further back along the wall, and lower.
# Where strands cross a tile's edge: the heights of JOINT in ufo_webs.py, whose webs stand
# next to these. SEEN lifts every strand, so the numbers below start that much lower.
A, B, C, D = (height - SEEN / 2 for height in (19.3, 13.9, 8.4, 1.9))


def left(height, r):
    return (-3, height, r), (0.6, height, r)


def right(height, r):
    return (23.4 - SEEN, height, r), (27, height, r)  # level by the edge, which SEEN moves


# name: tag, colors, strands, raised cords, and spots of other colors.
WEBS = {
    "ufo-web-flesh": ("53R20", "flesh", (
        ((*left(A, 1.0), (5, 18.4, 2.2)),
         ((6.5, 20.5, 3.2), (8, 18, 4.6), (8.6, 15.2, 4.4), (8.4, 13.2, 3.9), (10.6, 11.2, 3.7), (13.2, 9.4, 3.7), (15.2, 7, 3.3), (15.2, 4.6, 3.4), (14.4, 3, 2.4)),
         ((12, 17, 1.9), (15.5, 16.7, 1.5), (18.4, 15.6, 1.1), (20.8, 14, 1.3), (21, 11.8, 1.1), (20.2, 9.9, 1.6), (16, 9.7, 2)),
         ((16.6, 17.1, 0.7), (18.6, 18, 0.45), (20.6, 18.6, 0.75), *right(A, 0.9)),
         ((20.8, 13.6, 1.3), *right(B, 1.3)), ((20, 9.6, 1.3), (21.8, 8.6, 1), *right(C, 1.1)),
         (*left(B, 1.2), (3, 13.4, 1.3), (6, 13.8, 2)),
         (*left(C, 1.4), (2.6, 8, 1.3), (6, 9.5, 1.1), (10, 10.2, 1.8)),
         ((2.7, 7.6, 1), (3, 5.6, 0.5), (3.6, 3.6, 0.9), (4.4, 2.6, 1.2)),
         (*left(D, 1.6), (4, 1.9, 1.7), (9, 2.4, 1.8), (14, 3.2, 2)),
         ((16.4, 3.4, 1.4), (18.4, 2.2, 0.8), (20.4, 1.2, 0.8), *right(D, 0.9)))),
        (((3, 19.2, 0.4), (7.6, 18.4, 0.6), (11.5, 16.8, 0.7), (16.5, 16.5, 0.5)),
         ((10.6, 18.2, 0.4), (10, 14.6, 0.7), (11.6, 11.4, 0.8), (14.2, 9, 0.8), (16.2, 6.8, 0.7), (15.6, 3.6, 0.5)),
         ((5.6, 15.4, 0.4), (7, 12.8, 0.6), (9.6, 10.6, 0.6), (13, 7.4, 0.5)),
         ((4, 1.8, 0.5), (9, 2.4, 0.6), (13.6, 3.6, 0.4))),
        ((0xA56657, 0.9, 1.7, ((10.6, 18), (12.2, 17), (13.6, 16.7), (15, 16.6), (16.6, 16.3), (10.2, 13.2), (10.8, 12.2), (12.2, 10.6), (13.4, 9.8), (14.4, 9), (15.6, 8.2), (16.2, 7.4), (15.4, 3.8))),
         (0x4A4A34, 1.0, 2.6, ((8, 17.2), (8.4, 16.2), (8.4, 13.2), (8.6, 12.2), (12.6, 3), (10.8, 1.8))))),
    "ufo-web-dark-right": ("53R21", "dark", (
        ((*left(A, 1.0), (3, 18.2, 1.3), (6.4, 17.8, 1.2), (8.8, 17.6, 0.7), (10.4, 16, 0.5), (12, 14.7, 0.9)),
         ((2.6, 18, 1.4), (2.6, 16, 1.3), (2.2, 14, 1.5), (4.2, 12.6, 1.5), (5.8, 11.6, 1.8), (5.4, 10, 1.9), (5, 8.2, 2.3), (4.8, 6.4, 1.8), (3.2, 4.6, 0.9), (2.7, 2.8, 0.8), (2.8, 1.2, 1.1)),
         (*left(B, 1.4), (2.2, 13.6, 1.4)), (*left(C, 1.4), (4, 7.8, 1.7)),
         ((8.6, 12.4, 1.4), (11, 13.6, 1.3), (14.4, 14.2, 1.2), (17.4, 14.2, 1.9), (20.4, 12.9, 1.7), (21.6, 11, 1.7), (21.2, 9, 1.6), (19.6, 7.3, 1.6), (15.4, 6.4, 1.4), (11, 6.8, 1.4), (8.6, 8.4, 1.4), (8, 10.4, 1.6), (8.6, 12.4, 1.4)),
         ((5, 12.4, 1.2), (8.6, 12.4, 1.3)), ((5.4, 10.2, 1.6), (8, 10.4, 1.4)),
         (*right(A, 1.0), (21, 18.3, 1.3), (18.4, 17.4, 1.4), (17.8, 15.4, 1.7)),
         ((20.8, 12.8, 1.6), *right(B, 1.5)), ((20, 7.5, 1.6), *right(C, 1.2)),
         ((4, 5.9, 1.3), (9.6, 5.9, 1.4), (15.8, 6, 1.5)),
         ((9.8, 5.6, 1.6), (10.4, 3.6, 1.3), (10.4, 1.2, 1.5)), ((16.8, 5.8, 1.7), (17.4, 3.4, 1.1), (17.6, 1.2, 1.2)),
         (*left(D, 1.2), (9, 0.8, 1.3), (16, 0.9, 1.3), *right(D, 1.3)))),
        (((2.6, 18.4, 0.4), (2.8, 15, 0.6), (5.6, 11.6, 0.6), (5, 7.6, 0.6), (3.4, 4.4, 0.4)),
         ((9, 12.6, 0.4), (13.6, 14, 0.6), (18.4, 13.8, 0.7), (21.4, 11, 0.6), (20.6, 8, 0.6), (15.4, 6.4, 0.5), (10.4, 6.6, 0.6), (7.8, 9.4, 0.6), (9, 12.6, 0.4)),
         ((21, 18.8, 0.4), (18.2, 16.8, 0.6), (17.4, 14.4, 0.5))),
        ((0x713C61, 1.0, 2.7, ((1, 18.9), (3, 18.6), (5, 18), (7, 17.6), (4, 7.4), (4.4, 6.2), (3.4, 5.2), (0.6, 1), (17.6, 1), (23, 0.8))),
         (0x34342A, 0.8, 2.2, ((3, 15.6), (5.6, 12), (5.4, 9.4), (4.6, 8), (8, 6), (17, 15.4), (18.4, 17.6), (21, 18.8), (17.6, 13.6), (12, 1), (21, 1)))) ),
    "ufo-web-torn-flap": ("53R18", "mixed", (
        ((*left(A, 1.0), (4, 18.3, 2.3), (8.6, 18.7, 2.1), (11.4, 18.8, 1.1)),
         ((6, 18, 2.4), (5.4, 16.2, 1.8), (4.6, 15, 1.2), (2.6, 14.2, 0.8), *left(B, 0.9)[::-1]),
         (*left(C, 1.3), (3, 7.9, 1.3), (5, 7.6, 1.3), (5.2, 6, 1.3), (5.2, 4.6, 1.6)),
         ((5.2, 8.6, 0.9), (5.4, 10.2, 0.2)), ((5.6, 15, 0.8), (6.4, 13.8, 0.25)),
         (*left(D, 1.2), (2.6, 2.4, 1.2), (5.6, 3.3, 1.7), (10, 3.7, 1.3), (15, 3.5, 1.05), (20, 3.1, 0.8), (23.7, 2.8, 0.3)))),
        (((1.6, 19, 0.4), (5, 18.2, 0.7), (5.2, 16, 0.5)), ((5.2, 7.2, 0.4), (5.2, 4.6, 0.6), (8, 3.6, 0.6), (15, 3.4, 0.4))),
        ((0x3A3930, 0.9, 2.4, ((8, 19), (8.4, 17.4), (7.6, 16), (6, 14.8), (6.4, 7), (5.6, 5), (12, 4.2), (17, 3.4), (22, 3))),)),
    "ufo-web-torn-hem": ("53R19", "mixed", (
        (((11.2, 19.4, 0.25), (12.5, 17.6, 0.5), (14.4, 15.8, 0.8), (16.8, 14.8, 1.4), (19.4, 13.6, 1.3), (22, 12.8, 1.1), *right(B, 1.1)),
         (*right(A, 0.9), (20.6, 18.4, 0.9), (18.8, 17.6, 0.7), (18.4, 15.6, 1.2)),
         ((21.8, 12.6, 1), (22.4, 11, 0.5), (22.4, 9.4, 0.5), (22.4, 8.2, 0.9), *right(C, 1.2)),
         ((22.4, 7.8, 0.9), (19.8, 7, 1.2), (18.4, 5.6, 1), (18.5, 3.6, 1.3), (19, 1.8, 1.4)),
         ((3.2, 3.1, 0.2), (6, 1.9, 0.4), (9.6, 1.6, 1), (14, 1.3, 1.2), (19, 1.3, 1.2), *right(D, 1.1)),
         ((9, 2, 0.6), (12.6, 3, 0.35)))),
        (((14.6, 15.8, 0.3), (17.6, 14.4, 0.6), (21.4, 12.8, 0.4)), ((18.6, 6, 0.4), (18.8, 2.6, 0.6), (15, 1.4, 0.5), (10, 1.6, 0.4))),
        ((0x36352A, 0.9, 2.2, ((11.4, 19), (12.8, 17.2), (20, 18.6), (18.6, 17), (22, 12.6), (22.4, 10.4), (22, 8), (19.4, 6.8), (18.8, 5.4), (14, 16))),)),
    "ufo-web-torn-stump": ("54R22", "dark", (
        ((*left(A, 1.0), (4, 18.4, 2), (8.4, 18, 3), (13.2, 17.8, 1.7), (17, 17.4, 0.9), (20, 18.1, 0.25)),
         ((8.4, 17.6, 3), (7.4, 15.4, 2.9), (6.8, 13.2, 2.4), (7, 11.4, 1.3), (7.2, 10, 1.5), (5.4, 8.9, 1), (2.6, 7.9, 1.2), *left(C, 1.3)[::-1]),
         (*left(B, 1.5), (3, 13, 1.4), (6.4, 13.2, 1.8)),
         ((2.8, 7.4, 1.2), (2.9, 5.6, 0.6), (3.4, 3.8, 0.8), (4.4, 2.6, 1.2)),
         (*left(D, 1.6), (4, 1.6, 1.6), (9, 2, 1.5), (12.4, 3, 1.5), (13.2, 4.6, 1.1), (12.6, 7.2, 0.2)))),
        (((3, 19, 0.4), (8, 18, 0.7), (7.6, 14.6, 0.7), (7.2, 10.4, 0.5)), ((8.4, 18, 0.5), (13, 17.8, 0.5)), ((3, 1.6, 0.4), (8.6, 2, 0.6), (12.6, 3.6, 0.4))),
        ((0x713C61, 0.8, 2.4, ((0.6, 1), (3, 1), (5.6, 1.2), (8, 1.4))),
         (0x35352A, 0.8, 2.2, ((9.4, 18.4), (11, 17.2), (15, 17.6), (6, 13.6), (7.4, 11.4), (12, 4.4), (10, 2.6))))),
    "ufo-web-torn-post": ("54R23", "dark", (
        (((11.2, 19.4, 0.25), (12.6, 17.6, 0.5), (13.8, 15.8, 0.8), (15.4, 14.8, 1.6), (18.4, 14.4, 1.7), (20.8, 13.2, 1.6), *right(B, 1.4)),
         ((15.6, 14.4, 1.4), (12.2, 13.3, 0.7)),
         (*right(A, 1.0), (21, 18.2, 1.1), (19.2, 17, 1.1), (18, 15, 1.5)),
         ((21.8, 12.6, 1.5), (21.4, 10.6, 1), (21, 9.2, 1), (20.8, 7.6, 1.7), (19.6, 5.8, 1.2), (19.2, 4, 0.5), (19.2, 2.8, 0.6), (19.4, 1.4, 1.2)),
         ((21, 7.7, 1.5), *right(C, 1.4)),
         ((10.7, 0.9, 0.7), (13.8, 1.2, 1.2), (18, 1.1, 1.3), *right(D, 1.4)), ((14.6, 1.4, 0.8), (15.4, 2.6, 0.4)))),
        (((14.4, 15.4, 0.3), (18.4, 14.4, 0.6), (21.6, 12.4, 0.6), (21.2, 9.4, 0.5), (20.6, 7.2, 0.6), (19.4, 5.2, 0.3)), ((13, 1.1, 0.4), (19, 1.2, 0.6))),
        ((0x713C61, 0.8, 2.4, ((16.4, 1), (18.4, 0.8), (21, 1), (23.4, 1))),
         (0x35352A, 0.8, 2.2, ((20.6, 14), (22, 12.6), (18, 15), (20.8, 18.8), (20.4, 5.4), (20.4, 7.6), (13, 1.2))))),
    "ufo-web-torn-stump-left": ("58L22", "shade", (
        ((*right(A, 1.1), (20.4, 18.6, 2.6), (18.6, 17.6, 2.3), (14.8, 17.3, 1), (10.6, 17.7, 0.4)),
         ((20.6, 18.6, 2.6), (20, 16, 2.8), (20.4, 14, 1.9), (20.4, 12, 1.3), (20.5, 10, 1.2), (21.6, 8.6, 1), *right(C, 1)),
         ((20.6, 13.2, 1.5), *right(B, 1.1)),
         ((22.6, 7.6, 0.8), (22.5, 5.4, 0.45), (21.8, 3.2, 1)),
         ((16, 7, 0.2), (15.8, 5.2, 1.4), (16.4, 3.6, 1.6), (19.4, 2.5, 2), (21.4, 1.4, 1.6), *right(D, 1.2)))),
        (((21, 19, 0.4), (19.6, 16.4, 0.7), (20.4, 12.6, 0.6), (20.6, 9.6, 0.4)), ((16, 5, 0.4), (17.4, 3.2, 0.6), (21, 1.8, 0.5))),
        ((0x34302A, 0.8, 2.4, ((19, 17.6), (20.4, 14.6), (16, 4.4), (20, 2.2))),)),
    "ufo-web-torn-post-left": ("58L23", "shade", (
        ((*left(A, 1.0), (2.4, 18, 1.2), (3.6, 16.6, 1.2), (5.4, 15, 1.6), (7.6, 15.2, 1.2), (9.4, 17, 0.6), (11, 19.2, 0.45)),
         (*left(B, 1.3), (3, 13, 1.4), (6, 14, 1.8), (10.4, 13.6, 1)),
         ((2, 12.6, 1.4), (1.7, 11, 1.1), (2, 9.6, 0.9), (2.3, 7.8, 1.7), (3.1, 6.2, 1), (3.8, 4.4, 0.7), (4, 3, 0.8), (5, 1.6, 1.3)),
         (*left(C, 1.4), (2.4, 7.6, 1.7)),
         (*left(D, 1.5), (5, 1, 1.5), (10, 1.1, 1.4), (13.4, 1.2, 0.6)))),
        (((2.6, 18, 0.4), (5.4, 15, 0.6), (3, 12.8, 0.6), (2.2, 9, 0.5), (3, 6.4, 0.4)), ((2, 1.2, 0.5), (8, 1.2, 0.6))),
        ((0x34302A, 0.8, 2.4, ((5, 15), (2.4, 12.6), (2.4, 7.6), (6, 1.4))),)),
}

# Base color, its dark and light blotches, and how much shows of them.
TONES = {
    "flesh": (0x76385A, 0x43212F, 0x964A7C),
    "mixed": (0x5C2B45, 0x2E1A24, 0x6E4060),
    "dark": (0x1D1818, 0x0F0A11, 0x2F2D24),
    "shade": (0x100D0B, 0x080608, 0x1A1611),
}


class Web(Flesh):
    """The skin over strands on a wall's plane, as thick as they are wide up to
    THICK, with raised cords along both sides."""

    def __init__(self, tag, strands, cords):
        super().__init__(1.6)
        # Light passes a wall that covers at most half of its edge, and this one's block does.
        self.start = 12.01 if tag == "54R23" else 0.003
        self.swap = tag[2] == "L"
        self.strands, self.cords = ([[(u, z * T, r) for u, z, r in line] for line in some] for some in (strands, cords))
        # skin() only takes its extent from these.
        reach = (2.4, 12.6, 16.8) if self.swap else (12.6, 2.4, 16.8)
        self.shapes = [("lump", (np.array(self.to(12, 10 * T, DEEP)), np.array(reach)), "web", 1)]

    def to(self, u, high, deep):
        """A wall that runs along the map's y lies on the other side of the diagonal."""
        return (deep - 12, 12 - u, high) if self.swap else (u - 12, 12 - deep, high)

    def back(self, p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        return (12 - y, z, x + 12) if self.swap else (x + 12, z, 12 - y)

    @staticmethod
    def line(q, a, b):
        a, b, ra, rb = np.array(a[:-1]), np.array(b[:-1]), a[-1], b[-1]
        t = np.clip(((q - a) @ (b - a)) / max(1e-9, (b - a) @ (b - a)), 0, 1)
        return np.sqrt(((q - a - t[..., None] * (b - a)) ** 2).sum(-1)) - (ra + (rb - ra) * t)

    @staticmethod
    def join(a, b, k):
        h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1)
        return a + (b - a) * h - k * h * (1 - h)

    def flat(self, u, z):
        q, out = np.stack([u - SEEN, z - SEEN / 2 * T], -1), None
        for strand in self.strands:
            # The segments of one strand bend smoothly, but only add to the web once.
            own = None
            for a, b in zip(strand, strand[1:]):
                e = self.line(q, a, b)
                own = e if own is None else np.minimum(own, e)
            out = own if out is None else self.join(out, own, self.blend)
        return out - 0.25

    def field(self, p):
        u, z, deep = self.back(p)
        # The skin sways, except where it meets its neighbor.
        calm = np.clip(np.minimum(u, 24 - u) / 5, 0, 1)
        deep = deep - DEEP - 0.25 * calm * (1 + np.sin(0.42 * u + 0.31 * z))
        out = np.hypot(np.maximum(self.flat(u, z) + THICK, 0), deep) - THICK
        for cord in self.cords:
            for a, b in zip(cord, cord[1:]):
                e = self.line(np.stack([u - SEEN, z - SEEN / 2 * T, np.abs(deep)], -1), (a[0], a[1], THICK + 0.25 - a[2], a[2]), (b[0], b[1], THICK + 0.25 - b[2], b[2]))
                out = self.join(out, e, 0.5)
        for wall in (self.start - u, u - 23.997, 0.003 - z, z - 19.99 * T):
            out = np.maximum(out, wall)
        return out


def skin(name, tone, web, spots):
    base, dark, light = TONES[tone]

    def paint(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.22, 0.42, 0.62), dark, 0.75)
        s.over(s.blot(0.38, 0.52, 0.7), light, 0.6)
        for color, inner, outer, points in spots:
            at = [web.to(u + SEEN, (z + SEEN / 2) * T, DEEP + side) for u, z in points for side in (-0.9, 0.9)]
            s.over(s.mul(s.near(at, inner, outer), s.blot(0.7, 0.2, 0.5)), color, 0.9)
        fibre = n.noise(1.0, 4, n.scaled((1.5, 1.5, 0.45)))
        s.over(s.ramp(fibre, 0.56, 0.34), dark, 0.45)
        s.gloss(s.blot(0.6, 0.4, 0.7), -0.12)
        s.raise_(fibre, 0.8)
        s.raise_(n.noise(1.6, 3), 0.3)
        return s.done(0.3)
    material(f"{name}.skin", base, 0.46, custom=paint, grime=(0x120C10, 0.45), bevel=0, grime_size=1.6)
    return f"{name}.skin"


def build(name):
    tag, tone, strands, cords, spots = WEBS[name]

    def make():
        web, m = Web(tag, strands, cords), Mesh("web")
        web.skin(m, skin(name, tone, web, spots), 0.36, round(sum(math.hypot(b[0] - a[0], (b[1] - a[1]) * T) for s in strands for a, b in zip(s, s[1:])) * 22))
        # Keep it in the tile, and give the flat cuts at the tile's edges their own normals.
        m.verts = [Vector((max(-11.998, min(11.998, p.x)), max(-11.998, min(11.998, p.y)), max(0.004, min(19.99 * T, p.z)))) for p in m.verts]
        ob = m.object()
        ob.data.set_sharp_from_angle(angle=math.radians(50))
        bake([ob], 512, occlusion=3.0, margin=4)
    return make


MODELS = {name: (build(name), prop(row[0], inferred=["the side away from the camera", "the skin's thickness"])) for name, row in WEBS.items()}
