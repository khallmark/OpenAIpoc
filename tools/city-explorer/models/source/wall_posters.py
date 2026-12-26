"""Posters on walls. Both kinds are two tiles wide, and each wall sprite shows the
half that is its own. A back lies at x=0 against the wall, the room is toward +x,
y runs to the right and z=0 is the foot of the wall. Nothing stands behind the
sheets, so the models are open at the back; each half is closed where they meet.

One is a film poster in a raised frame. Three printings share its mesh: fresh,
faded, and one that has lost its blue. The other is a wall under layers of torn
paper, thin sheets that lift from it only where they curl. The sprites draw left
walls in shade, so the fresh frame and the torn paper have darker colors for them."""

from functools import partial

import numpy as np

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
WIDE, HIGH = 48, 19.98  # map units and steps; at 20 the storey above starts
DENSE = 20  # samples to a unit of the print


# ------------------------------------------------------------------- print


class Print:
    """A picture painted with soft-edged shapes. Places are map units from the
    left edge and steps from the foot, as on the wall."""

    def __init__(self, ground):
        v, u = np.mgrid[0:round(HIGH * RISE * DENSE), 0:WIDE * DENSE].astype(np.float32)
        self.u, self.v = (u + 0.5) / DENSE, (v + 0.5) / DENSE
        self.h = self.v / RISE
        self.rgb = np.empty((*self.u.shape, 3), np.float32)
        self.rgb[:] = self.tone(ground)

    @staticmethod
    def tone(h):
        return np.array([(h >> s & 255) / 255 for s in (16, 8, 0)], np.float32)

    def lay(self, amount, color):
        self.rgb += np.clip(amount, 0, 1)[..., None] * (self.tone(color) - self.rgb)

    def near(self, points, square=False):
        """Distance to a line, and how far along it, from 0 to 1. A square brush
        leaves flat ends and sharp corners."""
        best, along = np.full(self.u.shape, 1e9, np.float32), np.zeros(self.u.shape, np.float32)
        steps = max(1, len(points) - 1)
        for i, ((a, b), (c, d)) in enumerate(zip(points, points[1:])):
            b, d = b * RISE, d * RISE
            t = np.clip(((self.u - a) * (c - a) + (self.v - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
            x, y = np.abs(self.u - a - t * (c - a)), np.abs(self.v - b - t * (d - b))
            far = (x**8 + y**8) ** 0.125 if square else np.hypot(x, y)
            along = np.where(far < best, (i + t) / steps, along)
            best = np.minimum(best, far)
        return best, along

    def limb(self, points, r, R, color=None, soft=0.08, at=(0, 0), square=False):
        """A line that swells from radius r to R. Without a color, only where it is."""
        far, t = self.near([(u + at[0], h + at[1]) for u, h in points], square)
        there = np.clip((r + (R - r) * t - far) / soft + 0.5, 0, 1)
        if color is None:
            return there
        self.lay(there, color)

    def spot(self, at, size, color, soft=0.1):
        far = np.hypot((self.u - at[0]) / size[0], (self.v - at[1] * RISE) / size[1])
        self.lay((1 - far) * min(size) / soft + 0.5, color)

    # Strokes on a grid 2 wide and 4 high.
    LETTERS = {
        "A": [[(0, 0), (0, 3), (0.7, 4), (1.3, 4), (2, 3), (2, 0)], [(0, 1.6), (2, 1.6)]],
        "C": [[(2, 4), (0, 4), (0, 0), (2, 0)]],
        "E": [[(2, 4), (0, 4), (0, 0), (2, 0)], [(0, 2), (1.6, 2)]],
        "F": [[(2, 4), (0, 4), (0, 0)], [(0, 2), (1.6, 2)]],
        "I": [[(1, 0), (1, 4)]],
        "M": [[(0, 0), (0, 4), (1, 1.8), (2, 4), (2, 0)]],
        "O": [[(0, 0), (0, 4), (2, 4), (2, 0), (0, 0)]],
        "P": [[(0, 0), (0, 4), (2, 4), (2, 1.8), (0, 1.8)]],
        "R": [[(0, 0), (0, 4), (2, 4), (2, 2), (0, 2)], [(0.8, 2), (2, 0)]],
        "S": [[(2, 4), (0, 4), (0, 2.1), (2, 2.1), (2, 0), (0, 0)]],
        "T": [[(0, 4), (2, 4)], [(1, 4), (1, 0)]],
        "U": [[(0, 4), (0, 0), (2, 0), (2, 4)]],
    }

    def write(self, text, left, right, low, high, r, layers, gap=1.1):
        """Fit a word between two edges. Each layer is a color, how much wider its
        strokes are, and how far it is moved."""
        wide = [{" ": 0.6, "I": 0.5}.get(c, 2) for c in text]
        scale = (right - left - 2 * r) / (sum(wide) + gap * (len(text) - 1))
        foot, rise = low + r / RISE, (high - low - 2 * r / RISE) / 4
        for color, more, move in layers:
            u = left + r
            for c, w in zip(text, wide):
                for path in self.LETTERS.get(c, []):
                    shift = 0.75 if c == "I" else 0
                    self.limb([(u + (x - shift) * scale, foot + y * rise) for x, y in path], r + more, r + more, color, at=move, square=True)
                u += (w + gap) * scale

    def image(self, name):
        h, w = self.u.shape
        c = np.clip(self.rgb, 0, 1)
        grid = np.ones((h, w, 4), np.float32)
        grid[..., :3] = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        img = bpy.data.images.new(name, w, h, float_buffer=True, is_data=True)
        img.pixels.foreach_set(grid.ravel())
        img.update()
        return img


def look_up(n, img):
    """The color of a print at a place on the wall."""
    at = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
    where = n.new("CombineXYZ", {"X": n.math("ADD", n.math("DIVIDE", at[1], WIDE), 0.5), "Y": n.math("DIVIDE", at[2], HIGH * RISE)}).outputs[0]
    return n.new("TexImage", {"Vector": where}, image=img, extension="EXTEND").outputs[0]


FRESH = dict(night=0x2C2A26, foot=0x1C1613, haze=0x5C4630, beam=0xBE8A52, ray=0xE7CF5D,
             title=0xCB1C0C, bar=0xC81E10, blue=0x4D8ADB, edge=0x2C5596, green=0x349251, shade=0x145026, light=0x74CDB4)
RIGHT = dict(frame=0x4A7A68, vary=0x3C5A50, wear=0x6E9E8C, bold=0.06)
INKS = {
    # The sprites draw left walls in shade, frames most of all.
    "shaded": FRESH | dict(frame=0x1E2525, vary=0x181D1D, wear=0x2C3433, shine=(0.85, 0)),
    "greyed": dict(frame=0x232122, vary=0x1C1A1B, wear=0x322F2F, shine=(0.85, 0), night=0x2C2E26, foot=0x1E2018, haze=0x5C4A34, beam=0xB47C40, ray=0xC09A4C,
                   title=0x9C4428, bar=0x842A1E, blue=0x8E9296, edge=0x5C6064, green=0x4C9A42, shade=0x24521E, light=0xA6C480),
    # On right walls the first words are dark on a bright yellow beam.
    "fresh": FRESH | RIGHT | dict(haze=0xC48A40, beam=0xFFD67C, ray=0xFFF29A, word=0x74401E, drop=0xC88C40, title=0xF83C1C, bar=0xFF4420, under=0xB42C18,
                                  blue=0x7CC4FF, edge=0x5C9CFF, green=0x4AF094, shade=0x249850, light=0x9CF4DC),
    "faded": RIGHT | dict(wash=0.45, night=0x3C382E, foot=0x24261A, haze=0xB08048, beam=0xFFC878, ray=0xFFF096, word=0xB0602C, drop=0xD09850, title=0xE8803C,
                          bar=0xF47C50, under=0x94442C, blue=0x88B0FF, edge=0x6C94FF, green=0x7CFC68, shade=0x429C3A, light=0xDCF4A4),
}


def film(ink):
    """A creature steps out of a beam of light, among the words of the title."""
    p = Print(ink["foot"])
    p.lay((p.h - 9) / 7, ink["night"])
    # The beam is narrow at its left end and spreads to the right.
    off = np.abs(p.h - 13.1) / (0.82 + 0.3 * np.clip(p.u / 26, 0, 1))
    fade = 1 - 0.45 * np.clip((p.u - 38) / 8, 0, 1)
    p.lay((5.2 - off) / 3.2 * 0.95, ink["haze"])
    p.lay((2.9 - off) / 1.5 * fade, ink["beam"])
    for a, b in (((8, 14.75), (40, 14.95)), ((9, 11.75), (27, 11.75))):
        far, t = p.near([a, b])
        p.lay((1 - far / 0.75) * np.sqrt(np.clip(np.sin(np.pi * t), 0, 1)), ink["ray"])
    dark = 0x1A1412
    p.write("IT CAME", 6.6, 23.2, 12.25, 14.4, 0.42, [(ink.get("drop", dark), 0.08, (0.4, -0.2)), (ink.get("word", ink["title"]), 0, (0, 0))])
    p.write("FROM", 27.6, 39.2, 12.25, 14.4, 0.44, [(dark, 0.08, (0.4, -0.2)), (ink["title"], 0, (0, 0))])
    p.limb([(24.9, 11.4), (25.3, 15.2)], 0.3, 0.5, 0xF2E2B4, soft=0.5)
    p.write("OUTER", 9, 23.4, 7.9, 10.4, 0.5 + ink.get("bold", 0), [(ink.get("under", dark), 0.05, (0.3, -0.2)), (ink["bar"], 0, (0, 0))], gap=0.95)
    p.write("SPACE", 7.8, 32.2, 1.7, 6.7, 0.78, [(dark, 0.14, (0.35, -0.25)), (ink["edge"], 0.08, (0, 0)), (ink["blue"], -0.12, (-0.08, 0.06))], gap=1.3)

    # A creature reaches over the letters, and the head of another rises beside it.
    # Each is a list of limbs: the points of a line, and its width at both ends.
    big = [
        ([(30.6, 9.8), (31.4, 9.7)], 4.3, 4.3), ([(30.4, 9.8), (30.5, 7.6), (30.9, 5.4)], 3.5, 2.3),
        ([(30.2, 11.6), (30.3, 13.4), (29.4, 15), (28.7, 17.2)], 0.5, 0.75), ([(30.2, 13.6), (28.6, 14.8), (27.2, 15.2), (26.4, 16.3)], 0.4, 0.6),
        ([(30.3, 13.6), (30.9, 15), (31.6, 15.6), (31.4, 16.9)], 0.4, 0.6),
        ([(27.6, 10.3), (25.4, 9.4), (23.8, 7.9), (22.2, 7.5)], 1.6, 0.85), ([(22.4, 7.5), (20.9, 7.9), (20, 7.4)], 0.6, 0.28),
        ([(22.4, 7.4), (20.8, 7), (20.2, 6.2)], 0.6, 0.28), ([(22.6, 7.3), (22, 6.4), (22.2, 5.7)], 0.55, 0.26),
        ([(34, 10.9), (36.4, 10.5), (37.6, 9.4), (37.4, 8.4)], 1.5, 0.75), ([(37.4, 8.6), (38.3, 7.9), (38.2, 7.3)], 0.5, 0.25), ([(37.3, 8.5), (36.6, 7.8), (36.8, 7.2)], 0.5, 0.25),
        ([(28.8, 6.6), (27.4, 5.2), (27.2, 3.6), (28.2, 2.2)], 1.1, 0.4),
    ]
    small = [([(36.2, 3.7), (36.6, 3.7)], 2.9, 2.9), ([(36.2, 3), (36.3, 1.7)], 2.7, 2.2), ([(35.2, 5), (34.4, 5.8), (34.6, 6.5)], 0.55, 0.28), ([(37.4, 5), (38.4, 5.6), (38.3, 6.3)], 0.55, 0.28)]
    for limbs, eye, size in ((big, (31, 9.6), 1), (small, (36, 3.9), 0.72)):
        def cover(grow, at=(0, 0), soft=0.08):
            return np.max([p.limb(points, a + grow, b + grow, at=at, soft=soft) for points, a, b in limbs], 0)

        skin = cover(0)
        p.lay(cover(0.4), dark)
        p.lay(skin, ink["shade"])
        # Light falls from the upper left, softer toward the shade.
        p.lay(cover(-0.55, (-0.3, 0.12), 1.1) * skin, ink["green"])
        p.lay(cover(-1.9 * size, (-0.9 * size, 0.5 * size), 2.4) * skin * 0.5, ink["light"])
        # Rough skin, by many small dark and light spots.
        dice = random.Random(3)
        for _ in range(110):
            u, h, d = eye[0] + dice.uniform(-6, 6) * size, eye[1] + dice.uniform(-5, 2) * size, dice.uniform(0.1, 0.3)
            far = np.hypot(p.u - u, p.v - h * RISE)
            p.lay((1 - far / d) * skin * 0.55, dice.choice((ink["shade"], ink["shade"], ink["light"])))
        u, h = eye
        p.spot((u, h), (1.95 * size, 1.5 * size), dark, soft=0.3)
        p.spot((u, h), (1.65 * size, 1.2 * size), ink["light"])
        p.spot((u + 0.1, h), (0.75 * size, 1.05 * size), dark)
        p.spot((u - 0.4 * size, h + 0.3 * size), (0.3 * size, 0.3 * size), 0xF4F4E8)
        p.limb([(u - 2 * size, h + 0.75 * size), (u, h + 1.15 * size), (u + 1.9 * size, h + 0.6 * size)], 0.3 * size, 0.22 * size, ink["shade"], soft=0.25)
    # The big one's mouth is open.
    p.limb([(28.9, 7.75), (30.3, 7.45), (31.9, 7.7)], 0.5, 0.42, dark, soft=0.15)
    for u in (29.2, 29.9, 30.6, 31.3):
        p.limb([(u, 7.85), (u + 0.05, 7.5)], 0.2, 0.05, 0xE8E4CC)
    return p


# ------------------------------------------------------------------- frame


def wide(name):
    """A mesh drawn in units from the left edge and steps from the foot."""
    m = Mesh(name)
    m.xf = Matrix.Diagonal((1, 1, RISE, 1)) @ Matrix.Translation((0, -WIDE / 2, 0))
    return m


def side(m, points, toward, mat):
    """One flat face, turned to look the given way."""
    a, b, c = (m.xf @ Vector(p) for p in points[:3])
    if (b - a).cross(c - a).dot(Vector(toward)) < 0:
        points = points[::-1]
    face(m, points, mat)


RAIL = 2.5, 1.2, 1.65  # how wide the frame is at the sides, the top and the foot
# From the outer edge at the wall round to the print, as a share of the rail and a depth.
LIP = [(0, 0), (0, 1.0), (0.12, 1.25), (0.86, 1.25), (1, 1.05), (1, 0.25)]


def poster(name, inks):
    def build():
        ink = INKS[inks]
        img = film(ink).image(name)
        worn = inks in ("faded", "greyed")
        wash = ink.get("wash", 1)

        def printed(n, c, r):
            got = look_up(n, img)
            buckle = n.noise(0.22, 2)
            if worn:
                # Weather has washed the ink out in patches and streaks.
                got = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.35, 5), 0.42, 0.72), 0.3 * wash), got, rgb(0x6A6252))
                got = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1, 4, n.scaled((1, 1.5, 0.16))), 0.5, 0.75), 0.4 * wash), got, rgb(0x2A2A20))
            return got, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.6, 3), 0.5), 0.15)), (buckle, 0.5)

        sheet = material(f"{name}.print.paint", ink["night"], 0.62 if worn else 0.42, bevel=0, custom=printed).name
        rail = material(f"{name}.frame.plate", ink["frame"], *ink.get("shine", (0.5, 0.25)), vary=(ink["vary"], 0.9, 0.5), wear=(ink["wear"], 0.55 if worn else 0.35),
                        grime=(0x1E2220, 0.7 if worn else 0.45), bevel=0.12, scratch=0.25).name
        m = wide(name)
        u, top, foot = RAIL
        for s, edge in ((1, 0), (-1, WIDE)):
            across = lambda t: edge + s * t * u
            # Along the foot from the middle, up the side and back along the top.
            path = [lambda t: (WIDE / 2, t * foot), lambda t: (across(t), t * foot), lambda t: (across(t), HIGH - t * top), lambda t: (WIDE / 2, HIGH - t * top)]
            inward = [(0, 1), (s, 0), (0, -1)]
            for a, b, (iu, iv) in zip(path, path[1:], inward):
                for (t, d), (t1, d1) in zip(LIP, LIP[1:]):
                    out = -(d1 - d), (t1 - t) * 2
                    side(m, [(d, *a(t)), (d, *b(t)), (d1, *b(t1)), (d1, *a(t1))], (out[1], out[0] * iu, out[0] * iv), rail)
            for end in (path[0], path[-1]):
                side(m, [(d, *end(t)) for t, d in [*LIP, (1, 0)]], (0, s, 0), rail)
            depth, middle = LIP[-1][1], WIDE / 2
            side(m, [(depth, across(1), foot), (depth, middle, foot), (depth, middle, HIGH - top), (depth, across(1), HIGH - top)], (1, 0, 0), sheet)
        bake([m.object()], 1024, margin=4)
    return build


