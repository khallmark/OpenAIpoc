"""Broken pieces for the ground viewer: boards, rubble, bent sheets and torn edges.

Each node is one version of one kind, named kind_n, at a typical size. A viewer
picks a version, stretches it to the piece that broke and lays it where it fell;
`half` in the node's extras is the half size to divide by first. The second UV set
holds, as u, how far a face has lost the finish of the part it broke from: 0 keeps
the part's paint, 1 shows the material.
"""

import math

import bpy
import numpy as np
from kit import publish

cos, sin = math.cos, math.sin
SIZE = 1024
# The square of the picture each material covers, texels to a unit, and its look.
SHEET = {
    "concrete": (0, 0, 512, (.36, .34, .31), 0.95, 0),
    "timber": (512, 0, 512, (.56, .41, .26), 0.8, 0),
    "plaster": (0, 512, 256, (.55, .53, .47), 0.95, 0),
    "steel": (256, 512, 256, (.30, .31, .33), 0.45, 1),
    "rust": (512, 512, 256, (.30, .17, .10), 0.9, 0),
    "cloth": (768, 512, 256, (.25, .28, .36), 1, 0),
    "glass": (0, 768, 256, (.62, .76, .78), 0.15, 0),
}
TEXELS = 12


def randoms(seed):
    """The sequence of random() in ground/battle.js."""
    a, low = seed & 0xFFFFFFFF, 0xFFFFFFFF

    def step():
        nonlocal a
        a = (a + 0x6D2B79F5) & low
        t = ((a ^ (a >> 15)) * (a | 1)) & low
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & low)) & low
        return ((t ^ (t >> 14)) & low) / 4294967296

    return step


def turned(a, b, c):
    ca, sa, cb, sb, cc, sc = cos(a), sin(a), cos(b), sin(b), cos(c), sin(c)
    return ((cb * cc, cb * sc, -sb), (sa * sb * cc - ca * sc, sa * sb * sc + ca * cc, sa * cb),
            (ca * sb * cc + sa * sc, ca * sb * sc - sa * cc, ca * cb))


# Every shape fills -1 to 1. quad takes four corners and how bare the face is;
# above 1 it belongs to the concrete below a floor.

def splinters(quad, rand, root, tip, y0, y1, strands):
    """Torn wood from root to near tip. Neighbouring fibres break at about the
    same place, with a few long splinters, so it never looks like a comb."""
    right = tip > root

    def face(a, b, c, d, bare):
        quad(a, b, c, d, bare) if right else quad(d, c, b, a, bare)

    edges = [i / strands + ((rand() - .5) * .9 / strands if 0 < i < strands else 0) for i in range(strands + 1)]
    far = rand()
    for i in range(strands):
        far = max(.04, min(.75, far + (rand() - .5) * .55))
        out = root + (tip - root) * (.75 + .25 * rand() if rand() < .22 else far)
        a, b = y0 + (y1 - y0) * edges[i], y0 + (y1 - y0) * edges[i + 1]
        m, wide, top = a + (b - a) * (.2 + .6 * rand()), (b - a) * (.08 + .3 * rand()), .2 + .8 * rand()
        low = max(-1, top - .3 - .7 * rand())
        face((root, a, 1), (out, m - wide, top), (out, m + wide, top), (root, b, 1), .35)
        face((root, b, -1), (out, m + wide, low), (out, m - wide, low), (root, a, -1), 1)
        face((root, a, -1), (out, m - wide, low), (out, m - wide, top), (root, a, 1), .9)
        face((root, b, 1), (out, m + wide, top), (out, m + wide, low), (root, b, -1), .9)
        face((out, m - wide, low), (out, m + wide, low), (out, m + wide, top), (out, m - wide, top), 1)


def slats(quad, x0, x1, y0, y1):
    quad((x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1), 0)
    quad((x0, y1, -1), (x1, y1, -1), (x1, y0, -1), (x0, y0, -1), .5)
    quad((x0, y0, -1), (x1, y0, -1), (x1, y0, 1), (x0, y0, 1), .4)
    quad((x1, y1, -1), (x0, y1, -1), (x0, y1, 1), (x1, y1, 1), .4)


