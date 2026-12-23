"""Finishes and small goods shared by the shop props.

Goods are drawn in map measure, as the Ground viewer holds them: x and y in
voxels with +y towards the viewer, heights in twentieths of a floor. `begin`
turns that into Blender axes and true lengths. A good stands on z=0 at the
origin and faces +y. The tables stand in rows, so each good spends its few
triangles on its outline.
"""

from contextlib import contextmanager

from kit import *

T = 32.66 / 20  # true height of one map step

# Colours of the original palette, by number.
INKS = {
    13: 0x08824D, 14: 0x185151, 18: 0xE7E3B6, 19: 0xCFBAA6, 24: 0x8A9AA2, 30: 0x79829E, 37: 0x6D6969, 42: 0x596161, 59: 0x495141,
    66: 0x453420, 70: 0x283030, 72: 0x383838, 78: 0x1C1810, 83: 0x304541, 84: 0x0C3C28, 86: 0x140820, 88: 0x410804, 89: 0x7D3C20,
    90: 0x924134, 94: 0xBAA28A, 95: 0xDBB68E, 96: 0xCFE361, 98: 0x8AAEDB, 99: 0x758ECF, 100: 0x4D8ADB, 102: 0x59829A, 103: 0x418A71,
    104: 0x206171, 105: 0x305D92, 107: 0x007969, 109: 0xA682BA, 110: 0x82CBFF, 111: 0x3851EF, 113: 0xC7928A, 114: 0xBE8651, 116: 0x8A654D, 117: 0x866138,
    118: 0x71593C, 119: 0x61513C, 120: 0xDBC7B6, 121: 0xB6B2AE, 122: 0x9EA69E, 123: 0x8A968E, 124: 0x828E82, 126: 0x657565, 128: 0x495D55,
    132: 0x383830, 134: 0x282020, 135: 0x201818, 137: 0xE7E38A, 140: 0x8A9E24, 151: 0x0C9E38, 152: 0x349251, 153: 0x008A30, 154: 0x18714D,
    155: 0x206D08, 158: 0xE7CF5D, 159: 0xCBAA2C, 161: 0xC37528, 162: 0xBA6128, 163: 0x9E180C, 165: 0x651818, 167: 0x412414, 168: 0x301810,
    169: 0xCFAA5D, 170: 0xBA9669, 171: 0xA68A71, 172: 0xA67961, 173: 0x967159, 174: 0x966949, 176: 0x8A5D20, 186: 0xDF8ABE, 187: 0xDF75BA,
    199: 0x456DCF, 200: 0x2861D3, 203: 0x79551C, 204: 0x0C1879, 206: 0x382C41, 207: 0x101C41, 213: 0xF3AA55, 216: 0xCB1C0C, 219: 0xA26D82,
    220: 0x929292, 224: 0x65C3AA, 225: 0x38AA9A, 226: 0x2C828E, 230: 0xEFEFEF, 231: 0xDBDFE7, 232: 0xD7D7DB, 233: 0xC7CBC7, 234: 0xB6B6B6,
    236: 0x969696, 238: 0x717171, 239: 0x616569, 240: 0x515555, 241: 0x414141, 243: 0x202020, 244: 0x101010, 249: 0xC78A20,
}
# finish: (slot, roughness, metal)
FINISH = {"glaze": ("paint", 0.24, 0.0), "gold": ("trim", 0.30, 0.85), "steel": ("trim", 0.34, 0.8), "wood": ("paint", 0.48, 0.0), "cloth": ("suit", 0.85, 0.0),
          "leaf": ("paint", 0.62, 0.0), "plastic": ("dark", 0.40, 0.0), "stone": ("paint", 0.66, 0.0), "lacquer": ("paint", 0.34, 0.0)}
USUAL = {**dict.fromkeys((169, 249, 159), "gold"), **dict.fromkeys((232, 234, 236, 238, 239), "steel"),
         **dict.fromkeys((176, 116, 118, 161, 170, 173, 174, 203, 89), "wood"), **dict.fromkeys((163, 165, 107), "cloth"),
         **dict.fromkeys((154, 152, 13, 84, 155, 151, 128), "leaf"), **dict.fromkeys((66, 241, 243, 244), "plastic"),
         **dict.fromkeys((172, 126, 124), "stone")}


def ink(number, finish=None, group=None):
    """The material of a palette colour, made on first use. `finished` later
    joins all materials of a group, because their looks are in one atlas."""
    finish = finish or USUAL.get(number, "glaze")
    slot, rough, metal = FINISH[finish]
    name = f"{ink.model}.{group or ink.group}.{number}-{finish}.{slot}"
    if name not in PAINT:
        color = INKS[number]
        shade = sum(int(((color >> s) & 255) * 0.86) << s for s in (16, 8, 0))
        material(name, color, rough, metal, vary=(shade, 0.35, 0.1), bevel=0.12)
    return name


