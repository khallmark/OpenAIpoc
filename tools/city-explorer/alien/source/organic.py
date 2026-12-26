"""The Organic Factory of the Alien Dimension: a pitted tent of tissue whose
crown opens on pink bulbs, in a ring of veined eggs.

blender --background --factory-startup --python-exit-code 1 --python alien/source/organic.py

All paint is computed here; no original art enters the file. Shapes use map
axes: x and y along the map, z up, in units of 1/32 tile. The model stays inside
the outline of the first Alien Dimension model, so that craft fly as before."""

import math
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "models" / "organic.glb"
SIZE = 1024
TAU = 2 * math.pi

# How far the first model's body reached from the point 30 above its middle: a
# sign for every 5 degrees from x towards y, a row for every 2.5 degrees from
# 52.5 below the horizon to straight up. 0 is 24.0, and each sign adds 0.3.
SIGNS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
ENVELOPE = np.array([[24 + 0.3 * SIGNS.index(k) for k in row] for row in """
zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz
zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz
zyzzzzzzyyzzzzzzzzzzzzzzzzzzzzzzzzzzzzyyzzzzzzyyzzzzzzzzzzzzzzzzzzzzzzzz
ouxyzyzzvusyzzzzxyzzywxzyzzyywxzzzzzyzsuzzyyzyvtxyzzzzyzxzzzzzyyzzzzzyyu
guzxxxyysrfozzzxzxytinnjjkkkkmmxzzzyzrfrqywwyzthnzzzzyyknnkllllnmwzzzzzj
ZfatpomWdgXaghhjormdcbdaabbabbcfnqhhhgWiYcjjlSfVbhijprfebbacbZbcfjsqlihb
UdTUeeQQcbWWeaadgfbYVVYWWVWWWWWYcfdacZUaWObcNQbWXfbdheaVXYXXXWZYYadhfadX
TXTVbZTSVZUUcXXadYVRSUUSSSSTTTSUYcaXZTTYTSUVSTXUUcXadZUSWUTTTTVVTWZcbXbU
VXXXUUVWYWVUZUTWXVTPSVRPPQQPQSSSVWUTWTUVWVSSTXYTUZTWXVQSURQQRQSTTRUXXTZU
TYYWNPQYZWUSWONOTSPQUVRONNNNPQTPRTONSRUWYTONRYYTTWNOURPVUQNOPNOSUPQVPNUU
SYZTMMPZYWSRSLKNSQORWVQMKMNMNRUPPSOJNQTXZQMMTZYSROIMTOOWVOLOPLMTUPPTOKNS
TXPNPMLMVWSRPJIMSQNQWVOKKOOLMRUOOSOGKRSWUJLOOOWSRJHLTNOWULKPPKLTUPNSNIJR
UTFIQOHCOURRNHGMSQORVSLJMQQMKPUPORNEIQSUJEPOFETRRIFMTNOWSKMQRLJRVPNTOGHR
SPFJQPJDKSSRLFGNRQOSTNIKNSQNJLSQORMEGPRSFHNOJFPRQGELSNPUOINRRMJOTPOTNFGR
RMDLONJCISROIDGNPRQROJIKPRQPIIQRPRMFEMRQEILNJDNRNEEMQQRQJJOSRPJKQQRRNEFO
RMCHNLEBHRQMFBIPQPKHHHGKOPONIGJHLPNGBJQPDFILHCOQKCGOQQKGHJOQOOJHIHPPOEEL
OLBFMHC9GPOJE9IPPJBAEHHKNMMLIGGBGMOF9HOOCCHIEBOPHBEPOIBDGJNNMMJGFCFNQECJ
NKBCJFA9GOMIC8JOOC89EHHLLKKLJGE9BMNF8ELLBAFFBAMNF9EOMA9DGJMKKLJFE9BLODBI
JJDAHDABHMGFA9JNH7AEHJKLJJKKJJHD8HMF6CHHC9DE9BJID8FOG8DIILLJKJKIGC7ENE9F
IJFAFD9BILFF99KNC6CHJLLKIKKKKKJF9DLF7BFHFACE8CIHC7FNA8FKJLKLJKMJJD8DKG8D
IMI9FD8DLLFE8ALMB8FJLMLJKMMKKMLIC8MG7AGJHACE8GKIC6GL8CILMKKNMKLMLIAAKI7D
LIGCGECGHHGF7BMLCCIKLMKJLLLLJLLJFCMG89HHECEDCHGIC7HKAFLLNJKLLLKMMJDDLJ8D
KFFHHFGHFGJE7CMKEFKKLLJJLJKKJLKLIEKJ89IEEFDEGGEJB8IKCGLMMJMKLLJMMKGFKK9E
JBEJHFHHCDKE9DMHEGKKLKJJJJKJJJKKJDGJAAIABGEFGGAKC9IHAIKLJJKJKJJKLKIDJK9E
GCJIIHGIEEJD9EKECHJJKKJJJMMJIJJJJDEHBAIBGHFGGJCJD9IDAJJLKKJMLLJKLKIDFJAE
HLOJKHHMMJHDAEIAAJJKLLKJMNLIIJLJJB8HAAIHNIGHINJHCBIBDJJMLJLNLKKLLKKBBJBD
JMOKLJKNOKIFAGIAHMKNOMKNPLINMKOMIKEIDAIKOKHILNMHDCKBJMMOLKPKIOLMOMLICLDD
MPNMLJNOPOMGBIODQMNPONORPKJNPONPMMMQECKPONIJNNPLDEOEONPPNPQIIOQPPPOOIPEF
TTOPLKPPRTTJELVVQORRQQTSNIIOQRQRPNTUHFPTQRJLOQTSHGRVPPSRSTPIIPRSRRPQSTEH
XVSQNPTRSXWMHOXXQPTSSVWRMIKMTVTTRNVWJJVWUTPORTVWKIUXOSTTWUOJKNTVUTQQXWHL
YXSRTWURUZXPKQaYTUWTVXXTOMMNVXVUVRVXLMXXTTTUTTXWOLVYSWUVaVROLPUZWTVTZVKN
YWTUVXUSWXXRNVaaXVTRWbZWSPOQYbYTTTaYOQWXUUWWTUXXPPYaWVRUdYUQRTXcWSSWbWOQ
ZXWXXYVWVYYVVbccXTPQZdZXVVWYacZRSXabaWXYVVYXUWXZWXccYSOYdZXVVWacYQRXbbZU
bXWYaaZXWbcWYeebVSOTdcZbbZadadbUQVaedYaZWZaaZWWcXaecWQRdcacaacaccSQVceaW
bZUaZaaVVcbXaffdWVRYbbbdeefedcaXRXbfdZabWYaZaTZcZcfeYRVccdefffdcaVSWcfcZ
aaUaXYXUYcbZbbbZXWVZacccgggfcbcYVaabbYZbWZXXXVbbZbbaZVYaddghggbccWWYbcaZ
baZYTTUZZcbYXYYXaZXXbccehhhhcccYWcZYYWaaZWSTXZbaYYYYbZXbcdiiihbcbWZcYaXY
dbeaYXbddccYUWWVbeZXaddhiijiecaWadXWWUbbdbYXafcbWUYWbbXZdfjjjiedaXddVZUW
ffdbdcddeefaWbaXdfbcfghjjkkjigfcedYaYYeefccccedfXZeYdcbghikkkkihfdfeXcZb
efddfeddfffdgggefffgijjkllllkjjfefdieeeeecdfdefedghegfgjkklmmmkjigfffhff
dedegfeeefddhhkkifegikkkkllkjkjedgkjheeeecefeeeddhiljfgiklklllkljfeimjhf
edghedehedehijnolgdeikkijkljjkjdcjmmjigdgfeeggdehiloledhlkjlljkljddlmmii
fgffggefehhghjoojhdejjiihkliiiidejnmhghgfedggeghghmojeeijiimlhijidfjnoih
llhgjiefinkiikkjjhghjjjijnnkjjighklkggkliefhegmkiilkjhhjkikpmkikjgiklkij
qrmijhfkqqpnliihkkkjklklnponkkkjkkhiilqqoghgenrpnkihklkkllnppmllkjlkhiln
ssrkffkssssrpoihilnnmmmoppponmmmojhiorssrlgdisssrplijmnmmopqqpnmmnnigkps
ttrqijrssstttrljjmpqpopqrrrqqpoqpkgmrttsrpjeprsttsqkkmrpprrrrrqqqrojiout
uutspottuuuuusplkloqqqrrrrrsrqrqojiptuutttklttuuuurmkmqqrrsrrsrrsqmjlqtu
vvvurruvvvvvutrljjnpssrrrrrrrsspmilqtvvvvursuvvvvusmjkpssssrrsrssokjnsuv
vvvtstuuvvvvvurplloqstssrrqrssspklnsuvvvvuttuuvvvvsqmlqsttrqrrssrommpuvv
wupppqpquvwwwvusqqrtuutrrooprutsprsuwwwvrppqpquvwwvtrrtuusronqrttsqrtvww
wupoppnquwwwvuutsssttsrqpmoprstsrstuvvwwroppnquwwvutssstsrqnnqrstssstuvv
wutsssrtvwwvttssqqqqqppponnooqrppqssuvwwurssrtuwvussrqrqppoonoppqqqqsstv
uuuuvvuuuuuussrrqqqqqpqqqqqqqqpqqqrrtuuuttvvuuuuutrrqqqqpqqqqqqpqqqqrrtu
ssssttssssssrsrrrrrrrrsssssssrrsrrrrsssssttttsssssrrrrsrsssssssrsrrsssss
rrrrrrrrrrrrssstttttuuuutttuuuuttttssrrrrrrrrrrrrrstttttuuuttuuuuttttsrr
tttttttttttttttttttttuuutttttttttssstttttttttttttttttttuuuuuuuuuuutttttt
yyyyyyyyyyyxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy
""".split()])