def board(quad, seed):
    rand = randoms(seed)
    left, right = -.55 - .35 * rand(), .55 + .35 * rand()
    slats(quad, left, right, -1, 1)
    splinters(quad, rand, right, 1, -1, 1, 4)
    splinters(quad, rand, left, -1, -1, 1, 4)


def ends(quad, seed):
    """Where floorboards snapped: three planks, each ending somewhere else."""
    rand = randoms(seed)
    for i in range(3):
        y0 = -1 + i * 2 / 3 + .01
        y1, root = y0 + .647, .02 + .72 * rand() ** 1.3
        slats(quad, -.12, root, y0, y1)
        splinters(quad, rand, root, min(1, root + .1 + .3 * rand()), y0, y1, 4)


def sides(quad, seed):
    """Alongside a board only stretches of the next one hold on, split along the grain."""
    rand = randoms(seed)
    y = -1 + .15 * rand()
    while y < .85:
        end = min(1, y + .25 + .6 * rand())
        wide = .25 + .75 * rand()
        a = y + .12 * rand()
        b = end - .16 * rand()
        quad((-.1, y, 1), (wide, a, .8), (wide * .7, b, .8), (-.1, end, 1), .15)
        quad((-.1, y, -1), (wide, a, -.6), (wide, a, .8), (-.1, y, 1), 1)
        quad((wide, a, -.6), (wide * .7, b, -.6), (wide * .7, b, .8), (wide, a, .8), 1)
        quad((wide * .7, b, -.6), (-.1, end, -1), (-.1, end, 1), (wide * .7, b, .8), 1)
        y = end + .05 + .35 * rand()


def lip(quad, seed):
    """A broken slab edge: jagged on top, and undercut below."""
    rand, n, line = randoms(seed), 11, []
    for i in range(n + 1):
        x = .12 + .2 * rand() if i in (0, n) else .08 + .92 * rand() ** 1.7
        y = -1 + 2 * (i + ((rand() - .5) * .7 if 0 < i < n else 0)) / n
        low = x * (.3 + .9 * rand())
        line.append((y, x, low, x * (.8 + .4 * rand())))
    for (ay, ax, alow, amid), (by, bx, blow, bmid) in zip(line, line[1:]):
        quad((-.1, ay, 1), (ax, ay, 1), (bx, by, 1), (-.1, by, 1), .1)
        quad((amid, ay, .1), (bmid, by, .1), (bx, by, 1), (ax, ay, 1), .9)
        quad((alow, ay, -1), (blow, by, -1), (bmid, by, .1), (amid, ay, .1), 1)


def laid(build):
    """Boards on the broken concrete they were laid on."""
    def both(quad, seed):
        def squash(at, by, x=1):
            return lambda p: (p[0] * x, p[1], at + by * p[2])
        top, below = squash(.9, .1), squash(-.1, .9, .8)
        build(lambda a, b, c, d, bare: quad(*map(top, (a, b, c, d)), bare), seed)
        lip(lambda a, b, c, d, bare: quad(*map(below, (a, b, c, d)), 2), seed + 1)
    return both


def handful(count, long):
    """Small loose bits lying around a point, denser in the middle."""
    def build(quad, seed):
        rand = randoms(seed)
        for _ in range(count):
            a, r = rand() * 2 * math.pi, rand() ** .8
            x, y, turn = cos(a) * r, sin(a) * r, rand() * math.pi
            size = .1 + .3 * rand() if long else .05 + .13 * rand() ** 2
            wide = .012 + .03 * rand() if long else size * (.5 + .5 * rand())
            h = .25 + .3 * rand() if long else .3 + .7 * rand() * size / .18
            shade = rand()

            def p(u, v, z):
                return (x + (u * cos(turn) * size - v * sin(turn) * wide), y + (u * sin(turn) * size + v * cos(turn) * wide), z)
            base = [p(-1, -.6, 0), p(.7, -1, 0), p(1, .5, 0), p(-.5, 1, 0)]
            top = [p(-.6, -.4, h), p(.5, -.6, h * .8), p(.6, .3, h * .9), p(-.4, .6, h * .7)]
            quad(*top, shade)
            for k in range(4):
                quad(base[k], base[(k + 1) % 4], top[(k + 1) % 4], top[k], shade)
    return build


