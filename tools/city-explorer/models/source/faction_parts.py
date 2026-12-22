"""Shapes and surfaces shared by police, security, gangs, cults and androids.

Change a surface here and every model of the family follows; each model only
picks its colours. Everything hangs on the skeleton in humanoid_parts.py. The
numbers come from measuring the original sprites part by part; depths are
final, so these parts are never stretched with deepen()."""

from types import SimpleNamespace

from humanoid_parts import *


# ----------------------------------------------------------------- surfaces
# Each returns the material's name. light is the tone of faded folds and worn
# edges, dark the tone of dirt; the sprites give both.


def across(n):
    """Sideways position on the surface: x in front and behind, y at the
    flanks. With z it lays threads and panel seams without smearing them."""
    p, q = (n.new("SeparateXYZ", {0: v}).outputs for v in (n.pos, n.new("NewGeometry").outputs["Normal"]))
    side = n.math("GREATER_THAN", n.math("ABSOLUTE", q[0]), n.math("ABSOLUTE", q[1]))
    return n.math("ADD", n.math("MULTIPLY", p[1], side), n.math("MULTIPLY", p[0], n.math("SUBTRACT", 1.0, side))), p[2]


def total(n, *terms):
    """Sum of (socket, height) pairs."""
    out = 0.0
    for socket, k in terms:
        out = n.math("ADD", out, n.math("MULTIPLY", socket, k))
    return out


def cloth(name, color, light, dark=0x0A090B, fold=0.10, rough=0.88, stripe=None, fade=0.6, quilt=0, thread=5.0):
    """Heavy woven cloth: sagging creases, faded crowns and dust in the seams.
    stripe = (hex, count) adds that many pinstripes round each leg; quilt sews
    that many padded diamonds to a unit; thread is the twill, ribs per unit."""
    def weave(n, c, r):
        soft = n.noise(0.8, 2, n.scaled((1.6, 1.6, 0.45)), 0.5, 0.2)
        fine = n.noise(6.5, 2, rough=0.7)
        if stripe:
            x = n.new("SeparateXYZ", {0: n.pos})
            turn = n.math("ARCTAN2", n.math("SUBTRACT", n.math("ABSOLUTE", x.outputs[0]), 1.6), x.outputs[1])
            c = n.mix(n.ramp(n.math("SINE", n.math("MULTIPLY", turn, stripe[1])), 0.35, 0.75), c, rgb(stripe[0]))
        c = n.mix(n.math("MULTIPLY", n.ramp(soft, 0.36, 0.78), fade), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.46, 0.80), 0.22), c, rgb(dark))
        # Folds hang down: they run where a tall, slow noise crosses its middle.
        slow = n.noise(0.62, 1, n.scaled((1.5, 1.5, 0.42)), 0.4, 0.5)
        crease = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", slow, 0.5)), 0.0, 0.085)
        if quilt:
            p = n.new("SeparateXYZ", {0: n.pos})
            a, b = (n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math(op, p.outputs[0], p.outputs[2]), quilt * pi / 2))) for op in ("ADD", "SUBTRACT"))
            seam = n.math("MINIMUM", a, b)
            crease = n.ramp(seam, 0.0, 0.70)
            stitch = n.math("MULTIPLY", n.ramp(seam, 0.12, 0.04), n.ramp(n.math("SINE", n.math("MULTIPLY", p.outputs[2], 24.0)), -0.2, 0.4))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, crease), 0.5), c, rgb(dark))
        if quilt:
            c = n.mix(n.math("MULTIPLY", stitch, 0.6), c, rgb(light))
        h = [(soft, 1.0), (fine, 0.10), (crease, 1.5 if quilt else 0.9)]
        if thread:
            # Twill: fine slanting ribs, broken up where the cloth has worn.
            u, z = across(n)
            rib = n.math("SINE", n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", u, 0.75), z), TAU * thread))
            rib = n.math("ADD", 0.5, n.math("MULTIPLY", rib, n.math("MULTIPLY", n.ramp(n.noise(1.4, 2), 0.30, 0.62), 0.5)))
            c = n.mix(n.math("MULTIPLY", n.ramp(rib, 0.5, 0.0), 0.30), c, rgb(dark))
            h.append((rib, 0.16))
        return c, r, (total(n, *h), fold)
    material(name, color, rough, 0.0, custom=weave, grime=(dark, 0.65), wear=(light, 0.5), bevel=0.04, grime_size=0.8)
    return name


def leather(name, color, light, dark=0x070505, rough=0.40):
    """Polished leather: pebbled grain, creases, scuffs and uneven shine."""
    def hide(n, c, r):
        cloud = n.noise(1.1, 4)
        grain = n.ramp(n.cells(5.5, "DISTANCE_TO_EDGE"), 0.0, 0.16)
        crack = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(1.5, 3, n.scaled((0.8, 0.8, 1.7)), 0.55, 0.6), 0.5)), 0.0, 0.035)
        scuff = n.ramp(n.noise(2.2, 4, n.scaled((0.5, 0.5, 3.0)), 0.7), 0.56, 0.80)
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, grain), 0.28), c, rgb(dark))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, crack), 0.55), c, rgb(dark))
        c = n.mix(n.math("MULTIPLY", scuff, 0.18), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(cloud, 0.44, 0.74), 0.6), c, rgb(light))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", cloud, 0.5), 0.3))
        r = n.math("ADD", r, n.math("MULTIPLY", scuff, 0.25))
        return c, r, (total(n, (grain, 0.012), (crack, 0.025), (cloud, 0.03)), 1.0)
    material(name, color, rough, 0.0, custom=hide, grime=(dark, 0.8), wear=(light, 0.75), bevel=0.05, grime_size=0.7)
    return name


