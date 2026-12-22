"""Bodies, heads, clothes, shoes and materials shared by the eighteen civilians.

A civilian is one of two figures (man, woman) with one head, arm, hand, leg and
shoe, all taking a few numbers, dressed with two tools: drape() hangs a closed
sheet of cloth from the body and sweep() runs a sleeve or trouser leg along a
limb. A garment belongs to the part it hangs from, so a coat goes with the body
and a skirt with the legs, and both still fit any other legs or body.

Colours and surfaces are at the end of this file: SKIN and HAIR name the tones,
and fabric(), leather(), skin() and hair() make every material, so the whole
family can be restyled here."""

from humanoid_parts import *

# (z, half width, half depth, centre y), like TRUNK but with the depth of a
# clothed civilian built in.
MAN = [(12.2, 1.75, 1.40, 0.15), (13.4, 2.10, 1.65, 0.15), (14.6, 1.95, 1.50, 0.10), (16.0, 1.92, 1.45, 0.05), (17.4, 2.25, 1.65, 0.0), (18.9, 2.60, 1.85, 0.05),
       (19.9, 2.45, 1.62, 0.10), (20.5, 1.85, 1.30, 0.15), (21.0, 1.18, 1.08, 0.16), (21.6, 0.88, 0.92, 0.14), (22.4, 0.80, 0.87, 0.06), (23.2, 0.77, 0.83, 0.04)]
WOMAN = [(12.2, 1.75, 1.45, 0.20), (13.3, 2.15, 1.65, 0.20), (14.4, 1.98, 1.50, 0.15), (16.2, 1.45, 1.12, 0.05), (17.4, 1.65, 1.25, 0.0), (18.9, 1.98, 1.40, 0.05),
         (19.9, 1.98, 1.28, 0.10), (20.5, 1.50, 1.06, 0.15), (21.0, 0.98, 0.88, 0.16), (21.6, 0.68, 0.73, 0.14), (22.4, 0.61, 0.69, 0.06), (23.2, 0.58, 0.66, 0.04)]


def bell(x, wide):
    return math.exp(-(x / wide) ** 2)


_torso, _around = torso, around


def torso(keys):
    """Trunk surface shared by bodies and clothes, so that both have the same
    waist, sloping shoulders, chest, spine and shoulder blades."""
    plain = _torso([(z, rx + 0.46 * bell(z - 20.8, 0.60) - 0.17 * bell(z - 15.7, 1.0), ry - 0.08 * bell(z - 15.7, 1.0), cy - 0.10 * smoothstep(13.0, 17.0, z)) for z, rx, ry, cy in _dense(keys)])

    def fn(u, z, lift=0.0):
        p = plain(u, z, lift)
        d = abs(p.x)
        if cos(math.radians(u)) > 0:
            p.y -= 0.13 * bell(d - 0.95, 0.75) * bell(z - 18.9, 0.8) - 0.07 * bell(d, 0.3) * bell(z - 18.4, 1.6)
        else:
            p.y += 0.13 * bell(d - 1.15, 0.65) * bell(z - 19.0, 0.9) - 0.13 * bell(d, 0.38) * bell(z - 17.4, 2.4) + 0.16 * bell(d - 0.85, 0.7) * bell(z - 12.9, 0.9)
        return p
    return fn


def _dense(keys):
    """Keys with stations close enough to carry the shape of the shoulders."""
    lo, hi = keys[0][0], keys[-1][0]
    more = [z for z in (14.8, 15.7, 16.6, 19.9, 20.3, 20.75, 21.2, 21.7) if lo < z < hi and all(abs(z - k[0]) > 0.12 for k in keys)]
    return sorted([*keys, *((z, *curve(keys, z)) for z in more)])


def leg_set(v):
    """How far the flesh of the leg lies behind the bones: thigh a little in
    front, calf well behind, as the side views show."""
    return curve([(-0.1, 0.06), (0.0, 0.05), (0.2, -0.05), (0.42, 0.04), (0.52, 0.10), (0.64, 0.36), (0.76, 0.36), (0.92, 0.24), (1.2, 0.22)], v)[0]


def around(a, b, radius, front=(0, -1, 0)):
    """Surface round a limb. On the leg it follows leg_set()."""
    fn = _around(a, b, radius, front)
    start = {LIMBS["thigh"][1]: 0.0, LIMBS["shin"][1]: 0.5}.get(tuple(a))
    return fn if start is None else lambda u, v, lift=0.0: fn(u, v, lift) + Vector((0, leg_set(start + v / 2), 0))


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


# ----------------------------------------------------------------- clothes


def hang(p, follow=1.0, spread=0.9):
    """Weights of cloth that hangs from the waist: each side goes with its own
    leg, a strip in the middle joins them and the top stays on the trunk. A
    full skirt follows less and spreads the change over its whole width."""
    if p.z > 14.0:
        w = trunk_weight(p.z)
        return {w: 1.0} if isinstance(w, str) else w
    # The strip between the legs lags behind them, like a deep fold.
    k = follow * smoothstep(13.9, 11.3, p.z) * (1 - 0.22 * math.exp(-(p.x / spread) ** 2))
    left = smoothstep(-spread, spread, p.x)
    shin = smoothstep(8.6, 6.4, p.z)
    w = {"hips": 1 - k}
    for s, side in (("l", left), ("r", 1 - left)):
        w[f"thigh_{s}"] = k * side * (1 - shin)
        w[f"shin_{s}"] = k * side * shin
    return {b: v for b, v in w.items() if v > 0}


def pleats(fn, amp, n, top, hem, sharp=0.0, phase=0.0, twist=0.0):
    """Folds that start at height top and are deepest at the hem. twist runs
    them round the body, in radians for each unit of height."""
    def out(u, z, lift=0.0):
        a = math.radians(u) * n + phase + twist * z + 0.9 * sin(math.radians(u) * 2 + phase)
        wave = sin(a) + sharp * sin(2 * a + 0.7)
        return fn(u, z, lift + amp * wave * smoothstep(top, hem, z))
    return out


def drape(m, fn, top, hem, mat, weight=hang, arc=None, thick=0.16, sides=28, rows=9, lining=None):
    """Closed sheet of cloth between top(u) and hem(u) on the surface fn(u, v, lift).

    It goes all the way round, or spans arc = (from, to) degrees; arc may be a
    function of t, 0 at the top and 1 at the hem. weight is a bone, a dict or
    a function of the position. lining is the material of the inside."""
    top_ = top if callable(top) else lambda u: top
    hem_ = hem if callable(hem) else lambda u: hem
    arc_ = arc if callable(arc) else lambda t: arc or (0, 360)
    w = weight if callable(weight) else lambda p: weight
    # A second row just above the hem keeps the edge crisp.
    ts = [k / (rows - 1) for k in range(rows)]
    ts = [0, 0.25 / rows, *ts[1:-1], 1 - 0.25 / rows, 1]
    rings = []
    for i in range(sides + 1 if arc else sides):
        face, back = [], []
        for t in ts:
            u = lerp(*arc_(t), i / sides)
            v = lerp(top_(u), hem_(u), t)
            edge = t in (0, 1)
            for row, lift in ((face, -0.35 * thick if edge else 0), (back, -0.75 * thick if edge else -thick)):
                p = fn(u, v, lift)
                row.append(m.v(p, w(p)))
        rings.append((face, back))
    n = len(ts)
    if not arc:
        rings.append(rings[0])
    m.grid([f for f, _ in rings], mat)
    m.grid([[f[-1], b[-1]] for f, b in rings], mat)
    m.grid([b[::-1] for _, b in rings], lining or mat)
    m.grid([[b[0], f[0]] for f, b in rings], mat)
    if arc:
        for (f, b), flip in ((rings[0], False), (rings[-1], True)):
            ids = [m.v(m.xf.inverted() @ m.verts[i], m.weights[i]) for i in f + b]
            m.grid([ids[:n], ids[n:]], mat, flip=not flip)