def bed(quad, seed):
    """What a broken slab leaves: stones of every size heaped on fines, most of
    them small. Lengths are in units for a heap 19 wide and 7 high."""
    rand, n = randoms(seed), 9
    lobes = [rand() * 6, rand() * 6]

    def height(x, y):
        a = math.atan2(y, x)
        edge = .86 + .1 * sin(3 * a + lobes[0]) + .06 * sin(5 * a + lobes[1])
        return max(0, 1 - (math.hypot(x, y) / edge) ** 3)

    grid = []
    for i in range(n + 1):
        grid.append([])
        for j in range(n + 1):
            x, y = 2 * (i + (rand() - .5) * .6) / n - 1, 2 * (j + (rand() - .5) * .6) / n - 1
            h = height(x, y)
            grid[i].append((x, y, h * (.42 + .2 * rand()) if h else -.1))
    for i in range(n):
        for j in range(n):
            quad(grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1], 1)
    for _ in range(150):
        a, d = rand() * 2 * math.pi, math.sqrt(rand()) * 1.02
        x, y, size = cos(a) * d, sin(a) * d, .45 + 2.7 * rand() ** 3.2
        axes = turned(rand() * 6.3, rand() * 6.3, rand() * 6.3)
        shape = (size, size * (.55 + .4 * rand()), size * (.4 + .4 * rand()))
        z, shade, at = height(x, y) * (.42 + .4 * rand()) + size * .35 / 7, .15 + .8 * rand(), []
        for c in range(8):
            p = [(1 if c >> k & 1 else -1) * shape[k] * (.62 + .38 * rand()) for k in range(3)]
            q = [sum(axes[m][k] * p[m] for m in range(3)) for k in range(3)]
            at.append((x + q[0] / 19, y + q[1] / 19, z + q[2] / 7))
        for corners in ((1, 3, 7, 5), (0, 4, 6, 2), (2, 6, 7, 3), (0, 1, 5, 4), (4, 5, 7, 6), (0, 2, 3, 1)):
            quad(*(at[k] for k in corners), shade)


def strip(quad, seed):
    """Sheet metal and bars, kinked where they gave way."""
    rand = randoms(seed)
    bends = [(-1, 0), (-.45 + .3 * rand(), .4 + rand() * 1.6), (.25 + .3 * rand(), -.2 + rand()), (1, rand() * 1.8)]
    for (a, u), (b, v) in zip(bends, bends[1:]):
        quad((a, -1, u + 1), (b, -1, v + 1), (b, 1, v + 1), (a, 1, u + 1), 0)
        quad((a, 1, u - 1), (b, 1, v - 1), (b, -1, v - 1), (a, -1, u - 1), .6)
        quad((a, -1, u - 1), (b, -1, v - 1), (b, -1, v + 1), (a, -1, u + 1), .3)
        quad((b, 1, v - 1), (a, 1, u - 1), (a, 1, u + 1), (b, 1, v + 1), .3)
    z = bends[3][1]
    quad((1, -1, z - 1), (1, 1, z - 1), (1, 1, z + 1), (1, -1, z + 1), 1)
    quad((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1), 1)


def tube(quad, seed):
    """A length of a limb, with a collar where it was jointed and a torn end
    that shows the hollow inside."""
    rand, n = randoms(seed), 12
    bend = .25 * (rand() - .5)

    def ring(x, r, rough=0):
        out = []
        for i in range(n):
            a = (i + .5) / n * 2 * math.pi
            out.append((x - rough * rand(), cos(a) * r, sin(a) * r + bend * x * x))
        return out

    def join(a, b, bare):
        for i in range(n):
            j = (i + 1) % n
            quad(a[i], b[i], b[j], a[j], bare)

    torn = ring(1, .72, .45)
    inner = [(x - .02, y * .78, z * .78) for x, y, z in torn]
    rings, deep = [ring(-1, .6), ring(-1, 1), ring(-.72, 1), ring(-.72, .72), torn], ring(.1, .5)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        join(b, a, .5 if k == 1 else 0)
    join(inner, torn, 1)
    join(deep, inner, 1)
    for i in range(1, n - 1):
        quad(rings[0][0], rings[0][i + 1], rings[0][i], rings[0][i], .8)
        quad(deep[0], deep[i], deep[i + 1], deep[i + 1], 1)


