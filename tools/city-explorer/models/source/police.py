"""Police and building security, who wear one uniform in two colours. The
eight-way sprites (packs polica to police and seca to sece) give every shape
and colour. The Equip picture shared by all outsiders (EQUIPPIC/GENERIC)
explains four of them: epaulettes, chest badge, knee pads and high boots."""

from faction_parts import *
from floor_parts import keep, padded, settle

TUNIC = [(12.2, 1.95, 1.6, 0.0), (13.4, 2.35, 1.85, -0.1), (14.6, 2.3, 1.75, -0.15), (16.0, 2.4, 1.85, -0.3), (17.4, 2.65, 2.0, -0.42), (18.9, 2.78, 2.05, -0.36),
         (19.9, 2.6, 1.8, -0.15), (20.6, 2.05, 1.5, 0.1), (21.1, 1.42, 1.42, 0.05), (21.9, 1.26, 1.42, -0.08)]
SLEEVE = [(0.0, 1.10), (0.12, 1.17), (0.24, 1.08), (0.36, 0.96), (0.48, 0.80), (0.60, 0.88), (0.72, 0.80), (0.90, 0.58), (1.0, 0.52)]
# Breeches balloon at the thigh and gather above the knee.
BREECHES = [(-0.09, 0.55), (-0.06, 1.05), (0.0, 1.30), (0.08, 1.38), (0.20, 1.42), (0.32, 1.38), (0.42, 1.18), (0.50, 1.0), (0.62, 1.05), (0.74, 1.04), (0.88, 0.86), (1.0, 0.80)]


