"""Cultist and Cult Leader. No plate or portrait shows either, so the eight-way
sprites (packs culta to culte and cultla to cultle) give every shape and
colour: a tall green hood over an orange-red face, and a leader with the
largest shoulders of any human and a wide horned bar behind the head."""

from faction_parts import *

# (z, half width, half depth, centre y)
ROBE = [(9.8, 2.2, 1.7, -0.1), (11.0, 2.55, 1.95, -0.2), (12.6, 2.72, 2.1, -0.35), (13.8, 2.6, 2.05, -0.4), (14.8, 2.2, 1.85, -0.4), (16.0, 2.15, 1.8, -0.4), (17.4, 2.45, 1.95, -0.4), (18.9, 2.7, 2.0, -0.35),
        (19.9, 2.5, 1.75, -0.2), (20.6, 1.9, 1.5, -0.05), (21.2, 1.35, 1.35, -0.05)]
CUIRASS = [(9.8, 2.4, 1.9, -0.3), (11.0, 2.75, 2.2, -0.45), (12.6, 2.85, 2.45, -0.6), (13.8, 2.8, 2.45, -0.7), (14.8, 2.7, 2.35, -0.75), (16.0, 2.7, 2.35, -0.7), (17.4, 2.8, 2.4, -0.65), (18.9, 2.95, 2.3, -0.5),
           (19.9, 2.7, 1.95, -0.25), (20.6, 2.0, 1.6, -0.05), (21.3, 1.4, 1.4, 0.0)]
SLEEVE = [(0.0, 1.0), (0.16, 1.02), (0.34, 0.94), (0.46, 0.80), (0.52, 0.72), (0.62, 0.74), (0.78, 0.68), (0.92, 0.54), (1.0, 0.50)]
TROUSERS = [(-0.09, 0.55), (-0.06, 1.02), (0.0, 1.24), (0.08, 1.30), (0.20, 1.26), (0.34, 1.12), (0.46, 1.0), (0.52, 0.98), (0.62, 1.10), (0.74, 1.06), (0.88, 0.80), (1.0, 0.74)]


def cultist_body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, ROBE, M.shirt, 14.2, 21.0)
    # Full trunks under a wide sash.
    puff = lambda u, z: 0.18 + 0.16 * smoothstep(12.6, 10.6, z) + 0.07 * sin(math.radians(u) * 13) * smoothstep(14.4, 12.6, z)
    wrap(m, skin, [10.4, 10.7, 11.5, 12.3, 13.1, 13.9, 14.6], M.robe, lift=puff, thick=0.18, weight=sway, sides=39)
    m.rigid("hips")
    first = len(m.verts)
    band(m, skin, 14.15, 14.95, 0.34, M.sash, 30)
    band(m, skin, 14.42, 14.68, 0.42, M.trim, 30)
    bend_with(m, first, trunk_weight)
    m.disc(skin(0, 14.55, 0.36), (0, -1, 0), 0.46, M.trim, high=0.16, cross=M.sash)
    # Shirt front: quilted rows down to the sash, brightest at the collar.
    first = len(m.verts)
    for k in range(4):
        m.shell(skin, (-50 + 4 * k, 50 - 4 * k, 12), 15.05 + 0.88 * k, 15.86 + 0.88 * k, M.shirt, 0.15, 4, bulge=0.07)
    # The hood runs out over the chest in a pointed green bib, front and back.
    m.shell(skin, (-46, 46, 13), lambda s: 20.35 - 2.5 * (1 - abs(2 * s - 1)) ** 1.1, 21.0, M.robe, 0.24, 7)
    m.shell(skin, (140, 220, 11), lambda s: 20.35 - 1.5 * (1 - abs(2 * s - 1)) ** 1.1, 21.0, M.robe, 0.22, 6)
    bend_with(m, first, trunk_weight)
    for s in ("l", "r"):
        m.on(s)
        pad(m, (2.98, -0.38, 17.95), (1.0, 1.24, 0.86), M.plate)
        shoulder_trim(m, (2.98, -0.38, 17.95), (1.0, 1.24, 0.86), M.edge, M.trim)
    return m.object(arm)