# ------------------------------------------------------------------- noise


def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((h ^ (h >> 15)) & 0xFFFFFF) / 0x1000000


def noise(p, scale, octaves=3, seed=0):
    """Smooth noise, about -1 to 1. scale is the size of the largest blotches."""
    total, norm, amp, q = 0.0, 0.0, 1.0, p / scale
    for o in range(octaves):
        i = np.floor(q).astype(np.int64)
        f = q - i
        f = f * f * (3 - 2 * f)
        value = 0.0
        for c in range(8):
            d = [(c >> k) & 1 for k in range(3)]
            w = np.prod([f[..., k] if d[k] else 1 - f[..., k] for k in range(3)], axis=0)
            value = value + w * _hash(i[..., 0] + d[0], i[..., 1] + d[1], i[..., 2] + d[2], seed + o)
        total, norm, amp, q = total + amp * (value * 2 - 1), norm + amp, amp * 0.5, q * 2.03 + 7.1
    return total / norm * 1.6


def cells(p, scale, seed=0):
    """Distance to the nearest scattered point, in units, a number for it, and
    the width of the seam towards the next point."""
    q = p / scale
    i = np.floor(q).astype(np.int64)
    best, second, who = np.full(q.shape[:-1], 9.0), np.full(q.shape[:-1], 9.0), np.zeros(q.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = (i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
                at = [n[k] + 0.15 + 0.7 * _hash(*n, seed + k) for k in range(3)]
                d = sum((q[..., k] - at[k]) ** 2 for k in range(3))
                near = d < best
                second = np.where(near, best, np.minimum(second, d))
                best, who = np.where(near, d, best), np.where(near, _hash(*n, seed + 5), who)
    return np.sqrt(best) * scale, who, (np.sqrt(second) - np.sqrt(best)) * scale / 2


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(h):
    return np.array([h >> 16, h >> 8 & 255, h & 255], float)


def over(base, color, k):
    k = np.clip(k, 0, 1)[..., None]
    return base * (1 - k) + (rgb(color) if isinstance(color, int) else color) * k


def turn(a, b):
    """Signed angle from b to a, in degrees."""
    return (a - b + 180) % 360 - 180


def cord(u, v, path, wrap):
    """Distance to a line through (u, v, width) points, and its width there."""
    best, wide = np.full(u.shape, 1e9), np.zeros(u.shape)
    for (a, b, w), (c, d, x) in zip(path, path[1:]):
        du = (u - a + wrap / 2) % wrap - wrap / 2
        e, f = c - a, d - b
        t = np.clip((du * e + (v - b) * f) / max(e * e + f * f, 1e-9), 0, 1)
        dist = np.hypot(du - t * e, v - b - t * f)
        near = dist < best
        best, wide = np.where(near, dist, best), np.where(near, w + (x - w) * t, wide)
    return best, wide


def vines(rng, starts, reach, wide, sway, fork=0.5):
    """Branching veins as lists of (u, v, width), from (u, v, direction)."""
    out = []
    for u, v, up in starts:
        long, w = reach * rng.uniform(0.65, 1.1), wide * rng.uniform(0.8, 1.15)
        n = max(4, int(long / 2.2))
        path, lean = [(u, v, w)], rng.uniform(-0.5, 0.5)
        for k in range(n):
            lean = 0.72 * lean + rng.normal(0, sway)
            u, v = u + 2.2 * lean, v + up * 2.2 * math.sqrt(max(0.1, 1 - min(0.9, lean * lean)))
            path.append((u, v, w * (1 - 0.78 * (k + 1) / n)))
            if 1 < k < n - 2 and rng.random() < fork:
                side, a, b, x = rng.choice((-1, 1)), u, v, path[-1][2] * 0.75
                twig = [(a, b, x)]
                for m in range(rng.integers(3, 6)):
                    a, b = a + side * rng.uniform(0.9, 1.9), b + up * rng.uniform(0.6, 1.7)
                    twig.append((a, b, x * (1 - (m + 1) / 6)))
                out.append(twig)
        out.append(path)
    return out


def relief(u, v, paths, wrap):
    """How strongly a net of cords covers each point: core and soft edge."""
    core, halo = np.zeros(u.shape), np.zeros(u.shape)
    for path in paths:
        d, w = cord(u, v, path, wrap)
        core = np.maximum(core, 1 - step(w * 0.55, w * 1.15, d))
        halo = np.maximum(halo, 1 - step(w, w * 2.6 + 0.4, d))
    return core, halo


# ------------------------------------------------------------------- body

# The bare outline, (radius, height), from the ground to the tip.
OUTLINE = [(29.5, 0), (29.5, 8), (29.5, 20), (29.8, 30), (30.2, 38), (30.0, 44), (28.8, 50), (26.9, 55), (23.6, 60), (20.0, 64.5), (16.0, 67.8), (11.0, 70.0), (5.5, 71.4), (0, 72)]
HORNS = [(104, 1.5), (22, 0.7), (222, 1.1), (340, 1.5), (285, 0.7), (160, 0.8)]
FOLDS = [(12, 1.0), (58, 0.75), (84, 1.0), (128, 0.8), (171, 1.0), (214, 0.8), (247, 1.0), (289, 0.7), (326, 0.95)]
# Holes below the crown: angle, height, half width, half height.
WINDOWS = [(84, 51.0, 4.4, 3.5), (2, 50.0, 2.7, 4.0), (-12, 45.5, 1.8, 3.0), (125, 51.0, 3.0, 4.3), (203, 50.5, 3.8, 3.3), (280, 51.5, 3.4, 3.8), (240, 46.5, 1.9, 2.4), (45, 52.0, 2.3, 2.0)]
BODY = (128, 72)

_o = np.array(OUTLINE, float)
_s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_o, axis=0).T))])
LONG = _s[-1]


