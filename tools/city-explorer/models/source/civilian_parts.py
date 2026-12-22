"""Bodies, heads, clothes and shoes shared by the eighteen civilians.

A civilian is two figures (man, woman), one head, one arm and one leg, all
taking a few numbers, dressed with drape(): one closed sheet that makes every
skirt, coat, shawl, bodice, sleeve band and boot shaft. A garment belongs to
the part it hangs from, so a coat goes with the body and a skirt with the
legs, and both still fit any other legs or body."""

from humanoid_parts import *

# (z, half width, half depth, centre y), like TRUNK but with the depth of a
# clothed civilian built in.
MAN = [(12.2, 1.75, 1.40, 0.15), (13.4, 2.10, 1.65, 0.15), (14.6, 1.95, 1.50, 0.10), (16.0, 1.92, 1.45, 0.05), (17.4, 2.25, 1.65, 0.0), (18.9, 2.60, 1.85, 0.05),
       (19.9, 2.55, 1.70, 0.10), (20.6, 2.0, 1.35, 0.15), (21.1, 1.25, 1.10, 0.15), (21.7, 0.92, 0.95, 0.10), (22.6, 0.86, 0.92, 0.0), (23.4, 0.82, 0.88, 0.0)]
WOMAN = [(12.2, 1.75, 1.45, 0.20), (13.3, 2.15, 1.65, 0.20), (14.4, 1.98, 1.50, 0.15), (16.2, 1.45, 1.12, 0.05), (17.4, 1.65, 1.25, 0.0), (18.9, 2.05, 1.40, 0.05),
         (19.9, 2.20, 1.35, 0.10), (20.6, 1.75, 1.12, 0.15), (21.1, 1.0, 0.92, 0.15), (21.7, 0.72, 0.76, 0.10), (22.6, 0.66, 0.72, 0.0), (23.4, 0.62, 0.70, 0.0)]


def figure(keys, bust=0.0, cloth=False):
    """Trunk surface. bust lifts two soft mounds on the front; cloth spans the
    hollow between them."""
    skin = torso(keys)

    def fn(u, z, lift=0.0):
        p = skin(u, z, lift)
        if bust and p.y < 0:
            x = abs(p.x) - 0.92
            p.y -= bust * math.exp(-((max(0, x) if cloth else x) / 0.75) ** 2 - ((z - 18.75) / 0.85) ** 2)
        return p
    return fn


def scaled(keys, k):
    """The same limb, thinner or thicker."""
    return [(v, r * k) for v, r in keys]


BARE = [(-0.075, 0.15), (-0.068, 0.45), (-0.045, 0.78), (-0.01, 1.0), (0.05, 1.08), *ARM[2:]]


# ----------------------------------------------------------------- clothes


def hang(p, follow=1.0, spread=1.5):
    """Weights of cloth that hangs from the waist: each side goes with its own
    leg, the middle stretches between them and the top stays on the trunk.
    A full skirt follows less and spreads the change over its whole width."""
    if p.z > 14.0:
        w = trunk_weight(p.z)
        return {w: 1.0} if isinstance(w, str) else w
    k = follow * smoothstep(13.8, 10.3, p.z)
    left = smoothstep(-spread, spread, p.x)
    shin = smoothstep(8.6, 6.4, p.z)
    w = {"hips": 1 - k}
    for s, side in (("l", left), ("r", 1 - left)):
        w[f"thigh_{s}"] = k * side * (1 - shin)
        w[f"shin_{s}"] = k * side * shin
    return {b: v for b, v in w.items() if v > 0}