def sweep(m, stations, mat, sides=14, shape=None, hollow=False, start=True, mask=None):
    """Run a round section along [(point, radius, weight), ...].

    shape(t, a) scales the radius around the ring. hollow turns the far end
    inwards, like the opening of a sleeve; otherwise both ends are capped.
    mask(t) marks where cloth gathers, see joints()."""
    pts = [Vector(p) for p, *_ in stations]
    n, up, rows = len(pts), None, []
    for k, (p, (_, r, w)) in enumerate(zip(pts, stations)):
        d = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        if up is None:
            up = Vector((0, -1, 0))
        up = (up - d * up.dot(d)).normalized()
        side = d.cross(up)
        t = k / (n - 1)
        ring = lambda r, back=0.0: [m.v(p - d * back + (side * cos(a) + up * sin(a)) * (r * (shape(t, a) if shape else 1)), w, mask(t) if mask else None) for a in (i * TAU / sides for i in range(sides))]
        rows.append(ring(r))
        if hollow and k == n - 1:
            rows += [ring(r - 0.035, -0.03), ring(r - 0.11, -0.01), ring(r - 0.13, 0.5)]
    m.grid(rows, mat, wrap=True, flip=True)
    if start:
        m.cap(rows[0], mat, flip=False)
    if not hollow:
        m.cap(rows[-1], mat, flip=True)
    return rows


def crumple(amp, seed=0.0, at=((0.5, 0.10), (0.9, 0.12))):
    """Creases across a sleeve or trouser leg, strongest at the joints."""
    def shape(t, a):
        k = 0.35 + sum(math.exp(-((t - c) / w) ** 2) for c, w in at)
        return 1 + amp * k * (sin(t * 47 + 1.7 * sin(a + seed) + seed) * 0.7 + 0.5 * sin(t * 23 - 2 * a + seed * 2))
    return shape


def joints(*at):
    """Mask for fabric(): below zero on a limb, down to -1 where the cloth
    gathers. at lists (place along the limb, width, strength)."""
    return lambda v: -min(1.0, 0.12 + sum(k * bell(v - c, w) for c, w, k in at))


ELBOW = joints((0.02, 0.10, 0.45), (0.49, 0.12, 0.9), (0.93, 0.07, 0.6))
KNEE = joints((0.10, 0.08, 0.5), (0.50, 0.11, 0.9), (0.95, 0.07, 0.6))


def band(m, fn, lo, hi, mat, lift=0.12, weight=None, sides=24, thick=0.22):
    """Belt, collar or cuff round a surface."""
    drape(m, lambda u, z, d=0.0: fn(u, z, d + lift), hi, lo, mat, weight=weight or (lambda p: trunk_weight(p.z)), sides=sides, rows=2, thick=thick)


def slanted(m, fn, centre, half, top, hem, mat, lift=0.10, sides=6, rows=8, thick=0.14, weight=None):
    """Flat fold of cloth, such as a lapel, that follows the body. centre(t)
    and half(t) are degrees, t runs from the top to the hem."""
    drape(m, lambda u, z, d=0.0: fn(u, z, d + lift), top, hem, mat, weight=weight or (lambda p: trunk_weight(p.z)), arc=lambda t: (centre(t) - half(t), centre(t) + half(t)), sides=sides, rows=rows, thick=thick)


