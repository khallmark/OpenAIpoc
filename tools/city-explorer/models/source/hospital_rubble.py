"""What is left when hospital furniture is destroyed: five heaps of charred stone
and orange slabs. The beds, tables, desks and most other hospital props fall to
one of these. The backs carry on plainly."""

from functools import partial

from wreck_parts import *

USES = ["wreck_parts.py"]
#          charred stone         gray stone            pale stone            soot               orange slab           burnt slab
NAMES = ("charred.plate", "gray.plate", "pale.claw", "soot.dark", "slab.trim", "burnt.trim")
LOOK = ((0x464A48, 0x393D3B), (0x686866, 0x545656), (0x857C78, 0x6F6763), (0x2E2722, 0x25201C), (0xAC6E4C, 0x945B3F), (0x674F3A, 0x54402F))


def slope(m, outline, mat, height, seed, rough=0.0):
    """A piece seen in the outline that lies back on the heap, height at its top."""
    high, low = min(v for _, v in outline), max(v for _, v in outline)
    cu, cv = (sum(p[k] for p in outline) / len(outline) for k in (0, 1))
    points = []
    for u, v in outline:
        rise = (low - v) / (low - high)
        s = 2 * (v - FLOOR + 2 * height * rise ** 0.8)
        points += [spot(u, v, s), spot(u, FLOOR + s / 2, s), spot(lerp(u, cu, 0.5), lerp(v, cv, 0.5), s + 1.5)]
        if rise > 0.5:
            points.append(spot(lerp(u, cu, 0.2), FLOOR + (s - 4) / 2, s - 4))
    hull(m, points, mat, rough, seed)


def lump(m, x, y, r, h, mat, seed, rough=0.0):
    """A low piece on the floor, for the ground and the back of a heap."""
    points = []
    for i in range(7):
        a, k = (i + 0.6 * rand(seed, i)) * TAU / 7, 0.8 + 0.3 * rand(seed, i + 10)
        c = lambda q, g: min(EDGE, max(-EDGE, q + r * k * g))
        points += [(c(x, cos(a)), c(y, sin(a)), 0), (c(x, 0.6 * cos(a + 0.3)), c(y, 0.6 * sin(a + 0.3)), h * (0.65 + 0.35 * rand(seed, i + 20)))]
    hull(m, points, mat, rough, seed)


def chips(m, mats, seed):
    """Small sharp fragments around the foot of a heap."""
    for i in range(8):
        a, r, w = (i + 0.7 * rand(seed, i)) * TAU / 8, 8.4 + 2.4 * rand(seed, i + 9), 0.8 + 0.7 * rand(seed, i + 18)
        corners = [(a + k * TAU / 3, 1 if k < 3 else 0.5) for k in range(6)]
        points = [(r * cos(a) + w * g * cos(b), r * sin(a) + w * g * sin(b), 0 if g == 1 else w * (0.7 + 0.6 * rand(seed, i * 6 + k)))
                  for k, (b, g) in enumerate(corners)]
        hull(m, [(min(EDGE, max(-EDGE, x)), min(EDGE, max(-EDGE, y)), z) for x, y, z in points], mats[i % len(mats)], seed=seed + i)


def bed(m, height, mat, *back):
    """The low mound a heap stands in, with pieces that rolled off its back."""
    lump(m, -0.5, 0.5, 9.4, height, mat, height, rough=1.2)
    for i, (x, y, r, h, piece) in enumerate(back):
        lump(m, x, y, r, h, piece, i + 1.3 * height)


