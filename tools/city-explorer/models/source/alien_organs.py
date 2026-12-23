"""The alien organs built into rooms: the lit columns and drums of the
maintenance hall, the gate towers with their beams, and the machinery set into
the control chamber's stone walls."""

from alien_growth_parts import *

SWAP = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # x and y of the map trade places


class Organ(Growth):
    """flip builds the mirror image across the tile's diagonal."""

    def __init__(self, name, size=(1, 1, 1), flip=False):
        super().__init__(name, size)
        self.flip = self.mirror = flip

    def v(self, p, weight=None, mask=None):
        return super().v(SWAP @ Vector(p) if self.flip else p, weight, mask)

    def cap(self, row, mat, flip=False, smooth=False):
        old = [self.verts[i].copy() for i in row]
        ids = [Mesh.v(self, q, self.weights[i], self.masks[i]) for q, i in zip([self.xf.inverted() @ q for q in old], row)]
        self.f(ids[::-1] if flip else ids, mat, smooth)

    def box_(self, lo, hi, mat, bevel=0.3):
        a, b = self.at(lo), self.at(hi)
        self.box((a.x, b.y, a.z), (b.x, a.y, b.z), mat, bevel)


def olive(R, **kw):
    return hide(f"{R}.body.hide", 0x7E8258, 0.42, dark=0x50543A, light=0xB2B48C, size=0.35, **{"grain": 1.5, "depth": 0.14, **kw})


def slits(R, flip=False, cap=False):
    """Half-sunk columns with tall lit slits. One stands on another."""
    m = Organ(R, flip=flip)
    body = olive(R)
    if cap:
        m.growth([(0, 11.3), (3, 11.2), (6, 10.3), (8.6, 8.6), (10.6, 6.3), (11.9, 3.6), (12.5, 0.05)], 30, body, at=(16, 8), ends=(False, False))
        return finish(m)
    cut = hide(f"{R}.cut.gill", 0x7A2C54, 0.38, depth=0.06)
    frame = hide(f"{R}.frame.hide", 0xA4A67A, 0.36, depth=0.04)
    glow = lamp(f"{R}.slit.glow", 0xF2E69C, 0.6)
    m.growth([(0, 11.3), (10, 11.1), (19.99, 11.3)], 24, lambda b, j: cut if j < 0 else body, at=(16, 8), ends=(False, True), lobes=lambda a, i: min(1, 7.4 / 11.3 / max(0.01, cos(a))))
    # One pair of slits is in the side that the tile's edge flattens.
    for x, y, c, s in ((23.4, 12, 1, 0), (14.3, 19.1, cos(1.73), sin(1.73))):
        for low, high in ((1.9, 8.2), (11.6, 18.2)):
            for mat, r, w, e in ((frame, -1.6, 2.3, 0.6), (glow, -0.8, 1.6, 0.0)):
                m.limb([(x + c * r, y + s * r, z, k) for z, k in ((low - e, w * 0.45), (low + 0.8 - e, w), (high - 0.8 + e, w), (high + e, w * 0.45))], 6, mat)
    finish(m)


def hive(R):
    """A pointed hive with one doorway."""
    m = Organ(R)
    body = olive(R, folds=(0.7, 0.3))
    arch = hide(f"{R}.arch.hide", 0x9A6A44, 0.4, dark=0x5E3420, light=0xCFA070, depth=0.08)
    inner = lamp(f"{R}.door.glow", 0x5A1E08, 0.6)
    step = hide(f"{R}.step.claw", 0xD8A868, 0.4, depth=0.05)
    wall = [(1.6, 13.4), (3, 13.6), (6, 13.0), (9, 11.7), (12, 9.7), (15, 7), (17.4, 4.2), (19, 1.8), (19.7, 0.05)]
    m.growth(wall, 36, body, lobes=lambda a, i: 1 + 0.012 * sin(6 * a + i * 2), ends=(False, False))
    k = math.sqrt(0.5)

    def ring(w, h, out):
        line = [(-1, 0), (-0.92, 0.35), (-0.68, 0.68), (-0.36, 0.9), (0, 1), (0.36, 0.9), (0.68, 0.68), (0.92, 0.35), (1, 0)]
        reach = [radius_at(wall, 2 + t * h) + out for _, t in line]
        return [(12 + k * (r - u * w), 12 + k * (r + u * w), 2 + t * h) for (u, t), r in zip(line, reach)]
    rows = [[m.v(m.at(p)) for p in r] for r in (ring(3.7, 8.4, -0.9), ring(3.2, 7.8, 1.0), ring(2.3, 6.7, 0.9), ring(2.2, 6.5, 0.3))]
    m.grid(rows[:3], arch)
    m.grid(rows[2:], arch)
    m.f(rows[3], inner, False)
    floor = [ring(2.2, 6.5, 0.3), ring(2.3, 6.7, 0.9)]
    m.f([m.v(m.at((x, y, 2.05))) for x, y, _ in (floor[0][0], floor[1][0], floor[1][-1], floor[0][-1])], step, False)
    finish(m)


