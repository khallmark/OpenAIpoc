"""X-COM agent in Megapol armour. ARMOUR1 gives the front and the details, the
eight-way unit sprites give the back, the proportions and the poses."""

from humanoid_parts import *

R = "megapol"
P, T, D, S, V = (f"{R}.{k}" for k in ("plate", "trim", "dark", "suit", "visor"))


def paints():
    def steel(n, c, r):
        # Diagonal hand-brushed strokes over a soft, cloudy polish.
        x = n.new("Mapping", {"Vector": n.pos, "Rotation": (0.5, 0.6, 0.3), "Scale": (1.0, 7.0, 7.0)}).outputs[0]
        s = n.noise(1.7, 5, x, 0.72)
        cloud = n.noise(0.55, 4)
        c = n.mix(n.ramp(s, 0.32, 0.70), c, rgb(0xE2DED6))
        c = n.mix(n.math("MULTIPLY", n.ramp(cloud, 0.42, 0.72), 0.45), c, rgb(0x7B736A))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.34)), (s, 0.012)

    material(P, 0xB4AEA5, 0.36, 0.88, custom=steel, grime=(0x15110E, 0.85), wear=(0xF2EEE6, 0.7), bevel=0.05, grime_size=0.7)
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
        return c, r, (h, 0.07)

    material(S, 0x8A0D08, 0.34, 0.0, custom=fibre, grime=(0x0C0202, 0.7), bevel=0, grime_size=0.9)
    material(V, 0x4A0508, 0.07, 0.1, vary=(0x1A0204, 1.5, 0.8), bevel=0)


def helmet(arm):
    m = Suit("helmet").on("l").rigid("head")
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
            tall = 1.25 * (t / 0.62) ** 0.8 if t < 0.62 else 1.25 * (1 - ((t - 0.62) / 0.38) ** 1.3)
            out = Vector((0.62, 0.30, 0.80)).normalized()
            n_ = Vector((0.86, 0.12, -0.50)).normalized() * lerp(0.06, 0.15, sin(pi * t))
            top = base + out * max(0.08, tall)
            blade.append([m.v(q) for q in (base - n_, top - n_ * 0.35, top + n_ * 0.35, base + n_)])
        m.grid(blade, P, wrap=True, smooth=False)
        m.f(blade[0][::-1], P, False)
        m.f(blade[-1], P, False)
        # Eye socket: a bright raised frame round a slanted dark red lens.
        outline = [(0.16, 24.25), (0.52, 24.62), (0.98, 24.60), (1.14, 24.15), (1.02, 23.55), (0.66, 23.10), (0.32, 23.28), (0.18, 23.75)]
        front = lambda x, z, d: Vector((x, -2.12 - d + 0.55 * max(0, x - 0.2) ** 1.7 + 0.05 * (z - 24) ** 2, z))
        mid = Vector((sum(p[0] for p in outline) / 8, 0, sum(p[1] for p in outline) / 8))
        ring = []
        for k, d in ((1.24, 0.02), (1.20, 0.22), (1.02, 0.26), (0.92, 0.10)):
            ring.append([m.v(front(mid.x + (x - mid.x) * k, mid.z + (z - mid.z) * k, d)) for x, z in outline])
        m.grid(ring, T, wrap=True, flip=True)
        lens = [[m.v(front(mid.x + (x - mid.x) * k, mid.z + (z - mid.z) * k, d)) for x, z in outline] for k, d in ((0.94, 0.09), (0.55, 0.17), (0.02, 0.20))]
        m.grid(lens, V, wrap=True, flip=True)
        # Filter pods either side of the snout.
        m.lathe([(-2.62, 0.0), (-2.62, 0.17), (-2.55, 0.24), (-1.7, 0.30)], D, at=(0.42, 0, 22.62), sides=12, caps=False)
        m.lathe([(-2.68, 0.0), (-2.68, 0.09), (-2.60, 0.12)], T, at=(0.42, 0, 22.62), sides=10, caps=False)
        m.prism([(-1.55, 23.35), (-1.98, 23.25), (-2.10, 22.35), (-1.55, 22.0), (-0.65, 22.15), (-0.55, 23.2)], 0.82, 1.22, P, bevel=0.10)
    m.on("l").rigid("head")
    # Face mask: backing, central ridge and snout with a grille.
    m.box((-1.22, -2.02, 22.35), (1.22, -0.6, 24.75), D, 0.30)
    m.prism([(-1.90, 25.0), (-2.38, 24.7), (-2.36, 23.9), (-2.42, 23.3), (-2.62, 22.75), (-2.52, 22.2), (-1.7, 21.95), (-1.5, 24.9)], -0.17, 0.17, T, bevel=0.07)
    rows = []
    for z, w, y in [(23.35, 0.30, -2.18), (23.05, 0.44, -2.36), (22.6, 0.52, -2.46), (22.2, 0.46, -2.40), (21.95, 0.34, -2.18)]:
        rows.append([m.v((x * w, y + 0.55 * abs(x) ** 2.2, z)) for x in (-1.5, -1, -0.5, 0, 0.5, 1, 1.5)])
    m.grid(rows, P, flip=True)
    for z in (22.42, 22.62, 22.82):
        m.box((-0.26, -2.68, z - 0.045), (0.26, -2.3, z + 0.045), D, 0.02)
    # Brow visor lip.
    m.shell(skull, (-52, 52, 14), lambda s: 13 - 9 * abs(2 * s - 1), 27, P, 0.34, 5)
    # Neck seal: runs down inside the collar.
    loft(m, torso([(21.0, 1.15, 1.10, 0.1), (22.0, 1.10, 1.12, 0.05), (23.6, 1.30, 1.40, 0.1)]), [21.2, 21.6, 22.0, 22.5, 23.4], S, trunk_weight, 18)
    return m.deepen(1.12).object(arm)