def body(arm, M):
    m = Suit("body").on("l")
    guard = M.guard
    skin = trunk(m, TUNIC, M.cloth, 12.9, 20.9 if guard else 21.5, bumps=[(24, 18.6, 20, 1.1, 0.10), (150, 19.0, 26, 1.3, 0.12)])
    m.rigid("hips")
    band(m, skin, 14.25, 14.95, 0.24, M.belt)
    front = skin(0, 14.6).y
    m.box((-0.50, front - 0.36, 14.24), (0.50, front - 0.02, 14.96), M.metal, 0.08)
    m.box((-0.30, front - 0.40, 14.42), (0.30, front - 0.30, 14.78), M.belt, 0.03)
    m.box((-0.07, front - 0.46, 14.38), (0.07, front - 0.30, 14.82), M.metal, 0.02)
    for u in (52, 118, 242, 308):
        m.shell(skin, (u - 5, u + 5, 5), 14.18, 15.02, M.cloth, 0.34, 4)
    if guard:
        # From behind the belt is a broad tan pack with a bright clasp.
        m.shell(skin, (128, 232, 14), lambda s: 13.55 + 0.45 * abs(2 * s - 1) ** 2, 14.98, M.pack, 0.52, 6, bulge=0.14)
        m.shell(skin, (134, 226, 12), 14.42, 14.60, M.belt, 0.72, 4)
        m.box((-0.62, skin(180, 14.3).y + 0.60, 14.12), (-0.16, skin(180, 14.3).y + 0.84, 14.62), M.metal, 0.05)
    # Tunic skirt: a short flared hem under the belt.
    band(m, lambda u, z, d=0.0: skin(u, z, d + 0.10 * (14.4 - z)), 12.95, 14.45, 0.14, M.cloth, steps=3, edge=0.08)
    m.rigid("chest")
    # Front closure, and a yoke that catches the light front and back.
    first = len(m.verts)
    m.shell(skin, (-7, 7, 6), 15.1, 20.3, M.cloth, 0.12, 8)
    buttons(m, skin, [(0, 15.5 + 0.95 * k) for k in range(5)], M.metal, lift=0.13)
    bend_with(m, first, trunk_weight)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        m.shell(skin, (13, 62, 10), lambda s: 18.0 + 0.5 * s, lambda s: 20.0 - 0.35 * s, M.yoke, 0.15, 6, bulge=0.06)
        # Pocket with a pointed flap.
        m.shell(skin, (19, 49, 7), 16.85, 18.0, M.cloth, 0.17, 5, bulge=0.05)
        m.shell(skin, (18, 50, 7), lambda s: 17.72 - 0.22 * (1 - abs(2 * s - 1)), 18.15, M.cloth, 0.27, 4)
        buttons(m, skin, [(34, 17.70)], M.metal, 0.10, 0.26)
        # Epaulettes: a flat board from the collar to past the shoulder.
        keep = turned(m, (2.74, 0.0, 21.0), y=15)
        m.box((-0.95, -0.92, -0.16), (0.98, 0.92, 0.12), M.board, 0.10)
        m.box((-0.80, -0.62, 0.06), (0.74, 0.62, 0.22), M.board, 0.07)
        m.ball((-0.62, 0.0, 0.24), (0.15, 0.15, 0.09), M.metal, sides=8, rings=4)
        m.box((0.86, -0.98, -0.34), (1.10, 0.98, 0.14), M.trim, 0.08)
        m.xf = keep
    m.on("l").rigid("chest")
    m.shell(skin, (122, 238, 16), lambda s: 17.7 + 0.5 * abs(2 * s - 1), 20.1, M.yoke, 0.16, 6, bulge=0.05)
    # The sprites show one warm spot on the left breast.
    m.disc(skin(28, 19.05, 0.12), (0.42, -1, 0.10), 0.48, M.badge, high=0.18, sides=8, cross=M.metal)
    # Strap of the Equip picture: right shoulder to left hip, with one buckle.
    m.on("l").rigid("chest")
    path = [(lerp(-62, 58, k / 9), lerp(20.35, 15.0, k / 9)) for k in range(10)]
    ribbon(m, skin, path, 0.62, M.belt, 0.34, weight=trunk_weight)
    m.shell(skin, (-42, -24, 4), 18.75, 19.5, M.metal, 0.44, 3)
    # Pouches along the belt.
    m.rigid("hips")
    for u in ((74, 100, -74, -100) if guard else (72, 100, 150, -150, -100, -72)):
        m.shell(skin, (u - 10, u + 10, 5), 13.95, 15.0, M.belt, 0.58, 5, bulge=0.05)
    if guard:
        band(m, skin, 20.35, 21.05, 0.16, M.yoke, 22, weight=trunk_weight)
    else:
        band(m, skin, 20.85, 21.45, 0.16, M.cloth, 22, weight=trunk_weight)
        for s in ("l", "r"):
            # Pointed shirt collar, as on the older viewer's officer.
            m.on(s).rigid("chest")
            m.shell(skin, (3, 58, 9), lambda q: 20.25 + 0.75 * abs(q - 0.35), lambda q: 21.35, M.cloth, 0.30, 5)
    return m.object(arm)


def legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, TUNIC, M.breeches, 15.1)
    full = gait(0.22, 0.16)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", BREECHES, M.breeches, "hips", 30, 16, full, (0, 0.95))
        _, sh = along("thigh", "shin", BREECHES, full)
        knee = Vector(LIMBS["shin"][1])
        # A pale band right round the knee, with the pad on its front.
        m.rigid("shin")
        m.ball(knee + Vector((0, 0.05, 0.05)), (1.08, 1.12, 1.0), M.pad, sides=16, rings=8)
        if M.guard:
            for z in (0.62, -0.62):
                hoop(m, [knee + Vector((1.04 * cos(TAU * k / 14), 0.05 + 1.08 * sin(TAU * k / 14), z)) for k in range(14)], 0.13, M.edge)
        kn = around(knee + Vector((0, 0, 1.0)), knee + Vector((0.02, 0.08, -1.15)), lambda u, v: 1.06 + 0.10 * sin(pi * v))
        m.shell(kn, (-72, 72, 11), lambda s: 0.12 + 0.16 * abs(2 * s - 1), lambda s: 0.92 - 0.16 * abs(2 * s - 1), M.pad, 0.26, 7, bulge=0.12)
        # Boot shaft with a turned cuff.
        band(m, sh, 0.22, 0.99, 0.10, M.boot, 18, steps=6, edge=0.03)
        band(m, sh, 0.19, 0.31, 0.22, M.boot, 18)
        # Two straps with buckles on the outside of the calf.
        for v in (0.50, 0.80):
            band(m, sh, v, v + 0.055, 0.17, M.sole, 18)
            at = sh(78, v + 0.028, 0.15)
            m.box(at + Vector((-0.06, -0.20, -0.20)), at + Vector((0.12, 0.20, 0.20)), M.metal, 0.04)
        boot(m, M.boot, M.sole, 1.08, -2.75, M.pad, heel=1.45)
    return m.object(arm)


