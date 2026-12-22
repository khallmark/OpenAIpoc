"""X-COM agent in Disruptor armour, the Shield parts. ARMOUR3 gives the front
and the details, the Equip Unit icons show which part carries what, the
eight-way unit sprites (packs xcom4a to xcom4e) give the back, the proportions
and the poses."""

from suit_parts import *

R = "xcom-disruptor"
# Blue lacquer, chrome, face hollow, ribbed red undersuit, brow gem.
P, T, D, S, V = (f"{R}.{k}" for k in ("paint", "trim", "dark", "suit", "visor"))
VEST = [(13.0, 2.25, 1.55, 0.15), (14.0, 2.28, 1.62, 0.13), (15.2, 2.06, 1.48, 0.08), (16.2, 2.06, 1.46, 0.05), (17.4, 2.3, 1.6, 0.0), (18.7, 2.7, 1.82, 0.05), (19.8, 2.75, 1.72, 0.1), (20.6, 2.35, 1.5, 0.15), (21.2, 1.7, 1.28, 0.15), (21.8, 1.25, 1.15, 0.1)]
# The arm is bare at the shoulder, so it ends in a rounded muscle.
BARE = [(-0.13, 0.15), (-0.12, 0.45), (-0.09, 0.78), (-0.03, 0.99), (0.05, 1.04), (0.16, 0.97), (0.34, 0.80), (0.50, 0.70), (0.60, 0.76), (0.72, 0.72), (0.90, 0.52), (1.0, 0.48)]


def paints():
    def lacquer(n, c, r):
        # Cobalt glaze, mottled like hammered enamel, sinking to near black.
        spot = n.noise(3.4, 5, None, 0.72)
        pool = n.ramp(n.noise(0.62, 3), 0.36, 0.58)
        c = n.mix(n.math("MULTIPLY", n.ramp(spot, 0.50, 0.74), 0.8), c, rgb(0x1C4CFF))
        c = n.mix(n.math("MULTIPLY", n.ramp(spot, 0.40, 0.24), 0.6), c, rgb(0x050A48))
        # Streaks of light along the plates, near black where they turn away.
        streak = n.noise(1.0, 3, n.scaled((1.5, 1.5, 0.45)), 0.5, 0.5)
        c = n.mix(n.math("MULTIPLY", pool, 0.88), c, rgb(0x01031A))
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.52, 0.64), 0.90), c, rgb(0x1250FF))
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.66, 0.78), 0.45), c, rgb(0x5C94FF))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.cavity(2.8), 0.12, 0.58), 0.92), c, rgb(0x01020E))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", spot, 0.5), 0.22)), (spot, 0.012)

    material(P, 0x0A1EC4, 0.17, 0.25, custom=lacquer, grime=(0x01020C, 1.0), wear=(0x7FA6FF, 0.7), bevel=0.07, grime_size=1.3)
    material(T, 0xD4D8DE, 0.16, 1.0, vary=(0x8A8E9C, 1.6, 0.5), grime=(0x0A0C18, 0.8), wear=(0xFFFFFF, 0.5), bevel=0.03, grime_size=0.4)
    material(D, 0x07070B, 0.34, 0.1, vary=(0x15161E, 2.0, 0.6), bevel=0.03)

    def sinew(n, c, r):
        # Wet, tightly wound cords under the plates.
        x = n.new("SeparateXYZ", {0: n.pos}).outputs
        way = n.math("ADD", n.math("MULTIPLY", x[2], 24.0), n.math("MULTIPLY", x[1], 5.0))
        band = n.math("SINE", n.math("ADD", way, n.math("MULTIPLY", n.noise(0.8, 3), 9.0)))
        h = n.math("ADD", n.math("MULTIPLY", band, 0.30), n.math("MULTIPLY", n.noise(2.4, 4), 0.95))
        c = n.mix(n.ramp(h, 0.22, 0.58), rgb(0x160103), c)
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.62, 0.86), 0.45), c, rgb(0xB23038))
        return c, r, (h, 0.08)

    material(S, 0x6E080E, 0.32, 0.0, custom=sinew, grime=(0x0A0103, 0.85), wear=(0xB84A44, 0.35), bevel=0.03, grime_size=0.6)
    material(V, 0x2FC4D8, 0.06, 0.1, vary=(0xB8F6FF, 2.0, 0.5), bevel=0)