def casing(quad, seed):
    """Half of a rounded shell, split along its seam, with a ragged edge."""
    rand, n, m, outer = randoms(seed), 14, 6, []
    for i in range(n + 1):
        a, row = math.pi * i / n, []
        for j in range(m + 1):
            x = 2 * j / m - 1
            wide = math.sqrt(1 - .6 * x * x)
            row.append((x, cos(a) * wide, 2 * sin(a) * wide - 1))
        outer.append(row)
    for i in (0, n):
        outer[i] = [(x, y, z + .5 * rand()) for x, y, z in outer[i]]
    inner = [[(x * .93, y * .86, (z + 1) * .86 - 1) for x, y, z in row] for row in outer]
    for i in range(n):
        for j in range(m):
            quad(outer[i][j], outer[i + 1][j], outer[i + 1][j + 1], outer[i][j + 1], 0)
            quad(inner[i][j], inner[i][j + 1], inner[i + 1][j + 1], inner[i + 1][j], 1)
        quad(outer[i][0], inner[i][0], inner[i + 1][0], outer[i + 1][0], .7)
        quad(inner[i][m], outer[i][m], outer[i + 1][m], inner[i + 1][m], .7)
    for j in range(m):
        quad(inner[0][j], outer[0][j], outer[0][j + 1], inner[0][j + 1], .7)
        quad(outer[n][j], inner[n][j], inner[n][j + 1], outer[n][j + 1], .7)


def joint(quad, seed):
    """A collar with teeth round it, open in the middle."""
    n = 16

    def ring(r, z, teeth=False):
        out = []
        for i in range(n):
            a, far = (i + seed) / n * 2 * math.pi, r * .8 if teeth and i & 2 else r
            out.append((cos(a) * far, sin(a) * far, z))
        return out

    top, low, hole, under = ring(1, 1, True), ring(1, -1, True), ring(.45, 1), ring(.45, -1)
    for i in range(n):
        j = (i + 1) % n
        quad(low[i], low[j], top[j], top[i], .3)
        quad(top[i], top[j], hole[j], hole[i], 0)
        quad(hole[i], hole[j], under[j], under[i], 1)
        quad(under[i], under[j], low[j], low[i], .5)


def shard(quad, seed):
    rand = randoms(seed)
    p = [(-1, -.7 + .5 * rand()), (.2 + .6 * rand(), -1), (1, .1 + .5 * rand()), (-.4 + .4 * rand(), 1)]
    quad(*((x, y, 1) for x, y in p), 0)
    quad(*((x, y, -1) for x, y in p[::-1]), .2)
    for a, b in zip(p, p[1:] + p[:1]):
        quad((*a, -1), (*b, -1), (*b, 1), (*a, 1), .8)


def cloth(quad, seed):
    """A limp scrap that follows the bumps below it, with a torn outline."""
    rand, n, grid = randoms(seed), 5, []
    for i in range(n + 1):
        grid.append([])
        for j in range(n + 1):
            pull = .72 + .28 * rand() if i in (0, n) or j in (0, n) else 1
            x, y = (2 * i / n - 1) * pull, (2 * j / n - 1) * pull
            grid[i].append((x, y, -.6 + .9 * sin(x * 2.3 + seed) * sin(y * 2.9 + seed * 2) + .5 * rand()))
    for i in range(n):
        for j in range(n):
            quad(grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1], 0)


