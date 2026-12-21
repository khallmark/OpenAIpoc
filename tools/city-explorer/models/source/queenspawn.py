"""Queenspawn. The 11QNSPWN plate gives the head, tentacles and skin; the
unit sprites give the long grub body, which never turns: only the head and
tentacles swing between the five facings."""

from kit import *

R = "queenspawn"
HIDE, SKIN, VEIN, CLAW, GILL = (f"{R}.{s}" for s in ("hide", "skin", "vein", "claw", "gill"))
JOINTS = 7
HEAD = Vector((0, -13.5, 8.8))
REACH = 1.55  # the sprites show longer, thinner tentacles than the plate

# distance along the body, centre height, half width, half height
BODY = [(-18.5, 8.7, 0.05, 0.05), (-18.3, 8.7, 1.5, 1.4), (-17.5, 8.7, 2.9, 2.8), (-15.6, 8.8, 4.5, 4.4), (-12.4, 8.8, 5.1, 5.1), (-6.5, 9.0, 6.5, 6.8),
        (0, 8.6, 7.9, 7.9), (6, 7.6, 7.9, 7.0), (12, 6.4, 6.8, 5.9), (18, 5.0, 5.2, 4.6), (23, 3.8, 3.7, 3.4), (28.5, 3.2, 2.5, 2.4), (32.5, 3.2, 1.4, 1.4), (35, 3.5, 0.05, 0.05)]

# Root direction on the head (degrees left, degrees up), then the path as
# (forward, left, up) offsets from the head centre.
TENTACLES = [
    ((46, 30), [(6.0, 4.6, 3.4), (9.5, 6.2, 5.6), (13.5, 6.6, 5.0), (16.5, 7.6, 2.4), (19.5, 9.0, 1.4), (22.0, 9.4, 2.6)]),
    ((-40, 34), [(6.0, -4.0, 4.0), (9.0, -4.6, 6.8), (12.5, -4.4, 7.0), (15.5, -5.2, 4.2), (18.0, -7.0, 2.2), (20.8, -7.6, 2.8)]),
    ((78, 2), [(4.0, 7.0, -0.4), (6.5, 9.8, 0.6), (9.5, 11.4, -0.8), (12.0, 11.6, -3.6), (14.5, 12.6, -4.8), (17.0, 13.8, -4.2)]),
    ((-76, 0), [(4.2, -7.0, -0.6), (7.0, -9.4, 0.2), (10.4, -10.2, -1.4), (13.0, -11.2, -4.0), (15.6, -12.8, -4.8), (18.2, -13.0, -3.8)]),
    ((34, -30), [(5.8, 3.6, -3.0), (8.6, 4.6, -5.2), (12.0, 4.2, -6.4), (15.4, 3.2, -6.0), (18.6, 3.0, -4.6), (21.0, 4.0, -3.4)]),
    ((-32, -30), [(5.8, -3.4, -3.0), (8.8, -3.8, -5.4), (12.4, -3.0, -6.6), (16.0, -2.2, -5.6), (19.0, -2.4, -4.4), (21.6, -1.6, -4.4)]),
]


def surface(turn, y, lift=0.0):
    """turn is radians from the top towards the left."""
    z, rx, rz = curve(BODY, y)
    t = smoothstep(-9, 2, y) * smoothstep(35, 25, y)
    fold = 0.035 * sin(1.15 * y + 0.7 * sin(2 * turn)) * t
    p = Vector((sin(turn) * 1.1, y * 0.17, cos(turn) * 1.1))
    lump = 0.15 * noise.noise(p * 1.25) * t + 0.05 * noise.noise(p * 3.1 + Vector((7, 1, 3))) * smoothstep(-13, -8, y)
    # Two swollen lobes either side of the spine, and a flattened belly.
    lobe = 0.05 * (cos(2 * turn) * -1 + 1) * smoothstep(-8, -2, y) * smoothstep(12, 4, y) * (cos(turn) > 0)
    k = 1 + fold + lump + lobe
    q = Vector(((rx * k + lift) * sin(turn), y, z + (rz * k + lift) * cos(turn)))
    q.z = max(q.z, 0.12 + 0.25 * abs(cos(turn)) * 0)
    return q


def trunk(y):
    t = smoothstep(-8.0, -13.5, y)
    if t >= 1:
        return "head"
    if y < 4:
        return {"head": t, "body": 1 - t}
    k = smoothstep(4, 22, y)
    return {"body": 1 - k, "tail": k}


