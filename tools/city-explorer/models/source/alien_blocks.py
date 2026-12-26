"""Cobbled rock of the alien buildings: the vaults and feet of the tunnel walls, the
blocks between them, and the rounded and flat corners.

Sprites F81 to F85, F90, F93 to F96, F98, F109, F111 and F112 of tilesets 39 to 47. The
sprites of 41 serve 42 too, and those of 44 to 47 are the same but for a few pixels, so
five colors serve all nine tilesets.

The maps hold thousands of these in long runs. So each piece has few faces, fills its
tile to the edge, and its cobbles repeat after one tile: they go on in the next tile and
in the storey above. A vault stands on a foot, and both are as thick where they meet.

Every piece stands on the storey's own zero and is a whole storey high."""

import numpy as np

from tabletop_parts import *

USES = ["tabletop_parts.py"]

UP = 19.999
# The foot and the vault as (distance from the wall's back, height).
FOOT = ((1.6, UP), (2.4, 16.8), (4, 14.2), (6, 12), (8, 10.1), (11, 7.7), (15, 5.4), (19, 3.8), (2 * E, 2.6))
VAULT = ((1.6, 0), (2.2, 5.6), (3.1, 9), (4.5, 11.9), (6.5, 14.2), (9, 16), (12.5, 17.5), (17, 18.3), (2 * E, 18.6))

# Colors from the gaps to the wet crowns of the cobbles: large ones, small ones and tops.
COLORS = {
    "red": ((0x140706, 0x2A1513, 0x542017, 0x7D4E3A, 0x9A7457, 0xCFBCA8),
            (0x1A0A0A, 0x33120C, 0x621E17, 0x7D4831, 0x97714D, 0xD4C6B8),
            (0x380E0B, 0x5E211C, 0x6E3D2C, 0x87543D, 0x9E7758, 0xD0C0B2)),
    "gold": ((0x120E10, 0x1C1719, 0x4B2734, 0x735037, 0x9D7E55, 0xD5C597),
             (0x140F12, 0x341C22, 0x512D2E, 0x764F33, 0x987550, 0xD6CAA8),
             (0x371E28, 0x502E2F, 0x674430, 0x7D5B3B, 0xA07F5D, 0xD5C598)),
    "dark": ((0x0A0504, 0x140C0C, 0x381510, 0x603728, 0x8F724A, 0xCDBEA5),
             (0x0C0505, 0x260F0E, 0x531515, 0x643B29, 0x8E6E47, 0xD2C6B3),
             (0x180A0A, 0x4F110F, 0x5A302C, 0x674934, 0x93744C, 0xCCBFAE)),
    "pink": ((0x120E10, 0x1C1719, 0x4F283C, 0x76436E, 0xA67BA6, 0xD8C8D6),
             (0x140F12, 0x341C25, 0x5F3350, 0x7B4178, 0xA0789C, 0xDCCCD8),
             (0x371F2B, 0x57364A, 0x713B68, 0x82507A, 0xA47CA0, 0xDACAD6)),
    "olive": ((0x0F0E0C, 0x1D1D17, 0x353823, 0x5A5E40, 0x807D59, 0xC3C09C),
              (0x11100F, 0x262615, 0x3C4425, 0x5C6241, 0x817754, 0xC8C8AE),
              (0x27281A, 0x3A422A, 0x515930, 0x676853, 0x8A7E5D, 0xC7C4A7)),
}
# The share of the surface, from the darkest up, whose middle has each of those colors.
SHARES = (0.075, 0.25, 0.45, 0.65, 0.835, 0.96)


# The sheen of the viewers adds a little blue to what the sprites show.
SHEEN = (-3, 5, 9)


def srgb(h):
    return [max(0, ((h >> s) & 255) - w) / 255 for s, w in zip((16, 8, 0), SHEEN)]