def metal(name, color, light, dark=0x120C08, rough=0.34, shine=0.9, etch=None):
    """Hand-brushed metal like the Megapol plates, with dents, scratches and
    pits; a low shine is lacquer. etch = (width, height) cuts panel seams."""
    def brushed(n, c, r):
        x = n.new("Mapping", {"Vector": n.pos, "Rotation": (0.5, 0.6, 0.3), "Scale": (1.0, 7.0, 7.0)}).outputs[0]
        s = n.noise(1.7, 5, x, 0.72)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.34, 0.72), 0.7), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.6, 4), 0.44, 0.74), 0.5), c, rgb(dark))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.32))
        cuts = 0.0
        for turn_ in ((0.9, 0.3, 0.7), (-0.6, 0.8, -0.5)):
            x = n.new("Mapping", {"Vector": n.pos, "Rotation": turn_, "Scale": (0.35, 6.0, 6.0)}).outputs[0]
            cuts = n.math("MAXIMUM", cuts, n.ramp(n.noise(1.3, 1, x), 0.70, 0.76))
        pit = n.math("MULTIPLY", n.ramp(n.cells(3.4), 0.20, 0.10), n.ramp(n.noise(0.9, 2), 0.50, 0.60))
        c = n.mix(n.math("MULTIPLY", cuts, 0.55), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", pit, 0.75), c, rgb(dark))
        r = n.math("ADD", r, n.math("MULTIPLY", pit, 0.3))
        h = [(s, 0.012), (n.noise(1.2, 1), 0.10), (cuts, -0.012), (pit, -0.03)]
        if etch:
            u, z = across(n)
            brick = n.new("TexBrick", {"Vector": n.new("CombineXYZ", {0: u, 1: z}).outputs[0], "Scale": 1.0, "Mortar Size": 0.028, "Mortar Smooth": 0.3, "Brick Width": etch[0], "Row Height": etch[1]}, offset=0.31, squash=0.62)
            seam = brick.outputs["Fac"]
            c = n.mix(n.math("MULTIPLY", seam, 0.85), c, rgb(dark))
            r = n.math("ADD", r, n.math("MULTIPLY", seam, 0.3))
            h.append((seam, -0.05))
        return c, r, (total(n, *h), 1.0)
    material(name, color, rough, shine, custom=brushed, grime=(dark, 0.85), wear=(light, 0.8), bevel=0.05, grime_size=0.7)
    return name


def skin(name, color, light, lips=0x8A4A3C, shadow=0x4A2418, stubble=0x3A2A24, scales=0.0, high=None):
    """Bare skin with pores and fine lines. The face mask paints it: up to
    half is stubble, one is lips, and below zero it lifts the skin to high.
    scales is the strength of a scaly hide."""
    def pores(n, c, r):
        cloud = n.noise(0.8, 3)
        mask = n.attr()
        c = n.mix(n.ramp(cloud, 0.30, 0.80), c, rgb(light))
        if high is not None:
            c = n.mix(n.math("MULTIPLY", mask, -1.0, clamp=True), c, rgb(high))
        c = n.mix(n.math("MULTIPLY", n.ramp(mask, 0.0, 0.5), 0.45), c, rgb(stubble))
        c = n.mix(n.math("MULTIPLY", n.ramp(mask, 0.6, 1.0), 0.6), c, rgb(lips))
        pore = n.ramp(n.cells(7.0), 0.10, 0.32)
        line = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(1.6, 3, n.scaled((0.7, 0.7, 2.2)), 0.6, 0.5), 0.5)), 0.0, 0.04)
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, pore), 0.22 if scales else 0.08), c, rgb(shadow))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, line), 0.25 if scales else 0.10), c, rgb(shadow))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", cloud, 0.5), 0.35))
        h = [(n.noise(5.0, 3), 0.03), (pore, 0.012), (line, 0.018)]
        if scales:
            plate = n.ramp(n.cells(3.2, "DISTANCE_TO_EDGE"), 0.0, 0.16)
            c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, plate), 0.7 * scales), c, rgb(shadow))
            h.append((plate, 0.05 * scales))
        return c, r, (total(n, *h), 1.0)
    material(name, color, 0.52 + 0.16 * scales, 0.0, custom=pores, grime=(shadow, 0.95), bevel=0, grime_size=0.45)
    return name