def outline(s):
    r, z = (sum(np.interp(s + d, _s, _o[:, k]) for d in (-1.5, -0.5, 0.5, 1.5)) / 4 for k in (0, 1))
    # Averaging must not move the two ends.
    end = np.minimum(1, np.minimum(s, LONG - s) / 2)
    return np.interp(s, _s, _o[:, 0]) * (1 - end) + r * end, np.interp(s, _s, _o[:, 1]) * (1 - end) + z * end


def contain(r, z, angle):
    """Hold points inside the first model's body."""
    a = (angle / 5) % 72
    i, f = np.floor(a).astype(int) % 72, a - np.floor(a)
    for _ in range(8):
        far = np.hypot(r, z - 30)
        j = np.clip((np.degrees(np.arctan2(z - 30, r)) + 52.5) / 2.5, 0, len(ENVELOPE) - 1.001)
        k = np.floor(j).astype(int)
        lo, hi = (ENVELOPE[m, i] * (1 - f) + ENVELOPE[m, (i + 1) % 72] * f for m in (k, k + 1))
        keep = np.minimum(1, (lo + (hi - lo) * (j - k) - 0.19) / np.maximum(far, 1e-6))
        r, z = r * keep, np.where(z > 30, 30 + (z - 30) * keep, z)
    return r, z