class Cobbles:
    """One square of cobbles that goes on seamlessly on all sides.

    size: what it covers, in true units. grid: cobbles across and up. long: how much
    longer than wide a cobble is, and tilt: which way it lies, in degrees."""

    def __init__(self, size, grid, long=1.0, tilt=0, seed=1, jitter=0.3):
        self.size = size
        (w, h), (nx, ny) = size, grid
        px, py = 256, 256
        x, y = np.meshgrid((np.arange(px) + 0.5) / px * w, (np.arange(py) + 0.5) / py * h)
        rand = np.random.default_rng(seed)
        a = math.radians(tilt)
        near = np.full((3, py, px), 1e9)
        lump, high = np.zeros((py, px)), np.zeros((py, px))
        for j in range(ny):
            for i in range(nx):
                u = (i + (j % 2) / 2 + rand.uniform(-jitter, jitter)) * w / nx
                v = (j + 0.5 + rand.uniform(-jitter, jitter)) * h / ny
                own = rand.uniform(-1, 1)
                # The nearest of the copies to each side.
                best, up = np.full((py, px), 1e9), np.zeros((py, px))
                for du in (-w, 0, w):
                    for dv in (-h, 0, h):
                        dx, dy = x - u - du, y - v - dv
                        p, q = dx * cos(a) + dy * sin(a), dy * cos(a) - dx * sin(a)
                        far = np.hypot(p / long, q)
                        up = np.where(far < best, dy, up)
                        best = np.minimum(best, far)
                lump, high = np.where(best < near[0], own, lump), np.where(best < near[0], up, high)
                near = np.sort(np.concatenate([near, best[None]]), axis=0)[:3]
        scale = math.sqrt(w * h / (nx * ny) / long)
        # A round stone, cut off where it would touch the next one.
        edge = np.clip((near[1] - near[0]) / scale / 0.6, 0, 1)
        stone = np.clip(1.25 - (near[0] / scale / 0.62) ** 2, 0, 1)
        self.height = np.sqrt(np.minimum(edge, stone))
        # Its crown catches the light a little above the middle, on every side alike.
        tone = self.height * (1 + 0.16 * lump + 0.55 * np.clip(high / scale, -0.6, 0.6))
        rank = np.empty(px * py)
        rank[np.argsort(tone, axis=None, kind="stable")] = (np.arange(px * py) + 0.5) / (px * py)
        self.tone = rank.reshape(py, px)

    def picture(self, name, colors):
        table = np.array([srgb(c) for c in colors])
        rgb = np.stack([np.interp(self.tone, SHARES, table[:, k]) for k in range(3)], -1)
        out = []
        for part, space, values in ((name, "sRGB", rgb), (f"{name}-height", "Non-Color", np.repeat(self.height[..., None], 3, -1))):
            image = bpy.data.images.new(part, 256, 256, alpha=False)
            image.colorspace_settings.name = space
            image.pixels.foreach_set(np.concatenate([values, np.ones((256, 256, 1))], -1).astype(np.float32).ravel())
            image.update()
            out.append(image)
        return out


SIDE, CURVE, TOP = (24, 32.66), (24, 42), (24, 24)
KINDS = {
    # Tall leaning cobbles of a plain face, rows of small ones, and the worn top.
    "large": (Cobbles(SIDE, (4, 6), 1.45, -50, 3), 0),
    "round": (Cobbles(SIDE, (4, 6), 1.1, 90, 5), 0),
    "small": (Cobbles(SIDE, (5, 10), 1.35, 0, 7), 1),
    "curve": (Cobbles(CURVE, (5, 13), 1.35, 0, 8), 1),
    "top": (Cobbles(TOP, (6, 7), 1.3, 0, 9), 2),
}


def cobbled(kind, colors):
    """The place on the picture comes from the attribute `cobble` of the corners."""
    def make(n, c, r):
        cobbles, row = KINDS[kind]
        color, height = cobbles.picture(kind, colors[row])
        at = n.new("Attribute", attribute_name="cobble").outputs["Vector"]
        paint = n.new("TexImage", {"Vector": at}, image=color, interpolation="Cubic").outputs[0]
        lift = n.new("TexImage", {"Vector": at}, image=height, interpolation="Cubic").outputs[0]
        fine = n.noise(1.6, 3)
        paint = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.4, 0.75), 0.35), paint, n.mix(1.0, paint, (0.55, 0.5, 0.5), "MULTIPLY"))
        # The crowns are wet and the gaps are dry.
        return paint, n.math("SUBTRACT", 0.92, n.math("MULTIPLY", lift, 0.3)), (lift, 0.9)
    return make


def _key(p):
    return tuple(round(c, 2) + 0.0 for c in p)


