"""Cultist and Cult Leader. No plate or portrait shows either, so the eight-way
sprites (packs culta to culte and cultla to cultle) give every shape and
colour: a tall green hood over an orange-red face, and a leader with the
largest shoulders of any human and great horns on a bare plum head."""

from faction_parts import *

# (z, half width, half depth, centre y)
ROBE = [(9.8, 2.2, 1.7, -0.1), (11.0, 2.55, 1.95, -0.2), (12.6, 2.72, 2.1, -0.35), (13.8, 2.6, 2.05, -0.4), (14.8, 2.2, 1.85, -0.4), (16.0, 2.15, 1.8, -0.4), (17.4, 2.45, 1.95, -0.4), (18.9, 2.7, 2.0, -0.35),
        (19.9, 2.5, 1.75, -0.2), (20.6, 1.9, 1.5, -0.05), (21.2, 1.35, 1.35, -0.05)]
CUIRASS = [(9.8, 2.4, 1.9, -0.3), (11.0, 2.75, 2.2, -0.45), (12.6, 2.85, 2.45, -0.6), (13.8, 2.8, 2.45, -0.7), (14.8, 2.7, 2.35, -0.75), (16.0, 2.7, 2.35, -0.7), (17.4, 2.8, 2.4, -0.65), (18.9, 2.95, 2.3, -0.5),
           (19.9, 2.7, 1.95, -0.25), (20.6, 2.0, 1.6, -0.05), (21.3, 1.4, 1.4, 0.0)]
SLEEVE = [(0.0, 1.0), (0.16, 1.02), (0.34, 0.94), (0.46, 0.80), (0.52, 0.72), (0.62, 0.74), (0.78, 0.68), (0.92, 0.54), (1.0, 0.50)]
TROUSERS = [(-0.09, 0.55), (-0.06, 1.02), (0.0, 1.24), (0.08, 1.30), (0.20, 1.26), (0.34, 1.12), (0.46, 1.08), (0.52, 1.10), (0.62, 1.24), (0.72, 1.20), (0.84, 0.86), (1.0, 0.74)]


def cultist_body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, ROBE, M.shirt, 14.2, 21.0)
    # Full trunks under a wide sash.
    puff = lambda u, z: 0.18 + 0.16 * smoothstep(12.6, 10.6, z) + 0.07 * sin(math.radians(u) * 13) * smoothstep(14.4, 12.6, z)
    wrap(m, skin, [10.4, 10.7, 11.5, 12.3, 13.1, 13.9, 14.6], M.robe, lift=puff, thick=0.18, weight=sway, sides=39)
    m.rigid("hips")
    first = len(m.verts)
    band(m, skin, 14.15, 14.95, 0.34, M.sash, 24)
    band(m, skin, 14.42, 14.68, 0.42, M.trim, 24)
    bend_with(m, first, trunk_weight)
    m.disc(skin(0, 14.55, 0.36), (0, -1, 0), 0.46, M.trim, high=0.16, cross=M.sash)
    # Shirt pleated in deep chevrons, front and back.
    first = len(m.verts)
    away = lambda q: abs(2 * q - 1)
    for k in range(4):
        for u in (0, 180):
            m.shell(skin, (u - 62, u + 62, 10), lambda q, k=k: 14.75 + 0.86 * k + 1.9 * away(q), lambda q, k=k: 15.62 + 0.86 * k + 1.9 * away(q), M.shirt, 0.14 + 0.02 * k, 4, bulge=0.05)
    # Second sash, tied across the hips from the right side to the left.
    for u0, z0, u1, z1 in ((-150, 14.75, 64, 12.2), (150, 14.75, -44, 12.7)):
        ribbon(m, skin, [(lerp(u0, u1, t), lerp(z0, z1, t)) for t in (i / 12 for i in range(13))], 0.95, M.robe, 0.34, weight=lambda z: "hips")
    # The hood runs out over the chest in a pointed green bib, front and back.
    m.shell(skin, (-46, 46, 13), lambda s: 20.35 - 2.5 * (1 - abs(2 * s - 1)) ** 1.1, 21.0, M.robe, 0.24, 7)
    m.shell(skin, (140, 220, 11), lambda s: 20.35 - 1.5 * (1 - abs(2 * s - 1)) ** 1.1, 21.0, M.robe, 0.22, 6)
    bend_with(m, first, trunk_weight)
    for s in ("l", "r"):
        m.on(s)
        at, size = (2.98, -0.34, 18.25), (0.96, 1.12, 0.76)
        pad(m, at, size, M.plate)
        shoulder_trim(m, at, size, M.plate, M.trim)
    shallow(m, waist=0.76, chest=1.0)
    return m.object(arm)


