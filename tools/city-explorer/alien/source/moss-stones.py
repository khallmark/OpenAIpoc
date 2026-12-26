"""The loose basalt and the moss of the Alien Dimension.

    blender -b --factory-startup -P alien/source/moss-stones.py

Craft stop at every face the viewers draw, and must stop where they did before.
moss-stones.json holds the outline of the first models: five corners at the foot
of a stone, five at its crown and its peak, or the tip and half width of a tuft
of moss. Every corner of such a stone is a mix of those points, and a mix of
points of a convex shape stays inside it. The large stones of tiles 31, 32 and
34 stood in the wrong place, so ORIGINAL measures those from the sprites. The
tufts of moss keep their shape, and the cushions between them stay below the
lowest place that any craft can touch.

Cushions grow only where the original shows moss. Run alien/extract.py first; the
script reads that from build/alien/map.bin, which stays out of Git.

Lengths are map units with equal axes. The baker stretches heights by 1.2247."""

import json
import math
import random
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
MAP = HERE.parents[1] / "build/alien/map.bin"
OUTLINE = json.loads((HERE / "moss-stones.json").read_text())
SIZE = 256
RISE = math.sqrt(1.5)  # the scene's heights for equal axes
noise = np.random.default_rng(31)


# Paint

def field(w, h, across, along):
    """Smooth noise from 0 to 1 with cells of across by along texels."""
    a, b = max(2, round(w / across) + 1), max(2, round(h / along) + 1)
    grid = noise.random((b, a))
    x, y = np.linspace(0, a - 1.001, w), np.linspace(0, b - 1.001, h)
    i, j = x.astype(int), y.astype(int)
    f, g = x - i, (y - j)[:, None]
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    row = lambda k: grid[k][:, i] * (1 - f) + grid[k][:, i + 1] * f
    return row(j) * (1 - g) + row(j + 1) * g


