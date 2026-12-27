"""Webs spun into the corners between the alien buttresses, from a point on the
corner down to a frayed hem on the floor. The original files them as walls, but
nothing in their sprites is a wall. They stand in the corner x = y = 0 of a tile.

There is a bright and a streaked small web, and a large one that hangs from a
mound of hide along one side and runs out thin along the other. A second large
one is its mirror image, nearly overgrown. The maps put a small web and a large
one into one tile, so the middle of a large web stays behind that of a small one.
In the same way the streaked web covers the bright one."""

from alien_growth_parts import *

# A web from its hem to its point as (reach from the corner, height): along the
# wall at y = 0, halfway between the walls, and along the wall at x = 0.
SMALL = [(16.4, .4), (16, 1.4), (14.4, 1.95), (12, 2.5), (10, 3.2), (8, 4.5), (6, 6), (4.5, 7.7), (3.2, 9.9), (2, 11.5), (1, 13.2), (.3, 13.9)]
SMALL_MIDDLE = [(14.4, .3), (14.2, 2.2), (13, 2.85), (11, 3.15), (9, 3.5), (7.1, 4.6), (5.4, 6.1), (4, 7.8), (2.9, 9.9), (1.9, 11.5), (1, 13.2), (.3, 13.9)]
MOUND = [(23.9, .1), (23.9, 2.8), (23.7, 3.9), (22.6, 5.2), (18.8, 5.75), (16, 6.1), (13, 7.25), (10, 8.6), (7, 10.25), (4.5, 11.7), (2.5, 13.4), (1, 14.8), (.25, 15.4)]
MIDDLE = [(24, .1), (23.4, 1.6), (21.5, 2.3), (17, 2.55), (13, 2.6), (9.2, 2.75), (6.6, 3.7), (4.9, 5.2), (3.5, 7.1), (2.4, 9.3), (1.5, 11.6), (.8, 14.6), (.25, 15.4)]
THIN = [(23.9, .2), (23.6, 1.5), (21, 2.2), (18, 2.5), (16, 2.65), (14, 3), (11.5, 4.15), (9, 5.25), (6.5, 7.1), (4.2, 9.3), (2.3, 11.6), (1, 14.6), (.25, 15.4)]