def drum(R):
    """A drum two tiles wide: a green belly below, and posts round a dark core."""
    m = Organ(R, (2, 2, 1))
    body = olive(R)
    dark = hide(f"{R}.core.dark", 0x15120E, 0.6, depth=0.05)
    post = hide(f"{R}.post.hide", 0x7E5030, 0.4, dark=0x42240F, light=0xB88858, depth=0.08)
    steel = hide(f"{R}.pipe.trim", 0x5A5C5C, 0.35, depth=0.03)
    cut = hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.5, depth=0.1)
    gold, red = lamp(f"{R}.gold.glow", 0xF0C040, 1.2), lamp(f"{R}.red.glow", 0xEB4D18, 1.2)
    at = (24, 24)
    m.growth([(0, 22.6), (2, 23.7), (5, 23.95), (8, 23.6), (10.6, 22.4), (12.2, 20.4), (12.8, 17)], 40, body, at=at, ends=(False, False))
    m.growth([(12.4, 16.6), (19.98, 16.6)], 24, dark, at=at, ends=(False, False))
    m.growth([(18.4, 16.6), (18.6, 21), (19.1, 22.3), (19.98, 22.3)], 40, lambda b, j: cut if j < 0 else post, at=at, ends=(False, True))
    rnd = random.Random(47)
    for i in range(26):
        a = (i + (rnd.random() - 0.5) * 0.3) * TAU / 26
        r, w = 21.2 if i % 2 else 19.6, lerp(0.8, 1.35, rnd.random())
        p = lambda z: (24 + r * cos(a), 24 + r * sin(a), z, w)
        m.limb([p(11.4), p(19.0)], 7, steel if i % 5 == 2 else post, ends=(False, False))
        if i % 4 == 1:
            m.orb((24 + 18.6 * cos(a + 0.11), 24 + 18.6 * sin(a + 0.11), 14.4 + (i % 3) * 1.2), 1.05, gold if i % 8 == 1 else red, 8, 6)
    finish(m, 1024)


def eighths(m):
    """Turn what is drawn to each eighth of a tower round the middle of four tiles."""
    for i in range(8):
        m.xf = Matrix.Rotation(i * TAU / 8, 4, "Z")
        yield i
    m.xf = Matrix()


def wedge(m, axis, rows, start, turn, sides, mat, wall, cut):
    """Part of an upright growth round an axis, closed by two flat walls and
    two ends. start and turn are in degrees."""
    ring = [math.radians(start + turn * j / sides) for j in range(sides + 1)]
    ids = [[m.v((axis[0] + r * cos(a), axis[1] + r * sin(a), (z - 2) * TALL)) for a in ring] for z, r in rows]
    m.grid(ids, mat)
    core = [(axis[0], axis[1], (z - 2) * TALL) for z, _ in rows]
    for k in (0, -1):
        edge = [m.verts[row[k]].copy() for row in ids]
        face = [Vector(core[0]), *edge, Vector(core[-1])]
        m.f([m.v(p) for p in (face if k == 0 else face[::-1])], wall, False)
    for k, mat_ in ((0, wall), (-1, cut)):
        fan = [m.verts[i].copy() for i in ids[k]]
        for a, b in zip(fan, fan[1:]):
            m.f([m.v(p) for p in ((core[k], a, b) if k else (core[k], b, a))], mat_, False)


BULB = [(0, 18.4), (2, 19.6), (6, 20.6), (11, 20.8), (16, 20.2), (19.98, 19)]


