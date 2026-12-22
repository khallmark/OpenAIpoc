"""Android: one robot body with four heads. The unit sprites (robot- with robo1-
to robo4-) give the body and every outline; the agent portraits (photos 70
to 73) show the heads and the pleated shoulders in detail."""

from faction_parts import *

# Wide chest, wasp waist, narrow hips.
SHELL = [(12.2, 1.5, 1.3, 0.1), (13.2, 1.85, 1.55, 0.1), (14.2, 1.80, 1.5, 0.08), (15.2, 1.32, 1.2, 0.05), (16.2, 1.28, 1.15, -0.02), (17.2, 1.75, 1.45, -0.1), (18.4, 2.45, 1.85, -0.18), (19.5, 2.75, 1.9, -0.1),
         (20.3, 2.45, 1.6, 0.05), (20.8, 1.5, 1.3, 0.12), (21.3, 1.1, 1.12, 0.1)]
ARM_ = [(0.0, 0.82), (0.10, 0.84), (0.26, 0.74), (0.42, 0.50), (0.50, 0.52), (0.60, 0.68), (0.74, 0.70), (0.90, 0.50), (1.0, 0.42)]
LEG_ = [(-0.09, 0.5), (-0.06, 0.85), (0.0, 1.10), (0.08, 1.22), (0.20, 1.22), (0.34, 1.06), (0.45, 0.80), (0.50, 0.76), (0.58, 0.98), (0.70, 1.02), (0.86, 0.72), (1.0, 0.62)]


def body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, SHELL, M.joint, 13.0, 21.1, bumps=[(14, 16.4, 9, 0.3, 0.05), (14, 15.7, 9, 0.3, 0.05)])
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        # Breast plates meet in the middle and sweep up to the shoulder.
        m.shell(skin, (2, 88, 14), lambda s: 17.35 + 1.0 * s ** 1.5, lambda s: 20.2 - 0.25 * sin(pi * s), M.plate, 0.26, 9, bulge=0.20)
        m.shell(skin, (92, 178, 13), lambda s: 18.2 - 0.9 * s, 20.25, M.plate, 0.24, 8, bulge=0.14)
        for u, z in ((74, 19.75), (66, 18.55), (110, 19.75), (165, 19.75)):
            m.ball(skin(u, z, 0.36), 0.12, M.plate, sides=6, rings=4)
        # Ribs of the bare waist.
        m.rigid("spine")
        for k in range(3):
            m.shell(skin, (3, 34, 6), 15.05 + 0.72 * k, 15.70 + 0.72 * k, M.plate, 0.20, 4, bulge=0.08)
            m.shell(skin, (44, 88, 7), 15.25 + 0.66 * k, 15.62 + 0.66 * k, M.panel, 0.14, 4)
        # Pleated shoulder: five upright flutes, shrinking to a thin tip.
        m.rigid("clavicle")
        for k in range(6):
            t = k / 5
            x = lerp(2.15, 4.95, t)
            keep = turned(m, (x, 0.02 - 0.1 * t, lerp(20.62, 20.36, t)), y=lerp(-6, 16, t))
            tall, deep = lerp(0.98, 0.26, t ** 0.85), lerp(1.55, 0.62, t)
            rows = []
            for i in range(17):
                a = pi * i / 16
                y, z = -deep * cos(a), tall * sin(a) ** 0.6
                rows.append([m.v(p) for p in ((-0.34, y * 0.96, -0.42), (-0.34, y * 0.96, z * 0.88), (0.0, y, z), (0.36, y * 0.96, z * 0.84), (0.36, y * 0.96, -0.42))])
            m.grid(rows, M.plate, wrap=True)
            m.f(rows[0][::-1], M.plate, False)
            m.f(rows[-1], M.plate, False)
            m.xf = keep
        keep = turned(m, (3.45, -0.02, 20.22), y=6)
        m.box((-1.45, -1.05, -0.32), (1.95, 1.05, 0.10), M.plate, 0.14, taper=lambda p: (p.x, p.y * lerp(1, 0.45, max(0, p.x) / 1.95), p.z))
        m.xf = keep
    m.on("l").rigid("chest")
    m.shell(skin, (172, 188, 5), 15.6, 20.3, M.plate, 0.36, 9)
    m.rigid("hips")
    # The back view shows a bright bar across the hips.
    band(m, skin, 13.75, 14.55, 0.22, M.plate, 26)
    m.shell(skin, (138, 222, 11), 13.35, 14.75, M.plate, 0.42, 5)
    band(m, skin, 20.75, 21.25, 0.18, M.plate, 20, weight=trunk_weight)
    return m.object(arm)


def legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, SHELL, M.joint, 14.6, sides=22)
    skin = torso(SHELL)
    m.shell(skin, (-26, 26, 8), lambda s: 12.0 + 1.1 * abs(2 * s - 1) ** 1.4, 13.9, M.plate, 0.26, 6)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", LEG_, M.joint, "hips", 28, 14, gait(0, 0.14), (0, 0.97))
        th, sh = along("thigh", "shin", LEG_, gait(0, 0.14))
        m.rigid("thigh")
        # The sprite is gold from behind and at the flanks, dark red in front.
        m.shell(th, (-52, 58, 10), lambda s: 0.06 + 0.10 * abs(2 * s - 1), lambda s: 0.80 - 0.12 * abs(2 * s - 1), M.panel, 0.20, 8, bulge=0.08)
        m.shell(th, (62, 118, 8), lambda s: 0.10 + 0.10 * abs(2 * s - 1), lambda s: 0.86 - 0.12 * abs(2 * s - 1), M.plate, 0.26, 7, bulge=0.05)
        m.shell(th, (124, 236, 10), lambda s: 0.08 + 0.08 * abs(2 * s - 1), lambda s: 0.78 - 0.10 * abs(2 * s - 1), M.plate, 0.22, 7, bulge=0.08)
        m.rigid("shin")
        knee = Vector(LIMBS["shin"][1])
        m.lathe([(-0.92, 0.0), (-0.92, 0.42), (-0.80, 0.54), (0.80, 0.54), (0.92, 0.42), (0.92, 0.0)], M.joint, axis="x", at=knee, sides=14, caps=False)
        kn = around(knee + Vector((0, 0, 0.85)), knee + Vector((0.02, 0.05, -0.95)), lambda u, v: 0.78 + 0.10 * sin(pi * v))
        m.shell(kn, (-60, 60, 9), lambda s: 0.08 + 0.2 * abs(2 * s - 1), lambda s: 0.94 - 0.2 * abs(2 * s - 1), M.plate, 0.22, 6, bulge=0.08)
        m.shell(sh, (-50, 50, 9), lambda s: 0.20 + 0.06 * abs(2 * s - 1), 0.86, M.panel, 0.18, 8, bulge=0.06)
        m.shell(sh, (56, 106, 7), 0.22, 0.80, M.plate, 0.22, 6, bulge=0.05)
        m.disc(knee + Vector((0.80, 0.02, 0)), (1, 0, 0), 0.46, M.plate, high=0.18, sides=12)
        m.shell(sh, (114, 246, 10), lambda s: 0.12 + 0.06 * abs(2 * s - 1), 0.72, M.plate, 0.24, 7, bulge=0.12)
        band(m, sh, 0.86, 1.06, 0.26, M.joint, 16)
        boot(m, M.plate, M.joint, 1.06, -2.95, None, 1.05, heel=1.5, x0=1.82)
    return m.object(arm)


def arm_(side):
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, ARM_, M.joint, M.joint, (0.85, 0.95, 0.9), knuckle=M.plate)
        up, fo = along("upperarm", "forearm", ARM_)
        elbow = Vector(LIMBS["forearm"][1])
        m.rigid("upperarm")
        m.shell(up, (-10, 190, 13), lambda s: 0.14 + 0.05 * abs(2 * s - 1), lambda s: 0.76 - 0.08 * abs(2 * s - 1), M.plate, 0.18, 7, bulge=0.06)
        m.rigid("forearm")
        m.lathe([(-0.56, 0.0), (-0.56, 0.32), (-0.46, 0.42), (0.46, 0.42), (0.56, 0.32), (0.56, 0.0)], M.plate, axis="x", at=elbow, sides=12, caps=False)
        m.disc(elbow + Vector((0.52, 0, 0)), (1, 0, 0), 0.34, M.panel, high=0.14, sides=10)
        m.shell(fo, (-50, 230, 15), lambda s: 0.16 + 0.05 * abs(2 * s - 1), 0.90, M.plate, 0.18, 8, bulge=0.06)
        band(m, fo, 0.88, 0.99, 0.12, M.plate, 14)
        return m.object(arm)
    return make


# -------------------------------------------------------------------- heads


def ribs(m, mat, xs, top, y0, y1, z0, wide=0.13):
    """Fins running front to back over a crown; top(x, y) is their height."""
    for x in xs:
        ys = [lerp(y0, y1, k / 10) for k in range(11)]
        m.prism([(y0, z0), *[(y, top(x, y)) for y in ys], (y1, z0)], x - wide, x + wide, mat, bevel=0.05)