def paints():
    def hide(n, c, r):
        y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
        rear = n.ramp(y, -7.0, 6.0)
        cells = n.cells(1.35)
        fine = n.cells(2.9)
        blot = n.ramp(n.noise(0.34, 5, rough=0.6), 0.40, 0.64)
        c = n.mix(n.math("MULTIPLY", blot, 0.7), c, rgb(0x565E08))
        c = n.mix(n.math("MULTIPLY", rear, 0.55), c, rgb(0x5C6410))
        # The sprites mottle the grub with purple-red; the plate's head is clean.
        spot = n.math("MULTIPLY", n.ramp(n.noise(0.85, 5, rough=0.72, distort=0.6), 0.45, 0.58), n.math("ADD", n.math("MULTIPLY", rear, 0.85), 0.05))
        c = n.mix(spot, c, rgb(0x6A2431))
        lime = n.math("MULTIPLY", n.ramp(n.noise(1.1, 4, rough=0.7), 0.52, 0.66), n.math("ADD", n.math("MULTIPLY", rear, 0.35), 0.2))
        c = n.mix(lime, c, rgb(0x5E8A14))
        c = n.mix(n.math("MULTIPLY", n.ramp(cells, 0.55, 0.95), 0.55), c, rgb(0x2C2E04))
        bead = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, cells), 0.8), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, fine), 0.35))
        depth = n.math("MULTIPLY", bead, n.math("ADD", n.math("MULTIPLY", n.ramp(y, -13, -4), 0.85), 0.15))
        return c, n.math("ADD", r, n.math("MULTIPLY", rear, 0.16)), (depth, 0.32)

    material(HIDE, 0x8F9610, 0.38, 0.0, custom=hide, grime=(0x15160A, 0.7), bevel=0.9, grime_size=2.2)

    def skin(n, c, r):
        # mask runs from the head (0) to the wrist (1): rings, then a purple cuff.
        t = n.attr()
        ring = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("ADD", n.math("MULTIPLY", t, 340.0), n.math("MULTIPLY", n.noise(0.7, 2), 5.0))), 0.5), 0.5)
        ring = n.math("MULTIPLY", ring, n.ramp(t, 0.05, 0.22))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.5, 4), 0.42, 0.66), 0.5), c, rgb(0x68700A))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, ring), n.math("MULTIPLY", n.ramp(t, 0.05, 0.22), 0.28)), c, rgb(0x4A5206))
        c = n.mix(n.math("MULTIPLY", n.ramp(t, 0.84, 0.95), 0.92), c, rgb(0x6E3A3C))
        return c, r, (ring, 0.075)

    material(SKIN, 0x8F9610, 0.27, 0.0, custom=skin, grime=(0x1C1E06, 0.5), bevel=0.9, grime_size=1.6)
    material(VEIN, 0x5A3444, 0.42, 0.0, vary=(0x7A5058, 1.6, 0.8), bevel=0)
    material(CLAW, 0x5DA486, 0.2, 0.0, vary=(0x9CD2B0, 0.8, 0.8), grime=(0x18382E, 0.8), bevel=0.05, grime_size=0.5)
    material(GILL, 0x3C1024, 0.22, 0.0, vary=(0x0C0208, 0.9, 0.8), bevel=0)


def skeleton(paths):
    bones = {"root": (None, (0, 0, 0), (0, 0, 2)), "body": ("root", (0, 2, 7), (0, 12, 6)), "tail": ("body", (0, 12, 6), (0, 32, 2.6)),
             "head": ("body", tuple(HEAD), tuple(HEAD + Vector((0, -4, 0))))}
    for i, p in enumerate(paths, 1):
        for j in range(JOINTS):
            a, b = p[round(j * (len(p) - 1) / JOINTS)], p[round((j + 1) * (len(p) - 1) / JOINTS)]
            bones[f"tentacle{i}_{j + 1}"] = ("head" if j == 0 else f"tentacle{i}_{j}", tuple(a), tuple(b))
    return rig("rig", bones)


def centre_lines():
    out = []
    for (left, up), points in TENTACLES:
        a, b = math.radians(left), math.radians(up)
        d = Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
        keys = [HEAD + d * 1.8, HEAD + d * 4.4] + [HEAD + Vector((x * (1 + 0.012 * f), -5 - (f - 5) * REACH, z * 1.15 + 0.13 * f)) for f, x, z in points]
        keyed = [(k, *p) for k, p in enumerate(keys)]
        line = [Vector(curve(keyed, k * (len(keys) - 1) / 60)) for k in range(61)]
        # Even spacing keeps rings and joints regular.
        length = [0]
        for p, q in zip(line, line[1:]):
            length.append(length[-1] + (q - p).length)
        even = []
        for k in range(43):
            want, j = length[-1] * k / 42, 0
            while j < 59 and length[j + 1] < want:
                j += 1
            even.append(line[j].lerp(line[j + 1], (want - length[j]) / max(1e-6, length[j + 1] - length[j])))
        out.append(even)
    return out


