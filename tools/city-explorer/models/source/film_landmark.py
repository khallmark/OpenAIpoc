"""A model landmark on a green grid board of three by three tiles: a glazed hall, a
stone block with a white roof, and a tower. Most sets on the maps have only the foot
of the tower. Three have its dome and a green monster climbing it, and one of those
stands the tower on the back corner. Some sets lack a row or a tile, so the rear row
of the plain set holds nothing but board."""

from film_parts import *

USES = ["film_parts.py"]

# The buildings stand at an angle: ALONG follows their fronts and BACK leads into them.
ALONG, BACK = (0.52, -0.8542), (-0.8542, -0.52)
HALL, BLOCK = ((42, 71.4), 19, 16), ((59, 54.9), 21, 22)  # front corner, width and depth
FOOT, ROOF, SIDE = 19.6, 32.4, 17.0


def spot(p, a, b):
    return p[0] + ALONG[0] * a + BACK[0] * b, p[1] + ALONG[1] * a + BACK[1] * b


def plan(site, out=0.0):
    p, w, d = site
    return [spot(p, -out, -out), spot(p, w + out, -out), spot(p, w + out, d + out), spot(p, -out, d + out)]


def shrink(site, e):
    p, w, d = site
    return spot(p, e, e), w - 2 * e, d - 2 * e


class Wall:
    """Where a point lies on the walls of a building: u along the wall, z over the floor."""

    def __init__(self, n, pen, site):
        p, self.w, self.d = site
        px, py, self.z = xyz(n)[:3]
        x, y = n.math("SUBTRACT", px, p[0] - pen.center[0]), n.math("SUBTRACT", n.math("SUBTRACT", pen.center[1], py), p[1])
        dot_ = lambda v: n.math("ADD", n.math("MULTIPLY", x, v[0]), n.math("MULTIPLY", y, v[1]))
        self.a, self.b, self.n = dot_(ALONG), dot_(BACK), n
        nx, ny, nz = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs
        facing_ = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("MULTIPLY", nx, ALONG[0]), n.math("MULTIPLY", ny, ALONG[1])))
        self.side = n.math("GREATER_THAN", facing_, 0.6)
        self.front = n.math("MULTIPLY", n.math("LESS_THAN", self.b, 0.5), n.math("SUBTRACT", 1.0, self.side))
        self.upright = n.math("LESS_THAN", n.math("ABSOLUTE", nz), 0.5)
        pick = lambda s, f: n.math("ADD", n.math("MULTIPLY", self.side, s), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, self.side), f))
        self.u, self.wide = pick(self.b, self.a), pick(self.d, self.w)

    def cell(self, pitch):
        k = self.n.math("MAXIMUM", 1.0, self.n.math("ROUND", self.n.math("DIVIDE", self.wide, pitch)))
        return self.n.math("FRACT", self.n.math("MULTIPLY", self.n.math("DIVIDE", self.u, self.wide), k))

    def rows(self, lo, hi, count):
        lo, hi = (lo - FLOOR) * TALL, (hi - FLOOR) * TALL
        v = self.n.math("DIVIDE", self.n.math("SUBTRACT", self.z, lo), (hi - lo) / count)
        return self.n.math("FRACT", v), inside(self.n, self.z, lo, hi)


def panes(pen, site, pitch, lo, hi, count, glass, frame, share=(0.24, 0.76, 0.16, 0.8)):
    """Rows of windows in pale frames, sunk into the wall."""
    def make(n, c, r):
        w = Wall(n, pen, site)
        v, band = w.rows(lo, hi, count)
        u, (a, b, d, e) = w.cell(pitch), share
        hit = lambda g, h: n.math("MULTIPLY", n.math("MULTIPLY", inside(n, u, a - g, b + g), inside(n, v, d - h, e + h)), n.math("MULTIPLY", band, w.upright))
        pane, rim_ = hit(0, 0), hit(0.07, 0.05)
        c = n.mix(pane, n.mix(rim_, c, rgb(frame)), rgb(glass))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", pane, 0.45)), (n.math("SUBTRACT", rim_, n.math("MULTIPLY", pane, 2.0)), 0.07)
    return make


