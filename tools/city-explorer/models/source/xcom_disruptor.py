"""X-COM agent in Disruptor armour, the Shield parts. ARMOUR3 gives the front
and the details, the Equip Unit icons show which part carries what, the
eight-way unit sprites (packs xcom4a to xcom4e) give the back, the proportions
and the poses."""

from bodysuit_parts import *
from floor_parts import keep, padded, settle
from level_parts import levels

R = "xcom-disruptor"
# Blue lacquer, chrome, face hollow, corded red bodysuit, brow gem.
P, T, D, S, V = (f"{R}.{k}" for k in ("paint", "trim", "dark", "suit", "visor"))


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
    suit_trunk(m, S)
    front, rear = panel(), panel(True)
    both = lambda pts: pts + [(-x, z) for x, z in pts[::-1] if x]
    first = len(m.verts)
    # One smooth chest plate with a V neck and a point towards each armpit, then
    # a pinched belly plate with a tail over each hip.
    m.cut(front, both([(0, 18.55), (0.50, 19.50), (1.02, 20.55), (1.66, 20.55), (1.86, 19.85), (1.98, 19.35), (2.50, 19.00), (2.26, 18.30), (2.14, 17.45), (1.50, 16.78), (0.50, 16.55), (0, 16.70)]), P, 0.26, step=0.6, edge=0.07, dome=0.03)
    m.cut(front, both([(0, 16.42), (0.50, 16.28), (1.42, 16.50), (1.30, 15.50), (1.62, 14.45), (1.20, 13.85), (0.62, 14.45), (0, 14.70)]), P, 0.26, step=0.6, edge=0.07, dome=0.03)
    # Lozenges down the spine, which bend one over the other.
    for z in (19.55, 18.25, 16.95, 15.65):
        m.cut(rear, both([(0, z + 0.60), (0.42, z + 0.28), (0.52, z - 0.15), (0, z - 0.60)]), P, 0.26, step=0.6, edge=0.07, dome=0.04)
    m.cut(rear, both([(0, 14.95), (1.05, 15.40), (1.62, 14.85), (0.95, 14.05), (0, 13.85)]), P, 0.24, step=0.6, edge=0.07, dome=0.04)
    for s in ("l", "r"):
        m.on(s)
        # Raised folds: collar to sternum, armpit star, belly to tail.
        m.cut(front, [(0.10, 18.45), (0.60, 19.45), (1.14, 20.45), (1.52, 20.45), (1.00, 19.25), (0.34, 17.20)], P, 0.36, step=0.6, edge=0.07, dome=0.05)
        m.cut(front, [(1.12, 18.85), (1.52, 19.25), (2.38, 18.98), (1.90, 18.50), (1.74, 17.60), (1.30, 18.15)], P, 0.34, step=0.6, edge=0.07, dome=0.04)
        m.cut(front, [(0.16, 16.10), (0.52, 15.95), (1.02, 15.10), (1.36, 14.25), (0.72, 14.70), (0.26, 15.05)], P, 0.36, step=0.6, edge=0.07, dome=0.05)
        # Two ribs on the flank, and the shoulder blade behind.
        m.shell(skin, (66, 116, 8), lambda s: 17.75 + 0.45 * s, lambda s: 18.55 + 0.35 * s, P, 0.18, 5)
        m.shell(skin, (62, 122, 8), lambda s: 16.35 + 0.55 * s, lambda s: 17.10 + 0.55 * s, P, 0.18, 5)
        m.cut(rear, [(0.52, 20.45), (1.50, 20.55), (1.98, 19.70), (2.46, 18.85), (2.10, 17.75), (1.40, 16.60), (0.66, 16.15), (0.72, 17.40), (0.64, 18.60), (0.52, 19.30)], P, 0.26, step=0.6, edge=0.08, dome=0.04)
    flex(m, first)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        # Collar lobe, a saddle over the shoulder that stands off the neck.
        path = [(1.38, -1.52, 20.0), (1.74, -1.30, 20.82), (1.98, -0.66, 21.22), (2.04, 0.25, 21.30), (1.94, 0.95, 21.0), (1.62, 1.48, 20.1)]
        m.tube([curve([(i / 5, *p) for i, p in enumerate(path)], j / 11) for j in range(12)], lambda t: 0.22 + 0.28 * sin(pi * t) ** 0.8, P, sides=12,
               shape=lambda t, a: (abs(1.25 * cos(a)) ** 3 + abs(sin(a)) ** 3) ** (-1 / 3) * 1.15)
        # Silver bars beside the V, one on the plate and one on the neck.
        m.hose([front(0.62, 18.70, 0.56), front(0.94, 19.55, 0.62), front(1.28, 20.35, 0.54)], 0.10, T, 8)
        m.hose([front(0.18, 19.05, 0.08), front(0.52, 19.95, 0.12), front(0.86, 20.85, 0.14)], 0.09, T, 8)
        # Two silver pipes from the breast round the waist to the hip.
        for i, (x, z) in enumerate(((0.72, 17.15), (1.22, 17.30))):
            g = 13 * i
            m.hose([front(x, z, 0.30), front(x + 0.12, z - 0.55, 0.36), skin(46 + g, 15.95, 0.32), skin(60 + g, 15.05, 0.34), skin(64 + g, 14.4, 0.32), skin(62 + g, 13.75, 0.26)], 0.095, T, 11, 6, weight=lambda t, z=z: trunk_weight(lerp(z, 13.75, t)))
        # A matching pipe behind, where the sprites show a bright waist.
        m.hose([rear(0.75, 17.2, 0.28), rear(1.2, 16.6, 0.30), skin(118, 15.6, 0.28), skin(112, 14.1, 0.28)], 0.095, T, 10, 7, weight=lambda t: trunk_weight(lerp(17.2, 14.1, t)))
    return m.deepen(DEPTH).object(arm)