def gate_bulb(R, back=False):
    """The upper half of a gate tower: a bulb with tubes and bright fangs. The
    maps use its back quarter on the lower floor too, so that is a model of
    its own."""
    m = Organ(R, (1, 1, 1) if back else (2, 2, 1))
    axis = (12, -12) if back else (0, 0)
    body = olive(R)
    dark = hide(f"{R}.inner.dark", 0x1E1612, 0.6, depth=0.03)
    cut = hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.5, depth=0.1)
    tube = hide(f"{R}.tube.vein", 0x3CB0A0, 0.22, dark=0x1C6C62, light=0x9CE8DA, size=0.4, depth=0.05)
    fang = hide(f"{R}.fang.hide", 0x14A83E, 0.24, dark=0x0C6A28, light=0x60E070, depth=0.04)
    glint = lamp(f"{R}.glint.glow", 0xE6E070, 1.6)
    wedge(m, axis, BULB, 90 if back else 180, 90 if back else 270, 8 if back else 22, body, dark, cut)
    h = lambda z: (z - 2) * TALL
    middle = Matrix.Translation((*axis, 0))
    for i in range(16):
        a = i * 22.5
        if (90 <= a <= 180) != back and a not in (90, 180):
            continue
        m.xf = middle @ Matrix.Rotation(math.radians(a), 4, "Z")
        if i % 2 == 0:
            m.tube([(r, 0, h(z)) for r, z in ((19.4, 1.2), (20.9, 3), (21.8, 8), (21.8, 13), (21, 17), (19.7, 19.98))], lambda t: 0.5 if t == 0 else 1.4, tube, sides=6, caps=False)
            continue
        line = [(4, 20.2), (8, 20.75), (12, 20.75), (16, 20.2), (19.9, 19.1)]
        for mat, wide, up in ((fang, 4.2, 0.5), (glint, 2.0, 0.85)):
            rows = [[m.v((r + (up if s == 0 else -0.35), -s * wide * j / 4, h(z))) for s in (-1, 0, 1)] for j, (z, r) in enumerate(line)]
            m.grid(rows, mat, flip=True)
    m.xf = Matrix()
    finish(m, 512 if back else 1024)


def gate_guns(R, fire=()):
    """The lower half: a ring of guns over eight legs. Light spills from the
    two mouths of each gun in fire."""
    m = Organ(R, (2, 2, 1))
    body = olive(R)
    cut = hide(f"{R}.cut.gill", 0xE25CA6, 0.34, size=0.5, depth=0.1)
    ring = hide(f"{R}.ring.trim", 0x8C6A44, 0.36, dark=0x54381C, light=0xC8A070, depth=0.06)
    dark = hide(f"{R}.mouth.dark", 0x100E0C, 0.6, depth=0.03)
    leg = hide(f"{R}.leg.hide", 0x927044, 0.42, dark=0x4E3418, light=0xCBA874, size=0.35, depth=0.18)
    wedge(m, (0, 0), [(6, 11), (6.8, 16), (8.4, 18.4), (11, 19.2), (19.98, 18.6)], 180, 270, 18, body, dark, cut)
    h = lambda z: (z - 2) * TALL
    glow = lamp(f"{R}.flare.glow", 0xF0F2F4, 3.0) if fire else None
    halo = teal(R) if fire else None
    for i in eighths(m):
        if i == 3:  # the tile of the back quarter
            continue
        far = 28.6 if i % 2 else 23.4
        line = [(16, 8.2, 3.5), (lerp(17, far, 0.45), 5.7, 2.6), (lerp(17, far, 0.8), 3.6, 1.8), (far - 0.2, 2.6, 0.5)]
        m.tube([(r, 0, h(z)) for r, z, _ in line], lambda t: line[round(t * 3)][2], leg, sides=6, caps=False)
        for z in (16.6, 11.2):
            # Each barrel has two raised rings and a black mouth.
            prof = [(18.4, 3.9), (20.7, 3.9), (21.0, 3.2), (23.1, 3.5), (23.1, 2.3), (21.2, 2.2)]
            m.lathe([(a, r, (ring, body, ring, ring, dark, dark)[j]) for j, (a, r) in enumerate(prof)], body, axis="x", at=(0, 0, h(z)), sides=8, caps=False, flow=1)
            m.lathe([(21.25, 2.2), (21.3, 0.02)], glow if i in fire else dark, axis="x", at=(0, 0, h(z)), sides=8, caps=False, flow=1)
            if i in fire:
                m.ball((22.6, 0, h(z)), 2.2, glow, 10, 6)
                end = 24 * math.sqrt(2)
                ray(m, glow, halo, Vector((1, 0, 0)), Vector((0, -1, 0)), h(z), ((22, 1), (end - 0.7, 1), (end, 0)))
    finish(m, 1024)


def teal(R):
    """The bar round a beam. It is baked, because the maps only light the lamps
    of a model that has a picture."""
    return hide(f"{R}.halo.hide", 0x34D2BE, 0.3, depth=0.02)


def ray(m, bright, halo, along, side, z, stations):
    """A teal bar with a bright line down each side. A station of width 0
    draws the bar to a point, so bars meet at a tile's corner."""
    at = lambda t, w, u: m.v(along * t + side * w + Vector((0, 0, z + u)))
    m.grid([[at(t, w * k, u) for w, u in ((0.6, 0), (0, 1.7), (-0.6, 0), (0, -1.7))] if k else [at(t, 0, 0)] * 4 for t, k in stations], halo, wrap=True, flip=True)
    for s in (1, -1):
        m.grid([[at(t, s * 0.68 * k, u) for u in (-0.75, 0.75)] for t, k in stations if k == 1], bright, flip=s > 0)