def body(angle, s):
    """Points and paint of the tent at angles in degrees and lengths s."""
    rng = np.random.default_rng(11)
    r, z = outline(s)
    dr, dz = (outline(np.clip(s + 0.4, 0, LONG))[k] - outline(np.clip(s - 0.4, 0, LONG))[k] for k in (0, 1))
    size = np.maximum(np.hypot(dr, dz), 1e-6)
    out, up = dz / size, -dr / size
    a = np.radians(angle)
    p = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    arc = np.radians(angle) * 27

    # Deep folds divide the foot into buttresses. They close towards the crown.
    bend = angle + 9 * noise(p, 17, 2, 3)
    fold = np.zeros(s.shape)
    for at, deep in FOLDS:
        d = np.abs(turn(bend, at))
        fold = np.maximum(fold, deep * np.exp(-(d / (4.5 + 6.5 * step(32, 0, z))) ** 2))
    low = step(54, 12, z)
    swell, sponge = noise(p, 15, 2, 21), noise(p, 5, 3, 23)
    lift = -5.5 * fold * low + (2.6 * np.minimum(swell - 0.35, 0) + 0.8 * np.minimum(sponge, 0.3)) * step(0, 6, z) * (1 - 0.75 * step(46, 56, z))

    # The crown is a torn net of tissue over a bowl of bulbs. Its holes are
    # small and few below and wide above, where horns arch in to the tip.
    _, _, seam = cells(p * [1, 1, 0.8] + 1.6 * noise(p, 6, 2, 25)[..., None], 13.5, 29)
    web = 3.4 - 3.0 * step(50, 60, z) - 0.7 * swell
    ragged = 51.5 + 6.5 * noise(p, 13, 2, 5)
    inside = step(-0.35, 0.45, seam - np.maximum(web, 0.55)) * step(-1.2, 0.6, z - ragged)
    horn = np.zeros(s.shape)
    for at, strong in HORNS:
        d = np.abs(np.radians(turn(angle + 9 * noise(p, 8, 2, 8), at))) * np.maximum(r, 3)
        horn = np.maximum(horn, 1 - step(0.9 * strong, 2.3 * strong, d))
    horn = horn * step(48, 58, z)
    horn = np.maximum(horn, step(3.6, 2.2, r))
    inside = inside * (1 - horn)
    hole, lip = np.zeros(s.shape), np.zeros(s.shape)
    for at, high, w, h in WINDOWS:
        d = np.hypot(np.radians(turn(angle, at)) * np.maximum(r, 6) / w, (z - high) / h) + 0.22 * noise(p, 4, 2, 9)
        hole = np.maximum(hole, 1 - step(0.86, 1.0, d))
        lip = np.maximum(lip, np.exp(-((d - 1.13) / 0.16) ** 2))
    inside = np.maximum(inside, hole)
    crown = step(ragged - 6, ragged + 2, z) * (1 - inside)
    near, which, _ = cells(p * [1, 1, 0.9], 9.5, 31)
    small, *_ = cells(p, 4.4, 37)
    bulb = np.sqrt(np.clip(1 - (near / 7.2) ** 2, 0, 1))
    lift = lift * (1 - inside) + inside * (-5.0 + 3.8 * bulb + 0.35 * np.clip(1 - small / 2.4, 0, 1))
    rim = np.maximum(lip * (1 - inside), crown * step(2.0, 0.6, seam - np.maximum(web, 0.55) + 1.6) * 0.6)
    lift = lift + 0.9 * lip * (1 - inside) + 0.8 * crown + 1.8 * horn * (1 - inside)

    # Pores of three sizes, many of them sunk.
    skin = 1 - np.maximum(inside, 0.8 * horn)
    pore = np.zeros(s.shape)
    for scale, share, wide, seed in ((9.0, 0.7, 1.7, 41), (4.8, 0.6, 0.95, 43), (2.6, 0.5, 0.5, 47)):
        d, n, _ = cells(p + 0.7 * noise(p, 3, 2, seed + 1)[..., None], scale, seed)
        w = wide * (0.7 + 0.8 * ((n * 7.3) % 1))
        pore = np.maximum(pore, (n < share) * (1 - step(w * 0.6, w * 1.25, d)) * min(1, 0.55 + scale / 14))
    pore = pore * skin * step(1.5, 5, z)
    lift = lift - 1.8 * pore

    # Veins climb from between the eggs; thick roots curl round the foot.
    starts = [(math.radians(at + rng.uniform(-9, 9)) * 27, rng.uniform(0, 3), 1) for at, _ in FOLDS for _ in range(2)]
    vein, halo = relief(arc, s, vines(rng, starts, 40, 1.05, 0.34, 0.42), 27 * TAU)
    starts = [(math.radians(t) * 27, rng.uniform(1, 9), rng.choice((1, 1, -1))) for t in [6, 18, 27, 36, 44, 53, 62, 70] + list(rng.uniform(85, 355, 17))]
    root, shade = relief(arc, s, vines(rng, starts, 9, 1.05, 0.75, 0.2), 27 * TAU)
    foot = step(21, 13, z)
    vein, halo, root, shade = vein * skin, halo * skin, root * foot, shade * foot
    lift = lift + 0.75 * vein + 1.0 * root * (1 - 0.3 * vein)

    # Paint. Light and shadow come from the viewer; only creases darken here.
    mott, fine = noise(p, 11, 3, 61), noise(p, 2.2, 3, 67)
    c = np.broadcast_to(rgb(0xC4A160), s.shape + (3,)).copy()
    c = over(c, 0xEBDCAA, step(-0.2, 0.7, mott + 0.5 * swell) * 0.8)
    c = over(c, 0x97863A, step(-0.05, 0.8, noise(p, 15, 3, 71)) * 0.65)
    c = over(c, 0x8A5A30, step(0.0, 0.9, noise(p, 9, 3, 73) + 0.3 * step(30, 5, z)) * 0.6)
    pale = np.exp(-(turn(angle, 100) / 34) ** 2) * step(6, 14, z) * step(46, 30, z)
    c = over(c, 0xF3E8C0, pale * 0.55)
    c = over(c, 0xFAF2D2, step(0.0, 0.7, fine + 0.4 * sponge) * 0.8)
    c = over(c, 0x5E3E20, step(0.1, 0.8, -fine - 0.5 * sponge) * 0.7)
    fibre = noise(np.stack([arc * 1.0, s * 0.13, z * 0], -1), 1.7, 2, 79)
    c = over(c, 0x5E3A22, step(0.1, 0.7, fibre) * step(18, 5, z) * 0.55)
    c = over(c, 0x8A6034, crown * (0.2 + 0.45 * step(-0.2, 0.6, mott)))
    c = over(c, 0x3A1C14, np.clip(fold * low * 1.15 - 0.12, 0, 0.86) * step(30, 9, z))
    c = over(c, 0x33160F, step(5, 0, z) * 0.6)
    c = over(c, 0x4A2416, halo * 0.55)
    c = over(c, 0x8E2F20, vein * 0.95)
    c = over(c, 0xC4603A, vein * step(0.0, 0.8, fine) * 0.6)
    c = over(c, 0x2A100C, shade * 0.75)
    c = over(c, over(np.broadcast_to(rgb(0xB9582A), c.shape), 0xE39A54, step(-0.1, 0.6, fine)), root * 0.95)
    c = over(c, 0x1C0D08, pore * 0.92)
    c = over(c, 0x4C2016, rim * 0.85)
    c = over(c, 0xB88450, rim * step(0.2, 0.7, fine) * 0.6)
    bone = over(np.broadcast_to(rgb(0x5A2A1E), c.shape), 0xB07A48, step(-0.1, 0.7, fine) * 0.8)
    c = over(c, bone, horn * (1 - inside) * 0.85)
    flesh = over(np.broadcast_to(rgb(0xE08CCB), c.shape), 0xF6C6EC, step(0.72, 0.98, bulb + 0.12 * fine))
    flesh = over(flesh, 0xB85AA0, step(0.45, 1.0, which + 0.3 * mott) * 0.45)
    flesh = over(flesh, 0x7A2C66, step(0.62, 0.3, bulb))
    flesh = over(flesh, 0x2C0C20, step(0.42, 0.05, bulb))
    flesh = over(flesh, 0x5A1C48, (small < 0.7) * 0.7)
    c = over(c, flesh, inside)

    r, z = r + lift * out, z + lift * up
    r, z = contain(np.maximum(r, 0), np.where(s <= 0, 0, np.maximum(z, 0)), angle)
    return np.stack([r * np.cos(a), r * np.sin(a), z], -1), c