class Rock(Plan):
    """Faces that know how their cobbles lie. `spot` tells for a point where it is on
    the picture, in tiles, and it may depend on the face."""

    def __init__(self, model, color):
        super().__init__("rock")
        self.model, self.color, self.spots = model, color, []

    def ink(self, kind):
        name = f"{self.model}.{kind}.hide"
        if name not in PAINT:
            material(name, 0x7D4E3A, 0.6, bevel=0, custom=cobbled(kind, COLORS[self.color]))
        return name

    def lay(self, points, inside, kind, spot):
        self.face(points, inside, self.ink(kind))
        self.spots.append(({_key(p) for p in points}, spot))

    def wall(self, points, kind):
        """An upright flat face. Its cobbles lean down to the corner nearest the
        player on the two sides that the sprites show, and on around the block."""
        (x, y, _), (X, Y, _) = points[0], max(points, key=lambda p: math.dist(p[:2], points[0][:2]))
        along = 0 if abs(X - x) > abs(Y - y) else 1
        self.lay(points, (0, 0, 10), kind, lambda p: (p[along] / 24 + 0.5, p[2] / 20))

    def lid(self, points, z=UP):
        """The top at this height, and the underside at 0."""
        for h, way in ((z, -1), (0, 1)):
            self.lay([(x, y, h) for x, y in points], (points[0][0], points[0][1], h + way), "top", lambda p: (p[0] / 24 + 0.5, p[1] / 24 + 0.5))

    def done(self, size=512):
        ob = self.mesh.object()
        data = ob.data
        cobble = data.attributes.new("cobble", "FLOAT_VECTOR", "CORNER")
        for face in data.polygons:
            points = [(x, -y, z / TALL) for x, y, z in (data.vertices[i].co for i in face.vertices)]
            spot = next(spot for corners, spot in self.spots if corners.issuperset(map(_key, points)))
            for corner, p in zip(face.loop_indices, points):
                cobble.data[corner].vector = (*spot(p), 0)
        data.set_sharp_from_angle(angle=math.radians(38))
        bake([ob], size, occlusion=2.0, margin=6)
        data.attributes.remove(data.attributes["cobble"])


def run(profile, vault):
    """A wall along x with its back at +y. The profile is the side of the tunnel."""
    def draw(k):
        edge = [(E - min(d, 2 * E), z) for d, z in profile]
        steps = [0]
        for (y, z), (Y, Z) in zip(edge, edge[1:]):
            steps.append(steps[-1] + math.hypot(Y - y, (Z - z) * TALL))
        for i, ((y, z), (Y, Z)) in enumerate(zip(edge, edge[1:])):
            band = {(round(y, 3), round(z, 3)): steps[i], (round(Y, 3), round(Z, 3)): steps[i + 1]}

            def spot(p, band=band):
                key = min(band, key=lambda q: math.dist(q, p[1:]))
                share = band[key] / steps[-1]
                return p[0] / 24 + 0.5, share if vault else 1 - share
            # Inside the rock: behind the foot, above the vault.
            inside = (0, E, 0) if not vault else (0, E, 20)
            k.lay([(-E, y, z), (E, y, z), (E, Y, Z), (-E, Y, Z)], inside, "curve", spot)
        k.wall([(-E, E, 0), (E, E, 0), (E, E, UP), (-E, E, UP)], "small")
        tip = edge[-1][1]
        if vault:
            rim, shape = (tip, UP), [(E, 0), *edge, (-E, UP), (E, UP)]
            lids = ((UP, -E, 1), (0, edge[0][0], -1))
        else:
            rim, shape = (0, tip), [(E, UP), *edge, (-E, 0), (E, 0)]
            lids = ((UP, edge[0][0], 1), (0, -E, -1))
        k.lay([(-E, -E, rim[0]), (E, -E, rim[0]), (E, -E, rim[1]), (-E, -E, rim[1])], (0, 0, 10), "small", lambda p: (p[0] / 24 + 0.5, p[2] / 20))
        for x in (-E, E):
            k.lay([(x, y, z) for y, z in shape], (0, *shape[0]), "small", lambda p: (p[1] / 24 + 0.5, p[2] / 20))
        for z, near, way in lids:
            k.lay([(-E, near, z), (E, near, z), (E, E, z), (-E, E, z)], (0, E, z - way), "top", lambda p: (p[0] / 24 + 0.5, p[1] / 24 + 0.5))
    return draw


