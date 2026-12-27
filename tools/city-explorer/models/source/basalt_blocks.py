"""Basalt of the alien gate's cavern, sprites 48F87 to 48F118: a block that fills its
tile, a half block with a slanting face, and that half block with a ledge at its foot.

The one map with this rock holds some 8,000 of these tiles, three storeys deep, so a tile
has about 190 triangles. All relief is cut into it: its sides and its top lie on the
borders of the tile. The chips in its upright edges are the same on all of them and end
below the top, so any two tiles close, whichever way they are turned.

Each face is a crowd of pillars, drawn from the back to the front, that goes on in the
next tile and in the next storey. They paint the face and dent its normals. The deepest
hollows over their heads are real. All tones share one drawing, so the rock runs on where
the maps go from one tone to the next."""

import numpy as np
from mathutils.geometry import tessellate_polygon

from vat_parts import *

USES = ["vat_parts.py"]
# The top. A tile ends below 20, where the next one begins.
TOP = 19.99
# The ledge lies a hair above the floor tile that shares its place.
LEDGE = 2.05
DOT = 10  # picture dots to a unit
# Heads of the pillars that stand on an upright edge, with the depth of the chip above.
CHIPS = ((3.6, 2.4), (12.6, 2.0))
RISE = 4.4  # height of a chip

# From the hollows between the pillars to their lit heads, on the sides and on the top.
TONES = {
    "pale": (((10, 9, 9), (56, 52, 49), (107, 99, 97), (151, 144, 141), (178, 175, 172)), 0.66),
    "mid": (((6, 6, 5), (46, 43, 35), (83, 74, 71), (112, 102, 98), (134, 125, 121)), 0.62),
    "dim": (((3, 3, 2), (28, 27, 19), (61, 53, 48), (90, 81, 76), (110, 101, 96)), 0.58),
    "dark": (((1, 1, 1), (6, 6, 4), (15, 15, 10), (46, 44, 33), (74, 70, 60)), 0.92),
}


class Face:
    """The pillars of one upright face, as middle, half width, head and shade, and the
    hollows that are real, as pillar and top."""

    def __init__(self, seed, width):
        pick = random.Random(seed)
        n = round(width / 4.8)
        self.width, self.pillars = width, [(0, 2.7, z, 0.02) for z, _ in CHIPS]
        for i in range(1, n):
            z = pick.uniform(0, 5)
            for _ in range(3):
                self.pillars.append((width * i / n + pick.uniform(-1.1, 1.1), pick.uniform(2.1, 3.3), z, pick.uniform(-0.13, 0.13)))
                z += pick.uniform(5.4, 7.6)
        spots = [p for p in self.pillars[2:] if 1.2 < p[2] < 14 and p[1] + 0.6 < p[0] < width - p[1] - 0.6]
        pick.shuffle(spots)
        self.hollows = []
        for p in spots:
            clear = lambda u, w, z: abs(p[0] - u) > p[1] + w - 0.2 or abs(p[2] - z) > 5.6
            edges = [(u, d, z) for u in (0, width) for z, d in CHIPS]
            if len(self.hollows) < round(width / 12) and all(clear(q[0], q[1], q[2]) for q, _ in self.hollows) and all(clear(*e) for e in edges):
                self.hollows.append((p, min(19, p[2] + pick.uniform(4.2, 5.2))))


def grit(shape, seed, *sizes):
    """Soft noise from -1 to 1, with grains of these sizes in dots."""
    rng, total = np.random.RandomState(seed), np.zeros(shape)
    for size in sizes:
        rows, cols = shape[0] // size + 2, shape[1] // size + 2
        dots = rng.uniform(-1, 1, (rows, cols))
        y, x = np.arange(shape[0]) / size, np.arange(shape[1]) / size
        j, i = y.astype(int), x.astype(int)
        v, u = ((t - t.astype(int)) for t in (y, x))
        v, u = (3 * v**2 - 2 * v**3)[:, None], (3 * u**2 - 2 * u**3)[None]
        at = lambda a, b: dots[np.ix_(j + a, i + b)]
        total += (at(0, 0) * (1 - u) + at(0, 1) * u) * (1 - v) + (at(1, 0) * (1 - u) + at(1, 1) * u) * v
    return total / len(sizes)


