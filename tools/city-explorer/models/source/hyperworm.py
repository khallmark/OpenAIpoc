"""Hyperworm. The 04HPWORM plate gives the round maw in its knobbed ring, the
small eyes and the nodules along the back; the sprites give the long, thin
body, the crawling arch and the bite, which throws the tail overhead."""

from worm_parts import *

R = "hyperworm"
HIDE, RING, GULLET, FANG, EYE = f"{R}.hide", f"{R}.ring.gill", f"{R}.gill", f"{R}.claw", f"{R}.eye.gill"

# along, centre height, half width, half height
BODY = [(-8.2, 1.75, 1.66, 1.66), (-7.98, 1.75, 1.78, 1.78), (-7.4, 1.72, 1.66, 1.66), (-6.2, 1.62, 1.52, 1.50), (-4.2, 1.45, 1.44, 1.38), (-2.0, 1.28, 1.24, 1.20),
        (0.9, 1.06, 1.02, 1.00), (3.7, 0.86, 0.80, 0.78), (6.1, 0.70, 0.60, 0.58), (7.8, 0.58, 0.40, 0.40), (8.5, 0.54, 0.22, 0.22), (8.75, 0.54, 0.05, 0.05)]
JOINTS = [-7.0, -4.8, -2.7, -0.7, 1.3, 3.2, 5.1, 7.1]
WORM = Worm(BODY, JOINTS, sides=32, rough=0.16, grain=2.6, calm=0.4)
MAW = [(-8.36, 1.75, 1.58, 1.58), (-8.34, 1.75, 1.44, 1.44), (-8.05, 1.75, 1.34, 1.34), (-7.3, 1.72, 1.20, 1.20), (-6.2, 1.65, 0.92, 0.92), (-5.3, 1.55, 0.55, 0.53), (-4.9, 1.5, 0.12, 0.12)]


def paints(pits, knobs, eyes):
    def hide(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.9, 0.46, 0.70), 0x7C4448, 0.50)
        s.over(s.mul(s.ramp(s.z, 1.3, 2.4), s.blot(1.4, 0.42, 0.60)), 0x94647E, 0.60)  # and their mauve back
        s.over(s.blot(1.9, 0.52, 0.68), 0xC08C88, 0.55)
        s.over(s.ramp(s.z, 1.5, 0.35), 0x744236, 0.70)  # the sprites' brown belly
        ridge = s.folds(s.add(s.mul(s.y, 0.7), s.mul(s.n.noise(0.8, 3), 4.0)), 5.5, 1.8, 0.8)
        s.over(s.ramp(ridge, 0.45, 0.08), 0x42181F, 0.50)
        warts, grain = s.beads(3.0), s.beads(8.5)
        s.over(s.ramp(grain, 0.55, 0.26), 0x4E1C22, 0.50)
        s.over(s.ramp(warts, 0.72, 0.95), 0xB87E7C, 0.40)
        s.over(s.near(knobs, 0.20, 0.58), 0x5E5262, 0.80)
        s.over(s.near(pits, 0.10, 0.34), 0x3A1826, 0.85)
        s.over(s.near(eyes, 0.15, 0.42), 0x4A1E2C, 0.80)
        s.over(s.ramp(s.y, -7.25, -7.90), 0x9CA2A4, 0.80)
        # Close-set rings, deeper towards the tail.
        band = s.folds(s.add(s.y, s.mul(s.n.noise(0.5, 3), 0.9)), 6.2, 0.5, 0.4)
        s.over(s.ramp(band, 0.28, 0.02), 0x4A1E2C, 0.60)
        s.aged(grain, 0x240C14, 0xDEB0A8)
        s.raise_(s.ramp(band, 0.0, 0.5), 0.9)
        s.raise_(ridge, 1.3)
        s.raise_(warts, 0.55)
        s.raise_(grain, 0.35)
        s.gloss(s.near(knobs, 0.16, 0.4), -0.14)
        s.scales(5.5, 0x3E161C, 0xFFE4D8, dark=0.52, lit=0.70, depth=0.7, stretch=(1.0, 1.4, 1.0))
        s.over(s.near([p + (p - Vector((0, p.y, 1.2))).normalized() * 0.2 for p in knobs], 0.10, 0.30), 0xB4AEBC, 0.80)
        return s.done(0.13)

    def ring(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(3.0, 0.44, 0.66), 0x6E6A78, 0.55)
        s.over(s.blot(6.0, 0.55, 0.70), 0xD2D6D4, 0.50)
        s.raise_(s.beads(7.0), 1.0)
        return s.done(0.05)

    def gullet(n, c, r):
        s = Skin(n, c, r)
        s.over(s.ramp(s.y, -7.5, -5.6), 0x0C0616, 0.92)
        k = s.folds(s.y, 13.0, 1.4, 1.4)
        s.over(s.inv(k), 0x2A1848, 0.65)
        s.over(s.blot(3.2, 0.54, 0.68), 0x9A84D0, 0.55)
        s.raise_(k, 1.0)
        s.raise_(s.beads(6.0), 0.4)
        return s.done(0.10)

    def horn(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(2.4, 0.45, 0.66), 0xB8886A, 0.55)
        k = s.folds(s.add(s.x, s.mul(s.y, 0.6)), 30.0, 1.0, 2.4)
        s.over(s.inv(k), 0x7A4A38, 0.25)
        s.raise_(k, 1.0)
        return s.done(0.012)

    material(HIDE, 0xC48078, 0.42, custom=hide, grime=(0x18070D, 0.88), bevel=0, grime_size=0.7)
    material(RING, 0x8C8C98, 0.28, custom=ring, grime=(0x16121E, 0.8), bevel=0, grime_size=0.35)
    material(GULLET, 0x665898, 0.18, custom=gullet, grime=(0x08040E, 0.8), bevel=0, grime_size=0.8)
    material(FANG, 0xC6A286, 0.24, custom=horn, grime=(0x4A2A26, 0.8), bevel=0, grime_size=0.3)
    material(EYE, 0x3A3E5C, 0.08, vary=(0x10101C, 4.0, 0.9), bevel=0)


