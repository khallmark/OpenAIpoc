"""Pictures on office, church and penthouse walls. The sprites show the far side and
the sill of each opening, so the frames are deep and the canvas is set back in them.
The penthouse has a painted cloth on a roller instead. The painted wall stays behind,
and every model covers the picture painted on it.

The wall's face is at x=0 and the room lies toward +x. y runs along the wall from the
middle of the tile and z() turns map steps into height, so one place serves all of
them. A wall on the other side has the same pictures the other way round, which the
maps get by mirroring the model. The pictures are new: the sprites only gave the
size, the colors and where it is light or dark."""

import numpy as np

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]


class Painting:
    """A small picture made of soft shapes. x runs 0 to `wide` from left to right
    and y from 0 at the foot to 1 at the top."""

    def __init__(self, wide, ground, rows=160, seed=1):
        self.rows, self.cols, self.wide = rows, round(rows * wide), wide
        self.y, self.x = np.mgrid[0:rows, 0:self.cols].astype(float)
        self.x, self.y = (self.x + 0.5) / rows, (self.y + 0.5) / rows
        self.random = np.random.default_rng(seed)
        self.rgb = np.ones((rows, self.cols, 3)) * self.tone(ground)

    @staticmethod
    def tone(color):
        return np.array([(color >> s & 255) / 255 for s in (16, 8, 0)])

    def lay(self, inside, color, strength=1.0):
        """`inside` is a distance, above 0 in the shape. Edges are two texels soft."""
        k = np.clip(inside * self.rows / 2 + 0.5, 0, 1)[..., None] * strength
        self.rgb = self.rgb * (1 - k) + self.tone(color) * k

    def oval(self, x, y, a, b, color, strength=1.0, soft=0.0):
        d = 1 - np.hypot((self.x - x) / a, (self.y - y) / b)
        if soft:
            k = smooth(d / soft)[..., None] * strength
            self.rgb = self.rgb * (1 - k) + self.tone(color) * k
        else:
            self.lay(d * min(a, b), color, strength)

    def shape(self, points, color, strength=1.0):
        """A convex or concave outline, given counterclockwise or clockwise."""
        inside, near = np.zeros(self.x.shape, bool), np.full(self.x.shape, 9.0)
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
            near = np.minimum(near, np.hypot(self.x - x0 - t * dx, self.y - y0 - t * dy))
            if dy:
                inside ^= ((y0 > self.y) != (y1 > self.y)) & (self.x < x0 + (self.y - y0) * dx / dy)
        self.lay(np.where(inside, near, -near), color, strength)

    def line(self, points, width, color, strength=1.0):
        near = np.full(self.x.shape, 9.0)
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
            near = np.minimum(near, np.hypot(self.x - x0 - t * dx, self.y - y0 - t * dy))
        self.lay(width / 2 - near, color, strength)

    def fade(self, low, high, color, strength):
        """More of a color from height `low` to height `high`."""
        k = smooth((self.y - low) / (high - low))[..., None] * strength
        self.rgb = self.rgb * (1 - k) + self.tone(color) * k

    def strokes(self, amount, across=3, along=11, slope=0.0):
        """Brush marks: noise drawn out along the stroke."""
        n = self.random.normal(size=self.x.shape)
        for size, axis in ((across, 0), (along, 1)):
            kernel = np.hanning(size + 2)[1:-1]
            n = np.apply_along_axis(lambda row: np.convolve(row, kernel / kernel.sum(), "same"), axis, n)
        if slope:
            n = np.stack([np.roll(n[:, i], round(i * slope)) for i in range(self.cols)], axis=1)
        self.rgb *= (1 + amount * n / n.std())[..., None]

    def image(self, name):
        image = bpy.data.images.new(name, self.cols, self.rows, alpha=False)
        rgba = np.ones((self.rows, self.cols, 4), np.float32)
        rgba[..., :3] = np.clip(self.rgb, 0, 1)
        image.pixels.foreach_set(rgba.ravel())
        image.pack()
        return image


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def founder(wide):
    """Head and shoulders, as a pale gray print."""
    p, m = Painting(wide, 0x9FA8A2, seed=3), wide / 2
    p.oval(m - 0.42, 0.85, 0.42, 0.5, 0xE2E3E6, 0.9, 1)
    p.oval(m + 0.42, 0.62, 0.34, 0.62, 0xD9DADD, 0.9, 1)
    p.shape([(m - 0.46, 0), (m - 0.4, 0.24), (m - 0.14, 0.37), (m + 0.14, 0.37), (m + 0.4, 0.24), (m + 0.46, 0)], 0x6C746F)
    p.shape([(m - 0.09, 0.37), (m + 0.09, 0.37), (m, 0.1)], 0xDADCDC)
    p.shape([(m - 0.03, 0.31), (m + 0.03, 0.31), (m + 0.04, 0.12), (m, 0.06), (m - 0.04, 0.12)], 0x4E5355)
    p.line([(m - 0.11, 0.38), (m - 0.02, 0.05)], 0.035, 0x555C59)
    p.line([(m + 0.11, 0.38), (m + 0.02, 0.05)], 0.035, 0x555C59)
    p.oval(m, 0.42, 0.075, 0.1, 0xA59C92)
    p.oval(m, 0.62, 0.155, 0.215, 0xBDB2A6)
    p.oval(m + 0.07, 0.6, 0.08, 0.17, 0x8E857C, 0.7, 1)
    p.shape([(m - 0.165, 0.62), (m - 0.17, 0.78), (m - 0.08, 0.87), (m + 0.08, 0.87), (m + 0.17, 0.78), (m + 0.165, 0.62), (m + 0.13, 0.73), (m - 0.06, 0.77), (m - 0.13, 0.72)], 0x55595B)
    for s in (-1, 1):
        p.oval(m + s * 0.06, 0.63, 0.022, 0.014, 0x4A4C4C)
        p.line([(m + s * 0.03, 0.665), (m + s * 0.09, 0.67)], 0.014, 0x5C5D5B)
    p.line([(m - 0.04, 0.5), (m + 0.04, 0.5)], 0.014, 0x77685F)
    p.rgb *= 1.13
    p.strokes(0.035)
    return p