def cap_low(arm, M):
    """Security: a small head carried low, dark glasses and a flat work cap
    with a long peak."""
    m = Suit("helmet").on("l")
    neck(m, M.skin, 19.9, 21.9, 1.12, 1.25, lean=0.30)
    skull = face(m, M, 0.90, (0, -0.55, -1.30), eyes=False, beard=0.2)
    m.rigid("head")
    # The sprite is pale from the lip to the collar: a grey beard.
    m.shell(skull, (-66, 66, 16), lambda s: 22.05, lambda s: 22.92 + 0.75 * abs(2 * s - 1) ** 2.5, M.beard, 0.15, 6, bulge=0.10)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.tube([skull(u, z, 0.10) for u, z in ((1, 23.38), (9, 23.38), (18, 23.24), (26, 22.95))], lambda t: 0.14 - 0.06 * t, M.beard, sides=6)
    m.on("l").rigid("head")
    m.shell(skull, (-46, 46, 14), lambda s: 23.98 + 0.12 * (1 - abs(2 * s - 1)) ** 4, 24.46, M.lens, 0.16, 5)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.tube([skull(u, z, 0.10) for u, z in ((46, 24.32), (66, 24.32), (84, 24.28))], 0.055, M.lens, sides=6)
    m.on("l").rigid("head")
    # Short hair below the cap.
    m.shell(skull, (100, 260, 18), lambda s: 23.35 - 0.35 * sin(pi * s), 24.7, M.hair, 0.09, 5)
    shape = lambda u, z, d=0.0: torso([(22.7, 1.44, 1.74, -0.52), (23.3, 1.52, 1.86, -0.56), (24.1, 1.56, 1.88, -0.66), (24.7, 1.30, 1.58, -0.74), (24.95, 0.55, 0.70, -0.78)])(u, z, d)
    rows = [[m.v(shape(360 * i / 26, z)) for i in range(26)] for z in (22.85, 23.2, 23.6, 24.05, 24.4, 24.68, 24.86, 24.95)]
    m.grid(rows, M.cap, wrap=True)
    m.cap(rows[0], M.cap, flip=True)
    m.cap(rows[-1], M.cap, smooth=True)
    band(m, shape, 22.85, 23.35, 0.09, M.capband, 26)
    lip = lambda u, v, d=0.0: Vector(((1.46 + 0.12 * v) * sin(math.radians(u)), -0.55 - (1.80 + 1.05 * v * max(0, cos(math.radians(u))) ** 0.8) * cos(math.radians(u)), 23.12 - 0.34 * v + d))
    m.shell(lip, (-64, 64, 16), 0.0, 1.0, M.peak, 0.11, 6, under=-0.06)
    return m.object(arm)