# ------------------------------------------------------------------- eggs

# Where each egg stands (x, y), then the first model's radius and height. Its
# neighbours, and so the gaps between them, stay as they were. What follows is
# read from the sprite: width and height in the old shape, where its pale
# flank faces (degrees on the map, 45 is towards the camera), how much of it is
# pale, a yellow-green tint, and a pale foot. Eggs 8 to 10 stand behind the
# tent, where the sprite shows little or nothing; they borrow another's skin.
EGGS = [
    (53.0, 8.4, 11.12, 25.4, 0.97, 0.98, 88, 0.42, 0.2, 0.2),
    (42.0, 29.1, 10.50, 24.0, 0.94, 0.95, 100, 0.50, 0.7, 0.0),
    (25.3, 44.6, 11.55, 26.4, 0.97, 0.97, 80, 0.62, 0.5, 0.1),
    (3.5, 51.4, 11.42, 26.1, 0.98, 1.00, 95, 0.74, 0.8, 0.8),
    (-19.8, 49.4, 9.75, 22.3, 0.98, 0.99, 85, 0.80, 0.5, 0.9),
    (-38.5, 35.2, 11.12, 25.4, 0.98, 1.00, 105, 0.72, 0.6, 0.3),
    (-50.9, 15.3, 9.65, 22.1, 0.97, 0.97, 118, 0.55, 0.4, 0.2),
    (-51.7, -8.2, 10.05, 23.0, 0.97, 0.98, 230, 0.5, 0, 0),
    (-42.6, -29.5, 10.32, 23.6, 0.98, 1.00, 215, 0.5, 0, 0),
    (-26.6, -46.9, 9.73, 22.2, 0.97, 0.98, 290, 0.5, 0, 0),
    (-3.5, -52.6, 10.25, 23.4, 0.98, 1.00, 92, 0.60, 0.7, 0.1),
    (19.5, -48.6, 11.26, 25.7, 0.98, 1.00, 90, 0.76, 0.6, 0.7),
    (39.7, -36.3, 9.61, 21.9, 0.97, 0.97, 98, 0.45, 0.2, 0.8),
    (51.3, -15.4, 12.08, 27.6, 0.97, 0.98, 95, 0.48, 0.3, 0.5),
]
SHARED = {7: 5, 8: 2, 9: 10}
OLD_EGG = ([0, 0.03, 0.117, 0.25, 0.413, 0.587, 0.75, 0.883, 0.97, 1], [0, 0.389, 0.713, 0.924, 1, 0.946, 0.787, 0.557, 0.287, 0])
NEW_EGG = ([0, 0.03, 0.117, 0.25, 0.413, 0.587, 0.75, 0.883, 0.97, 1], [0, 0.389, 0.713, 0.924, 1, 0.94, 0.755, 0.50, 0.235, 0])
EGG = (28, 13)
EGG_CELL = (5, 12)
# Rows stand closer together at the round ends.
EGG_ROWS = np.array([0, 0.02, 0.07, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.74, 0.83, 0.91, 0.97, 1])