def slabs(m, charred, gray, pale, soot, slab, burnt):
    """A tall block at the right, with slabs tipped against the heap at the left."""
    bed(m, 4.6, charred, (-7.4, 6.6, 3.4, 4.4, gray), (-2, 9.4, 2.4, 2.6, slab), (-9.6, 1, 2, 2, pale))
    chunk(m, [(22, 34), (25, 33), (30, 32.5), (32, 35), (32, 46), (22, 46)], soot, 6, seed=1, rough=0.8)
    chunk(m, [(32.4, 31), (34, 28), (39.4, 28), (42, 31.5), (44, 37), (44.6, 48.6), (39, 50), (33, 49)], gray, 7, seed=2, rough=1)
    chunk(m, [(11, 38.4), (13, 35.2), (16, 37), (17, 47), (11, 48)], soot, 5, seed=3, rough=0.6)
    chunk(m, [(16, 37), (20.4, 33.4), (24, 33.4), (22, 42), (18, 46)], slab, 3.5, seed=4)
    slope(m, [(20.4, 40), (24, 37), (26.4, 40), (26, 48), (20, 48)], burnt, 3.4, 5)
    slope(m, [(16, 49.4), (19, 45), (23.4, 45), (28, 52), (27, 55), (20, 55.6), (16, 52)], slab, 4, 6)
    slope(m, [(7, 49.2), (11, 47.6), (16.6, 47.8), (16.6, 50.6), (8, 51)], slab, 1.2, 7)
    slope(m, [(26, 45.4), (29, 42), (32, 44), (33.6, 51), (30.4, 55), (28, 51)], pale, 4.4, 8)
    rock(m, [3, 43, 11, 48.4], charred, 9)
    rock(m, [32.4, 47, 40, 54], charred, 10)
    rock(m, [21, 52, 26, 58.6], pale, 11)
    rock(m, [13, 52.6, 15.6, 55], slab, 12)


def spike(m, charred, gray, pale, soot, slab, burnt):
    """One spike of wall over a slope of orange slabs, dark at the right."""
    bed(m, 5, charred, (-6.4, 8, 3.2, 4.2, soot), (-9.4, 3, 2.6, 3, gray), (-1, 10, 1.9, 1.8, slab))
    chunk(m, [(21.6, 30), (23, 23.4), (26, 23), (29, 25.4), (31, 29), (32, 38), (32, 46), (19.6, 46), (19.6, 35)], gray, 7, seed=21, rough=0.7)
    chunk(m, [(25, 31), (28.4, 27.4), (31, 30), (32.4, 43), (24, 46), (22, 42)], burnt, 4, s=-3, seed=22)
    slope(m, [(31, 37.4), (36, 37), (38, 42), (42, 46), (40, 51), (33, 54), (28, 55.6), (29, 48)], soot, 7, 23, rough=1)
    slope(m, [(6, 36.4), (10, 37.6), (20, 40), (20, 46), (16, 50), (8, 47)], gray, 4.4, 24)
    slope(m, [(9.6, 45), (17, 44.6), (18.4, 52), (14, 54), (10, 50)], charred, 2.8, 25, rough=0.6)
    slope(m, [(16.6, 45.4), (20, 43.4), (31, 42), (30.4, 48), (26.4, 56.4), (22, 57.6), (18.6, 53)], slab, 5.2, 26)
    rock(m, [2, 45, 8, 49.6], charred, 27)
    rock(m, [37.6, 42, 42, 47.4], pale, 28)
    rock(m, [38.6, 49.4, 42, 52], slab, 29)


def mound(m, charred, gray, pale, soot, slab, burnt):
    """A broad mound with a rounded top, slabs sliding off its right side."""
    bed(m, 5.6, charred, (-8.4, 5, 3.2, 4, gray), (-4, 9.4, 2.6, 3, soot), (-10, 0, 1.8, 1.6, slab))
    chunk(m, [(20, 25), (22, 23), (27, 24.4), (32, 28), (33, 36), (31, 43), (20, 43)], charred, 7, seed=41, rough=1)
    chunk(m, [(16, 28.4), (20, 29), (25, 31), (25, 44), (16, 43)], gray, 5, seed=42, rough=0.8)
    slope(m, [(15, 41), (19, 39.4), (26.4, 39.4), (28, 46), (15, 47)], soot, 3, 43, rough=0.5)
    slope(m, [(8, 46.6), (12, 42), (16.6, 42), (22, 45), (26.6, 46), (27, 51), (24, 54), (18, 56.4), (13, 53.6), (8, 51)], gray, 5, 44, rough=1.3)
    slope(m, [(30.4, 37.4), (34, 36.4), (37, 38), (37, 44), (31, 45)], burnt, 3.4, 45)
    slope(m, [(27, 42), (30, 39), (35, 40), (36, 42), (32, 48.6), (27, 48)], slab, 3.8, 46)
    chunk(m, [(36, 48), (39, 46), (42, 47), (42, 50), (36, 54)], soot, 4, seed=47)
    slope(m, [(32.4, 47), (37, 43), (41, 44.6), (40, 47), (35, 54), (31.6, 55), (31, 51)], slab, 4.4, 48)
    rock(m, [24, 50.6, 29, 56.4], pale, 49)
    rock(m, [2, 44.6, 7, 49.4], charred, 50)
    rock(m, [24.4, 56.2, 27.4, 59], pale, 51)
    rock(m, [42.6, 46.8, 46, 49.8], soot, 52)