def body(arm):
    m = Suit("body").on("l").rigid("chest")
    skin = torso(TRUNK)
    zs = [13.3, 13.8, 14.4, 15.0, 15.6, 16.2, 16.8, 17.5, 18.2, 18.9, 19.5, 20.0, 20.4, 20.8, 21.2, 21.6, 22.1]
    loft(m, skin, zs, S, trunk_weight, 28)

    soft = lambda m_, a, b: m_
    # Dark harness lines show between the plates.
    m.rigid("chest")
    m.shell(skin, (-58, 58, 15), lambda s: 15.8 + 1.6 * abs(2 * s - 1) ** 1.5, lambda s: 20.35 - 1.15 * (1 - abs(2 * s - 1)) ** 2, D, 0.12, 8)
    m.shell(skin, (118, 242, 15), 15.9, 20.5, D, 0.12, 8)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        # Breast plate: square at the top, cut away towards the waist.
        m.shell(skin, (12, 66, 11), lambda s: 17.25 + 0.55 * s, lambda s: 19.0 + 1.45 * sin(pi * min(1, 0.04 + s * 0.98)) ** 0.6, P, 0.36, 8, bulge=0.16)
        # Recessed clip and the slanting vent under it.
        m.shell(skin, (30, 43, 5), 19.45, 19.85, D, 0.62, 4)
        for k, (mat, d, w) in enumerate(((D, 0.52, 0.22), (T, 0.66, 0.11))):
            pts = [skin(16 + 24 * t, 18.0 + 0.95 * t, d) for t in (0, 0.33, 0.66, 1)]
            m.tube(pts, w, mat, sides=7)
        # Flank plate and the buckled waist clip.
        m.rigid("spine")
        m.shell(skin, (18, 50, 7), lambda s: 15.35 + 0.55 * s, lambda s: 17.15 + 0.35 * s, P, 0.28, 6)
        m.rigid("hips")
        m.shell(skin, (20, 86, 9), lambda s: 13.75 + 0.55 * s, lambda s: 15.15 + 0.2 * s, P, 0.30, 6)
        m.box((1.02, -1.95, 14.75), (1.42, -1.5, 15.35), D, 0.06)
        for z in (14.86, 15.04, 15.22):
            m.box((1.06, -2.02, z - 0.05), (1.38, -1.9, z + 0.05), T, 0.015)
        # Straps over the shoulder.
        m.rigid("chest")
        path = [(1.55, -1.72, 19.75), (1.62, -1.42, 20.55), (1.66, -0.5, 21.0), (1.66, 0.5, 21.0), (1.62, 1.42, 20.6), (1.50, 1.86, 19.6)]
        rows = []
        for p in path:
            p = Vector(p)
            n_ = (p - Vector((p.x, 0.0, 19.4))).normalized()
            rows.append([m.v(p + Vector((x, 0, 0)) + n_ * d) for x, d in ((-0.36, -0.1), (-0.34, 0.1), (0.34, 0.1), (0.36, -0.1))])
        m.grid(rows, D, flip=False)
        m.box((1.28, -1.78, 19.95), (2.0, -1.42, 20.25), T, 0.05)
        # Back: a broad blade plate, a rib plate and a loin plate.
        m.shell(skin, (124, 176, 8), lambda s: 17.6 - 0.35 * s, lambda s: 19.75 + 0.55 * sin(pi * s), P, 0.42, 7, bulge=0.30)
        m.rigid("spine")
        m.shell(skin, (128, 174, 7), 15.75, 17.25, P, 0.26, 5)
        m.rigid("hips")
        m.shell(skin, (110, 175, 8), 13.75, 15.35, P, 0.28, 5)
    m.on("l").rigid("chest")
    # Central strip: V badge, five-button disc, notched tongue to the waist.
    m.shell(skin, (-13.5, 13.5, 7), 17.0, 19.55, P, 0.52, 6)
    m.rigid("spine")
    m.shell(skin, (-14.5, 14.5, 9), lambda s: 14.35 + 0.75 * max(0, 1 - abs(2 * s - 1) * 3.2), 16.95, P, 0.42, 6)
    m.rigid("chest")
    f = skin(0, 18.7, 0).y
    m.prism([(-0.55, 19.25), (-0.32, 19.25), (0.0, 18.62), (0.32, 19.25), (0.55, 19.25), (0.12, 18.25), (-0.12, 18.25)], f - 0.72, f - 0.35, T, axis="y", bevel=0.05)
    m.disc((0, skin(0, 17.45, 0).y - 0.50, 17.45), (0, -1, 0.04), 0.60, T, high=0.20, cross=D)
    m.shell(skin, (172, 188, 5), 15.8, 20.3, T, 0.46, 9)
    # Collar.
    rows = [[m.v(skin(360 * i / 24, z, d)) for i in range(24)] for z, d in ((20.72, 0.02), (20.78, 0.10), (20.92, 0.10), (20.98, 0.02), (20.9, -0.1))]
    m.grid(rows, D, wrap=True)
    return m.deepen(1.24).object(arm)