def buckle(m, fn, u, z, wide, high, frame, heart, lift=0.2):
    """Rounded buckle with a raised heart, on a belt."""
    m.on("l").rigid("hips")
    p, q = fn(u, z, lift), fn(u, z, lift + 1)
    keep = m.xf
    m.xf = keep @ Matrix.Translation(p) @ (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()
    m.lathe([(-0.12, 1.0), (0.05, 1.0), (0.10, 0.90), (0.10, 0.72), (0.03, 0.62)], frame, axis="z", sides=12, caps=False, power=1.5, squash=(wide, high), flow=1)
    m.lathe([(0.03, 0.62), (0.09, 0.42), (0.13, 0.0)], heart, axis="z", sides=12, caps=False, power=1.5, squash=(wide, high), flow=1)
    m.xf = keep


def jewel(m, fn, u, z, wide, high, setting, stone, lift=0.0):
    """Oval stone in a raised setting. The caller chooses the bone."""
    p, q = fn(u, z, lift), fn(u, z, lift + 1)
    keep = m.xf
    m.xf = keep @ Matrix.Translation(p) @ (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()
    m.lathe([(-0.15, 1.22), (0.05, 1.18), (0.10, 1.06), (0.05, 0.96)], setting, axis="z", sides=12, caps=False, squash=(wide, high), flow=1)
    m.lathe([(0.05, 0.96), (0.14, 0.72), (0.20, 0.36), (0.21, 0.0)], stone, axis="z", sides=12, caps=False, squash=(wide, high), flow=1)
    m.xf = keep


def tufts(m, at, mat, count, long=0.6, thick=0.10, seed=1):
    """Fur or feathers: at(k) gives (root, direction, weight) for k in 0..1."""
    dice = random.Random(seed)
    for i in range(count):
        p, d, w = at((i + dice.random()) / count)
        d = (Vector(d).normalized() + Vector([dice.uniform(-0.45, 0.45) for _ in range(3)])).normalized()
        n = long * dice.uniform(0.7, 1.25)
        m.tube([p - d * 0.06, p + d * n * 0.5, p + d * n + Vector((0, 0, -0.18 * n))], lambda t: thick * (1 - 0.85 * t), mat, sides=4, weight=w, caps=False)


def rose(m, at, normal, r, mat):
    """Flower of rolled cloth. The caller chooses the bone."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation(at) @ Vector(normal).to_track_quat("Z", "Y").to_matrix().to_4x4()
    turns = 2.4 * TAU
    m.tube([(cos(a) * q, sin(a) * q, 0.16 * r + 0.30 * (r - q)) for a, q in ((turns * i / 22, r * (0.12 + 0.88 * i / 22)) for i in range(23))], lambda t: r * lerp(0.16, 0.24, t), mat, sides=6)
    m.xf = keep


def earrings(m, head, mat, drop=0.30):
    for s in "lr":
        m.on(s).rigid("head")
        p = head.at(96, 0.325, 0.06)
        m.ball(p, 0.055, mat, sides=6, rings=4)
        m.ball(p - Vector((0, 0, drop * 0.62)), (0.075, 0.075, drop * 0.5), mat, sides=7, rings=5)
    m.on("l").rigid("head")


def strap(m, fn, path, width, mat, lift=0.12, thick=0.10, weight=None, n=18, ends=True):
    """Flat ribbon over a surface through [(u, z), ...]: sash, strap, placket."""
    w = weight if callable(weight) else (lambda p: weight) if weight else (lambda p: trunk_weight(p.z))
    keys = [(i / (len(path) - 1), *q) for i, q in enumerate(path)]
    wide = width if callable(width) else lambda t: width
    rows = []
    for i in range(n + 1):
        t = i / n
        here, ahead, behind = (curve(keys, max(0, min(1, x))) for x in (t, t + 0.02, t - 0.02))
        p = fn(*here, 0.0)
        out = (fn(*here, 0.5) - p).normalized()
        d = fn(*ahead, 0.0) - fn(*behind, 0.0)
        side = d.cross(out).normalized() * wide(t) / 2
        row = [p + side * q + out * (lift + h) for q, h in ((-1, -thick), (-0.94, 0), (0, 0.02), (0.94, 0), (1, -thick))]
        rows.append([m.v(q, w(q)) for q in row])
    m.grid(rows, mat, wrap=True)
    if ends:
        m.cap(rows[0], mat, flip=True)
        m.cap(rows[-1], mat)


# -------------------------------------------------------------- body parts


def trunk(m, skin, mat, top=21.4, bare=False, tuck=0.38):
    """Chest and waist. A bare one carries the throat up to the jaw."""
    zs = [13.3, 13.8, 14.4, 15.0, 15.6, 16.2, 16.8, 17.4, 17.9, 18.3, 18.7, 19.1, 19.5, 19.9, 20.2, 20.5, 20.8, 21.1, 21.4, 21.7, 22.0, 22.4, 22.7, 23.0]
    # Tucked in below the waist, so it stays inside any trousers or skirt.
    neck = 0.0 if bare else 0.14
    loft(m, lambda u, z, d=0.0: skin(u, z, d - tuck * smoothstep(15.0, 14.2, z) - neck * smoothstep(21.0, 21.35, z)), [z for z in zs if bare or z <= top], mat, trunk_weight, 28)


PELVIS = [(11.75, 1.9, 1.05, 0.10), (12.2, 2.38, 1.12, 0.08), (12.9, 2.58, 1.36, 0.10), (13.6, 2.46, 1.57, 0.12), (14.4, 2.14, 1.56, 0.12), (15.2, 1.98, 1.50, 0.08)]


def hips(m, mat, k=1.0, top=15.1, slim=1.0):
    """Seat of the trousers or bare hips; the thighs slide inside it."""
    m.on("l").rigid("hips")

    def weight(p):
        side = 0.55 * smoothstep(0.7, 2.0, abs(p.x)) * smoothstep(13.8, 12.2, p.z)
        w = trunk_weight(p.z)
        w = {w: 1.0} if isinstance(w, str) else dict(w)
        return {**{b: v * (1 - side) for b, v in w.items()}, f"thigh_{'l' if p.x > 0 else 'r'}": side} if side else w
    fn = torso([(z, rx * k * lerp(slim, 1, smoothstep(13.0, 15.0, z)), ry * k, cy) for z, rx, ry, cy in PELVIS])
    rows = [[m.v(p, weight(p)) for p in (fn(360 * i / 26, z) for i in range(26))] for z in (11.75, 11.95, 12.3, 12.7, 13.2, 13.7, 14.2, 14.7, top)]
    m.grid(rows, mat, wrap=True)
    m.cap(rows[0], mat, flip=True)


SHOULDER = [((0.9, 0.14, 20.70), 0.36, 0.0), ((1.54, 0.13, 20.58), 0.58, 0.25), ((2.16, 0.12, 20.24), 0.84, 0.6), ((2.68, 0.11, 19.76), 1.01, 1.0), ((3.02, 0.10, 19.16), 1.07, 1.35), ((3.16, 0.12, 18.54), 1.04, 1.8)]
ARMS = [(0.2, 0.99), (0.26, 0.96), (0.34, 0.90), (0.42, 0.77), (0.49, 0.69), (0.55, 0.75), (0.62, 0.81), (0.70, 0.76), (0.80, 0.63), (0.90, 0.51), (1.0, 0.47)]
# A woman's arm: little deltoid, and a shoulder this much closer to the body.
SLIM_ARMS = [(0.2, 0.76), (0.26, 0.75), (0.34, 0.71), (0.42, 0.66), (0.49, 0.62), (0.55, 0.66), (0.62, 0.70), (0.70, 0.66), (0.80, 0.57), (0.90, 0.49), (1.0, 0.46)]
NARROW = 0.42


def arm_line(slim=False):
    """Centre line and radius of an arm for v in 0..1, elbow at 0.5."""
    at = chain("upperarm", "forearm")
    return lambda v: at(v) - Vector((NARROW * max(0.0, 1 - 2 * v) if slim else 0.0, 0, 0)), lambda v: curve(SLIM_ARMS if slim else ARMS, v)[0]


def muscle(t, a):
    """Section of a bare arm for sweep(): deltoid, biceps in front, triceps
    behind and the flat of the wrist."""
    f = sin(a)
    return 1 + 0.07 * f * bell(t - 0.52, 0.10) - 0.09 * f * bell(t - 0.44, 0.10) + 0.08 * abs(cos(a)) * bell(t - 0.74, 0.08) - 0.10 * abs(cos(a)) * smoothstep(0.86, 1.0, t)


def arm(m, s, mat, k=1.0, end=1.0, grow=None, shape=None, hollow=None, rows=22, wrist=None, slim=False, onto=None):
    """Arm in one piece with the slope of the shoulder, bare or a sleeve.

    end cuts a sleeve short and opens it. grow(v) adds to the radius, and
    wrist is the radius a bare arm ends with, to meet its hand. slim is a
    woman's arm. onto is the surface of a bare trunk: the shoulder then flares
    out until it lies on that skin, so that no seam shows."""
    m.on(s)
    names = ["chest", f"clavicle_{s}", f"upperarm_{s}"]
    at, size = arm_line(slim)
    stations, vs = [], []
    for p, r, w in () if onto else SHOULDER:
        # A thinner arm keeps the height and the width of the shoulder.
        x, y, z = p
        i = min(1, int(w))
        v = max(0.0, (20.1 - z) / 7.8)
        side = -NARROW * min(1, w) * (1 - 2 * v) if slim else (1 - k) * 0.45 * min(1, w)
        stations.append(((x + side, y, z + (1 - k) * 0.30 * (1 - w / 1.8)), r * k * (0.78 if slim else 1) + (grow(0.0) if grow else 0), mix(names[i], names[i + 1], w - i)))
        vs.append(v)
    for i in range(0 if onto else 1, rows + 1):
        v = lerp(0.20, end, i / rows)
        r = size(v) * k + (grow(v) if grow else 0)
        stations.append((at(v), lerp(r, wrist, smoothstep(0.78, 0.96, v)) if wrist else r, mix(names[1], names[2], 0.8 + 4 * (v - 0.2)) if v < 0.25 else mix(names[2], f"forearm_{s}", (v - 0.435) / 0.13)))
        vs.append(v)
    n = len(vs) - 1
    tube = sweep(m, stations, mat, shape=shape or muscle, hollow=end < 1 if hollow is None else hollow, start=not onto, mask=lambda t: ELBOW(vs[round(t * n)]))
    if onto:
        flare(m, tube[0], (at(0.24) - at(0.20)).normalized(), onto, mat, names)


def flare(m, ring, along, onto, mat, names):
    """Skin from the first ring of a bare arm to the trunk. Its edge
    lies flat on the trunk, which hides the join."""
    back = m.xf.inverted()
    n = len(ring)
    rim = lambda a, q, lift: onto(90 - 33 * q * sin(a), 19.42 - 1.02 * q * cos(a), lift)
    cols = []
    for i, end in enumerate(ring):
        a = i * TAU / n
        p0, p3 = rim(a, 1.0, 0.05), back @ m.verts[end]
        reach = 0.42 * (p3 - p0).length
        p1, p2 = p0 + (rim(a, 0.8, 0.05) - p0).normalized() * reach, p3 - along * reach
        col = [(rim(a, 1.32, 0.012), 0.0), (rim(a, 1.16, 0.028), 0.0), (p0, 0.0)]
        for j in range(1, 8):
            t = j / 8
            col.append((p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3, t))
        cols.append([m.v(p, mix(names[0], names[1], 2.2 * t) if t < 0.45 else mix(names[1], names[2], (t - 0.45) * 1.45)) for p, t in col] + [end])
    m.grid(list(zip(*cols)), mat, wrap=True, flip=True)


def hand(m, s, mat, k=1.0):
    """Relaxed hand: flat palm, tapering fingers with knuckles that still close
    round a grip 0.55 thick."""
    m.on(s).rigid("hand")
    w = Vector(LIMBS["hand"][1])
    flat = lambda t, a: lerp(1.0, 0.62, smoothstep(0.15, 0.55, t)) + (1.02 - 0.62) * smoothstep(0.15, 0.55, t) * abs(sin(a))
    at = lambda x, y, z: w + Vector((x, y, z)) * k
    sweep(m, [(at(x, y, z), rad * k, mix(f"forearm_{s}", f"hand_{s}", (0.35 - z) * 1.4)) for x, y, z, rad in ((-0.02, 0.02, 0.35, 0.42), (0.0, 0.0, 0.0, 0.42), (0.03, -0.04, -0.35, 0.47), (0.08, -0.07, -0.70, 0.57), (0.12, -0.10, -1.02, 0.59), (0.15, -0.12, -1.28, 0.50))], mat, sides=12, shape=flat)
    for i, long in enumerate((0.96, 1.08, 1.0, 0.82)):
        y = -0.53 + 0.275 * i
        bend = [(0.14, 0, -1.08), (0.25, -0.01, -1.34), (0.24, -0.02, -1.62), (0.10, -0.02, -1.92), (-0.12, -0.01, -2.02), (-0.36, 0.01, -1.94)]
        pts = [at(x, y + dy, -1.08 + (z + 1.08) * long) for x, dy, z in bend]
        m.tube(pts, lambda t: k * (0.165 - 0.055 * t + 0.016 * bell(t - 0.42, 0.10)), mat, sides=7)
    m.tube([at(-0.02, -0.36, -0.42), at(-0.12, -0.64, -0.78), at(-0.24, -0.70, -1.14), at(-0.36, -0.60, -1.42)], lambda t: k * (0.20 - 0.075 * t), mat, sides=7)


BARE_LEG = [(0.0, 1.20), (0.06, 1.34), (0.16, 1.34), (0.32, 1.13), (0.44, 0.90), (0.50, 0.86), (0.56, 0.90), (0.65, 1.02), (0.73, 0.93), (0.83, 0.68), (0.91, 0.54), (1.0, 0.54)]
TROUSERS = [(0.0, 1.24), (0.06, 1.38), (0.16, 1.40), (0.32, 1.22), (0.45, 1.02), (0.52, 0.98), (0.63, 1.06), (0.73, 1.00), (0.86, 0.84), (1.0, 0.82)]


def leg(m, s, mat, k=1.0, keys=BARE_LEG, span=(-0.05, 0.95), shape=None, hollow=False, rows=22, sides=16):
    """Bare leg, tights or trousers. span starts below a skirt or ends short."""
    m.on(s)
    at = chain("thigh", "shin")
    stations = []
    for i in range(rows + 1):
        v = lerp(*span, i / rows)
        p = at(max(0, v)) + Vector((0, leg_set(v), -11.45 * min(0, v)))
        w = mix("hips", f"thigh_{s}", (v + 0.06) / 0.16) if v < 0.1 else mix(f"thigh_{s}", f"shin_{s}", (v - 0.435) / 0.13)
        stations.append((p, curve(keys, max(0, v))[0] * k * (0.8 if v < -0.03 else 1), w))
    sweep(m, stations, mat, sides=sides, shape=shape, hollow=hollow, mask=lambda t: KNEE(lerp(*span, t)))


def trousers(m, mat, section, seat=None, end=0.98, top=15.1, shape=None, hollow=True, fork=12.0, rows=20):
    """Seat and both legs in one surface that forks between the legs, so no
    seam shows and nothing stretches from one leg to the other in a step.

    section(side, v, j) is point j of 16 round a leg: 0 at the front centre,
    6 outside, 12 at the back centre, 13 to 15 on the inside."""
    m.on("l")
    seat = seat or torso(PELVIS)
    zs = [top, *[lerp(top, fork, i / 7) for i in range(1, 7)], fork]

    def weight(x, z):
        w = trunk_weight(z)
        w = {w: 1.0} if isinstance(w, str) else dict(w)
        k = 0.62 * smoothstep(14.0, fork, z)
        right = 1 - smoothstep(-0.9, 0.9, x)
        w = {b: q * (1 - k) for b, q in w.items()}
        w.update({"thigh_l": k * (1 - right), "thigh_r": k * right})
        return {b: q for b, q in w.items() if q > 0}
    ring = lambda z: [m.v(p, weight(p.x, z)) for p in (seat(15 * i, z) for i in range(24))]
    waist = [ring(z) for z in zs[::-1]]
    m.grid(waist, mat, wrap=True)
    low = waist[0]
    front, back = m.verts[low[0]], m.verts[low[12]]
    inner = [m.v(back.lerp(front, i / 4) + Vector((0, 0, -0.22 * sin(pi * i / 4))), weight(0, fork)) for i in (1, 2, 3)]
    for s, sign in (("l", 1), ("r", -1)):
        first = [low[sign * j % 24] for j in range(13)] + inner
        start = [m.verts[i].copy() for i in first]
        rings = [first]
        for i in range(1, rows + 1):
            v = lerp(0.12, end, (i / rows))
            w = mix("hips", f"thigh_{s}", 0.62 + (v - 0.12) / 0.20) if v < 0.2 else mix(f"thigh_{s}", f"shin_{s}", (v - 0.435) / 0.13)
            c = chain("thigh", "shin")(v)
            row = []
            for j in range(16):
                p = section(s, v, j)
                if shape:
                    q = Vector((c.x, c.y, p.z))
                    p = q + (p - q) * shape(s)(v, TAU * j / 16)
                p = Vector((p.x * sign, p.y, p.z))
                p = start[j].lerp(p, smoothstep(0.06, 0.30, v)) if v < 0.30 else p
                p.z = c.z
                p.x = sign * max(0.03, p.x * sign)
                row.append(m.v(p, w, KNEE(v)))
            rings.append(row)
        if hollow:
            for r, dz in ((0.94, -0.02), (0.88, 0.02), (0.86, 0.5)):
                c = chain("thigh", "shin")(end)
                c.x *= sign
                rings.append([m.v(c + (m.verts[i] - c) * r + Vector((0, 0, dz)), f"shin_{s}") for i in rings[rows]])
        m.grid(rings, mat, wrap=True, flip=sign > 0)


def round_leg(k=1.0, keys=TROUSERS):
    """Section of an ordinary trouser leg for trousers()."""
    at = chain("thigh", "shin")

    def section(s, v, j):
        a = math.radians(22.5 * j - 45)
        r = curve(keys, v)[0] * k
        return at(v) + Vector((sin(a) * r, leg_set(v) - cos(a) * r, 0))
    return section


# Heel to toe: (0..1 along the shoe, width, height of the upper).
LAST = [(0, 0.42, 0.92), (0.05, 0.68, 1.14), (0.14, 0.78, 1.28), (0.28, 0.76, 1.30), (0.42, 0.76, 1.06), (0.56, 0.88, 0.80), (0.70, 0.95, 0.66), (0.83, 0.82, 0.56), (0.93, 0.56, 0.46), (1, 0.22, 0.30)]


def shoe(m, s, upper, sole, long=2.6, wide=0.76, high=1.0, point=0.5, toe=None, heel=0.0, ankle=True):
    """Shoe with a welted sole. point below 0.5 narrows the tip, toe is a cap
    of another material and heel lifts the back by a block."""
    m.on(s)
    m.bone = f"foot_{s}"
    a = Vector(LIMBS["foot"][1])
    if ankle:
        sweep(m, [(a + Vector((0, 0.18, z)), wide * r, mix(f"shin_{s}", f"foot_{s}", 0.6 - z * 0.8)) for z, r in ((0.95, 0.78), (0.5, 0.74), (0.0, 0.76), (-0.55, 0.84), (-0.95, 0.90))], upper, sides=14)
    rows, under = [], []
    for t, w, h in LAST:
        y = lerp(1.36, 0.16 - long, t)
        x = 1.74 - 0.05 * y
        w *= wide * (1 if t < 0.6 else lerp(1, 0.55 + 0.9 * point, (t - 0.6) / 0.4))
        lift = 0.24 + 0.05 * smoothstep(0.75, 1, t)
        rows.append([m.v((x + w * cos(q), y, lift + h * high * max(0, sin(q)) ** 0.62)) for q in (pi * i / 12 for i in range(13))])
        low = 0.0 + 0.10 * smoothstep(0.86, 1, t) + (0.12 if heel and 0.40 < t < 0.60 else 0)
        under.append([m.v((x + (w + 0.06) * q, y + 0.05 * (1 - 2 * t), z)) for q, z in ((-1, lift + 0.03), (-1, low + 0.04), (-0.9, low), (0.9, low), (1, low + 0.04), (1, lift + 0.03))])
    split = 7 if toe else len(rows)
    m.grid(rows[:split], upper)
    if toe:
        m.grid(rows[split - 1:], toe)
    m.f(rows[0][::-1], upper)
    m.f(rows[-1], toe or upper)
    m.grid(under, sole, wrap=True, smooth=False)
    m.f(under[0][::-1], sole, False)
    m.f(under[-1], sole, False)


def leg_end(m, s, mat, k=0.46):
    """Bare ankle that goes down into a low shoe."""
    m.on(s)
    a = Vector(LIMBS["foot"][1])
    sweep(m, [(a + Vector((0, 0.20, z)), k * r, mix(f"shin_{s}", f"foot_{s}", 0.6 - z * 0.8)) for z, r in ((1.0, 0.98), (0.5, 0.96), (0.0, 1.06), (-0.45, 1.20), (-0.9, 1.30))], mat)


def foot(m, s, mat, k=1.0):
    """Bare foot with toes."""
    m.on(s)
    m.bone = f"foot_{s}"
    a = Vector(LIMBS["foot"][1])
    sweep(m, [(a + Vector((0, 0.20, z)), r * k, mix(f"shin_{s}", f"foot_{s}", 0.6 - z * 0.8)) for z, r in ((0.95, 0.60), (0.4, 0.60), (-0.1, 0.64), (-0.6, 0.66), (-1.1, 0.66))], mat, sides=14)
    m.ball((a.x + 0.52 * k, 0.16, 1.55), (0.2, 0.26, 0.26), mat, sides=8, rings=6)
    rows = []
    for y, w, h in ((1.0, 0.36, 0.7), (0.8, 0.58, 1.0), (0.3, 0.62, 1.25), (-0.4, 0.66, 1.05), (-1.1, 0.78, 0.72), (-1.6, 0.78, 0.5), (-1.95, 0.6, 0.34)):
        rows.append([m.v((1.74 - 0.05 * y + w * k * cos(q), y, 0.02 + h * max(0, sin(q)) ** 0.75)) for q in (pi * i / 12 for i in range(13))])
    m.grid(rows, mat, wrap=True)
    m.f(rows[0][::-1], mat)
    m.f(rows[-1], mat)
    for i, (x, y, r) in enumerate(((-0.52, -2.12, 0.22), (-0.18, -2.14, 0.16), (0.10, -2.05, 0.15), (0.36, -1.92, 0.14), (0.58, -1.74, 0.13))):
        m.ball((1.84 + x * k, y, r * 0.95), (r * 0.95, r * 1.7, r), mat, sides=8, rings=6)


# -------------------------------------------------------------------- head

# In head heights, chin to crown: (height, front, back, half width).
SKULL = [(-0.03, -0.27, -0.10, 0.05), (0.0, -0.345, 0.0, 0.135), (0.05, -0.40, 0.07, 0.190), (0.11, -0.388, 0.13, 0.232), (0.17, -0.383, 0.19, 0.262), (0.24, -0.388, 0.26, 0.280), (0.31, -0.383, 0.33, 0.294),
         (0.40, -0.378, 0.41, 0.315), (0.50, -0.374, 0.45, 0.326), (0.58, -0.408, 0.465, 0.332), (0.70, -0.402, 0.46, 0.332), (0.80, -0.355, 0.42, 0.306), (0.90, -0.25, 0.32, 0.234), (0.97, -0.10, 0.17, 0.125), (1.0, 0.02, 0.05, 0.015)]
ROWS = [-0.03, 0.0, 0.025, 0.05, 0.08, 0.11, 0.14, 0.162, 0.18, 0.194, 0.203, 0.212, 0.226, 0.243, 0.265, 0.285, 0.303, 0.322, 0.345, 0.37, 0.40, 0.43, 0.455, 0.478, 0.50, 0.52, 0.54, 0.565, 0.595, 0.64, 0.69, 0.74, 0.79, 0.84, 0.885, 0.925, 0.958, 0.983, 1.0]
TURNS = [0, 3.5, 7, 10.5, 14.5, 19, 24, 30, 37, 46, 57, 72, 90, 110, 132, 156]
TURNS = TURNS + [180] + [360 - u for u in TURNS[:0:-1]]
NOSE = [(0.275, 0.0), (0.30, 0.055), (0.33, 0.100), (0.365, 0.093), (0.42, 0.068), (0.47, 0.042), (0.52, 0.018), (0.56, 0.0)]


class Head:
    """Face, neck and ears; at() gives its surface for hair, hats and masks.

    size is the head's height, wide scales it sideways, soft (0..1) turns the
    man's face into the woman's. bare leaves the throat to a bare trunk."""

    def __init__(self, m, c, keys, size=3.25, wide=1.0, soft=0.0, chin=22.0, bare=False, brow="hair", nose=1.0, lids=0.0):
        self.size, self.wide, self.chin, self.soft, self.nose = size, wide, chin, soft, nose
        m.on("l").rigid("head")
        neck = torso(keys)
        throat = lambda u, z: neck(u, z, -0.16 if bare else -0.10 * smoothstep(21.6, 21.2, z))
        loft(m, throat, [20.6, 20.95, 21.2, 21.5, 21.9, 22.3, 22.65, 23.0], c["skin"], lambda z: mix("neck", "head", (z - 21.8) / 0.8) if z > 21.8 else trunk_weight(z), 20)
        rows = []
        for t in ROWS:
            row = []
            for u in TURNS:
                x = self.flat(u, t)[0]
                lips = math.exp(-(x / 0.078) ** 4) * (smoothstep(0.152, 0.170, t) - smoothstep(0.228 + 0.012 * math.exp(-((abs(x) - 0.018) / 0.02) ** 2), 0.25, t))
                row.append(m.v(self.at(u, t), mask=max(0.0, lips)))
            rows.append(row)
        m.grid(rows, c["skin"], wrap=True)
        m.cap(rows[0], c["skin"], flip=True, smooth=True)
        for s in "lr":
            m.on(s).rigid("head")
            self.eye(m, c, lids)
            path = [self.at(self.turn(x, h), h, 0.012 * size) for x, h in ((0.045, 0.560), (0.095, 0.576), (0.150, 0.579), (0.205, 0.556))]
            m.tube(path, lambda t: size * lerp(0.016, 0.007, t) * lerp(1, 0.6, soft), c[brow], sides=6)
            self.ear(m, c["skin"])
        m.on("l").rigid("head")

    def flat(self, u, t, lift=0.0):
        """Surface in head heights before scaling."""
        front, back, w = curve(SKULL, t)
        w *= 1 - self.soft * (0.13 * smoothstep(0.34, 0.06, t) - 0.03 * math.exp(-((t - 0.36) / 0.08) ** 2))
        a = math.radians(u)
        cu, su = cos(a), sin(a)
        p = 2.2
        q = (abs(cu) ** p + abs(su) ** p) ** (-1 / p)
        x = w * su * q * (1 - 0.10 * max(0, cu) * smoothstep(0.65, 0.3, t))
        y = (front + back) / 2 - (back - front) / 2 * cu * q
        if cu > 0:
            d = abs(x)
            bump = lambda at, wx, h, wh: math.exp(-((d - at) / wx) ** 2 - ((t - h) / wh) ** 2)
            y -= curve(NOSE, t)[0] * self.nose * lerp(1, 0.68, self.soft) * math.exp(-(x / lerp(0.042, 0.026, smoothstep(0.33, 0.46, t))) ** 2)
            y -= 0.030 * self.nose * bump(0.046, 0.020, 0.316, 0.022)
            y += lerp(0.060, 0.044, self.soft) * bump(0.122, 0.068, 0.490, 0.046) - lerp(0.020, 0.004, self.soft) * bump(0.11, 0.085, 0.585, 0.028)
            y -= 0.026 * bump(0.185, 0.06, 0.385, 0.05) + 0.022 * bump(0, 0.07, 0.065, 0.045)
            y += lerp(0.030, 0.002, self.soft) * bump(0.185, 0.055, 0.25, 0.07) + 0.010 * bump(0.105, 0.022, 0.26, 0.05)
            mouth = math.exp(-(x / 0.078) ** 4)
            full = lerp(0.016, 0.034, self.soft)
            y -= full * mouth * (math.exp(-((t - 0.180) / 0.018) ** 2) + 0.9 * math.exp(-((t - 0.226) / 0.016) ** 2))
            y += 0.016 * mouth * math.exp(-((t - 0.203) / 0.008) ** 2)
        if lift:
            n = Vector((x / 0.105, (y - 0.03) / 0.185, (t - 0.55) / 0.25 * (1 + 1.2 * smoothstep(0.80, 0.97, t)))).normalized() * lift
            x, y, t = x + n.x, y + n.y, t + n.z
        return x, y, t

    def at(self, u, t, lift=0.0):
        """Point at u degrees from the front and height t; lift is in units."""
        x, y, z = self.flat(u, t, lift / self.size)
        return Vector((x * self.size * self.wide, 0.08 + y * self.size, self.chin + z * self.size))

    def turn(self, x, t):
        lo, hi = 0.0, 80.0
        for _ in range(24):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.flat(mid, t)[0] < x else (lo, mid)
        return lo

    def eye(self, m, c, lids):
        k = self.size * lerp(1, 1.14, self.soft)
        p = self.at(self.turn(0.125, 0.495), 0.495) + Vector((0, 0.030 * k, 0))
        ball = lambda az, el, r: p + Vector((sin(az) * cos(el), -cos(az) * cos(el), sin(el))) * r * k
        out = 0.10
        patch = lambda r, az, els, mat, n=10: m.grid([[m.v(ball(lerp(-az, az, i / n) + out, e, r)) for i in range(n + 1)] for e in els], mat)
        patch(0.054, 1.35, [-0.9, -0.55, -0.2, 0.15, 0.5, 0.9], c["eye"])
        # Iris and pupil: two small discs on the ball.
        for r, w, mat in ((0.0555, 0.42, c["iris"]), (0.0565, 0.19, c["pupil"])):
            disc = [[m.v(ball(0.02 + w * q * cos(a), 0.02 + w * q * sin(a), r)) for a in (i * TAU / 12 for i in range(12))] for q in (1, 0.5, 0.01)]
            m.grid(disc, mat, wrap=True)
        up = 0.36 - lids
        patch(0.061, 1.45, [up, up + 0.12, 0.8, 1.2, 1.5], c["skin"])
        patch(0.060, 1.45, [-1.5, -1.1, -0.7, -0.50, -0.40], c["skin"])
        m.tube([ball(lerp(-1.15, 1.2, i / 8) + out, up - 0.02 - 0.16 * (2 * i / 8 - 1) ** 2, 0.061) for i in range(9)], 0.0065 * k * lerp(0.9, 1.6, self.soft), c["pupil"], sides=5)

    def ear(self, m, mat):
        k = self.size
        p = self.at(96, 0.42, 0.0)
        m.ball(p, (0.024 * k, 0.050 * k, 0.082 * k), mat, sides=10, rings=7)
        rim = [p + Vector((0.022 * k, y * k, z * k)) for y, z in ((-0.030, 0.02), (-0.022, 0.066), (0.012, 0.084), (0.046, 0.060), (0.050, 0.010), (0.028, -0.045), (-0.005, -0.082), (-0.026, -0.06))]
        m.tube(rim, 0.0125 * k, mat, sides=6)

    def hair(self, m, mat, lift, rows=17, sides=28):
        """Hair as a second surface: lift(u, t) in units; where it is negative
        the hair dives under the skin, which draws the hairline."""
        m.on("l").rigid("head")
        ts = [lerp(0.12, 1.0, i / rows) for i in range(rows + 1)]
        ring = [[m.v(self.at(360 * i / sides, t, lift(360 * i / sides, t))) for i in range(sides)] for t in ts]
        m.grid(ring, mat, wrap=True)
        m.cap(ring[0], mat, flip=True)
        m.cap(ring[-1], mat)


def hairline(u, t, front=0.80, side=0.50, back=0.20, soft=0.05):
    """0 on the face to 1 in the hair, from the heights of the hairline."""
    a = abs((u + 180) % 360 - 180)
    if a < 70:
        edge = lerp(front, side + 0.16, smoothstep(35, 70, a))
    else:
        edge = lerp(side + 0.16, back, smoothstep(98, 124, a))
    return smoothstep(edge - soft, edge + soft, t)


def strands(u, t, n=9, seed=0.0):
    """-1..1, locks that run from the crown outwards."""
    a = math.radians(u)
    return 0.6 * sin(n * a + 2.2 * sin(3 * a + seed) + seed) + 0.4 * sin(2.3 * n * a + 5 * t + seed)


def hat(m, at, profile, mat, tilt=0.0, squash=(1, 1), sides=32, warp=None):
    """Hat turned from a closed profile, underside first; a profile station may
    name its own material. tilt raises the front. warp moves each point."""
    m.on("l").rigid("head")
    m.xf = Matrix.Translation(at) @ Matrix.Rotation(math.radians(-tilt), 4, "X")
    first = len(m.verts)
    m.lathe(profile, mat, axis="z", sides=sides, caps=False, squash=squash, flow=1)
    if warp:
        back = m.xf.inverted()
        for i in range(first, len(m.verts)):
            m.verts[i] = m.xf @ Vector(warp(back @ m.verts[i]))
    m.xf = Matrix()


def cap_peak(m, head, mat, t=0.66, reach=1.25, half=64, droop=0.22, lift=0.12):
    """Peak of a cap, from the brow of a Head."""
    m.on("l").rigid("head")
    rows = []
    for i in range(17):
        q = -1 + i / 8
        p = head.at(q * half, t, lift - 0.06)
        out = Vector((sin(math.radians(q * half * 0.62)), -cos(math.radians(q * half * 0.62)), 0)) * reach * max(0.02, 1 - abs(q) ** 2.6) ** 0.6
        ring = [(k, h) for h, ks in ((0.05, (0, 0.5, 0.96)), (-0.05, (1, 0.5, 0))) for k in ks]
        rows.append([m.v(p + out * k + Vector((0, 0, h - droop * k * k - 0.16 * q * q * k))) for k, h in ring])
    m.grid(rows, mat, wrap=True)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)


def person(make, size=1024, skirt=None):
    """Rig and bake the five parts of one civilian. skirt is a Skirt of
    skirt_parts.py that some of them hang on."""
    arm_ = skeleton()
    if skirt:
        skirt.hang(arm_)
    parts = []
    for name in SPEC["parts"]:
        m = Suit(name).on("l")
        make[name](m)
        parts.append(m.object(arm_))
    bake(parts, size, occlusion=1.6)
    sockets(arm_)


def entry(build, covers, inferred):
    return build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "covers": covers, "inferred": inferred}


# --------------------------------------------------------------- materials

SKIN = {"pale": (0xE6CBBC, 0xB07C6C), "fair": (0xD9B195, 0xA8705A), "tan": (0xB87F58, 0x7A4A30), "dark": (0x6B3325, 0x3A1812), "gold": (0xD9AE72, 0x8E5530), "porcelain": (0xE6E1DE, 0xB8A8A8)}
HAIR = {"black": (0x17131A, 0x3A3340), "brown": (0x3A2416, 0x7A5432), "blonde": (0xA87A2A, 0xEBCF7C), "red": (0x5A1C10, 0xA84A22), "white": (0xB4B0AA, 0xF2EFE8), "teal": (0x0E5B50, 0x4FC4B0), "yellow": (0xB08A0C, 0xF6E03A), "platinum": (0xBDB08A, 0xF4EEDC), "wine": (0x1C0B0E, 0x6A1C22)}


def skin(name, tone, lips=None):
    """Skin painted like a face in soft light: shaded sockets, jaw and throat,
    warm cheeks, a man's beard shadow; the lips come from the mask."""
    base, deep = SKIN[tone]
    lip = [lerp(a, b, 0.92) for a, b in zip(rgb(base), rgb(lips))] if lips else [lerp(a, b, 0.45) for a, b in zip(rgb(base), rgb(deep))]

    def custom(n, c, r):
        x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
        x = n.math("ABSOLUTE", x)

        def spot(cx, wx, cz, wz):
            a, b = (n.math("DIVIDE", n.math("SUBTRACT", p, q), w) for p, q, w in ((x, cx, wx), (z, cz, wz)))
            return n.math("MULTIPLY", n.math("EXPONENT", n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)), -1.0)), n.ramp(y, -0.35, -0.7))
        warm = [q * w for q, w in zip(rgb(base), (0.96, 0.62, 0.55))]
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.3, 4), 0.42, 0.72), 0.25), c, rgb(deep))
        c = n.mix(n.math("MULTIPLY", spot(0.62, 0.30, 23.12, 0.32), 0.60 if lips else 0.42), c, warm)
        c = n.mix(n.math("MULTIPLY", spot(0.40, 0.26, 23.60, 0.17), 0.62), c, rgb(deep))
        c = n.mix(n.math("MULTIPLY", spot(0.0, 0.16, 22.86, 0.07), 0.45), c, rgb(deep))
        c = n.mix(n.math("MULTIPLY", spot(0.72, 0.24, 22.72, 0.30), 0.12 if lips else 0.40), c, rgb(deep))
        # Throat under the jaw and the hollow between the collar bones.
        under = n.math("MULTIPLY", n.ramp(z, 22.35, 21.95), n.ramp(z, 21.0, 21.6))
        c = n.mix(n.math("MULTIPLY", under, 0.45), c, rgb(deep))
        if not lips:
            beard = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(z, 22.98, 22.72), n.ramp(z, 21.9, 22.1)), n.ramp(y, 0.1, -0.4))
            c = n.mix(n.math("MULTIPLY", beard, 0.22), c, n.mix(0.5, rgb(deep), (0.05, 0.05, 0.06)))
        mouth = n.math("MAXIMUM", n.attr(), 0.0)
        c = n.mix(n.math("MULTIPLY", mouth, 0.85), c, lip)
        # Dark in the hollows, but not where a bare arm lies on the trunk.
        far = n.new("VectorMath", {0: n.new("CombineXYZ", {0: n.math("DIVIDE", n.math("SUBTRACT", x, 2.0), 1.25), 1: n.math("DIVIDE", y, 1.7), 2: n.math("DIVIDE", n.math("SUBTRACT", z, 19.4), 1.8)}).outputs[0]}, operation="LENGTH").outputs["Value"]
        dirt = n.ramp(n.math("ADD", n.cavity(0.7), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.7), 0.5), 0.35)), 0.3, 0.85)
        dirt = n.math("MULTIPLY", dirt, n.ramp(far, 0.85, 1.15))
        c = n.mix(n.math("MULTIPLY", dirt, 0.75), c, rgb(deep))
        r = n.math("ADD", r, n.math("MULTIPLY", dirt, 0.19))
        fine = n.noise(16, 3)
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", mouth, 0.2)), (fine, 0.006)
    return material(name, base, 0.50, 0.0, custom=custom, bevel=0.02)