def pillar(m, charred, gray, pale, soot, slab, burnt):
    """The stump of a pillar behind a pale heap, a slab at the right."""
    bed(m, 4.4, charred, (-7.6, 7, 3, 3.8, gray), (-2.6, 9.6, 2.2, 2.6, burnt), (-10, 1.6, 2, 2, pale))
    chunk(m, [(20, 25), (22, 22), (26.4, 22.2), (28, 25), (29, 40), (29, 48), (19, 48), (19.4, 31)], gray, 6, seed=61, rough=0.7)
    chunk(m, [(25.4, 23.4), (28, 25.4), (29.2, 41), (25.4, 43)], soot, 4, s=-3, seed=62, lifted=True)
    chunk(m, [(11.4, 38), (13, 34), (16, 38), (18, 48), (12, 50)], soot, 5, seed=63, rough=0.6)
    slope(m, [(5, 46), (9, 43), (13, 43), (13.6, 50), (6, 51.4)], gray, 3, 64, rough=0.5)
    chunk(m, [(31, 36), (33, 32.4), (37, 34), (38, 48), (31, 48)], charred, 6, seed=65, rough=0.7)
    chunk(m, [(35.6, 35), (39.4, 33), (42.4, 38), (43, 46), (36.6, 46)], burnt, 4, seed=66)
    slope(m, [(35.6, 41), (39, 36), (42.4, 40), (43.8, 46), (43.4, 50), (40, 50)], slab, 4.4, 67)
    slope(m, [(20, 50), (24, 45), (31, 42), (36, 47), (38, 50), (35, 53), (29, 56), (24, 58.6), (21.4, 57), (20, 54)], pale, 5.2, 68, rough=1.3)
    rock(m, [30.4, 47.4, 38.4, 54], charred, 69)
    rock(m, [2, 43, 6, 48], burnt, 70)
    rock(m, [12.8, 51.4, 15.8, 55], charred, 71)


def scatter(m, charred, gray, pale, soot, slab, burnt):
    """Two lumps and a few loose pieces, with the floor showing between them."""
    lump(m, -7.6, 8.6, 2.6, 2.6, gray, 89)
    lump(m, -9.6, 4.6, 1.8, 1.6, charred, 90)
    chunk(m, [(18, 33), (22, 27.4), (26, 26), (28.6, 28), (29.4, 40), (27, 42.4), (17, 42)], charred, 6, seed=81, rough=0.8)
    chunk(m, [(16, 39.4), (18.6, 34), (27, 33), (28.4, 41), (18, 42.4)], gray, 3.5, s=-10, seed=82)
    chunk(m, [(31, 35), (33, 34), (37, 34.4), (37.6, 46), (34, 49), (31, 46)], gray, 4.5, seed=83, rough=0.6)
    slope(m, [(25, 43), (29.4, 42), (29.4, 48), (26, 51.4), (24.4, 48)], charred, 3, 84)
    rock(m, [21.6, 47.6, 26, 53.6], charred, 85)
    rock(m, [9, 40, 15, 46], slab, 86)
    rock(m, [13, 47.4, 16.4, 50.6], pale, 87)


class Pieces:
    """Takes the same calls as a Mesh and keeps each solid on its own."""
    def __init__(self):
        self.list = []

    def v(self, co):
        if not self.list or self.list[-1][1]:
            self.list.append(([], [], []))
        self.list[-1][0].append(Vector(co))
        return len(self.list[-1][0]) - 1

    def f(self, ids, mat, smooth=False):
        self.list[-1][1].append(ids)
        self.list[-1][2].append(mat)


