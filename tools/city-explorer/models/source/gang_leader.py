"""Gang leader (packs gangla to gangle): glossy red armour with raised, pointed
shoulders over a grey-teal suit, black sleeves, a red cap with a gold crest
and pale whiskers swept back past the ears."""

from faction_parts import *

R = "gang-leader"
SHELL = [(9.8, 2.2, 1.8, 0.0), (11.0, 2.55, 2.05, -0.1), (12.6, 2.75, 2.45, -0.35), (13.8, 2.75, 2.6, -0.6), (14.8, 2.55, 2.55, -0.75), (16.0, 2.35, 2.6, -0.9), (17.4, 2.55, 2.7, -0.85), (18.9, 2.85, 2.55, -0.6),
         (19.9, 2.6, 2.1, -0.35), (20.6, 1.95, 1.6, -0.05), (21.2, 1.38, 1.38, 0.0)]
SLEEVE = [(0.0, 0.94), (0.16, 0.94), (0.34, 0.88), (0.46, 0.76), (0.52, 0.72), (0.62, 0.80), (0.76, 0.76), (0.90, 0.60), (1.0, 0.54)]
LEGS = [(-0.09, 0.55), (-0.06, 1.05), (0.0, 1.28), (0.08, 1.36), (0.20, 1.34), (0.34, 1.22), (0.46, 1.06), (0.52, 1.02), (0.62, 1.20), (0.74, 1.18), (0.88, 0.98), (1.0, 0.90)]


def body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, SHELL, M.suit, 12.9, 20.9, 24)
    away = lambda s: abs(2 * s - 1)
    # Flared hem in two layers under a belt.
    wrap(m, skin, [11.6, 11.8, 12.3, 12.9, 13.5, 14.0], M.red, lift=lambda u, z: 0.18 + 0.12 * (14.0 - z), thick=0.18, weight=sway, sides=26)
    wrap(m, skin, [12.7, 12.9, 13.3, 13.8, 14.2], M.bright, lift=lambda u, z: 0.36 + 0.14 * (14.2 - z), thick=0.16, weight=sway, sides=26)
    first = len(m.verts)
    band(m, skin, 14.05, 14.75, 0.40, M.black, 24)
    m.box((-0.55, skin(0, 14.4).y - 0.60, 13.98), (0.55, skin(0, 14.4).y - 0.34, 14.82), M.gold, 0.10)
    m.box((-0.28, skin(0, 14.4).y - 0.66, 14.20), (0.28, skin(0, 14.4).y - 0.54, 14.60), M.black, 0.03)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        # Two breast plates, the brightest spots of the front view.
        m.shell(skin, (3, 62, 12), lambda q: 17.75 + 0.55 * q ** 1.4, lambda q: 19.95 - 0.3 * q, M.bright, 0.30, 9, bulge=0.26)
        # Belly in three overlapping bands that stop short of the flanks.
        for k in range(3):
            m.shell(skin, (2, 50 - 3 * k, 9), lambda q, k=k: 16.85 - 0.95 * k + 0.32 * q, lambda q, k=k: 17.72 - 0.95 * k + 0.45 * q, M.red, 0.26, 5, bulge=0.08)
        # Behind: broad shoulder-blade and loin plates.
        m.shell(skin, (108, 177, 13), lambda q: 17.9 - 0.5 * q, lambda q: 20.15 + 0.1 * sin(pi * q), M.bright, 0.30, 8, bulge=0.20)
        for k in range(2):
            m.shell(skin, (118 - 4 * k, 177, 11), lambda q, k=k: 16.25 - 1.15 * k, lambda q, k=k: 17.30 - 1.15 * k + 0.1 * (1 - q), M.red, 0.26, 5, bulge=0.08)
        # Ribbed grey flank between the plates.
        for k in range(3):
            m.shell(skin, (58, 104, 7), 15.25 + 0.82 * k, 15.86 + 0.82 * k, M.suit, 0.14, 4)
    m.on("l").rigid("chest")
    m.shell(skin, (174, 186, 5), 15.0, 20.0, M.black, 0.34, 9)
    bend_with(m, first, trunk_weight)
    band(m, skin, 20.35, 21.05, 0.20, M.black, 22, weight=trunk_weight)
    for s in ("l", "r"):
        m.on(s)
        shoulder(m, M)
    return m.object(arm)