def begin(model, group="goods", size=(24, 24)):
    """size is the whole footprint; its middle becomes the origin."""
    ink.model, ink.group, ink.size = model, group, size
    m = Mesh(model)
    m.xf = Matrix.Diagonal((1, -1, T, 1))
    m.mirror = True  # the map's y runs the other way, so faces turn round
    return m


@contextmanager
def framed(m, matrix):
    """Draw in another frame. A mirrored one turns the faces round."""
    base, turned_ = m.xf.copy(), m.mirror
    m.xf = base @ matrix
    m.mirror = m.xf.determinant() < 0
    yield
    m.xf, m.mirror = base, turned_


def wall(across, out, at=(0, 0, 0)):
    """A frame for work on an upright face: across, up in true lengths, and out.
    across and out are directions on the map."""
    (a, b), (c, d), (x, y, z) = across, out, at
    return Matrix(((a, 0, c, x), (b, 0, d, y), (0, 1 / T, 0, z), (0, 0, 0, 1)))


TRUE = Matrix.Diagonal((1, 1, 1 / T, 1))  # heights in true lengths


@contextmanager
def stood(m, x, y, z=0, turn=0, size=1):
    """Draw at a place on the map, turned and scaled about z."""
    base = m.xf.copy()
    m.xf = base @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(size, 4)
    yield
    m.xf = base


def finished(m, size=512, floors=1):
    """Bake one atlas, then keep a single material for each group."""
    ob = m.object()
    bake([ob], size, occlusion=2.0, margin=3)
    me, first, index = ob.data, {}, []
    for mat in me.materials:
        group = mat.name.split(".")[1]
        first.setdefault(group, mat)
        index.append(list(first).index(group))
    faces = [index[p.material_index] for p in me.polygons]
    me.materials.clear()
    for group, mat in first.items():
        mat.name = f"{ink.model}.{group}.paint"
        me.materials.append(mat)
    me.polygons.foreach_set("material_index", faces)
    lo, hi = ([f(v.co[k] for v in me.vertices) for k in range(3)] for f in (min, max))
    print("SIZE", ink.model, [round(v, 2) for v in lo], [round(v, 2) for v in hi])
    if any(max(-lo[k], hi[k]) > ink.size[k] / 2 + 1e-3 for k in (0, 1)) or hi[2] > 32.66 * floors or lo[2] < -1e-3:
        raise ValueError(f"{ink.model} leaves its tiles")
    return ob


# ----------------------------------------------------------------- shapes


def per(mat):
    return mat if callable(mat) else lambda i: mat


def turned(m, profile, mat, sides=10, at=(0, 0)):
    """Turn [(radius, height), ...] upwards; steep bends become crisp edges."""
    mat, rows = per(mat), []
    way = lambda a, b: math.atan2((b[1] - a[1]) * T, b[0] - a[0])
    for i, (r, z) in enumerate(profile):
        rows.append((z, r, mat(min(i, len(profile) - 2))))
        if 0 < i < len(profile) - 1:
            bend = abs(way(profile[i - 1], profile[i]) - way(profile[i], profile[i + 1]))
            if min(bend, TAU - bend) > 0.75 or mat(i) != mat(i - 1):
                rows.append(rows[-1])
    m.lathe(rows, mat(0), axis="z", at=(*at, 0), sides=sides, caps=False, flow=1)


def skin(m, rings, mat, smooth=True, caps=(True, True)):
    """Join rings that run anticlockwise seen from above."""
    rows = [[m.v(p) for p in r] for r in rings]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        m.grid([a, b], per(mat)(i), wrap=True, smooth=smooth)
    if caps[0]:
        m.cap(rows[0], per(mat)(0), flip=True)
    if caps[1]:
        m.cap(rows[-1], per(mat)(len(rows) - 2))


def oblong(x, y, X, Y, z):
    return [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z)]


def block(m, x, y, X, Y, z, Z, mat, under=False):
    skin(m, [oblong(x, y, X, Y, z), oblong(x, y, X, Y, Z)], mat, smooth=False, caps=(under, True))


def bar(m, path, radius, mat, sides=5, caps=True):
    """A round bar; the radius is a true length and may vary by point."""
    base, last = m.xf.copy(), len(path) - 1
    m.xf = base @ Matrix.Diagonal((1, 1, 1 / T, 1))
    r = radius if isinstance(radius, (int, float)) else lambda t: radius[round(t * last)]
    m.tube([(x, y, z * T) for x, y, z in path], r, mat, sides=sides, caps=caps)
    m.xf = base


