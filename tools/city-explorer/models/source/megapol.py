"""X-COM agent in Megapol armour. ARMOUR1 gives the front and the details, the
eight-way unit sprites give the back, the proportions and the poses."""

from suit_parts import *

R = "megapol"
P, T, D, S, V = (f"{R}.{k}" for k in ("plate", "trim", "dark", "suit", "visor"))


def paints():
    def steel(n, c, r):
        # Diagonal hand-brushed strokes over a soft, cloudy polish.
        x = n.new("Mapping", {"Vector": n.pos, "Rotation": (0.5, 0.6, 0.3), "Scale": (1.3, 11.0, 11.0)}).outputs[0]
        s = n.noise(1.7, 5, x, 0.72)
        cloud = n.noise(0.55, 4)
        c = n.mix(n.ramp(s, 0.46, 0.68), c, rgb(0xE2DCD8))
        c = n.mix(n.math("MULTIPLY", n.ramp(cloud, 0.40, 0.70), 0.70), c, rgb(0x6F6864))
        # Dark strokes, and brown shadow that pools between the plates. The arm
        # must not leave its shadow on the hip, because it moves away.
        near = n.new("AmbientOcclusion", {"Distance": 2.6}, samples=8, only_local=True).outputs["AO"]
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.46, 0.30), 0.60), c, rgb(0x453F3C))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.math("SUBTRACT", 1.0, near, clamp=True), 0.12, 0.62), 0.80), c, rgb(0x252020))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.34)), (s, 0.05)

    material(P, 0xB4AEA9, 0.36, 0.88, custom=steel, grime=(0x15110E, 0.85), wear=(0xF2EEE6, 0.7), bevel=0.05, grime_size=0.7)
    material(T, 0xC9CED4, 0.22, 1.0, grime=(0x1A1A1E, 0.7), wear=(0xFFFFFF, 0.5), bevel=0.035, grime_size=0.4)
    material(D, 0x17171A, 0.42, 0.25, vary=(0x2A2A2E, 3, 0.7), wear=(0x6A6A70, 0.55), bevel=0.04)

    def fibre(n, c, r):
        # Wet red bands wrapped round the limb, with glowing highlights.
        x = n.new("SeparateXYZ", {0: n.pos})
        wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 12.0)
        band = n.math("SINE", n.math("ADD", n.math("MULTIPLY", x.outputs[2], 21.0), wob))
        band = n.math("ADD", n.math("MULTIPLY", band, 0.5), 0.5)
        fine = n.noise(1.0, 4, n.scaled((3.5, 3.5, 9)), 0.7)
        h = n.math("ADD", n.math("MULTIPLY", band, 0.42), n.math("MULTIPLY", fine, 0.85))
        c = n.mix(n.ramp(h, 0.34, 0.74), rgb(0x240202), rgb(0x8A0A05))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.76, 1.0), 0.6), c, rgb(0xC8380F))
        # Fine glowing threads over the bands, as on the plate's neck and gloves.
        thread = n.ramp(n.noise(1.0, 3, n.scaled((5.0, 5.0, 15.0)), 0.6, 0.6), 0.60, 0.72)
        c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", thread, n.ramp(h, 0.45, 0.8)), 0.75), c, rgb(0xE0561A))
        return c, r, (h, 0.09)

    material(S, 0x8A0D08, 0.34, 0.0, custom=fibre, grime=(0x0C0202, 0.7), bevel=0, grime_size=0.9)
    material(V, 0x34060A, 0.10, 0.1, vary=(0x100204, 1.5, 0.8), bevel=0)


