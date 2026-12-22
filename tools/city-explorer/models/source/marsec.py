"""X-COM agent in Marsec armour. ARMOUR2 gives the front and the details, the
Equip Unit icons show which part carries what, the eight-way unit sprites
(packs xcom3a to xcom3e) give the back, the proportions and the poses."""

from suit_parts import *

R = "marsec"
# Red lacquer, bare steel, brass, dark cloth and rubber, undersuit, eye lens.
P, T, B, D, S, V = (f"{R}.{k}" for k in ("paint", "plate", "trim", "dark", "suit", "visor"))
# A stiff jacket stands clear of the undersuit.
JACKET = [(14.2, 2.25, 1.75, 0.15), (15.2, 2.25, 1.8, 0.12), (16.4, 2.35, 1.9, 0.1), (17.6, 2.6, 2.1, 0.08), (18.9, 2.8, 2.25, 0.1), (20.0, 2.8, 2.1, 0.12), (20.8, 2.45, 1.75, 0.15), (21.3, 1.75, 1.45, 0.15), (21.6, 1.3, 1.2, 0.12)]
TROUSERS = [(v, r * (1 + 0.13 * smoothstep(-0.05, 0.12, v) * (1 - smoothstep(0.42, 0.56, v)))) for v, r in LEG]


def paints():
    def lacquer(n, c, r):
        # The plate shows hard shards of shadow in a deep, wet red.
        shard = n.ramp(n.cells(0.42, out="Color", vector=n.scaled((1, 1, 0.6))), 0.47, 0.52)
        cloud = n.ramp(n.noise(0.5, 3), 0.40, 0.66)
        hot = n.ramp(n.noise(0.9, 4), 0.48, 0.66)
        c = n.mix(n.math("MULTIPLY", hot, 0.65), c, rgb(0xE22A10))
        c = n.mix(n.math("MULTIPLY", n.math("MAXIMUM", shard, n.math("MULTIPLY", cloud, 0.55)), 0.93), c, rgb(0x1E0203))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.cavity(2.6), 0.14, 0.62), 0.85), c, rgb(0x140102))
        fine = n.noise(5.0, 4)
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.16)), (fine, 0.006)

    material(P, 0xA80D07, 0.24, 0.15, custom=lacquer, grime=(0x120202, 0.85), wear=(0xF0603A, 0.45), bevel=0.05, grime_size=0.7)

    def steel(n, c, r):
        # Turned metal: fine lines over soft, smoky bands.
        s = n.noise(1.6, 5, n.scaled((1.0, 1.0, 8.0)), 0.7)
        smoke = n.ramp(n.noise(0.7, 4), 0.42, 0.70)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.36, 0.70), 0.8), c, rgb(0xE2DFE0))
        c = n.mix(n.math("MULTIPLY", smoke, 0.72), c, rgb(0x232328))
        # Bright and black bands of a polished cylinder.
        flash = n.noise(1.0, 2, n.scaled((1.7, 1.7, 0.5)), 0.4, 0.3)
        c = n.mix(n.math("MULTIPLY", n.ramp(flash, 0.52, 0.62), 0.85), c, rgb(0xFFFCF6))
        c = n.mix(n.math("MULTIPLY", n.ramp(flash, 0.44, 0.33), 0.65), c, rgb(0x141418))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.30)), (s, 0.010)

    material(T, 0xA2A0A2, 0.30, 0.85, custom=steel, grime=(0x0E0E12, 0.9), wear=(0xFFFFFF, 0.6), bevel=0.05, grime_size=0.7)
    material(B, 0xDC9A40, 0.30, 0.85, vary=(0x8A5418, 1.4, 0.7), grime=(0x1C0E02, 0.9), wear=(0xF6D27A, 0.7), bevel=0.04, grime_size=0.4)

    def cloth(n, c, r):
        # Black fatigues broken up by grey-green shards.
        shard = n.ramp(n.cells(0.75, out="Color"), 0.53, 0.58)
        c = n.mix(n.math("MULTIPLY", shard, 0.8), c, rgb(0x2C302C))
        facet = n.ramp(n.cells(1.15, out="Color", vector=n.scaled((1, 1, 0.7))), 0.60, 0.63)
        c = n.mix(n.math("MULTIPLY", facet, 0.45), c, rgb(0x050506))
        weave = n.noise(1.0, 3, n.scaled((7, 7, 7)), 0.7)
        fold = n.noise(1.1, 3, n.scaled((1, 1, 1.8)))
        h = n.math("ADD", n.math("MULTIPLY", weave, 0.2), n.math("MULTIPLY", fold, 0.8))
        return n.mix(n.math("MULTIPLY", n.ramp(fold, 0.52, 0.8), 0.35), c, rgb(0x4C4E48)), r, (h, 0.10)

    material(D, 0x121214, 0.62, 0.0, custom=cloth, grime=(0x040405, 0.7), wear=(0x5A5A58, 0.3), bevel=0.04)
    material(S, 0x260A0A, 0.5, 0.0, vary=(0x4A1210, 2.2, 0.6), grime=(0x080202, 0.7), bevel=0)
    material(V, 0x1A2CC0, 0.08, 0.0, vary=(0x4A66FF, 2.0, 0.6), bevel=0)