def shoulder_trim(m, at, size, edge, stud):
    """Rolled rim, one raised rib over the top and studs along the rim."""
    s, first = m.side, len(m.verts)
    m.rigid("clavicle")
    keep = turned(m, at, y=-5)
    m.xf = m.xf @ Matrix.Diagonal((*size, 1))
    m.tube([(1.68 * cos(TAU * k / 22), 1.84 * sin(TAU * k / 22), 0.20) for k in range(23)], 0.13, edge, sides=6, caps=False)
    arc = [(1.70, 0.8), (1.68, 1.6), (1.52, 2.4), (1.16, 3.05), (0.68, 3.45), (0.0, 3.62)]
    path = [(0, -r * 1.1, z) for r, z in arc] + [(0, r * 1.1, z) for r, z in arc[-2::-1]]
    m.tube(path, 0.12, edge, sides=6)
    for k in range(6):
        a = math.radians(-90 + 36 * k)
        m.ball((1.72 * cos(a), 1.89 * sin(a), 0.62), 0.13, stud, sides=6, rings=4)
    m.xf = keep
    bend_with(m, first, lambda z: mix(f"clavicle_{s}", f"upperarm_{s}", smoothstep(20.9, 18.9, z)))


def laced_leg(m, s, M, shape, boots):
    """Trouser leg with a dark strip laced down the front, seen in facings 0
    and 1 of both cult sprites."""
    m.on(s)
    limb(m, "thigh", "shin", TROUSERS, M.robe, "hips", 26, 14, shape, (0, 0.95))
    th, sh = along("thigh", "shin", TROUSERS, shape)
    for bone, fn, lo, hi, n in (("thigh", th, 0.42, 0.93, 4), ("shin", sh, 0.10, 0.74, 5)):
        m.rigid(bone)
        m.shell(fn, (-19, 19, 7), lo, hi, M.strap, 0.09, 7)
        for k in range(n):
            v = lerp(lo + 0.05, hi - 0.07, k / (n - 1))
            m.tube([fn(-24, v, 0.10), fn(0, v + 0.015, 0.18), fn(24, v, 0.10)], 0.075, M.sash, sides=6)
    m.rigid("shin")
    band(m, sh, 0.74, 0.99, 0.13, boots, 18, steps=3, edge=0.06)
    band(m, sh, 0.72, 0.80, 0.22, M.sash, 18)


def cultist_legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, ROBE, M.robe, 14.6)
    shape = gait(0.12, 0.14)
    for s in ("l", "r"):
        laced_leg(m, s, M, lambda v, a: shape(v, a) + 0.03 * sin(v * 58 + 2 * sin(a)) * smoothstep(0.08, 0.3, v) * smoothstep(0.56, 0.44, v), M.boot)
        boot(m, M.boot, M.sole, 1.02, -2.8, None, 0.95, heel=1.35)
    return m.object(arm)


HOOD = [(20.7, 2.55, 1.85, -0.35), (21.4, 2.55, 2.05, -0.45), (22.2, 2.15, 2.10, -0.55), (23.2, 1.95, 2.10, -0.65), (24.4, 1.86, 2.08, -0.80), (25.4, 1.66, 1.86, -0.85), (26.2, 1.22, 1.42, -0.72), (26.75, 0.66, 0.82, -0.55), (27.0, 0.10, 0.12, -0.45)]