class Web(Growth):
    """The sheet of a web and what lies on it. A place on it is an angle from
    0 to 1, from the wall at y = 0 to the one at x = 0, and a row from the hem up."""

    def __init__(self, name, sides, cords, swell=0.0, flip=False, seed=1):
        super().__init__(name)
        self.first, self.middle, self.last = sides
        self.swell, self.flip, self.rnd = swell, flip, random.Random(seed)
        # Where the long threads run. No two are equally far apart.
        self.cords = [0, *((i + (self.rnd.random() - .5) * .62) / cords for i in range(1, cords)), 1]

    def between(self, a):
        """The gap between two threads that holds an angle, and how far across it is."""
        i = next(i for i, b in enumerate(self.cords[1:]) if a <= b)
        lo, hi = self.cords[i:i + 2]
        return hi - lo, (a - lo) / (hi - lo)

    def on(self, a, row, out=0.0):
        side = self.first if a < .5 else self.last
        k = smoothstep(.06, .40, min(a, 1 - a))
        reach, high = (lerp(p, q, k) for p, q in zip(*(curve([(i, *p) for i, p in enumerate(line)], row) for line in (side, self.middle))))
        # The sheet sags between the threads, and most where they are far apart.
        wide, across = self.between(a)
        reach += out + self.swell * min(1, reach / 6) - .30 * wide * reach * sin(pi * across) ** 2
        t = a * pi / 2
        x, y = max(0, reach) * cos(t), max(0, reach) * sin(t)
        x, y = min(23.99, x), min(23.99, y)
        return (y, x, high) if self.flip else (x, y, high)

    def out(self, a, row):
        """The way out of the sheet, in map directions."""
        a, row, d = clamp(a, .02, .98), clamp(row, .1, len(self.middle) - 1.1), .02
        u = Vector(self.on(a + d, row)) - Vector(self.on(a - d, row))
        v = Vector(self.on(a, row + .1)) - Vector(self.on(a, row - .1))
        u.z, v.z = u.z * TALL, v.z * TALL
        n = u.cross(v).normalized()
        return tuple(-n if self.flip else n)

    def sheet(self, mat, fray, silky=lambda row, a: 1):
        """The front, and flat backs on both walls. silky says where there is
        silk, 1, and where the hide under it shows, 0."""
        spread = [lerp(p, q, k / 3) for p, q in zip(self.cords, self.cords[1:]) for k in range(3)] + [1]
        if not self.flip:
            spread.reverse()
        rings = []
        for row in range(len(self.middle)):
            ring = [self.v(self.at(self.on(a, row, -self.rnd.random() * fray if row == 0 else 0)), None, silky(row, a)) for a in spread]
            high = self.on(spread[0], row)[2]
            rings.append([*ring, self.v(self.at((0, 0, high)), None, silky(row, 0))])
        self.grid(rings, mat, wrap=True)
        self.cap(rings[0], mat, flip=True)
        self.cap(rings[-1], mat)

    def cord(self, places, wide, high, mat):
        """A thread along places on the sheet."""
        self.rib([self.on(*p) for p in places], [self.out(*p) for p in places], wide, high, mat, sink=.25)

    def spokes(self, mat, wide, high, foot=0.0):
        """The long threads, from the hem or from a row above it to the point.
        They differ in strength and wander a little."""
        top = len(self.middle) - 1
        for i, a in enumerate(self.cords):
            start, much = foot + self.rnd.random() * (1.8 if foot else .4), .55 + .75 * self.rnd.random()
            rows = [lerp(start, top - .1, k / 9) for k in range(10)]
            wave, turn = .010 * (0 < i < len(self.cords) - 1), self.rnd.random() * TAU
            size = [.35, .9, 1.1, 1, .95, .85, .75, .65, .5, .35]
            self.cord([(clamp(a + wave * sin(turn + k * 1.7), .02, .98), r) for k, r in enumerate(rows)], [wide * much * v for v in size], [high * much * v for v in size], mat)

    def rungs(self, mat, rows, wide, high, most=1.0):
        """Threads across, hung from one long thread to the next. Some are
        missing, and some end on another row than they start."""
        for row in rows:
            for p, q in zip(self.cords, self.cords[1:]):
                if self.rnd.random() > most:
                    continue
                a, b, slack = max(p, .02), min(q, .98), .2 + 2 * (q - p)
                r, t = (max(.3, row + (self.rnd.random() - .5) * 1.3) for _ in range(2))
                much = .6 + .7 * self.rnd.random()
                self.cord([(a, r), (lerp(a, b, .5), max(.2, (r + t) / 2 - slack)), (b, t)], wide * much, high * much, mat)

    def fringe(self, mat, count, long, thick, row=3.0):
        """Loose ends that run on over the floor from the hem."""
        for i in range(count):
            a = (i + .2 + .6 * self.rnd.random()) / count
            b, far = clamp(a + (self.rnd.random() - .5) * .10, 0, 1), long * (.4 + .6 * self.rnd.random())
            x, y, z = self.on(a, row, -.1)
            u, v, _ = self.on(b, 1, far)
            path = [(lerp(x, u, t), lerp(y, v, t), lerp(z, 2.06, min(1, t * 1.5)), thick * q) for t, q in ((0, .6), (.35, 1), (.7, .8), (1, .05))]
            self.limb([(clamp(p, .3, 23.7), clamp(q, .3, 23.7), z, r) for p, q, z, r in path], 4, mat, ends=(False, False))