def hair(name, tone):
    """Locks run downwards; light tips over a dark root."""
    base, light = HAIR[tone]

    def custom(n, c, r):
        s = n.noise(1.0, 5, n.scaled((6, 6, 0.8)), 0.7, 0.5)
        lock = n.noise(1.0, 3, n.scaled((2.2, 2.2, 0.5)), 0.5, 1.2)
        h = n.math("ADD", n.math("MULTIPLY", s, 0.45), n.math("MULTIPLY", lock, 0.55))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.50, 0.38), 0.6), c, (0.01, 0.008, 0.008))
        c = n.mix(n.ramp(h, 0.48, 0.66), c, rgb(light))
        thread = n.noise(1.0, 2, n.scaled((17, 17, 1.3)), 0.6, 0.4)
        c = n.mix(n.math("MULTIPLY", n.ramp(thread, 0.50, 0.36), 0.45), c, (0.01, 0.008, 0.008))
        c = n.mix(n.math("MULTIPLY", n.ramp(thread, 0.55, 0.70), 0.35), c, rgb(light))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.3)), (n.math("ADD", h, n.math("MULTIPLY", thread, 0.4)), 0.16)
    return material(name, base, 0.46, 0.0, custom=custom, grime=(0x080608, 0.7), bevel=0.02, grime_size=0.6)