def beam(R):
    m = Organ(R)
    bright, halo = lamp(f"{R}.ray.glow", 0xF4FFFC, 3.5), teal(R)
    end = 12 * math.sqrt(2)
    for z in (16.6, 11.2):
        ray(m, bright, halo, Vector((1, 1, 0)).normalized(), Vector((1, -1, 0)).normalized(), (z - 2) * TALL, ((-end, 0), (0.7 - end, 1), (end - 0.7, 1), (end, 0)))
    finish(m, 128)


def stones(m, mat, put, seed, skip=lambda a, b: False):
    """Rounded stones set close together on a square. put maps two lengths and
    a height to a place."""
    rnd = random.Random(seed)
    for i in range(5):
        for j in range(5):
            a, b = 2.4 + 4.8 * i + (rnd.random() - 0.5) * 1.2, 2.4 + 4.8 * j + (0.9 if i % 2 else -0.9) + (rnd.random() - 0.5) * 0.8
            w, h, lean = lerp(2.3, 3.0, rnd.random()), lerp(2.5, 3.2, rnd.random()), (rnd.random() - 0.5) * 0.9
            if skip(a, b):
                continue
            rings = []
            for o, q in ((-0.3, 1.08), (0.65, 0.84), (1.1, 0.02)):
                rings.append([put(clamp(a + w * q * cos(t) + h * q * sin(t) * lean * 0.5, 0.1, 23.9), clamp(b + h * q * sin(t), 0.1, 23.9), o) for t in (k * TAU / 8 for k in range(7))])
            m.skin(rings, mat, ends=(False, False))


def wall_skins(R):
    s = lambda kind, slot, c, rough=0.24, **kw: hide(f"{R}.{kind}.{slot}", c, rough, **{"depth": 0.05, **kw})
    return {
        "moss": s("moss", "hide", 0x3C4424, 0.5, dark=0x20260F, light=0x6A7440, size=0.4), "dark": s("gap", "dark", 0x1A1410, 0.6), "stone": s("stone", "plate", 0x84806A, 0.42, dark=0x4A4838, light=0xE0DCC4, size=0.35, depth=0.08), "cobble": s("cobble", "plate", 0x8A8668, 0.42, dark=0x4E4A34, light=0xE0DCC0, size=0.35, depth=0.08),
        "node": s("node", "hide", 0x24883E, dark=0x10481E, light=0x7CD88C, size=0.5), "gland": s("gland", "skin", 0x8E4A2E, dark=0x552616, light=0xD0906A, size=0.4), "pip": s("pip", "gill", 0xE86A70, 0.2),
        "tissue": s("tissue", "gill", 0x7E3E66, dark=0x4C203C, light=0xAC7098, size=0.5), "lens": s("lens", "hide", 0x34AC9A, 0.12, light=0xB8F4E4), "rib": s("rib", "claw", 0xD6CBB8, 0.32, dark=0x94866C, light=0xFAF4E8),
        "web": s("web", "skin", 0xA29E98, 0.45, dark=0x74706C, light=0xCCC6C0), "sac": s("sac", "skin", 0x2A54D8, 0.10, dark=0x142C8C, light=0x90B4FF, size=0.22), "lid": s("lid", "claw", 0xB4B6AC, 0.3),
        "gold": s("gold", "skin", 0xC89428, 0.22, dark=0x7E5610, light=0xF4D870, size=0.4), "red": s("red", "gill", 0xA8201C, 0.28),
        "quick": s("quick", "gill", 0xC04884, 0.24, dark=0x8E2C60, light=0xE884B4, size=0.4), "hood": s("hood", "skin", 0x584858, 0.45, dark=0x3A2C3A, light=0x7A5A74, size=0.4), "sinew": s("sinew", "skin", 0x8E8C88, 0.42, dark=0x55534E, light=0xBEBAB4, size=0.4),
        "hull": s("hull", "hide", 0x5E5226, 0.36, dark=0x342C12, light=0x8E7C3A, size=0.4), "knob": s("knob", "hide", 0x90965A, 0.24, dark=0x5C6430, light=0xD0D49A, size=0.4),
    }


class Skins(dict):
    def __init__(self, R):
        super().__init__()
        self.R = R

    def __missing__(self, kind):
        self.update(wall_skins(self.R))
        return self[kind]


HIGH = lambda b: 2 + b * 0.72


def oval(x, y, z, w, h, tilt=0.12, n=20):
    return [(x + w * cos(a), y, z + h * sin(a) + tilt * w * cos(a)) for a in (k * TAU / n for k in range(n))]