def legs(arm):
    m = Suit("legs").on("l").rigid("hips")
    skin = torso(TRUNK)
    rows = loft(m, skin, [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], S, trunk_weight, 24)
    m.cap(rows[0], S, flip=True)
    m.rigid("hips")
    m.shell(skin, (-22, 22, 9), lambda s: 11.95 + 1.25 * abs(2 * s - 1) ** 1.4, 14.35, P, 0.42, 7, bulge=0.22)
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
        m.shell(th, (-26, 112, 13), lambda s: 0.10 - 0.06 * sin(pi * s), lambda s: 0.46 + 0.07 * sin(pi * s), P, 0.34, 7, bulge=0.12)
        m.shell(th, (22, 66, 7), lambda s: 0.06 + 0.12 * abs(2 * s - 1), lambda s: 0.30 - 0.07 * abs(2 * s - 1), P, 0.62, 6)
        m.shell(th, (14, 88, 9), 0.33, 0.38, D, 0.50, 4)
        m.shell(th, (-50, 88, 12), lambda s: 0.64 + 0.03 * sin(pi * s), 0.80, P, 0.20, 5)
        # Thigh strap and rear plates; the sprites show red between them.
        m.shell(th, (0, 360, 17), 0.56, 0.62, D, 0.08, 4)
        m.shell(th, (112, 246, 11), 0.10, 0.52, P, 0.26, 6)
        m.shell(th, (108, 252, 11), 0.66, 0.92, P, 0.24, 5)
        # Diamond knee plate with its boss, carried by the shin.
        m.rigid("shin")
        kn = around(knee + Vector((0, 0, 1.75)), knee + Vector((0.03, 0.1, -1.9)), lambda u, v: 1.02 + 0.14 * sin(pi * v))
        m.shell(kn, (-58, 62, 11), lambda s: 0.44 - 0.42 * (1 - abs(2 * s - 1)) ** 0.8, lambda s: 0.52 + 0.46 * (1 - abs(2 * s - 1)) ** 0.8, P, 0.34, 9, bulge=0.16)
        m.disc(kn(4, 0.42, 0.44), (0.07, -1, 0.05), 0.52, T, high=0.18, cross=D)
        m.shell(kn, (-14, 18, 5), 0.80, 0.92, D, 0.50, 4)
        # Shin guard: peaked at the top, flared over the ankle, split ridge.
        m.shell(sh, (-88, 92, 13), lambda s: 0.52 - 0.17 * (1 - abs(2 * s - 1)) ** 1.6, lambda s: 0.955 - 0.03 * sin(pi * s), P, 0.32, 9, bulge=0.10)
        m.shell(sh, (-20, 22, 7), lambda s: 0.66 - 0.16 * (1 - abs(2 * s - 1)), lambda s: 0.93, P, 0.62, 7)
        for u in (-34, 36):
            m.shell(sh, (u - 7, u + 7, 5), lambda s: 0.66, lambda s: 0.84, D, 0.46, 5)
        m.shell(sh, (102, 258, 11), lambda s: 0.30 + 0.06 * abs(2 * s - 1), 0.90, P, 0.30, 7, bulge=0.12)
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
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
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
            x = 2.25 + 2.05 * t**1.3
            z = 18.0 + 5.0 * t - 0.2 * t * t
            depth = lerp(0.95, 0.72, t) * (1 - 0.35 * max(0, t - 0.8) / 0.2)
            nx, nz = 0.13, -0.05
            cy = 0.0 - 0.25 * t
            rows.append([m.v(p) for p in ((x - nx, cy - depth, z - nz), (x - nx, cy + depth, z - nz), (x + nx, cy + depth, z + nz), (x + nx, cy - depth, z + nz))])
        m.grid(rows, P, wrap=True, smooth=False, flip=True)
        m.f(rows[0], P, False)
        m.f(rows[-1][::-1], P, False)
        # Shoulder cap in two leaves, then the cuff above the elbow.
        m.rigid("upperarm")
        dome = lambda u, v, d=0.0: sho + Vector((0.05, 0, 0.05)) + Matrix.Rotation(0.12, 3, "Y") @ Vector(((1.22 + d) * cos(math.radians(v)) * sin(math.radians(u)), -(1.25 + d) * cos(math.radians(v)) * cos(math.radians(u)), (1.18 + d) * sin(math.radians(v))))
        m.shell(dome, (-8, 188, 15), lambda s: -28 - 10 * sin(pi * s), 62, P, 0.18, 8)
        m.shell(up, (8, 172, 13), lambda s: 0.34 + 0.05 * sin(pi * s), 0.56, P, 0.24, 6)
        m.shell(up, (0, 360, 17), 0.60, 0.80, P, 0.20, 5)
        m.disc(up(92, 0.42, 0.26), (1, 0, 0.12), 0.46, T, high=0.18, cross=D)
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
    animate(arm)


USES = ["humanoid_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "covers": [f"AEQUIPMENTTYPE_MEGAPOL_{x}" for x in ("BODY_ARMOR", "HELMET", "LEFT_ARM_ARMOR", "RIGHT_ARM_ARMOR", "LEG_ARMOR")], "rig": "humanoid"})}