class Draw:
    """Seams, ribs, panels and embroidery on a cloth, for the pattern of
    fabric(). Shapes are given in the plane they are seen in: "front" and
    "back" as (x, z), "side" as (y, z) on both outsides. Every shape may also
    stand out of the cloth or sink into it."""

    def __init__(self, n, c):
        self.n, self.c, self.high = n, c, 0.0
        self.x, self.y, self.z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
        self.out = n.math("ABSOLUTE", self.x)

    def facing(self, side):
        n = self.n
        return {"front": lambda: n.ramp(self.y, 0.25, -0.05), "back": lambda: n.ramp(self.y, 0.15, 0.45), "all": lambda: 1.0}[side]()

    def across(self, side):
        return self.y if side == "side" else self.x

    def both(self, *masks):
        out = masks[0]
        for m in masks[1:]:
            out = self.n.math("MULTIPLY", out, m)
        return out

    def path(self, pts, across):
        """Distance to a line through pts."""
        n, best = self.n, None
        for (a, b), (e, f) in zip(pts, pts[1:]):
            du, dv = e - a, f - b
            u, v = n.math("SUBTRACT", across, a), n.math("SUBTRACT", self.z, b)
            t = n.math("DIVIDE", n.math("ADD", n.math("MULTIPLY", u, du), n.math("MULTIPLY", v, dv)), du * du + dv * dv, clamp=True)
            u, v = n.math("SUBTRACT", u, n.math("MULTIPLY", t, du)), n.math("SUBTRACT", v, n.math("MULTIPLY", t, dv))
            d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))
            best = d if best is None else n.math("MINIMUM", best, d)
        return best

    def oval(self, a, z, ra, rz, across):
        """0 in the centre of an oval, 1 on its edge."""
        n = self.n
        u, v = n.math("DIVIDE", n.math("SUBTRACT", across, a), ra), n.math("DIVIDE", n.math("SUBTRACT", self.z, z), rz)
        return n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))

    def fill(self, mask, color=None, high=0.0, k=1.0):
        n = self.n
        if color is not None:
            self.c = n.mix(n.math("MULTIPLY", mask, k), self.c, color if not isinstance(color, int) else rgb(color))
        if high:
            self.high = n.math("ADD", self.high, n.math("MULTIPLY", mask, high))

    def dark(self, mask, k):
        self.c = self.n.mix(self.n.math("MULTIPLY", mask, k), self.c, self.n.mix(1.0, self.c, (0.12, 0.11, 0.13), "MULTIPLY"))

    def seam_at(self, d, where=1.0, wide=0.05, k=0.75):
        """A sewn seam where the distance d is 0: a dark groove between two
        raised edges."""
        n = self.n
        groove = n.math("MULTIPLY", n.ramp(d, wide * 1.5, wide * 0.4), where)
        edge = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(d, wide * 4.2, wide * 2.2), n.ramp(d, wide, wide * 2)), where)
        self.dark(groove, k)
        self.c = n.mix(n.math("MULTIPLY", edge, 0.22), self.c, n.mix(0.55, self.c, (1, 1, 1)))
        self.high = n.math("ADD", self.high, n.math("SUBTRACT", n.math("MULTIPLY", edge, 0.6), n.math("MULTIPLY", groove, 0.8)))

    def seam(self, pts, side="front", mirror=False, where=None, **look):
        a = self.out if mirror else self.across(side)
        face = self.n.ramp(self.out, *where) if where else 1.0 if side == "side" else self.facing(side)
        self.seam_at(self.path(pts, a), face, **look)

    def ribs(self, mask, along, count, high=0.7, k=0.45):
        """Quilted ribs, count for each unit of along."""
        n = self.n
        wave = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", along, count * pi)))
        self.dark(n.math("MULTIPLY", n.ramp(wave, 0.45, 0.05), mask), k)
        self.fill(n.math("MULTIPLY", n.math("POWER", wave, 0.6), mask), None, high)

    def shoulders(self, count=3.4, lo=18.0, hi=19.9):
        """Ribs over both shoulders, as on a flying suit."""
        n = self.n
        mask = self.both(n.ramp(self.out, 3.05, 3.35), n.ramp(self.z, lo - 0.1, lo + 0.1), n.ramp(self.z, hi + 0.1, hi - 0.1))
        self.ribs(mask, n.math("ADD", self.z, n.math("MULTIPLY", self.out, 0.45)), count)
        for z in (lo, hi):
            self.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", self.z, z)), n.ramp(self.out, 3.0, 3.3))

    def scrolls(self, mask, color, size=1.0, high=0.6, seed=0.0, thin=0.030):
        """Embroidered tendrils: the level lines of a swirling noise."""
        n = self.n
        v = n.new("Mapping", {"Vector": n.pos, "Location": (seed, 2.3 * seed, 1.7 * seed), "Scale": (size, size, size)}).outputs[0]
        q = n.noise(1.0, 1, v, 0.3, 2.6)
        d = n.math("MINIMUM", n.math("ABSOLUTE", n.math("SUBTRACT", q, 0.44)), n.math("ABSOLUTE", n.math("SUBTRACT", q, 0.60)))
        line = n.math("MULTIPLY", n.ramp(d, thin, thin * 0.4), mask)
        self.dark(n.math("MULTIPLY", n.ramp(d, thin * 2.2, thin), mask), 0.4)
        self.fill(line, color, high)

    def flowers(self, mask, colors, size=1.0, high=1.0):
        """Printed roses: petals wind out from the middle of scattered cells."""
        n = self.n
        v = n.new("Mapping", {"Vector": n.pos, "Scale": (size, size, size)}).outputs[0]
        cell = n.new("TexVoronoi", {"Vector": v, "Scale": 1.0, "Randomness": 0.8}, feature="F1")
        d = n.math("ADD", cell.outputs["Distance"], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(2.2 * size, 2), 0.5), 0.16))
        pick = n.new("SeparateColor", {"Color": cell.outputs["Color"]}).outputs
        some = n.math("MULTIPLY", mask, n.ramp(pick[0], 0.30, 0.34))
        leaf = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(d, 0.58, 0.52), n.ramp(n.noise(2.6 * size, 1), 0.50, 0.56)), some)
        self.fill(leaf, colors[2], 0.3, 0.85)
        inside = n.math("MULTIPLY", n.ramp(d, 0.42, 0.37), some)
        self.fill(inside, n.mix(n.ramp(pick[1], 0.45, 0.55), rgb(colors[0]), rgb(colors[1])), high * 0.4)
        petal = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", d, 24.0)))
        self.dark(n.math("MULTIPLY", n.ramp(petal, 0.40, 0.05), inside), 0.50)
        self.fill(n.math("MULTIPLY", n.ramp(petal, 0.7, 1.0), inside), (1.0, 0.85, 0.85), high * 0.5, 0.25)

    def done(self):
        return self.c, self.high