def shoulder(m, M):
    """A wing that rises from the collarbone to a point beside the head, over
    a rounded cap. From the side the far point shows above the near one."""
    s, first = m.side, len(m.verts)
    m.rigid("clavicle")
    rows = []
    for k in range(10):
        t = k / 9
        c = Vector((lerp(1.75, 4.85, t), lerp(-0.12, 0.12, t), 20.35 + 0.30 * sin(pi * t) + 1.85 * t ** 2.2))
        deep, thick = lerp(1.75, 0.42, t ** 1.4), lerp(0.34, 0.16, t)
        rows.append([m.v(c + Vector((x * thick, y * deep, z * thick - 0.30 * abs(y) ** 2 * deep))) for x, y, z in
                     ((0.3, -1, -0.5), (0.2, -0.92, 0.5), (0, -0.5, 1), (0, 0, 1.15), (0, 0.5, 1), (0.2, 0.92, 0.5), (0.3, 1, -0.5), (0.5, 0.5, -1), (0.5, 0, -1), (0.5, -0.5, -1))])
    m.grid(rows, M.bright, wrap=True, flip=True)
    m.f(rows[0], M.red, False)
    m.f(rows[-1][::-1], M.bright, False)
    # Ribs along the wing, and gold at the point.
    for y in (-0.55, 0.0, 0.55):
        path = [Vector((lerp(1.9, 4.75, t), lerp(-0.12, 0.12, t) + y * lerp(1.75, 0.42, t ** 1.4), 20.35 + 0.30 * sin(pi * t) + 1.85 * t ** 2.2 + lerp(0.36, 0.16, t) - 0.30 * y * y * lerp(1.75, 0.42, t ** 1.4))) for t in (k / 5 for k in range(6))]
        m.tube(path, lambda t: 0.12 - 0.05 * t, M.red, sides=6)
    m.ball((4.90, 0.12, 22.22), (0.20, 0.36, 0.26), M.gold, sides=10, rings=6)
    keep = turned(m, (3.05, 0.0, 18.55), y=-4)
    m.xf = m.xf @ Matrix.Diagonal((0.80, 0.86, 0.58, 1))
    m.lathe([(-0.02, 0.0), (0.0, 1.28), (0.0, 1.52), (0.12, 1.64), (0.8, 1.70), (1.6, 1.68), (2.4, 1.52), (3.05, 1.16), (3.45, 0.68), (3.62, 0.0)], M.red, axis="z", sides=16, caps=False, squash=(1, 1.10), flow=1)
    m.xf = keep
    bend_with(m, first, lambda z: mix(f"clavicle_{s}", f"upperarm_{s}", 0.7 * smoothstep(20.3, 18.8, z)))


def legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, SHELL, M.suit, 14.3)
    shape = gait(0.12, 0.24)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", LEGS, M.suit, "hips", 24, 14, shape, (0, 0.96))
        th, sh = along("thigh", "shin", LEGS, shape)
        m.rigid("thigh")
        # Overlapping red bands wrap the front and the outside of the thigh;
        # the suit shows behind it.
        for k in range(5):
            v = 0.08 + 0.155 * k
            m.shell(th, (-78, 118, 10), lambda q, v=v: v + 0.02 * sin(pi * q), lambda q, v=v: v + 0.18 + 0.02 * sin(pi * q), M.red, 0.16 + 0.02 * (k % 2), 4, bulge=0.05)
        m.shell(th, (138, 222, 9), lambda q: 0.70 + 0.05 * abs(2 * q - 1), 0.95, M.bright, 0.18, 5, bulge=0.10)
        m.rigid("shin")
        knee = Vector(LIMBS["shin"][1])
        kn = around(knee + Vector((0, 0, 0.95)), knee + Vector((0.02, 0.08, -1.1)), lambda u, v: 1.06 + 0.10 * sin(pi * v))
        m.shell(kn, (-62, 66, 10), lambda q: 0.08 + 0.20 * abs(2 * q - 1), lambda q: 0.94 - 0.20 * abs(2 * q - 1), M.bright, 0.26, 7, bulge=0.12)
        band(m, sh, 0.20, 0.99, 0.13, M.red, 18, steps=3, edge=0.03)
        band(m, sh, 0.17, 0.27, 0.26, M.bright, 18)
        m.shell(sh, (85, 99, 5), 0.30, 0.94, M.black, 0.20, 7)
        m.shell(sh, (-24, 24, 8), lambda q: 0.30 + 0.10 * abs(2 * q - 1), 0.93, M.red, 0.26, 8, bulge=0.06)
        boot(m, M.red, M.sole, 1.12, -2.85, M.bright, 1.08, heel=1.75)
        m.rigid("foot")
        m.shell(lambda u, v, d=0.0: Vector((1.78 + (0.92 + d) * sin(math.radians(u)), -0.35 - 1.5 * v, 0.30 + (1.36 - 0.42 * v + d) * cos(math.radians(u)))), (-62, 62, 10), 0.0, 0.62, M.bright, 0.12, 5)
    return m.object(arm)