def mountains(wide):
    """Snow peaks over a lake, in the same pale gray."""
    p = Painting(wide, 0xC9CDCF, seed=5)
    p.fade(0.6, 1.0, 0x9FABAA, 0.8)
    for x, y, a, b in ((0.3, 0.86, 0.34, 0.07), (0.95, 0.92, 0.5, 0.06), (1.35, 0.78, 0.3, 0.06)):
        p.oval(x, y, a, b, 0xE4E5E8, 0.8, 1)
    far = [(0, 0.3), (0, 0.52), (0.18, 0.62), (0.34, 0.5), (0.55, 0.68), (0.8, 0.52), (1.0, 0.64), (1.25, 0.5), (wide, 0.62), (wide, 0.3)]
    p.shape(far, 0xAEB6B6)
    for x, top, reach in ((0.42, 0.82, 0.4), (1.08, 0.9, 0.46)):
        p.shape([(x - reach, 0.3), (x, top), (x + reach, 0.3)], 0xDDDEE2)
        p.shape([(x, top), (x + 0.05, top - 0.16), (x - 0.02, top - 0.27), (x + 0.07, top - 0.4), (x + 0.03, 0.3), (x + reach, 0.3)], 0x808A89)
        p.line([(x - 0.02, top - 0.14), (x - 0.14, top - 0.36)], 0.025, 0x9AA3A2)
        p.line([(x + 0.1, top - 0.24), (x + 0.2, top - 0.46)], 0.03, 0xC4C8CA)
    p.shape([(0, 0), (0, 0.3), (wide, 0.3), (wide, 0)], 0xB4BBBB)
    p.shape([(0, 0.27), (0, 0.33), (0.3, 0.35), (0.7, 0.31), (1.2, 0.345), (wide, 0.32), (wide, 0.27)], 0x6A7472)
    for x, y, reach in ((0.2, 0.2, 0.18), (0.7, 0.14, 0.3), (1.2, 0.21, 0.2), (0.45, 0.07, 0.25), (1.3, 0.08, 0.2)):
        p.line([(x - reach, y), (x + reach, y)], 0.028, 0xDCDEE1, 0.8)
    p.rgb *= 1.13
    p.strokes(0.04, slope=0.12)
    return p


