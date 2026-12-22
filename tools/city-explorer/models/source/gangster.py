"""Both gangster looks. The first (packs ganga to gange) has a bare chest in a
low-cut vest under a wide pale collar, a red headscarf and laced boots. The second (gang2a to gang2e) has a wide hat, a purple jacket crossed by
a white sash, with one pink lapel, pinstriped trousers and white shoes."""

from faction_parts import *

CHEST = [(12.2, 1.85, 1.45, 0.1), (13.4, 2.2, 1.7, 0.05), (14.6, 2.1, 1.6, 0.0), (16.0, 2.1, 1.62, -0.1), (17.4, 2.45, 1.85, -0.2), (18.9, 2.75, 1.95, -0.15),
         (19.9, 2.6, 1.7, 0.0), (20.5, 1.9, 1.4, 0.1), (21.0, 1.25, 1.2, 0.1), (21.5, 1.12, 1.15, 0.05)]
SLEEVE = [(0.0, 0.98), (0.14, 1.02), (0.30, 0.94), (0.46, 0.76), (0.60, 0.84), (0.72, 0.80), (0.90, 0.62), (1.0, 0.55)]
TROUSERS = [(-0.09, 0.55), (-0.06, 1.05), (0.0, 1.26), (0.08, 1.32), (0.20, 1.30), (0.34, 1.22), (0.46, 1.16), (0.52, 1.14), (0.62, 1.16), (0.74, 1.12), (0.88, 1.0), (1.0, 0.92)]


def body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, CHEST, M.skin, 13.3, 21.3, bumps=[(30, 18.75, 20, 0.85, 0.24), (0, 18.6, 7, 1.2, -0.10), (12, 16.6, 8, 0.35, 0.05), (12, 15.8, 8, 0.35, 0.05), (0, 20.5, 16, 0.25, -0.08)])
    m.rigid("chest")
    # Vest: the neckline falls from the shoulders to a point below the ribs.
    away = lambda s: abs(2 * s - 1) * 180
    line = lambda s: lerp(15.9, 20.35, smoothstep(0, 66, away(s)) ** 0.72) - 0.35 * smoothstep(120, 180, away(s))
    first = len(m.verts)
    m.shell(skin, (-180, 180, 44), 15.4, line, M.vest, 0.16, 9)
    band(m, skin, 12.95, 15.8, 0.18, M.vest, weight=trunk_weight, steps=6, edge=0.04)
    m.rigid("hips")
    band(m, skin, 14.3, 14.95, 0.32, M.belt)
    for u in range(24, 360, 24):
        if 30 < u < 330:
            m.disc(skin(u, 14.62, 0.28), skin(u, 14.62, 1) - skin(u, 14.62, 0), 0.13, M.metal, high=0.12, sides=6)
    m.box((-0.45, skin(0, 14.65).y - 0.42, 14.35), (0.45, skin(0, 14.65).y - 0.04, 14.95), M.metal, 0.08)
    bend_with(m, first, trunk_weight)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        # Wide pale collar: it falls from the shoulder to a point at the
        # waist, open over the bare chest, and ends in a flared shoulder cap.
        first = len(m.verts)
        rows = []
        for k in range(11):
            t = k / 10
            z = lerp(15.7, 20.5, t)
            inner = 3 + 50 * smoothstep(0, 1, t) ** 0.8
            wide = lerp(6, 46, smoothstep(0.0, 0.75, t))
            rows.append([m.v(skin(inner + wide * q, z + 0.25 * q, d)) for q, d in ((0, 0.14), (0.0, 0.34), (0.12, 0.42), (0.55, 0.40), (0.94, 0.50), (1.0, 0.42), (1.0, 0.14))])
        m.grid(rows, M.pad)
        m.grid([[r[0] for r in rows], [r[-1] for r in rows]], M.pad)
        m.f(rows[0][::-1], M.pad)
        m.f(rows[-1], M.pad)
        bend_with(m, first, trunk_weight)
        m.shell(skin, (96, 150, 9), lambda q: 18.7 + 0.9 * q, 20.6, M.pad, 0.34, 6)
        # Dark leather: the sprite is pale only across the chest.
        at, size = (2.94, -0.10, 18.45), (0.98, 1.0, 0.62)
        pad(m, at, size, M.belt, tilt=8)
        first = len(m.verts)
        m.rigid("clavicle")
        keep = turned(m, at, y=8)
        m.xf = m.xf @ Matrix.Diagonal((*size, 1))
        hoop(m, [(1.70 * cos(TAU * k / 20), 1.87 * sin(TAU * k / 20), 0.08) for k in range(20)], 0.13, M.stitch)
        for q in (-80, -30, 20, 70):
            t = math.radians(q)
            m.ball((1.69 * cos(t), 1.86 * sin(t), 0.75), 0.14, M.metal, sides=6, rings=4)
        m.xf = keep
        bend_with(m, first, lambda z: mix(f"clavicle_{s}", f"upperarm_{s}", smoothstep(20.9, 18.9, z)))
    return m.object(arm)


def legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, CHEST, M.trousers, 15.0)
    shape = gait(0.18, 0.14)
    folds = lambda v, a: shape(v, a) + 0.030 * sin(v * 62 + 2 * sin(a)) * smoothstep(0.1, 0.3, v) * smoothstep(0.56, 0.46, v)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", TROUSERS, M.trousers, "hips", 34, 16, folds, (0, 0.95))
        th, sh = along("thigh", "shin", TROUSERS, folds)
        if s == "l":
            # Only the left thigh shows skin through the cloth.
            m.rigid("thigh")
            m.shell(th, (-14, 20, 7), lambda s: 0.20 + 0.10 * abs(2 * s - 1), lambda s: 0.88 - 0.10 * abs(2 * s - 1), M.skin, 0.07, 6)
            for v in (0.32, 0.46, 0.60, 0.74):
                m.tube([th(-20, v, 0.08), th(3, v + 0.05, 0.15), th(26, v, 0.08)], 0.065, M.belt, sides=5)
        m.rigid("thigh")
        # Red panels show only from behind.
        m.shell(th, (120, 205, 9), 0.10, 0.96, M.vest, 0.07, 8)
        m.rigid("shin")
        band(m, sh, 0.09, 0.99, 0.10, M.boot, 18, steps=6, edge=0.03)
        band(m, sh, 0.06, 0.17, 0.22, M.boot, 18)
        # Bright lacing down the front of the shaft.
        m.shell(sh, (-13, 13, 5), 0.20, 0.96, M.metal, 0.20, 8)
        for v in [0.26 + 0.095 * k for k in range(8)]:
            a, b, c = sh(-15, v, 0.22), sh(0, v + 0.012, 0.29), sh(15, v, 0.22)
            m.tube([a, b, c], 0.07, M.metal, sides=6)
        boot(m, M.boot, M.sole, 1.08, -2.8, M.metal, 1.08, heel=1.4)
    return m.object(arm)