def shoulder_trim(m, at, size, edge, stud, rise=0.0):
    """Rolled rim, one rib over the top and studs along the rim. rise lifts
    the rib over any lames."""
    s, first = m.side, len(m.verts)
    m.rigid("clavicle")
    keep = turned(m, at, y=-5)
    m.xf = m.xf @ Matrix.Diagonal((*size, 1))
    hoop(m, [(1.68 * cos(TAU * k / 22), 1.84 * sin(TAU * k / 22), 0.20) for k in range(22)], 0.13, edge)
    arc = [(1.70, 0.8), (1.68, 1.6), (1.52, 2.4), (1.16, 3.05), (0.68, 3.45), (0.0, 3.62)]
    path = [(0, side * (r + rise * (r > 0)) * 1.1, z + rise * z / 3.62) for side, half in ((-1, arc), (1, arc[-2::-1])) for r, z in half]
    m.tube(path, 0.12, edge, sides=6)
    for k in range(6):
        a = math.radians(-90 + 36 * k)
        m.ball((1.72 * cos(a), 1.89 * sin(a), 0.62), 0.13, stud, sides=6, rings=4)
    m.xf = keep
    bend_with(m, first, lambda z: mix(f"clavicle_{s}", f"upperarm_{s}", smoothstep(20.9, 18.9, z)))


def laced_leg(m, s, M, shape, boots):
    """Trouser leg, slashed down the front over dark cloth as facings 0 and 1
    of both cult sprites show."""
    m.on(s)
    limb(m, "thigh", "shin", TROUSERS, M.robe, "hips", 22, 12, shape, (0, 0.95))
    th, sh = along("thigh", "shin", TROUSERS, shape)
    for bone, fn, lo, hi in (("thigh", th, 0.42, 0.95), ("shin", sh, 0.06, 0.74)):
        m.rigid(bone)
        m.shell(fn, (-17, 17, 6), lambda q: lo + 0.06 * abs(2 * q - 1), lambda q: hi - 0.10 * abs(2 * q - 1), M.strap, 0.05, 7)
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
    # The cloth gathers round the throat in three loose rolls.
    m.rigid("chest")
    for z, r, w, tilt in ((21.35, 0.12, 0.34, 0.5), (20.95, 0.28, 0.36, 0.75), (20.62, 0.36, 0.32, 1.0)):
        hoop(m, [skin(u, z, r) + Vector((0, 0, -tilt * max(0, cos(math.radians(u))) ** 2 + 0.10 * sin(math.radians(3 * u)))) for u in range(0, 360, 20)], w, M.robe)
    # Rolled lip round the mouth, and a seam over the crown.
    lip = [z for z in [21.80 + 2.90 * (1 - cos(pi * k / 12)) / 2 for k in range(13)]]
    m.rigid("head")
    hoop(m, [skin(gap(z), z, 0.02) for z in lip] + [skin(-gap(z), z, 0.02) for z in lip[-2:0:-1]], 0.17, M.edge, 7, (0, 1, 0))
    m.tube([skin(0, z, 0.06) for z in (24.85, 25.3, 25.8, 26.3, 26.7, 26.97)] + [skin(180, z, 0.06) for z in (26.7, 26.3, 25.8, 25.2, 24.4, 23.6, 22.8)], 0.09, M.edge, sides=6)
    return m.object(arm)


def cult_arm(side):
    def make(arm, M):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        sleeve(m, SLEEVE, M.shirt, M.hand, (0.95, 1.05, 0.75), top=0.7, rows=21, sides=12)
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


def shallow(m, k=0.62, *, waist=None, chest=None):
    """Flatten the belt and hem where they bear on the floor. Fade back to
    the breastplate's depth above the waist, keeping the layers together."""
    waist = k if waist is None else waist
    chest = k if chest is None else chest
    for p in m.verts:
        if p.y < -2.2 and p.z > 10:
            p.y = -2.2 + (p.y + 2.2) * lerp(waist, chest, smoothstep(15, 17, p.z))