def leaf(m, points, mat):
    """A thin sheet with both sides."""
    m.f([m.v(p) for p in points], mat, False)
    m.f([m.v(p) for p in points[::-1]], mat, False)


def round_(n, r, at=(0, 0), z=0, start=0.0):
    return [(at[0] + r * cos(start + i * TAU / n), at[1] + r * sin(start + i * TAU / n), z) for i in range(n)]


def plate(m, outline, lo, hi, face, side=None, back=True):
    """A flat shape of any outline, standing out from lo to hi."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
        outline = outline[::-1]
    low, high = ([(u, v, d) for u, v in outline] for d in (lo, hi))
    skin(m, [low, high], side or face, smooth=False, caps=(back, False))
    m.f([m.v(p) for p in high], face, False)


def stroke(m, path, t, lo, hi, face, side=None, back=False):
    """A flat bar of width t along a path, mitred at the corners. A path that
    ends where it starts is closed."""
    side, pts = side or face, [Vector(p) for p in path]
    closed = (pts[0] - pts[-1]).length < 1e-6
    if closed:
        pts.pop()
    n, ways = len(pts), []
    for i in range(n if closed else n - 1):
        ways.append((pts[(i + 1) % n] - pts[i]).normalized())
    if not closed:
        pts[0], pts[-1] = pts[0] - ways[0] * t / 2, pts[-1] + ways[-1] * t / 2
    left, right = [], []
    for i, p in enumerate(pts):
        a, b = (ways[i - 1], ways[i]) if closed else (ways[max(0, i - 1)], ways[min(i, n - 2)])
        a, b = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        mitre = (a + b) / max(0.5, 1 + a.dot(b)) * t / 2
        left.append(p + mitre)
        right.append(p - mitre)
    quad = lambda mat, *corners: m.f([m.v((c.x, c.y, d)) for c, d in corners], mat, False)
    for i in range(len(ways)):
        a, b, c, d = right[i], right[(i + 1) % n], left[(i + 1) % n], left[i]
        quad(face, (a, hi), (b, hi), (c, hi), (d, hi))
        quad(side, (d, hi), (c, hi), (c, lo), (d, lo))
        quad(side, (a, lo), (b, lo), (b, hi), (a, hi))
        if back:
            quad(side, (d, lo), (c, lo), (b, lo), (a, lo))
    if not closed:
        quad(side, (right[0], lo), (right[0], hi), (left[0], hi), (left[0], lo))
        quad(side, (right[-1], lo), (left[-1], lo), (left[-1], hi), (right[-1], hi))


def limb(m, knots, rings, mat, sides=10, caps=(True, True)):
    """A smooth limb through (x, y, height, radius), with rings at even steps."""
    n = len(knots) - 1
    fine = [curve([(i, *k) for i, k in enumerate(knots)], n * j / 80) for j in range(81)]
    run = [0]
    for a, b in zip(fine, fine[1:]):
        run.append(run[-1] + math.dist((a[0], a[1], a[2] * T), (b[0], b[1], b[2] * T)) + abs(b[3] - a[3]))
    path = []
    for j in range(rings):
        want = run[-1] * j / (rings - 1)
        i = min(79, next((i for i in range(80) if run[i + 1] >= want - 1e-9), 79))
        t = (want - run[i]) / max(1e-9, run[i + 1] - run[i])
        path.append([lerp(a, b, t) for a, b in zip(fine[i], fine[i + 1])])
    # Rounded ends: a last small ring just past the tip.
    for end, near, on in ((0, 1, caps[0]), (-1, -2, caps[1])):
        if on:
            a, b = path[end], path[near]
            d = Vector((a[0] - b[0], a[1] - b[1], (a[2] - b[2]) * T)).normalized() * a[3] * 0.6
            tip = [a[0] + d.x, a[1] + d.y, a[2] + d.z / T, a[3] * 0.45]
            path = [tip, *path] if end == 0 else [*path, tip]
    bar(m, [p[:3] for p in path], [p[3] for p in path], mat, sides)


# ------------------------------------------------------------------ goods


def gift_box(m, w=3.1, d=3.1, h=3.6, body=216, lid=161):
    block(m, 0.15 - w, 0.15 - d, w - 0.15, d - 0.15, 0, h - 1.05, ink(body, "lacquer"))
    block(m, -w, -d, w, d, h - 1.1, h, ink(lid, "lacquer"), under=True)


def casket(m, w=3.6, d=2.6, h=1.9, wood=176, lining=163, gems=True):
    """Open, with its lid leaning back on the hinge."""
    wood, lining = ink(wood, "wood"), ink(lining, "cloth")
    ring = lambda e, z: oblong(e - w, e - d, w - e, d - e, z)
    skin(m, [ring(0, 0), ring(0, h), ring(0.45, h)], wood, smooth=False, caps=(False, False))
    skin(m, [ring(0.45, h), ring(0.6, 0.7)], lining, smooth=False, caps=(False, True))
    if gems:
        m.ball((0, 0, 0.5), (w * 0.8, d * 0.74, 1.1), ink(169), sides=8, rings=4)
    lean = lambda x, o, z: (x, o - d + 0.35 - z * 0.42, h + z)
    plate = lambda e, o: [lean(e - w, o, e / T), lean(w - e, o, e / T), lean(w - e, o, 3.6 - e / T), lean(e - w, o, 3.6 - e / T)]
    rings = [plate(e, o)[::-1] for e, o in ((0, -0.45), (0, 0), (0.45, 0), (0.6, -0.2))]
    skin(m, rings, lambda i: lining if i == 2 else wood, smooth=False, caps=(True, True))


def chest(m):
    """Round-topped, with brass bands."""
    red, brass = ink(163, "lacquer"), ink(249)
    top = [(2.9, 0), (2.9, 3.4), (2.5, 4.6), (1.4, 5.5), (0, 5.8), (-1.4, 5.5), (-2.5, 4.6), (-2.9, 3.4), (-2.9, 0)]
    arch = lambda x, e=0.0: [(x, y * (1 + e / 3), z * (1 + e / 6)) for y, z in top]
    skin(m, [arch(-4), arch(4)], red, smooth=False)
    for x in (-4.1, -1.6, 0.8, 3.3):
        skin(m, [arch(x, 0.12), arch(x + 0.8, 0.12)], brass, smooth=False)
    block(m, -4.14, -3.04, 4.14, 3.04, 3.1, 3.6, brass, under=True)
    block(m, -4.14, -3.04, 4.14, 3.04, 0, 0.5, brass)
    block(m, -0.6, 3, 0.6, 3.35, 2.5, 3.9, ink(169), under=True)


def vase(m, body=105, band=230, r=1.6, h=4, flare=0.8):
    a, b = ink(body), ink(band)
    turned(m, [(r * 0.6, 0), (r, h * 0.32), (r * 0.9, h * 0.55), (r * 0.47, h * 0.8), (r * flare, h), (0, h * 0.85)],
           lambda i: b if i in (1, 3) else a, 8)


def urn(m, body=126, lip=124, r=2.6, h=8):
    a, b = ink(body), ink(lip)
    turned(m, [(r * 0.62, 0), (r * 0.8, h * 0.2), (r, h * 0.42), (r * 0.86, h * 0.58), (r * 0.48, h * 0.76), (r * 0.88, h), (0, h * 0.85)],
           lambda i: b if i > 4 else a, 10 if h > 8 else 8)


def bottle(m, body=230, cap=169, r=0.75, h=3.4):
    turned(m, [(r, 0), (r, h * 0.55), (r * 0.4, h * 0.75), (r * 0.6, h * 0.8), (r * 0.6, h * 0.97), (0, h)], lambda i: ink(cap) if i > 1 else ink(body), 6)


def figure(m, dress=99, body=230, h=4.4, arm=1):
    """A porcelain lady: a skirt, a bust, arms and a head."""
    s, dress, body = h / 4.4, ink(dress), ink(body)
    turned(m, [(1.05 * s, 0), (0.95 * s, 0.5 * s), (0.42 * s, 2.3 * s), (0.62 * s, 2.9 * s), (0.2 * s, 3.4 * s)], lambda i: dress if i < 2 else body, 6)
    m.ball((0, 0, 3.85 * s), (0.56 * s, 0.56 * s, 0.44 * s), body, sides=6, rings=3)
    for t in (-1, 1):
        up = t == arm
        bar(m, [(t * 0.5 * s, 0, 3 * s), (t * 1.25 * s, 0.25 * s, (3.3 if up else 2.4) * s), (t * (1.5 if up else 0.7) * s, 0.6 * s, (4.1 if up else 2) * s)], 0.17, body, 3, caps=False)


def candle(m, h=8, r=0.9, wax=216, holder=241, ribs=False):
    shaft = ribbed(m, holder, 234, holder, 7) if ribs else ink(holder)
    turned(m, [(r * 1.6, 0), (r, 0.6), (r, h * 0.62), (r * 1.3, h * 0.67), (0, h * 0.7)], lambda i: shaft if i == 1 else ink(holder), 7)
    turned(m, [(r * 0.9, h * 0.69), (r * 0.9, h * 0.9), (0, h)], ink(wax), 6)


def bird(m, back=165, front=230):
    """A thrush on a twist of branch."""
    back, front = ink(back, "glaze"), ink(front)
    turned(m, [(1, 0), (0.9, 0.35), (0.25, 0.6), (0.25, 1.2)], ink(118), 6)
    rows = [round_(6, r, (0, y), z) for z, r, y in ((1, 0.3, 0), (1.6, 0.9, 0.1), (2.6, 1, 0.15), (3.5, 0.5, 0.45))]
    ids = [[m.v(p) for p in row] for row in rows]
    for a, b in zip(ids, ids[1:]):
        for i in range(6):
            j = (i + 1) % 6
            m.f([a[i], a[j], b[j], b[i]], front if i < 3 else back)
    m.ball((0, 0.6, 3.7), (0.65, 0.7, 0.48), back, sides=6, rings=3)
    bar(m, [(0, 1.15, 3.65), (0, 1.8, 3.6)], [0.18, 0.02], ink(249), 4, caps=False)
    leaf(m, [(-0.4, -0.4, 1.7), (0.4, -0.4, 1.7), (0.3, -1.6, 0.7), (-0.3, -1.6, 0.7)], back)


def beast(m, body=249):
    """A four-legged ornament."""
    body = ink(body)
    bar(m, [(-1.9, 0, 2), (-1.4, 0, 2), (1.1, 0, 2), (1.7, 0, 2.1)], [0.4, 0.82, 0.85, 0.5], body, 6)
    for x in (-1.4, 1.2):
        for y in (-0.4, 0.4):
            bar(m, [(x, y, 1.8), (x, y, 0)], [0.32, 0.22], body, 4, caps=False)
    bar(m, [(1.4, 0, 2.2), (2.1, 0, 3.1), (2.2, 0, 3.5)], [0.5, 0.42, 0.4], body, 5)
    m.ball((2.6, 0, 3.5), (0.85, 0.45, 0.4), body, sides=6, rings=4)
    bar(m, [(-1.8, 0, 2.2), (-2.3, 0, 1.8), (-2.4, 0, 1)], 0.14, body, 3)


def totem(m, body=161, dark=66):
    """A carved post with a face, a brow and wings."""
    a, b = ink(body), ink(dark)
    turned(m, [(1, 0), (1, 0.55), (0.75, 0.6), (0.75, 2), (0.98, 2.1), (0.98, 3.2), (0.7, 3.4), (0.9, 4.3), (0, 5)], lambda i: a if i % 4 < 2 else b, 7)
    block(m, -1.7, -0.15, 1.7, 0.15, 3.3, 3.9, a, under=True)
    block(m, -0.35, 0.6, 0.35, 1.15, 2.3, 2.8, a, under=True)


def fluted(count, light, dark, at):
    """Upright ribs round a point, painted and raised in the texture."""
    def make(n, c, r):
        p = n.new("SeparateXYZ", {0: n.pos}).outputs
        a = n.math("FRACT", n.math("MULTIPLY", n.math("ARCTAN2", n.math("SUBTRACT", p[0], at.x), n.math("SUBTRACT", p[1], at.y)), count / TAU))
        k = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", a, 0.5)), 0.18, 0.32)
        return n.mix(k, rgb(light), rgb(dark)), r, (n.math("MULTIPLY", k, -1.0), 0.12)
    return make


def ribbed(m, number, light, dark, count):
    """A finish with ribs round the good that is being drawn."""
    at = m.xf @ Vector((0, 0, 0))
    name = f"{ink.model}.{ink.group}.ribs{number}-{at.x:.0f}-{at.y:.0f}.paint"
    if name not in PAINT:
        material(name, INKS[light], 0.4, 0.2, custom=fluted(count, INKS[light], INKS[dark], at), bevel=0)
    return name


def canister(m, r=1.9, h=7, body=120, metal=234):
    """Covered, with a ribbed waist."""
    a, b = ribbed(m, body, body, 172 if body == 120 else 236, 9), ink(metal)
    turned(m, [(r, 0), (r, h * 0.24), (r * 0.88, h * 0.26), (r * 0.88, h * 0.66), (r, h * 0.68), (r, h * 0.8), (r * 0.7, h * 0.95), (0, h)], lambda i: a if i == 2 else b, 12)


CHINA = {
    "jug": [(0.9, 0), (0.8, 0.3), (1.55, 1.3), (1.5, 2.4), (0.85, 4.2), (1.1, 5.1), (0, 4.4)],
    "pot": [(1, 0), (0.9, 0.25), (1.75, 1.2), (1.65, 2), (1.2, 2.7), (0.6, 3.3), (0.3, 3.4), (0, 3.9)],
    "cup": [(1, 0), (1.7, 0.25), (0.6, 0.35), (1.1, 1.2), (1.2, 2), (0, 1.4)],
    "tulip": [(0.8, 0), (0.35, 0.4), (0.35, 1.6), (1, 2.8), (0.6, 4.4), (0, 3.4)],
}


def china(m, part="jug"):
    """Cream china with gilt rims and a painted rose on both sides."""
    cream, gilt = ink(120), ink(169)
    turned(m, CHINA[part], lambda i: gilt if (part, i) in (("jug", 5), ("pot", 4), ("cup", 1)) else cream, 7)

    def rose(r, z):
        for yaw in (0, 180):
            with stood(m, 0, 0, turn=yaw):
                m.f([m.v((0.5 * cos(a), r + 0.06, z + 0.36 * sin(a))) for a in [-i * TAU / 6 for i in range(6)]], ink(216), False)

    if part in ("jug", "pot"):
        jug, h = part == "jug", 4.3 if part == "jug" else 2.5
        rose(1.55 if jug else 1.7, 2 if jug else 1.6)
        bar(m, [(-1, 0, h), (-2.1, 0, h * 0.9), (-2.1, 0, h * 0.45), (-1.4, 0, h * 0.3)], 0.17, cream, 4, caps=False)
        bar(m, [(1.2, 0, h * 0.55), (1.9, 0, h * 0.8), (2.2, 0, h + 0.3)], [0.4, 0.26, 0.18], cream, 5)
    elif part == "cup":
        rose(1.1, 1.4)
        bar(m, [(-1.1, 0, 1.7), (-1.7, 0, 1.5), (-1, 0, 0.9)], 0.15, cream, 4, caps=False)


def conifer(m, h=8, r=2, leaves=154, pot=173, p=1.5):
    """Potted, with ragged tiers on a trunk."""
    light, dark = ink(leaves), ink(84)
    turned(m, [(p * 0.75, 0), (p, 1.7), (p * 1.1, 1.75), (p * 1.1, 2.2), (0, 2.1)], lambda i: ink(66) if i > 2 else ink(pot, "stone"), 8)
    bar(m, [(0, 0, 1.8), (0, 0, h * 0.6)], 0.2, ink(118), 3, caps=False)
    for i in range(4):
        z, w, n = 2.6 + (h - 3) * i / 4, r * (1 - i * 0.2), 12
        edge = [m.v((w * (0.55 if j % 2 else 1) * cos(j * TAU / n + i), w * (0.55 if j % 2 else 1) * sin(j * TAU / n + i), z + (0.25 if j % 2 else -0.35))) for j in range(n)]
        tip, core = m.v((0, 0, z + (h - 3) * 0.38)), m.v((0, 0, z + 0.2))
        for j in range(n):
            k = (j + 1) % n
            m.f([edge[j], edge[k], tip], light if (i + j // 2) % 3 else dark, False)
            if i == 0:  # the tiers above rest on this one
                m.f([edge[k], edge[j], core], dark, False)


def bush(m, r=2.6, h=3.4, leaves=152, shade=13, pot=126):
    """Arching leaves in a dish."""
    turned(m, [(r * 0.4, 0), (r * 0.55, 0.9), (0, 0.8)], ink(pot), 8)
    for i in range(12):
        t, long, wide = i / 11, r * (1 - 0.55 * i / 11), 0.65 + 0.2 * (i % 3)
        z = 0.9 + (h - 1) * (0.35 + 0.65 * t)
        with stood(m, 0, 0, turn=math.degrees(i * 2.4)):
            leaf(m, [(0.1, 0, 0.8), (long * 0.55, wide, z * 0.92), (long * 0.6, 0, z), (long * 0.55, -wide, z * 0.92)], ink(leaves if i % 3 else shade))
            leaf(m, [(long * 0.55, wide, z * 0.92), (long, 0, z * 0.72), (long * 0.55, -wide, z * 0.92), (long * 0.6, 0, z)], ink(leaves if i % 2 else shade))


def rods(m, h=6):
    """Two leaning rods of coloured glass on a wooden foot."""
    turned(m, [(1.4, 0), (1.3, 0.5), (0, 0.7)], ink(116), 8)
    bar(m, [(-0.4, 0.3, 0.5), (-0.7, 0.2, h * 0.8), (-0.5, 0, h)], [0.42, 0.4, 0.3], ink(200), 5)
    bar(m, [(0.5, -0.2, 0.5), (0.8, -0.2, h * 0.7), (0.5, -0.1, h * 0.95)], [0.4, 0.36, 0.28], ink(219), 5)


def trumpeter(m):
    """Terracotta, blowing a long horn."""
    clay = ink(172)
    turned(m, [(1.3, 0), (1.3, 0.5), (0.65, 0.7), (0.55, 2.4), (0.95, 3.4), (0.9, 4.3), (0.3, 4.7)], clay, 10)
    m.ball((0, 0, 5.4), (0.75, 0.8, 0.7), clay, sides=8, rings=5)
    m.ball((0, 0, 6), (1, 1, 0.28), ink(173, "stone"), sides=8, rings=3)
    bar(m, [(0, 0.6, 5.2), (0, 2.4, 4.6), (0, 4.2, 4), (0, 4.8, 3.8)], [0.14, 0.18, 0.3, 0.75], ink(234), 7)
    for s in (-1, 1):
        bar(m, [(s * 0.85, 0, 4.2), (s * 1.1, 1, 3.9), (s * 0.15, 2.1, 4.6)], 0.28, clay, 5)


def drum(m):
    """A dome on a fluted drum."""
    flutes, stone = ribbed(m, 238, 236, 239, 14), ink(238, "stone")
    turned(m, [(1.9, 0), (1.8, 0.5), (2, 3.6), (2.6, 3.7), (2.6, 4.2), (2.2, 5), (1.3, 5.7), (0, 6)], lambda i: flutes if i == 1 else stone, 14)


def column(m):
    """A short column under a gilt flower."""
    turned(m, [(1.7, 0), (1.7, 0.7), (1.2, 0.9), (1.05, 1.1), (1.05, 5), (1.4, 5.3), (1.4, 5.7), (0, 5.7)], lambda i: ink(170, "stone") if i < 2 else ink(220, "stone"), 10)
    for i in range(6):
        with stood(m, 0, 0, turn=60 * i):
            leaf(m, [(0.2, 0, 5.6), (1.4, 0.5, 6.7), (2, 0, 6.9), (1.4, -0.5, 6.7)], ink(249))


def skull(m):
    """Horned, in polished silver."""
    bone, black = ink(232), ink(244)
    turned(m, [(1.5, 0), (1.3, 0.4), (0.5, 0.6), (0.5, 1.8)], ink(243), 8)
    m.ball((0, 0, 3), (1.4, 1.6, 1.4), bone, sides=8, rings=5)
    m.ball((0, 1.3, 2), (0.85, 1, 0.8), bone, sides=6, rings=4)
    for s in (-1, 1):
        m.ball((s * 0.6, 1.35, 3), (0.4, 0.35, 0.35), black, sides=5, rings=3)
        bar(m, [(s * 1.1, 0, 3.7), (s * 2.1, -0.1, 4), (s * 2.5, 0.2, 4.9)], [0.35, 0.25, 0.06], ink(234), 4, caps=False)


def player(m):
    """A record player: a plinth, a lit deck and an arm. Its clear lid is left off."""
    rim = ink(98)
    block(m, -6.6, -6.4, 6.6, 6.4, 0, 3.4, ink(241))
    ring = lambda e, z: oblong(e - 6.75, e - 6.55, 6.75 - e, 6.55 - e, z)
    skin(m, [ring(0, 3.4), ring(0, 5.1)], ink(14), smooth=False, caps=(True, False))
    skin(m, [ring(0, 5.1), ring(0, 5.9), ring(0.6, 5.9), ring(0.6, 5.1)], rim, smooth=False, caps=(False, False))
    m.f([m.v(p) for p in ring(0.6, 5.1)], ink(14), False)
    turned(m, [(5.1, 5.1), (5.1, 5.35), (4.9, 5.5), (4.6, 5.5)], ink(226), 20)
    turned(m, [(4.6, 5.5), (4.5, 5.66), (1.6, 5.66), (0, 5.7)], lambda i: ink(243, "glaze") if i < 2 else ink(224), 20)
    turned(m, [(0.8, 5.1), (0.8, 6), (0, 6.05)], ink(234), 8, at=(5, -4.8))
    bar(m, [(5, -4.8, 5.9), (4.9, 1.4, 6), (3.2, 3.2, 5.85)], 0.22, ink(232), 5)
    for x in (-5, -3.6):
        turned(m, [(0.45, 3.95), (0.45, 4.6), (0, 4.6)], ink(234), 6, at=(x, 6.1))


# ------------------------------------------------------------ marble bust

# Half width, front and back of the shoulders and head at true heights above the socle.
BODY = [(0, 4.6, 3.6, 3.3), (1, 6.4, 4.3, 3.8), (2.4, 7.7, 4.7, 4.1), (3.6, 8.1, 4.6, 4.2), (4.6, 7.6, 4.2, 4.2), (5.6, 5.6, 3.6, 4),
        (6.4, 3.9, 3, 3.7), (7.2, 3.2, 2.7, 3.5), (8.2, 3.1, 2.7, 3.6), (9, 3.4, 3.5, 3.9), (9.8, 3.8, 4.3, 4.3), (10.8, 4.1, 4.6, 4.7),
        (12, 4.4, 4.7, 5.1), (13, 4.7, 4.8, 5.6), (14.3, 4.9, 4.8, 5.9), (15.5, 5, 4.8, 6.1), (16.5, 5.1, 4.9, 6.2), (17.9, 5.1, 4.9, 6.3),
        (19, 5.3, 4.9, 6.5), (20.3, 5.1, 4.6, 6.2), (21.2, 4.6, 4.2, 5.6), (21.9, 3.8, 3.4, 4.6), (22.4, 2.6, 2.4, 3.2), (22.8, 0.2, 0.2, 0.2)]
# Rings crowd together at the face.
ROWS = [0, 1.2, 2.4, 3.6, 4.6, 5.5, 6.2, 7, 8, 9, 9.6, 10.2, 10.7, 11.1, 11.45, 11.8, 12.15, 12.5, 12.9, 13.3, 13.7, 14.2, 14.7, 15.1, 15.5, 15.9, 16.4, 17, 17.8, 18.6, 19.5, 20.4, 21.3, 22, 22.5, 22.8]
# Forms pushed forward: across, height, spread across, spread up, depth. Pairs mirror.
FACE = [(0, 16.4, 2.6, 0.5, 0.6), (1.7, 15.35, 0.95, 0.6, -0.75), (1.7, 15.25, 0.5, 0.32, 0.5), (2.7, 14.3, 1, 0.8, 0.3), (1.5, 12.6, 0.8, 0.9, -0.25),
        (0, 12.25, 0.95, 0.3, 0.5), (0, 11.85, 1.1, 0.16, -0.2), (0, 11.5, 0.85, 0.28, 0.45), (0, 10.95, 0.8, 0.3, -0.25), (0, 10.15, 1.15, 0.6, 0.55)]
NOSE = [(12.3, 0, 0.8), (12.65, 0.7, 0.85), (13.05, 1.75, 0.8), (13.6, 1.7, 0.65), (14.6, 1.1, 0.5), (15.6, 0.5, 0.45), (16.4, 0, 0.45)]
HAIRLINE = [(0, 18.3), (30, 18.1), (55, 17), (75, 16.2), (95, 15.8), (120, 13), (150, 11), (180, 10.4)]


def bust(m, sides=36):
    """A classical head on draped shoulders over a turned wooden socle."""
    turned(m, [(9.4, 0), (9.4, 0.6), (8.4, 1.1), (6.6, 1.7), (5.8, 2), (6.1, 2.4), (0, 2.5)], lambda i: ink(174) if i < 2 else ink(176), 20)
    ramp = lambda a, b, v: min(1, max(0, (v - a) / (b - a)))
    rings = []
    for h in ROWS:
        w, front, back = curve(BODY, h)
        shape, ring = lerp(1, 0.82, ramp(7, 9, h)), []
        for j in range(sides):
            u = j / sides * TAU
            a = u - 0.45 * sin(u)
            c, s = cos(a), sin(a)
            degrees_ = abs(a - TAU if a > pi else a) * 180 / pi
            x = w * math.copysign(abs(s) ** shape, s)
            y = (front if c > 0 else back) * math.copysign(abs(c) ** shape, c)
            rise, width = curve(NOSE, h)
            push = max(0, c) ** 2 * (sum(f[4] * math.exp(-(((abs(x) - f[0]) / f[2]) ** 2) - ((h - f[1]) / f[3]) ** 2) for f in FACE) + rise * math.exp(-((x / width) ** 2)))
            start = curve(HAIRLINE, degrees_)[0] + 0.35 * sin(a * 9)
            push += ramp(start - 0.3, start + 0.3, h) * (0.3 + 0.3 * sin(a * 8 + h * 1.3) * sin(h * 2 - a * 3.5))
            slant = x * 0.75 - (h - 3) * 0.9
            push += (1 - ramp(5.4, 6.4, h)) * 0.4 * math.exp(-(((slant + 1.6) / 0.6) ** 2)) + 0.3 * math.exp(-(((h - 6.1) / 0.35) ** 2))
            r = math.hypot(x, y) or 1
            ring.append((x * (1 + push / r), y * (1 + push / r), 2.5 + h / T))
        # The angle runs from the front towards +x, which is clockwise on the map.
        rings.append(ring[::-1])
    # Sharp carving: no rounded edges in the texture.
    marble = f"{ink.model}.goods.marble.paint"
    material(marble, 0xC9C8C4, 0.42, vary=(0xB4B3B0, 0.35, 0.3), grime=(0x77766F, 0.6), grime_size=1.0, bevel=0)
    skin(m, rings, marble, caps=(False, True))
    for s in (-1, 1):
        m.ball((s * 4.9, -0.6, 2.5 + 14.4 / T), (0.6, 1.1, 1.0), marble, sides=8, rings=6)