# ------------------------------------------------------------------- motion

N = len(JOINTS)
HEIGHT = [curve(BODY, y)[0] for y in JOINTS]


def solve(v, grounded=True):
    """v gives each joint a place (sideways, along, up) and a girth."""
    pts = [(v["side"][i], v["along"][i], v["up"][i]) for i in range(N)]
    sizes = []
    for i in range(N):
        a, b = max(0, i - 1), min(N - 1, i + 1)
        near = (Vector(pts[b]) - Vector(pts[a])).length / (JOINTS[b] - JOINTS[a])
        sizes.append((v["wide"][i], min(1.3, max(0.35, near)), v["tall"][i]))
    pose = WORM.lay(WORM.knots(pts), lambda t: sizes[round(t * (N - 1))], v.get("roll", 0.0))
    g = v.get("gape", 0.0)
    w, l, h = pose["spine_1"]["size"]
    pose["spine_1"]["size"] = (w * (1 + 0.8 * g), l * (1 + 0.3 * g), h * (1 + g))
    nod = v.get("nod", 0.0)  # the head turns further than the neck
    if nod:
        pose["spine_1"]["turn"] = Quaternion((1, 0, 0), math.radians(nod)) @ pose["spine_1"]["turn"]
    if grounded:
        # Start below the floor so act() plants the lowest point of each arch.
        pose["root"] = {"move": (0, 0, -1)}
    return pose


def lay_on(line):
    """Joints along a side view [(along, up), ...], spaced as in the rest pose."""
    keyed = [(k, *p) for k, p in enumerate(line)]
    fine = [Vector((0, *curve(keyed, k * (len(line) - 1) / 160))) for k in range(161)]
    run = [0]
    for a, b in zip(fine, fine[1:]):
        run.append(run[-1] + (b - a).length)
    out = []
    for y in JOINTS:
        want = run[-1] * (y - JOINTS[0]) / (JOINTS[-1] - JOINTS[0])
        j = next((k for k, r in enumerate(run) if r >= want), 160)
        out.append(fine[j])
    low = min(p.z for p in out)
    return {"along": tuple(0.93 * p.y for p in out), "up": tuple(low + 0.94 * (p.z - low) - 0.08 for p in out)}


def lay_in(line):
    """Joints along points from the lips to the tip of the tail."""
    keyed = [(k, *p) for k, p in enumerate(line)]
    fine = [Vector(curve(keyed, k * (len(line) - 1) / 160)) for k in range(161)]
    run = [0]
    for a, b in zip(fine, fine[1:]):
        run.append(run[-1] + (b - a).length)
    out = [fine[next(k for k, r in enumerate(run) if r >= run[-1] * (y + 8.2) / 16.95)] for y in JOINTS]
    return {"side": tuple(p.x for p in out), "along": tuple(p.y for p in out), "up": tuple(p.z for p in out)}