def leader_body(arm, M):
    m = Suit("body").on("l")
    skin = trunk(m, CUIRASS, M.shirt, 12.8, 21.1, 30)
    first = len(m.verts)
    # Quilting behind and at the sides, under the pale front.
    for k in range(4):
        m.shell(skin, (72, 288, 16), 14.0 + 0.95 * k, 14.88 + 0.95 * k, M.shirt, 0.16, 4)
    # Breastplate: broad at the shoulders, falling to a point on the belly.
    away = lambda s: abs(2 * s - 1)
    m.shell(skin, (-64, 64, 20), lambda s: 15.0 + 3.2 * away(s) ** 1.5, lambda s: 20.6 - 1.5 * (1 - away(s)) ** 1.6, M.plate, 0.34, 10, bulge=0.16)
    for k in range(2):
        m.shell(skin, (-62 + 14 * k, 62 - 14 * k, 15), lambda q, k=k: 17.2 - 0.75 * k + 2.3 * away(q), lambda q, k=k: 18.0 - 0.75 * k + 2.3 * away(q), M.plate, 0.52 - 0.04 * k, 5, bulge=0.06)
    m.shell(skin, (122, 238, 15), lambda q: 17.3 + 2.4 * away(q) ** 1.2, 20.7, M.plate, 0.30, 7, bulge=0.10)
    # Pale waist plate over a tan strap, closed behind by the bodice.
    m.shell(skin, (-80, 80, 20), 13.35, 15.0, M.plate, 0.40, 6)
    band(m, skin, 12.62, 13.34, 0.36, M.strap2, 30)
    band(m, skin, 14.90, 15.12, 0.46, M.trim, 30)
    bend_with(m, first, trunk_weight)
    m.rigid("chest")
    for u, z in ((22, 16.05), (44, 17.35)):
        buttons(m, skin, [(u, z), (-u, z)], M.trim, 0.15, 0.40)
    m.rigid("hips")
    m.disc(skin(0, 14.18, 0.38), (0, -1, 0.05), 0.55, M.trim, high=0.20, cross=M.dark)
    m.box((-0.42, skin(0, 13.0).y - 0.54, 12.66), (0.42, skin(0, 13.0).y - 0.30, 13.30), M.trim, 0.07)
    m.rigid("chest")
    band(m, skin, 20.45, 21.15, 0.20, M.shirt, 22, weight=trunk_weight)
    for s in ("l", "r"):
        m.on(s)
        # Wide and flat, so the plum upper arm shows below as in the sprite.
        at, size = (3.52, -0.28, 18.35), (1.26, 1.30, 0.80)
        first = len(m.verts)
        pad(m, at, size, M.plate, low=18.4, high=20.9)
        shoulder_trim(m, at, size, M.plate, M.trim, 0.14)
        # Two more lames ride over the dome towards the neck.
        keep = turned(m, at, y=-5)
        m.xf = m.xf @ Matrix.Diagonal((*size, 1))
        for z0, r0 in ((1.15, 1.78), (2.15, 1.66)):
            inner = (z0, r0 - 0.16)
            m.lathe([inner, (z0, r0), (z0 + 0.18, r0 + 0.03), (z0 + 0.95, r0 - 0.20 - 0.10 * z0), inner], M.plate, axis="z", sides=18, caps=False, squash=(1, 1.10), flow=1)
        m.xf = keep
        # The rim, studs and lames must swing with the dome when aiming.
        bend_with(m, first, lambda z: mix(f"clavicle_{s}", f"upperarm_{s}", smoothstep(22.5, 18.4, z)))
    shallow(m, waist=0.38)
    return m.object(arm)


def hem(p, follow=0.45):
    """Weights of a short stiff hem: it leans after the leg, but stays below
    the belt and outside the seat when a thigh is raised."""
    w = {b: v * follow for b, v in sway(p).items() if b != "hips"}
    return {"hips": 1 - sum(w.values()), **w} if p.z <= 13.9 else sway(p)


