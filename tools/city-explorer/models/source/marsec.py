"""X-COM agent in Marsec armour. ARMOUR2 gives the front and the details, the
Equip Unit icons show which part carries what, the eight-way unit sprites
(packs xcom3a to xcom3e) give the back, the proportions and the poses."""

from bodysuit_parts import *
from level_parts import levels

R = "marsec"
# Red lacquer, bare steel, brass, dark fittings, black bodysuit, eye lens.
P, T, B, D, S, V = (f"{R}.{k}" for k in ("paint", "plate", "trim", "dark", "suit", "visor"))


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

    def stretch(n, c, r):
        # Black stretch cloth in fine ribs, broken up by grey-green shards.
        x = n.new("SeparateXYZ", {0: n.pos}).outputs
        shard = n.ramp(n.cells(0.75, out="Color"), 0.53, 0.58)
        c = n.mix(n.math("MULTIPLY", shard, 0.75), c, rgb(0x2C302C))
        rib = n.math("SINE", n.math("ADD", n.math("MULTIPLY", x[2], 24.0), n.math("MULTIPLY", n.noise(0.9, 3), 8.0)))
        h = n.math("ADD", n.math("MULTIPLY", rib, 0.30), n.math("MULTIPLY", n.noise(2.4, 4), 0.8))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.40, 0.80), 0.32), c, rgb(0x55574F))
        # The gloves are dark red; nothing else hangs this far out and low.
        glove = n.math("MULTIPLY", n.math("GREATER_THAN", n.math("ABSOLUTE", x[0]), 3.2), n.math("LESS_THAN", x[2], 12.9))
        red = n.mix(n.ramp(h, 0.25, 0.75), rgb(0x1C0405), rgb(0x641410))
        return n.mix(glove, c, red), r, (h, 0.06)

    material(D, 0x121214, 0.5, 0.1, vary=(0x2A2C2A, 2.2, 0.6), grime=(0x040405, 0.7), wear=(0x5A5A58, 0.4), bevel=0.04)
    material(S, 0x131315, 0.42, 0.0, custom=stretch, grime=(0x040405, 0.7), bevel=0)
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
            m.can((0.50, -1.75, z), (0, -1, 0), [(0, 0.25), (0.62, 0.25), (0.70, 0.22), (0.75, 0.14)], B, 10)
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
    suit_trunk(m, S)
    front, rear = panel(), panel(True)
    both = lambda pts: pts + [(-x, z) for x, z in pts[::-1] if x]
    first = len(m.verts)
    m.band(skin, 14.15, 14.70, P, 0.14, us=(0, 360, 28))
    m.band(skin, 20.78, 21.15, P, 0.12, us=(0, 360, 28))
    # Dark plates down the breastbone, one above the other so that they bend.
    for lo, hi, w in ((18.75, 20.45, 0.52), (16.95, 18.60, 0.56), (15.35, 16.80, 0.46)):
        m.cut(front, both([(0, hi), (w * 0.8, hi), (w, lerp(lo, hi, 0.6)), (w * 0.7, lo), (0, lo)]), D, 0.18, step=0.6)
    for s in ("l", "r"):
        m.on(s)
        # Red lapel, and the saw-toothed steel plate outside it.
        m.cut(front, [(0.66, 20.62), (0.80, 19.50), (0.66, 18.90), (0.76, 17.90), (0.92, 16.55), (1.34, 17.40), (1.62, 18.35), (1.26, 19.00), (1.58, 19.75), (1.56, 20.50), (1.20, 20.70)], P, 0.28, step=0.72, dome=0.07)
        m.cut(front, [(1.74, 20.25), (1.72, 19.55), (1.44, 19.05), (1.80, 18.40), (1.62, 17.55), (2.08, 17.60), (1.98, 18.00), (2.36, 18.20), (2.16, 18.60), (2.52, 18.85), (2.26, 19.25), (2.48, 19.55), (2.18, 20.05)], T, 0.28, step=0.72, dome=0.05)
        # Steel ribs that slide over each other, with the suit between them.
        for z in (17.05, 16.30, 15.55):
            m.shell(skin, (52, 104, 8), lambda s, z=z: z + 0.25 * s, lambda s, z=z: z + 0.42 + 0.25 * s, T, 0.16, 4)
        # Shoulder blade, flank and loin plates.
        m.cut(rear, [(0.62, 20.45), (0.55, 19.10), (0.95, 18.10), (1.70, 17.70), (2.30, 18.60), (2.20, 19.60), (1.70, 20.45)], P, 0.26, step=0.8, dome=0.08)
        m.cut(rear, [(0.62, 17.60), (1.45, 17.20), (1.62, 16.10), (0.62, 15.95)], P, 0.20, step=0.8, dome=0.05)
        m.cut(rear, [(0.12, 15.60), (1.50, 15.75), (1.60, 14.85), (0.12, 14.80)], P, 0.20, step=0.8, dome=0.05)
    m.on("l")
    # Two brass pouches on the left hip only.
    for z, k in ((14.95, 0.06), (15.75, 0.0)):
        m.cut(front, [(0.72, z - 0.34), (1.72, z - 0.30), (1.72, z + 0.32), (0.72, z + 0.32)], B, 0.36 + k, step=0.7, edge=0.12, dome=0.05)
        m.cut(front, [(0.69, z + 0.08), (1.75, z + 0.12), (1.75, z + 0.36), (0.69, z + 0.36)], B, 0.47 + k, step=0.7, edge=0.06, under=0.2)
    flex(m, first)
    m.rigid("chest")
    # Crossed clamps over the two brass pipes.
    for z in (19.95, 18.15):
        for a in (-0.72, 0.72):
            keep = m.xf
            m.xf = Matrix.Translation(front(0, z, 0.38)) @ Matrix.Rotation(a, 4, "Y")
            m.box((-0.54, -0.08, -0.10), (0.54, 0.08, 0.10), T, 0.04)
            m.xf = keep
    # The hover pack rides on one plate between the shoulder blades.
    m.cut(rear, both([(0, 20.1), (0.42, 20.1), (0.46, 16.2), (0, 16.2)]), D, 0.34, step=0.8)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        m.hose([front(0.36, z, 0.24) for z in (20.9, 20.0, 18.8, 17.6, 16.8)], 0.11, B, 7, 5, weight=lambda t: trunk_weight(20.9 - 4.1 * t))
        # Brass flask on the chest.
        at = front(0.98, 18.85, 0.26)
        m.can((at.x, at.y - 0.12, 18.85), (0, 0, -1), [(0, 0.18), (0.05, 0.26), (0.62, 0.27), (0.66, 0.23), (0.72, 0.23), (0.76, 0.27), (1.40, 0.27), (1.60, 0.20), (1.70, 0.08)], B, 10)
        # Blade socket and notched blade, clipped to the shoulder.
        m.cut(rear, [(1.05, 20.72), (1.10, 19.95), (2.05, 19.85), (2.02, 20.55)], D, 0.34, step=0.7, under=0.1)
        base, lean = Vector((1.92, 0.45, 20.35)), Vector((0.30, 0.02, 1)).normalized()
        m.can(base, lean, [(0, 0.40), (0.05, 0.47), (0.80, 0.47), (0.85, 0.54), (1.10, 0.56), (1.15, 0.50), (1.22, 0.50), (1.27, 0.56), (1.50, 0.54), (1.54, 0.4)], D, 12, {i: B for i in range(3, 9)})
        out = Vector((1, 0.10, 0))
        out = (out - lean * out.dot(lean)).normalized()
        n_ = out.cross(lean)
        n_ = n_ if n_.y < 0 else -n_
        blade = lambda a, b, d=0.0: base + out * a + lean * (1.4 + b) + n_ * d
        m.cut(blade, [(-0.36, 0), (0.36, 0), (0.54, 2.35), (0.26, 2.45), (0.02, 1.85), (-0.30, 2.55), (-0.52, 2.45)], T, 0.10, step=0.7, edge=0.05, under=-0.10, closed=True, smooth=False)
        # A slim steel tank and a brass pipe on each side of the spine.
        m.can((1.06, 2.36, 15.95), (0, 0, 1), [(0, 0.25), (0.38, 0.50), (0.50, 0.64), (1.7, 0.64), (1.75, 0.70), (1.95, 0.70), (2.0, 0.64), (3.15, 0.64), (3.5, 0.45), (3.7, 0.16)], T, 12)
        m.hose([(0.40, 1.85, 19.6), (0.34, 2.45, 18.8), (0.34, 2.5, 17.3), (0.38, 2.35, 16.2), (0.80, 1.7, 15.3)], 0.13, B, 7, 5)
        m.box((0.34, 1.4, 17.85), (1.75, 2.3, 18.15), D, 0.06)
    m.on("l").rigid("hips")
    m.can((0, 1.75, 14.25), (0, 0, 1), [(0, 0.20), (0.12, 0.40), (1.30, 0.40), (1.5, 0.24), (1.58, 0.1)], T, 10)
    return m.deepen(DEPTH).object(arm)