def hood(arm, M):
    """The hood stands well above the skull; its mouth is small and low."""
    m = Suit("helmet").on("l")
    neck(m, M.skin, 20.0, 22.6, 1.12, 1.25, lean=0.25)
    face(m, M, 0.94, (0, -0.72, -0.50), beard=0.0)
    m.rigid("head")
    skin = torso(HOOD)
    gap = lambda z: 40 * math.sqrt(max(0.0, 1 - ((z - 23.15) / 1.55) ** 2)) if z > 23.15 else 40 * math.sqrt(max(0.0, 1 - ((z - 23.15) / 1.35) ** 2))
    # Folds fall from the crown and gather where the hood meets the shoulders.
    folds = lambda u, z: 0.07 * sin(math.radians(u) * 9) * smoothstep(23.6, 21.2, z) + 0.05 * sin(math.radians(u) * 4 + z * 2.2)
    zs = [20.75, 21.0, 21.4, 21.8, 21.95, 22.2, 22.6, 23.2, 23.8, 24.3, 24.55, 24.7, 25.2, 25.7, 26.2, 26.6, 26.85, 26.99]
    neckward = lambda p: mix("chest", "head", smoothstep(20.9, 22.4, p.z))
    wrap(m, skin, zs, M.robe, gap, folds, 0.20, neckward, 28)
    # Rolled lip round the mouth, and a seam over the crown.
    lip = [z for z in [21.80 + 2.90 * (1 - cos(pi * k / 12)) / 2 for k in range(13)]]
    m.rigid("head")
    m.tube([skin(gap(z), z, 0.02) for z in lip] + [skin(-gap(z), z, 0.02) for z in lip[-2:0:-1]] + [skin(gap(lip[0]), lip[0], 0.02)], 0.17, M.edge, sides=7, caps=False)
    m.tube([skin(0, z, 0.06) for z in (24.85, 25.3, 25.8, 26.3, 26.7, 26.97)] + [skin(180, z, 0.06) for z in (26.7, 26.3, 25.8, 25.2, 24.4, 23.6, 22.8)], 0.09, M.edge, sides=6)
    return m.object(arm)


def cult_arm(side):
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, SLEEVE, M.shirt, M.hand, (0.95, 1.05, 0.75), top=0.7, rows=24, sides=12)
        up, fo = along("upperarm", "forearm", SLEEVE)
        m.rigid("upperarm")
        for v in (0.36, 0.60):
            band(m, up, v, v + 0.09, 0.10, M.edge, 12)
        band(m, up, 0.84, 0.97, 0.15, M.sash, 12)
        m.rigid("forearm")
        band(m, fo, 0.10, 0.92, 0.11, M.robe, 12, steps=5, edge=0.04)
        band(m, fo, 0.84, 0.96, 0.17, M.sash, 12)
        for v in (0.34, 0.60):
            band(m, fo, v, v + 0.05, 0.16, M.strap, 12)
        return m.object(arm)
    return make


# ------------------------------------------------------------------- leader


def leader_body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, CUIRASS, M.shirt, 12.8, 21.1, 30)
    first = len(m.verts)
    # Quilting behind and at the sides, under the pale front.
    for k in range(4):
        m.shell(skin, (72, 288, 24), 14.0 + 0.95 * k, 14.88 + 0.95 * k, M.shirt, 0.16, 4)
    # Breastplate: broad at the shoulders, falling to a point on the belly.
    away = lambda s: abs(2 * s - 1)
    m.shell(skin, (-64, 64, 20), lambda s: 15.0 + 3.2 * away(s) ** 1.5, lambda s: 20.6 - 1.5 * (1 - away(s)) ** 1.6, M.plate, 0.34, 10, bulge=0.16)
    m.shell(skin, (-30, 30, 11), lambda s: 16.0 + 2.2 * away(s) ** 1.4, lambda s: 18.5 - 0.7 * (1 - away(s)) ** 1.6, M.plate, 0.56, 7, bulge=0.08)
    # Pale waist plate over a tan strap, closed behind by the bodice.
    m.shell(skin, (-80, 80, 20), 13.35, 15.0, M.plate, 0.40, 6)
    band(m, skin, 12.62, 13.34, 0.36, M.strap2, 30)
    band(m, skin, 14.90, 15.12, 0.46, M.trim, 30)
    bend_with(m, first, trunk_weight)
    m.rigid("hips")
    m.disc(skin(0, 14.18, 0.38), (0, -1, 0.05), 0.55, M.trim, high=0.20, cross=M.dark)
    m.box((-0.42, skin(0, 13.0).y - 0.54, 12.66), (0.42, skin(0, 13.0).y - 0.30, 13.30), M.trim, 0.07)
    m.rigid("chest")
    m.disc(skin(0, 17.45, 0.56), (0, -1, 0.05), 0.44, M.gem, high=0.20)
    band(m, skin, 20.45, 21.15, 0.20, M.shirt, 22, weight=trunk_weight)
    for s in ("l", "r"):
        m.on(s)
        at, size = (3.72, -0.24, 17.25), (1.40, 1.55, 1.24)
        pad(m, at, size, M.plate, low=17.6, high=20.4)
        shoulder_trim(m, at, size, M.plate, M.trim)
    return m.object(arm)