def helmet(arm):
    m = Armour("helmet").on("l").rigid("head")
    c = Vector((0, 0.12, 24.1))

    def skull(u, v, d=0.0):
        """u degrees from the front, v degrees above the equator."""
        a, b = math.radians(u), math.radians(v)
        drop = max(0.0, -sin(b))
        rx, ry, rz = 1.72 + 0.16 * drop + d, 1.88 + 0.12 * drop + d, 1.98 + 0.55 * drop + d
        return c + Vector((rx * cos(b) * sin(a), -ry * cos(b) * cos(a), rz * sin(b)))

    # Dark inner head, then the hood that leaves the face open.
    rows = [[m.v(skull(360 * i / 18, v, -0.12)) for i in range(18)] for v in (-64, -35, -5, 25)]
    m.grid(rows, D, wrap=True)
    m.shell(skull, (44, 316, 24), lambda s: -58 + 10 * abs(2 * s - 1) ** 3, 30, P, 0.12, 9, under=-0.2)

    # Cap: a second shell whose rim runs out into a swept point over each ear.
    side = lambda u: abs((u + 180) % 360 - 180)
    tip = lambda u: max(0.0, 1 - abs(side(u) - 92) / 38) ** 1.5
    low = lambda u: -9 + 31 * smoothstep(0, 60, side(u)) - 14 * smoothstep(110, 180, side(u))

    def cap(t, d):
        def fn(u):
            p = skull(u, lerp(low(u), 89, t), d)
            k = tip(u) * (1 - t) ** 5
            return p + Vector((math.copysign(0.78, p.x) * k, 0.42 * k, 0.10 * k))
        return fn
    m.hoop([cap(t, d) for t, d in ((0, 0.16), (0.03, 0.24), (0.12, 0.25), (0.26, 0.25), (0.42, 0.25), (0.6, 0.24), (0.78, 0.23), (0.92, 0.22), (1, 0.22))], [cap(0, 0.0), cap(0.12, -0.04), cap(1, 0.0)], P, (0, 360, 26))
    # A shallow keel runs back from the brow.
    m.tube([skull(0, 14, 0.20), skull(0, 40, 0.24), skull(0, 66, 0.24), skull(180, 86, 0.22), skull(180, 55, 0.20)], lambda t: 0.17 * sin(pi * lerp(0.12, 0.88, t)), P, sides=6)

    # Steel mask: pointed over the mouth, with a fin outside each eye.
    face = lambda x, z, d=0.0: Vector((x, -1.86 - d + 0.36 * x * x + 0.04 * (z - 23.4) ** 2, z))
    half = [(0.22, 22.45), (0.55, 22.75), (1.00, 22.98), (1.30, 23.05), (1.34, 24.15), (1.14, 24.35), (0.92, 23.95), (0.52, 23.82)]
    m.cut(lambda x, z, d=0: face(x, z, d * (1 + 1.3 * smoothstep(0.7, 1.2, abs(x)))), [(0, 22.25), *half, (0, 23.72), *((-x, z) for x, z in half[::-1])], T, 0.24, step=0.5, edge=0.07, under=-0.7)
    m.prism([(-1.98, 23.85), (-2.30, 23.3), (-2.52, 22.6), (-2.36, 22.15), (-1.8, 22.3)], -0.13, 0.13, T, bevel=0.06)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.cut(face, [(0.24, 23.18), (0.84, 23.38), (0.80, 23.62), (0.24, 23.42)], V, 0.36, step=0.4, edge=0.04, under=0.1)
        # Four brass filters on dark clamps.
        for z in (22.05, 21.48):
            m.can((0.50, -1.75, z), (0, -1, 0), [(0, 0.25), (0.62, 0.25), (0.70, 0.22), (0.75, 0.14)], B, 14)
            m.box((0.55, -2.08, z - 0.14), (1.52, -1.72, z + 0.14), D, 0.05)
        m.box((1.30, -1.98, 21.40), (1.58, -1.1, 22.12), D, 0.06)
        # Cheek plate behind the clamps.
        m.shell(skull, (38, 74, 7), lambda s: -48 + 6 * s, lambda s: -8 + 10 * s, P, 0.26, 6)
    m.on("l").rigid("head")
    m.box((-0.95, -1.86, 21.25), (0.95, -0.8, 22.6), D, 0.16)
    m.tube([(0, -2.22, 22.2), (0, -2.42, 21.85), (0, -2.44, 21.45), (0, -2.24, 21.15)], lambda t: 0.10 + 0.17 * sin(pi * min(1, 0.1 + t * 0.8)), B, sides=12)
    loft(m, torso([(21.0, 1.15, 1.10, 0.1), (22.0, 1.12, 1.14, 0.05), (23.4, 1.30, 1.40, 0.1)]), [21.0, 21.4, 21.9, 22.5, 23.2], S, trunk_weight, 18)
    return m.deepen(1.04).object(arm)