def rib(count, depth=0.035):
    return lambda v, a: 1 + depth * sin(v * count * TAU)


def helmet(arm):
    m = Armour("helmet").on("l").rigid("head")
    c = Vector((0, 0.10, 23.75))

    def skull(u, v, d=0.0):
        """u degrees from the front, v degrees above the equator."""
        a, b = math.radians(u), math.radians(v)
        drop = max(0.0, -sin(b))
        rx, ry, rz = 1.66 - 0.10 * drop + d, 2.02 - 0.05 * drop + d, 1.92 + 0.62 * drop + d
        # The skull is longest behind the crown.
        y = -cos(b) * cos(a)
        return c + Vector((rx * cos(b) * sin(a), ry * y + 0.18 * max(0, sin(b)) * max(0, y), rz * sin(b)))

    # Hollow face, then the lacquered shell round it.
    rows = [[m.v(skull(360 * i / 22, v, -0.24)) for i in range(22)] for v in (-72, -55, -35, -15, 5, 25, 42)]
    m.grid(rows, D, wrap=True)
    # Half width of the opening: a point juts in at the cheek, a peak at the brow.
    gap = [(-66, 14), (-50, 30), (-34, 44), (-20, 50), (-12, 47), (-7, 30), (-2, 38), (8, 48), (18, 42), (27, 24), (33, 5), (36, 0.4), (60, 0.4), (89, 0.4)]
    vs = [-66, -58, -50, -42, -34, -26, -20, -14, -10, -7, -4, 0, 6, 12, 18, 23, 28, 33, 38, 50, 62, 75, 87]
    lifts = [0.02, 0.12, 0.13, 0.13]
    k = 20

    def line(v, d0, under=False):
        e = curve(gap, v)[0]
        out = []
        for i in range(k + 1):
            s = i / k
            s = 0.5 - 0.5 * (abs(2 * s - 1) ** 0.85) * (1 if s < 0.5 else -1)
            u = e + (360 - 2 * e) * s
            edge = min(i, k - i)
            rise = 44 * smoothstep(75, 165, abs((u + 180) % 360 - 180)) * smoothstep(36, -66, v)
            out.append(m.v(skull(u, v + rise, -0.10 if under else lifts[min(edge, 3)] if e > 1 else 0.13)))
        return out
    outer = [line(v, 0) for v in vs]
    m.grid(outer, P)
    # The rim turns inwards along the opening and round the neck.
    lip = lambda row, v, i: [row[i], m.v(skull(curve(gap, v)[0] * (1 if i == 0 else -1) * 0.96, v, -0.30))]
    for i, flip in ((0, True), (-1, False)):
        m.grid([lip(r, v, i) for r, v in zip(outer, vs) if curve(gap, v)[0] > 1], P, flip=flip)
    m.grid([line(-66, 0, True), outer[0]], P)
    # Silver crest from the brow gem to the hook behind the crown.
    path = [skull(0, 30, 0.10), skull(0, 42, 0.16), skull(0, 58, 0.18), skull(0, 76, 0.18), skull(180, 84, 0.20), skull(180, 66, 0.30)]
    path.append(path[-1] + Vector((0, 0.75, 0.10)))
    m.tube(path, lambda t: 0.13 * (1 - 0.8 * t**4), T, sides=8)
    a = skull(180, 80, 0.02)
    m.prism([(a.y - 0.5, a.z + 0.02), (a.y + 0.6, a.z + 0.12), (a.y + 1.45, a.z + 0.18), (a.y + 1.0, a.z - 0.30), (a.y + 0.75, a.z - 0.75), (a.y + 0.2, a.z - 0.5)], -0.16, 0.16, P, bevel=0.07)
    m.ball(skull(0, 27, 0.02), (0.24, 0.16, 0.34), V, sides=10, rings=7)
    # Chrome cheeks and jaw bars in the hollow.
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.cut(skull, [(5, -10), (22, -2), (40, -6), (52, -16), (48, -30), (28, -26), (12, -28)], T, -0.12, (0.030, 0.036), 0.35, dome=0.14, under=-0.35)
        m.cut(skull, [(10, -33), (28, -31), (46, -35), (38, -48), (20, -50), (10, -44)], T, -0.12, (0.030, 0.036), 0.35, dome=0.14, under=-0.35)
        m.tube([skull(33, -34, 0.0), skull(20, -44, 0.05), skull(7, -52, 0.05)], 0.12, T, sides=7)
        m.tube([skull(24, -48, 0.0), skull(14, -56, 0.05), skull(5, -62, 0.05)], 0.10, T, sides=7)
    m.on("l").rigid("head")
    # Ribbed neck that climbs the back of the skull.
    neck = torso([(21.0, 1.18, 1.12, 0.10), (21.8, 1.18, 1.20, 0.16), (22.6, 1.10, 1.50, 0.50), (23.4, 1.08, 1.60, 0.68), (23.9, 0.95, 1.5, 0.60)])
    zs = [21.0 + 2.9 * i / 18 for i in range(19)]
    loft(m, lambda u, z: neck(u, z, 0.05 * sin((z - 0.35 * cos(math.radians(u))) * 13)), zs, S, trunk_weight, 20)
    return m.object(arm)