# -------------------------------------------------------------- torn paper


def along(keys, rough=0.0, seed=0, teeth=0):
    """An edge through [(place, value), ...] that wanders like a tear."""
    dice = random.Random(seed)
    jag = [dice.uniform(-1, 1) for _ in range(97)]

    def at(t):
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t <= b:
                break
        got = lerp(p, q, min(1, max(0, (t - a) / (b - a))))
        return got + rough * jag[round(t * (teeth or 24)) % 97] * (1 if 0 < t < 1 else 0.3)
    return at


def paper(m, mat, left, right, low, high, depth, lift=None, cols=8, rows=6):
    """A sheet between four torn edges. left and right are places across at each
    share of the height, low and high are heights at each share of the width.
    lift(s, t) raises it from the wall; there it has a back as well."""
    points, up = [], []
    for j in range(rows + 1):
        t = j / rows
        for i in range(cols + 1):
            s = i / cols
            up.append(lift(s, t) if lift else 0)
            points.append((depth + up[-1], lerp(left(t), right(t), s), lerp(low(s), high(s), t)))
    front = [m.v(p) for p in points]
    back = {}
    for j in range(rows):
        for i in range(cols):
            k = j * (cols + 1) + i
            q = (k, k + 1, k + cols + 2, k + cols + 1)
            m.f([front[c] for c in q], mat, True)
            if max(up[c] for c in q) > 0.2:
                for c in q:
                    if c not in back:
                        x, y, z = points[c]
                        back[c] = m.v((x - 0.05, y, z))
                m.f([back[c] for c in q[::-1]], mat, True)