def tower(wide):
    """A stepped tower against a bright sky, with a street at its foot."""
    p, m = Painting(wide, 0xBFC4C6, seed=7), wide / 2
    p.fade(0.35, 0.95, 0xE0E1E5, 0.9)
    p.fade(0.4, 0.0, 0x8A958E, 0.9)
    for x, w, top in ((0.06, 0.13, 0.42), (0.2, 0.1, 0.34), (wide - 0.05, 0.14, 0.48), (wide - 0.18, 0.1, 0.36)):
        p.shape([(x - w / 2, 0.08), (x - w / 2, top), (x + w / 2, top), (x + w / 2, 0.08)], 0x9CA5A1)
    for w, low, high in ((0.3, 0.1, 0.4), (0.21, 0.4, 0.64), (0.13, 0.64, 0.8), (0.06, 0.8, 0.87)):
        p.shape([(m - w / 2, low), (m - w / 2, high), (m + w / 2, high), (m + w / 2, low)], 0x7F7E7D)
        p.shape([(m + w * 0.12, low), (m + w * 0.12, high), (m + w / 2, high), (m + w / 2, low)], 0x5F6365)
    p.line([(m, 0.87), (m, 0.96)], 0.014, 0x66696A)
    for y in np.arange(0.15, 0.78, 0.05):
        w = 0.24 if y < 0.38 else 0.16 if y < 0.62 else 0.09
        p.line([(m - w / 2, y), (m + w / 2, y)], 0.01, 0xA9ACAC, 0.7)
    p.shape([(0, 0), (0, 0.1), (wide, 0.1), (wide, 0)], 0x7A8480)
    p.shape([(m - 0.09, 0), (m - 0.03, 0.1), (m + 0.03, 0.1), (m + 0.09, 0)], 0xBAC0BE)
    p.rgb *= 1.1
    p.strokes(0.035, across=9, along=3)
    return p


def ancestor(wide):
    """A standing figure in dark clothes, almost lost in a dark room."""
    p, m = Painting(wide, 0x1A1A1B, rows=220, seed=11), wide / 2
    p.oval(m - 0.02, 0.6, 0.24, 0.46, 0x34393A, 0.8, 1)
    p.shape([(m - 0.13, 0.07), (m - 0.1, 0.5), (m - 0.15, 0.66), (m - 0.06, 0.755), (m + 0.06, 0.755), (m + 0.15, 0.66), (m + 0.1, 0.5), (m + 0.13, 0.07)], 0x3D4242)
    p.shape([(m - 0.05, 0.1), (m - 0.02, 0.66), (m + 0.03, 0.66), (m + 0.04, 0.1)], 0x1B1C1D)
    p.line([(m - 0.13, 0.66), (m - 0.155, 0.5), (m - 0.05, 0.43)], 0.05, 0x5A6060)
    p.line([(m + 0.13, 0.66), (m + 0.16, 0.52), (m + 0.12, 0.4)], 0.05, 0x5A6060)
    p.line([(m - 0.1, 0.71), (m + 0.12, 0.52)], 0.03, 0x5E4A38)
    p.line([(m - 0.11, 0.1), (m - 0.08, 0.46)], 0.022, 0x596061)
    p.line([(m + 0.11, 0.1), (m + 0.08, 0.42)], 0.018, 0x4B5152)
    p.shape([(m - 0.035, 0.75), (m + 0.035, 0.75), (m, 0.66)], 0x8D8F8C)
    p.oval(m, 0.825, 0.05, 0.07, 0x988B80)
    p.oval(m + 0.022, 0.82, 0.026, 0.058, 0x5A5049, 0.8, 1)
    p.shape([(m - 0.055, 0.83), (m - 0.05, 0.89), (m, 0.915), (m + 0.05, 0.89), (m + 0.055, 0.83), (m + 0.03, 0.87), (m - 0.03, 0.872)], 0x2A2A2B)
    p.oval(m - 0.045, 0.43, 0.022, 0.02, 0x9A8F85)
    p.oval(m + 0.12, 0.39, 0.02, 0.022, 0x8A8078)
    p.rgb *= 1.2
    p.strokes(0.06, across=5, along=5)
    return p