def head(arm, M):
    m = Suit("helmet").on("l")
    neck(m, M.skin, 19.9, 22.0, 1.12, 1.25, lean=0.28)
    skull = face(m, M, 0.90, (0, -0.45, -0.95), beard=0.9)
    m.rigid("head")
    # Close cap over brow and ears, open below them.
    edge = lambda u: lerp(24.72, 23.0, smoothstep(48, 120, abs((u + 180) % 360 - 180)))
    cap = lambda u, v, d=0.0: skull(u, lerp(edge(u), 26.08, v), 0.20 * (1 - v ** 6) + d) + Vector((0, 0, 0.16 * v))
    us = [360 * i / 28 for i in range(28)]
    rows = [[m.v(cap(u, v)) for u in us] for v in (0, 0.12, 0.28, 0.45, 0.62, 0.78, 0.90, 0.97, 0.995)]
    m.grid([[m.v(skull(u, edge(u), -0.25)) for u in us], rows[0]], M.cap, wrap=True)
    m.grid(rows, M.cap, wrap=True)
    m.cap(rows[-1], M.cap, smooth=True)
    m.grid([[m.v(cap(u, v, d)) for u in us] for v, d in ((0.0, -0.1), (0.01, 0.10), (0.13, 0.10), (0.14, -0.1))], M.black, wrap=True)
    # Gold crest from the brow over the crown to the nape.
    keel = [cap(0, v, 0.05) for v in (0.14, 0.35, 0.60, 0.80, 0.93)] + [cap(180, v, 0.05) for v in (0.93, 0.80, 0.60, 0.40, 0.20)]
    m.tube(keel, lambda t: 0.12 + 0.20 * sin(pi * t), M.gold, sides=8, shape=lambda t, a: 1.15 if sin(a) > 0 else 0.8)
    # Whiskers: moustache, and side locks that run back past the ears.
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.tube([skull(u, z, d) for u, z, d in ((3, 23.42, 0.16), (14, 23.34, 0.20), (26, 23.10, 0.20), (36, 22.80, 0.18))], lambda t: 0.17 - 0.08 * t, M.beard, sides=7)
        for low, long, r in ((0.0, 1.0, 0.30), (0.42, 0.86, 0.26), (-0.36, 0.72, 0.24)):
            jaw = skull(48, 22.75 + low, 0.02)
            path = [jaw, skull(76, 23.05 + low, 0.14), skull(104, 23.35 + low, 0.28), skull(122, 23.55 + low, 0.60) + Vector((0, 0.45 * long, 0.10)), skull(130, 23.75 + low, 0.80) + Vector((0, 1.05 * long, 0.38))]
            m.tube(path, lambda t, r=r: r * (0.55 + 0.75 * sin(pi * min(1, t * 1.05)) ** 0.8) * (1 - 0.55 * t), M.beard, sides=6)
    m.on("l").rigid("head")
    m.shell(skull, (-52, 52, 14), lambda q: 22.02, lambda q: 22.72 + 0.35 * abs(2 * q - 1) ** 2, M.beard, 0.20, 6, bulge=0.12)
    return m.object(arm)


def arm_(side):
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, SLEEVE, M.black, M.black, (0.9, 1.0, 0.75), knuckle=M.gold, top=0.7, rows=24, sides=12)
        up, fo = along("upperarm", "forearm", SLEEVE)
        m.rigid("upperarm")
        band(m, up, 0.36, 0.48, 0.10, M.red, 12)
        band(m, up, 0.74, 0.88, 0.09, M.black, 12)
        m.rigid("forearm")
        # Tan strap below the elbow, red one at the wrist, as in facing 1.
        band(m, fo, 0.10, 0.20, 0.15, M.strap, 12)
        band(m, fo, 0.24, 0.94, 0.10, M.black, 12, steps=4, edge=0.04)
        m.shell(fo, (30, 150, 11), 0.30, 0.78, M.red, 0.24, 7, bulge=0.06)
        band(m, fo, 0.82, 0.95, 0.17, M.red, 12)
        return m.object(arm)
    return make


def build():
    n = R
    M = SimpleNamespace(**people(n, 0xB98A6C, 0xE8C8AC), suit=cloth(f"{n}.under.suit", 0x3E4646, 0x73807E, 0x081214, 0.10), red=metal(f"{n}.plate.paint", 0x7E1A12, 0xC03A20, 0x1E0605, 0.30, 0.35), bright=metal(f"{n}.bright.paint", 0xC63410, 0xFF7A34, 0x4A0E06, 0.28, 0.35),
                        black=leather(f"{n}.leather.dark", 0x191413, 0x4E403C, rough=0.32), gold=metal(f"{n}.gold.trim", 0xB88428, 0xF8DC8C), strap=leather(f"{n}.strap.grip", 0x8E5C34, 0xD0A070, 0x24140A), cap=cloth(f"{n}.cap.suit", 0xA01008, 0xE03A20, 0x260303, 0.05),
                        beard=cloth(f"{n}.beard.claw", 0xC9A878, 0xF2E2C4, 0x4A3018, 0.16, 0.7), sole=leather(f"{n}.sole.dark", 0x100E0E, 0x35302C, rough=0.7))
    arm = skeleton()
    finish(arm, [f(arm, M) for f in (body, legs, head, arm_("l"), arm_("r"))])


USES = ["humanoid_parts.py", "faction_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "covers": ["AGENTTYPE_GANG_LEADER"],
                      "inferred": ["face", "that the pale marks beside the face are whiskers", "belt buckle", "belly bands", "knuckles", "boot soles"]})}