def brick(m, at, up, size, mat, seed):
    """A broken stone: a box with its corners knocked in, lying along the heap."""
    q = lambda i: rand(seed, i)
    turn = up.to_track_quat("Z", "Y").to_matrix() @ Euler(((q(1) - 0.5) * 0.9, (q(2) - 0.5) * 0.9, q(3) * TAU)).to_matrix()
    half = (size * (0.9 + 0.5 * q(4)), size * (0.65 + 0.3 * q(5)), size * (0.5 + 0.3 * q(6)))
    bm = bmesh.new()
    for i in range(8):
        corner = Vector([(1 if i >> k & 1 else -1) * half[k] * (0.62 + 0.38 * q(7 + 3 * i + k)) for k in range(3)])
        c = at + turn @ corner
        bm.verts.new((min(EDGE, max(-EDGE, c.x)), min(EDGE, max(-EDGE, c.y)), max(0, c.z)))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    solid(m, bm, mat)


def crumble(m, pieces, mats, apart=3.1):
    """Break the bodies of a heap into stones around a darker core. The
    stones follow each body's surface, so the outline and its colors stay."""
    charred, gray, pale, soot, slab, burnt = mats
    # A few stones of each body come from its neighbors.
    mixed = {charred: (gray, soot), gray: (charred, pale), pale: (gray, gray), soot: (charred, burnt), slab: (slab, burnt), burnt: (slab, soot)}
    core = {slab: burnt, burnt: soot, soot: soot, charred: soot, gray: charred, pale: charred}
    bodies = []
    for verts, faces, own in pieces:
        mid = sum(verts, Vector()) / len(verts)
        planes = []
        for ids in faces:
            a, b, c = (verts[i] for i in ids[:3])
            planes.append((a, (b - a).cross(c - a).normalized()))
        bodies.append((verts, faces, own[0], mid, planes, max((v - mid).length for v in verts)))
    kept = []
    for n, (verts, faces, mat, mid, planes, reach) in enumerate(bodies):
        large = reach > 2
        shrink = 0.8 if large else 1
        ids = [m.v((lerp(mid.x, v.x, shrink), lerp(mid.y, v.y, shrink), v.z * (0.88 if large else 1))) for v in verts]
        for f in faces:
            m.f([ids[i] for i in f], core[mat] if large else mat)
        if not large:
            continue
        # Darts over the surface, thrown by area.
        corners = [(verts[f[0]], verts[f[i]], verts[f[i + 1]], planes[k][1]) for k, f in enumerate(faces) for i in range(1, len(f) - 1)]
        areas = [(b - a).cross(c - a).length / 2 for a, b, c, _ in corners]
        total = sum(areas)
        for i in range(int(total * 1.5)):
            left, pick = rand(n + 1, 4 * i) * total, 0
            while pick < len(areas) - 1 and left > areas[pick]:
                left -= areas[pick]
                pick += 1
            a, b, c, up = corners[pick]
            s, k = math.sqrt(rand(n + 1, 4 * i + 1)), rand(n + 1, 4 * i + 2)
            at = a * (1 - s) + b * (s * (1 - k)) + c * (s * k)
            if up.z < -0.4 or at.z < 0.5 or any((at - q).length < apart for q in kept):
                continue
            if any(o != n and all((at - p).dot(w) < -0.9 for p, w in body[4]) for o, body in enumerate(bodies)):
                continue
            kept.append(at)
            roll, seed = rand(n + 1, 4 * i + 3), len(kept) + 0.37 * n
            brick(m, at - up * 0.55, up, apart * (0.42 + 0.24 * rand(seed, 40)), mat if roll < 0.7 else mixed[mat][roll > 0.88], seed)


def build(name, shape):
    parts = [stone(f"{name}.{n}", base, patch, 0.6) for n, (base, patch) in zip(NAMES, LOOK)]
    m, heap = Mesh(name), Pieces()
    shape(heap, *parts)
    crumble(m, heap.list, parts)
    chips(m, parts[:3] if shape is scatter else parts[:5], len(name))
    bake([m.object()], 512, occlusion=5)


MODELS = {name: (partial(build, name, shape), prop(sprite)) for name, shape, sprite in (
    ("hospital-rubble-slabs", slabs, "03F5"),
    ("hospital-rubble-spike", spike, "03F6"),
    ("hospital-rubble-mound", mound, "03F7"),
    ("hospital-rubble-pillar", pillar, "03F8"),
    ("hospital-rubble-scatter", scatter, "03F9"),
)}
