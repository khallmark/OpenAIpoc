"""Blue-green alien shrubs: spiky bushes, a glowing sack, trees on purple
trunks and low curtains of leaf."""

from alien_growth_parts import *


def tipped(color, amount=0.9):
    return lambda s: s.over(s.ramp(s.n.attr(), 0.25, 1.0), color, amount)


def bush(m, mat, at, r, high, spikes, seed, sides=10, rings=6):
    """A lumpy ball of leaf thick with pointed leaves. at counts map units and
    high is the true half height."""
    rnd = random.Random(seed)
    c = m.at(at)
    x, y, z = at
    h = high / TALL
    m.growth([(max(1.7, z - h * 0.86 * cos(pi * i / rings)), max(0.05, r * 0.86 * sin(pi * i / rings))) for i in range(rings + 1)], sides, mat, at=(x, y), lobes=lambda a, i: 1 + 0.07 * sin(3 * a + i * 2.1), ends=(False, False))
    turn = pi * (3 - math.sqrt(5))
    wide = math.sqrt(4 * pi * r * high / spikes)
    for n in range(spikes):
        up = 1 - 1.9 * (n + 0.5) / spikes
        a = n * turn + rnd.random() * 0.5
        flat = math.sqrt(1 - up * up)
        out = Vector((flat * cos(a), flat * sin(a), up))
        base = c + Vector((r * out.x, r * out.y, high * out.z)) * 0.80
        if base.z < 0.2:
            continue
        lean = Vector((rnd.random() - 0.5, rnd.random() - 0.5, rnd.random() * 0.9 - 0.2)) * 1.3
        way = (out + lean * 0.7).normalized()
        side = way.cross(Vector((0, 0, 1)) if abs(way.z) < 0.9 else Vector((1, 0, 0))).normalized()
        keel = way.cross(side)
        w, long = wide * 0.62, wide * lerp(0.65, 1.1, rnd.random())
        foot = [m.v(base + (side * cos(b) * 1.0 + keel * sin(b) * 0.55) * w, mask=0.0) for b in (0.5, 2.6, 4.7)]
        tip = m.v(base + way * long, mask=1.0)
        for i in range(3):
            m.f((foot[i], foot[(i + 1) % 3], tip), mat, False)