def body(arm):
    m = Armour("body").on("l").rigid("chest")
    skin = torso(TRUNK)
    zs = [13.3 + 8.8 * i / 26 for i in range(27)]
    loft(m, lambda u, z: skin(u, z, 0.035 * sin(z * 9)), zs, S, trunk_weight, 24)
    vest, front, rear = torso(VEST), facing(VEST), facing(VEST, True)
    m.rigid("chest")
    # Sides in deep shadow between the front and back plates.
    m.band(vest, lambda u: 14.2, lambda u: 19.0, P, 0.02, -0.15, (0, 360, 28), 0.08)
    # Front plate: V neck, a point towards each armpit, a pinched waist and two
    # tails over the hips.
    half = [(0.55, 19.75), (1.20, 21.1), (1.95, 21.15), (2.20, 20.55), (1.95, 19.85), (2.10, 19.35), (2.66, 19.0), (2.25, 18.35), (2.15, 17.3), (1.52, 16.35), (1.42, 15.3), (1.75, 14.3), (1.35, 13.35), (0.62, 14.15)]
    m.cut(front, [(0, 18.75), *half, (0, 14.45), *((-x, z) for x, z in half[::-1])], P, 0.30, step=0.7, dome=0.12)
    m.box((-0.05, front(0, 17.6, 0.40).y - 0.03, 17.0), (0.05, front(0, 17.6, 0.2).y, 18.1), D, 0.02)
    # Back plate, with the loin strip the sprites show below the waist.
    m.cut(rear, [(0, 20.7), (1.1, 21.2), (2.0, 21.1), (2.25, 20.3), (2.05, 19.6), (2.62, 18.8), (2.2, 17.8), (1.35, 16.9), (0.55, 16.3), (0.50, 14.6), (0, 14.1),
                 (-0.50, 14.6), (-0.55, 16.3), (-1.35, 16.9), (-2.2, 17.8), (-2.62, 18.8), (-2.05, 19.6), (-2.25, 20.3), (-2.0, 21.1), (-1.1, 21.2)], P, 0.32, step=0.7, dome=0.14)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        # Raised folds: collar to sternum, armpit star, belly to tail.
        m.cut(front, [(0.10, 18.6), (0.62, 19.7), (1.30, 21.0), (1.72, 21.0), (1.10, 19.5), (0.48, 17.9)], P, 0.56, step=0.65, dome=0.24)
        m.cut(front, [(1.15, 18.9), (1.55, 19.35), (2.55, 18.98), (1.90, 18.55), (1.75, 17.7), (1.35, 18.25)], P, 0.50, step=0.65, dome=0.20)
        m.cut(front, [(0.20, 16.9), (0.62, 16.6), (1.20, 14.9), (1.36, 13.6), (0.75, 14.4), (0.30, 15.4)], P, 0.52, step=0.65, dome=0.24)
        # Collar lobe, a saddle over the shoulder that stands off the neck.
        path = [(1.50, -1.66, 20.0), (1.88, -1.42, 20.95), (2.14, -0.70, 21.45), (2.20, 0.25, 21.55), (2.08, 1.02, 21.2), (1.75, 1.62, 20.2)]
        m.tube([curve([(i / 5, *p) for i, p in enumerate(path)], j / 11) for j in range(12)], lambda t: 0.30 + 0.38 * sin(pi * t) ** 0.8, P, sides=12,
               shape=lambda t, a: (abs(1.25 * cos(a)) ** 3 + abs(sin(a)) ** 3) ** (-1 / 3) * 1.15)
        # Silver bars beside the V, one on the plate and one on the neck.
        m.hose([front(0.66, 18.75, 0.82), front(1.02, 19.7, 0.92), front(1.46, 20.75, 0.78)], 0.12, T, 8)
        m.hose([front(0.22, 19.25, 0.12), front(0.62, 20.25, 0.24), front(1.02, 21.3, 0.26)], 0.10, T, 8)
        # Two silver pipes from the breast round the waist to the hip.
        for i, (x, z) in enumerate(((0.72, 17.15), (1.22, 17.35))):
            g = 0.26 * i
            m.hose([front(x, z, 0.36), front(x + 0.10, z - 0.55, 0.62), Vector((1.78 + g, -1.62 + g, 15.95)), Vector((2.32 + g, -1.05 + g, 15.05)), Vector((2.40 + g, -0.75 + g, 14.4)), Vector((2.12 + 0.5 * g, -0.75 + g, 13.75))], 0.105, T, 11, 6,
                   weight=lambda t: mix("chest", "hips", (t - 0.35) / 0.5))
        # Matching pipes behind, where the sprites show a bright waist.
        m.hose([rear(0.75, 17.2, 0.40), rear(1.2, 16.6, 0.45), Vector((2.05, 1.05, 15.6)), Vector((2.15, 0.85, 14.1))], 0.105, T, 10, 7, weight=lambda t: mix("chest", "hips", (t - 0.35) / 0.5))
    m.on("l").rigid("chest")
    return m.deepen(1.12).object(arm)