def legs(arm):
    m = Armour("legs").on("l").rigid("hips")
    suit_hips(m, S)
    m.band(skin, 13.80, 14.25, D, 0.16, us=(0, 360, 28))
    m.cut(panel(), [(-0.62, 13.75), (0.62, 13.75), (0.72, 13.30), (0.30, 12.35), (0, 12.05), (-0.30, 12.35), (-0.72, 13.30)], P, 0.20, step=0.72, dome=0.08)
    th, sh, ankle = THIGH, SHIN, Vector(LIMBS["foot"][1])
    size, low = (0.024, 5.7), (0.017, 5.8)
    for s in ("l", "r"):
        m.on(s)
        suit_leg(m, S)
        # Jagged red patch, and the steel butterfly plate above the knee.
        m.rigid("thigh")
        m.cut(th, [(-34, 0.10), (-16, 0.13), (6, 0.05), (28, 0.10), (62, 0.02), (98, 0.06), (92, 0.24), (60, 0.30), (40, 0.24), (24, 0.27), (8, 0.42), (-8, 0.27), (-28, 0.25)], P, 0.20, size, 0.75, dome=0.05)
        m.cut(th, [(-46, 0.36), (-26, 0.31), (4, 0.49), (34, 0.31), (62, 0.36), (54, 0.52), (32, 0.56), (52, 0.68), (44, 0.82), (4, 0.86), (-38, 0.82), (-44, 0.68), (-22, 0.56), (-40, 0.51)], T, 0.24, size, 0.75, dome=0.05)
        m.cut(th, [(112, 0.12), (180, 0.10), (236, 0.18), (222, 0.46), (180, 0.54), (128, 0.46)], P, 0.18, size, 0.8, dome=0.05)
        # Greave in plates: a V-cut upper shin over a flared lower one, and
        # two on the calf. The suit shows in the notch between them.
        m.rigid("shin")
        first = len(m.verts)
        m.cut(sh, [(0, 0.26), (30, 0.07), (62, 0.02), (98, 0.06), (100, 0.40), (66, 0.50), (0, 0.46), (-66, 0.50), (-92, 0.40), (-90, 0.06), (-58, 0.02), (-28, 0.07)], P, 0.32, low, 0.8, edge=0.12, dome=0.08)
        flex_knee(m, first)
        m.cut(sh, [(0, 0.54), (54, 0.60), (76, 0.50), (102, 0.55), (96, 0.94), (40, 0.97), (0, 0.92), (-36, 0.97), (-88, 0.94), (-94, 0.55), (-70, 0.50), (-50, 0.60)], P, 0.34, low, 0.8, edge=0.12, dome=0.06)
        m.cut(sh, [(116, 0.12), (150, 0.18), (180, 0.22), (210, 0.18), (250, 0.12), (252, 0.46), (180, 0.54), (112, 0.46)], P, 0.24, low, 0.8, dome=0.05)
        m.cut(sh, [(114, 0.54), (180, 0.62), (250, 0.54), (246, 0.92), (180, 0.86), (118, 0.92)], P, 0.24, low, 0.8, dome=0.05)
        # Knee axle with ball ends, halfway between thigh and shin, and prongs
        # that bend with the knee.
        first = len(m.verts)
        m.can((0.50, -0.98, 7.55), (1, 0, 0), [(0, 0.10), (0.06, 0.18), (0.20, 0.20), (0.26, 0.11), (0.38, 0.11), (0.40, 0.24), (1.86, 0.24), (1.88, 0.11), (2.00, 0.11), (2.06, 0.20), (2.20, 0.18), (2.26, 0.10)], T, 10)
        m.weights[first:] = [mix(f"thigh_{s}", f"shin_{s}", 0.5)] * (len(m.verts) - first)
        for u in (-16, 18):
            m.tube([th(u, 0.76, 0.28), th(u, 0.90, 0.36), sh(u, 0.02, 0.44), sh(u, 0.20, 0.40)], lambda t: 0.09 * (1 - 0.35 * abs(2 * t - 1)), T, sides=5, weight=lambda t: mix(f"thigh_{m.side}", f"shin_{m.side}", (t - 0.1) / 0.8))
        # Hose down the outside of the calf.
        m.hose([sh(100, 0.06, 0.20), sh(100, 0.20, 0.50), sh(100, 0.50, 0.58), sh(98, 0.78, 0.54), sh(92, 0.98, 0.22)], 0.11, B, 9, 5)
        # Ankle roller: two drums on an axle, tied to greave and shoe.
        m.can((0.78, -0.55, 1.95), (1, 0, 0), [(0, 0.16), (0.04, 0.38), (0.08, 0.44), (0.40, 0.44), (0.44, 0.24), (1.42, 0.24), (1.46, 0.44), (1.78, 0.44), (1.82, 0.38), (1.86, 0.16)], T, 10)
        for x in (-0.22, 0.22):
            m.tube([(1.70 + x, -0.92, 3.0), (1.70 + x, -0.98, 2.4), (1.70 + x, -1.12, 1.8), (1.72 + x, -1.45, 1.15)], lambda t: 0.09 * (1 - 0.4 * abs(2 * t - 1)), T, sides=5, weight=lambda t: mix(f"shin_{m.side}", f"foot_{m.side}", (t - 0.3) / 0.6))
        m.bone = f"foot_{s}"
        m.tube([ankle + Vector((0, 0.05, 0.9)), ankle, ankle + Vector((0, -0.05, -0.75))], lambda t: 0.62 + 0.14 * t, S, sides=12, weight=lambda t: mix(f"shin_{m.side}", f"foot_{m.side}", t * 1.8))
        # Blunt shoe on a dark sole.
        rows, sole = [], []
        for y, w, h in [(1.36, 0.32, 0.80), (1.14, 0.66, 1.10), (0.5, 0.78, 1.28), (-0.4, 0.80, 1.24), (-1.2, 0.88, 1.10), (-2.0, 0.92, 0.96), (-2.6, 0.84, 0.78), (-2.92, 0.60, 0.55), (-3.04, 0.12, 0.34)]:
            x = 1.74 + 0.05 * -y
            rows.append([m.v((x + w * cos(a), y, 0.2 + h * max(0, sin(a)) ** 0.62)) for a in [pi * i / 9 for i in range(10)]])
            sole.append([m.v((x + w * 1.03 * k, y * 1.01, z)) for k, z in ((-1, 0.24), (-1, 0.0), (1, 0.0), (1, 0.24))])
        m.grid(rows, P)
        m.f(rows[0][::-1], P)
        m.f(rows[-1], P)
        m.grid(sole, D, wrap=True, smooth=False)
        m.f(sole[0][::-1], D, False)
        m.f(sole[-1], D, False)
    return m.deepen(DEPTH).object(arm)