def helmet(arm):
    m = Armour("helmet").on("l").rigid("head")
    c = Vector((0, 0.18, 24.15))

    def skull(u, v, d=0.0):
        """u degrees from the front, v degrees above the equator."""
        a, b = math.radians(u), math.radians(v)
        drop = max(0.0, -sin(b))
        rx, ry, rz = 1.72 + 0.28 * drop + d, 2.02 + 0.20 * drop + d, 1.92 + d
        return c + Vector((rx * cos(b) * sin(a), -ry * cos(b) * cos(a), rz * sin(b)))

    # Dome with a raised crown line, brow band and a flared neck guard.
    rows = [[m.v(skull(360 * i / 28, v, 0.0)) for i in range(28)] for v in (-8, 6, 14, 28, 42, 56, 68, 79, 89.5)]
    m.grid(rows, P, wrap=True)
    band = [(-20, 0.10), (-18, 0.20), (-3, 0.24), (4, 0.24), (6, 0.12), (6, 0.0)]
    rows = [[m.v(skull(46 + 268 * i / 24, v, d)) for i in range(25)] for v, d in band]
    m.grid(rows, P)
    m.shell(skull, (58, 302, 14), -46, -14, P, 0.16, 6, under=-0.35)
    m.shell(lambda u, v, d=0: skull(u, v, d + (0.20 if v < -48 else 0.05)), (64, 296, 14), -60, -42, P, 0.20, 5, under=-0.35)
    # Small notched plates on the band, and the ear boxes of the blueprint.
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.shell(skull, (68, 112, 6), -13, 3, D, 0.32, 5)
        m.shell(skull, (72, 104, 6), -10, 0, P, 0.62, 5)
        m.shell(skull, (128, 150, 5), -10, 0, D, 0.27, 5)
        # Swept, tapering crest plates that rise from the brow.
        blade = []
        for k in range(9):
            t = k / 8
            base = skull(20 + 78 * t, 30 + 22 * sin(pi * t * 0.8), -0.12)
            tall = 1.65 * (t / 0.80) ** 0.9 if t < 0.80 else 1.65 * (1 - ((t - 0.80) / 0.20) ** 1.3)
            out = Vector((0.62, 0.30, 0.80)).normalized()
            n_ = Vector((0.86, 0.12, -0.50)).normalized() * lerp(0.06, 0.15, sin(pi * t))
            top = base + out * max(0.08, tall)
            blade.append([m.v(q) for q in (base - n_, top - n_ * 0.35, top + n_ * 0.35, base + n_)])
        m.grid(blade, P, wrap=True, smooth=False)
        m.f(blade[0][::-1], P, False)
        m.f(blade[-1], P, False)
        # Eye socket: a bright raised frame round a slanted dark red lens.
        outline = [(0.13, 24.15), (0.36, 24.70), (0.80, 24.95), (1.18, 24.72), (1.22, 24.15), (1.00, 23.55), (0.62, 23.02), (0.24, 23.30)]
        front = lambda x, z, d: Vector((x, -2.12 - d + 0.55 * max(0, x - 0.2) ** 1.7 + 0.05 * (z - 24) ** 2, z))
        mid = Vector((sum(p[0] for p in outline) / 8, 0, sum(p[1] for p in outline) / 8))
        ring = []
        for k, d in ((1.24, 0.02), (1.20, 0.22), (1.02, 0.26), (0.92, 0.10)):
            ring.append([m.v(front(mid.x + (x - mid.x) * k, mid.z + (z - mid.z) * k, d)) for x, z in outline])
        m.grid(ring, T, wrap=True, flip=True)
        lens = [[m.v(front(mid.x + (x - mid.x) * k, mid.z + (z - mid.z) * k, d)) for x, z in outline] for k, d in ((0.94, 0.09), (0.55, 0.17), (0.02, 0.20))]
        m.grid(lens, V, wrap=True, flip=True)
        # Cheek plates sweep down from the temples to points beside the chin.
        cheek = lambda y, z, d=0.0: Vector((1.22 + d - 0.30 * smoothstep(-1.3, -2.5, y) - 0.16 * (23.6 - z), y, z))
        m.cut(cheek, [(-1.05, 24.05), (-1.75, 23.75), (-2.28, 22.75), (-2.42, 21.55), (-1.75, 22.05), (-1.0, 22.55)], P, 0.16, step=0.6, edge=0.08, under=-0.12, closed=True)
    m.on("l").rigid("head")
    # Face mask: backing, central ridge and snout with a grille.
    m.box((-0.98, -1.88, 22.35), (0.98, -0.6, 24.75), D, 0.30)
    m.prism([(-1.90, 25.0), (-2.38, 24.7), (-2.36, 23.9), (-2.42, 23.35), (-2.30, 23.2), (-1.7, 23.2), (-1.5, 24.9)], -0.13, 0.13, T, bevel=0.06)
    # Steel jaw of the skull: hollow nose, two cheek bones, faceted chin.
    rows = []
    for z, w, y in [(23.32, 0.62, -2.16), (22.98, 0.66, -2.34), (22.62, 0.60, -2.56), (22.15, 0.50, -2.58), (21.75, 0.34, -2.36), (21.60, 0.26, -1.90)]:
        rows.append([m.v((x * w, y + 0.62 * max(0, abs(x) - 0.45) ** 1.5, z)) for x in (-1.7, -1.1, -0.5, 0, 0.5, 1.1, 1.7)])
    m.grid(rows, P, flip=True, smooth=False)
    m.prism([(-0.30, 22.92), (0.0, 23.20), (0.30, 22.92), (0.0, 23.0)], -2.62, -2.2, D, axis="y", bevel=0.02)
    # Brow visor lip.
    m.shell(skull, (-52, 52, 14), lambda s: 13 - 9 * abs(2 * s - 1), 27, P, 0.34, 5)
    # Neck seal: runs down inside the collar.
    loft(m, torso([(21.0, 1.15, 1.10, 0.1), (22.0, 1.10, 1.12, 0.05), (23.6, 1.30, 1.40, 0.1)]), [21.2, 21.6, 22.0, 22.5, 23.4], S, trunk_weight, 18)
    return m.deepen(1.12).object(arm)