def egg(n, angle, t, skin=None):
    """Points and paint of egg n at angles in degrees and heights 0 to 1."""
    x, y, r, h, wide, tall, *_ = EGGS[n]
    k = SHARED.get(n, n)
    *_, face, pale, green, light = EGGS[k]
    angle = np.asarray(angle, float)
    paint = angle - (EGGS[n][6] - face if k != n else 0)
    a, b = np.radians(angle), np.radians(paint)
    ring = np.interp(t, *NEW_EGG)
    q = np.stack([ring * r * np.cos(b), ring * r * np.sin(b), t * h * 0.95], -1) + 100 * k
    lump = 0.05 * noise(q, 8, 2, 101) - 0.02
    rng = np.random.default_rng(200 + k)
    arc, high = b * r * 0.9, t * h * 1.15
    starts = [(rng.uniform(0, TAU) * r * 0.9, rng.uniform(0, 3), 1) for _ in range(6)] + [(rng.uniform(0, TAU) * r * 0.9, h * rng.uniform(0.85, 1.0), -1) for _ in range(5)]
    vein, halo = relief(arc, high, vines(rng, starts, h * 0.75, 0.62, 0.5, 0.45), TAU * r * 0.9)
    pore = np.zeros(t.shape)
    for scale, share, w, seed in ((4.4, 0.5, 0.62, 111), (2.3, 0.45, 0.4, 113)):
        d, i, _ = cells(q, scale, seed)
        pore = np.maximum(pore, (i < share) * (1 - step(w * 0.6, w * 1.3, d)))
    pore = pore * (1 - vein)

    mott, fine = noise(q, 6, 3, 121), noise(q, 1.5, 3, 127)
    # The pale flank fades into crust round the back and over the top.
    flank = 0.5 + 0.5 * np.cos(np.radians(turn(paint, face)))
    show = flank * 1.0 + 0.75 * pale - 0.6 * step(0.5, 1.0, t) + 0.42 * mott + 0.45 * fine
    show = np.maximum(step(0.35, 1.25, show), 0.5 * step(0.1, 0.95, mott + 0.5 * fine))
    c = np.broadcast_to(rgb(0x7C3426), t.shape + (3,)).copy()
    c = over(c, 0xA2523A, step(0.0, 0.7, fine) * 0.7)
    c = over(c, 0x4E1A16, step(0.0, 0.8, -mott + 0.5 * step(0.6, 1, t)) * 0.75)
    meat = over(np.broadcast_to(rgb(0xC9AC7C), c.shape), 0xEFE0BC, step(0.0, 0.6, fine))
    meat = over(meat, 0xB0A048, green * step(-0.1, 0.7, noise(q, 5, 2, 131) + 0.6 * step(0.3, 0.75, t)) * 0.9)
    meat = over(meat, 0xE8B49C, light * step(0.45, 0.15, t) * 0.7)
    c = over(c, meat, show * 0.95)
    c = over(c, 0x5A241A, step(0.25, 0.8, -fine) * 0.5)
    c = over(c, 0x3A1210, halo * 0.6)
    c = over(c, 0x9C3226, vein * 0.95)
    c = over(c, 0xD0705A, vein * step(0.1, 0.8, fine) * 0.6)
    c = over(c, 0x1E0C0A, pore * 0.85)
    c = over(c, 0x240E0A, step(0.12, 0.0, t) * 0.75)

    limit = np.interp(t * tall, *OLD_EGG) * r * 0.975
    out = np.minimum(ring * r * wide * (1 + lump) + (0.4 * vein - 0.35 * pore) * step(0, 0.1, t) * step(1, 0.9, t), limit)
    out = np.where((t <= 0) | (t >= 1), 0, out)
    return np.stack([x + out * np.cos(a), y + out * np.sin(a), np.maximum(0.02, t * h * tall)], -1), c