def legs(arm):
    m = Armour("legs").on("l").rigid("hips")
    suit_hips(m, S)
    # Lobed codpiece with a centre fold, and a plate behind.
    half = [(0.46, 14.20), (0.58, 13.70), (0.92, 13.62), (0.86, 13.18), (0.54, 12.98), (0.56, 12.6), (0.30, 11.95)]
    m.cut(panel(), [(0, 14.10), *half, (0, 11.8), *((-x, z) for x, z in half[::-1])], P, 0.26, step=0.55, dome=0.12)
    m.cut(panel(True), [(-0.50, 13.75), (0.50, 13.75), (0.80, 13.3), (0.40, 12.6), (0, 12.35), (-0.40, 12.6), (-0.80, 13.3)], P, 0.18, step=0.6, dome=0.06)
    th, sh, ankle = THIGH, SHIN, Vector(LIMBS["foot"][1])
    size, shin = (0.023, 5.7), (0.018, 5.8)
    for s in ("l", "r"):
        m.on(s)
        suit_leg(m, S)
        # Hip guard in two leaves with a slit between them, and a rib from each
        # towards the knee. The suit shows in the window over the thigh.
        m.rigid("thigh")
        m.cut(th, [(-30, 0.12), (-8, 0.04), (22, -0.02), (46, 0.0), (50, 0.14), (46, 0.34), (18, 0.40), (-6, 0.37), (-26, 0.40), (-42, 0.28)], P, 0.28, size, 0.6, edge=0.08, dome=0.03)
        m.cut(th, [(58, 0.0), (84, -0.05), (112, 0.03), (122, 0.22), (112, 0.42), (84, 0.38), (56, 0.42), (60, 0.14)], P, 0.28, size, 0.6, edge=0.08, dome=0.03)
        m.cut(th, [(-52, 0.38), (-30, 0.46), (-26, 0.78), (-54, 0.78)], P, 0.24, size, 0.6, edge=0.07, dome=0.03)
        m.cut(th, [(30, 0.46), (52, 0.40), (80, 0.46), (112, 0.48), (120, 0.76), (30, 0.78), (18, 0.64)], P, 0.24, size, 0.6, edge=0.07, dome=0.03)
        m.cut(th, [(136, 0.06), (180, 0.02), (222, 0.08), (236, 0.24), (222, 0.42), (180, 0.46), (144, 0.42), (130, 0.24)], P, 0.22, size, 0.6, edge=0.08, dome=0.03)
        m.cut(th, [(136, 0.51), (180, 0.55), (226, 0.51), (222, 0.82), (180, 0.76), (138, 0.82)], P, 0.20, size, 0.6, edge=0.07, dome=0.03)
        # Bent silver pipes on the hip guard.
        for u in (14, 74):
            m.hose([th(u + 10, 0.05, 0.32), th(u + 2, 0.22, 0.42), th(u - 4, 0.36, 0.40), th(u + 6, 0.52, 0.36), th(u + 22, 0.68, 0.30)], 0.09, T, 9)
        # Knee cup and greave, open behind the knee. They share the bend, so
        # the knee stays covered when he kneels.
        first = len(m.verts)
        turn = lambda u: abs((u + 180) % 360 - 180)
        m.shell(th, (-84, 96, 15), lambda s: 0.86 - 0.12 * (1 - abs(2 * s - 1)) ** 1.2, lambda s: 0.98 + 0.03 * sin(pi * s), P, 0.32, 5, bulge=0.06)
        m.cut(sh, [(0, -0.05), (22, 0.04), (36, 0.10), (66, 0.00), (100, 0.10), (104, 0.42), (72, 0.60), (34, 0.50), (0, 0.66), (-32, 0.50), (-66, 0.60), (-96, 0.42), (-92, 0.10), (-60, 0.0), (-34, 0.10), (-20, 0.04)], P, 0.28, shin, 0.6, edge=0.08, dome=0.03)
        m.cut(sh, [(-48, 0.36), (-24, 0.18), (0, 0.04), (26, 0.18), (50, 0.36), (42, 0.48), (18, 0.42), (0, 0.54), (-16, 0.42), (-40, 0.48)], P, 0.42, shin, 0.6, edge=0.07, dome=0.03)
        flex_knee(m, first, 2.4)
        # Calf plate.
        m.rigid("shin")
        m.cut(sh, [(116, 0.14), (180, 0.18), (244, 0.14), (252, 0.44), (214, 0.64), (180, 0.56), (146, 0.64), (110, 0.44)], P, 0.24, shin, 0.6, edge=0.07, dome=0.03)
        # Double silver loops that hang below the greave.
        for u in (50, 108):
            for g in (0, 11):
                m.hose([sh(u - 14 + g, 0.44, 0.28), sh(u - 12 + g, 0.58, 0.30), sh(u + 6 + g, 0.66, 0.22), sh(u + 12 + g, 0.78 + g * 0.004, 0.10)], 0.08, T, 7, 5)
        # Corded ankle and a long soft foot.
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
    return m.deepen(DEPTH).object(arm)