def dancers(wide):
    """Bright upright shapes on dark cloth, close together like people in a crowd."""
    p = Painting(wide, 0x2C3334, seed=13)
    p.fade(0.4, 0.0, 0x1E2021, 0.9)
    bodies = [(0.2, 0.34, 0.86, 0.11, 0x1F6B78), (0.4, 0.2, 0.93, 0.12, 0x2A7E88), (0.58, 0.32, 0.8, 0.08, 0x46705A), (0.78, 0.3, 0.92, 0.1, 0x7D5A20),
              (1.0, 0.22, 0.97, 0.12, 0x8F5A3A), (1.2, 0.12, 0.88, 0.09, 0x582E35), (1.38, 0.2, 0.82, 0.1, 0x31482C), (1.58, 0.36, 0.93, 0.11, 0x329389)]
    k = wide / 1.78
    for i, (x, low, top, w, color) in enumerate(bodies):
        x, w, lean = x * k, w * k * 1.3, 0.05 * (-1) ** i
        head = top - 0.07
        p.shape([(x - w * 0.45 - lean, low), (x - w, low + (head - low) * 0.55), (x - w * 0.8, head - 0.1), (x + lean * 0.4, head - 0.04),
                 (x + w * 0.85, head - 0.12), (x + w * 0.7, low + (head - low) * 0.4), (x + w * 0.4 - lean, low)], color)
        p.oval(x + lean * 0.6, head, w * 0.42, 0.065, color)
        p.line([(x - w * 0.4, low + 0.06), (x - w * 0.55, low + (head - low) * 0.55), (x, head - 0.1)], 0.025, 0xB9B08E, 0.3)
    for x, y, X, Y, color in ((0.3, 0.6, 0.55, 0.78, 0x4E9A7E), (0.86, 0.5, 0.7, 0.72, 0x9C7430), (1.12, 0.55, 1.3, 0.72, 0xA66B47), (1.42, 0.52, 1.62, 0.66, 0x2A6A6E)):
        p.line([(x * k, y), (X * k, Y)], 0.045, color)
    p.strokes(0.06, across=2, along=5)
    return p


FRAME = {
    # Outward along the wall's normal and inward from the outer edge, both in units.
    "case": [(0, 0), (1.25, 0), (1.4, 0.15), (1.4, 0.45), (1.28, 0.58)],
    "gallery": [(0, 0), (1.1, 0), (1.45, 0.35), (1.55, 0.8), (1.45, 1.25), (1.2, 1.4), (1.3, 1.6), (1.2, 1.9)],
}


def rings(m, y0, y1, z0, z1, profile, mats):
    """A mitred frame round a box on the wall. mats has one entry per step inward."""
    rows = [[m.v((x, *p)) for p in ((y0 + e, z0 + e), (y1 - e, z0 + e), (y1 - e, z1 - e), (y0 + e, z1 - e))] for x, e in profile]
    for a, b, mat in zip(rows, rows[1:], mats):
        m.grid([a, b], mat, wrap=True, smooth=False)