def head(arm, M):
    """Shared with the gang leader: the original draws both from one sprite. A
    red headscarf with a gold band and stripe. A pale scarf runs under the jaw
    and sweeps back behind the head in two tails.
    The head sits low, about 2 units under an agent's."""
    m = Suit("helmet").on("l")
    neck(m, M.skin, 19.9, 21.9, 1.12, 1.25, lean=0.30)
    skull = face(m, M, 0.90, (0, -0.55, -1.15), beard=0.7)
    m.rigid("head")
    edge = lambda u: lerp(24.78, 23.5, smoothstep(40, 130, abs((u + 180) % 360 - 180)))
    pleat = lambda u, v: 0.05 * sin(math.radians(u) * 7 + 5 * v) * smoothstep(0.1, 0.4, v) * (1 - v)
    cap = lambda u, v, d=0.0: skull(u, lerp(edge(u), 26.08, v), 0.24 * (1 - v ** 6) + pleat(u, v) + d) + Vector((0, 0, 0.16 * v))
    us = [360 * i / 30 for i in range(30)]
    rows = [[m.v(cap(u, v)) for u in us] for v in (0, 0.12, 0.28, 0.45, 0.62, 0.78, 0.90, 0.97)]
    m.grid([[m.v(skull(u, edge(u), -0.25)) for u in us], rows[0]], M.cap, wrap=True)
    m.grid(rows, M.cap, wrap=True)
    m.cap(rows[-1], M.cap, smooth=True)
    m.grid([[m.v(cap(u, v, d)) for u in us] for v, d in ((0.0, -0.1), (0.01, 0.10), (0.16, 0.10), (0.17, -0.1))], M.gold, wrap=True)
    m.tube([cap(0, v, 0.02) for v in (0.12, 0.4, 0.7, 0.92)] + [cap(180, v, 0.02) for v in (0.92, 0.7, 0.4, 0.12)], 0.17, M.gold, sides=6)
    hoop(m, [(1.34 * sin(TAU * k / 18), -0.42 - 1.52 * cos(TAU * k / 18), 21.22 - 0.30 * cos(TAU * k / 18) + 0.04 * sin(TAU * k / 6)) for k in range(18)], 0.30, M.pad, 8)
    knot = Vector((0.0, 1.30, 21.56))
    m.ball(knot, (0.40, 0.34, 0.36), M.pad, sides=10, rings=6)
    for x, up in ((-0.45, 0.42), (0.50, 0.12)):
        path = [knot + Vector(p) for p in ((0, 0, 0), (x * 0.5, 0.45, 0.02), (x, 0.95, 0.10 + 0.4 * up), (x * 1.4, 1.40, 0.15 + up))]
        m.tube(path, lambda t: 0.20 + 0.26 * smoothstep(0, 0.75, t) - 0.10 * smoothstep(0.85, 1, t), M.pad, sides=8, shape=lambda t, a: 1 - 0.62 * abs(cos(a)))
    return m.object(arm)


def arm_(side):
    """Shared with the gang leader. Black leather with worn red bands."""
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, SLEEVE, M.belt, M.glove, (0.8, 0.95, 0.5), knuckle=M.metal, top=0.35, rows=24, sides=12)
        up, fo = along("upperarm", "forearm", SLEEVE)
        m.rigid("upperarm")
        band(m, up, 0.40, 0.52, 0.10, M.vest, 12)
        band(m, up, 0.74, 0.88, 0.10, M.belt, 12)
        m.rigid("forearm")
        band(m, fo, 0.10, 0.20, 0.16, M.strap, 12)
        band(m, fo, 0.24, 0.94, 0.10, M.glove, 12, steps=4, edge=0.04)
        m.shell(fo, (30, 150, 9), 0.32, 0.76, M.vest, 0.22, 6, bulge=0.06)
        band(m, fo, 0.82, 0.95, 0.17, M.vest, 12)
        return m.object(arm)
    return make


# ------------------------------------------------------------- second look

SHIRT = [(9.8, 2.35, 1.85, -0.1), (11.0, 2.62, 2.0, -0.2), (12.6, 2.66, 2.02, -0.3), (13.8, 2.45, 1.9, -0.35), (14.8, 2.18, 1.75, -0.35), (16.0, 2.12, 1.72, -0.35), (17.4, 2.45, 1.95, -0.4), (18.9, 2.72, 2.0, -0.35),
         (19.9, 2.55, 1.75, -0.2), (20.6, 1.9, 1.45, -0.05), (21.2, 1.28, 1.25, 0.0), (21.9, 1.12, 1.2, -0.05)]