def flap(corner, reach, height):
    """Lift that grows toward one corner or edge; (None, 0) is the whole foot."""
    def lift(s, t):
        d = math.hypot(*(0 if c is None else abs(v - c) for v, c in zip((s, t), corner)))
        return height * max(0, 1 - d / reach) ** 1.7
    return lift


def residue():
    """What older bills left on the board: smears of glue and paper, run by rain."""
    p = Print(0x585C5C)
    dice = random.Random(7)
    # Where the smears start, how wide they spread, how far they run and their color.
    smears = [(12, 17.6, 10, 5, 0xA2A8A6, 34), (8, 14.8, 7, 4, 0xA6AAA8, 22), (17, 16.4, 5, 5, 0x7E8482, 14), (12, 8, 12, 3, 0x8C94A0, 20),
              (28.6, 16, 4, 6, 0xA4AAA6, 18), (40, 17.4, 7, 6, 0x8E8E68, 26), (34, 12, 4, 8, 0x8A8066, 16), (44.5, 14.6, 3, 7, 0x7A7C70, 12), (36, 8, 11, 3, 0x8C94A0, 18),
              (20, 13, 4, 6, 0x46494A, 14), (30, 11, 4, 5, 0x474A4B, 12), (24, 19, 24, 5, 0x4A4A42, 34)]
    for u, h, wide, run, color, count in smears:
        for _ in range(count):
            x, y = dice.gauss(u, wide * 0.45), h + dice.uniform(-1.2, 1.2)
            if not 0.6 < abs(x - WIDE / 2) < WIDE / 2 - 0.6:
                continue
            far, t = p.near([(x, y), (x + dice.uniform(-0.3, 0.3), max(0, y - run * dice.uniform(0.3, 1)))])
            r = dice.uniform(0.25, 0.75)
            p.lay((1 - far / r) * (1 - t * 0.8) * dice.uniform(0.5, 1), color)
    return p