def gut(R, flip=False):
    """A stone block with organs in the side that faces up the y axis."""
    m, S = Organ(R, flip=flip), Skins(R)
    m.box_((1.2, 1.2, 1.7), (22.7, 20.5, 19), S["dark"])
    stones(m, S["cobble"], lambda a, b, o: (24 - a, b, 18.8 + o * 0.7), 5)
    stones(m, S["stone"], lambda a, b, o: (22.6 + o, 24 - a, HIGH(b)), 6, lambda a, b: a < 8 and b < 17)
    stones(m, S["stone"], lambda a, b, o: (1.3 - o, a * 0.86, HIGH(b)), 7)
    stones(m, S["stone"], lambda a, b, o: (24 - a, 1.3 - o, HIGH(b)), 8)
    # A blue sac in a pale lid.
    m.skin([oval(14.6, 20.4, 13, 9.4, 4.9), oval(14.6, 21.4, 13, 9.7, 5.0), oval(14.6, 22.2, 13, 8.8, 4.4)], S["lid"], ends=(False, False))
    m.skin([oval(14.6, 21.4, 13, 8.9, 4.5), oval(14.6, 22.8, 13, 7.6, 3.7), oval(14.6, 23.6, 13, 5, 2.4), oval(14.6, 23.95, 13, 1.4, 0.7)], S["sac"], ends=(False, True))
    for x, y, z, r, kind in ((4, 21.4, 18, 2.4, "node"), (8.6, 21.6, 18.7, 2.2, "node"), (17, 21.5, 18.8, 2.3, "node"), (21.4, 21.4, 17.6, 2.3, "node"), (3.2, 22, 16, 1.9, "node"), (21.8, 22, 8.6, 1.9, "node"),
                             (6, 21, 6.6, 2.9, "gland"), (20.4, 20.6, 5.2, 3.3, "gland"), (13.4, 20.8, 6, 3, "gland"), (10.4, 21.4, 3.4, 1.9, "node"), (16.6, 21.6, 3.2, 1.9, "node"), (2.4, 21.6, 10.4, 1.4, "pip"), (7, 23.1, 7.1, 0.85, "pip"),
                             (21.6, 18.4, 3.6, 2.1, "node"), (21.5, 16.6, 8.4, 2.2, "node"), (21.7, 19.4, 12.6, 1.9, "node")):
        m.orb((min(x, 23.9 - r), min(y, 23.9 - r), max(z, 2 + r / TALL)), r, S[kind], 11 if r > 2.5 else 9, 7 if r > 2.5 else 6)
    m.limb([(22.2, 19.8, 17, 1), (22.7, 18, 12, 1.1), (22.5, 18.8, 7, 1.1), (22, 18.2, 2.4, 1.2)], 8, S["tissue"], fine=2)
    m.limb([(23, 20.8, 15.4, 0.8), (22.8, 21.6, 9.6, 1), (22.4, 21, 2.6, 1)], 8, S["tissue"], fine=2)
    finish(m, 512)


def seen(u, v, s, r=0.0):
    """The map point that the sprite draws at pixel (u, v). s is x + y, so a
    larger s is nearer to the viewer. r keeps a round part inside the tile."""
    x, y = (s + u - 24) / 2, (s - u + 24) / 2
    return clamp(x, 0.1 + r, 23.9 - r), clamp(y, 0.1 + r, 23.9 - r), (40 + s / 2 - v) / 2


def cord(m, points, r, mat, sides=7, fine=1, floor=0.0):
    """A limb through (u, v, s) points. r is one radius, or one for each."""
    line = []
    for i, q in enumerate(points):
        k = r[i] if isinstance(r, (list, tuple)) else r
        x, y, z = seen(*q, k)
        line.append((x, y, max(z, floor + k / TALL), k))
    m.limb(line, sides, mat, fine=fine)


def sheet(m, points, mat, floor=0.0):
    """A thin skin over (u, v, s) points in order, shown from both sides."""
    pts = [seen(*q) for q in points]
    pts = [(x, y, max(z, floor)) for x, y, z in pts]
    for i in range(1, len(pts) - 1):
        # Both sides share each triangle. Split in two ways, they would shade each other.
        for ring in ((0, i, i + 1), (i + 1, i, 0)):
            m.f([m.v(m.at(pts[k])) for k in ring], mat, False)


def bead(m, u, v, s, r, mat, sides=10, rings=6, high=None):
    x, y, z = seen(u, v, s, r)
    m.orb((x, y, max(z, 2 + r / TALL)), r, mat, sides, rings, high=high)