def blend(low, high, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.asarray(low) * (1 - t) + np.asarray(high) * t


# The baker stores the paint under every face apart, but the same rectangle only
# once. So each face takes a whole picture, or half of one, and all are 4, 12 or
# 28 texels high, which fill its rows.

def side(light, dark, crack, w=32, h=28):
    """One face of a column: upright grain, worn bright corners, maybe a joint."""
    grain = 0.6 * field(w, h, 6, 30) + 0.4 * field(w, h, 4, 9)
    paint = blend((58, 59, 63), (90, 94, 100), 1.5 * grain - 0.25)
    damp = field(w, h, 9, 14)[..., None]
    paint = paint * (1 - 0.35 * np.clip(damp - 0.5, 0, 1)) + np.array((-1, 1, 4)) * damp
    if crack:
        line = noise.integers(7, h - 6) + 4 * (field(w, 2, 9, 2)[0] - 0.5)
        for u in range(w):
            y = int(line[u])
            paint[y, u] *= 0.68
    u = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    worn = np.clip(1.2 - u / 1.6, 0, 1) * (0.2 + 0.8 * field(w, h, 3, 6))
    paint = blend(paint, (118, 137, 156), 0.7 * worn)
    return paint * np.linspace(light, dark, h)[:, None, None]


def crown(n=28):
    """A piece of a broken end: flat and pale, so that it reads as one face."""
    rough = 0.65 * field(n, n, 10, 10) + 0.35 * field(n, n, 4, 4)
    return blend((80, 84, 88), (100, 104, 108), 1.6 * rough - 0.3)


def edge(w=32, h=4):
    """The worn rim between a side and a broken end."""
    rough = 0.6 * field(w, h, 5, 4) + 0.4 * field(w, h, 2, 2)
    return blend((78, 84, 91), (106, 117, 128), 1.5 * rough - 0.2)


def carpet(n=12):
    """Low moss from above: patches of violet and rust with dark gaps."""
    hue, tone, speck = field(n, n, 5, 5), field(n, n, 4, 4), noise.random((n, n))
    violet = blend((96, 44, 90), (146, 70, 138), 1.5 * tone - 0.2)
    rust = blend((126, 62, 54), (166, 104, 90), 1.5 * tone - 0.2)
    paint = np.where(hue[..., None] < 0.47, violet, rust)
    paint[speck < 0.05] = (36, 32, 36)
    paint[speck > 0.96] = (170, 140, 68)
    return paint


def sprig(tone, w=12, h=12):
    """A shoot of moss, tip at the top: the original's rust, rose and violet."""
    tip, mid, foot = tone
    t = np.linspace(0, 1, h)[:, None] + 0.45 * (field(w, h, 2, 2) - 0.5)
    paint = blend(blend(tip, mid, 2 * t), foot, 1.7 * t - 0.75)
    speck = noise.random((h, w))
    paint[speck > 0.94] = (176, 150, 66)
    paint[speck < 0.08] *= 0.55
    paint[(speck > 0.45) & (speck < 0.55)] = (138, 65, 130)
    return paint


class Sheet:
    """Pictures side by side on one square texture, with their borders repeated."""

    def __init__(self):
        self.pixels = np.zeros((SIZE, SIZE, 3))
        self.x = self.y = self.row = 0

    def add(self, picture):
        h, w = picture.shape[:2]
        if self.x + w + 4 > SIZE:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h + 4 <= SIZE, "the texture is full"
        x, y = self.x + 2, self.y + 2
        self.pixels[y - 2:y + h + 2, x - 2:x + w + 2] = np.pad(picture, ((2, 2), (2, 2), (0, 0)), "edge")
        self.x, self.row = self.x + w + 4, max(self.row, h + 4)
        # Whole texels, because the baker rounds to them.
        return lambda u, v: ((x + round(min(max(u, 0), 1) * (w - 1)) + 0.5) / SIZE,
                             1 - (y + round(min(max(v, 0), 1) * (h - 1)) + 0.5) / SIZE)

    def image(self):
        data = np.ones((SIZE, SIZE, 4), np.float32)
        data[..., :3] = np.clip(self.pixels, 0, 255)[::-1] / 255
        image = bpy.data.images.new("paint", SIZE, SIZE, alpha=False)
        image.pixels.foreach_set(data.ravel())
        image.pack()
        return image


sheet = Sheet()
# The original lights its stones from the left. No stone is ever turned on the map.
def sides(light):
    """Whole columns, and the parts below and above a crack, from the lit side to the dark one."""
    return [[sheet.add(side(a * k, b * k, i % 2)) for i, k in enumerate(light)] for a, b in ((1.06, 0.7), (0.92, 0.68), (1.08, 0.94))]


GRAY, DARK = sides((1.2, 1.0, 0.74, 0.5)), sides((1.05, 0.82, 0.5, 0.36))
EDGES = [sheet.add(edge()) for _ in range(4)]
CROWNS = [sheet.add(crown()) for _ in range(5)]
BLUE = [sheet.add(crown() * (0.98, 1.12, 1.24)) for _ in range(3)]
TONES = [((178, 118, 104), (150, 82, 70), (92, 42, 74)), ((166, 104, 92), (134, 66, 60), (78, 38, 66)),
         ((172, 92, 160), (134, 62, 126), (82, 38, 78)), ((186, 156, 80), (146, 84, 70), (96, 46, 82)),
         ((160, 98, 86), (112, 54, 104), (70, 34, 68)), ((190, 126, 112), (158, 92, 82), (104, 48, 92))]
SPRIGS = [sheet.add(sprig(t)) for t in TONES]
CARPETS = [sheet.add(carpet()) for _ in range(8)]


# Shapes

class Shape:
    def __init__(self):
        self.points, self.faces, self.uvs = [], [], []

    def face(self, corners, uvs):
        n = len(self.points)
        self.points += [tuple(p) for p in corners]
        self.faces.append(tuple(range(n, n + len(corners))))
        self.uvs += uvs

    def fan(self, corners, uvs):
        """Triangles round the first corner. In this order the baker stores them in pairs."""
        n = len(self.points)
        self.points += [tuple(p) for p in corners]
        self.faces += [(n, n + k, n + k + 1) for k in range(len(corners) - 2, 0, -1)]
        self.uvs += uvs

    def triangles(self):
        return sum(len(f) - 2 for f in self.faces)


def mix(a, b, t):
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def tones(top):
    """Which of the four pictures each side takes, by how far it turns from the light."""
    heart, picks = top.mean(0), []
    for i in range(len(top)):
        away = (mix(top[i], top[(i + 1) % len(top)], 0.5) - heart)[:2]
        picks.append(min(3, int((1 + (away[0] - away[1]) / np.linalg.norm(away) / math.sqrt(2)) * 2)))
    return picks


# The large stones, as the original draws them: the middle of the end and of the
# foot in sprite pixels, each with its height, then the radius. The foot is where
# the stone meets the rock; it goes on below. The last word is the end's color.
ORIGINAL = {
    "31": {0: ((41, 14, 15), (41, 26, 3), 5.7, GRAY, CROWNS)},
    "32": {0: ((24.5, 9, 17), (30, 23, 3), 5.4, DARK, BLUE), 1: ((43, 18, 10.5), (41, 27, 3), 4.2, DARK, BLUE)},
    "34": {0: ((37.5, 9, 18), (31, 25, 3), 4.6, GRAY, BLUE), 1: ((43, 19, 12.5), (33, 29, 3), 4, GRAY, BLUE),
           2: ((25, 14.5, 13), (28.5, 26, 3), 3.7, GRAY, BLUE), 3: ((21, 21.5, 10), (25, 30, 3), 3.5, GRAY, BLUE)},
}


def column(shape, end, foot, radius, faces, ends, rnd, joint):
    """A six-sided column with a flat end, square to its length."""
    def spot(u, v, z):
        across, along = u - 32, 2 * (v - 32 + z)  # x - y and x + y, see paint.mjs
        return np.array(((along + across) / 2, (along - across) / 2, z / RISE))

    end, foot = spot(*end), spot(*foot)
    end += [rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.3)]
    radius *= rnd.uniform(0.95, 1.04)
    way = end - foot
    foot -= way * (foot[2] + 5.5) / way[2]  # below the lowest rock, at the brink of a cliff
    way /= np.linalg.norm(way)
    a = np.array((1, 0, 0)) - way * way[0]
    a /= np.linalg.norm(a)
    b = np.cross(way, a)
    turn = rnd.uniform(-0.2, 0.2) + 0.25
    corners = [(k * math.tau / 6 + turn + rnd.uniform(-0.12, 0.12), rnd.uniform(0.94, 1.03)) for k in range(6)]
    top = np.array([end + radius * q * (math.cos(t) * a + math.sin(t) * b) for t, q in corners])
    base = np.array([foot + 0.93 * radius * q * np.array((math.cos(t), math.sin(t), 0)) for t, q in corners])
    whole, lower, upper = faces
    picks = tones(top)

    def ring(t, inset):
        return [mix(mix(p, q, t), mix(foot, end, t), inset) for p, q in zip(base, top)]

    def band(low, high, pictures):
        for k in range(6):
            m, paint = (k + 1) % 6, pictures[picks[k]]
            shape.face([low[k], low[m], high[m], high[k]], [paint(0, 1), paint(1, 1), paint(1, 0), paint(0, 0)])

    crest = ring(1, 0)
    if joint:
        under, over = ring(joint - 0.05, 0), ring(joint, 0.1)
        band(ring(0, 0), under, lower)
        band(under, over, EDGES)
        band(over, crest, upper)
    else:
        band(ring(0, 0), crest, whole)
    flat = [mix(p, end, 0.12) + way * 0.35 for p in crest]
    band(crest, flat, EDGES)
    paint = ends[rnd.randrange(len(ends))]
    shape.fan(flat, [paint(*c) for c in ((0, 0), (1, 0), (1, 1), (0, 1), (1, 1), (1, 0))])