def block(quad, seed):
    """Two dressed faces, on z, and broken sides. Few, large facets keep it
    angular: rounder shapes read as pebbles."""
    rand, n = randoms(seed), 7
    heights, ring = (-1, -.15 + .4 * rand(), 1), []
    # Walk the outline of a square, pulling some points in to break it.
    for i in range(n):
        a = (i + .15 + .7 * rand()) / n * 2 * math.pi
        square = 1 / max(abs(cos(a)), abs(sin(a)))
        ring.append((cos(a) * square, sin(a) * square))
    level = []
    for k, z in enumerate(heights):
        level.append([])
        for x, y in ring:
            pull = 1 - .1 * rand() if k == 1 else .74 + .26 * rand()
            level[k].append((x * pull, y * pull, z + (rand() - .5) * .5 if k == 1 else z * (1 - .22 * rand() * rand())))
    for i in range(n):
        j = (i + 1) % n
        for k in (0, 1):
            quad(level[k][i], level[k][j], level[k + 1][j], level[k + 1][i], 1)
        quad((0, 0, 1), level[2][i], level[2][j], (0, 0, 1), 0)
        quad((0, 0, -1), level[0][j], level[0][i], (0, 0, -1), .4)


def clad(quad, seed):
    """A block with a few boards on top that end at different places."""
    rand = randoms(seed)

    def down(p):
        return (p[0], p[1], p[2] * .84 - .16)

    def lift(a, b, c, d, bare):
        quad(*((x, y, .84 + .16 * z) for x, y, z in (a, b, c, d)), bare)

    block(lambda a, b, c, d, bare: quad(*map(down, (a, b, c, d)), 2), seed)
    for i in range(2):
        y0 = -.86 + i * .86 + .015
        y1, x0, x1 = y0 + .83, -.45 - .35 * rand(), .45 + .35 * rand()
        slats(lift, x0, x1, y0, y1)
        splinters(lift, rand, x1, min(1.15, x1 + .4), y0, y1, 5)
        splinters(lift, rand, x0, max(-1.15, x0 - .4), y0, y1, 5)


# name: (builder, versions, half size in units, material)
KINDS = {
    "board": (board, 4, (9, 3.5, .5), "timber"),
    "block": (block, 4, (4, 3.5, 3), "concrete"),
    "plaster": (block, 4, (4, 3.5, 3), "plaster"),
    "clad": (clad, 3, (6, 6, 3), "timber"),
    "grit": (handful(15, False), 2, (7, 5.6, 1.6), "concrete"),
    "crumb": (handful(15, False), 2, (6, 4.8, 1.6), "plaster"),
    "sliver": (handful(11, True), 2, (7, 5.6, 1.6), "timber"),
    "bed": (bed, 3, (19, 19, 7), "concrete"),
    "end": (laid(ends), 3, (8, 12, 3), "timber"),
    "side": (laid(sides), 2, (6, 12, 3), "timber"),
    "lip": (lip, 3, (6, 12, 3), "concrete"),
    "strip": (strip, 2, (6, 3, .4), "steel"),
    "rod": (strip, 2, (7, .3, .3), "rust"),
    "shard": (shard, 2, (2.2, 1.5, .25), "glass"),
    "cloth": (cloth, 2, (4.5, 3.2, 1.3), "cloth"),
    # What a robot leaves, with strips for its plates.
    "tube": (tube, 3, (6, 1.3, 1.3), "steel"),
    "casing": (casing, 3, (5, 4, 2.5), "steel"),
    "joint": (joint, 2, (2.75, 2.75, .9), "steel"),
    "scrap": (handful(11, True), 2, (7, 5.6, 1.6), "steel"),
}


def noise(x, y, seed):
    """Smooth noise from 0 to 1 at arrays of points."""
    table = np.random.default_rng(seed).random((64, 64))
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    f, g = x - i, y - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)

    def at(a, b):
        return table[(j + b) % 64, (i + a) % 64]
    return (at(0, 0) * (1 - f) + at(1, 0) * f) * (1 - g) + (at(0, 1) * (1 - f) + at(1, 1) * f) * g