# ------------------------------------------------------------------ roots

# Distance from the middle, sideways turn, height and radius of the roots that
# tie the tent to its eggs. Each second one is the mirror of its neighbour.
ROOT = [(28.0, 0.0, 11.4, 2.2), (30.1, -1.8, 10.1, 2.03), (33.2, -3.7, 8.3, 1.87), (36.0, -4.1, 6.5, 1.69), (38.1, -2.0, 4.9, 1.6), (40.1, 1.0, 3.3, 1.5), (42.0, 2.8, 2.0, 1.39), (43.9, 2.3, 1.3, 1.2), (45.7, 1.0, 1.0, 1.0), (46.6, 0.3, 0.8, 0.7)]
ROOTS = (6, 9)
KINDS = 4


def root(n, side, row):
    turn_, first = (1, 2.1) if n % 2 == 0 else (-1, 16.4)
    at = first + (n // 2) * 360 / 14
    line = np.array([(d * math.cos(math.radians(at + turn_ * w)), d * math.sin(math.radians(at + turn_ * w)), z) for d, w, z, _ in ROOT])
    along = np.gradient(line, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    flat = np.cross(along, (0, 0, 1.0))
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    high = np.cross(flat, along)
    a = side / ROOTS[0] * TAU
    # The first model's roots had five flat sides; stay inside those.
    wide = np.where((row == 0) | (row > 6), 0.6, 0.7) * np.array(ROOT)[row, 3]
    p = line[row] + wide[..., None] * (np.cos(a)[..., None] * flat[row] + np.sin(a)[..., None] * high[row])
    p[..., 2] = np.maximum(p[..., 2], 0.05)
    return p


def bark(kind, u, v):
    """Paint of a root, u round it and v along it, both 0 to 1."""
    q = np.stack([np.cos(u * TAU) * 1.6, np.sin(u * TAU) * 1.6, v * 24], -1) + 50 * kind
    fine, long = noise(q, 1.6, 3, 141), noise(q * [1, 1, 0.16], 1.0, 2, 143)
    c = np.broadcast_to(rgb((0xA8854E, 0xB9602E, 0x8E3A24, 0xC0A468)[kind]), u.shape + (3,)).copy()
    c = over(c, 0xEAD29A, step(0.1, 0.8, fine) * 0.6)
    c = over(c, 0x4A2014, step(0.0, 0.7, long) * 0.8)
    c = over(c, 0x2A110B, 0.6 * step(0.12, 0.0, v) + 0.45 * step(0.8, 1.0, v))
    return over(c, 0x34160E, 0.55 * step(-0.2, -0.9, np.sin(u * TAU)))


# ---------------------------------------------------------------- assembly

image = np.zeros((SIZE, SIZE, 3))
points, corners, wraps = [], [], []


def patch(left, top, wide, high, paint):
    """Fill a rectangle of the sheet from paint(u, v), 0 to 1 at texel centers."""
    u, v = np.meshgrid((np.arange(wide) + 0.5) / wide, (np.arange(high) + 0.5) / high)
    image[top:top + high, left:left + wide] = paint(u, v)


def sheet(grid, left, top, cell, flip=False):
    """Join a grid of points, foot first and running from x towards y. Each
    quad covers whole texels, and its two triangles stay together."""
    rows, cols = grid.shape[0] - 1, grid.shape[1] - 1
    base = len(points)
    points.extend(grid.reshape(-1, 3).tolist())
    at = lambda j, i: base + j * (cols + 1) + i
    uv = lambda j, i: ((left + i * cell[0]) / SIZE, 1 - (top + j * cell[1]) / SIZE)
    for j in range(rows):
        for i in range(cols):
            quad = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            # The map's axes are left-handed, so an outer face turns clockwise.
            if not flip:
                quad = [quad[0], *quad[:0:-1]]
            for tri in ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])):
                a, b, c = (np.array(points[at(*k)]) for k in tri)
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-7:
                    continue
                corners.append([at(*k) for k in tri])
                wraps.append([uv(*k) for k in tri])