def body(arm):
    m = Armour("body").on("l").rigid("chest")
    skin = torso(TRUNK)
    zs = [13.3, 13.8, 14.4, 15.0, 15.6, 16.2, 16.8, 17.5, 18.2, 18.9, 19.5, 20.0, 20.4, 20.8, 21.2, 21.6, 22.1]
    loft(m, skin, zs, S, trunk_weight, 28)

    # Front: a breast plate on each side of one waisted plate, with the black
    # harness showing as a line round all of them.
    front, rear = facing(TRUNK), facing(TRUNK, True)
    both = lambda pts: pts + [(-x, z) for x, z in pts[::-1] if x]
    first = len(m.verts)
    m.cut(front, both([(0, 18.95), (0.45, 19.10), (1.55, 20.22), (2.15, 19.90), (2.55, 19.15), (2.55, 17.80), (2.05, 17.10), (1.50, 16.50), (1.85, 15.95), (1.92, 14.05), (0, 14.05)]), D, 0.12, step=0.8, edge=0.06)
    m.cut(front, both([(0, 19.02), (0.55, 18.98), (1.62, 17.86), (1.72, 17.42), (1.20, 16.52), (1.52, 15.92), (0.72, 15.30), (0, 15.30)]), P, 0.34, step=0.7, edge=0.09, dome=0.10)
    m.cut(front, both([(0, 18.05), (0.34, 18.30), (0.80, 18.25), (0.84, 16.55), (0.62, 16.25), (0, 16.25)]), P, 0.52, step=0.7, edge=0.07)
    m.cut(front, both([(0, 15.20), (0.30, 14.42), (0.74, 14.46), (0.74, 15.80), (0.56, 16.12), (0, 16.12)]), P, 0.56, step=0.7, edge=0.07)
    y = front(0, 17.9).y
    m.prism([(-0.48, 18.42), (-0.24, 18.42), (0, 17.90), (0.24, 18.42), (0.48, 18.42), (0.11, 17.50), (-0.11, 17.50)], y - 0.70, y - 0.35, T, axis="y", bevel=0.04)
    at = front(0, 16.85, 0.50)
    m.disc(at, (0, -1, 0.04), 0.60, T, high=0.20, cross=D)
    m.cut(rear, both([(0, 20.35), (1.6, 20.45), (2.45, 19.6), (2.45, 17.6), (1.85, 16.4), (1.85, 13.95), (0, 13.95)]), D, 0.10, step=0.9, edge=0.06)
    m.cut(rear, both([(0, 20.1), (0.20, 20.1), (0.20, 15.6), (0, 15.6)]), T, 0.40, step=0.9, edge=0.05)
    for s in ("l", "r"):
        m.on(s)
        m.cut(front, [(0.62, 19.08), (1.55, 20.02), (2.04, 19.70), (2.40, 19.05), (2.40, 17.92), (1.92, 17.38), (1.78, 17.90), (0.86, 18.86)], P, 0.42, step=0.55, edge=0.10, dome=0.14)
        # Slot at the top, and the roller in its black recess below.
        m.cut(front, [(1.42, 19.66), (1.58, 19.80), (2.02, 19.36), (1.86, 19.22)], D, 0.60, step=0.9, edge=0.03, under=0.2)
        m.cut(front, [(0.80, 18.72), (1.02, 18.92), (1.90, 18.02), (1.66, 17.74)], D, 0.50, step=0.7, edge=0.04)
        m.tube([front(x, z, 0.60) for x, z in ((0.98, 18.68), (1.32, 18.33), (1.66, 17.98))], 0.13, T, sides=8)
        # Waist plate flaring to the hip, with its buckled clip.
        m.cut(front, [(0.82, 15.30), (1.50, 15.80), (1.90, 15.25), (1.92, 14.15), (0.84, 14.42)], P, 0.36, step=0.6, edge=0.09, dome=0.05)
        m.cut(front, [(1.02, 15.32), (1.40, 15.40), (1.44, 14.72), (1.06, 14.66)], D, 0.52, step=0.9, edge=0.05)
        for z in (14.88, 15.02, 15.16):
            q = front(1.23, z, 0.55)
            m.box((q.x - 0.14, q.y - 0.05, z - 0.04), (q.x + 0.14, q.y + 0.08, z + 0.04), T, 0.015)
        # Back: a broad blade plate, a rib plate and a loin plate.
        m.cut(rear, [(0.30, 20.10), (1.35, 20.25), (2.15, 19.70), (2.36, 18.70), (1.95, 17.75), (0.95, 17.35), (0.30, 17.60)], P, 0.36, step=0.6, edge=0.11, dome=0.30)
        m.cut(rear, [(0.30, 17.35), (0.90, 17.12), (1.80, 17.45), (1.72, 16.10), (0.30, 15.85)], P, 0.28, step=0.7, edge=0.09, dome=0.08)
        m.cut(rear, [(0.10, 15.55), (1.80, 15.75), (1.85, 14.10), (0.75, 13.75), (0.10, 13.75)], P, 0.32, step=0.7, edge=0.09, dome=0.10)
        m.shell(skin, (72, 108, 6), 13.95, 15.55, P, 0.34, 5)
    m.weights[first:] = [trunk_weight(v.z) for v in m.verts[first:]]
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        path = [(1.55, -1.66, 19.75), (1.55, -1.22, 20.40), (1.52, -0.45, 20.78), (1.52, 0.65, 20.78), (1.55, 1.40, 20.40), (1.50, 1.80, 19.6)]
        rows = []
        for p in path:
            p = Vector(p)
            n_ = (p - Vector((p.x, 0.0, 19.4))).normalized()
            rows.append([m.v(p + Vector((x, 0, 0)) + n_ * d) for x, d in ((-0.36, -0.1), (-0.34, 0.1), (0.34, 0.1), (0.36, -0.1))])
        m.grid(rows, D, flip=False)
    m.on("l").rigid("chest")
    # Collar.
    rows = [[m.v(skin(360 * i / 24, z, d)) for i in range(24)] for z, d in ((20.72, 0.02), (20.78, 0.10), (20.92, 0.10), (20.98, 0.02), (20.9, -0.1))]
    m.grid(rows, D, wrap=True)
    return m.deepen(1.24).object(arm)