def painted(name, painting, middle, half, rough=0.62):
    """The material that lays a painting on the wall round its middle."""
    image = painting.image(name)

    def paint(n, color, rough):
        at = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
        across, up = (n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", at[axis], m), 0.5 / h), 0.5) for axis, m, h in zip("YZ", middle, half))
        spot = n.new("CombineXYZ", {"X": across, "Y": up}).outputs[0]
        return n.new("TexImage", {"Vector": spot}, image=image, extension="EXTEND").outputs[0], rough, (n.noise(9, 2), 0.02)

    return material(name, 0x808080, rough, bevel=0, custom=paint).name


def picture(name, part, spot, size, paint, wood, side, slip, kind="case", back=0.3, reveal=0.65, edge=0.45):
    """One frame, `size` wide along the wall and high, with its middle at `spot`: along
    the wall as seen from the room, from 0 at the left to 24, and up in map steps. Its
    sides slope down to a dark slip round the canvas, which lies `back` from the wall."""
    y, up, w, h = spot[0] - 12, z(spot[1]), size[0] / 2, z(size[1]) / 2
    outer = FRAME[kind]
    lip = outer[-1][1]
    inner = [(back + 0.12, lip + reveal), (back, lip + reveal + 0.12), (back, lip + reveal + edge)]
    a, b = w - inner[-1][1], h - inner[-1][1]
    frame = material(f"{name}.frame{part}.paint", wood[0], 0.42, vary=(wood[1], 1.1, 0.55), wear=(wood[2], 0.5), bevel=0.07).name
    liner = material(f"{name}.liner{part}.paint", side, 0.5, vary=(wood[0], 1.4, 0.4), bevel=0).name
    dark = material(f"{name}.slip{part}.dark", slip, 0.55, bevel=0).name
    art = painted(f"{name}.canvas{part}.suit", paint(a / b), (y, up), (a, b))
    m = Mesh(name + part)
    rings(m, y - w, y + w, up - h, up + h, outer + inner, [frame] * (len(outer) - 1) + [liner, dark, dark])
    m.f([m.v((back, *p)) for p in ((y - a, up - b), (y + a, up - b), (y + a, up + b), (y - a, up + b))], art, False)
    return m.object()


# What the sprites show, by size, painting and wood: its common color, a darker and a
# lighter one. `side` is the slope inside the frame, which the sprites paint pale.
# The same pictures hang on lit right walls and dark left ones, so they lie in between.
WALNUT = dict(wood=(0x6B4C34, 0x4B3424, 0x957556), side=0xAE9678, slip=0x464A4B)
SMALL = dict(size=(12, 6.9), paint=founder, **WALNUT)
WIDE = dict(size=(17.4, 6.7), paint=mountains, **WALNUT)
TALL = dict(size=(12, 9.9), paint=tower, **WALNUT)
GRAND = dict(size=(13, 13.7), paint=ancestor, wood=(0x86664A, 0x664A33, 0xA5846A), side=0x4A3527, slip=0x1C1816, kind="gallery", reveal=0.5, edge=0.3)


def hung(name, *frames, again=()):
    """The frames share one picture file. `again` hangs the first one a second time,
    this far along and up, as another node on the same mesh."""
    def build():
        made = [picture(name, f"-{i + 1}" if i else "", spot, **look) for i, (spot, look) in enumerate(frames)]
        bake(made, 256, margin=4)
        if again:
            place(made[0], f"{name}-again", (0, again[0], z(again[1])))
    return build


def scroll():
    """Painted cloth on a thick roller, with a thin rod in its hem. It hangs a little
    away from the wall and isn't quite flat."""
    name, left, right, foot, top, roll = "wall-picture-scroll", -8.4, 9.9, z(8.1), z(17.4), 1.55
    middle, half = ((left + right) / 2, (foot + top) / 2), ((right - left) / 2, (top - foot) / 2)
    # The cloth has a dark border round the painting.
    cloth = Painting(half[0] / half[1], 0x323A3B, seed=2)
    inner = dancers(1.78)
    rows, cols = round(cloth.rows * 0.7), round(cloth.cols * 0.88)
    r0, c0 = round(cloth.rows * 0.16), round(cloth.cols * 0.06)
    pick = np.ix_((np.arange(rows) * inner.rows / rows).astype(int), (np.arange(cols) * inner.cols / cols).astype(int))
    cloth.rgb[r0:r0 + rows, c0:c0 + cols] = inner.rgb[pick]
    for c in (0.03, cloth.wide - 0.03):
        cloth.line([(c, 0), (c, 1)], 0.02, 0x5C6263)
    cloth.strokes(0.05, across=2, along=2)
    art = painted(f"{name}.cloth.suit", cloth, middle, half, 0.85)
    back = material(f"{name}.hem.suit", 0x383D3E, 0.85, bevel=0).name
    wood = material(f"{name}.roller.dark", 0x343B3C, 0.45, vary=(0x20282A, 1.3, 0.6), wear=(0x66645A, 0.5), bevel=0.06).name
    knob = material(f"{name}.knob.paint", 0x625644, 0.4, bevel=0).name
    m = Mesh(name)
    steps, floors = 14, 5

    def fold(y, k, out=0.0):
        t = (y - left) / (right - left)
        return 0.75 + out + (1 - k) * (0.22 * sin(t * TAU * 2.5 + 0.6) + 0.1 * sin(t * TAU * 6)) - 0.1 * k

    ys = [lerp(left, right, i / steps) for i in range(steps + 1)]
    front = [[m.v((fold(y, k / floors, 0.2), y, lerp(foot, top, k / floors))) for y in ys] for k in range(floors + 1)]
    m.grid(front, art)
    for i, turn in ((0, False), (-1, True)):
        side = [[m.v((x, ys[i], lerp(foot, top, k / floors))) for x in (0, fold(ys[i], k / floors, 0.2))] for k in range(floors + 1)]
        m.grid(side, back, smooth=False, flip=turn)
    m.lathe([(left - 0.35, 0.3), (left - 0.35, 0.5), (right + 0.35, 0.5), (right + 0.35, 0.3)], wood, at=(0.8, 0, foot), sides=8)
    a, b = -10, 9.7
    m.lathe([(a, roll - 0.2), (a + 0.2, roll), (b - 0.2, roll), (b, roll - 0.2)], wood, at=(roll, 0, top + 0.05), sides=16)
    for y, s in ((a, -1), (b, 1)):
        ends = [(y - s * 0.05, 0.75), (y + s * 0.35, 0.75), (y + s * 0.55, 0.45)]
        m.lathe(ends if s > 0 else ends[::-1], knob, at=(roll, 0, top + 0.05), sides=10)
    bake([m.object()], 256, margin=4)


GUESSES = ["what the pictures show: the sprites are a few pixels wide", "sides of the frame away from the camera"]
MODELS = {
    "wall-picture-small": prop(hung("wall-picture-small", ((12, 13.05), SMALL)), ["06L50", "06R78"], GUESSES),
    "wall-picture-small-pair": prop(hung("wall-picture-small-pair", ((16, 13.95), SMALL), again=(0, -8.05)), ["06L51", "06R79"], GUESSES),
    "wall-picture-wide": prop(hung("wall-picture-wide", ((12.7, 13.6), WIDE)), ["06L54", "06R80"], GUESSES),
    "wall-picture-tall-small": prop(hung("wall-picture-tall-small", ((16, 14.65), TALL), ((8, 5.85), SMALL)), ["36L30", "06R81"], GUESSES),
    "wall-picture-grand": prop(hung("wall-picture-grand", ((12.5, 13.05), GRAND)), ["06L72"], GUESSES),
    "wall-picture-scroll": prop(scroll, ["15L9"], [*GUESSES[:1], "that it is cloth: the sprite shows a thick roller above a soft edge"]),
}