def leader_legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, CUIRASS, M.robe, 13.4)
    skin = torso(CUIRASS)
    # Short crimson skirt, split at both sides by its folds.
    pleat = lambda u, z: 0.10 + 0.08 * sin(math.radians(u) * 12) * smoothstep(12.9, 11.4, z) + 0.05 * (12.9 - z)
    wrap(m, skin, [10.7, 10.9, 11.4, 11.9, 12.4, 12.9], M.shirt, lift=pleat, thick=0.16, weight=sway, sides=39)
    shape = gait(0.12, 0.14)
    for s in ("l", "r"):
        # The left boot is black and the right one green with a pale toe.
        shoe = M.dark if s == "l" else M.boot
        laced_leg(m, s, M, shape, shoe)
        m.rigid("shin")
        knee = Vector(LIMBS["shin"][1])
        kn = around(knee + Vector((0, 0, 0.8)), knee + Vector((0.02, 0.08, -0.9)), lambda u, v: 1.02 + 0.10 * sin(pi * v))
        m.shell(kn, (-50, 50, 9), lambda q: 0.10 + 0.24 * abs(2 * q - 1), lambda q: 0.92 - 0.24 * abs(2 * q - 1), M.plate, 0.22, 6, bulge=0.10)
        boot(m, shoe, M.sole, 1.05, -2.8, M.dark if s == "l" else M.plate, 1.0, heel=1.45)
    return m.object(arm)


COWL = [(20.9, 1.30, 1.45, -0.35), (21.6, 1.42, 1.72, -0.55), (22.4, 1.62, 2.02, -0.70), (23.4, 1.78, 2.24, -0.78), (24.4, 1.80, 2.26, -0.80), (25.4, 1.58, 2.0, -0.78), (26.2, 1.08, 1.42, -0.70), (26.65, 0.50, 0.70, -0.60), (26.8, 0.06, 0.08, -0.55)]


def leader_head(arm, M):
    """Closed crimson cowl with a narrow pale mask, and the horned bar: seen
    from the front, back and sides it is a thin blade 14 units across, set
    behind the ears, with barbs along its upper edge."""
    m = Suit("helmet").on("l")
    neck(m, M.shirt, 19.9, 22.2, 1.15, 1.3, lean=0.30)
    m.rigid("head")
    skin = carve(torso(COWL), (28, 23.9, 11, 0.42, -0.24), (0, 23.6, 9, 0.8, 0.14))
    rows = strip(m, skin, [0, 7, 14, 21, 28, 35, 43, 54, 70, 90, 112, 135, 158, 180, 202, 225, 248, 270, 290, 306, 317, 325, 332, 339, 346, 353], [20.95, 21.4, 21.9, 22.4, 22.8, 23.2, 23.55, 23.8, 24.05, 24.35, 24.8, 25.3, 25.8, 26.2, 26.5, 26.7, 26.79], M.cowl)
    m.cap(rows[0], M.cowl, flip=True)
    m.cap(rows[-1], M.cowl, smooth=True)
    # Mask: a long pale strip from brow to chin with a breathing grille.
    away = lambda s: abs(2 * s - 1)
    m.shell(skin, (-15, 15, 8), lambda s: 21.75 + 0.35 * away(s), lambda s: 25.35 - 0.7 * away(s) ** 2, M.plate, 0.20, 10, bulge=0.10)
    for z in (22.35, 22.62, 22.89):
        m.shell(skin, (-8, 8, 4), z, z + 0.13, M.dark, 0.33, 4)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.shell(skin, (18, 40, 7), lambda q: 23.70 + 0.10 * q, lambda q: 24.02 + 0.22 * q, M.gem, 0.10, 4)
        m.tube([skin(u, z, 0.08) for u, z in ((16, 24.12), (24, 24.26), (33, 24.42), (44, 24.60))], lambda t: 0.13 - 0.05 * t, M.cowl, sides=6)
        # Collar of the bar round the cowl, then the blade itself.
        m.shell(skin, (62, 118, 9), 23.0, 24.6, M.trim, 0.24, 5)
        m.disc(skin(88, 23.8, 0.2), (1, 0, 0), 0.62, M.dark, high=0.26, sides=10)
        spine = lambda x: Vector((x, 0.75 + 0.10 * x, 23.90 - 0.045 * x))
        rows = []
        for k in range(13):
            t = k / 12
            c = spine(lerp(1.35, 7.0, t))
            tall, deep = lerp(1.15, 0.14, t ** 0.9), lerp(0.30, 0.07, t)
            rows.append([m.v(c + Vector((0, y * deep, z * tall))) for y, z in ((0, -0.75), (-1, -0.12), (-0.5, 0.75), (0, 1), (0.5, 0.75), (1, -0.12))])
        m.grid(rows, M.horn, wrap=True, smooth=False, flip=True)
        m.f(rows[-1][::-1], M.horn, False)
        # Four barbs lean outwards, shorter towards the tip.
        for x, h in ((2.0, 2.15), (3.2, 1.75), (4.4, 1.25), (5.6, 0.75)):
            root = spine(x)
            m.tube([root, root + Vector((0.22, 0.02, 0.45 * h)), root + Vector((0.72, 0.05, 0.80 * h)), root + Vector((1.30, 0.08, h))], lambda t: 0.24 * (1 - t) + 0.03, M.horn, sides=6)
    return m.object(arm)