def web(R, flip=False):
    """The pale frame that lies over the top of that block. A hood of thin
    ribs leans back from it, open between the ribs."""
    m, S = Organ(R, flip=flip), Skins(R)
    A, N, Q, C_ = (0, 51, 24), (16, 48, 30), (30, 46, 32), (47, 43, 24)
    F, G, H = (24, 62, 47), (28, 55, 43), (36, 53, 35.5)
    bar = S["rib"]
    cord(m, (A, (8, 50, 27), N), (0.7, 1.0, 1.2), bar, 8)
    cord(m, (N, (23, 47, 32), Q, (39, 44.5, 29), C_), (1.2, 1.0, 1.0, 0.95, 0.9), bar, 8)
    cord(m, (N, (20.5, 51.5, 38), (23, 56, 43.5), F), (1.2, 1.0, 0.9, 1.0), bar, 8)
    cord(m, (F, G, (32, 53.5, 39), H, (42, 49, 29.8), C_), (0.8, 0.75, 0.8, 0.9, 0.7, 0.6), bar)
    cord(m, (Q, (33, 49.5, 34.5), H), 0.8, bar)
    sheet(m, (N, Q, H, G, F, (20.5, 51.5, 38)), S["web"])
    sheet(m, (Q, C_, (42, 49, 29.8), H), S["web"])
    # The panel that stands up at the left, with a lens at its edge.
    top, elbow = (22, 32, 16), (13, 41, 22)
    cord(m, (N, (19.5, 41, 24), top), (1.0, 0.8, 0.45), bar)
    cord(m, ((8, 49, 25), elbow, top), (0.4, 0.5, 0.4), bar, 6)
    cord(m, (elbow, (19.5, 41, 24)), 0.4, bar, 5)
    sheet(m, (N, (8, 49, 25), elbow, top, (19.5, 41, 24)), S["web"])
    cord(m, ((7.5, 48.5, 26), (10, 45, 25.5), (12.5, 42, 24.5)), (0.5, 1.3, 0.5), S["lens"], 9, 2)
    cord(m, ((27.5, 59.5, 43), (31, 57.5, 40), (35.5, 54.8, 36)), (0.7, 1.7, 0.6), S["lens"], 10, 2)
    # The spine climbs from the frame to the peak. Ribs fall from it to the
    # frame on one side and to a low hem on the other.
    flesh, pink = S["tissue"], S["quick"]
    peak = (35.5, 27.5, 18)
    cord(m, ((20, 45, 28), (24, 41, 28), (30, 35, 26), (34, 30, 22), peak, (36, 25.5, 17.5)), (1.1, 1.15, 1.0, 0.9, 0.7, 0.2), flesh, 8)
    m.growth([(0.4, 6.4), (3, 6.2), (6, 4.8), (8.2, 2.6), (9, 0.2)], 12, S["dark"], at=(14.6, 6.4), ends=(False, False))
    for line, mat in (
        (((23, 42, 28), (27, 43, 30), (28.5, 46, 32)), pink), (((26, 39, 27.6), (31, 41, 30), (33.5, 45.2, 31)), pink), (((29, 36, 26.6), (35, 39, 28.5), (38, 44.4, 29)), pink),
        (((32, 33, 24.6), (38, 37, 26), (42.3, 43.6, 27)), flesh), (((34, 30, 22), (40.5, 34.5, 23), (45.5, 42.5, 25)), flesh), ((peak, (40.5, 30.5, 19), (44.5, 36, 21), C_), flesh),
        (((26, 39, 27.6), (22.5, 40.5, 24)), flesh), (((29, 36, 26.6), (22, 37, 20)), flesh), (((32, 33, 24.6), (27, 32.5, 20), (22, 34.5, 17)), flesh), ((peak, (29, 29, 15), top), flesh),
        ((top, (19, 40, 11), (18.5, 45, 10)), flesh), (((29, 29, 15), (28, 37, 7), (27, 42, 6)), flesh), ((peak, (37, 35, 14.5), (38, 45, 15)), flesh),
    ):
        cord(m, line, [0.8] * (len(line) - 1) + [0.6], mat, 6)
    sheet(m, (peak, (34, 30, 22), (30, 35, 26), (24, 41, 28), (20, 45, 28), (19.5, 41, 24), top, (29, 29, 15)), S["hood"])
    sheet(m, (peak, (40.5, 30.5, 19), (40.5, 34.5, 23), (34, 30, 22)), S["hood"])
    sheet(m, ((34, 30, 22), (40.5, 34.5, 23), (38, 37, 26), (32, 33, 24.6)), S["hood"])
    finish(m)