def body(arm):
    m = Armour("body").on("l").rigid("chest")
    loft(m, torso(TRUNK), [13.3, 13.8, 14.4], D, trunk_weight, 20)
    loft(m, torso(TRUNK), [14.4, 15.0, 16.0, 17.2, 18.4, 19.6, 20.6, 21.2, 21.6, 22.1], S, trunk_weight, 20)
    # Sleeveless dark jacket.
    rows = loft(m, torso(JACKET), [14.2, 15.0, 15.9, 16.8, 17.7, 18.6, 19.4, 20.1, 20.7, 21.2, 21.6], D, trunk_weight, 24)
    m.cap(rows[0], D, flip=True)
    front, rear = facing(JACKET), facing(JACKET, True)
    m.rigid("hips")
    m.band(torso(JACKET), 14.15, 14.75, P, 0.16, us=(0, 360, 20))
    m.rigid("chest")
    # Centre column with two brass pipes and two crossed clamps.
    m.cut(front, [(-0.50, 20.9), (-0.58, 18.0), (-0.42, 15.2), (0, 14.7), (0.42, 15.2), (0.58, 18.0), (0.50, 20.9)], D, 0.30, step=0.6)
    for z in (20.35, 18.35):
        for a in (-0.72, 0.72):
            keep = m.xf
            m.xf = Matrix.Translation(front(0, z, 0.50)) @ Matrix.Rotation(a, 4, "Y")
            m.box((-0.62, -0.10, -0.12), (0.62, 0.10, 0.12), T, 0.05)
            m.xf = keep
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        m.hose([front(0.40, z, 0.36) for z in (21.1, 20.0, 18.8, 17.6, 16.8)], 0.13, B, 10)
        # Steel under the collar, red lapel, saw-toothed plate outside it.
        m.cut(front, [(0.62, 20.7), (0.62, 18.9), (1.0, 18.6), (1.5, 19.3), (1.25, 20.1), (1.45, 20.8)], T, 0.24, step=0.65)
        m.cut(front, [(0.95, 21.05), (1.20, 20.0), (0.98, 19.3), (1.10, 18.2), (1.18, 16.2), (1.60, 17.5), (1.92, 18.75), (1.52, 19.35), (2.00, 20.1), (1.95, 20.9), (1.55, 21.2)], P, 0.42, step=0.65, dome=0.10)
        m.cut(front, [(1.45, 20.3), (1.35, 19.2), (1.62, 17.75), (2.35, 17.85), (2.20, 18.25), (2.62, 18.45), (2.36, 18.88), (2.72, 19.12), (2.42, 19.55), (2.72, 19.85), (2.40, 20.5)], T, 0.34, step=0.6)
        # Brass flask on the chest.
        at = front(0.98, 18.95, 0.30)
        m.can((at.x, at.y - 0.10, 19.05), (0, 0, -1), [(0, 0.24), (0.06, 0.34), (0.75, 0.35), (0.79, 0.31), (0.87, 0.31), (0.91, 0.35), (1.75, 0.35), (1.98, 0.27), (2.10, 0.10)], B, 12)
        # Blade socket and notched blade beside the head.
        base, lean = Vector((2.02, 0.05, 20.75)), Vector((0.30, -0.02, 1)).normalized()
        m.can(base, lean, [(0, 0.52), (0.05, 0.60), (0.95, 0.60), (1.0, 0.68), (1.28, 0.70), (1.33, 0.63), (1.41, 0.63), (1.46, 0.70), (1.72, 0.68), (1.76, 0.5)], D, 12, {i: B for i in range(3, 9)})
        out = Vector((1, 0.10, 0))
        out = (out - lean * out.dot(lean)).normalized()
        n_ = out.cross(lean)
        n_ = n_ if n_.y < 0 else -n_
        blade = lambda a, b, d=0.0: base + out * a + lean * (1.6 + b) + n_ * d
        m.cut(blade, [(-0.42, 0), (0.42, 0), (0.62, 2.35), (0.30, 2.45), (0.02, 1.85), (-0.34, 2.55), (-0.60, 2.45)], T, 0.12, step=0.7, edge=0.05, under=-0.12, closed=True, smooth=False)
        # Shoulder pad between blade and back plate.
        m.cut(rear, [(0.70, 20.95), (0.75, 19.9), (1.35, 19.5), (2.45, 19.6), (2.42, 20.4), (1.9, 21.0)], P, 0.34, step=0.65, dome=0.08)
        # Back pack: a tall steel tank and a brass pipe on each side.
        m.can((1.28, 2.80, 15.55), (0, 0, 1), [(0, 0.30), (0.45, 0.62), (0.60, 0.80), (1.9, 0.80), (1.95, 0.86), (2.15, 0.86), (2.2, 0.80), (3.55, 0.80), (3.95, 0.55), (4.15, 0.20)], T, 14)
        m.hose([(0.46, 2.3, 19.6), (0.40, 2.95, 18.8), (0.40, 3.0, 17.3), (0.45, 2.85, 16.2), (0.95, 2.2, 15.3)], 0.15, B, 12)
        m.box((0.40, 1.6, 17.85), (2.1, 2.75, 18.2), D, 0.06)
        m.hose([(2.0, 2.0, 19.3), (2.35, 2.35, 18.4), (2.35, 2.3, 17.0), (2.05, 1.8, 15.7)], 0.13, B, 10)
    m.on("l").rigid("chest")
    # Steel yoke at the nape, and the single tank over the loins.
    m.tube([rear(x, z, 0.38) for x, z in ((-0.78, 21.0), (-0.72, 20.45), (-0.38, 20.1), (0, 20.02), (0.38, 20.1), (0.72, 20.45), (0.78, 21.0))], 0.17, T, sides=8)
    m.box((-0.42, 1.7, 16.0), (0.42, 2.6, 19.6), D, 0.10)
    m.rigid("hips")
    m.can((0, 2.30, 14.25), (0, 0, 1), [(0, 0.25), (0.15, 0.50), (1.55, 0.50), (1.8, 0.30), (1.9, 0.1)], T, 12)
    # Two pouches and a drum on the left hip only.
    m.rigid("hips")
    for z, k in ((14.85, 0.10), (15.75, 0.0)):
        m.cut(front, [(0.75, z - 0.38), (2.08, z - 0.34), (2.08, z + 0.38), (0.75, z + 0.36)], B, 0.48 + k, step=0.7, edge=0.12, dome=0.08)
        m.cut(front, [(0.72, z + 0.10), (2.1, z + 0.14), (2.1, z + 0.42), (0.72, z + 0.40)], B, 0.64 + k, step=0.7, edge=0.06, under=0.2)
    m.rigid("spine")
    m.can((2.05, -0.35, 16.9), (1, -0.25, 0), [(0, 0.62), (0.75, 0.62), (0.85, 0.54), (0.9, 0.3)], B, 12)
    return m.deepen(1.12).object(arm)