LOOSE = [(0.0, 1.0), (0.16, 1.05), (0.34, 1.0), (0.46, 0.92), (0.54, 0.88), (0.64, 0.90), (0.78, 0.86), (0.90, 0.74), (0.96, 0.62), (1.0, 0.52)]
FLARES = [(-0.09, 0.55), (-0.06, 1.05), (0.0, 1.28), (0.08, 1.34), (0.20, 1.32), (0.34, 1.20), (0.46, 1.10), (0.52, 1.08), (0.62, 1.14), (0.74, 1.14), (0.88, 1.08), (1.0, 1.10)]


def dandy_body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, SHIRT, M.shirt, 12.8, 21.3, 28)
    # Long sleeveless coat. It opens on a wide shirt front, closes at the
    # waist and parts again over the thighs.
    gap = lambda z: 2 + 46 * smoothstep(15.6, 18.4, z) - 14 * smoothstep(19.2, 20.6, z) + 16 * smoothstep(13.2, 10.8, z) ** 1.5
    zs = [10.8, 11.0, 11.6, 12.3, 13.0, 13.7, 14.3, 15.0, 15.6, 16.2, 16.8, 17.4, 18.0, 18.7, 19.4, 20.0, 20.45]
    flow = lambda u, z: 0.20 + 0.10 * smoothstep(13.6, 11.0, z) + 0.05 * sin(math.radians(u) * 10) * smoothstep(13.4, 11.2, z)
    wrap(m, skin, zs, M.coat, gap, flow, 0.17, sway, 38)
    first = len(m.verts)
    m.on("l").rigid("chest")
    # The sprite is lopsided: pink over her right breast only, and white cloth
    # that crosses the chest and juts to a point beyond the left flank.
    m.shell(skin, (-40, 72, 20), lambda q: lerp(15.3, 17.7, q ** 0.8), lambda q: lerp(20.1, 18.25, q ** 1.3), M.shirt, 0.40, 9, bulge=0.05)
    for k in range(3):
        m.tube([skin(lerp(-30, 60, t), lerp(16.4 + 1.1 * k, 17.6 + 0.2 * k, t), 0.48 + 0.10 * sin(pi * t)) for t in (i / 7 for i in range(8))], lambda t: 0.11 * (1 - 0.6 * t), M.shirt, sides=6)
    m.shell(skin, (-66, -10, 11), lambda q: lerp(18.6, 15.6, q), lambda q: 20.55 - 0.5 * q, M.lapel, 0.74, 8, bulge=0.05)
    m.shell(skin, (24, 62, 8), lambda q: 18.5 + 0.3 * q, 20.5, M.coat, 0.52, 5)
    for s in ("l", "r"):
        m.on(s).rigid("chest")
        m.shell(skin, (30, 62, 7), 13.0, 13.55, M.coat, 0.38, 4)
        buttons(m, skin, [(9, 15.05), (9, 14.35)], M.brass, 0.14, 0.26)
        # Crossed seams on the back.
        m.tube([skin(u, z, 0.24) for u, z in ((112, 20.0), (135, 18.4), (158, 16.6), (176, 15.0))], 0.09, M.tie, sides=5)
    m.on("l").rigid("chest")
    m.shell(skin, (128, 232, 14), 14.35, 14.85, M.lapel, 0.32, 4)
    bend_with(m, first, trunk_weight)
    band(m, skin, 20.45, 21.35, 0.14, M.shirt, 22, weight=trunk_weight)
    return m.object(arm)