def sleeve(side):
    def make(arm):
        m = Armour("left_arm" if side == "l" else "right_arm").on(side)
        suit_sleeve(m, S)
        up, fo = UPPER, FORE
        size = (0.021, 3.9)
        # Upper arm shield: a leaf that rises past the shoulder, on two clips.
        m.rigid("upperarm")
        m.cut(up, [(96, -0.44), (126, -0.22), (150, 0.10), (160, 0.45), (146, 0.78), (110, 0.92), (66, 0.88), (34, 0.74), (24, 0.50), (36, 0.18), (60, -0.14), (80, -0.36)], P, 0.18, size, 0.6, dome=0.07, under=0.03, closed=True)
        m.shell(up, (-34, 30, 7), 0.62, 0.78, P, 0.16, 4)
        m.shell(up, (152, 236, 8), 0.58, 0.78, P, 0.16, 4)
        m.hose([up(38, 0.02, 0.30), up(34, 0.28, 0.32), up(34, 0.52, 0.32), up(44, 0.76, 0.30)], 0.09, T, 8)
        # Forearm shield: a second leaf, pointed behind the elbow, on two cuffs.
        # The UFOpaedia shows a long point on the left arm only. On the right it
        # would also go into the floor when he aims lying down.
        m.rigid("forearm")
        m.cut(fo, [(112, -0.60 if side == "l" else -0.22), (138, -0.12), (160, 0.22), (156, 0.62), (130, 0.90), (100, 1.00), (72, 0.88), (54, 0.62), (56, 0.24), (82, -0.12)], P, 0.18, (0.018, 3.3), 0.6, dome=0.07, under=0.03, closed=True)
        for lo, hi in ((0.20, 0.42), (0.70, 0.88)):
            m.shell(fo, (-70, 62, 9), lambda s: lo + 0.04 * sin(pi * s), hi, P, 0.18, 4)
            m.shell(fo, (150, 270, 9), lo, hi, P, 0.18, 4)
        glove(m, S)
        return m.deepen(DEPTH).object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    parts = [f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))]
    bake(parts, 1024, occlusion=1.6)
    levels(parts)
    sockets(arm)
    # The long point behind the left elbow would go through the floor.
    settle(arm, (TURNS[:2], TURNS, padded))


TURNS = ["upperarm_l", "forearm_l", "hand_l"]
build.finish = keep(TURNS)
USES = ["bodysuit_parts.py", "floor_parts.py", "humanoid_clips.py", "humanoid_parts.py", "level_parts.py", "suit_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "turns": TURNS,
                      "covers": [f"AEQUIPMENTTYPE_X-COM_{x}" for x in ("BODY_SHIELD", "HEAD_SHIELD", "LEFT_ARM_SHIELD", "RIGHT_ARM_SHIELD", "LEG_SHIELDS")],
                      "inferred": ["back plate outline and rear waist pipes, seen only at sprite size", "back of the thighs and greaves", "inner faces of the arms"]})}