def upright(face, seed):
    """Tone and height of a face, row by row from its foot."""
    wide, rows = round(face.width * DOT), round(20 * TALL * DOT)
    u, z = np.meshgrid((np.arange(wide) + 0.5) / DOT, (np.arange(rows) + 0.5) / DOT / TALL)
    tone, bump = np.zeros_like(u), np.full_like(u, -0.8)
    copies = [(h + dz, m + du, w, shade, k) for k, (m, w, h, shade) in enumerate(face.pillars)
              for dz in (-20, 0, 20, 40) for du in (-face.width, 0, face.width)]
    # A pillar with a lower head stands in front.
    for h, m, w, shade, k in sorted(copies, reverse=True):
        s = (u - m) / w
        round_ = np.clip((np.abs(s) - 0.40) / 0.60, 0, 1)  # 0 on the front side, 1 at the edge
        front, back = h - 0.75 * (1 - round_), h + 0.95 * (1 - round_)  # the rim of the head
        body = (np.abs(s) < 1) & (z < front)
        head = (np.abs(s) < 1) & (z >= front) & (z < back)
        down = (front - z) * TALL
        side = np.where(s < -0.40, 0.06, np.where(s > 0.40, -0.13, 0.0))  # its three sides
        lit = (0.20 + 0.42 * np.exp(-np.maximum(down, 0) / 5.5) + side + shade) * (1 - 0.7 * np.clip((round_ - 0.82) / 0.18, 0, 1))
        rim = 0.22 * np.exp(-((down - 0.25) / 0.45) ** 2)
        tone = np.where(body, lit + rim, tone)
        bump = np.where(body, 0.45 - 0.55 * round_ - 0.035 * np.maximum(down, 0), bump)
        tone = np.where(head, 0.80 + shade - 0.10 * (z - front), tone)
        bump = np.where(head, 0.45 - 0.55 * round_ - 0.5 * (z - front) / 1.7, bump)
    rough = grit(tone.shape, seed, 5, 11, 23)
    # Fade the grain at the borders, where the next tile has its own.
    edge = np.clip(np.minimum.reduce([u, face.width - u, z * TALL, (20 - z) * TALL]) / 1.5, 0, 1)
    return np.clip(tone * (1 + 0.34 * rough * edge), 0, 1), np.clip(bump + 0.09 * rough * edge, -1, 1)


def crown():
    """Tone and height of the top: the heads of the pillars from above. It repeats too."""
    pick, wide = random.Random(31), 24 * DOT
    x, y = np.meshgrid(*[(np.arange(wide) + 0.5) / DOT] * 2)
    # Middle, size and height of each head.
    spots = []
    while len(spots) < 11:
        a, b, r = pick.uniform(0, 24), pick.uniform(0, 24), pick.uniform(2.2, 5.4)
        if all(math.hypot((a - p + 12) % 24 - 12, (b - q + 12) % 24 - 12) > (r + t) * 0.74 for p, q, t, _ in spots):
            spots.append((a, b, r, pick.uniform(0, 1)))
    far = np.stack([np.hypot((x - a + 12) % 24 - 12, (y - b + 12) % 24 - 12) / r for a, b, r, _ in spots])
    order = np.sort(far, axis=0)
    near = np.argmin(far, axis=0)
    level = np.array([h for *_, h in spots])[near]
    # Falls off towards the next head, and into the dark where none is near.
    dome = np.clip((order[1] - order[0]) / 0.42, 0, 1) * np.clip((1.16 - order[0]) / 0.36, 0, 1)
    dx, dy = ((v - np.array([p[i] for p in spots])[near] + 12) % 24 - 12 for i, v in enumerate((x, y)))
    slope = np.clip((dy - dx) / 9, -0.16, 0.16) * (1 - dome * 0.5)
    rough = grit(x.shape, 5, 5, 11, 23)
    edge = np.clip(np.minimum.reduce([x, y, 24 - x, 24 - y]) / 1.5, 0, 1)
    tone = (dome**0.8 * (0.22 + 0.74 * level) + slope * dome) * (1 + 0.34 * rough * edge)
    return np.clip(tone, 0, 1), np.clip(dome**0.6 * (0.5 + 0.4 * level) + 0.09 * rough * edge, -1, 1)