def fabric(name, color, shade, rough=0.72, fold=0.05, weave=0.012, pattern=None, sheen=0.0, scale=1.0, bevel=0.03, value=1.0, crinkle=0.0):
    """Cloth whose folds follow the body: it hangs straight down, gathers at the
    waist, and creases across a limb where joints() marks an elbow or a knee.
    pattern(n, colour) paints on it, and may return a height as well, see Draw;
    sheen (0..1) makes it satin, with bright ridges; value scales the light it
    returns; crinkle (0..1) adds fine slanting wrinkles."""
    def custom(n, c, r):
        high = None
        if pattern:
            c = pattern(n, c)
            if isinstance(c, tuple):
                c, high = c
        x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))

        def crease(sx, sy, sz, seed, slant=0.0, wobble=0.35):
            # Ridged noise, stretched along the axis with the smallest scale.
            up = n.math("ADD", z, n.math("MULTIPLY", n.math("ADD", x, y), slant)) if slant else z
            v = n.new("CombineXYZ", {0: n.math("MULTIPLY", x, sx * scale), 1: n.math("MULTIPLY", y, sy * scale), 2: n.math("ADD", n.math("MULTIPLY", up, sz * scale), seed)}).outputs[0]
            q = n.noise(1.0, 1, v, 0.4, wobble)
            return n.math("SUBTRACT", 1.0, n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 0.5)), 4.2), clamp=True)

        def swing(h, amount):
            return n.math("MULTIPLY", n.math("SUBTRACT", h, 0.45), amount)
        mark = n.math("MULTIPLY", n.attr(), -1.0)
        limb = n.ramp(mark, 0.02, 0.10)
        at = n.math("DIVIDE", n.math("SUBTRACT", z, 15.6), 1.5)
        waist = n.math("MULTIPLY", n.math("EXPONENT", n.math("MULTIPLY", n.math("MULTIPLY", at, at), -1.0)), n.math("SUBTRACT", 1.0, limb))
        hang_ = swing(crease(0.85, 0.75, 0.13, 3.1), n.math("SUBTRACT", 0.70, n.math("MULTIPLY", limb, 0.35)))
        gather = swing(crease(1.45, 1.35, 0.16, 9.7, 0.0, 0.1), n.math("MULTIPLY", waist, 0.70))
        # Creases round the joint: a wave down the limb, bent by slow noise.
        bend = n.math("ADD", n.math("MULTIPLY", n.noise(0.55, 2), 9.0), n.math("MULTIPLY", y, 1.6))
        wave = n.math("ABSOLUTE", n.math("SINE", n.math("ADD", n.math("MULTIPLY", z, 3.6), bend)))
        across = swing(n.math("SUBTRACT", 1.0, n.math("POWER", wave, 0.7)), n.math("MULTIPLY", n.ramp(mark, 0.15, 0.95), 1.25))
        ridge = n.math("ADD", n.math("ADD", 0.50, hang_), n.math("ADD", gather, across), clamp=True)
        small = None
        if crinkle:
            # Two crossing sets of fine wrinkles that come and go in patches.
            some = n.ramp(n.noise(0.55, 2), 0.36, 0.60)
            one = n.math("MULTIPLY", crease(1.5, 1.4, 1.35, 21.3, 0.75, 0.6), some)
            two = n.math("MULTIPLY", crease(1.3, 1.6, 1.75, 5.9, -0.55, 0.6), n.math("SUBTRACT", 1.0, some))
            small = n.math("MAXIMUM", one, two)
        soft = n.noise(1.0, 2, n.scaled((0.9 * scale, 0.9 * scale, 0.35 * scale)), 0.5, 0.3)
        h = n.math("ADD", n.math("MULTIPLY", ridge, 0.80), n.math("MULTIPLY", soft, 0.20))
        c = n.mix(0.14, c, n.mix(0.72, c, rgb(shade)))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.62, 0.30), 0.62), c, n.mix(0.80, c, rgb(shade)))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.72, 0.90), 0.05 + 0.28 * sheen), c, n.mix(0.42, c, (1, 1, 1)))
        if crinkle:
            c = n.mix(n.math("MULTIPLY", n.ramp(small, 0.30, 0.02), 0.34 * crinkle), c, n.mix(0.85, c, rgb(shade)))
            c = n.mix(n.math("MULTIPLY", n.ramp(small, 0.62, 0.95), (0.20 + 0.25 * sheen) * crinkle), c, n.mix(0.5, c, (1, 1, 1)))
            h = n.math("ADD", h, n.math("MULTIPLY", n.math("SUBTRACT", small, 0.4), 0.22 * crinkle * 0.05 / fold))
        if high is not None:
            h = n.math("ADD", h, n.math("MULTIPLY", high, 0.012 / fold))
        if value != 1:
            c = n.mix(1.0, c, (value, value, value), "MULTIPLY")
        fine = n.noise(1.0, 2, n.scaled((20, 20, 26)))
        r = n.math("ADD", n.math("SUBTRACT", r, n.math("MULTIPLY", ridge, 0.10)), n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.12))
        return c, r, (n.math("ADD", h, n.math("MULTIPLY", fine, 0.35 * weave / max(fold, 1e-3))), fold * 5.0)
    return material(name, color, rough - 0.34 * sheen, 0.0, custom=custom, grime=(shade, 0.85), bevel=bevel, grime_size=1.0)