def maw(R, flip=False):
    """A stone cap over a tangle of organs. Pale loops and a webbed fan hang
    from its side, and a double lip curls round the foot like a basket."""
    m, S = Organ(R, flip=flip), Skins(R)
    side = lambda u, v, d=0.0: (u, v, 71 - u - d)  # on the tile's side that faces up the x axis
    m.skin([[(x, y, z) for x, y in ((0.8, 12.6), (20, 0.8), (0.8, 0.8))] for z in (1.8, 18.4)], S["dark"], smooth=False)
    # The cap ends short of the front corner, where the organs come out.
    m.skin([[(x, y, z) for x, y in ((0.7, 23), (13, 23), (23, 13), (23, 0.7), (0.7, 0.7))] for z in (18, 19)], S["moss"], smooth=False)
    stones(m, S["cobble"], lambda a, b, o: (24 - a, b, 18.8 + o * 0.7), 15, lambda a, b: b - a > 9)
    stones(m, S["stone"], lambda a, b, o: (1.4 - o, a * 0.9, HIGH(b)), 17, lambda a, b: a > 12)
    stones(m, S["stone"], lambda a, b, o: ((24 - a) * 0.9, 1.4 - o, HIGH(b)), 18, lambda a, b: a < 4)
    pale, gray, gold = S["rib"], S["sinew"], S["gold"]
    knot = (38.5, 41, 31.5)
    # The main rib runs under the front corner. A knobbed web fills its far side.
    cord(m, ((13, 21, 35), (20, 23.8, 36), (29, 32, 34.5), knot), (0.8, 1.15, 1.15, 1.2), pale, 9, 2)
    sheet(m, (knot, (29, 32, 34.5), (22, 25, 36), (18, 21.5, 35), (26, 20.4, 35), (33, 20.2, 34.6), (41.5, 17.4, 29), (41.5, 29, 29)), S["web"])
    cord(m, ((28, 21, 35.4), (27.6, 25, 36.6), (26, 28.6, 35.8)), 0.4, pale, 5)
    for v in (21.5, 28.5):
        bead(m, 35, v, 34, 1.45, S["knob"], high=2.1)
    # Two loops, one over the other. The lower one holds a gold bulb.
    loop = lambda u, v, w, h: [side(u + w * cos(t), v + h * sin(t), 0.6) for t in (k * TAU / 10 for k in range(11))]
    cord(m, loop(42.6, 23, 3.4, 5.8), 0.75, pale, 6)
    cord(m, loop(43.2, 36, 3.3, 7), 0.8, pale, 6)
    bead(m, 42.4, 39.4, 27.4, 1.9, gold, 11, 7, high=2.4)
    bead(m, 44, 33.5, 22, 1.9, S["dark"], high=3.4)
    bead(m, 42, 35, 22, 1.5, S["tissue"], high=2.6)
    bead(m, 42.6, 22.6, 23, 2.0, S["tissue"], high=3.6)
    bead(m, 42.4, 23.4, 26.4, 1.2, S["dark"], 8, 5, high=2)
    cord(m, ((46, 15.4, 24.5), (46.5, 19, 24), (46.5, 24, 24)), (1.1, 1.2, 0.7), S["tissue"])
    # The fan of gray ribs, with raw red slits between them.
    cord(m, ((17.5, 35, 28), (21, 32, 30), (24.5, 30.6, 31.5), (31, 37.6, 32), knot), (0.5, 0.75, 0.95, 0.9, 0.8), gray, 7)
    cord(m, ((22.5, 33.6, 30), (26, 38.6, 31), (31, 42.4, 31.6), (38, 42.6, 31.4)), (0.6, 0.85, 0.9, 0.9), gray, 7)
    cord(m, ((23.4, 32, 30), (28, 37.6, 30.6), (33.5, 40.8, 31), knot), 0.6, gray, 6)
    cord(m, ((25.8, 28.6, 33), (28.6, 32.2, 33), (32, 36.4, 32.6)), (0.4, 0.9, 0.4), S["red"], 7)
    cord(m, ((25, 33.6, 30.6), (28.4, 37.2, 31), (32.5, 40, 31.2)), (0.35, 0.75, 0.35), S["red"], 6)
    sheet(m, (knot, (24.5, 30.6, 30.6), (22.5, 33.6, 29), (26, 38.6, 30), (31, 42.4, 30.6)), S["web"])
    sheet(m, (knot, (22, 25.6, 34), (24.5, 30.6, 31)), S["web"])
    # The lip: a pale rim outside, a thick gold one inside, and a dark hull between.
    rim = (side(46.4, 30), side(47, 37), side(46.2, 44), side(42.5, 50), (36, 55.4, 35.4), (28, 58.4, 42.6), (19, 58, 41.6), (12, 55.6, 34.6))
    inner = ((38.6, 42, 31.4), (38, 44.5, 31.6), (36.6, 47.5, 32), (33.5, 51.6, 34), (29.5, 54.4, 37), (24, 55.2, 38.4), (17.5, 54.6, 36), (11, 53, 31.4))
    cord(m, rim, (0.6, 0.8, 1.0, 1.15, 1.2, 1.2, 1.0, 0.4), pale, 8, 2, floor=2)
    cord(m, inner, (0.8, 1.3, 1.45, 1.4, 1.25, 1.0, 0.8, 0.4), gold, 8, 2, floor=2.3)
    for (a, b), (c, d) in zip(zip(rim, rim[1:]), zip(inner, inner[1:])):
        sheet(m, (a, b, d, c), S["hull"], floor=2.1)
    m.f([m.v(m.at((x, y, 2.2))) for x, y in ((3, 3), (3, 18), (8, 21), (16, 20.5), (20.5, 16), (21.4, 8), (18, 3))], S["dark"], False)
    # Thin gold cords tie the lip's end to the hollow's left side.
    cord(m, ((14.5, 40, 25), (15.6, 47, 27), (18, 52, 33)), (0.4, 0.5, 0.6), gold, 5, floor=2)
    for line in (((3.5, 51.5, 26.6), (8.5, 49.6, 28), (14.6, 47.4, 28)), ((8.5, 49.6, 28), (10.5, 52.6, 32), (14, 54, 34)), ((9, 47.4, 26), (12.6, 49.4, 29), (17, 50.4, 31))):
        cord(m, line, (0.35, 0.45, 0.4), gold, 5, floor=2)
    sheet(m, ((0.6, 51, 24), (8.5, 49.8, 27), (14.6, 47.8, 27.4), (17, 52, 32), (11, 53.4, 32)), gray, floor=2.1)
    # A green arm hangs from the cap and curls round the fan. A tube with a
    # bright gland points out under it.
    cord(m, ((4.6, 18.4, 27), (9, 19, 30), (14, 21, 32), (18.4, 24, 33), (20.8, 28, 33), (20, 32, 31), (18, 35, 29)), (1.2, 1.5, 1.5, 1.6, 1.5, 1.1, 0.4), S["node"], 9, 2)
    cord(m, ((6.4, 24.4, 27), (11, 24, 28.6), (15, 26.4, 28), (17.6, 31, 25)), (1.5, 1.9, 2.0, 1.6), S["hull"], 10, 2)
    cord(m, ((7, 22.8, 29), (11.6, 22.6, 31.4), (15.4, 25, 31.4)), (0.3, 0.6, 0.3), gold, 5)
    bead(m, 5.4, 24, 27.4, 2.0, S["gland"], 11, 7, high=2.9)
    bead(m, 5.2, 23.6, 28.6, 1.1, gold, 8, 5, high=1.7)
    cord(m, ((14.4, 28, 24), (12.4, 34, 25), (15.6, 38, 25), (13, 44, 24), (14, 50, 26)), (0.9, 0.8, 0.7, 0.7, 0.5), gray, 6, floor=2)
    cord(m, ((8, 39, 25.4), (11.6, 35.6, 25), (17.5, 35, 27)), 0.5, gray, 5)
    bead(m, 8, 39, 26, 1.3, S["gland"], 9, 6)
    bead(m, 20.6, 38.8, 30, 2.4, S["node"], 11, 7)
    bead(m, 23.6, 39.8, 32, 1.1, S["gland"], 8, 5)
    # The tongue, with two blue beads at its tip, and a teal fin.
    cord(m, ((18, 46, 31), (23.5, 45.4, 33), (29, 43.2, 31)), (0.9, 1.2, 0.8), S["quick"], 8)
    for v in (43.8, 47.2):
        bead(m, 18.4, v, 31.6, 0.8, S["sac"], 8, 5)
    cord(m, ((32.6, 44.4, 31), (30.6, 46.6, 32), (28.8, 50, 32.6)), (1.4, 1.2, 0.1), S["lens"], 7)
    finish(m, 1024)