def dandy_legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, SHIRT, M.trousers, 14.6)
    shape = gait(0.12, 0.10)
    crease = lambda v, a: shape(v, a) + 0.05 * max(0, cos(a)) ** 10 + 0.05 * max(0, -cos(a)) ** 10 + 0.02 * sin(v * 55 + 2 * sin(a)) * smoothstep(0.7, 0.95, v)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", FLARES, M.trousers, "hips", 34, 20, crease, (0, 0.97))
        _, sh = along("thigh", "shin", FLARES, shape)
        m.rigid("shin")
        band(m, sh, 0.86, 0.965, 0.09, M.trousers, 20)
        boot(m, M.shoe, M.sole, 1.04, -2.9, None, 1.0, heel=1.4)
        m.rigid("foot")
        # Purple tongue and laces on the white shoe.
        over = lambda u, v, d=0.0: Vector((1.78 + (0.72 + d) * sin(math.radians(u)), -0.55 - 1.05 * v, 0.26 + (1.28 - 0.42 * v + d) * cos(math.radians(u)) ** 0.8))
        m.shell(over, (-26, 26, 6), 0.0, 1.0, M.tie, 0.07, 5)
        for v in (0.15, 0.42, 0.69):
            m.tube([over(-34, v, 0.08), over(0, v, 0.13), over(34, v, 0.08)], 0.06, M.shoe, sides=5)
    return m.object(arm)


def dandy_head(arm, M):
    m = Suit("helmet").on("l")
    neck(m, M.skin, 20.2, 22.2, 0.86, 0.98, lean=0.22)
    skull = face(m, M, 0.86, (0, -0.38, -0.80), beard=0.0)
    m.rigid("head")
    m.shell(skull, (58, 302, 26), lambda q: 23.55 - 1.0 * sin(pi * q) ** 0.6, 24.9, M.hair, 0.20, 6, bulge=0.06)
    for s in (-1, 1):
        m.ball(skull(s * 84, 23.25, 0.22), (0.13, 0.13, 0.16), M.brass, sides=8, rings=5)
    # Wide brim, turned up at the sides, round a pinched crown.
    def brim(u, r, d=0.0):
        t = math.radians(u)
        return Vector((2.95 * r * sin(t), -0.50 - 2.62 * r * cos(t), 23.92 + 0.42 * r * r * abs(sin(t)) ** 3 - 0.16 * r * r * abs(cos(t)) + d))
    us = [360 * i / 34 for i in range(34)]
    ring = [[m.v(brim(u, r, d)) for u in us] for r, d in ((0.46, -0.10), (0.75, -0.10), (0.97, -0.08), (1.0, 0.0), (0.97, 0.08), (0.75, 0.08), (0.50, 0.12))]
    m.grid(ring, M.hat, wrap=True)
    hoop(m, [brim(u, 1.0) for u in us], 0.09, M.tie)

    def crown(u, v, d=0.0):
        t = math.radians(u)
        rx, ry, z = curve([(0.0, 1.46, 1.72, 23.85), (0.3, 1.46, 1.70, 24.45), (0.6, 1.36, 1.60, 25.05), (0.85, 1.10, 1.36, 25.42), (0.96, 0.70, 0.95, 25.52), (1.0, 0.10, 0.18, 25.40)], v)
        pinch = 1 - 0.20 * smoothstep(0.45, 0.85, v) * max(0, cos(t)) * abs(sin(t)) * 2
        return Vector(((rx + d) * sin(t) * pinch, -0.46 - (ry + d) * cos(t), z))
    rows = [[m.v(crown(u, v)) for u in us] for v in (0, 0.15, 0.3, 0.45, 0.6, 0.73, 0.85, 0.92, 0.97, 1.0)]
    m.grid(rows, M.hat, wrap=True)
    m.cap(rows[-1], M.hat, smooth=True)
    band(m, lambda u, v, d=0.0: crown(u, v, d), 0.06, 0.32, 0.09, M.tie, 34)
    return m.object(arm)


def dandy_arm(side):
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, LOOSE, M.shirt, M.skin, (0.95, 1.05, 0.95))
        up, fo = along("upperarm", "forearm", LOOSE)
        m.rigid("upperarm")
        # Padded purple shoulder, then a slashed sleeve that shows white.
        m.shell(up, (-40, 220, 15), 0.0, lambda q: 0.34 - 0.12 * abs(2 * q - 1), M.coat, 0.20, 6, bulge=0.10)
        m.shell(up, (62, 118, 7), 0.36, 0.94, M.coat, 0.11, 6)
        m.rigid("forearm")
        band(m, fo, 0.78, 0.97, 0.13, M.shirt, 16)
        at = fo(60, 0.88, 0.14)
        m.ball(at, 0.11, M.brass, sides=7, rings=5)
        return m.object(arm)
    return make