def legs(arm):
    m = Armour("legs").on("l").rigid("hips")
    skin = torso(TRUNK)
    rows = loft(m, skin, [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], D, trunk_weight, 18)
    m.cap(rows[0], D, flip=True)
    m.band(skin, 13.85, 14.35, D, 0.22, us=(0, 360, 18))
    hip, knee, ankle = (Vector(LIMBS[b][1]) for b in ("thigh", "shin", "foot"))
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", TROUSERS, D, "hips", 18, 14, lambda v, a: 1 + 0.025 * sin(v * 38 + 2 * a), (0, 0.93))
        th = around(hip, knee, lambda u, v: curve(TROUSERS, v / 2)[0])
        size = (0.024, 5.7)
        # Jagged red patch, and the steel butterfly plate above the knee.
        m.rigid("thigh")
        m.cut(th, [(-42, 0.05), (-20, 0.10), (6, 0.02), (28, 0.10), (52, 0.06), (44, 0.24), (24, 0.26), (8, 0.46), (-10, 0.27), (-34, 0.25)], P, 0.20, size, 0.6, dome=0.06)
        m.cut(th, [(-50, 0.33), (-26, 0.24), (4, 0.47), (34, 0.24), (58, 0.33), (50, 0.50), (30, 0.55), (58, 0.70), (52, 0.88), (4, 0.93), (-44, 0.88), (-50, 0.70), (-22, 0.55), (-42, 0.50)], T, 0.30, size, 0.6, dome=0.10)
    m.deepen(1.12)
    for s in ("l", "r"):
        m.on(s).rigid("shin")
        cx = 1.68

        # Greave: a wide upper box, a notch, and a lower box down to the ankle.
        def ring(z, w, front_, rear_, peak=None):
            def fn(u):
                a = math.radians(u)
                k = (abs(cos(a)) ** 3 + abs(sin(a)) ** 3) ** (-1 / 3)
                y = -cos(a) * k * (front_ if cos(a) > 0 else rear_)
                return Vector((cx + w * k * sin(a), 0.12 + y, z + (peak(u) if peak else 0)))
            return fn
        turn = lambda u: abs((u + 180) % 360 - 180)
        notch = lambda u: 0.42 * math.exp(-(((turn(u) - 52) / 20) ** 2)) - 1.7 * max(0, 1 - turn(u) / 38) - 0.55 * smoothstep(110, 180, turn(u))
        soft = lambda u: 0.6 * notch(u)
        corner = lambda u: 0.30 * math.exp(-(((turn(u) - 55) / 22) ** 2))
        m.hoop([ring(7.65, 1.16, 1.18, 1.10, notch), ring(7.45, 1.30, 1.32, 1.36, notch), ring(6.6, 1.46, 1.46, 1.75, soft), ring(5.5, 1.60, 1.56, 2.12), ring(5.05, 1.56, 1.52, 2.10), ring(4.72, 1.28, 1.26, 1.80, corner),
                ring(4.62, 1.72, 1.66, 2.10, lambda u: 2.0 * corner(u)), ring(4.3, 1.58, 1.52, 1.98, corner), ring(3.2, 1.40, 1.30, 1.70), ring(2.35, 1.22, 1.05, 1.48), ring(2.2, 1.12, 0.95, 1.38)],
               [ring(7.55, 1.02, 1.02, 0.98, notch), ring(6.6, 0.95, 0.95, 1.0, soft), ring(2.3, 0.9, 0.75, 1.1)], P, (0, 360, 20))
        # Knee axle with ball ends, halfway between thigh and shin, and prongs
        # that bend with the knee.
        first = len(m.verts)
        m.can((cx - 1.42, -1.12, 7.45), (1, 0, 0), [(0, 0.12), (0.08, 0.22), (0.22, 0.24), (0.30, 0.13), (0.52, 0.13), (0.54, 0.34), (2.30, 0.34), (2.32, 0.13), (2.62, 0.13), (2.70, 0.24), (2.84, 0.22), (2.92, 0.12)], T, 10)
        m.weights[first:] = [mix(f"thigh_{s}", f"shin_{s}", 0.5)] * (len(m.verts) - first)
        for x in (-0.30, 0.30):
            m.tube([(cx + x * 0.8, -1.42, 8.70), (cx + x, -1.50, 8.05), (cx + x, -1.50, 7.3), (cx + x * 1.1, -1.46, 6.45)], lambda t: 0.10 * (1 - 0.35 * abs(2 * t - 1)), T, sides=5, weight=lambda t: mix(f"thigh_{m.side}", f"shin_{m.side}", (t - 0.1) / 0.8))
        # Hose down the outside of the greave.
        m.hose([(cx + 1.30, -0.2, 7.7), (cx + 1.95, -0.05, 6.6), (cx + 2.12, 0.05, 5.0), (cx + 1.85, 0.0, 3.2), (cx + 1.15, -0.2, 2.05)], 0.13, B)
        # Ankle roller: two drums on an axle, tied to greave and shoe.
        m.can((cx - 1.18, -0.72, 1.95), (1, 0, 0), [(0, 0.2), (0.05, 0.52), (0.10, 0.60), (0.55, 0.60), (0.60, 0.36), (1.86, 0.36), (1.91, 0.60), (2.36, 0.60), (2.41, 0.52), (2.46, 0.2)], T, 12)
        for x in (-0.27, 0.27):
            m.tube([(cx + x, -1.26, 3.35), (cx + x, -1.30, 2.5), (cx + x * 1.05, -1.40, 1.85), (cx + x * 1.15, -1.72, 1.15)], lambda t: 0.105 * (1 - 0.4 * abs(2 * t - 1)), T, sides=5, weight=lambda t: mix(f"shin_{m.side}", f"foot_{m.side}", (t - 0.3) / 0.6))
        m.bone = f"foot_{s}"
        m.tube([ankle + Vector((0, 0.05, 0.9)), ankle, ankle + Vector((0, -0.05, -0.75))], lambda t: 0.74 + 0.10 * t, D, sides=12, weight=lambda t: mix(f"shin_{m.side}", f"foot_{m.side}", t * 1.8))
        # Blunt shoe on a dark sole.
        rows, sole = [], []
        for y, w, h in [(1.42, 0.35, 0.80), (1.22, 0.72, 1.12), (0.5, 0.86, 1.32), (-0.4, 0.88, 1.30), (-1.2, 0.96, 1.22), (-2.0, 1.00, 1.08), (-2.6, 0.92, 0.86), (-2.95, 0.66, 0.60), (-3.08, 0.12, 0.36)]:
            x = 1.74 + 0.05 * -y
            rows.append([m.v((x + w * cos(a), y, 0.2 + h * max(0, sin(a)) ** 0.62)) for a in [pi * i / 12 for i in range(13)]])
            sole.append([m.v((x + w * 1.03 * k, y * 1.01, z)) for k, z in ((-1, 0.24), (-1, 0.0), (1, 0.0), (1, 0.24))])
        m.grid(rows, P)
        m.f(rows[0][::-1], P)
        m.f(rows[-1], P)
        m.grid(sole, D, wrap=True, smooth=False)
        m.f(sole[0][::-1], D, False)
        m.f(sole[-1], D, False)
    return m.object(arm)