def leather(name, color, light, rough=0.38, wear=0.6):
    """Polished leather, straps and soles, rubbed on the edges."""
    def custom(n, c, r):
        s = n.cells(5.5)
        soft = n.noise(1.6, 4)
        c = n.mix(n.math("MULTIPLY", n.ramp(soft, 0.45, 0.75), 0.4), c, rgb(light))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", soft, 0.5), 0.3)), (n.math("ADD", n.math("MULTIPLY", s, 0.25), soft), 0.025)
    return material(name, color, rough, 0.0, custom=custom, grime=(0x0A0808, 0.6), wear=(light, wear), bevel=0.035, grime_size=0.6)


def marble(*layers, size=1.0, stretch=(1.0, 1.0, 0.7)):
    """Pattern of blotches: layers are (hex, scale, threshold)."""
    def paint(n, c):
        for i, (color, scale, cut) in enumerate(layers):
            x = n.new("Mapping", {"Vector": n.pos, "Location": (3.1 * i + 1.7, 7.3 * i, 2.9 * i), "Scale": tuple(size * scale * s for s in stretch)}).outputs[0]
            c = n.mix(n.ramp(n.noise(1.0, 3, x, 0.55, 0.8), cut, cut + 0.07), c, rgb(color))
        return c
    return paint


def kinds(name, tone, tones, lips=None, eyes=0x3A2A1C, brow="brown", value=1.0, crinkle=0.0):
    """The materials every person has, plus tones = {key: maker(name)}. value
    scales the brightness of all the cloth, crinkle its fine wrinkles."""
    c = {k: f"{name}.{k}.{slot}" for k, slot in (("skin", "skin"), ("eye", "visor"), ("iris", "visor"), ("pupil", "dark"), ("hair", "suit"))}
    skin(c["skin"], tone, lips)
    material(c["eye"], 0xCFC8BE, 0.12, bevel=0)
    material(c["iris"], eyes, 0.08, bevel=0)
    material(c["pupil"], 0x0B090A, 0.25, bevel=0)
    hair(c["hair"], brow)
    for key, (slot, make, *args) in tones.items():
        c[key] = f"{name}.{key}.{slot}"
        look = dict(args.pop()) if args and isinstance(args[-1], dict) else {}
        if make is fabric:
            look.setdefault("value", value)
            look.setdefault("crinkle", crinkle)
        make(c[key], *args, **look)
    return c
