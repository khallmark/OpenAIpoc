"""Multiworm. The 07MLTWRM plate gives the maw, fangs and lumpy hide, its
autopsy plate the flank stubs and blunt tail; the sprites give the flat,
tapering body and every action, from bunched up to stretched out."""

from worm_parts import *

R = "multiworm"
HIDE, LIP, GULLET, FANG = f"{R}.hide", f"{R}.lip.gill", f"{R}.gill", f"{R}.claw"

# along, centre height, half width, half height
BODY = [(-19.0, 4.0, 5.9, 3.4), (-18.4, 4.05, 6.5, 3.85), (-17.0, 4.1, 6.9, 4.05), (-14.0, 4.2, 7.0, 4.2), (-10.5, 4.0, 6.5, 4.0), (-6.0, 3.6, 5.5, 3.5),
        (-1.0, 3.1, 4.5, 2.95), (4.0, 2.6, 3.6, 2.4), (8.0, 2.3, 3.0, 2.0), (10.8, 2.1, 2.5, 1.7), (12.0, 2.05, 1.5, 1.05), (12.3, 2.05, 0.3, 0.2)]
JOINTS = [-16.0, -12.0, -8.5, -5.0, -1.5, 2.0, 5.5, 9.0]
WORM = Worm(BODY, JOINTS, sides=40, rough=0.16, corner=3.2)
MAW = [(-19.35, 4.0, 5.35, 2.95), (-19.2, 4.0, 4.75, 2.45), (-18.4, 4.0, 4.4, 2.2), (-16.5, 4.05, 4.3, 2.25), (-13.5, 4.1, 3.7, 2.0), (-11.0, 4.1, 2.4, 1.4), (-9.6, 4.1, 0.9, 0.6)]


def paints(sores):
    def hide(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.42, 0.40, 0.62), 0x424416, 0.75)
        s.over(s.blot(0.95, 0.50, 0.66, distort=0.8), 0x8E8236, 0.60)
        # The sprites are flecked with red all over, most at both ends.
        ends = s.n.math("MAXIMUM", s.ramp(s.y, -14.6, -17.6), s.ramp(s.y, 8.4, 11.2))
        s.over(s.mul(s.blot(1.15, 0.53, 0.62, 0.7, 0.9), s.ramp(s.z, 0.6, 2.5)), 0x7A281C, 0.85)
        s.over(ends, 0x782A1E, 0.80)
        s.over(s.ramp(s.z, 1.9, 0.3), 0x3C3818, 0.60)
        ridge = s.folds(s.add(s.mul(s.y, 0.55), s.mul(s.n.noise(0.35, 3), 5.0)), 3.2, 1.8, 0.32)
        s.over(s.ramp(ridge, 0.42, 0.10), 0x2E300C, 0.62)
        warts, grain = s.beads(1.25), s.beads(3.6)
        s.over(s.ramp(grain, 0.55, 0.28), 0x2A2C0A, 0.50)
        s.over(s.ramp(warts, 0.72, 0.95), 0xA0844A, 0.40)
        s.over(s.near(sores, 0.35, 1.05), 0x96362A, 0.75)
        # Shallow rings, as the bunched body shows them.
        band = s.folds(s.add(s.y, s.mul(s.n.noise(0.18, 3), 2.4)), 2.05, 0.5, 0.2)
        s.over(s.ramp(band, 0.26, 0.02), 0x3A300C, 0.55)
        s.aged(grain, 0x1C1808, 0xC4AA66)
        s.raise_(s.ramp(band, 0.0, 0.45), 0.9)
        s.raise_(ridge, 0.8)
        s.raise_(warts, 0.55)
        s.raise_(grain, 0.30)
        s.gloss(s.blot(0.8, 0.45, 0.7), -0.06)
        s.scales(2.5, 0x14160A, 0xF0E0A0, dark=0.80, lit=0.60, depth=0.7, stretch=(1.0, 1.0, 1.35))
        return s.done(0.34)

    def lip(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(1.3, 0.44, 0.64), 0x6A1A18, 0.75)
        s.over(s.blot(2.6, 0.54, 0.68), 0xB8545C, 0.6)
        s.over(s.ramp(s.n.attr(), -18.9, -18.1), 0x7A3A22, 0.75)
        k = s.folds(s.add(s.mul(s.x, 0.9), s.mul(s.z, 0.5)), 8.0, 2.4, 0.9)
        s.over(s.inv(k), 0x4A0A16, 0.40)
        g = s.beads(3.4)
        s.raise_(k, 0.7)
        s.raise_(g, 0.6)
        return s.done(0.20)

    def gullet(n, c, r):
        s = Skin(n, c, r)
        s.over(s.ramp(s.y, -18.6, -13.5), 0x2A040C, 0.92)
        k = s.folds(s.y, 4.2, 1.4, 0.6)
        s.over(s.inv(k), 0x3A0612, 0.6)
        s.raise_(k, 1.0)
        s.raise_(s.beads(2.6), 0.4)
        return s.done(0.25)

    def horn(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(1.6, 0.42, 0.66), 0xA07A58, 0.55)
        k = s.folds(s.add(s.x, s.mul(s.y, 0.6)), 11.0, 1.0, 1.2)
        s.over(s.inv(k), 0x7A5238, 0.30)
        s.raise_(k, 1.0)
        return s.done(0.03)

    material(HIDE, 0x867838, 0.52, custom=hide, grime=(0x121006, 0.88), bevel=0, grime_size=2.0)
    material(LIP, 0x842640, 0.26, custom=lip, grime=(0x24040C, 0.8), bevel=0, grime_size=1.1)
    material(GULLET, 0x8E1A30, 0.38, custom=gullet, grime=(0x140206, 0.8), bevel=0, grime_size=2.2)
    material(FANG, 0xC09A74, 0.26, custom=horn, grime=(0x5A2A1C, 0.85), bevel=0, grime_size=0.9)