# ----------------------------------------------------------------- surfaces


def shared(n):
    """Green cloth, crimson quilting and pale plates: both ranks wear them."""
    return dict(robe=cloth(f"{n}.robe.suit", 0x146C10, 0x2EB824, 0x051C04, 0.12), sash=leather(f"{n}.sash.grip", 0x8E8A84, 0xCFCBC2, 0x25211E, 0.6), strap=leather(f"{n}.strap.dark", 0x241E1C, 0x5E544C),
                plate=metal(f"{n}.shoulder.plate", 0xA6A6A2, 0xE6E8E2, 0x3A3432, 0.42, 0.35), trim=metal(f"{n}.iron.trim", 0x6A6460, 0xC2BCB4), boot=leather(f"{n}.boot.grip", 0x186012, 0x48A83A, 0x061A04, 0.36), sole=leather(f"{n}.sole.dark", 0x100E0E, 0x35302C, rough=0.7))


def cultist():
    n = "cultist"
    M = SimpleNamespace(shirt=cloth(f"{n}.shirt.suit", 0x7E1E46, 0xC0508A, 0x24060F), edge=cloth(f"{n}.edge.suit", 0x0F4E0C, 0x2C9A24, 0x041403), **shared(n), **people(n, 0xC23C0E, 0xF2702A, lips=0x5A1206, shadow=0x4A0E04))
    M.hand = skin(f"{n}.hand.skin", 0xA9805F, 0xD9B493)
    assemble(M, cultist_body, cultist_legs, hood)


def leader():
    n = "cult-leader"
    M = SimpleNamespace(shirt=cloth(f"{n}.bodice.suit", 0x5E1418, 0x942A44, 0x1C0408), edge=cloth(f"{n}.edge.suit", 0x3E0C14, 0x84203C, 0x140306), cowl=leather(f"{n}.cowl.grip", 0x66141C, 0xA43250, 0x1E0408, 0.36), strap2=leather(f"{n}.belt.grip", 0x8A5638, 0xD09A74, 0x23120A),
                        dark=leather(f"{n}.leather.dark", 0x14100F, 0x453B38, rough=0.3), horn=metal(f"{n}.horn.claw", 0x5C5652, 0xC6C2BA, 0x171210, 0.4, 0.5), gem=gloss(f"{n}.gem.visor", 0x0C6A12, 0x46E040), **shared(n))
    M.hand = M.dark
    assemble(M, leader_body, leader_legs, leader_head)


def assemble(M, body, legs, head):
    arm = skeleton()
    finish(arm, [f(arm, M) for f in (body, legs, head, cult_arm("l"), cult_arm("r"))])


USES = ["humanoid_parts.py", "faction_parts.py"]
INFO = {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid"}
MODELS = {"cultist": (cultist, {**INFO, "covers": ["AGENTTYPE_CULTIST"], "inferred": ["face", "lacing on the legs", "buckle", "shoulder studs and ribs", "boot soles"]}),
          "cult-leader": (leader, {**INFO, "covers": ["AGENTTYPE_CULT_LEADER"], "inferred": ["mask", "eyes", "barbs of the horned bar", "chest jewel", "lacing on the legs", "boot soles"]})}