def gloss(name, color, light, rough=0.10):
    """Lenses, visors, eyes and buttons."""
    material(name, color, rough, 0.1, vary=(light, 1.5, 0.6), bevel=0)
    return name


def people(n, tone=0xB57F5C, light=0xE0B08C, hair=0x1C1512, **paint):
    """Skin, eyes and hair, the same for every human of the family."""
    return dict(skin=skin(f"{n}.skin", tone, light, **paint), eye=gloss(f"{n}.eye.skin", 0xD8D4C8, 0xB8A898, 0.2), iris=gloss(f"{n}.iris.visor", 0x120C0A, 0x3A2A1C, 0.08), hair=cloth(f"{n}.hair.dark", hair, 0x4A3A30, fold=0.12, rough=0.6, thread=0))


# ---------------------------------------------------------------- modelling


def carve(fn, *bumps):
    """Push a surface in or out: bumps are (u, z, width in u, height in z, lift).

    A bump away from u = 0 is repeated on the other side."""
    def out(u, z, lift=0.0):
        a = (u + 180) % 360 - 180
        for u0, z0, su, sz, h in bumps:
            for c in {u0, -u0}:
                lift += h * math.exp(-(((a - c + 180) % 360 - 180) / su) ** 2 - ((z - z0) / sz) ** 2)
        return fn(u, z, lift)
    return out


def strip(m, fn, us, zs, mat, mask=None):
    """Closed loop of the surface at uneven angles, so detail sits in front."""
    rows = [[m.v(fn(u, z), mask=mask(u, z) if mask else None) for u in us] for z in zs]
    m.grid(rows, mat, wrap=True)
    return rows


def bend_with(m, first, weight):
    """Reweight everything added since vertex number first by its height, so a
    plate or a garment follows two bones instead of tearing between them."""
    m.weights[first:] = [weight(v.z) for v in m.verts[first:]]