# ------------------------------------------------------------------- motion

HEIGHT = [curve(BODY, y)[0] for y in JOINTS]
N = len(JOINTS)


def solve(v):
    """v holds one place, height and girth per joint."""
    pts, sizes = [], []
    along, tall, wide, side, lift = v["along"], v["tall"], v["wide"], v["side"], v["lift"]
    for i in range(N):
        pts.append((side[i], along[i], HEIGHT[i] * tall[i] + lift[i]))
    for i in range(N):
        a, b = max(0, i - 1), min(N - 1, i + 1)
        near = (Vector(pts[b]) - Vector(pts[a])).length / (JOINTS[b] - JOINTS[a])
        sizes.append((wide[i], min(1.25, max(0.45, near)), tall[i]))
    pose = WORM.lay(WORM.knots(pts), lambda t: sizes[round(t * (N - 1))], v.get("roll", 0.0))
    if "gape" in v:  # the lips stretch without moving the neck
        w, l, h = pose["spine_1"]["size"]
        pose["spine_1"]["size"] = (w * (1 + 0.25 * v["gape"]), l * (1 + 0.12 * v["gape"]), h * (1 + v["gape"]))
    # Let act() lift the lowest point onto the floor even in the bunched pose.
    pose["root"] = {"move": (0, 0, -1)}
    return pose


ONES, ZERO = (1.0,) * N, (0.0,) * N
LONG = {"along": tuple(JOINTS), "tall": ONES, "wide": ONES, "side": ZERO, "lift": ZERO, "gape": 0.0}
BUNCH = {"along": (-6.3, -3.4, -1.5, 0.3, 2.1, 3.9, 5.8, 7.6), "wide": (0.80, 0.95, 1.15, 1.32, 1.42, 1.40, 1.15, 0.95), "tall": (0.95, 1.00, 1.15, 1.42, 1.62, 1.50, 1.20, 1.00), "side": ZERO, "lift": ZERO, "gape": 0.0}
SLACK = LONG | {"tall": (0.80, 0.80, 0.80, 0.82, 0.84, 0.86, 0.88, 0.90), "wide": (1.07, 1.10, 1.11, 1.10, 1.09, 1.08, 1.06, 1.04), "side": (0.6, 0.2, -0.2, -0.4, -0.3, 0.1, 0.6, 1.2), "gape": 0.12}


def with_(v, **more):
    """Change one pose by functions of the joint number."""
    return v | {k: tuple(f(i, x) for i, x in enumerate(v[k])) for k, f in more.items()}