def brawler():
    n = "gangster-1"
    M = SimpleNamespace(**people(n, 0xC08A66, 0xE8BE9C), vest=cloth(f"{n}.vest.suit", 0x5A1012, 0x9E2A24, 0x140304), trousers=cloth(f"{n}.trousers.suit", 0x1E1717, 0x4A3432, 0x070505, 0.14, 0.45), belt=leather(f"{n}.belt.dark", 0x181312, 0x4C403C), metal=metal(f"{n}.steel.trim", 0xA8A8A6, 0xF0F0EC),
                        gold=metal(f"{n}.gold.trim", 0xC08A2A, 0xF6D888), pad=leather(f"{n}.shoulder.grip", 0xC0A588, 0xEEE2D0, 0x3A281C, 0.5), strap=leather(f"{n}.strap.grip", 0x7A4C2C, 0xB88858, 0x24140A), stitch=leather(f"{n}.stitch.dark", 0x3A2A24, 0x6E5648), boot=leather(f"{n}.boot.dark", 0x151213, 0x4A4446, rough=0.28),
                        sole=leather(f"{n}.sole.dark", 0x0E0C0C, 0x35302C, rough=0.7), cap=cloth(f"{n}.cap.suit", 0x9E100A, 0xE03424, 0x240303, 0.05), glove=leather(f"{n}.glove.dark", 0x1C1716, 0x54484A))
    assemble(M, body, legs, head, arm_)


def dandy():
    n = "gangster-2"
    M = SimpleNamespace(**people(n, 0xC89478, 0xF0CDB4, lips=0x9C2430), coat=cloth(f"{n}.coat.suit", 0x5A2E60, 0xA0629A, 0x180819), lapel=cloth(f"{n}.lapel.suit", 0xB04E98, 0xEC96D2, 0x32102C, 0.05), shirt=cloth(f"{n}.shirt.suit", 0xB4B2B0, 0xE4E6E2, 0x5E545C, 0.12), tie=cloth(f"{n}.silk.suit", 0x42144C, 0x80368C, 0x120416, 0.03, 0.45),
                        trousers=cloth(f"{n}.trousers.suit", 0x7E727E, 0xACA2AC, 0x1E161E, 0.10, stripe=(0x4C1C56, 14)), hat=cloth(f"{n}.hat.suit", 0x77697A, 0xAE9CB0, 0x1E161E, 0.03), shoe=leather(f"{n}.shoe.grip", 0xBCBCB8, 0xECECE8, 0x6A6068, 0.30), sole=leather(f"{n}.sole.dark", 0x151014, 0x3A3038, rough=0.7),
                        brass=metal(f"{n}.brass.trim", 0xB08A3C, 0xF6DDA0))
    assemble(M, dandy_body, dandy_legs, dandy_head, dandy_arm)


def assemble(M, body, legs, head, arms):
    arm = skeleton()
    finish(arm, [f(arm, M) for f in (body, legs, head, arms("l"), arms("r"))])


USES = ["humanoid_parts.py", "faction_parts.py"]
INFO = {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "covers": ["AGENTTYPE_GANGSTER"]}
MODELS = {"gangster-1": (brawler, {**INFO, "art": "gang", "inferred": ["face", "belt buckle and studs", "the cut of the pale collar", "tails of the scarf", "knuckles", "lacing pattern", "boot soles"]}),
          "gangster-2": (dandy, {**INFO, "art": "gang2", "inferred": ["face", "earrings", "coat pockets and buttons", "laces", "shoe soles"]})}