def stone(n, c, r):
    h = n.noise(1.6, 3)
    return n.mix(n.math("MULTIPLY", n.ramp(h, 0.4, 0.7), 0.18), c, rgb(0x6A6660)), r, (n.noise(5.0, 2), 0.02)


def flat_roof(pen, site, z, mat, floor):
    """An overhanging white roof with a kerb round it."""
    ring = lambda e, h: [(*p, h) for p in plan(site, -e)]
    pen.rim([ring(0.5, z), ring(-0.6, z), ring(-0.6, z + 1.2), ring(0.5, z + 1.2), ring(0.5, z + 0.5)], mat)
    pen.part()
    p, w, d = site
    pen.face(ring(0.5, z + 0.5), (*spot(p, w / 2, d / 2), z - 3), floor)


def walls(pen, site, z, Z, mat, out=0.0, caps=False):
    pen.loft([[(*p, h) for p in plan(site, out)] for h in (z, Z)], mat, caps)


def boards(pen, s, x, y, w, d):
    """The green board, ruled in lighter lines every half tile."""
    def ruled(n, c, r):
        px, py, _ = xyz(n)[:3]
        line = 0.0
        for v, at in ((px, pen.center[0]), (py, pen.center[1])):
            u = n.math("FRACT", n.math("DIVIDE", n.math("ADD", v, at + 6.0), 12.0))
            line = n.math("MAXIMUM", line, n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", u, 0.5)), 0.04))
        return n.mix(line, c, rgb(0x349251)), r, (line, 0.04)
    pen.box((x + 0.02, y + 0.02, 2), (x + w - 0.02, y + d - 0.02, 2.35), s.new("board", "paint", 0x173616, 0.7, custom=ruled, bevel=0))


def hall(pen, s):
    white, tiles = s.white, s.new("roof", "paint", 0xC9CBC9, 0.6, bevel=0)

    def glazed(n, c, r):
        w = Wall(n, pen, HALL)
        z = w.z
        # Blue glass strips down the sides, and on the front an arch between black doors.
        strip = n.math("MULTIPLY", n.math("MULTIPLY", w.side, inside(n, w.cell(3.2), 0.14, 0.86)), inside(n, z, 1.0, 14.6))
        c = n.mix(strip, c, n.mix(n.math("GREATER_THAN", n.math("SINE", n.math("MULTIPLY", w.u, 1.96)), 0.0), rgb(0x00289A), rgb(0x59829A)))
        du, spring = n.math("SUBTRACT", w.a, 9.5), 7.2
        dz = n.math("MAXIMUM", 0.0, n.math("SUBTRACT", z, spring))
        reach = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", du, du), n.math("MULTIPLY", dz, dz)))
        arch = lambda radius: n.math("MULTIPLY", n.math("LESS_THAN", reach, radius), w.front)
        bars = n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("DIVIDE", du, 3.05), 0.5)), 0.5)), 0.05)
        bars = n.math("MAXIMUM", bars, n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", z, spring)), 0.17))
        doors = n.math("MULTIPLY", n.math("MULTIPLY", inside(n, n.math("ABSOLUTE", du), 7.0, 8.7), n.math("LESS_THAN", z, 8.2)), w.front)
        c = n.mix(doors, n.mix(arch(6.6), c, rgb(0xC9CCC8)), rgb(0x0C0C0E))
        c = n.mix(arch(6.1), c, n.mix(bars, rgb(0x061C8A), rgb(0xD6D8D4)))
        glass = n.math("MAXIMUM", strip, arch(6.1))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", glass, 0.4)), (n.math("SUBTRACT", 1.0, n.math("MAXIMUM", glass, doors)), 0.12)
    walls(pen, HALL, 2.3, 12.4, s.new("hall", "paint", 0x8E8A88, 0.6, custom=glazed, bevel=0))
    flat_roof(pen, HALL, 12.4, white, tiles)


def block(pen, s):
    walls(pen, BLOCK, 2.3, 14.4, s.new("block", "paint", 0x7D7674, 0.7, custom=panes(pen, BLOCK, 3.6, 2.6, 14.2, 3, 0x0A2090, 0xB6B2AE), bevel=0))
    walls(pen, BLOCK, 14.4, 15.1, s.new("cornice", "paint", 0x65C3AA, 0.5), 0.4, True)
    top = shrink(BLOCK, 0.9)
    walls(pen, top, 15.1, 18.1, s.new("attic", "paint", 0xE4E4E2, 0.5, custom=panes(pen, top, 2.2, 15.1, 18.1, 1, 0x0A2090, 0xE4E4E2, (0.28, 0.72, 0.06, 0.88)), bevel=0))
    flat_roof(pen, top, 18.1, s.white, s.new("roof", "paint", 0xC9CBC9, 0.6, bevel=0))
    p, w, d = top
    pen.loft([[(*q, h) for q in plan((spot(p, w * 0.35, d * 0.55), 6, 5))] for h in (18.5, 19.8)], s.new("plant", "plate", 0x969696, 0.6))


def tower_site(cx, cy):
    return (cx - (ALONG[0] + BACK[0]) * SIDE / 2, cy - (ALONG[1] + BACK[1]) * SIDE / 2), SIDE, SIDE


def foot(pen, s, cx, cy):
    """All that most sets have of the tower: its lower half under a plain roof."""
    site = tower_site(cx, cy)
    walls(pen, site, 2.3, FOOT, s.new("tower", "paint", 0x8C8884, 0.75, custom=panes(pen, site, 5.4, 9.5, 18.5, 1, 0x46687A, 0xA6A6A6), bevel=0))
    ring = lambda e, h: [(*p, h) for p in plan(site, -e)]
    heart = (cx, cy, 2)
    pen.part()
    for j in range(4):
        k = (j + 1) % 4
        pen.face([ring(0, FOOT)[j], ring(0, FOOT)[k], ring(0.9, FOOT)[k], ring(0.9, FOOT)[j]], heart, s.new("coping", "paint", 0xA6A29C, 0.7))
    pen.face(ring(0.9, FOOT - 0.02), heart, s.new("lead", "plate", 0x6A6866, 0.8, bevel=0))


def tower(pen, s, cx, cy):
    site = tower_site(cx, cy)
    pale = s.new("sand", "paint", 0xC2B8AC, 0.6, custom=stone)
    walls(pen, site, 2.3, 20.4, s.new("tower", "paint", 0x8C8884, 0.75, custom=panes(pen, site, 5.4, 9.5, 18.5, 1, 0x46687A, 0xA6A6A6), bevel=0))
    walls(pen, site, 20.4, 21.2, pale, 0.3, True)
    upper = panes(pen, site, 2.6, 21.6, 30.8, 1, 0x4E7C98, 0xA6A6A6, (0.2, 0.8, 0.05, 0.94))
    walls(pen, site, 21.2, 31.4, s.new("belfry", "paint", 0x908C88, 0.7, custom=upper, bevel=0))
    walls(pen, site, 31.4, 32.4, pale, 0.3, True)
    dome = s.new("dome", "trim", 0xE9E9E6, 0.22, 0.35)
    pen.turn([(8.1, 32.38), (8.1, 33.1), (7.7, 33.3), (7.6, 34), (7.3, 35.2), (6.2, 36.7), (4.5, 37.8), (2.3, 38.4), (0.9, 38.6), (0.9, 38.9), (0, 38.95)],
             lambda band: pale if band < 2 else dome, at=(cx, cy), sides=24)
    pen.rod([(cx, cy, 38.8), (cx, cy, 39.85)], 0.2, s.chrome, 5)


def monster(pen, s, cx, cy):
    """It hugs the left corner of the tower, its head beside the dome."""
    skin = lambda n, c, r: (n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.8, 3), 0.4, 0.65), 0.6), c, rgb(0x18714D)), r, (n.noise(2.6, 3), 0.12))
    hide = s.new("hide", "hide", 0x0E4A30, 0.42, custom=skin)
    limb_ = s.new("limb", "hide", 0x1E7A50, 0.42, custom=lambda n, c, r: (c, r, (n.noise(2.6, 3), 0.1)))
    with pen.at((cx, cy, 0)):
        pen.limb([(-16.6, -1, 22.4, 3), (-16, -1, 26.5, 4.2), (-14, -0.4, 31, 3.8), (-12.4, 1.2, 34, 2.4)], 8, hide, 10)
        pen.limb([(-12.8, 0.6, 33.6, 2.1), (-11.4, 3.8, 35.9, 2.6), (-10, 6.8, 35.8, 1.9), (-9.2, 9.2, 35, 1.1)], 7, hide, 10)
        for x, y in ((-12.2, 5.9), (-9.1, 5.2)):
            pen.bead((x, y, 36.9), 0.55, s.new("eye", "paint", 0xE7CF5D, 0.15), 8, 5)
        for path in ([(-14.6, 2.6, 31.2, 1.8), (-13.2, 8, 32, 1.4), (-8.6, 9.6, 33.9, 1.1), (-5.2, 8.6, 33, 0.6)],
                     [(-14.6, -3.4, 31.2, 1.7), (-11, -8.6, 32.8, 1.3), (-6.6, -9.4, 34, 1), (-3.4, -8.6, 33.1, 0.6)],
                     [(-16.4, 1.6, 23.6, 2.2), (-15, 6.4, 22.8, 1.7), (-11.8, 7.6, 24.8, 1.2), (-9.4, 7.8, 23, 0.7)],
                     [(-16.4, -3.4, 23.6, 2.2), (-14, -8, 22.8, 1.7), (-9.6, -8.8, 25, 1.1), (-7.2, -9.6, 23, 0.6)]):
            pen.limb(path, 5, limb_, 7)
        pen.limb([(-16, 3, 30, 1.5), (-20, 5.4, 31.4, 1.1), (-22, 7.4, 27, 0.8), (-22.4, 8.6, 21.4, 0.35)], 7, limb_, 6)
        pen.limb([(-17.6, -2, 22.6, 1.9), (-20.6, -5, 22.4, 1.4), (-22, -8, 25, 0.9), (-21, -10.4, 29, 0.3)], 7, hide, 6)


def landmark(model, kind):
    def build():
        s = Stuff(model)
        pen = Pen(model, center=(36, 36) if kind != "corner" else (24, 36))
        boards(pen, s, 0, 0, 72, 72)
        hall(pen, s)
        block(pen, s)
        if kind == "plain":
            foot(pen, s, 12, 36)
        else:
            spot_ = (24, 36) if kind == "middle" else (12.2, 12.2)
            tower(pen, s, *spot_)
            monster(pen, s, *spot_)
        finish(pen, 1024)
    return build


GUESS = ["rear walls", "rear of the monster"]
MODELS = {
    "film-landmark": prop(landmark("film-landmark", "plain"), 140, 141, 142, 143, 144, 147, 148, inferred=GUESS[:1]),
    "film-landmark-monster": prop(landmark("film-landmark-monster", "middle"), 145, 146, inferred=GUESS),
    # Its footprint is four tiles wide: the monster hangs over the edge of the table.
    "film-landmark-monster-corner": prop(landmark("film-landmark-monster-corner", "corner"), 145, 146, inferred=GUESS),
}