def idle(x):
    """Bunched up and breathing; the head feels from side to side."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    return solve(with_(BUNCH, tall=lambda i, a: a * (1 + 0.045 * w(2, -i * 0.07)), wide=lambda i, a: a * (1 + 0.028 * w(2, 0.12 - i * 0.07)),
                       side=lambda i, a: 1.0 * (1 - i / 7) ** 2 * w(1, -i * 0.03) + 0.35 * (i / 7) ** 2 * w(1, 0.4), lift=lambda i, a: 0.35 * (1 - i / 7) ** 3 * max(0, w(1, 0.3)),
                       along=lambda i, a: a - 0.45 * (1 - i / 7) * w(1, 0.2)) | {"gape": 0.05 + 0.07 * w(2, 0.35)})


def rest(x):
    """Stretched out: slow breath, a twitch of the tail."""
    w = lambda k, p=0.0: sin(TAU * (k * x + p)) - sin(TAU * p)
    return solve(with_(LONG, tall=lambda i, a: a * (1 + 0.03 * w(2, -i * 0.05)), wide=lambda i, a: a * (1 + 0.018 * w(2, 0.1 - i * 0.05)), side=lambda i, a: 0.9 * (i / 7) ** 3 * w(1, 0.1) + 0.5 * (1 - i / 7) ** 3 * w(1, 0.0))
                 | {"gape": 0.05 * w(2, 0.3)})


def walk(x):
    """One hump travels from the neck to the tail. The part ahead of it is
    thrown forward, the part behind is dragged up, and the head sways."""
    at = -1.2 + 9.6 * x
    h = lambda i: math.exp(-((i - at) / 1.25) ** 2)
    slide = lambda i: -1.7 * smoothstep(-1.6, 1.6, at - i) + 1.7 * x
    w = lambda k, p=0.0: sin(TAU * (k * x + p))
    return solve(with_(LONG, along=lambda i, a: a + slide(i), tall=lambda i, a: a * (1 + 0.34 * h(i)) * (1 - 0.06 * h(i + 2) - 0.06 * h(i - 2)), wide=lambda i, a: a * (1 + 0.07 * h(i)),
                       side=lambda i, a: 0.55 * w(1, -i * 0.11) * (0.4 + 0.6 * abs(i - 3.5) / 3.5), lift=lambda i, a: 0.5 * h(0) * (1 - i / 7) ** 4) | {"gape": 0.10 * h(0)})


def spit(t):
    """It sucks back, a swelling runs up to the jaw, and the maw bursts open."""
    f = track([
        (0.00, "l", LONG | {"swell": 0.0, "at": 4.5}),
        (0.26, "s", with_(LONG, along=lambda i, a: a + 1.5 * (1 - i / 7) ** 1.2, lift=lambda i, a: -0.15 * (i < 2)) | {"swell": 0.14, "at": 3.2, "gape": -0.18}),
        (0.44, "s", with_(LONG, along=lambda i, a: a + 1.9 * (1 - i / 7) ** 1.2, lift=lambda i, a: 0.5 * (1 - i / 7) ** 3) | {"swell": 0.24, "at": 1.5, "gape": -0.12}),
        (0.53, "i", with_(LONG, along=lambda i, a: a - 1.5 * (1 - i / 7) ** 1.5, lift=lambda i, a: 1.3 * (1 - i / 7) ** 4) | {"swell": 0.22, "at": 0.7, "gape": 0.42}),
        (0.66, "o", with_(LONG, along=lambda i, a: a - 1.1 * (1 - i / 7) ** 1.5, lift=lambda i, a: 1.1 * (1 - i / 7) ** 4) | {"swell": 0.12, "at": 1.0, "gape": 0.30}),
        (1.15, "b", LONG | {"swell": 0.0, "at": 1.6})])(t)
    k = lambda i: f["swell"] * math.exp(-((i - f["at"]) / 1.15) ** 2)
    return solve(with_(f, tall=lambda i, a: a * (1 + k(i)), wide=lambda i, a: a * (1 + 0.4 * k(i))))


def front(k, hump, wide=0.12):
    """The jaws where the stretched body has them, the tail drawn in to k."""
    g = lambda i: math.exp(-((i - 4.0) / 1.9) ** 2)
    return with_(LONG, along=lambda i, a: JOINTS[0] + (a - JOINTS[0]) * k, tall=lambda i, a: a + hump * g(i), wide=lambda i, a: a + wide * g(i))


# The original throws the head out first and pulls the tail in last.
STRETCH = track([(0.0, "l", BUNCH), (0.10, "s", with_(BUNCH, tall=lambda i, a: a * 1.05, along=lambda i, a: a + 0.4) | {"gape": -0.1}), (0.22, "s", front(0.68, 0.42, 0.22)), (0.42, "s", front(0.76, 0.30)), (0.74, "o", with_(LONG, along=lambda i, a: a + 0.7 * i / 7) | {"gape": 0.10}), (1.05, "s", LONG)])
GATHER = track([(0.0, "l", LONG), (0.12, "s", with_(LONG, along=lambda i, a: a - 0.5 * (1 - i / 7), tall=lambda i, a: a * 0.96)), (0.36, "s", front(0.76, 0.28)), (0.55, "s", front(0.68, 0.42, 0.22)),
                (0.90, "s", with_(BUNCH, along=lambda i, a: a - 8.6)), (0.98, "s", with_(BUNCH, along=lambda i, a: a - 8.4, tall=lambda i, a: a * 0.95, wide=lambda i, a: a * 1.03)), (1.40, "s", BUNCH)])
# It jerks up as the hide bursts, drops, and the air goes out of it.
DIE = track([
    (0.00, "l", LONG),
    (0.13, "o", with_(LONG, lift=lambda i, a: 0.8 * (1 - i / 7) ** 2, along=lambda i, a: a + 1.4 * (1 - i / 7), tall=lambda i, a: a * (1.10 + 0.16 * (i == 2 or i == 3)), side=lambda i, a: -1.0 * (1 - i / 7) ** 2) | {"gape": 0.22}),
    (0.30, "s", with_(LONG, lift=lambda i, a: 0.5 * (1 - i / 7) ** 2 + 0.5 * (i / 7) ** 3, along=lambda i, a: a + 1.0 * (1 - i / 7), side=lambda i, a: 0.9 * (1 - i / 7) ** 2 - 1.2 * (i / 7) ** 2) | {"gape": 0.18}),
    (0.48, "i", with_(LONG, tall=lambda i, a: 0.84, wide=lambda i, a: 1.09, side=lambda i, a: 0.5 * (1 - i / 7) + 0.8 * (i / 7) ** 2) | {"gape": 0.05}),
    (0.60, "o", with_(LONG, tall=lambda i, a: 0.98, wide=lambda i, a: 1.03, lift=lambda i, a: 0.35 * (1 - i / 7), side=lambda i, a: 0.6 * (1 - i / 7) + 1.0 * (i / 7) ** 2) | {"gape": 0.22}),
    (0.74, "i", with_(LONG, tall=lambda i, a: 0.88, wide=lambda i, a: 1.07, side=lambda i, a: 0.6 * (1 - i / 7) + 1.1 * (i / 7) ** 2) | {"gape": 0.08}),
    (1.60, "o", SLACK)])


def build():
    # Craters behind the jaw and up the back. (degrees from the top, y, radius)
    craters = [(s * t, y, r) for s in (-1, 1) for t, y, r in ((50, -13.4, 0.50), (66, -12.0, 0.40), (41, -11.4, 0.34), (71, -14.4, 0.34), (57, -9.6, 0.85), (30, -14.2, 0.26))]
    stubs = [(s * t, y + 0.6 * s, r, l) for s in (-1, 1) for t, y, r, l in ((82, -11.5, 0.52, 1.1), (96, -7.6, 0.58, 1.3), (78, -4.0, 0.46, 0.9), (94, -0.6, 0.52, 1.2), (84, 3.0, 0.46, 1.0), (98, 6.2, 0.42, 1.0), (80, 9.4, 0.36, 0.8))]
    stubs += [(14, -12.8, 0.44, 0.65), (-22, -9.5, 0.50, 0.95), (30, -6.5, 0.44, 0.7), (-8, -3.4, 0.48, 0.8), (24, 0.8, 0.40, 0.6), (-26, 3.6, 0.40, 0.7)]
    paints([WORM.at(math.radians(t), y) for t, y, _ in craters])
    arm = rig("rig", WORM.bones)
    m = Mesh(R)
    stations = [-19.0, -18.7, -18.2, -17.4] + [-16.6 + 0.62 * k for k in range(43)] + [10.2, 11.0, 11.6, 12.05, 12.3]
    WORM.skin(m, stations, MAW, HIDE, LIP, GULLET, gum=3)

    # The plate's fangs differ: one huge canine in front, then uneven hooks.
    # (degrees from the top, left is positive; length; thickness; lean)
    fangs = [(8, 3.3, 0.60, 0.1), (-12, 4.3, 0.86, -0.15), (24, 2.4, 0.56, 0.2), (-33, 2.5, 0.60, -0.1), (39, 2.7, 0.58, 0.0), (-50, 1.9, 0.50, 0.2), (55, 1.7, 0.46, -0.2), (-68, 1.3, 0.38, 0.1), (71, 1.5, 0.40, 0.2),
             (172, 1.6, 0.46, 0.2), (-167, 2.4, 0.62, -0.1), (153, 2.1, 0.50, -0.2), (-149, 1.3, 0.40, 0.3), (136, 1.2, 0.38, 0.1), (-132, 1.7, 0.44, -0.2), (118, 1.4, 0.36, 0.1), (-114, 0.9, 0.28, 0.0), (102, 0.8, 0.26, 0.1)]
    m.bone, m.mask = "spine_1", -19.0
    for turn, long, thick, lean in fangs:
        a = math.radians(turn)
        back = WORM.corner * abs(sin(a)) ** 3
        up = cos(a) > 0
        root = Vector((5.0 * sin(a), -18.95 + (0 if up else 0.12) + back, 4.0 + 2.72 * cos(a)))
        down = Vector((-0.20 * sin(a) + 0.25 * lean, 0, -1 if up else 1)).normalized()
        # The gum climbs the tooth instead of sitting on it like a bead.
        m.tube([root - down * 0.55, root - down * 0.2, root + down * 0.12, root + down * 0.34], lambda t, r=thick: r * [1.5, 1.72, 1.42, 1.02][round(t * 3)], LIP, sides=12)
        fang(m, root - down * 0.3, root + down * long + Vector((0, 0.16 * long, 0)), (0, -0.34 * long, 0), thick, FANG)
    for i in range(14):  # small teeth deeper in the throat
        a = (i + 0.5 + 0.2 * sin(i * 5.1)) * TAU / 14
        y = -14.8 + 0.5 * sin(i * 3.7)
        # Seat the roots in the wider throat where the cheeks turn back.
        station = y - WORM.back(a, y)
        z, rx, rz = curve(MAW, station)
        m.bone = WORM.bone(station)
        fang(m, ((rx + 0.2) * sin(a), y, z + (rz + 0.2) * cos(a)), (2.9 * sin(a), y - 0.9, 4.05 + 1.35 * cos(a)), (0, 0, 0), 0.24, FANG, 6, 3)

    def stub(turn, y, r, long, lean=0.45):
        """A torn-off sucker: a flared root, a waist and a raw, open end."""
        m.xf = WORM.frame(math.radians(turn), y)
        m.bone = WORM.bone(y)
        back = m.xf.to_3x3().inverted() @ Vector((0, 1, 0))
        path = [Vector((0, 0, -0.8)), Vector((0, 0, long * 0.15)) + back * 0.05, Vector((0, 0, long * 0.55)) + back * lean * long * 0.35, Vector((0, 0, long)) + back * lean * long]
        rows = m.tube(path, lambda t: r * [2.3, 1.5, 1.05, 0.78][round(t * 3)], HIDE, sides=14, caps=False)
        m.cap(rows[0], HIDE)
        tip, out = path[-1], (path[-1] - path[-2]).normalized()
        inv = m.xf.inverted()
        rim = [inv @ m.verts[i] for i in rows[-1]]
        ring = lambda f, k: [m.v(tip + out * f * r + (p - tip) * k) for p in rim]
        m.grid([rows[-1], ring(0.14, 0.80), ring(-0.30, 0.52), [m.v(tip - out * 0.45 * r)] * 14], LIP, wrap=True, flip=True)
        m.xf = Matrix()

    for s in stubs:
        stub(s[0], s[1], s[2] * 0.82, s[3] * 0.62)  # low, as the sprites' smooth outline asks
    first = len(m.verts)
    for turn, y, r in craters:
        m.xf = WORM.frame(math.radians(turn), y)
        m.bone = WORM.bone(y)
        m.lathe([(-0.35 - r * 0.8, r * 2.3), (r * 0.10, r * 1.6), (r * 0.36, r * 1.15), (r * 0.34, r * 0.88), (r * 0.1, r * 0.62, LIP), (-0.12, 0.0)], HIDE, axis="z", sides=12, flow=1)
        m.xf = Matrix()
    # The rims bend with the hide under them, so none lifts off when it bunches up.
    for i in range(first, len(m.verts)):
        m.weights[i] = WORM.bone(m.verts[i].y)

    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=2.5)

    act(arm, "idle", 3.4, idle, loop=True)
    act(arm, "walk", 1.0, walk, loop=True)
    act(arm, "prone", 3.0, rest, loop=True)
    act(arm, "spit", 1.2, spit)
    act(arm, "stretch", 1.1, lambda t: solve(STRETCH(t)))
    act(arm, "gather", 1.5, lambda t: solve(GATHER(t)))
    act(arm, "die", 1.7, lambda t: solve(DIE(t)))
    hold(arm, "dead", solve(SLACK))


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_MULTIWORM"], "rig": "own",
                      "inferred": ["belly", "throat beyond the first teeth", "motion between the original frames"]})}
USES = ["creature_parts.py", "worm_parts.py"]