def frill(m, mat, at, z, r, high, waves, seed):
    """A ruffled bowl of leaf, open at the top."""
    rnd = random.Random(seed)
    lift = [(rnd.random() * 0.12, 1.0 + rnd.random() * 0.18) for _ in range(waves)]

    def row(t, q, ruffle):
        ring = []
        for j in range(waves * 2):
            a = -j * TAU / (waves * 2)
            crest = j % 2 == 0
            k = lift[j // 2][1] if crest else 0.80
            ring.append((clamp(at[0] + r * q * lerp(1, k, ruffle) * cos(a), 0.05, 23.95), clamp(at[1] + r * q * lerp(1, k, ruffle) * sin(a), 0.05, 23.95), min(19.9, z + high * (t - (0 if crest else 0.18 * ruffle)))))
        return ring
    old = m.mask
    rows = [(0, 0.42, 0, 0.0), (0.6, 0.78, 0.6, 0.35), (1, 1.05, 1, 1.0), (0.3, 0.05, 0, 0.0)]
    ids = []
    for t, q, ruffle, k in rows:
        m.mask = k
        ids.append([m.v(m.at(p)) for p in row(t, q, ruffle)])
    m.mask = old
    m.grid(ids, mat, wrap=True)


def leaf(R, color=0x1E7C76, light=0x70B4D4):
    return hide(f"{R}.leaf.hide", color, 0.42, dark=0x0C4440, light=light, size=0.30, depth=0.12, amount=0.85, extra=tipped(0x2CB048))


def fresh(R):
    return hide(f"{R}.fresh.hide", 0x12903C, 0.40, dark=0x0A5426, light=0x3CC050, size=0.6, depth=0.10, extra=tipped(0x58D860))


def shrub(R, crown=False):
    m, L = Growth(R), leaf(R)
    bush(m, L, (12, 12, 8.4 if crown else 10.4), 11.4, 11.0 if crown else 14.6, 170, 4 if crown else 3, 12, 7)
    if crown:
        F = fresh(R)
        m.growth([(12.6, 5.2), (14.6, 3.6), (16.2, 2.9), (17, 3.0)], 12, F, ends=(False, False))
        frill(m, F, (12, 12), 15.8, 6.8, 3.9, 8, 3)
    finish(m)


def sack(R):
    m, F = Growth(R), fresh(R)
    rows = [(1.7, 6.5), (2.2, 8.4), (4, 10.2), (6.2, 10.9), (8.6, 10.3), (11, 8.3), (13.2, 5.8), (15, 3.8), (16.6, 3.0)]
    skin = hide(f"{R}.sack.skin", 0x1C7474, 0.24, dark=0x0C4038, light=0x78B4CC, size=0.18, depth=0.10, shade=(12, 1, 0x0E5434))
    slit = lamp(f"{R}.slit.glow", 0xC8E63C, 0.6)
    m.growth(rows, 32, skin, lobes=lambda a, i: 1 + 0.03 * cos(8 * a) * (1 if 0 < i < 7 else 0), ends=(False, False))
    frill(m, F, (12, 12), 15.8, 6.8, 3.9, 8, 3)
    for i in range(8):
        a = (i + 0.5) * TAU / 8
        o = (cos(a), sin(a), 0.2)
        line = (5.4, 6.6, 9.0, 11.2, 12.6) if i % 2 else (4.0, 5.4, 8.2, 10.6, 11.8)
        pts = [(12 + radius_at(rows, z) * o[0], 12 + radius_at(rows, z) * o[1], z) for z in line]
        m.rib(pts, [o] * 5, [0.2, 1.7, 1.9, 1.3, 0.1], [0.05, 0.35, 0.45, 0.35, 0.05], F)
        m.rib(pts, [o] * 5, [0.1, 0.95, 1.1, 0.7, 0.05], [0.1, 0.65, 0.8, 0.65, 0.1], slit)
    finish(m)


def grove(R, plants):
    m, L, F = Growth(R), leaf(R), fresh(R)
    trunk = None
    for i, (kind, u, v, z, r, *count) in enumerate(plants):
        at = tuple(clamp(c, r * 0.85, 24 - r * 0.85) for c in spot(u, v))
        if kind == "tree":
            trunk = trunk or hide(f"{R}.trunk.hide", 0x7E4668, 0.5, dark=0x4C2440, light=0xB07898, depth=0.06)
            m.limb([(*at, 1.7, 0.95), (at[0] + 0.3, at[1] - 0.2, z * 0.6, 0.62), (*at, z, 0.7)], 5, trunk, ends=(False, False))
            bush(m, L, (*at, z), r, r * 1.05, count[0], i + 7, 7, 4)
            frill(m, F, at, 1.8, min(5.2, r * 1.15), 2.8, 5, i + 2)
        elif kind == "bush":
            bush(m, L, (*at, z), r, r * 1.1, count[0], i + 11, 8, 5)
        elif kind == "bowl":
            frill(m, F, at, 1.8, r, z, 5, i + 2)
        else:
            m.growth([(1.8, r), (2.7, r * 0.8), (3.0, r * 0.2)], 6, F, at=at, lobes=lambda a, i: 1 + 0.12 * cos(3 * a), ends=(False, True))
    finish(m)


def curtain(R):
    """A pleated leaf that runs along y and leans out at both ends."""
    m, L = Growth(R), leaf(R, color=0x147A74, light=0x3C94A0)
    n, rnd = 12, random.Random(91)
    ids = []
    for i in range(n + 1):
        f, odd, wave = i / n, i % 2, rnd.random()
        high = 7.8 - 1.4 * sin(f * pi) + (0.9 if odd else -0.8) + wave * 0.7
        row = []
        for side, t in ((1, 0), (1, 0.45), (1, 1), (0, 0.84), (-1, 1), (-1, 0.45), (-1, 0)):
            out = lerp(4.4, 2.2, t ** 0.7) + 1.5 * odd * (1 - 0.3 * t) + (1.1 if t == 1 else 0)
            p = (12 + side * out, lerp(0.4, 23.6, f) - (t - 0.5) * (f - 0.5) * 1.2, 1.8 + t * high)
            row.append(m.v(m.at(p), mask=1.0 if t == 1 else 0.25 if t == 0.45 else 0.0))
        ids.append(row)
    m.grid(ids, L)
    m.cap(ids[0], L, flip=True)
    m.cap(ids[-1], L)
    finish(m)


GUESS = ["the far side"]
TABLE = {
    "alien-teal-bush": ("40F167 47F167", shrub, {}),
    "alien-crowned-bush": ("39F159 40F159 47F159", shrub, dict(crown=True)),
    "alien-slit-sack": ("47F160", sack, {}),
    "alien-teal-tree": ("39F164 47F164", grove, dict(plants=[("tree", 23, 53, 13.6, 5.6, 40)])),
    "alien-teal-tree-and-bush": ("39F163 47F163", grove, dict(plants=[("tree", 14, 43, 13.4, 4.9, 32), ("bush", 30, 53, 9.4, 5.8, 44), ("bowl", 30, 53, 2.6, 5.2)])),
    "alien-teal-grove": ("40F165 47F165", grove, dict(plants=[("bush", 14, 48, 8.4, 7.4, 56), ("bush", 25, 41, 14.4, 4.4, 26), ("tree", 38, 52, 15.4, 4.2, 26), ("bowl", 18, 56, 2, 3.8)])),
    "alien-teal-sapling": ("40F166 47F166", grove, dict(plants=[("tree", 26, 52, 10, 4.2, 32), ("bowl", 15, 53, 2.4, 2.9), ("pad", 36, 49, 0, 1.8), ("pad", 20, 58, 0, 1.4), ("pad", 33, 57, 0, 0.9), ("pad", 19, 47, 0, 1.4)])),
    "alien-teal-curtain": ("39F161 39F162 47F161 47F162", curtain, {}),
}
MODELS = {R: (lambda R=R, f=f, kw=kw: f(R, **kw), prop(tags, GUESS)) for R, (tags, f, kw) in TABLE.items()}