def mask(m, M):
    """Portrait 70: smooth helm, three crown fins, slit eyes, plated jaw."""
    helm = torso([(21.7, 0.62, 0.70, 0.1), (22.2, 0.98, 1.20, 0.0), (22.9, 1.22, 1.46, 0.02), (23.7, 1.40, 1.55, 0.1), (24.4, 1.46, 1.58, 0.15), (25.2, 1.34, 1.48, 0.18), (25.8, 0.98, 1.1, 0.18), (26.15, 0.5, 0.6, 0.18), (26.28, 0.05, 0.05, 0.18)])
    skin = carve(helm, (0, 24.10, 40, 0.12, -0.18), (52, 23.2, 14, 0.7, 0.10))
    rows = strip(m, skin, FACE_U, [21.75, 22.1, 22.5, 22.9, 23.3, 23.6, 23.85, 24.0, 24.1, 24.2, 24.35, 24.6, 24.9, 25.3, 25.7, 26.0, 26.2, 26.27], M.plate)
    m.cap(rows[0], M.plate, flip=True)
    m.cap(rows[-1], M.plate)
    m.shell(helm, (-34, 34, 10), 24.02, 24.18, M.eye, 0.02, 4, under=-0.2)
    m.shell(helm, (-60, 60, 14), lambda s: 24.24 - 0.10 * abs(2 * s - 1), lambda s: 24.62 + 0.1 * (1 - abs(2 * s - 1)), M.plate, 0.20, 5)
    # The face plate narrows from the eyes to the chin.
    m.shell(helm, (-21, 21, 9), lambda s: 22.35, 23.95, M.plate, 0.20, 7, bulge=0.12)
    m.shell(helm, (-13, 13, 6), 22.0, 22.32, M.plate, 0.16, 4)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.shell(helm, (27, 74, 9), lambda s: 22.45 + 0.55 * s, lambda s: 23.7 + 0.2 * s, M.plate, 0.18, 6)
        m.disc((1.38, 0.2, 24.05), (1, 0, 0), 0.50, M.plate, high=0.18)
    m.on("l").rigid("head")
    ribs(m, M.plate, (-0.42, 0, 0.42), lambda x, y: 24.6 + 1.82 * math.sqrt(max(0, 1 - ((y - 0.18) / 1.64) ** 2)) - 0.35 * abs(x), -1.2, 1.45, 24.7)


def crest(m, M):
    """Portrait 71: narrow face, side-mounted eyes, a fluted fan on top."""
    skull = torso([(21.7, 0.70, 0.75, 0.15), (22.1, 1.0, 1.05, 0.15), (22.8, 1.15, 1.15, 0.2), (23.4, 1.08, 1.12, 0.25), (24.2, 0.98, 1.05, 0.3), (25.0, 0.95, 0.95, 0.35), (25.6, 0.7, 0.7, 0.35), (25.8, 0.05, 0.05, 0.35)])
    rows = strip(m, skull, FACE_U, [21.75, 22.1, 22.5, 22.9, 23.3, 23.7, 24.1, 24.5, 24.9, 25.3, 25.6, 25.78], M.plate)
    m.cap(rows[0], M.plate, flip=True)
    m.cap(rows[-1], M.plate)
    m.prism([(-0.55, 25.0), (-0.95, 24.3), (-1.22, 23.5), (-0.75, 23.3)], -0.26, 0.26, M.plate, bevel=0.07)
    # Round, half-open mouth.
    m.lathe([(-1.10, 0.0), (-1.10, 0.24), (-1.28, 0.30), (-1.26, 0.46), (-0.5, 0.60)], M.plate, at=(0, 0, 22.88), sides=14, caps=False, flow=1)
    m.box((-0.24, -1.20, 22.84), (0.24, -1.0, 22.92), M.plate, 0.02)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.ball((1.10, -0.20, 24.30), (0.44, 0.50, 0.50), M.eye, sides=12, rings=8)
        m.shell(skull, (40, 112, 8), 22.25, lambda s: 23.6 - 0.2 * abs(2 * s - 1), M.plate, 0.28, 6, bulge=0.06)
    m.on("l").rigid("head")
    for k in range(-3, 4):
        t = abs(k) / 3
        # Flutes touch at the brow and spread like a hand fan.
        keep = turned(m, (0.27 * k, 0.35, 24.75), y=5.5 * k)
        m.box((-0.17, -0.82 + 0.15 * t, -0.55 + 0.2 * t), (0.17, 0.75 - 0.15 * t, 1.72 - 0.28 * t), M.plate, 0.07, taper=lambda p: (p.x * (0.85 if p.z < 0 else 1.35), p.y * (1.0 if p.z < 0 else 0.8), p.z))
        m.xf = keep