def legs(arm):
    m = Armour("legs").on("l").rigid("hips")
    skin = torso(TRUNK)
    rows = loft(m, skin, [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], S, trunk_weight, 24)
    m.cap(rows[0], S, flip=True)
    front, rear = facing(TRUNK), facing(TRUNK, True)
    # Lobed codpiece with a centre fold, and a plate behind.
    half = [(0.48, 14.35), (0.62, 13.75), (1.08, 13.70), (1.0, 13.15), (0.60, 12.95), (0.66, 12.6), (0.34, 11.75)]
    m.cut(front, [(0, 14.25), *half, (0, 11.6), *((-x, z) for x, z in half[::-1])], P, 0.34, step=0.6, dome=0.18)
    m.cut(rear, [(-0.55, 14.6), (0.55, 14.6), (0.95, 13.6), (0.45, 12.5), (0, 12.1), (-0.45, 12.5), (-0.95, 13.6)], P, 0.24, step=0.65, dome=0.10)
    hip, knee, ankle = (Vector(LIMBS[b][1]) for b in ("thigh", "shin", "foot"))
    size, shin = (0.023, 5.7), (0.018, 5.8)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", LEG, S, "hips", 30, 12, rib(11, 0.03), (0, 0.93))
        th = around(hip, knee, lambda u, v: curve(LEG, v / 2)[0])
        sh = around(knee, ankle, lambda u, v: curve(LEG, 0.5 + v / 2)[0])
        # Hip guard in two leaves with a slit between them; each runs down a
        # rib to the knee band, which leaves a red window over the thigh.
        m.rigid("thigh")
        m.cut(th, [(-34, 0.10), (-10, -0.02), (22, -0.10), (44, -0.06), (50, 0.12), (46, 0.36), (44, 0.52), (34, 0.80), (20, 0.80), (24, 0.52), (16, 0.42), (-6, 0.40), (-22, 0.46), (-30, 0.62), (-32, 0.80), (-52, 0.80), (-50, 0.55), (-44, 0.30)], P, 0.40, size, 0.55, dome=0.10)
        m.cut(th, [(56, -0.06), (84, -0.10), (112, 0.0), (122, 0.22), (116, 0.45), (120, 0.80), (104, 0.80), (98, 0.52), (84, 0.44), (72, 0.52), (70, 0.80), (52, 0.80), (54, 0.45), (58, 0.12)], P, 0.44, size, 0.55, dome=0.10)
        m.cut(th, [(136, 0.02), (180, -0.02), (222, 0.04), (238, 0.24), (226, 0.50), (200, 0.62), (172, 0.62), (144, 0.50), (130, 0.24)], P, 0.36, size, 0.7, dome=0.10)
        # Knee band, peaked in front. Below it the greave shares the bend, so
        # the knee stays covered when he kneels.
        first = len(m.verts)
        turn = lambda u: abs((u + 180) % 360 - 180)
        m.band(th, lambda u: 0.76 - 0.10 * max(0, 1 - turn(u) / 40), lambda u: 0.93 + 0.03 * cos(math.radians(2 * u)), P, 0.46, us=(0, 360, 22))
        bend = list(range(first, len(m.verts)))
        # Bent silver pipes on the hip guard.
        for u in (14, 74):
            m.hose([th(u + 10, 0.04, 0.48), th(u + 2, 0.24, 0.64), th(u - 6, 0.38, 0.64), th(u + 4, 0.50, 0.62), th(u + 6, 0.72, 0.58)], 0.10, T, 9)
        # Greave: three points on top, a flared lower edge.
        m.rigid("shin")
        first = len(m.verts)
        peak = lambda u: -0.02 - 0.13 * max(0, 1 - turn(u) / 22) - 0.10 * max(0, 1 - abs(turn(u) - 70) / 24) + 0.10 * max(0, 1 - abs(turn(u) - 38) / 18)
        m.band(sh, lambda u: peak(u) + 0.06, lambda u: 0.44 + 0.07 * cos(math.radians(2 * u)), P, 0.46, us=(0, 360, 26), edge=0.10)
        m.cut(sh, [(-52, 0.38), (-26, 0.20), (0, 0.06), (28, 0.20), (54, 0.38), (48, 0.52), (20, 0.46), (0, 0.54), (-18, 0.46), (-46, 0.52)], P, 0.64, shin, 0.55, dome=0.06)
        m.cut(sh, [(60, 0.34), (92, 0.10), (124, 0.34), (118, 0.52), (92, 0.46), (66, 0.52)], P, 0.60, shin, 0.55, dome=0.06)
        for i in [*bend, *range(first, len(m.verts))]:
            m.weights[i] = mix(f"thigh_{s}", f"shin_{s}", 0.5 + (knee.z - m.verts[i].z) / 2.4)
        # Double silver loops that hang below it.
        for u in (30, 108):
            for g in (0, 11):
                m.hose([sh(u - 14 + g, 0.36, 0.34), sh(u - 12 + g, 0.52, 0.40), sh(u + 6 + g, 0.60, 0.34), sh(u + 12 + g, 0.72 + g * 0.004, 0.22)], 0.085, T, 7, 5)
        # Bare ribbed ankle and a long soft foot.
        m.bone = f"foot_{s}"
        m.tube([ankle + Vector((-0.02, 0.0, 1.55)), ankle + Vector((0, 0.03, 0.75)), ankle + Vector((0, 0.03, 0.2)), ankle + Vector((0, -0.03, -0.3)), ankle + Vector((0, -0.05, -0.75))], lambda t: 0.48 + 0.17 * min(1, t / 0.25) + 0.03 * t, S, sides=12, weight=lambda t: mix(f"shin_{m.side}", f"foot_{m.side}", (t - 0.3) * 1.8))
        rows = []
        for j in range(15):
            t = j / 14
            y = lerp(1.18, -3.02, t)
            w, h = curve([(0, 0.20, 0.45), (0.06, 0.52, 0.80), (0.20, 0.68, 1.22), (0.38, 0.66, 1.18), (0.58, 0.74, 0.86), (0.78, 0.74, 0.66), (0.93, 0.50, 0.50), (1, 0.10, 0.28)], t)
            h *= 1 + 0.03 * sin(j * 2.1)
            x = 1.74 - 0.07 * y
            rows.append([m.v((x + w * cos(a), y, h * max(0, sin(a)) ** 0.8)) for a in [pi * i / 11 for i in range(12)]])
        m.grid(rows, S, wrap=True)
        m.f(rows[0][::-1], S)
        m.f(rows[-1], S)
    return m.deepen(1.18).object(arm)