def build():
    # Body: 4 x 4 texels to a quad.
    n, m = BODY
    patch(0, 0, 4 * n, 4 * m, lambda u, v: body(u * 360, v * LONG)[1])
    a, s = np.meshgrid(np.arange(n + 1) * 360 / n, np.arange(m + 1) * LONG / m)
    grid, _ = body(a, s)
    grid[:, -1] = grid[:, 0]
    grid[-1] = (0, 0, grid[-1, :, 2].mean())
    sheet(grid, 0, 0, (4, 4))
    # Eggs: 5 x 12 texels to a quad, a skin of its own for each egg in sight.
    n, m = EGG
    own = [k for k in range(len(EGGS)) if k not in SHARED]
    place = {k: (i % 7 * EGG_CELL[0] * n, 4 * BODY[1] + i // 7 * EGG_CELL[1] * m) for i, k in enumerate(own)}
    for k in own:
        patch(*place[k], EGG_CELL[0] * n, EGG_CELL[1] * m, lambda u, v: egg(k, u * 360, np.interp(v * m, np.arange(m + 1), EGG_ROWS))[1])
    for k in range(len(EGGS)):
        turned = EGGS[k][6] - EGGS[SHARED[k]][6] if k in SHARED else 0
        a, t = np.meshgrid(np.arange(n + 1) * 360 / n + turned, EGG_ROWS)
        grid, _ = egg(k, a, t)
        grid[:, -1] = grid[:, 0]
        sheet(grid, *place[SHARED.get(k, k)], EGG_CELL)
    # Roots: four kinds of bark, 4 x 4 texels to a quad.
    n, m = ROOTS
    top = 4 * BODY[1] + 2 * EGG_CELL[1] * EGG[1]
    for k in range(KINDS):
        patch(k * 4 * n, top, 4 * n, 4 * m, lambda u, v: bark(k, u, v))
    for k in range(2 * len(EGGS)):
        side, row = np.meshgrid(np.arange(n + 1), np.arange(m + 1))
        sheet(root(k, side.astype(float), row), (k * 3 + k // 4) % KINDS * 4 * n, top, (4, 4), True)


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    picture = bpy.data.images.new("paint", SIZE, SIZE, alpha=False)
    pixels = np.ones((SIZE, SIZE, 4), np.float32)
    pixels[..., :3] = np.round(np.clip(image[::-1], 0, 255)) / 255
    picture.pixels.foreach_set(pixels.ravel())
    picture.pack()
    flesh = bpy.data.materials.new("flesh")
    nodes = flesh.node_tree
    shader = next(k for k in nodes.nodes if k.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = 0.7
    paint = nodes.nodes.new("ShaderNodeTexImage")
    paint.image = picture
    nodes.links.new(paint.outputs["Color"], shader.inputs["Base Color"])
    mesh = bpy.data.meshes.new("organic")
    # Blender's y runs against the map's.
    mesh.from_pydata([(x, -y, z) for x, y, z in points], [], corners)
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array(wraps, np.float32).ravel())
    mesh.materials.append(flesh)
    node = bpy.data.objects.new("organic", mesh)
    node.location = (507, -64, 0)
    bpy.context.scene.collection.objects.link(node)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_normals=False, export_image_format="AUTO")
    print(f"organic: {len(corners)} triangles, {OUT.stat().st_size} bytes")


build()
export()