GUESS = ["the sides away from the map's camera"]
TABLE = {
    "alien-slit-column": ("47F137", slits, {}),
    "alien-slit-column-left": ("47F139", slits, dict(flip=True)),
    "alien-slit-cap": ("47F136", slits, dict(cap=True)),
    "alien-slit-cap-left": ("47F140", slits, dict(cap=True, flip=True)),
    "alien-hive": ("47F141", hive, {}),
    "alien-lit-drum": ("47F142 47F143 47F144 47F145", drum, {}),
    "alien-gate-bulb": ("48F139 48F140 48F141", gate_bulb, {}),
    "alien-gate-back": ("48F138", gate_bulb, dict(back=True)),
    "alien-gate-guns": ("48F135 48F136 48F137", gate_guns, {}),
    "alien-gate-guns-firing": ("48F76 48F77 48F78", gate_guns, dict(fire=(1, 5, 7))),
    "alien-gate-beam": ("48F178 48F179", beam, {}),
    "alien-wall-organs": ("46F184", gut, {}),
    "alien-wall-organs-left": ("46F187", gut, dict(flip=True)),
    "alien-wall-web": ("46F185", web, {}),
    "alien-wall-web-left": ("46F186", web, dict(flip=True)),
    "alien-wall-maw": ("46F180", maw, {}),
    "alien-wall-maw-left": ("46F191", maw, dict(flip=True)),
}
MODELS = {R: (lambda R=R, f=f, kw=kw: f(R, **kw), prop(tags, GUESS)) for R, (tags, f, kw) in TABLE.items()}