def sleeve(side):
    def make(arm):
        m = Armour("left_arm" if side == "l" else "right_arm").on(side)
        suit_sleeve(m, S)
        glove(m, S)
        up, fo = UPPER, FORE
        elb, wri = (Vector(LIMBS[b][1]) for b in ("forearm", "hand"))
        # The shoulder: a steel canister with a cone end, sized to the arm.
        m.rigid("upperarm")
        axis = Vector((1, 0, -0.10)).normalized()
        start = Vector((2.55, 0.08, 20.20))
        m.can(start, axis, [(0, 0.78), (0.08, 1.04), (0.24, 1.10), (0.98, 1.10), (1.03, 1.04), (1.08, 1.10), (1.75, 1.10), (1.81, 1.01), (2.25, 0.56), (2.28, 0.19), (2.44, 0.18), (2.46, 0.08)], T, 14)
        cap = start + axis * 2.40
        # Aerial behind the canister, as both arm icons show it.
        m.can(start + Vector((0.45, 0.35, 0.6)), (0.55, 0.12, 1), [(0, 0.14), (0.5, 0.14), (0.55, 0.10), (2.2, 0.09), (2.3, 0.04)], D, 10)
        # Steel leaves on the upper arm, between two brass crescents.
        m.shell(up, (-24, 184, 14), lambda s: 0.40 + 0.05 * sin(3 * pi * s), 0.70, T, 0.18, 6)
        m.shell(up, (204, 316, 8), 0.44, 0.68, T, 0.14, 5)
        crescent = lambda big: lambda a: 0.09 + big * max(0.0, cos(math.radians(a - 270)))
        m.ring((3.24, 0.08, 18.50), (0.16, 0.10, 1), 1.10, crescent(0.12), B, 14, 4)
        m.ring((3.38, 0.10, 17.72), (0.14, 0.05, 1), 1.02, 0.09, B, 14, 4)
        # Elbow canister, and the hose that loops down to it.
        end = Vector((1, 0.10, -0.06)).normalized()
        low = Vector((3.55, 0.20, 16.25))
        m.can(low, end, [(0, 0.50), (0.05, 0.72), (0.85, 0.72), (0.89, 0.78), (1.06, 0.78), (1.11, 0.68), (1.46, 0.38), (1.49, 0.16), (1.63, 0.15), (1.65, 0.07)], T, 10)
        tail = low + end * 1.60
        m.hose([cap, cap + Vector((0.42, 0, -0.30)), Vector((5.62, 0.10, 18.4)), tail + Vector((0.46, 0, 0.48)), tail], 0.12, B, 10, 5)
        # Forearm: two faceted steel cuffs with the suit between brass rings.
        m.rigid("forearm")
        m.shell(fo, (-40, 200, 14), lambda s: 0.24 - 0.08 * sin(pi * s), 0.52, T, 0.24, 6)
        m.cut(fo, [(30, 0.12), (90, 0.04), (150, 0.12), (156, 0.42), (92, 0.54), (24, 0.42)], T, 0.38, (0.018, 3.4), 0.6, dome=0.04)
        for v, r in ((0.62, 0.80), (0.76, 0.75)):
            m.ring(elb.lerp(wri, v), wri - elb, r, 0.10, B, 14, 4)
        m.band(fo, 0.86, 1.02, T, 0.20, us=(0, 360, 12))
        # Hand guard: a steel plate over the back of the hand with two claws.
        m.rigid("hand")
        back = lambda y, z, d=0.0: Vector((wri.x + 0.54 + d + 0.08 * (12.9 - z) - 0.16 * y * y, wri.y + y, z))
        m.cut(back, [(-0.66, 12.75), (0.56, 12.75), (0.60, 12.0), (0.36, 11.35), (0.10, 11.95), (-0.18, 11.2), (-0.46, 11.9), (-0.68, 11.45)], T, 0.14, step=0.8, edge=0.05, under=-0.10, closed=True, dome=0.04)
        m.can(Vector((wri.x + 0.56, 0.30, 12.65)), (1, 0.25, -0.75), [(0, 0.11), (0.35, 0.11), (0.40, 0.07), (1.35, 0.06), (1.42, 0.03)], T, 8)
        return m.deepen(DEPTH).object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    parts = [f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))]
    bake(parts, 1024, occlusion=1.6)
    levels(parts)
    sockets(arm)


USES = ["humanoid_parts.py", "suit_parts.py", "bodysuit_parts.py", "level_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid",
                      "covers": [f"AEQUIPMENTTYPE_MARSEC_{x}" for x in ("BODY_UNIT", "HEAD_UNIT", "LEFT_ARM_UNIT", "RIGHT_ARM_UNIT", "LEG_UNITS")],
                      "inferred": ["inner faces of the arms and thighs", "soles", "exact shapes on the back pack, seen only at sprite size"]})}