def leader_legs(arm, M):
    m = Suit("legs").on("l").rigid("hips")
    hips(m, CUIRASS, M.robe, 13.4)
    skin = torso(CUIRASS)
    # Short crimson skirt, split at both sides by its folds.
    pleat = lambda u, z: 0.10 + 0.08 * sin(math.radians(u) * 12) * smoothstep(12.9, 11.4, z) + 0.05 * (12.9 - z)
    wrap(m, skin, [10.7, 10.9, 11.4, 11.9, 12.4, 12.9], M.shirt, lift=pleat, thick=0.16, weight=hem, sides=39)
    shape = gait(0.12, 0.14)
    for s in ("l", "r"):
        # The left boot is black and the right one green with a pale toe.
        shoe = M.dark if s == "l" else M.boot
        laced_leg(m, s, M, shape, shoe)
        m.rigid("shin")
        knee = Vector(LIMBS["shin"][1])
        kn = around(knee + Vector((0, 0, 0.8)), knee + Vector((0.02, 0.08, -0.9)), lambda u, v: 1.02 + 0.10 * sin(pi * v))
        first = len(m.verts)
        m.shell(kn, (-50, 50, 9), lambda q: 0.10 + 0.24 * abs(2 * q - 1), lambda q: 0.92 - 0.24 * abs(2 * q - 1), M.plate, 0.22, 6, bulge=0.10)
        # The plate bends with the leg, or its upper half hangs loose when kneeling.
        bend_with(m, first, lambda z, s=s: mix(f"thigh_{s}", f"shin_{s}", (8.24 - z) / 1.48))
        boot(m, shoe, M.sole, 1.05, -2.8, M.dark if s == "l" else M.plate, 1.0, heel=1.45)
    shallow(m, waist=0.38)
    return m.object(arm)


def leader_head(arm, M):
    """Bare plum head with a ridged crown and a pair of great horns. From
    the front the sprite shows them level and 14 units across, with a shorter
    pair close above."""
    m = Suit("helmet").on("l")
    neck(m, M.skin, 19.9, 22.8, 1.12, 1.25, lean=0.42)
    skull = face(m, M, 1.06, (0, -0.72, -0.35), beard=0.0, lit=1.0)
    m.rigid("head")
    # Bone ridge from the brow to the nape; ribs either side of it.
    crown = [skull(0, z, 0.08) for z in (24.75, 25.2, 25.6, 25.95)] + [skull(0, 26.12, 0.0) + Vector((0, 0, 0.12))] + [skull(180, z, 0.08) for z in (25.95, 25.6, 25.1, 24.5, 23.8, 23.2)]
    m.tube(crown, lambda t: 0.14 + 0.14 * sin(pi * t), M.cowl, sides=8)
    for s in ("l", "r"):
        m.on(s).rigid("head")
        for u, lift in ((38, 0.05), (66, 0.05)):
            m.tube([skull(u, z, lift) for z in (24.85, 25.2, 25.6, 25.95)], lambda t: 0.13 - 0.04 * t, M.cowl, sides=6)
        # Heavy angry brow.
        m.tube([skull(u, z, 0.12) for u, z in ((5, 24.42), (16, 24.58), (30, 24.78), (46, 24.84))], lambda t: 0.17 - 0.07 * t, M.cowl, sides=7)
        # Iron collar at the root of the horns.
        m.shell(skull, (62, 122, 9), 23.9, 25.5, M.trim, 0.24, 5)
        for path, thick in ((((1.1, -0.10, 24.75), (2.1, 0.10, 25.00), (3.4, 0.35, 25.05), (4.7, 0.55, 24.95), (5.9, 0.55, 24.85), (6.9, 0.30, 24.90)), 0.80),
                            (((0.9, 0.15, 25.45), (1.8, 0.50, 25.90), (2.9, 0.80, 26.00), (4.0, 0.95, 25.85)), 0.42)):
            pts = []
            for i in range(17):
                t = i / 16 * (len(path) - 1)
                k = min(int(t), len(path) - 2)
                p = [Vector(path[max(0, min(len(path) - 1, k + j))]) for j in (-1, 0, 1, 2)]
                q = t - k
                pts.append(0.5 * ((2 * p[1]) + (p[2] - p[0]) * q + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * q * q + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * q ** 3))
            # Every other ring is pinched, which gives the growth ridges.
            m.tube(pts, lambda t, r=thick: r * (1 - t ** 1.25) ** 0.85 * (0.90 if round(t * 16) % 2 else 1.04) + 0.04, M.horn, sides=10 if thick > 0.5 else 8)
    return m.object(arm)


# ----------------------------------------------------------------- surfaces