def paint():
    """The three pictures of the model. Red of `orm` is the fine relief, which a
    viewer can also lay over the paint a piece has kept."""
    color, orm, normal = (np.ones((SIZE, SIZE, 4), np.float32) for _ in range(3))
    normal[...] = (.5, .5, 1, 1)
    for seed, (name, (left, low, side, base, rough, metal)) in enumerate(SHEET.items()):
        v, u = np.mgrid[0:side, 0:side] / TEXELS
        grit = noise(u * 1.7, v * 1.7, seed) * .55 + noise(u * 4.1, v * 4.1, seed + 20) * .45 + (noise(u * 5.7, v * 5.7, seed + 40) - .5) * .5
        if name == "timber":
            relief = noise(u * .22, v * 2.6, seed) * .75 + noise(u * .5, v * 5.2, seed + 20) * .25
        elif name in ("concrete", "plaster"):
            relief = grit
        else:
            relief = .4 + .2 * grit
        relief = np.clip(relief, 0, 1)
        slope = [np.gradient(relief, axis=k) * 1.2 for k in (1, 0)]
        long = np.sqrt(slope[0] ** 2 + slope[1] ** 2 + 1)
        spot = (slice(low, low + side), slice(left, left + side))
        for k in range(3):
            color[spot][..., k] = np.clip(base[k] * (.62 + .76 * relief), 0, 1)
            normal[spot][..., k] = .5 + .5 * (-slope[k] if k < 2 else 1) / long
        orm[spot][..., 0], orm[spot][..., 1], orm[spot][..., 2] = relief, rough, metal
    images = {}
    for key, pixels in (("color", color), ("orm", orm), ("normal", normal)):
        image = images[key] = bpy.data.images.new(f"debris-{key}", SIZE, SIZE, alpha=False)
        image.colorspace_settings.name = "sRGB" if key == "color" else "Non-Color"
        image.pixels.foreach_set(pixels.ravel())
        image.pack()
    return images


def model(name, build, half, own, seed, materials):
    faces = []

    def quad(a, b, c, d, bare):
        for corners in ((a, b, c), (a, c, d)):
            if len(set(corners)) == 3:
                faces.append((corners, min(1, bare), "concrete" if bare > 1.5 else own))

    build(quad, seed)
    used = sorted({f[2] for f in faces})
    points, index = [], {}
    for corners, _, _ in faces:
        for p in corners:
            if p not in index:
                index[p] = len(points)
                points.append(tuple(v * h for v, h in zip(p, half)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [tuple(index[p] for p in f[0]) for f in faces])
    if len(mesh.polygons) != len(faces):
        raise ValueError(f"{name} lost faces")
    for material in used:
        mesh.materials.append(materials[material])
    place, bared = mesh.uv_layers.new(name="UVMap"), mesh.uv_layers.new(name="Bare")
    rand = randoms(seed)
    for polygon, (_, bare, material) in zip(mesh.polygons, faces):
        polygon.material_index = used.index(material)
        polygon.use_smooth = False
        left, low, side = SHEET[material][:3]
        n, at = polygon.normal, [mesh.vertices[i].co for i in polygon.vertices]
        up = max(range(3), key=lambda k: abs(n[k]))
        # Grain runs along x, which the end of a board does not have.
        across = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[up]
        flat = [[p[k] * TEXELS for k in across] for p in at]
        for k in (0, 1):
            a, b = min(p[k] for p in flat), max(p[k] for p in flat)
            # The whole piece lies on its square as one. Where it is too long, each
            # face finds its own place.
            shift, room = side / 2, side - (b - a) - 4
            if a + shift < 2 or b + shift > side - 2:
                shift = 2 + rand() * room - a
            for p in flat:
                p[k] += shift
        for loop, p in zip(polygon.loop_indices, flat):
            place.data[loop].uv = ((left + p[0]) / SIZE, (low + p[1]) / SIZE)
            bared.data[loop].uv = (bare, 0)
    ob = bpy.data.objects.new(name, mesh)
    ob["half"] = half
    bpy.context.scene.collection.objects.link(ob)


def build():
    images, materials = paint(), {}
    for name, (*_, rough, metal) in SHEET.items():
        # All are opaque and dull enough to share the slot for plain material.
        materials[name] = bpy.data.materials.new(f"debris.{name}.dark")
        materials[name].use_nodes = True
        publish(materials[name], {"glow": 0, "alpha": 1}, images)
    for kind, (shape, versions, half, own) in KINDS.items():
        for i in range(versions):
            model(f"{kind}_{i}", shape, half, own, 5 + i * 18, materials)


# The Police Station is the first map that breaks into these.
MODELS = {"debris": (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": ["02POLICE"],
                             "inferred": ["every shape and material"]})}