def head(arm, M):
    m = Suit("helmet").on("l")
    neck(m, M.skin, wide=1.14, deep=1.3, lean=0.30)
    skull = face(m, M, 1.0, (0, -0.45, 0), beard=0.5)
    m.rigid("head")
    for s in ("l", "r"):
        m.on(s).rigid("head")
        m.tube([skull(u, z, 0.10) for u, z in ((1, 23.38), (9, 23.38), (17, 23.28), (22, 23.10))], lambda t: 0.13 - 0.06 * t, M.hair, sides=6)
    m.on("l").rigid("head")
    m.shell(skull, (100, 260, 18), lambda s: 23.35 - 0.3 * sin(pi * s), 24.9, M.hair, 0.09, 5)
    # Tall cap. Its crown rises and leans forward: from the side it stands
    # well before the brow, from behind it is narrow and high.
    brim = lambda u, z, d=0.0: torso([(24.5, 1.48, 1.86, -0.40), (26.5, 1.48, 1.86, -0.40)])(u, z, d)
    band(m, brim, 24.88, 25.42, 0.10, M.capband, 26, under=0.5)
    rows = []
    for t, rx, ry, cy, rise in [(0, 1.54, 1.90, -0.42, 0.0), (0.25, 1.66, 2.08, -0.66, 0.12), (0.55, 1.78, 2.16, -1.02, 0.36), (0.80, 1.78, 2.05, -1.28, 0.55), (0.94, 1.58, 1.80, -1.38, 0.62), (1.0, 1.20, 1.42, -1.38, 0.62)]:
        row = []
        for i in range(26):
            a = TAU * i / 26
            y = cy - ry * cos(a)
            row.append(m.v((rx * sin(a), y, lerp(25.35, 26.55, t) - rise * (y + 0.2) * 0.62)))
        rows.append(row)
    m.grid(rows, M.cap, wrap=True)
    m.cap(rows[0], M.cap, flip=True)
    m.cap(rows[-1], M.cap, smooth=True)
    # Peak over the eyes and the badge above it.
    lip = lambda u, v, d=0.0: Vector(((1.50 + 0.10 * v) * sin(math.radians(u)), -0.44 - (1.86 + 0.90 * v * cos(math.radians(u)) ** 0.8) * cos(math.radians(u)), 25.02 - 0.40 * v + d))
    m.shell(lip, (-66, 66, 16), 0.0, 1.0, M.peak, 0.12, 6, under=-0.06)
    m.disc((0, -3.06, 26.50), (0, -1, -0.38), 0.42, M.badge, high=0.20, sides=8, cross=M.metal)
    # Cord above the peak, held by a button at each temple.
    m.tube([brim(u, 25.02, 0.16) for u in range(-66, 67, 12)], 0.07, M.metal, sides=6)
    buttons(m, brim, [(-68, 25.05), (68, 25.05)], M.metal, 0.13, 0.14)
    return m.object(arm)


def arm_(side):
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, SLEEVE, M.cloth, M.glove, (1.12, 1.2, 0.95), bare=None if M.guard else M.skin)
        up, fo = along("upperarm", "forearm", SLEEVE)
        # Sleeve cuff at the elbow, then the long pale gauntlet below it.
        m.rigid("upperarm")
        band(m, up, 0.76, 0.93, 0.14, M.cuff, 16)
        m.disc(up(92, 0.36, 0.02), (1, 0, 0.10), 0.52, M.metal, high=0.12, sides=10, cross=M.belt)
        m.rigid("forearm")
        if not M.guard:
            # Bare forearm and a short glove: the sprite's hands are dark.
            band(m, fo, 0.80, 0.99, 0.12, M.glove, 14)
            return m.object(arm)
        band(m, fo, 0.10, 0.98, 0.12, M.glove, 16, steps=5, edge=0.04)
        band(m, lambda u, v, d=0.0: fo(u, v, d + 0.10 * (0.28 - v) / 0.2), 0.08, 0.28, 0.18, M.glove, 16)
        return m.object(arm)
    return make