def turned(m, at, x=0.0, y=0.0, z=0.0):
    """Frame at a point, turned by degrees; put m.xf back afterwards."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation(at) @ Euler([math.radians(a) for a in (x, y, z)]).to_matrix().to_4x4()
    return keep


# ------------------------------------------------------------------- people

FACE_U = [0, 5, 10, 16, 22, 29, 37, 47, 60, 78, 98, 120, 145, 180, 215, 240, 262, 282, 300, 313, 323, 331, 338, 344, 350, 355]
FACE_Z = [21.95, 22.2, 22.45, 22.65, 22.84, 22.95, 23.04, 23.13, 23.22, 23.31, 23.45, 23.57, 23.68, 23.84, 24.0, 24.15, 24.3, 24.45, 24.58, 24.72, 24.95, 25.3, 25.7, 26.0, 26.1]
SKULL = [(21.9, 0.72, 0.85, 0.02), (22.3, 0.92, 1.3, -0.22), (22.75, 1.08, 1.5, -0.2), (23.3, 1.22, 1.62, -0.1), (24.1, 1.36, 1.72, 0.0), (24.9, 1.36, 1.74, 0.08), (25.6, 1.1, 1.46, 0.12), (26.0, 0.6, 0.85, 0.12), (26.13, 0.05, 0.05, 0.12)]


def face(m, M, size=1.0, at=(0, 0, 0), eyes=True, beard=0.35, lit=0.0):
    """Bare head. size scales it about the neck joint, at then moves it, beard
    is the strength of the stubble, lit that of the highlights on brow, nose,
    cheeks and chin. Returns the skull surface in the same frame, for hats and
    hair."""
    joint = Vector((0, 0, 22.3))
    place_ = Matrix.Translation(joint + Vector(at)) @ Matrix.Scale(size, 4) @ Matrix.Translation(-joint)
    keep, m.xf = m.xf, m.xf @ place_
    m.rigid("head")
    skull = torso(SKULL)
    # Eye sockets, brow, nose, cheekbones over hollow cheeks, lips, chin, jaw.
    skin_ = carve(skull, (26, 24.20, 10, 0.22, -0.32), (24, 24.60, 17, 0.13, 0.17), (0, 24.52, 7, 0.14, 0.07), (0, 24.08, 5, 0.34, 0.22), (0, 23.64, 6.5, 0.17, 0.46), (10, 23.57, 5, 0.10, 0.15),
                  (46, 23.86, 13, 0.20, 0.17), (52, 23.28, 15, 0.26, -0.13), (17, 23.36, 5, 0.16, -0.05), (0, 23.24, 12, 0.055, 0.12), (0, 23.13, 14, 0.045, -0.11), (0, 23.03, 10, 0.065, 0.13),
                  (0, 22.86, 11, 0.07, -0.08), (0, 22.58, 14, 0.18, 0.20), (62, 22.92, 14, 0.26, 0.13))

    def paint(u, z):
        side = abs((u + 180) % 360 - 180)
        if side < 12 and 23.0 < z < 23.25:
            return 1.0
        if lit:
            return -lit * min(1.0, sum(math.exp(-((side - a) / b) ** 2 - ((z - c) / e) ** 2) for a, b, c, e in ((0, 9, 24.0, 0.55), (26, 22, 24.72, 0.21), (46, 18, 23.82, 0.28), (0, 15, 22.60, 0.22))))
        return beard * smoothstep(125, 85, side) * smoothstep(23.75, 23.35, z)
    rows = strip(m, skin_, FACE_U, FACE_Z, M.skin, paint)
    m.cap(rows[0], M.skin, flip=True)
    m.cap(rows[-1], M.skin)
    for s in (-1, 1):
        m.ball((s * 1.36, 0.18, 24.0), (0.13, 0.30, 0.44), M.skin, sides=8, rings=6)
        if eyes:
            m.ball(skull(s * 25, 24.22, -0.36), (0.25, 0.25, 0.19), M.eye, sides=10, rings=6)
            m.ball(skull(s * 24, 24.23, -0.19), (0.10, 0.10, 0.11), M.iris, sides=8, rings=5)
            # Lids and brows give the eyes an edge that survives at game size.
            m.tube([skull(s * u, z, d) for u, z, d in ((13, 24.27, -0.14), (20, 24.42, -0.06), (29, 24.43, -0.08), (37, 24.28, -0.12))], 0.055, M.skin, sides=6)
            m.tube([skull(s * u, z, 0.11) for u, z in ((11, 24.56), (20, 24.70), (31, 24.74), (43, 24.58))], lambda t: 0.085 - 0.03 * t, M.hair, sides=6)
    m.xf = keep
    return lambda u, z, lift=0.0: place_ @ skull(u, z, lift)


def neck(m, mat, low=20.3, high=22.9, wide=1.08, deep=1.18, lean=0.0):
    """Runs down inside any collar, so every head fits every body. lean moves
    its top forward under a head that is carried forward."""
    rows = loft(m, torso([(low, wide * 1.2, deep * 0.98, 0.15), ((low + high) / 2, wide, deep, 0.05 - lean * 0.5), (high, wide * 0.96, deep, -lean)]),
                [lerp(low, high, k / 5) for k in range(6)], mat, trunk_weight, 18)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)


def trunk(m, keys, mat, low, high, sides=28, bumps=()):
    """Clothed torso, closed at both ends. Returns its surface."""
    skin = carve(torso(keys), *bumps)
    n = max(8, round((high - low) / 0.42))
    rows = loft(m, skin, [lerp(low, high, k / n) for k in range(n + 1)], mat, trunk_weight, sides)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)
    return skin


def hips(m, keys, mat, high, low=11.95, sides=24):
    """Seat of the trousers: the torso surface, rounded off under the crotch
    and drawn in at the waist so that it stays inside any jacket."""
    skin = torso(keys)
    zs = [low, low + 0.06, low + 0.2, low + 0.45, low + 0.8, low + 1.25, *[lerp(low + 1.7, high, k / 4) for k in range(5)]]
    rows = []
    for z in zs:
        k = math.sqrt(max(0.0, 1 - max(0.0, 1 - (z - low) / 1.25) ** 2.2))
        middle = Vector((0, 0.05, z))
        rows.append([m.v(middle.lerp(skin(360 * i / sides, z, -0.16 * smoothstep(12.5, 13.3, z)), max(0.12, k)), trunk_weight(z)) for i in range(sides)])
    m.grid(rows, mat, wrap=True)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)


def band(m, fn, low, high, lift, mat, sides=28, under=0.12, weight=None, steps=1, edge=0.15):
    """Belt, collar, cuff or boot shaft: a chamfered ring standing off a
    surface, without the seam a shell would leave. under is how far its inner
    edge sinks below that surface; steps lets a tall one follow the limb."""
    e = (high - low) * min(edge, 0.33)
    face_ = [(lerp(low + e, high - e, k / steps), lift) for k in range(steps + 1)]
    rows = [[m.v(fn(360 * i / sides, z, d), weight(z) if weight else None) for i in range(sides)]
            for z, d in ((low, -under), (low, lift * 0.6), *face_, (high, lift * 0.6), (high, -under), (low, -under))]
    p, q, r = (fn(0, lerp(low, high, 0.5), 0), fn(8, lerp(low, high, 0.5), 0), fn(0, lerp(low, high, 0.6), 0))
    flip = (q - p).cross(r - p).dot(fn(0, lerp(low, high, 0.5), 0.1) - p) < 0
    m.grid(rows, mat, wrap=True, flip=flip)


def wrap(m, fn, zs, mat, gap=None, lift=0.0, thick=0.16, weight=None, sides=30):
    """Garment sheet with an inside: skirt, waistcoat or hood. It closes all
    round, or leaves gap(z) degrees open either side of the front. zs rise;
    lift may depend on (u, z); weight is a function of the position."""
    up = lift if callable(lift) else lambda u, z: lift
    n = sides + 1 if gap else sides
    face_, back = [], []
    for z in zs:
        g = max(0.0, gap(z)) if gap else 0.0
        for rows, sink in ((face_, 0), (back, thick)):
            points = [fn(u, z, up(u, z) - sink) for u in (g + (360 - 2 * g) * i / sides for i in range(n))]
            rows.append([m.v(p, weight(p) if weight else None) for p in points])
    m.grid(face_, mat, wrap=not gap)
    m.grid(back, mat, wrap=not gap, flip=True)
    # Hems, on their own vertices so that they stay crisp.
    again = lambda row: [m.v(m.xf.inverted() @ m.verts[i], m.weights[i]) for i in row]
    m.grid([again(back[0]), again(face_[0])], mat, wrap=not gap)
    m.grid([again(face_[-1]), again(back[-1])], mat, wrap=not gap)
    if gap:
        for i, flip in ((0, False), (-1, True)):
            m.grid([again([r[i] for r in face_]), again([r[i] for r in back])], mat, flip=flip)
    return face_


def sway(p):
    """Weights of cloth hanging from the waist: each side goes with its leg,
    and the middle hangs from the hips."""
    if p.z > 13.9:
        w = trunk_weight(p.z)
        return {w: 1.0} if isinstance(w, str) else w
    k = smoothstep(13.9, 12.2, p.z) * lerp(0.4, 1, smoothstep(0, 1.6, abs(p.x)))
    left = smoothstep(-1.75, 1.75, p.x)
    return {b: v for b, v in (("hips", 1 - k), ("thigh_l", k * left), ("thigh_r", k * (1 - left))) if v > 0}


def pad(m, at, size, mat, tilt=-5, low=18.9, high=20.9):
    """Smooth dome over a shoulder, open below for the arm. size scales a dome
    1.70 wide, 1.87 deep and 3.62 high; its rim swings with the arm."""
    s, first = m.side, len(m.verts)
    m.rigid("clavicle")
    keep = turned(m, at, y=tilt)
    m.xf = m.xf @ Matrix.Diagonal((*size, 1))
    m.lathe([(-0.02, 0.0), (0.0, 1.28), (0.0, 1.52), (0.12, 1.64), (0.8, 1.70), (1.6, 1.68), (2.4, 1.52), (3.05, 1.16), (3.45, 0.68), (3.62, 0.0)], mat, axis="z", sides=22, caps=False, squash=(1, 1.10), flow=1)
    m.xf = keep
    bend_with(m, first, lambda z: mix(f"clavicle_{s}", f"upperarm_{s}", smoothstep(high, low, z)))


def ribbon(m, fn, path, wide, mat, lift=0.18, thick=0.14, weight=None):
    """Strap or sash laid on a surface along (u, z) points, wide in units."""
    rows = []
    for k, (u, z) in enumerate(path):
        a, b = path[max(0, k - 1)], path[min(len(path) - 1, k + 1)]
        along_ = (fn(*b, lift) - fn(*a, lift)).normalized()
        middle = fn(u, z, lift)
        out = (fn(u, z, lift + 0.1) - middle).normalized()
        side = along_.cross(out).normalized() * wide / 2
        points = [middle - side - out * thick, middle - side, middle + out * thick * 0.4, middle + side, middle + side - out * thick]
        rows.append([m.v(p, weight(p.z) if weight else None) for p in points])
    m.grid(rows, mat, wrap=True)
    m.f(rows[0][::-1], mat)
    m.f(rows[-1], mat)


def hoop(m, points, r, mat, sides=6, up=(0, 0, 1)):
    """Closed roll through points, without the slit a tube leaves where its
    ends meet. up is any direction the roll never runs along."""
    rows, n = [], len(points)
    for k, p in enumerate(points):
        d = (Vector(points[(k + 1) % n]) - Vector(points[k - 1])).normalized()
        side = d.cross(Vector(up)).normalized()
        rows.append([m.v(Vector(p) + (side * cos(TAU * i / sides) + side.cross(d) * sin(TAU * i / sides)) * r) for i in range(sides)])
    m.grid([*rows, rows[0]], mat, wrap=True, flip=True)


def buttons(m, fn, spots, mat, r=0.13, lift=0.16):
    """Small domes at (u, z) on a surface."""
    for u, z in spots:
        m.ball(fn(u, z, lift), (r, r * 0.7, r), mat, sides=8, rings=4)


def boot(m, leather, sole, wide=1.0, front=-2.75, cap=None, high=1.0, heel=1.3, x0=1.76):
    """Shoe with a separate sole. front and heel are its ends along y."""
    s = m.side
    ankle = Vector(LIMBS["foot"][1])
    m.bone = f"foot_{s}"
    m.tube([ankle + Vector((0, 0.05, 0.9)), ankle, ankle + Vector((0, -0.05, -0.75))], lambda t: (0.70 + 0.10 * t) * wide, leather, sides=12,
           weight=lambda t: mix(f"shin_{s}", f"foot_{s}", t * 1.8))
    shape = [(0.0, 0.42, 0.95), (0.08, 0.72, 1.22), (0.28, 0.80, 1.38), (0.46, 0.80, 1.25), (0.64, 0.90, 1.02), (0.80, 0.94, 0.92), (0.92, 0.80, 0.76), (0.985, 0.50, 0.50), (1.0, 0.14, 0.32)]
    rows, low = [], []
    for t, w, h in shape:
        y = lerp(heel, front, t)
        x = x0 - 0.05 * y
        rows.append([m.v((x + w * wide * cos(a), y, 0.2 + h * high * max(0, sin(a)) ** 0.72)) for a in [pi * i / 10 for i in range(11)]])
        low.append([m.v((x + w * wide * 1.05 * k, y * 1.015, z)) for k, z in ((-1, 0.3), (-1, 0.0), (1, 0.0), (1, 0.3))])
    m.grid(rows[:5], leather, wrap=True)
    m.grid(rows[4:], cap or leather, wrap=True)
    m.f(rows[0][::-1], leather)
    m.f(rows[-1], cap or leather)
    m.grid(low, sole, wrap=True, smooth=False)
    m.f(low[0][::-1], sole, False)
    m.f(low[-1], sole, False)


def along(first, second, keys, swell=None):
    """The two surfaces round a limb made with the same keys and swell."""
    a, b, c = (Vector(LIMBS[first][1]), Vector(LIMBS[first][2]), Vector(LIMBS[second][2]))
    r = lambda u, v: curve(keys, v)[0] * (swell(v, math.radians(u)) if swell else 1)
    return around(a, b, lambda u, v: r(u, v / 2)), around(b, c, lambda u, v: r(u, 0.5 + v / 2))


def gait(inner=0.0, calf=0.10):
    """Swell for a leg: cloth between the thighs, and a calf set to the back,
    because every sprite carries its shins behind the knees."""
    return lambda v, a: 1 + inner * max(0, -sin(a)) * smoothstep(0.46, 0.30, v) * smoothstep(-0.02, 0.10, v) - calf * cos(a) * smoothstep(0.52, 0.66, v)


def sleeve(m, keys, mat, hand, shoulder=(1.05, 1.15, 1.1), knuckle=None, top=1.0, rows=28, sides=14, bare=None):
    """Arm with a closed, rounded shoulder and a glove or bare hand. A lower top
    keeps the shoulder inside a pad; bare is the skin of the forearm under a
    short sleeve."""
    s, first = m.side, len(m.faces)
    limb(m, "upperarm", "forearm", [(-0.13 * top, 0.15), (-0.12 * top, 0.45), (-0.09 * top, 0.78), (-0.03 * top, 0.98), *keys], mat, f"clavicle_{s}", rows, sides)
    if bare:
        for i in range(first, len(m.faces)):
            if max(m.verts[k].z for k in m.faces[i]) < 16.9:
                m.mats[i] = m.slot(bare)
    m.rigid("clavicle")
    m.ball(Vector(LIMBS["upperarm"][1]) + Vector((-0.45, 0, -0.2)), shoulder, mat, sides=12, rings=8)
    glove(m, hand, knuckle)


def finish(arm, parts, size=1024):
    """Bake one atlas for the five parts and add the shared sockets."""
    bake(parts, size, occlusion=1.6)
    sockets(arm)