def hood(m, M):
    """Portrait 72: a tent-shaped cowl round a globe visor."""
    def cowl(u, v, d=0.0):
        t = math.radians(u)
        wide, deep = 2.80 * (1 - v ** 1.5) ** 0.9 + 0.12, 1.80 * (1 - v ** 2.6) ** 0.6 + 0.12
        flat = abs(sin(t)) ** 1.25 * (1 if sin(t) >= 0 else -1)
        return Vector(((wide + d) * flat, 0.05 - (deep + d) * cos(t), 22.75 + 3.95 * v + 0.35 * d - 0.45 * (1 - v) * abs(sin(t)) ** 3))
    us = [360 * i / 32 for i in range(32)]
    rows = [[m.v(cowl(u, v)) for u in us] for v in (0, 0.03, 0.10, 0.2, 0.32, 0.45, 0.58, 0.70, 0.81, 0.90, 0.96, 0.995)]
    m.grid(rows, M.plate, wrap=True)
    m.cap(rows[0], M.plate, flip=True)
    m.cap(rows[-1], M.plate, smooth=True)
    # Raised rim, then the globe with a dark band across its brow.
    ring = lambda a, r, y: Vector((r * 0.84 * cos(a), y, 24.32 + r * 0.88 * sin(a)))
    loop = [TAU * i / 26 for i in range(26)]
    m.grid([[m.v(ring(a, r, y)) for a in loop] for r, y in ((1.66, -1.10), (1.62, -1.92), (1.48, -2.10), (1.34, -2.06), (1.24, -1.40))], M.plate, wrap=True)
    m.ball((0, -1.66, 24.32), (1.12, 0.62, 1.19), M.eye, sides=20, rings=12)
    m.shell(lambda u, v, d=0.0: Vector((0, -1.66, 24.32)) + Vector(((1.12 + d) * cos(math.radians(v)) * sin(math.radians(u)), -(0.62 + d) * cos(math.radians(v)) * cos(math.radians(u)), (1.19 + d) * sin(math.radians(v)))), (-50, 50, 12), 26, 42, M.plate, 0.09, 4)
    # Chin block and the pleats at both lower corners.
    m.prism([(-1.35, 23.3), (-2.0, 23.1), (-1.85, 22.55), (-1.1, 22.5)], -0.72, 0.72, M.plate, bevel=0.10)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        for u, top in ((44, 0.20), (58, 0.26), (74, 0.30), (92, 0.28)):
            m.tube([cowl(u, v, 0.02) for v in (0.0, top * 0.35, top * 0.7, top)], lambda t: 0.17 - 0.07 * t, M.plate, sides=7)
        # The portrait's cowl has a raised edge from each corner to the peak.
        m.tube([cowl(66, v, 0.0) for v in (0.24, 0.36, 0.5, 0.64, 0.78, 0.89, 0.96, 0.99)], lambda t: 0.13 - 0.08 * t ** 3, M.plate, sides=7)
        for u, v in ((104, 0.12), (140, 0.12), (172, 0.12), (118, 0.42), (160, 0.42)):
            m.ball(cowl(u, v, 0.02), 0.10, M.plate, sides=6, rings=4)
    m.on("l").rigid("head")