def picture(name, tone, bump, colors):
    """The tones as a picture in linear color, with the height in its last channel."""
    steps = np.linspace(0, 1, len(colors))
    linear = np.array([rgb(round(r) << 16 | round(g) << 8 | round(b)) for r, g, b in colors])
    data = np.stack([np.interp(tone, steps, linear[:, k]) for k in range(3)] + [np.ones_like(tone)], -1)
    out = []
    for part, values in (("tone", data), ("bump", np.repeat((bump[..., None] + 1) / 2, 4, -1))):
        image = bpy.data.images.new(f"{name}-{part}", tone.shape[1], tone.shape[0], float_buffer=True, is_data=True)
        image.pixels.foreach_set(values.astype(np.float32).ravel())
        out.append(image)
    return out


def rock(name, images, where):
    """A material that takes its paint from a picture. where(nodes) is the place on it."""
    def paint(n, c, r):
        at = n.new("CombineXYZ", dict(enumerate(where(n)))).outputs[0]
        tone, bump = (n.new("TexImage", {"Vector": at}, image=image, extension="EXTEND").outputs[0] for image in images)
        # Real gaps are darker inside.
        shade = n.math("MULTIPLY", n.ramp(n.cavity(3.5), 0.45, 1.0), 0.75)
        return n.mix(shade, tone, (0, 0, 0)), r, (bump, 1.1)
    material(name, 0x5A5654, 0.86, custom=paint, bevel=0)
    return name


class Block(Plan):
    def __init__(self, name, tone):
        super().__init__("rock", (1, 1))
        self.model, (self.tone, top) = name, TONES[tone]
        images = picture("crown", *crown(), [[v * top for v in color] for color in self.tone])
        over = lambda n: [n.math("DIVIDE", n.math("ADD", axes(n)[0], 12), 24), n.math("DIVIDE", n.math("SUBTRACT", 12, axes(n)[1]), 24)]
        self.crown = rock(f"{name}.crown.hide", images, over)

    def wall(self, key, start, way, inward, width=24, chips=(True, True)):
        """An upright face from start along way, with its hollows. chips tells which of
        its two ends have them."""
        face = Face(key + 40, width)
        images = picture(f"face-{key}", *upright(face, key + 1), self.tone)

        def where(n):
            # Blender's y runs against the map's.
            x, y, z = axes(n)
            along = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", n.math("ADD", x, 12), start[0]), way[0]),
                           n.math("MULTIPLY", n.math("SUBTRACT", n.math("SUBTRACT", 12, y), start[1]), way[1]))
            return [n.math("DIVIDE", along, width), n.math("DIVIDE", n.math("ADD", z, 2 * TALL), 20 * TALL)]
        ink = rock(f"{self.model}.face-{key}.hide", images, where)
        spot = lambda u, z, deep=0: (start[0] + way[0] * u + inward[0] * deep, start[1] + way[1] * u + inward[1] * deep, z)
        notch = lambda z, d: ((0, z), (d, z + 0.9), (0, z + RISE))
        near = [p for z, d in CHIPS for p in notch(z, d)] if chips[0] else []
        far = [(width - u, z) for h, d in CHIPS for u, z in notch(h, d)] if chips[1] else []
        rim = [(0, 0), (width, 0), *far, (width, TOP), (0, TOP), *near[::-1]]
        holes = []
        for (m, w, z, _), Z in face.hollows:
            a, b, deep = m - w * 0.92, m + w * 0.92, 3.2
            # The rock thins out to nothing at an end without chips.
            if (not chips[0] and a < deep + 0.4) or (not chips[1] and b > width - deep - 0.4):
                continue
            hole = [(a, z), (b, z), (b - 0.9, Z), (a + 0.9, Z)]
            holes.append(hole)
            back = [spot(a + 0.5, z + 0.9, deep), spot(b - 0.5, z + 0.9, deep)]
            front = [spot(*p) for p in hole]
            heart = spot(m, (z + Z) / 2, 0.6)
            for points in ([front[0], front[1], back[1], back[0]], [back[0], back[1], front[2], front[3]],
                           [front[0], back[0], front[3]], [front[1], back[1], front[2]]):
                # They look out of the hollow, away from the rock around it.
                self.face(points, tuple(2 * sum(p[k] for p in points) / len(points) - heart[k] for k in range(3)), ink)
        self.flat([rim, *holes], lambda p: spot(*p), spot(width / 2, 10, 6), ink)
        return ink

    def flat(self, loops, spot, inside, ink):
        """A flat face with holes."""
        points = [p for loop in loops for p in loop]
        up = TALL if ink != self.crown else 1
        for tri in tessellate_polygon([[Vector((u, z * up, 0)) for u, z in loop] for loop in loops]):
            self.face([spot(points[k]) for k in tri], inside, ink)

    def chip(self, corner, x, y, ink):
        """What the chips cut from an upright edge. x and y point into the block."""
        a, b = corner
        for z, d in CHIPS:
            deep = [(a + x * d, b, z + 0.9), (a, b + y * d, z + 0.9)]
            for end in (z, z + RISE):
                self.face([*deep, (a, b, end)], (a + x * 6, b + y * 6, z + 2), ink)

    def lid(self, outline, pits=()):
        """The top, with a few hollows between its heads."""
        holes = []
        for x, y, r in pits:
            ring = [(x + r * cos(a), y + r * sin(a)) for a in (0.4, 2.5, 4.6)]
            holes.append(ring)
            for p, q in zip(ring, ring[1:] + ring[:1]):
                out = ((p[0] + q[0]) - x, (p[1] + q[1]) - y, TOP - 4)
                self.face([(*p, TOP), (*q, TOP), (x, y, TOP - 1.7)], out, self.crown)
        self.flat([outline, *holes], lambda p: (*p, TOP), (12, 12, 0), self.crown)