def chunk(shape, part, rnd, joint):
    """A stone inside its old outline: a column whose end broke in two steps. joint is the height, 0 to 1, of a groove where a tall one has cracked,
    or None. The foot, the crown and the peak stay on the old surface, so a craft
    is stopped where it was before."""
    base, top, peak = (np.array(part[k]) for k in ("base", "top", "peak"))
    middle, heart = base.mean(0), top.mean(0)
    # The step crosses two sides that do not touch. Each gets a corner there.
    first = rnd.randrange(5)
    cuts = {first: rnd.uniform(0.35, 0.65), (first + rnd.choice((2, 3))) % 5: rnd.uniform(0.35, 0.65)}
    outline, marks = [], []  # which side, and how far along it
    for i in range(5):
        outline.append((i, 0))
        if i in cuts:
            marks.append(len(outline))
            outline.append((i, cuts[i]))
    n = len(outline)

    def ring(t, inset):
        axis = mix(middle, heart, t)
        inset = max(inset, 0.005)  # the baker rounds, and must not round outward
        corner = [mix(base[i], top[i], t) for i in range(5)]
        return [mix(mix(corner[i], corner[(i + 1) % 5], f), axis, inset) for i, f in outline]

    # A side shows one picture, or a half of it on each side of a cut.
    strips = tones(top)
    WHOLE, LOWER, UPPER = GRAY

    def band(low, high, pictures):
        for k in range(n):
            m = (k + 1) % n
            i, f = outline[k]
            paint, a, b = pictures[strips[i]], 0.5 if f else 0, 0.5 if outline[m][1] else 1
            shape.face([low[k], low[m], high[m], high[k]], [paint(a, 1), paint(b, 1), paint(b, 0), paint(a, 0)])

    if joint:
        under, over = ring(joint - 0.05, 0), ring(joint, 0.1)
        band(ring(0, 0), under, LOWER)
        band(under, over, EDGES)
        crest = ring(1, 0)
        band(over, crest, UPPER)
    else:
        crest = ring(1, 0)
        band(ring(0, 0), crest, WHOLE)

    # The end of the column, one half higher than the other.
    a, b = marks
    halves = [list(range(a, b + 1)), list(range(b, n)) + list(range(0, a + 1))]
    height = lambda half: np.mean([mix(crest[k], peak, 0.5)[2] for k in half])
    halves.sort(key=height)
    # A deep break in a small stone looks like a hole.
    levels = (rnd.uniform(0.34, 0.42) if joint else rnd.uniform(0.52, 0.6), rnd.uniform(0.7, 0.78))
    peak[2] -= 0.005
    for half, level in zip(halves, levels):
        flat = [mix(crest[k], peak, level) for k in half]
        for k in range(len(half) - 1):
            rim = EDGES[strips[outline[half[k]][0]] % len(EDGES)]
            shape.face([crest[half[k]], crest[half[k + 1]], flat[k + 1], flat[k]], [rim(0, 1), rim(1, 1), rim(1, 0), rim(0, 0)])
        if half is halves[1]:
            flat.insert(0, peak)  # the break still reaches the old peak
        paint = CROWNS[rnd.randrange(len(CROWNS))]
        # Every pair of triangles spans the whole picture.
        shape.fan(flat, [paint(0, 0)] + [paint(*((1, 0), (1, 1), (0, 1), (1, 1))[k % 4]) for k in range(len(flat) - 1)])
    low, high = ([mix(crest[k], peak, level) for k in (halves[1][-1], halves[1][0])] for level in levels)
    strip = UPPER[1]
    shape.face([low[0], low[1], high[1], high[0]], [strip(0, 1), strip(1, 1), strip(1, 0), strip(0, 0)])
    shape.face([high[0], high[1], peak], [strip(0, 1), strip(1, 1), strip(0.5, 0)])