def pith(m, M):
    """Portrait 73: domed helmet with a keel, over a barred face."""
    col = torso([(21.7, 0.95, 1.0, 0.05), (22.3, 1.10, 1.3, -0.1), (23.2, 1.20, 1.45, -0.05), (24.4, 1.22, 1.5, 0.0)])
    rows = strip(m, col, FACE_U, [21.75, 22.1, 22.5, 23.0, 23.5, 24.0, 24.35], M.joint)
    m.cap(rows[0], M.joint, flip=True)
    m.cap(rows[-1], M.joint)
    m.shell(col, (-9, 9, 5), 22.7, 24.3, M.plate, 0.30, 7)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        for k in range(5):
            m.shell(col, (15, 84, 9), 22.72 + 0.32 * k, 22.90 + 0.32 * k, M.plate, 0.20, 4)
    m.on("l").rigid("head")
    m.ball((0, -0.55, 22.25), (0.88, 1.02, 0.62), M.plate, sides=16, rings=8)
    dome = torso([(24.0, 2.02, 1.86, 0.15), (24.35, 2.08, 1.92, 0.15), (24.8, 1.96, 1.80, 0.15), (25.4, 1.60, 1.48, 0.15), (25.85, 1.06, 1.0, 0.15), (26.1, 0.45, 0.45, 0.15), (26.15, 0.05, 0.05, 0.15)])
    rows = [[m.v(dome(360 * i / 28, z)) for i in range(28)] for z in (24.05, 24.35, 24.7, 25.05, 25.4, 25.7, 25.92, 26.06, 26.14)]
    m.grid(rows, M.plate, wrap=True)
    m.cap(rows[0], M.plate, flip=True)
    m.cap(rows[-1], M.plate)
    band(m, dome, 24.0, 24.32, 0.16, M.plate, 28)
    for u in (35, 90, 145, 215, 270, 325):
        m.tube([dome(u, z, 0.0) for z in (24.35, 24.8, 25.3, 25.75, 26.0)], 0.07, M.plate, sides=6)
    ribs(m, M.plate, (0,), lambda x, y: 24.7 + 1.92 * math.sqrt(max(0, 1 - ((y - 0.15) / 2.0) ** 2)), -1.65, 1.95, 24.5, 0.11)


# Each pair is the best of five portrait heads scored against the sprite. Two
# are close calls: portrait 74, a wide lens band with no sprite of its own,
# comes within 0.01 of robo2, and the slit-eyed helm within 0.01 of robo4.
HEADS = {"robo1": (hood, 1.03), "robo2": (pith, 1.06), "robo3": (mask, 1.07), "robo4": (crest, 1.07)}


def head(shape, size):
    def make(arm, M):
        m = Suit("helmet").on("l")
        neck(m, M.neck, 20.3, 22.9, 0.98, 1.05)
        # Ringed neck, as every portrait shows it.
        for z in (21.35, 21.68, 22.01, 22.34):
            first = len(m.verts)
            hoop(m, [(1.02 * cos(TAU * i / 16), 0.03 + 1.09 * sin(TAU * i / 16), z) for i in range(16)], 0.13, M.neck)
            bend_with(m, first, trunk_weight)
        m.rigid("head")
        joint, first = Vector((0, 0, 22.0)), len(m.verts)
        shape(m, SimpleNamespace(plate=M.helm, joint=M.neck, eye=M.eye))
        m.verts[first:] = [joint + (v - joint) * size for v in m.verts[first:]]
        return m.object(arm)
    return make


# Gold body; the sprites give each head a metal of its own.
HELMS = {"robo2": (0x24262C, 0xB4BAC2, 0x060709), "robo3": (0x20243C, 0x8C96B4, 0x05060E), "robo4": (0x222C3E, 0x7C98A8, 0x05080E)}
EYES = {"robo1": (0x0B0A0C, 0x3A2A22), "robo2": (0x2A0804, 0xA83018), "robo3": (0x2A0804, 0xC83818), "robo4": (0x04504E, 0x3CE0D0)}


def build(name, look, shape, size):
    def make():
        M = SimpleNamespace(plate=metal(f"{name}.gold.plate", 0xC98E1A, 0xFFF0A0, 0x481604, 0.24, 0.80, etch=(3.4, 1.9)), joint=metal(f"{name}.joint.dark", 0x241412, 0x6A2A1C, 0x070303, 0.42, 0.45), panel=metal(f"{name}.panel.paint", 0x4C100E, 0x9A3418, 0x120302, 0.30, 0.45, etch=(3.0, 1.7)), eye=gloss(f"{name}.eye.visor", *EYES[look], 0.06))
        M.helm = metal(f"{name}.helm.trim", *HELMS[look], 0.24, 0.92) if look in HELMS else M.plate
        # Under a dark helmet the sprites show a black neck.
        M.neck = metal(f"{name}.neck.dark", 0x15131A, 0x4A4854, 0x050407, 0.42, 0.45) if look in HELMS else M.joint
        arm = skeleton()
        finish(arm, [f(arm, M) for f in (body, legs, head(shape, size), arm_("l"), arm_("r"))])
    return make


USES = ["humanoid_parts.py", "faction_parts.py"]
INFO = {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "covers": ["AGENTTYPE_ANDROID"],
        "inferred": ["waist ribs", "knee and elbow hinges", "hands", "soles", "back of the head"]}
MODELS = {name: (build(name, look, *HEADS[look]), {**INFO, "art": look}) for look in HEADS for name in [f"android-{look[-1]}"]}