ONES, ZERO = (1.0,) * N, (0.0,) * N
BASE = {"side": ZERO, "wide": ONES, "tall": ONES, "gape": 0.0, "nod": 0.0, "roll": 0.0}
# Lips to tail tip, measured from all eight views of the sprites at once: the
# five frames of the crawl, a wave that runs down the body.
CRAWL = [BASE | lay_in(line) for line in (
    [(-1.1, -6.7, 2.4), (-1.8, -3.4, 2.3), (-1.3, -0.5, 1.6), (0, 2, 1.1), (1.1, 4.6, 1), (1.6, 6.9, 1.3), (2.9, 8.5, 0.8)],
    [(1.5, -6.5, 2.4), (-0.6, -3.2, 3), (-1.9, -0.2, 2.8), (-2, 2.3, 2), (-1.3, 4.3, 1.1), (-0.1, 6, 0.6), (1.5, 7.6, 1.1)],
    [(1.3, -6.8, 1.3), (1.1, -3.4, 2.7), (0, -0.4, 3.1), (-1.4, 2.3, 2.9), (-2.2, 4.8, 2.3), (-1.9, 6.9, 1.5), (-0.8, 8.3, 0.3)],
    [(0, -6.9, 1.4), (1.5, -3.7, 2), (2, -0.9, 2.4), (1.2, 1.9, 2.7), (-0.3, 4.3, 2.6), (-1.6, 6.4, 2.4), (-1.9, 8.4, 1.5)],
    [(-2.2, -6.8, 1.9), (-0.7, -3.4, 1.8), (0.9, -0.8, 1.6), (1.7, 1.9, 1.9), (1.9, 4.3, 2.2), (1.5, 6.5, 2), (0.4, 8.6, 2)],
)]
READY = CRAWL[0]


def cycle(poses, x):
    """A smooth loop through several poses."""
    n = len(poses)
    i, t = int(x * n) % n, (x * n) % 1
    a, b, c, d = (poses[(i + k) % n] for k in (-1, 0, 1, 2))
    h = lambda p, q, r, s: 0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
    return {k: tuple(h(*v) for v in zip(a[k], b[k], c[k], d[k])) if isinstance(b[k], tuple) else h(a[k], b[k], c[k], d[k]) for k in b}


def with_(v, **more):
    return v | {k: tuple(f(i, x) for i, x in enumerate(v[k])) for k, f in more.items()}