def drape(m, fn, top, hem, mat, weight=hang, arc=None, thick=0.16, sides=28, rows=9):
    """Closed sheet of cloth between top(u) and hem(u) on the surface fn(u, v, lift).

    It goes all the way round, or spans arc = (from, to) degrees; arc may be a
    function of t, 0 at the top and 1 at the hem. weight is a bone, a dict or
    a function of the position."""
    top_ = top if callable(top) else lambda u: top
    hem_ = hem if callable(hem) else lambda u: hem
    arc_ = arc if callable(arc) else lambda t: arc or (0, 360)
    w = weight if callable(weight) else lambda p: weight
    rings = []
    for i in range(sides + 1 if arc else sides):
        face, back = [], []
        for k in range(rows + 1):
            t = k / rows
            u = lerp(*arc_(t), i / sides)
            v = lerp(top_(u), hem_(u), t)
            for row, lift in ((face, 0), (back, -thick)):
                p = fn(u, v, lift)
                row.append(m.v(p, w(p)))
        rings.append(face + back[::-1])
    if not arc:
        m.grid([*rings, rings[0]], mat, wrap=True)
        return
    m.grid(rings, mat, wrap=True)
    for ring, flip in ((rings[0], False), (rings[-1], True)):
        ids = [m.v(m.xf.inverted() @ m.verts[i], m.weights[i]) for i in ring]
        n = len(ids)
        m.grid([ids[: n // 2], ids[: n // 2 - 1 : -1]], mat, flip=not flip)


# -------------------------------------------------------------- body parts


def trunk(m, skin, mat):
    zs = [13.3, 13.8, 14.4, 15.0, 15.6, 16.2, 16.8, 17.5, 18.1, 18.7, 19.3, 19.9, 20.3, 20.6, 20.9, 21.2, 21.6, 22.1]
    loft(m, skin, zs, mat, trunk_weight, 24)


def hips(m, skin, mat):
    m.on("l").rigid("hips")
    rows = loft(m, skin, [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], mat, trunk_weight, 24)
    m.cap(rows[0], mat, flip=True)


def shoe(m, s, mat, long=2.6, wide=0.76, high=1.15, point=0.35):
    """Shoe or bare foot, heel to toe. point is the width left at the tip."""
    m.on(s)
    ankle = Vector(LIMBS["foot"][1])
    m.bone = f"foot_{s}"
    m.tube([ankle + Vector((0, 0.05, 0.9)), ankle, ankle + Vector((0, -0.05, -0.9))], lambda t: wide * lerp(0.80, 0.90, t), mat, sides=12,
           weight=lambda t: mix(f"shin_{s}", f"foot_{s}", t * 1.8))
    rows = []
    for t, w, h in [(0, 0.55, 0.80), (0.07, 0.90, 1.0), (0.26, 0.94, 1.08), (0.46, 1.0, 0.92), (0.68, 1.04, 0.72), (0.86, lerp(0.7, 0.95, point), 0.56), (1, point, 0.34)]:
        y = lerp(1.25, -long, t)
        x = 1.74 - 0.05 * y
        rows.append([m.v((x + w * wide * cos(a), y, h * high * max(0, sin(a)) ** 0.72)) for a in [pi * i / 10 for i in range(11)]])
    m.grid(rows, mat, wrap=True)
    m.f(rows[0][::-1], mat)
    m.f(rows[-1], mat)


def leg(m, s, mat, k=1.0, start=0):
    """Bare or trousered leg; start skips what a long skirt always hides."""
    m.on(s)
    limb(m, "thigh", "shin", scaled(LEG, k), mat, "hips", 22 if start == 0 else 14, 14, None, (start, 0.93))


def shaft(m, s, fn, top, hem, mat, bone, **more):
    """Band round a limb: boot shaft, cuff or cap sleeve."""
    m.on(s)
    drape(m, fn, top, hem, mat, weight=f"{bone}_{s}", sides=16, rows=more.pop("rows", 4), **more)


def arm(m, s, mat, k=1.0, end=1):
    """Arm with the shoulder that joins it to the trunk, bare or in a sleeve.
    A shorter end makes a short sleeve to wear over a thinner arm."""
    m.on(s)
    limb(m, "upperarm", "forearm", scaled(BARE, k), mat, f"clavicle_{s}", round(28 * end) + 2, 12, None, (0, end))
    m.tube([(x, 0.12, z - 0.45 - 0.5 * k) for x, z in ((0.9, 20.95), (1.5, 20.95), (2.1, 20.87), (2.6, 20.75), (2.95, 20.55), (3.1, 20.2))],
           lambda t: k * lerp(0.92, 1.03, t), mat, sides=14, weight=lambda t: mix("chest", f"clavicle_{s}", t * 2.2))


def hand(m, s, mat, k=1.0):
    """The shared grip hand, made slimmer about the wrist."""
    m.on(s)
    first = len(m.verts)
    glove(m, mat)
    wrist = m.xf @ Vector(LIMBS["hand"][1])
    for i in range(first, len(m.verts)):
        m.verts[i] = wrist + (m.verts[i] - wrist) * k


HEAD = [(21.8, 0.86, 0.92, 0.05), (22.2, 0.92, 1.05, -0.06), (22.5, 1.02, 1.62, -0.26), (22.9, 1.22, 1.70, -0.18), (23.6, 1.42, 1.80, -0.04), (24.4, 1.48, 1.90, 0.08),
        (25.1, 1.36, 1.78, 0.14), (25.7, 0.98, 1.32, 0.16), (26.0, 0.52, 0.72, 0.16), (26.12, 0.05, 0.06, 0.16)]


def head(m, mat, k=0.86, wide=1.0):
    """Head and neck, k times the size of a helmet's; returns its surface
    fn(u, z, lift) in unscaled heights, for hair, hats and masks."""
    m.on("l").rigid("head")
    base = torso([(z, rx * k * wide, ry * k, cy * k) for z, rx, ry, cy in HEAD])
    size = lambda z: 21.8 + (z - 21.8) * k

    def fn(u, z, lift=0.0):
        p = base(u, z, lift)
        return Vector((p.x, p.y, size(z)))
    loft(m, fn, [z for z, *_ in HEAD], mat, lambda z: mix("neck", "head", (z - 21.8) / 0.8), 20)
    m.prism([(fn(0, 24.5).y + 0.15, size(24.5)), (fn(0, 23.6).y - 0.42 * k, size(23.55)), (fn(0, 23.3).y + 0.15, size(23.3))], -0.24 * k, 0.24 * k, mat, bevel=0.09)
    for s in (-1, 1):
        m.ball((s * 1.42 * k * wide, 0.15, size(23.9)), (0.13, 0.30 * k, 0.45 * k), mat, sides=8, rings=6)
    return fn


def hat(m, at, profile, mat, tilt=0.0, squash=(1, 1), sides=28):
    """Hat turned from a closed profile, underside first. tilt raises the front."""
    m.on("l").rigid("head")
    m.xf = Matrix.Translation(at) @ Matrix.Rotation(math.radians(-tilt), 4, "X")
    m.lathe(profile, mat, axis="z", sides=sides, caps=False, squash=squash, flow=1)
    m.xf = Matrix()


def person(make, size=512):
    """Rig, bake and pose the five parts of one civilian."""
    arm_ = skeleton()
    parts = []
    for name in SPEC["parts"]:
        m = Suit(name).on("l")
        make[name](m)
        parts.append(m.object(arm_))
    bake(parts, size, occlusion=1.6)
    sockets(arm_)
    animate(arm_)


def clay(name, tones):
    """Blockout tones: grey values that separate the garments, not colours."""
    made = {}
    for key, value in tones.items():
        made[key] = f"{name}.{key}.clay"
        material(made[key], value * 0x10101, 0.75, 0.0)
    return made