def sleeve(side):
    def make(arm):
        m = Armour("left_arm" if side == "l" else "right_arm").on(side)
        limb(m, "upperarm", "forearm", ARM, S, f"clavicle_{side}", 16, 10, None, (0, 1))
        sho, elb, wri = (Vector(LIMBS[b][1]) for b in ("upperarm", "forearm", "hand"))
        m.rigid("clavicle")
        m.ball(sho + Vector((-0.55, 0, -0.25)), (1.15, 1.10, 1.15), S, sides=12, rings=8)
        glove(m, S)
        m.deepen(1.12)
        up = around(sho, elb, lambda u, v: curve(ARM, v / 2)[0])
        fo = around(elb, wri, lambda u, v: curve(ARM, 0.5 + v / 2)[0])
        size = (0.020, 3.9)
        # The shoulder: a big steel canister with a cone end.
        m.rigid("upperarm")
        axis = Vector((1, 0, -0.10)).normalized()
        start = Vector((2.30, 0.05, 20.35))
        m.can(start, axis, [(0, 0.90), (0.10, 1.26), (0.30, 1.32), (1.30, 1.32), (1.36, 1.25), (1.42, 1.32), (2.35, 1.32), (2.42, 1.22), (3.02, 0.70), (3.06, 0.24), (3.28, 0.22), (3.30, 0.10)], T, 18)
        cap = start + axis * 3.22
        # Aerial behind the canister, as both arm icons show it.
        m.can(start + Vector((0.55, 0.35, 0.7)), (0.55, 0.12, 1), [(0, 0.17), (0.6, 0.17), (0.65, 0.12), (2.35, 0.11), (2.45, 0.05)], D, 10)
        # Steel leaves on the upper arm, between two brass crescents.
        m.shell(up, (-30, 190, 14), lambda s: 0.36 + 0.05 * sin(3 * pi * s), 0.72, T, 0.26, 6, bulge=0.06)
        m.shell(up, (195, 325, 9), 0.36, 0.72, D, 0.16, 5)
        crescent = lambda big: lambda a: 0.11 + big * max(0.0, cos(math.radians(a - 270)))
        m.ring((3.35, 0.0, 18.55), (0.16, 0.18, 1), 1.30, crescent(0.16), B)
        m.ring((3.45, 0.0, 17.95), (0.10, 0.10, 1), 1.18, 0.10, B)
        # Elbow canister, and the hose that loops down to it.
        end = Vector((1, 0.10, -0.06)).normalized()
        low = Vector((3.35, 0.15, 16.25))
        m.can(low, end, [(0, 0.60), (0.06, 0.92), (1.35, 0.92), (1.40, 0.98), (1.62, 0.98), (1.68, 0.86), (2.15, 0.48), (2.18, 0.20), (2.36, 0.18), (2.38, 0.08)], T, 12)
        tail = low + end * 2.30
        m.hose([cap, cap + Vector((0.62, 0, -0.35)), Vector((6.62, 0.05, 18.5)), tail + Vector((0.72, 0, 0.55)), tail], 0.15, B, 12)
        # Forearm: faceted steel cuff between brass rings.
        m.rigid("forearm")
        m.band(fo, 0.14, 0.52, T, 0.36, us=(0, 360, 9))
        m.cut(fo, [(20, 0.02), (90, -0.06), (160, 0.04), (166, 0.40), (92, 0.56), (14, 0.42)], T, 0.60, size, 0.7, dome=0.06)
        m.band(fo, 0.55, 0.66, D, 0.24, us=(0, 360, 10))
        for v, r in ((0.60, 0.95), (0.80, 1.00)):
            p = elb.lerp(wri, v)
            m.ring(p, wri - elb, r, 0.13, B)
        m.band(fo, 0.86, 1.02, T, 0.30, us=(0, 360, 12))
        # Hand guard: a steel plate over the back of the hand with two claws.
        m.rigid("hand")
        back = lambda y, z, d=0.0: Vector((wri.x + 0.60 + d + 0.08 * (12.9 - z) - 0.16 * y * y, wri.y + y, z))
        m.cut(back, [(-0.72, 12.95), (0.62, 12.95), (0.66, 12.0), (0.40, 11.25), (0.12, 11.95), (-0.18, 11.1), (-0.48, 11.9), (-0.74, 11.35)], T, 0.16, step=0.6, edge=0.05, under=-0.10, closed=True, dome=0.05)
        m.can(Vector((wri.x + 0.62, 0.30, 12.75)), (1, 0.25, -0.75), [(0, 0.13), (0.4, 0.13), (0.45, 0.08), (1.55, 0.07), (1.62, 0.03)], T, 8)
        return m.object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    bake([f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))], 1024, occlusion=1.6)
    sockets(arm)


USES = ["humanoid_parts.py", "suit_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid",
                      "covers": [f"AEQUIPMENTTYPE_MARSEC_{x}" for x in ("BODY_UNIT", "HEAD_UNIT", "LEFT_ARM_UNIT", "RIGHT_ARM_UNIT", "LEG_UNITS")],
                      "inferred": ["inner faces of the arms and thighs", "soles", "exact shapes on the back pack, seen only at sprite size"]})}