def legs(arm):
    m = Armour("legs").on("l").rigid("hips")
    skin = torso(TRUNK)
    rows = loft(m, skin, [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], S, trunk_weight, 24)
    m.cap(rows[0], S, flip=True)
    m.rigid("hips")
    m.shell(skin, (-19, 19, 9), lambda s: 11.75 + 1.75 * abs(2 * s - 1) ** 1.5, 14.35, P, 0.40, 8, bulge=0.30)
    m.shell(skin, (-9, 9, 5), 14.15, 14.75, D, 0.52, 4)
    m.shell(skin, (150, 210, 9), lambda s: 12.35 + 1.1 * abs(2 * s - 1) ** 1.5, 13.95, P, 0.32, 6)
    ribs = lambda v, a: 1 + 0.02 * sin(v * 130)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", LEG, S, "hips", 30, 14, ribs, (0, 0.93))
        hip, knee, ankle, toe = (Vector(LIMBS["thigh"][1]), Vector(LIMBS["shin"][1]), Vector(LIMBS["foot"][1]), Vector(LIMBS["foot"][2]))
        th = around(hip, knee, lambda u, v: curve(LEG, v / 2)[0])
        sh = around(knee, ankle, lambda u, v: curve(LEG, 0.5 + v / 2)[0])
        # Hip guard hanging from the waist, with the folded cross plate.
        m.rigid("thigh")
        on_thigh = dict(scale=(0.0245, 5.7), step=0.6)
        m.cut(th, [(-34, 0.12), (4, 0.03), (62, 0.02), (112, 0.10), (112, 0.50), (78, 0.57), (52, 0.48), (22, 0.48), (-6, 0.58), (-34, 0.46)], P, 0.32, edge=0.10, **on_thigh)
        # The bright folded cross, its lower legs longer than the upper.
        # Each arm is two flat faces that meet in a fold along its middle.
        cross = [(2, 0.11), (18, 0.05), (36, 0.155), (54, 0.05), (70, 0.11), (52, 0.23), (76, 0.37), (58, 0.44), (36, 0.315), (14, 0.44), (-4, 0.37), (20, 0.23)]
        rim, foot = ([m.v(th(u, v, d)) for u, v in cross] for d in (0.52, 0.25))
        mid = m.v(th(36, 0.23, 0.70))
        for k in range(0, 12, 3):
            (u0, v0), (u1, v1) = cross[k], cross[k + 1]
            tip = m.v(th((u0 + u1) / 2, (v0 + v1) / 2, 0.62))
            m.f([mid, tip, rim[k], rim[k - 1]], P, False)
            m.f([mid, rim[k + 2], rim[k + 1], tip], P, False)
            m.f([rim[k], tip, rim[k + 1]], P, False)
        for k in range(12):
            m.f([rim[k - 1], rim[k], foot[k], foot[k - 1]], P, False)
        m.cut(th, [(-44, 0.68), (0, 0.62), (60, 0.62), (100, 0.68), (96, 0.82), (-40, 0.82)], P, 0.24, edge=0.08, **on_thigh)
        # Thigh strap and rear plates; the sprites show red between them.
        m.shell(th, (0, 360, 17), 0.56, 0.62, D, 0.08, 4)
        m.shell(th, (112, 246, 11), 0.10, 0.52, P, 0.26, 6)
        m.shell(th, (108, 252, 11), 0.66, 0.92, P, 0.24, 5)
        # Diamond knee plate with its boss. It shares the bend between thigh and
        # shin like the suit under it, so it stays on the knee when he kneels.
        m.rigid("shin")
        first = len(m.verts)
        kn = around(knee + Vector((0, 0, 1.75)), knee + Vector((0.03, 0.1, -1.9)), lambda u, v: 1.02 + 0.14 * sin(pi * v))
        m.shell(kn, (-58, 62, 11), lambda s: 0.44 - 0.42 * (1 - abs(2 * s - 1)) ** 0.8, lambda s: 0.52 + 0.46 * (1 - abs(2 * s - 1)) ** 0.8, P, 0.46, 9, bulge=0.18)
        # Side plates of the knee, notched like the plate shows.
        for a, b in ((58, 116), (-54, -112)):
            m.cut(kn, [(a, 0.32), (b, 0.28), (b, 0.52), (lerp(a, b, 0.6), 0.60), (b, 0.68), (b, 0.88), (a, 0.92)], P, 0.16, scale=(0.02, 3.65), step=0.5, edge=0.08, under=-0.06, closed=True)
        m.disc(kn(4, 0.42, 0.58), (0.07, -1, 0.05), 0.52, T, high=0.18, cross=D)
        m.cut(kn, [(-20, 0.80), (-8, 0.85), (3, 0.79), (14, 0.85), (26, 0.80), (14, 0.98), (-8, 0.98)], D, 0.60, scale=(0.02, 3.65), step=0.9, edge=0.03, under=0.1)
        for i in range(first, len(m.verts)):
            m.weights[i] = mix(f"thigh_{s}", f"shin_{s}", 0.5 + (knee.z - m.verts[i].z) / 2.8)
        # Shin guard: peaked at the top, flared over the ankle, split ridge.
        m.shell(sh, (-104, 108, 15), lambda s: 0.54 - 0.20 * (1 - abs(2 * s - 1)) ** 1.8, lambda s: 0.975 - 0.03 * sin(pi * s), P, 0.36, 9, bulge=0.12)
        on_shin = dict(scale=(0.018, 5.75), step=0.8)
        m.cut(sh, [(2, 0.50), (30, 0.66), (34, 0.74), (26, 0.80), (30, 0.90), (-26, 0.90), (-22, 0.80), (-30, 0.74), (-26, 0.66)], D, 0.54, edge=0.04, **on_shin)
        m.cut(sh, [(2, 0.46), (13, 0.74), (22, 0.95), (-18, 0.95), (-9, 0.74)], P, 0.80, edge=0.09, **on_shin)
        m.shell(sh, (104, 256, 11), lambda s: 0.26 + 0.08 * abs(2 * s - 1), 0.93, P, 0.32, 7, bulge=0.20)
        # Shoe: red ankle, bright toe cap and heel on a dark sole.
        m.bone = f"foot_{s}"
        m.tube([ankle + Vector((0, 0.05, 0.75)), ankle + Vector((0, 0, 0.1)), ankle + Vector((0, -0.05, -0.75))], lambda t: 0.62 + 0.16 * t, S, sides=14,
               weight=lambda t: mix(f"shin_{s}", f"foot_{s}", t * 1.8))
        rows, sole = [], []
        for y, w, h in [(1.32, 0.42, 0.95), (1.05, 0.72, 1.22), (0.35, 0.80, 1.35), (-0.35, 0.80, 1.28), (-1.05, 0.90, 1.05), (-1.75, 0.94, 0.95), (-2.35, 0.82, 0.78), (-2.75, 0.52, 0.52), (-2.88, 0.10, 0.36)]:
            x = 1.76 + 0.05 * -y
            rows.append([m.v((x + w * cos(a), y, 0.22 + h * sin(a) ** 0.72)) for a in [pi * i / 10 for i in range(11)]])
            sole.append([m.v((x + w * 1.04 * k, y * 1.015, z)) for k, z in ((-1, 0.26), (-1, 0.0), (1, 0.0), (1, 0.26))])
        m.grid(rows[:4], S)
        m.grid(rows[3:], P)
        m.grid(sole, D, wrap=True, smooth=False)
        m.f(rows[0][::-1], S)
        m.f(rows[-1], P)
        m.f(sole[0][::-1], D, False)
        m.f(sole[-1], D, False)
        m.shell(lambda u, v, d=0: Vector((1.76 + (0.80 + d) * sin(math.radians(u)), 0.45 + (0.92 + d) * -cos(math.radians(u)), v)), (100, 260, 9), 0.25, 1.35, P, 0.12, 5)
    return m.deepen(1.24).object(arm)