def build():
    paints()
    paths = centre_lines()
    arm = skeleton(paths)
    m = Mesh(R)

    # One closed grub from the head to the tail.
    sides = 36
    stations = [-18.5, -18.3, -17.9, -17.1, -16.0, -15.0, -13.8, -12.4, -11.0, -9.4, -7.6, -6.0] + [-4.4 + 1.5 * k for k in range(24)] + [31.6, 33.0, 34.2, 35.0]
    rows = [[m.v(surface(i * TAU / sides, y), trunk(y)) for i in range(sides)] for y in stations]
    m.grid(rows, HIDE, wrap=True, flip=False)

    # Tentacles: a flared root that leaves the head on a tangent.
    for i, p in enumerate(paths, 1):
        def weight(t, i=i):
            if t < 0.10:
                k = smoothstep(0.02, 0.10, t)
                return {"head": 1 - k, f"tentacle{i}_1": k} if k else "head"
            x = t * JOINTS - 0.5
            j = min(JOINTS - 1, max(0, math.floor(x)))
            k = min(1, max(0, x - j))
            a, b = f"tentacle{i}_{j + 1}", f"tentacle{i}_{min(JOINTS, j + 2)}"
            return {a: 1 - k, b: k} if a != b and k else a

        def radius(t):
            r = lerp(1.02, 0.66, min(1, t * 1.15))
            r += 1.8 * (1 - smoothstep(0.0, 0.17, t))
            return r + 0.24 * smoothstep(0.80, 0.92, t) - 0.30 * smoothstep(0.93, 1.0, t)
        m.tube(p, radius, SKIN, sides=12, weight=weight, mask=lambda t: t, caps=False)
        # Two-pronged claw, like a cloven hoof.
        m.bone = f"tentacle{i}_{JOINTS}"
        end, d = p[-1], (p[-1] - p[-4]).normalized()
        flat = d.cross(Vector((0, 0, 1))).normalized()
        m.tube([end - d * 0.25, end + d * 0.18], 0.68, CLAW, sides=12)
        for s in (-1, 1):
            tip = [end + flat * s * o + d * f for o, f in ((0.30, -0.2), (0.44, 0.45), (0.46, 1.10), (0.30, 1.75), (0.10, 2.15))]
            m.tube(tip, lambda t: [0.50, 0.52, 0.42, 0.22, 0.02][round(t * 4)], CLAW, sides=9, shape=lambda t, a: 1.0 + 0.22 * abs(sin(a)))

    # Mouth: short ribbed trunk, dark throat and two rings of teal teeth.
    m.bone = "head"
    aim = Vector((0, -0.80, -0.60)).normalized()
    start = HEAD + aim * 2.6
    side, up = Vector((1, 0, 0)), Vector((1, 0, 0)).cross(aim).normalized()
    at = lambda f, a, r: start + aim * f + (side * cos(a) + up * sin(a)) * r
    n = 24
    outer = [(0, 4.0, 0), (1.0, 3.1, 0.02), (2.0, 2.6, 0.04), (3.0, 2.45, 0.3), (3.9, 2.5, 0.7), (4.6, 2.66, 0.92), (4.95, 2.6, 1.0), (5.0, 2.35, 1.0)]
    rings = [[m.v(at(f, i * TAU / n, r), mask=t) for i in range(n)] for f, r, t in outer]
    m.grid(rings, SKIN, wrap=True, flip=True)
    inner = [(5.0, 2.35), (4.6, 2.05), (3.6, 1.8), (2.2, 1.3), (1.2, 0.6), (1.0, 0.02)]
    throat = [[m.v(at(f, i * TAU / n, r)) for i in range(n)] for f, r in inner]
    m.grid(throat, GILL, wrap=True, flip=True)
    for count, f, r, size in ((13, 4.65, 2.02, 1.0), (10, 3.6, 1.75, 0.8)):
        for i in range(count):
            a = (i + 0.5 * (count == 10)) * TAU / count
            m.tube([at(f, a, r + 0.1), at(f + 0.1, a, r - 0.55 * size), at(f + 0.45, a, r - 1.05 * size)], lambda t: [0.30, 0.19, 0.015][round(t * 2)] * size, CLAW, sides=6, caps=False)

    # Raised, branching veins over the hump. (degrees from the top, y)
    def vein(path, size):
        pts = []
        for (a0, y0), (a1, y1) in zip(path, path[1:]):
            pts += [(lerp(a0, a1, k / 5), lerp(y0, y1, k / 5)) for k in range(5)]
        pts.append(path[-1])
        for _ in range(2):
            pts = [pts[0]] + [tuple((a[c] + 2 * b[c] + d[c]) / 4 for c in (0, 1)) for a, b, d in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
        line = [surface(math.radians(a), y, 0.02) for a, y in pts]
        ys = [q[1] for q in pts]
        last = len(line) - 1
        m.tube(line, lambda t: size * 0.82 * (1.0 - 0.75 * t) * (1 + 0.15 * sin(t * last * 1.7)), VEIN, sides=6, weight=lambda t: trunk(ys[round(t * last)]))
    for s in (1, -1):
        vein([(s * 6, 9), (s * 14, 5), (s * 8, 1.5), (s * 20, -1.5), (s * 26, -5), (s * 40, -7.5), (s * 52, -11.6)], 0.42)
        vein([(s * 20, -1.5), (s * 38, 0.5), (s * 50, -1.5), (s * 66, -0.5), (s * 78, -3.5)], 0.34)
        vein([(s * 38, 0.5), (s * 46, 4), (s * 62, 5.5), (s * 70, 9)], 0.30)
        vein([(s * 26, -5), (s * 12, -6.5), (s * 8, -9), (s * 16, -11)], 0.28)
        vein([(s * 40, -7), (s * 56, -5), (s * 70, -6.5), (s * 84, -5.6)], 0.28)
        vein([(s * 14, 5), (s * 30, 7.5), (s * 34, 11), (s * 48, 13.5)], 0.32)
        vein([(s * 52, -11.6), (s * 66, -10.4), (s * 80, -11.6)], 0.22)
    vein([(-100, 6), (-92, 2), (-104, -1), (-96, -4)], 0.28)
    vein([(100, 4), (90, 1), (98, -3)], 0.28)

    # Pores: a line across the brow and a row of craters down the spine.
    def pore(a, y, r):
        p, q = surface(math.radians(a), y), surface(math.radians(a), y, 1)
        frame = (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()
        m.bone = trunk(y)
        m.xf = Matrix.Translation(p) @ frame
        m.lathe([(-0.25, r * 1.8), (r * 0.30, r * 1.25), (r * 0.42, r * 0.95), (r * 0.25, r * 0.75)], VEIN, axis="z", sides=9, caps=False, flow=1)
        m.lathe([(r * 0.25, r * 0.76), (-0.02, 0.0)], GILL, axis="z", sides=9, caps=False, flow=1)
        m.xf = Matrix()
    for k in range(8):
        for s in (1, -1):
            pore(s * (66 - 8.4 * k), -13.2 + 0.42 * k + 0.25 * sin(2 * k), 0.13 + 0.022 * k)
    for k in range(9):
        pore(4 * sin(k * 2.2), 4.2 + 2.3 * k, 0.55 - 0.035 * k)

    ob = m.object(arm)
    bake([ob], 1024, occlusion=3.5)

    # The five facings of the original only swing the head and tentacles.
    def curl(phase, yaw=0.0, sway=1.0):
        pose = {"head": (0, 0, yaw)}
        for i in range(1, 7):
            for j in range(1, JOINTS + 1):
                w = phase * TAU + i * 1.9 - j * 0.75
                pose[f"tentacle{i}_{j}"] = ((2.0 + 1.1 * j) * sin(w) * sway, 0, (1.6 + 1.2 * j) * sin(w * 1 + 1.3 + i) * sway)
        pose["tail"] = (0, 0, 3.5 * sin(phase * TAU) * sway)
        return pose
    clip(arm, "idle", [(k * 0.5, curl(k / 8)) for k in range(9)])
    for d in (0, 1, 2, 3, 7):
        still = curl(0, -45 * ((d + 4) % 8 - 5) - (14 if d in (1, 2, 3) else 0), 0)
        clip(arm, f"swing_{d}", [(0, still), (1 / 24, still)])


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_QUEENSPAWN"], "rig": "own",
                      "inferred": ["rear, belly and far side of the grub body"]})}