def horn(name, color, light, dark):
    """Old horn: growth rings round it and splits along it."""
    def rings(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
        ring = n.math("SINE", n.math("ADD", n.math("MULTIPLY", x, 15.0), n.math("MULTIPLY", n.noise(1.2, 2), 5.0)))
        split = n.ramp(n.noise(1.6, 3, n.scaled((0.35, 4.0, 4.0)), 0.6), 0.42, 0.56)
        c = n.mix(n.math("MULTIPLY", n.ramp(ring, 0.1, 1.0), 0.6), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(ring, -0.3, -1.0), 0.6), c, rgb(dark))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, split), 0.5), c, rgb(dark))
        return c, n.math("ADD", r, n.math("MULTIPLY", ring, -0.08)), (total(n, (ring, 0.03), (split, 0.05)), 1.0)
    material(name, color, 0.48, 0.0, custom=rings, grime=(dark, 0.8), wear=(light, 0.4), grime_size=0.7)
    return name


def shared(n):
    """Green cloth, crimson quilting and pale plates: both ranks wear them."""
    return dict(robe=cloth(f"{n}.robe.suit", 0x115C0E, 0x2AA022, 0x041803, 0.12), sash=leather(f"{n}.sash.grip", 0x8E8A84, 0xCFCBC2, 0x25211E, 0.6), strap=leather(f"{n}.strap.dark", 0x241E1C, 0x5E544C),
                plate=metal(f"{n}.shoulder.plate", 0x8A8884, 0xDCDED8, 0x2C2624, 0.42, 0.35), trim=metal(f"{n}.iron.trim", 0x6A6460, 0xC2BCB4), boot=leather(f"{n}.boot.grip", 0x186012, 0x48A83A, 0x061A04, 0.36), sole=leather(f"{n}.sole.dark", 0x100E0E, 0x35302C, rough=0.7))


def cultist():
    n = "cultist"
    M = SimpleNamespace(shirt=cloth(f"{n}.shirt.suit", 0x7E1E46, 0xC0508A, 0x24060F), edge=cloth(f"{n}.edge.suit", 0x0F4E0C, 0x2C9A24, 0x041403), **shared(n), **people(n, 0xB03A12, 0xE8682C, lips=0x5A1206, shadow=0x2A0804))
    M.hand = skin(f"{n}.hand.skin", 0xA9805F, 0xD9B493)
    assemble(M, cultist_body, cultist_legs, hood)


def leader():
    n = "cult-leader"
    M = SimpleNamespace(shirt=cloth(f"{n}.bodice.suit", 0x5E1418, 0x942A44, 0x1C0408, 0.12, quilt=1.5), edge=cloth(f"{n}.edge.suit", 0x3E0C14, 0x84203C, 0x140306), cowl=leather(f"{n}.ridge.grip", 0x8C2C5C, 0xE67CB2, 0x1C0410, 0.38), strap2=leather(f"{n}.belt.grip", 0x8A5638, 0xD09A74, 0x23120A),
                        dark=leather(f"{n}.leather.dark", 0x14100F, 0x453B38, rough=0.3), horn=horn(f"{n}.horn.claw", 0x3E3430, 0x9A8E82, 0x120C0A), **shared(n), **people(n, 0x4A0E22, 0x742044, 0x1A0405, lips=0x20040A, shadow=0x16020A, scales=0.9, high=0xEC84BC))
    M.eye = gloss(f"{n}.gaze.visor", 0xB8E8F0, 0x6AB0D0, 0.1)
    M.hand = M.dark
    assemble(M, leader_body, leader_legs, leader_head)


def assemble(M, body, legs, head):
    arm = skeleton()
    finish(arm, [f(arm, M) for f in (body, legs, head, cult_arm("l"), cult_arm("r"))])


USES = ["humanoid_parts.py", "faction_parts.py"]
INFO = {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid"}
MODELS = {"cultist": (cultist, {**INFO, "covers": ["AGENTTYPE_CULTIST"], "inferred": ["face", "slashed trouser fronts", "buckle", "shoulder studs and ribs", "boot soles"]}),
          "cult-leader": (leader, {**INFO, "covers": ["AGENTTYPE_CULT_LEADER"], "inferred": ["face", "ridges of the crown and horns", "medallions", "slashed trouser fronts", "boot soles"]})}