def sleeve(side):
    def make(arm):
        m = Armour("left_arm" if side == "l" else "right_arm").on(side)
        limb(m, "upperarm", "forearm", BARE, S, f"clavicle_{side}", 32, 10, rib(12, 0.03), (0, 1))
        sho, elb, wri = (Vector(LIMBS[b][1]) for b in ("upperarm", "forearm", "hand"))
        m.rigid("clavicle")
        m.ball(sho + Vector((-0.50, 0, -0.25)), (1.15, 1.08, 1.15), S, sides=12, rings=8)
        up = around(sho, elb, lambda u, v: curve(BARE, max(0.03, v / 2))[0])
        fo = around(elb, wri, lambda u, v: curve(BARE, 0.5 + max(0, v) / 2)[0])
        size = (0.021, 3.9)
        # Upper arm shield: a leaf that rises past the shoulder, held by a cuff.
        m.rigid("upperarm")
        m.cut(up, [(96, -0.44), (126, -0.22), (150, 0.10), (164, 0.45), (150, 0.80), (110, 0.98), (62, 0.94), (28, 0.78), (16, 0.52), (30, 0.18), (58, -0.14), (80, -0.36)], P, 0.22, size, 0.6, dome=0.10, under=0.05, closed=True)
        m.band(up, lambda u: 0.62 - 0.05 * cos(math.radians(u - 90)), lambda u: 0.80 + 0.06 * cos(math.radians(u - 90)), P, 0.22, us=(0, 360, 20))
        m.hose([up(34, 0.02, 0.44), up(26, 0.28, 0.48), up(24, 0.52, 0.46), up(34, 0.80, 0.42)], 0.10, T, 8)
        # Forearm shield: a second leaf, pointed behind the elbow, on two cuffs.
        m.rigid("forearm")
        m.cut(fo, [(112, -0.60), (138, -0.12), (164, 0.22), (160, 0.62), (130, 0.94), (100, 1.06), (70, 0.92), (50, 0.62), (52, 0.24), (82, -0.12)], P, 0.22, (0.018, 3.3), 0.6, dome=0.10, under=0.05, closed=True)
        m.band(fo, lambda u: 0.20 - 0.08 * cos(math.radians(u - 90)), lambda u: 0.42 + 0.06 * cos(math.radians(u - 90)), P, 0.24, us=(0, 360, 20))
        m.band(fo, lambda u: 0.72 - 0.06 * cos(math.radians(u - 90)), lambda u: 0.90 + 0.05 * cos(math.radians(u - 90)), P, 0.24, us=(0, 360, 20))
        glove(m, S)
        return m.deepen(1.12).object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    bake([f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))], 1024, occlusion=1.6)
    sockets(arm)


USES = ["humanoid_parts.py", "suit_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid",
                      "covers": [f"AEQUIPMENTTYPE_X-COM_{x}" for x in ("BODY_SHIELD", "HEAD_SHIELD", "LEFT_ARM_SHIELD", "RIGHT_ARM_SHIELD", "LEG_SHIELDS")],
                      "inferred": ["back plate outline and rear waist pipes, seen only at sprite size", "back of the thighs and greaves", "inner faces of the arms"]})}