# The darkest gaps between the heads of the top.
PITS = ((21.4, 14.2, 1.5), (2.3, 7.6, 1.4))


def block(name, tone):
    def build():
        k = Block(name, tone)
        sides = ((0, 0), (1, 0), (0, 1)), ((24, 0), (0, 1), (-1, 0)), ((24, 24), (-1, 0), (0, -1)), ((0, 24), (0, -1), (1, 0))
        for i, (start, way, inward) in enumerate(sides):
            ink = k.wall(i, start, way, inward)
            k.chip(start, way[0] + inward[0], way[1] + inward[1], ink)
        k.lid([(0, 0), (24, 0), (24, 24), (0, 24)], PITS)
        bake([k.object()], 512, occlusion=3, margin=4)
    return build


def half(name, tone, ledge=False):
    """Rock where x + y is under a tile's width. Its slanting face looks at the far corner."""
    def build():
        k, s = Block(name, tone), math.sqrt(0.5)
        k.chip((0, 0), 1, 1, k.wall(0, (0, 0), (1, 0), (0, 1), chips=(True, False)))
        k.wall(3, (0, 24), (0, -1), (1, 0), chips=(False, True))
        slant = k.wall(4, (24, 0), (-s, s), (-s, -s), 24 / s, chips=(False, False))
        k.lid([(0, 0), (24, 0), (0, 24)], PITS[1:])
        if ledge:
            k.face([(24, 0, LEDGE), (24, 24, LEDGE), (0, 24, LEDGE)], (14, 14, 0), k.crown)
            for p, q in (((24, 0), (24, 24)), ((24, 24), (0, 24))):
                k.face([(*p, 0), (*q, 0), (*q, LEDGE), (*p, LEDGE)], (14, 14, 1), slant)
        bake([k.object()], 512, occlusion=3, margin=4)
    return build


def entry(covers):
    return prop([f"48F{n}" for n in covers], "the sides that the sprites leave black")


MODELS = {
    "basalt-block-pale": (block("basalt-block-pale", "pale"), entry((87, 89))),
    "basalt-block": (block("basalt-block", "mid"), entry((92, 94, 95))),
    "basalt-block-dim": (block("basalt-block-dim", "dim"), entry((97, 99, 100))),
    "basalt-block-dark": (block("basalt-block-dark", "dark"), entry((104, 105))),
    "basalt-slant-pale": (half("basalt-slant-pale", "pale"), entry((88,))),
    "basalt-slant": (half("basalt-slant", "mid"), entry((93,))),
    "basalt-slant-dim": (half("basalt-slant-dim", "dim"), entry((98,))),
    "basalt-slant-dark": (half("basalt-slant-dark", "dark"), entry((103,))),
    "basalt-ledge-pale": (half("basalt-ledge-pale", "pale", ledge=True), entry((107, 108, 109, 110))),
    "basalt-ledge": (half("basalt-ledge", "mid", ledge=True), entry((111, 112, 113, 114))),
    "basalt-ledge-dim": (half("basalt-ledge-dim", "dim", ledge=True), entry((115, 116, 117, 118))),
}