def idle(x):
    """Head raised and swaying like a snake; the jaws work."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    c = lambda k, p=0.0: w(k, p) - w(0, p)
    front = lambda i: max(0, 1 - i / 4) ** 1.4
    return solve(with_(READY, side=lambda i, a: a + 1.5 * front(i) * w(1, -i * 0.05) + 0.5 * (i / 7) ** 2 * c(2, 0.3), up=lambda i, a: a + 0.35 * front(i) * w(2, -i * 0.05),
                       along=lambda i, a: a - 0.35 * front(i) * c(2, 0.25), wide=lambda i, a: 1 + 0.03 * w(2, -i * 0.08), tall=lambda i, a: 1 + 0.03 * w(2, -i * 0.08)) | {"gape": 0.05 + 0.07 * w(3, 0.2), "nod": 7 * w(2, 0.4) - 7 * w(0, 0.4)})


def walk(x):
    v = cycle(CRAWL, x)
    return solve(v | {"gape": 0.04 * sin(TAU * x)})


# It springs off the ground and hangs by its jaws, at one spot, while the
# raised tail scythes from its right side to its left and back.
SWEEP = [BASE | lay_in(line) for line in (
    [(0.4, -1.1, 3.5), (-1, 0.7, 5.6), (-2.7, 2.2, 7.9), (-3.6, 4.4, 9.2), (-4.8, 6.5, 10.2), (-6.6, 7.8, 11.1), (-9, 7.8, 11.9)],
    [(0, -1.3, 3.7), (0.3, 1.5, 5.4), (0.5, 4.1, 6.9), (0.5, 6.3, 8.6), (0.6, 8.6, 9.5), (0.5, 10.9, 10.5), (0.7, 12.5, 12.4)],
    [(0.3, -0.9, 2.6), (0.2, 1.2, 5.2), (0.8, 3.9, 7.1), (1.2, 5.5, 9.1), (2.2, 7.6, 9.8), (3.1, 9.5, 11), (3.8, 11.6, 12)],
    [(0.1, -0.9, 3), (0.5, 1.3, 5.1), (0.5, 3.8, 7.2), (0.4, 6.1, 8.9), (0.6, 8.5, 10.1), (0.6, 10.6, 11.2), (-1.5, 11.4, 12.3)],
    [(0.1, -1.2, 3.2), (0.2, 1, 5.3), (-0.1, 3.7, 7.2), (-0.9, 6.2, 8.9), (-2, 8.1, 10.5), (-3.6, 8.7, 12), (-5.3, 10.1, 12.2)],
)]
BITE = track([
    (0.00, "l", READY),
    (0.16, "s", with_(READY, along=lambda i, a: a + 1.8 * (1 - i / 7), up=lambda i, a: a + 1.3 * max(0, 1 - i / 3), side=lambda i, a: a - 1.2 * (i / 7) ** 2) | {"gape": 0.15, "nod": -10.0}),
    (0.34, "i", SWEEP[0] | {"gape": 0.42, "nod": 6.0}),
    (0.44, "o", with_(SWEEP[0], up=lambda i, a: a - 0.25 * (1 - i / 7)) | {"gape": -0.16, "nod": 0.0}),
    (0.60, "s", SWEEP[1] | {"gape": 0.14, "roll": 14.0}),
    (0.74, "s", SWEEP[2] | {"gape": -0.14, "roll": 22.0}),
    (0.90, "s", SWEEP[3] | {"gape": 0.16, "roll": 6.0}),
    (1.06, "s", SWEEP[4] | {"gape": -0.14, "roll": -8.0}),
    (1.20, "s", with_(SWEEP[4], up=lambda i, a: 0.75 * a + 0.9 * max(0, 1 - i / 3)) | {"gape": 0.20, "nod": -8.0, "roll": 0.0}),
    (1.65, "b", READY)], lag={"roll": 0.02})
SHRUNK = BASE | {"along": (-2.6, -1.7, -0.9, -0.1, 0.9, 1.9, 3.0, 4.2), "up": (1.25, 1.35, 1.35, 1.15, 0.85, 0.65, 0.5, 0.45), "side": (0.7, 0.1, -0.5, -0.8, -0.6, 0.0, 0.7, 1.0),
                 "wide": (1.02, 1.08, 1.12, 1.10, 1.02, 0.95, 0.90, 0.85), "tall": (0.72, 0.74, 0.78, 0.76, 0.72, 0.70, 0.70, 0.70), "gape": 0.05, "roll": 24.0}
DIE = track([
    (0.00, "l", READY),
    (0.12, "o", with_(CRAWL[3], up=lambda i, a: a + 1.0 * max(0, 1 - i / 3)) | {"gape": 0.5, "nod": -16.0}),
    (0.28, "s", with_(CRAWL[3], up=lambda i, a: a + 0.8 * max(0, 1 - i / 3)) | {"gape": 0.35, "nod": -6.0, "roll": 4.0}),
    (0.54, "s", CRAWL[1] | {"gape": 0.45, "nod": -6.0, "roll": 10.0}),
    (0.72, "i", BASE | lay_on([(-6.4, 1.6), (-3.6, 1.5), (-0.4, 1.3), (3.0, 1.0), (6.8, 0.7)]) | {"side": (1.2, -0.2, -1.2, -0.8, 0.6, 1.2, 0.3, -0.8), "roll": 18.0, "gape": 0.1}),
    (0.84, "o", BASE | lay_on([(-5.4, 1.9), (-2.6, 1.8), (0.2, 1.7), (2.8, 1.1), (5.8, 0.8)]) | {"side": (0.4, 0.5, -0.8, -1.3, -0.1, 1.1, 1.0, 0.0), "roll": 20.0, "gape": 0.25}),
    (1.60, "s", SHRUNK)])


def build():
    # (degrees from the top, y, radius); the plate sets most of them in rows.
    knobs = [(s * t + 5 * sin(3 * k + s), y, r) for s in (-1, 1) for k, (t, y, r) in enumerate((
        (66, -6.7, 0.30), (54, -5.5, 0.27), (60, -4.4, 0.30), (52, -3.2, 0.25), (60, -2.0, 0.27), (54, -0.8, 0.23), (60, 0.4, 0.24), (54, 1.6, 0.20), (60, 2.8, 0.20), (54, 4.0, 0.17), (60, 5.2, 0.16), (54, 6.4, 0.13), (112, -6.2, 0.24), (116, -4.6, 0.22), (112, -2.4, 0.21), (116, -0.2, 0.18), (112, 2.0, 0.16)))]
    pits = [(s * t, y, r) for s in (-1, 1) for t, y, r in ((30, -5.6, 0.12), (20, -5.1, 0.14), (38, -4.7, 0.10), (84, -5.6, 0.11), (90, -4.9, 0.09))]
    on = lambda rows: [WORM.at(math.radians(t), y) for t, y, *_ in rows]
    eyes = [(s * 30, -6.5) for s in (-1, 1)]
    paints(on(pits), on(knobs), on(eyes))
    arm = rig("rig", WORM.bones)
    m = Mesh(R)
    stations = [-8.2, -8.1, -7.95, -7.65, -7.3] + [-6.95 + 0.28 * k for k in range(52)] + [7.65, 8.1, 8.45, 8.66, 8.75]
    WORM.skin(m, stations, MAW, HIDE, RING, GULLET, gum=2)

    # The lip is a ring of fine ribs, like a drawn-up purse.
    m.bone = "spine_1"
    for i in range(84):
        a = (i + 0.25 * sin(i * 4.3)) * TAU / 84
        m.xf = Matrix.Translation((0, 0, 1.75)) @ Matrix.Rotation(a, 4, "Y")
        m.ball((0, -8.24, 1.61), (0.070, 0.14 + 0.02 * sin(i * 7.7), 0.165 + 0.02 * sin(i * 3.1)), RING, 6, 5)
    m.xf = Matrix()
    # The plate's fangs: long hooks hang from above, short ones stand below.
    rows = [(k * 17 + 4 * sin(k * 2.9), 1.42 * (1 - 0.055 * abs(k)) * (1 + 0.16 * sin(k * 4.1 + 1)), 0.165) for k in range(-4, 5)]
    rows += [(180 + k * 15 + 4 * sin(k * 3.7), 0.92 * (1 + 0.28 * sin(k * 2.3)), 0.135) for k in range(-6, 7)]
    for turn, long, thick in rows:
        a = math.radians(turn)
        out = Vector((sin(a), 0, cos(a)))
        root = Vector((0, -8.10, 1.75)) + out * 1.42
        way = Vector((-0.45 * sin(a), 0, -1 if cos(a) > 0 else 1)).normalized()
        fang(m, root - way * 0.1, root + way * long + Vector((0, 0.16 * long, 0)), (0, -0.30 * long, 0), thick, FANG, 8, 6)
    for i in range(16):
        a = (i + 0.2 * sin(i * 3.3)) * TAU / 16
        out = Vector((sin(a), 0, cos(a)))
        root = Vector((0, -7.2, 1.72)) + out * 1.2
        m.bone = WORM.bone(-7.2)
        fang(m, root, root - out * 0.45 + Vector((0, -0.14, 0)), (0, -0.05, 0), 0.085, FANG, 6, 3)

    for turn, y, r in knobs:  # grey nodules with a dimple
        m.xf, m.bone = WORM.frame(math.radians(turn), y), WORM.bone(y)
        m.lathe([(-0.14, r * 1.7), (r * 0.35, r * 1.18), (r * 0.82, r * 0.86), (r * 1.02, r * 0.52), (r * 0.94, r * 0.28), (r * 0.70, 0.0)], HIDE, axis="z", sides=14, flow=1)
    for turn, y, r in pits:
        m.xf, m.bone = WORM.frame(math.radians(turn), y), WORM.bone(y)
        m.lathe([(-0.10, r * 2.0), (r * 0.30, r * 1.4), (r * 0.42, r * 1.05), (r * 0.1, r * 0.7, EYE), (-0.05, 0.0)], HIDE, axis="z", sides=9, flow=1)
    for turn, y in eyes:  # a small lidded eye above each corner of the maw
        m.xf, m.bone = WORM.frame(math.radians(turn), y), WORM.bone(y)
        m.ball((0, 0, 0.0), (0.17, 0.21, 0.13), EYE, 12, 8)
        m.lathe([(-0.10, 0.36), (0.05, 0.29), (0.11, 0.22), (0.05, 0.17), (-0.10, 0.14), (-0.10, 0.36)], HIDE, axis="z", sides=14, caps=False, flow=1, squash=(0.9, 1.15))
    m.xf = Matrix()

    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=1.0)

    act(arm, "idle", 3.0, idle, loop=True)
    act(arm, "walk", 0.72, walk, loop=True)
    act(arm, "bite", 1.75, lambda t: solve(BITE(t), grounded=False))
    act(arm, "die", 1.6, lambda t: solve(DIE(t)))
    hold(arm, "dead", solve(SHRUNK))


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_HYPERWORM"], "rig": "own",
                      "inferred": ["belly", "throat beyond the second teeth", "motion between the original frames"]})}
USES = ["creature_parts.py", "worm_parts.py"]