# How far each layer of the torn paper sinks into shade on a left wall.
SHADE = {"board": 0.2, "white": 0.78, "lilac": 0.45, "brown": 0.4}


def bills(name, shade={}):
    stains = residue().image(name)

    def streaked(low, high, amount, tint=None, under=0.0):
        """Rain runs down everything on this wall. under is how far a sheet has
        worn through to what lies below it."""
        def custom(n, c, r):
            run = n.noise(1, 5, n.scaled((1, 1.6, 0.14)), 0.7)
            c = n.mix(n.math("MULTIPLY", n.ramp(run, 0.4, 0.66), amount), c, rgb(low))
            c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.5, 5), 0.48, 0.66), 0.6), c, rgb(high))
            if under:
                thin = n.math("MULTIPLY", n.noise(1, 5, n.scaled((1, 0.9, 0.3)), 0.75), 1.0)
                c = n.mix(n.math("MULTIPLY", n.ramp(thin, 0.53, 0.68), under), c, look_up(n, stains))
            if tint:
                # Another color shows between two heights.
                color, a, b, share = tint
                z = n.new("SeparateXYZ", {"Vector": n.pos}).outputs[2]
                band = n.math("MULTIPLY", n.ramp(z, a * RISE, (a + 1) * RISE), n.ramp(z, b * RISE, (b - 1) * RISE))
                c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", band, n.ramp(n.noise(1.1, 4), 0.42, 0.6)), share), c, rgb(color))
            return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", run, 0.5), 0.15)), (n.noise(1.3, 4), 0.12)
        return custom

    def make(part, color, custom):
        def shaded(n, c, r):
            c, *rest = custom(n, c, r)
            return n.mix(shade[part], c, rgb(0x1A1814)), *rest
        return material(f"{name}.{part}.paint", color, 0.85, bevel=0, custom=shaded if shade else custom, grime=(0x2C2E2E, 0.45), grime_size=0.8).name

    board = make("board", 0x5C6060, lambda n, c, r: streaked(0x46494A, 0x666A6A, 0.45)(n, look_up(n, stains), r))
    white = make("white", 0xBDC2C0, streaked(0x868E8E, 0xD6D8D6, 0.75, (0x7C92CC, 0.6, 3.2, 0.7), 0.7))
    lilac = make("lilac", 0x7C86A2, streaked(0xA4ACAE, 0x6E7890, 0.75, under=0.6))
    brown = make("brown", 0xAC8D70, streaked(0x8A7A60, 0xBE9C72, 0.7, (0x90925E, 13.5, 24, 0.8), 0.45))

    m = wide(name)
    flat = lambda v: lambda t: v
    for first in (0, 24):
        last = first + 24
        lo, hi, d = 0, HIGH, 0.25
        rim = [(first, lo), (last, lo), (last, hi), (first, hi)]
        side(m, [(d, *p) for p in rim], (1, 0, 0), board)
        for (a, b), out in zip(zip(rim, rim[1:] + rim[:1]), ((0, 0, -1), (0, 1, 0), (0, 0, 1), (0, -1, 0))):
            side(m, [(0, *a), (0, *b), (d, *b), (d, *a)], out, board)
        # Three layers run on over both tiles, at the same height on every edge, as
        # either tile may also stand beside itself.
        paper(m, lilac, flat(first), flat(last), flat(4.2), along([(0, 9.6), (0.5, 9.3), (1, 9.6)], 0.28, 3 + first, 16), 0.38, cols=16, rows=3)
        start = first + 2.6 if first == 0 else first
        paper(m, brown, along([(0, start), (1, start)], 0.5 if first == 0 else 0, 5, 4), flat(last), along([(0, 4.1), (1, 4.1)], 0.12, 6, 12),
              along([(0, 6.3 if first else 5.9), (0.3, 5.9), (1, 6.3)], 0.2, 7 + first, 12), 0.5, cols=12, rows=2)

    # Left tile: shreds of a white bill, and a sheet torn across that curls from the tear.
    paper(m, white, along([(0, 1.6), (1, 1)], 0.4, 11), along([(0, 20), (1, 21.6)], 0.5, 12), along([(0, 16.2), (0.5, 16.7), (1, 16.3)], 0.75, 13, 20),
          along([(0, 18.6), (1, 18.9)], 0.2, 14, 20), 0.4, flap((None, 0), 0.8, 0.35), cols=20, rows=3)
    paper(m, white, along([(0, 4), (0.4, 2.4), (1, 3)], 0.4, 15), along([(0, 14.8), (0.5, 14.3), (1, 12.4)], 0.5, 16), along([(0, 13.4), (0.5, 12.5), (1, 12.4)], 0.4, 17, 12),
          along([(0, 15.6), (1, 15.9)], 0.3, 18, 12), 0.52, flap((1, 0), 0.62, 1.1), cols=12, rows=6)
    paper(m, white, along([(0, 1.8), (1, 2.6)], 0.3, 19), along([(0, 7.4), (1, 7.8)], 0.4, 20), flat(6.5), along([(0, 9.3), (1, 9.0)], 0.3, 21, 8), 0.5, cols=6, rows=3)
    paper(m, white, along([(0, 10.2), (1, 10.6)], 0.3, 22), along([(0, 14.2), (1, 14.6)], 0.4, 23), flat(6.6), along([(0, 8.9), (1, 9.3)], 0.3, 24, 8), 0.5, cols=5, rows=3)
    tear = [(0, 0.2), (0.45, 0.2), (1, 0.2)]
    paper(m, white, along([(0, 10.8), (0.5, 6.6), (1, 1.8)], 0.3, 25, 10), flat(24), along(tear), along([(0, 5.3), (0.55, 4.7), (1, 4.1)], 0.18, 26, 14), 0.64,
          lambda s, t: 0.9 * max(0, 1 - s / 0.3) ** 1.6 * sin(pi * min(1, 0.15 + t * 0.8)), cols=16, rows=8)
    paper(m, white, flat(0), along([(0, 9.0), (0.5, 4.6), (1, 0.7)], 0.3, 27, 8), along(tear), along([(0, 4.1), (1, 4.4)], 0.2, 28, 6), 0.6, cols=5, rows=6)

    # Right tile: a leaning white strip, and brown paper hanging the whole height.
    paper(m, white, along([(0, 25.6), (0.5, 26.4), (1, 27.6)], 0.4, 31), along([(0, 27.6), (0.5, 29.4), (1, 31.4)], 0.4, 32), along([(0, 12.6), (1, 13)], 0.4, 33, 6),
          along([(0, 18.4), (1, 18.8)], 0.3, 34, 6), 0.42, flap((0, 0), 0.6, 0.7), cols=6, rows=8)
    paper(m, white, flat(24), flat(48), along(tear), along([(0, 4.1), (0.3, 4.2), (0.72, 4.5), (1, 4.1)], 0.18, 35, 14), 0.62, cols=14, rows=3)
    right = [(0, 40.6), (0.2, 40.4), (0.32, 41.6), (0.43, 41.8), (0.48, 43.4), (0.53, 42.8), (0.58, 41.4), (0.62, 39.6), (0.68, 41.4), (0.76, 42.2), (0.82, 45.4), (1, 46.2)]
    curl = flap((1, 0.5), 0.34, 1.0)
    paper(m, brown, along([(0, 32.6), (0.5, 32.1), (1, 32.3)], 0.22, 36), along(right, 0.3, 37, 32), along([(0, 0.4), (1, 0.7)], 0.25, 38, 10), flat(19.9), 0.8,
          lambda s, t: curl(s, t) + 0.5 * max(0, 1 - s / 0.25) ** 1.5 * max(0, sin(pi * t)) + flap((0.8, 0), 0.4, 0.5)(s, t), cols=8, rows=32)
    bake([m.object()], 1024, margin=4)


FILM = ["the title: only SPACE can be read on the wall", "the creatures' faces and hands", "open back"]
BILLS = ["what the paper once showed", "how far the sheets curl", "open back"]
MODELS = {
    "wall-poster-film": prop(poster("wall-poster-film", "fresh"), ["12R52", "12R53"], FILM),
    "wall-poster-film-shaded": prop(poster("wall-poster-film-shaded", "shaded"), ["12L29", "12L30"], FILM),
    "wall-poster-film-faded": prop(poster("wall-poster-film-faded", "faded"), ["28R3", "28R4"], FILM),
    "wall-poster-film-greyed": prop(poster("wall-poster-film-greyed", "greyed"), ["28L2", "28L4"], FILM),
    "wall-poster-bills": prop(partial(bills, "wall-poster-bills"), ["28R1", "28R2"], BILLS),
    "wall-poster-bills-shaded": prop(partial(bills, "wall-poster-bills-shaded", SHADE), ["28L1", "28L3"], BILLS),
}