def silk(name, pale, white, gap, foot, scale, open_, stretch=1.0, hide=None, glare=0.0):
    """Threads that branch and meet over dark gaps, fewer towards the point.
    hide has the colors of what shows where the mask has no silk. A higher glare
    gives more white."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        at = n.new("VectorMath", {0: n.pos, 1: (1, 1, stretch)}, operation="MULTIPLY").outputs[0]
        drift = n.new("VectorMath", {0: n.new("TexNoise", {"Vector": at, "Scale": .8, "Detail": 3.0}).outputs[1], 1: (1.6,) * 3}, operation="MULTIPLY").outputs[0]
        at = n.new("VectorMath", {0: at, 1: drift}, operation="ADD").outputs[0]
        big, small = n.cells(scale, "DISTANCE_TO_EDGE", vector=at), n.cells(scale * 2.1, "DISTANCE_TO_EDGE", vector=at)
        s.over(s.blot(.45, .46 - glare, .66 - glare), white, .9)
        s.over(s.ramp(s.z, 4, -1), foot, .55)
        hole = s.mul(s.ramp(big, .10, .22), s.ramp(small, .05, .13))
        s.over(s.mul(hole, s.ramp(s.z, 23, 11)), gap, open_)
        s.raise_(hole, -.8)
        if hide:
            body, dark, light = hide
            k = Skin(n, rgb(body), r)
            k.over(k.blot(.42, .38, .62), dark, .8)
            k.over(k.blot(.8, .50, .66), light, .75)
            bead = k.beads(2.2)
            k.over(k.ramp(bead, .55, .26), dark, .4)
            k.raise_(bead, .5)
            there = s.ramp(s.add(n.attr(), s.mul(s.add(n.noise(.9, 4), -.5), 1.5)), .40, .56)
            s.c, s.h = n.mix(there, k.c, s.c), s.add(s.mul(there, s.h), s.mul(s.inv(there), k.h))
        return s.done(.3)
    material(name, pale, .62, custom=paint, bevel=0)
    return name


def fibre(name, color, dark):
    """The threads themselves."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(.9, .50, .72), dark, .30)
        return s.done(.05)
    material(name, color, .55, custom=paint, bevel=0)
    return name


def close(m):
    ob = m.object()
    ob.data.set_sharp_from_angle(angle=math.radians(58))
    bake([ob], 512, occlusion=1.6)


def small(R, streaked, pale, white, gap, foot, thread):
    """A web about half a tile high and wide. The hem of each kind runs out
    further along one wall."""
    long, short = ([(q * k, z) for (q, z), k in zip(SMALL, (e, e, (1 + e) / 2, *[1] * 9))] for e in (1.15, .8 if streaked else 1))
    sides = (short, SMALL_MIDDLE, long) if streaked else (long, SMALL_MIDDLE, short)
    m = Web(R, sides, 9 if streaked else 8, swell=.35 if streaked else 0, seed=15 if streaked else 14)
    sheet = silk(f"{R}.sheet.skin", pale, white, gap, foot, .75, 1 if streaked else .95, .3 if streaked else .8, glare=.05)
    cord = fibre(f"{R}.thread.vein", thread, foot)
    m.sheet(sheet, 1.6)
    m.spokes(cord, .30, .26)
    m.rungs(cord, (2, 3.2, 4.6, 6) if streaked else (1.4, 2.2, 3, 4, 5, 6, 7.2), .20, .18, .55 if streaked else .9)
    m.fringe(cord, 13, 2.2, .26)
    close(m)


def large(R, grown, pale, white, gap, thread, body, dark, light, hem):
    """A web that fills its tile, over a mound of hide."""
    m = Web(R, (MOUND, MIDDLE, THIN), 11, flip=grown, seed=18 if grown else 16)
    sheet = silk(f"{R}.sheet.skin", pale, white, gap, hem, .5, .8, .4, (body, dark, light))
    cord = fibre(f"{R}.thread.vein", thread, body)

    def silky(row, a):
        # The hem is pale all along a clear web, and only under the mound of an overgrown one.
        if row < 3:
            return smoothstep(.72, .34, a) if grown else row < (1 if a < .15 else 2)
        if grown:
            return .6 * (a < .2 and 5 < row < 10)
        return smoothstep(3.6, 5.4, row)
    m.sheet(sheet, 1.4, silky)
    m.spokes(cord, .36, .30, 3.2)
    m.rungs(cord, (5.5, 7) if grown else (4.8, 5.6, 6.6, 7.8, 9), .22, .20, .4 if grown else .85)
    m.fringe(cord, 9, .9, .24, 2)
    close(m)