def sleeve(side):
    def make(arm):
        m = Armour("left_arm" if side == "l" else "right_arm").on(side)
        limb(m, "upperarm", "forearm", ARM, S, f"clavicle_{side}", 24, 12, None, (0, 1))
        sho, elb, wri = (Vector(LIMBS["upperarm"][1]), Vector(LIMBS["forearm"][1]), Vector(LIMBS["hand"][1]))
        m.rigid("clavicle")
        # Suit across the armpit, so the seam with the body stays covered.
        m.ball(sho + Vector((-0.55, 0, -0.25)), (1.15, 1.10, 1.15), S, sides=12, rings=8)
        up = around(sho, elb, lambda u, v: curve(ARM, v / 2)[0])
        fo = around(elb, wri, lambda u, v: curve(ARM, 0.5 + v / 2)[0])
        # Tall curved fin standing between collar and shoulder.
        m.rigid("clavicle")
        rows = []
        for k in range(11):
            t = k / 10
            x = 2.55 + 2.00 * t**1.2
            z = 18.6 + 4.7 * t - 0.2 * t * t
            depth = lerp(1.05, 0.95, t) * (1 - 0.35 * max(0, t - 0.8) / 0.2)
            nx, nz = 0.13, -0.05
            cy = 0.0 - 0.25 * t
            rows.append([m.v(p) for p in ((x - nx, cy - depth, z - nz), (x - nx, cy + depth, z - nz), (x + nx, cy + depth, z + nz), (x + nx, cy - depth, z + nz))])
        m.grid(rows, P, wrap=True, smooth=False, flip=True)
        m.f(rows[0], P, False)
        m.f(rows[-1][::-1], P, False)
        # Shoulder cap in two leaves, then the cuff above the elbow.
        m.rigid("upperarm")
        dome = lambda u, v, d=0.0: sho + Vector((0.05, 0, 0.05)) + Matrix.Rotation(0.12, 3, "Y") @ Vector(((1.22 + d) * cos(math.radians(v)) * sin(math.radians(u)), -(1.25 + d) * cos(math.radians(v)) * cos(math.radians(u)), (1.18 + d) * sin(math.radians(v))))
        m.shell(dome, (-8, 188, 15), lambda s: -28 - 10 * sin(pi * s), 62, P, 0.32, 8)
        m.shell(up, (8, 172, 13), lambda s: 0.34 + 0.05 * sin(pi * s), 0.56, P, 0.34, 6)
        m.shell(up, (0, 360, 17), 0.60, 0.80, P, 0.30, 5)
        m.disc(up(92, 0.44, 0.36), (1, 0, 0.12), 0.46, T, high=0.18, cross=D)
        m.shell(up, (0, 360, 17), 0.815, 0.85, D, 0.10, 4)
        m.rigid("forearm")
        if side == "r":
            # Heavy rounded gauntlet with a cylinder along its back.
            m.shell(fo, (-60, 200, 17), lambda s: 0.12 - 0.12 * sin(pi * s), lambda s: 0.60 + 0.06 * cos(6 * pi * s), P, 0.42, 9, bulge=0.16)
            m.shell(fo, (150, 320, 11), 0.26, 0.56, D, 0.18, 5)
            m.shell(fo, (-40, 180, 13), lambda s: 0.66 + 0.05 * cos(4 * pi * s), 0.96, P, 0.34, 6)
            a, b = fo(48, 0.10, 0.66), fo(48, 0.72, 0.66)
            m.tube([a, a.lerp(b, 0.04), a.lerp(b, 0.96), b], 0.24, T, sides=12)
            m.tube([a.lerp(b, 0.30), a.lerp(b, 0.40)], 0.28, D, sides=12)
        else:
            # Slim open guard: two cuffs joined by a pointed outer blade.
            m.shell(fo, (-20, 200, 15), lambda s: 0.16 - 0.12 * sin(pi * s), lambda s: 0.34, P, 0.30, 6)
            m.shell(fo, (-30, 210, 15), 0.70, lambda s: 0.96 - 0.05 * abs(2 * s - 1), P, 0.30, 6)
            m.shell(fo, (52, 126, 9), lambda s: 0.02 + 0.22 * abs(2 * s - 1), lambda s: 0.98 - 0.30 * abs(2 * s - 1), P, 0.52, 9, bulge=0.12)
            m.shell(fo, (78, 100, 5), 0.24, 0.32, D, 0.72, 4)
        glove(m, S, D)
        return m.deepen(1.18).object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    parts = [f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))]
    bake(parts, 1024, occlusion=1.6)
    sockets(arm)


USES = ["humanoid_parts.py", "suit_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "covers": [f"AEQUIPMENTTYPE_MEGAPOL_{x}" for x in ("BODY_ARMOR", "HELMET", "LEFT_ARM_ARMOR", "RIGHT_ARM_ARMOR", "LEG_ARMOR")], "rig": "humanoid"})}