def police():
    n = "police"
    M = SimpleNamespace(guard=False, cloth=cloth(f"{n}.tunic.suit", 0x121317, 0x363840, 0x050507), yoke=cloth(f"{n}.yoke.suit", 0x26272C, 0x62646C, 0x08080A), breeches=cloth(f"{n}.breeches.suit", 0x10248C, 0x3650D8, 0x05081E, 0.13),
                        belt=leather(f"{n}.belt.dark", 0x1A1614, 0x4A3E34), boot=leather(f"{n}.boot.grip", 0x171415, 0x574A48, rough=0.28), sole=leather(f"{n}.sole.dark", 0x100E0E, 0x35302C, rough=0.7),
                        glove=leather(f"{n}.glove.grip", 0x181414, 0x4A4240), pad=leather(f"{n}.knee.paint", 0x7C97B0, 0xC4DCEE, 0x34424E, 0.42),
                        metal=metal(f"{n}.brass.trim", 0xA8762A, 0xF0CE84), badge=metal(f"{n}.badge.paint", 0xB0501A, 0xF09A4A, rough=0.3, shine=0.6), cap=cloth(f"{n}.cap.suit", 0x17171A, 0x3C3C44, fold=0.03),
                        peak=leather(f"{n}.peak.dark", 0x0C0C0E, 0x3A3A40, rough=0.16), **people(n, 0xA97A5E, 0xD8AE90))
    M.board, M.trim, M.capband, M.cuff = M.yoke, M.metal, M.peak, M.cloth
    assemble(M, head)


def security():
    n = "security"
    M = SimpleNamespace(guard=True, cloth=cloth(f"{n}.tunic.suit", 0x0D3338, 0x25707A, 0x020A0C), yoke=cloth(f"{n}.yoke.suit", 0x1B5862, 0x3E98A8, 0x05181C), breeches=cloth(f"{n}.breeches.suit", 0x4C222A, 0x7E4450, 0x120507, 0.12),
                        belt=leather(f"{n}.belt.dark", 0x1C1614, 0x54463A), boot=leather(f"{n}.boot.grip", 0x2A2220, 0x6E5C54, rough=0.32), sole=leather(f"{n}.sole.dark", 0x100E0E, 0x35302C, rough=0.7),
                        glove=leather(f"{n}.gauntlet.grip", 0x1E1817, 0x4E423E), pad=leather(f"{n}.knee.paint", 0xA8C2D2, 0xE4F2FA, 0x4A5C64, 0.42), edge=leather(f"{n}.piping.grip", 0x0C6A5C, 0x2FA692),
                        pack=leather(f"{n}.pack.grip", 0x7A431C, 0xC08048, 0x1C0E06, 0.45), metal=metal(f"{n}.brass.trim", 0xB08A4C, 0xF6DDA6), badge=metal(f"{n}.badge.paint", 0xB0601E, 0xF0A85A, rough=0.3, shine=0.6),
                        cap=cloth(f"{n}.cap.suit", 0x2A2020, 0x5C4A46, fold=0.04), peak=leather(f"{n}.peak.dark", 0x120E0E, 0x40363A, rough=0.2), beard=cloth(f"{n}.beard.claw", 0x9C9C98, 0xD4D6D2, 0x3A3632, 0.14, 0.7), lens=gloss(f"{n}.lens.visor", 0x0A3A40, 0x1E7A80), **people(n, 0xA0683E, 0xD09A6C))
    M.board, M.trim, M.capband, M.cuff = M.yoke, M.cloth, M.peak, M.pack
    assemble(M, cap_low)


def assemble(M, top):
    arm = skeleton()
    finish(arm, [f(arm, M) for f in (body, legs, top, arm_("l"), arm_("r"))])
    # The knee pad is thick, so the knee on the ground is higher.
    settle(arm, (TURNS[:2], TURNS, padded))


TURNS = ["thigh_l", "shin_l", "foot_l"]
police.finish = security.finish = keep(TURNS)
USES = ["humanoid_parts.py", "humanoid_clips.py", "faction_parts.py", "floor_parts.py"]
INFO = {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "turns": TURNS}
MODELS = {"police": (police, {**INFO, "covers": ["AGENTTYPE_POLICE"], "inferred": ["face", "belt buckle", "pockets, buttons and pouches", "arm patches", "cap badge", "boot straps and soles"]}),
          "security": (security, {**INFO, "covers": ["AGENTTYPE_BUILDING_SECURITY", "AGENTTYPE_CHIEF_OF_POLICE"], "inferred": ["face", "glasses", "belt buckle", "pockets, buttons and pouches", "arm patches", "boot straps and soles"]})}