# Moss

HULLS = ((5, 5), (17, 8), (21, 8))  # radius and half height of the craft, from physics.js
CELL, N = 0.25, 128  # a tile as a grid of points
MARGIN = 0.06
X, Y = np.meshgrid(*[(np.arange(N) + 0.5) * CELL - 16] * 2)


def shown(tile):
    """How much moss the original paints round each point of a tile, 0 to 1."""
    data = np.fromfile(MAP, np.uint8)
    colors = data[200000:200768].reshape(-1, 3).astype(int)
    tiles = (len(data) - 200768) // (1024 + 65 * 49)
    art = data[200768 + 1024 * tiles:].reshape(tiles, 49, 65)
    # As in terrain.mjs, keep off the dark pixels at the front of the tile.
    x, y = ((v + 16) * 30.3 / 32 + 0.5 for v in (X, Y))
    r, g, b = np.moveaxis(colors[art[tile, np.floor((x + y) / 2).astype(int), np.floor(32 + x - y).astype(int)]], -1, 0)
    moss = (np.ptp((r, g, b), axis=0) > 30) & ~((b > r) & (g > r))
    return sum(np.roll(moss, (i, j), (0, 1)) for i in range(-3, 4) for j in range(-3, 4)) / 49


def tuft(shape, x, y, high, half, rnd):
    foot = [(x + half * a, y + half * b, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in (0, 2):
        paint = SPRIGS[rnd.randrange(len(SPRIGS))]
        shape.fan([(x, y, high), foot[k], foot[k + 1], foot[(k + 2) % 4]], [paint(0.5, 0), paint(0, 1), paint(1, 1), paint(0, 1)])


def reach(tufts):
    """The height, in the scene's units, that no hull gets below over each point.
    Outside the tile nothing holds a hull up, so a cliff there cannot matter."""
    ground = np.zeros((N, N))
    for x, y, high, half in tufts:
        ground = np.maximum(ground, high * RISE * (1 - np.maximum(abs(X - x), abs(Y - y)) / half))
    lowest = np.full((N, N), np.inf)
    for r, h in HULLS:
        k = int(r / CELL)
        o = np.arange(-k, k + 1) * CELL
        d = (o[:, None] ** 2 + o[None] ** 2) / r ** 2
        ball = [(i - k, j - k, h * math.sqrt(1 - d[i, j])) for i, j in np.argwhere(d < 1)]
        center = np.full((N + 2 * k, N + 2 * k), -np.inf)  # where the hull's middle comes to rest
        for i, j, b in ball:
            view = center[k + i:k + i + N, k + j:k + j + N]
            np.maximum(view, ground + b, out=view)
        under = np.full((N, N), np.inf)
        for i, j, b in ball:
            np.minimum(under, center[k + i:k + i + N, k + j:k + j + N] - b, out=under)
        lowest = np.minimum(lowest, under)
    return np.maximum(lowest, 0)


def inside(p, q, r):
    """Grid points in a triangle, with their weights."""
    d = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if abs(d) < 1e-6:
        return None
    a = ((X - p[0]) * (r[1] - p[1]) - (Y - p[1]) * (r[0] - p[0])) / d
    b = ((q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0])) / d
    ok = (a >= -0.03) & (b >= -0.03) & (a + b <= 1.03)
    return (1 - a - b)[ok], a[ok], b[ok], ok


def cushions(shape, tufts, cover, rnd):
    """Fill the hollows between the tufts with low moss."""
    limit = reach(tufts)
    n = 17  # squares along a side, 2 units each
    jog = lambda k: rnd.uniform(-0.6, 0.6) if 0 < k < n else 0
    points = {}
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = -16 + 32 * i / n + jog(i), -16 + 32 * j / n + jog(j)
            at = min(N - 1, int((y + 16) / CELL)), min(N - 1, int((x + 16) / CELL))
            bare = cover[at] < 0.42 or i in (0, n) or j in (0, n)
            points[i, j] = [x, y, 0 if bare else max(0, limit[at] - MARGIN)]
    faces = [f for j in range(n) for i in range(n) for f in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1)))]
    # A flat face lies above a scooped limit, so lower its corners until it clears.
    spans = {f: inside(*(points[k] for k in f)) for f in faces}
    for _ in range(1000):
        worst = 0
        for f, span in spans.items():
            if span is None or not span[3].any() or not any(points[k][2] for k in f):
                continue
            a, b, c, ok = span
            over = (a * points[f[0]][2] + b * points[f[1]][2] + c * points[f[2]][2] - np.maximum(limit[ok] - MARGIN, 0)).max()
            if over > 0.004:
                worst = max(worst, over)
                for k in f:
                    points[k][2] = max(0, points[k][2] - over)
        if worst == 0:
            break
    else:
        raise RuntimeError("a cushion still stands where a craft can touch it")
    top = 0
    for j in range(n):
        for i in range(n):
            square = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            keep = [t for t in ((0, 1, 2), (0, 2, 3)) if max(points[square[k]][2] for k in t) >= 0.15]
            if not keep:
                continue
            top = max(top, *(points[k][2] for k in square))
            corners = square if len(keep) == 2 else [square[k] for k in keep[0]]
            # Neighbors mirror the picture, so it runs on across them.
            paint = CARPETS[(3 * (i // 2) + 5 * (j // 2)) % len(CARPETS)]
            uv = [paint(a % 2, b % 2) for a, b in corners]
            # A corner on the ground sinks a little, so the two surfaces do not flicker.
            shape.fan([(points[k][0], points[k][1], points[k][2] / RISE if points[k][2] else -0.05) for k in corners], uv)
    return top


def surface(name, image):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    look = m.node_tree.nodes["Principled BSDF"]
    look.inputs["Roughness"].default_value = 0.95
    look.inputs["Metallic"].default_value = 0
    picture = m.node_tree.nodes.new("ShaderNodeTexImage")
    picture.image = image
    m.node_tree.links.new(picture.outputs["Color"], look.inputs["Base Color"])
    return m


def place(name, shape, material, at):
    mesh = bpy.data.meshes.new(name)
    # Map y runs toward the reader, Blender's away.
    mesh.from_pydata([(x, -y, z) for x, y, z in shape.points], [], [f[:1] + f[:0:-1] for f in shape.faces])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        layer.data[loop.index].uv = shape.uvs[loop.vertex_index]
    mesh.materials.append(material)
    mesh.validate()
    thing = bpy.data.objects.new(name, mesh)
    thing.location = at
    bpy.context.collection.objects.link(thing)


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    image = sheet.image()
    rock, flora = surface("rock", image), surface("flora", image)
    for i, (name, parts) in enumerate(OUTLINE.items()):
        rnd, shape = random.Random(name), Shape()
        if name.startswith("stone/"):
            moved = ORIGINAL.get(name.split("/")[1], {})
            tall = 0 if moved else max(range(len(parts)), key=lambda k: parts[k]["peak"][2])
            for k, part in enumerate(parts):
                joint = rnd.uniform(0.52, 0.66) if k == tall and part["peak"][2] > 6 else None
                if k in moved:
                    column(shape, *moved[k], rnd, joint)
                else:
                    chunk(shape, part, rnd, joint)
        else:
            for part in parts:
                tuft(shape, *part, rnd)
            top = cushions(shape, parts, shown(int(name.split("/")[1])), rnd)
            assert top <= RISE * max(high for _, _, high, _ in parts)
            print(f"  cushions up to {top:.2f}")
        # Models stand apart only so that Blender shows them all.
        place(name, shape, rock if name.startswith("stone/") else flora, (40 * (i % 8), -40 * (i // 8), 0))
        print(f"{name}: {shape.triangles()} triangles")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_normals=False, export_yup=True,
                              export_animations=False, export_image_format="AUTO", export_apply=False)


if __name__ == "__main__":
    main(HERE.parent / "models/moss-stones.glb")