BOX = [(-E, -E), (E, -E), (E, E), (-E, E)]


def block(front):
    """A full block. The side at +y may be the face of a tunnel, with small cobbles."""
    def draw(k):
        for i, (a, b) in enumerate(zip(BOX, BOX[1:] + BOX[:1])):
            k.wall([(*a, 0), (*b, 0), (*b, UP), (*a, UP)], front if i == 2 else "large")
        k.lid(BOX)
    return draw


def rounded(k):
    """A quarter of a round pillar that fills the corner at +x and +y."""
    n = 9
    arc = [(E - 2 * E * cos(i * pi / 2 / n), E - 2 * E * sin(i * pi / 2 / n)) for i in range(n + 1)]
    turn = {(round(x, 3), round(y, 3)): i / n * 1.5 for i, (x, y) in enumerate(arc)}

    def spot(p):
        return turn[min(turn, key=lambda q: math.dist(q, p[:2]))], p[2] / 20
    for a, b in zip(arc, arc[1:]):
        k.lay([(*a, 0), (*b, 0), (*b, UP), (*a, UP)], (E, E, 10), "round", spot)
    k.wall([(-E, E, 0), (E, E, 0), (E, E, UP), (-E, E, UP)], "large")
    k.wall([(E, -E, 0), (E, E, 0), (E, E, UP), (E, -E, UP)], "large")
    k.lid([*arc, (E, E)])


def slanted(k):
    """Half a block, cut straight across from corner to corner. It fills -x and -y."""
    half = [(-E, -E), (E, -E), (-E, E)]
    k.lay([(E, -E, 0), (-E, E, 0), (-E, E, UP), (E, -E, UP)], (-E, -E, 10), "round", lambda p: ((p[0] - p[1]) / 32 + 0.75, p[2] / 20))
    k.wall([(-E, -E, 0), (E, -E, 0), (E, -E, UP), (-E, -E, UP)], "large")
    k.wall([(-E, -E, 0), (-E, E, 0), (-E, E, UP), (-E, -E, UP)], "large")
    k.lid(half)


PIECES = {
    "vault": (run(VAULT, True), "far side"),
    "foot": (run(FOOT, False), "far side"),
    "block": (block("large"), "far sides"),
    "face": (block("small"), "far sides"),
    "rounded": (rounded, "far sides"),
    "slanted": (slanted, "far sides"),
}
VAULTS, FEET = (82, 83, 93, 94), (84, 85, 95, 96)
# Which sprites each file stands for. The same numbers mean the same shape in every set.
COVERS = {
    "red": {"vault": {39: VAULTS}, "foot": {39: FEET}, "block": {39: (81,)}, "face": {39: (90, 98)}, "rounded": {39: (111, 112)}, "slanted": {39: (109,)}},
    "gold": {"vault": {40: VAULTS}, "foot": {40: FEET}, "block": {40: (81,)}, "face": {40: (90,)}, "rounded": {40: (111, 112)}},
    "dark": {"vault": {41: VAULTS}, "foot": {41: FEET}, "block": {42: (81,)}, "rounded": {41: (111, 112)}, "slanted": {41: (109,)}},
    "pink": {"vault": {43: VAULTS}, "foot": {43: FEET}, "block": {43: (81,)}, "face": {43: (90, 98)}, "rounded": {43: (111, 112)}},
    "olive": {"vault": {44: VAULTS, 45: VAULTS}, "foot": {44: FEET, 45: FEET}, "block": {44: (81,), 46: (81,)}, "face": {44: (90, 98), 46: (98,), 47: (90,)},
              "rounded": {44: (111, 112), 45: (111, 112)}, "slanted": {46: (109,)}},
}


def rock(color, piece):
    name = f"alien-rock-{piece}-{color}"
    draw, *inferred = PIECES[piece]

    def build():
        k = Rock(name, color)
        with k.part():
            draw(k)
        k.done()
    tags = " ".join(f"{s}F{n}" for s, numbers in COVERS[color][piece].items() for n in numbers)
    return name, entry(build, tags, *inferred)


MODELS = dict(rock(color, piece) for color, pieces in COVERS.items() for piece in pieces)