SMALL_LOOKS = {
    # the tags, then: pale, white, gap, foot and thread for the bright and for the streaked web
    "amber": ("40L14 40R14", "40L15 40R15", (0xEFE6A2, 0xFFFDE2, 0x967149, 0xBE9C48, 0xFFFAD8), (0xE4CB7E, 0xF8F2C8, 0x794930, 0xB48C38, 0xF4E8B4)),
    "violet": ("43R14", "43L15 43R15", (0xDCD8DE, 0xFFFFFF, 0xA682BA, 0xAE8EB4, 0xFFFFFF), (0xCDBCCB, 0xFAF6FA, 0x713C61, 0xA682BA, 0xF4EEF4)),
    "lime": ("44R14", "44R15", (0xF4F09C, 0xFFFFE0, 0x86863C, 0xA09A44, 0xFFFFD2), (0xE2DE88, 0xFFFFC8, 0x5E662E, 0x92903C, 0xF8F6B4)),
    "olive": ("45L14 45R14", "45L15 45R15", (0xEDE6B0, 0xFFFDE8, 0x858046, 0x989050, 0xFFFDE2), (0xDFD598, 0xF9F5D4, 0x5E6632, 0x928A48, 0xF4EDC6)),
}
LARGE_LOOKS = {
    # the tags, then: pale, white, gap, thread, body, dark, light and hem for the clear and for the overgrown web
    "amber": ("40L16 40R16", "40R18", (0xEEE08E, 0xF8F0B8, 0x6D4230, 0xF0E8BC, 0x866138, 0x65382B, 0xBA9669, 0xD8C67C), (0xCFAA5D, 0xE7E38A, 0x643622, 0xB08A56, 0x84592F, 0x5F331F, 0xAE8656, 0xE2DA99)),
    "violet": ("43R16", "43R18", (0xE2DCE6, 0xFFFFFF, 0x693D5A, 0xF6F2F8, 0x895C83, 0x6C385B, 0xA682BA, 0xD0CCD4), (0xC7C0CC, 0xFFFFFF, 0x6D395D, 0xA682BA, 0x835479, 0x66345A, 0xA682BA, 0xE2E0E2)),
    "lime": ("44L16", "44R18", (0xF8F090, 0xFFFFB6, 0x50562B, 0xFFFFC8, 0x68743A, 0x4F5329, 0x929A61, 0xD0BE75), (0xCFAA5D, 0xFFFFBE, 0x4F5229, 0x8E955A, 0x626C34, 0x474C24, 0x8A9058, 0xE5DC98)),
    "olive": ("47L16 47R16", "46L18 46R18", (0xEADFAE, 0xF8F0DA, 0x50582B, 0xF6EFCA, 0x6A7634, 0x4D532B, 0x929A61, 0xC8C2A2), (0xBEBA9A, 0xF2EEDC, 0x4F522A, 0x8E955E, 0x626C34, 0x474C24, 0x8A9058, 0xD8D3BD)),
}
GUESS = ["the backs, which lie on the walls of the corner", "the bottom, which stands in the floor"]
MODELS = {}
for look, (bright, streaked, first, second) in SMALL_LOOKS.items():
    MODELS[f"alien-web-bright-{look}"] = (lambda R=f"alien-web-bright-{look}", c=first: small(R, False, *c), prop(bright, GUESS))
    MODELS[f"alien-web-streaked-{look}"] = (lambda R=f"alien-web-streaked-{look}", c=second: small(R, True, *c), prop(streaked, GUESS))
for look, (clear, grown, first, second) in LARGE_LOOKS.items():
    MODELS[f"alien-web-mound-{look}"] = (lambda R=f"alien-web-mound-{look}", c=first: large(R, False, *c), prop(clear, GUESS))
    MODELS[f"alien-web-overgrown-{look}"] = (lambda R=f"alien-web-overgrown-{look}", c=second: large(R, True, *c), prop(grown, GUESS))
