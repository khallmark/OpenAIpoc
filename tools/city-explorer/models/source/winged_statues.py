"""Two painted winged figures from the slums: one lands on a rock on one foot,
the other sits high on a block in a long skirt. Both are the library's woman,
posed. The sprites show them from their left, with the wings swept behind; the
far wing, the faces and the hands are inferred."""

from flesh_parts import *
from statue_people_parts import *


def paints(R, locks):
    look = lambda key, *tone: plaster(f"{R}.{key}", *tone)
    c = {"skin": look("flesh.skin", 0xE0BE9A, 0xA8785C), "hair": look("hair.suit", *locks), "bodice": look("bodice.suit", 0xACACA2, 0x6E6E60),
         "blouse": look("blouse.suit", 0xF0ECCC, 0xB0A890), "wing": look("wing.skin", 0xD8A892, 0x9A6858), "tip": look("feather.skin", 0xE8D8B4, 0xA88C70), "rock": look("rock.plate", 0x7A5C38, 0x3C2A1A, 0.8)}
    dark = look("eye.dark", 0x4A3426, 0x2A1C14)
    return {**c, "eye": look("eye.skin", 0xEADCC8, 0xB09880), "iris": dark, "pupil": dark}


def woman(m, c, skin_):
    trunk(m, skin_, c["skin"], bare=True)
    h = Head(m, c, WOMAN, 3.35, 0.98, 1.0, 22.0, bare=True)
    h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.20 + 0.05 * strands(u, t), hairline(u, t, 0.78, 0.44, 0.13)), 11, 22)
    m.on("l").rigid("head")
    m.ball((0, 1.35, 23.9), (0.85, 0.75, 0.80), c["hair"], sides=10, rings=7)
    for s in "lr":
        arm(m, s, c["skin"], 0.70, 0.97, rows=13, wrist=0.385, slim=True, onto=skin_, hollow=False)
        hand(m, s, c["skin"], 0.80)


def dress(m, c, skin_, low):
    """A grey bodice under a pale blouse that covers the shoulders."""
    fit = lambda u, z, d=0.0: skin_(u, z, d + 0.14)
    drape(m, pleats(fit, 0.04, 9, 18.0, low), 19.6, low, c["bodice"], weight=lambda p: trunk_weight(p.z), rows=7, sides=26, thick=0.14)
    loose = lambda u, z, d=0.0: skin_(u, z, d + lerp(0.42, 0.10, smoothstep(19.4, 20.8, z)))
    drape(m, pleats(loose, 0.07, 11, 20.8, 18.4), 20.8, lambda u: 18.5 - 0.5 * cos(math.radians(u)), c["blouse"], weight=lambda p: trunk_weight(p.z), rows=5, sides=30)


def feather(m, root, tip, wide, out, mat, thick=0.16, droop=0.5):
    """A leaf with a raised quill that bends a little towards its tip."""
    root, tip, out = Vector(root), Vector(tip), Vector(out).normalized()
    way = tip - root
    over = way.cross(out).normalized()
    out = over.cross(way).normalized()
    rings = []
    for f, w in ((0, 0.45), (0.3, 0.9), (0.62, 1.0), (0.86, 0.72), (0.97, 0.30)):
        p = root + way * f + Vector((0, 0, -droop * f * f))
        rings.append([p - over * w * wide, p + out * thick, p + over * w * wide, p - out * thick])
    m.loft(rings, mat)


def wing(m, side, root, edge, tips, c, slant=0.12, count=9, wide=1.0):
    """One wing in three layers. edge and tips are (back, height); slant leads
    it away from the body on the way back."""
    spot = lambda b, z, lift=0.0: Vector(root) + Vector((side * (b * slant + lift), -b, z))
    e_, t_ = ([(i / (len(line) - 1), *p) for i, p in enumerate(line)] for line in (edge, tips))
    out = Vector((side, slant, 0))
    m.tube([spot(*curve(e_, i / 12)) for i in range(13)], lambda t: lerp(0.95, 0.42, t) * (1 if t < 0.97 else 0.45), c["wing"], sides=8)
    for i in range(count):
        t = i / (count - 1)
        a, b = spot(*curve(e_, 0.10 + 0.82 * t)), spot(*curve(t_, t))
        a, b = a + out * 0.10 * (i % 2), b + out * 0.10 * (i % 2)
        feather(m, a, b, wide, out, c["tip"] if i % 2 else c["wing"])
    for share, lift, mat in ((0.62, 0.30, c["wing"]), (0.36, 0.52, c["tip"])):
        for i in range(count - 1):
            t = (i + 0.5) / (count - 1)
            for s in (-1, 1):
                a, b = spot(*curve(e_, 0.06 + 0.85 * t), s * lift * 0.6), spot(*curve(t_, t), s * lift * 0.4)
                feather(m, a, a.lerp(b, share), wide * 0.95, out, mat, 0.13, 0.2)


def rock(m, rings, mat, sides=14, seed=0.0):
    rows = []
    for k, (r, z, x, y) in enumerate(rings):
        row = []
        for i in range(sides):
            a = i * TAU / sides
            q = r * (1 + 0.20 * noise.noise((2.1 * cos(a) + seed, 2.1 * sin(a), z * 0.28 + seed)))
            row.append((x + q * cos(a), y + q * sin(a), z))
        rows.append(row)
    m.loft(rows, mat)


def landing():
    R = "winged-statue-landing"
    c = paints(R, (0x8E3E22, 0x4A1C10))
    cloth = plaster(f"{R}.skirt.suit", 0xDDAE8E, 0xA06A50)
    at, size, top = (0.4, 4.0), 0.97, 4.0
    skeleton()
    m = Suit("figure").on("l")
    skin_ = figure(WOMAN, bust=0.30)
    woman(m, c, skin_)
    hips(m, c["skin"])
    for s in "lr":
        leg(m, s, c["skin"], 0.80, rows=15, sides=13)
        foot(m, s, c["skin"], 0.84)
    dress(m, c, skin_, 14.6)
    # A short skirt that clings to the thighs.
    fall = torso([(8.0, 2.85, 2.3, 0.0), (10.5, 2.85, 2.35, 0.0), (12.8, 2.80, 2.35, 0.05), (14.4, 2.2, 1.7, 0.15), (15.6, 1.72, 1.36, 0.08)])
    drape(m, pleats(fall, 0.20, 9, 14.6, 9.0, 0.3), 15.5, lambda u: 8.8 + 0.7 * sin(math.radians(u) * 2 + 1), cloth, sides=40, rows=9, thick=0.16)
    band(m, lambda u, z, d=0.0: fall(u, z, d), 14.7, 15.5, c["blouse"], 0.16)
    body = posed(m, {
        "spine": (-3, 0, 0), "chest": (-4, 0, 6), "neck": (4, 0, 0), "head": (6, 0, 8),
        "upperarm_l": (38, -14, 0), "forearm_l": (-52, 0, 0), "upperarm_r": (-30, 3, 0), "forearm_r": (-8, 0, 0),
        "thigh_l": (-12, -3, 0), "shin_l": (66, 0, 0), "foot_l": (32, 0, 0), "thigh_r": (2, 5, 0), "shin_r": (3, 0, 0)}, size, (at[0], at[1], top - 0.25), 5600)
    p = Prop("wings")
    rock(p, [(4.6, 0, at[0], at[1]), (4.9, 1.2, at[0], at[1]), (4.3, 2.8, at[0] - 0.2, at[1]), (3.2, 4.0, at[0] - 0.8, at[1] + 0.2), (2.0, top, at[0] - 1.2, at[1] + 0.3)], c["rock"], seed=1.7)
    root = lambda s: (at[0] + s * 0.75, at[1] - 1.1, top)
    # Raised behind the back, the longest feathers highest.
    edge, tips = [(0, 17.6), (2.6, 19.0), (4.8, 21.8), (6.0, 24.2)], [(3.0, 11.8), (5.4, 11.2), (8.0, 12.8), (9.6, 16.4), (9.0, 21.0)]
    wing(p, 1, root(1), edge, tips, c, 0.10, 8)
    wing(p, -1, root(-1), edge, tips, c, 0.02, 8)
    finish(body, p, size=1024, angle=50, occlusion=1.8)


def seated():
    R = "winged-statue-seated"
    c = paints(R, (0x7E5630, 0x40281A))
    cloth = coat(f"{R}.skirt.suit", 0xB49670, 0.72, vary=(0x9A9058, 0.4, 0.4), grime=(0x5A4228, 0.9), bevel=0.05, grime_size=2.0)
    c["rock"] = plaster(f"{R}.block.plate", 0x5E5044, 0x2E2620, 0.8)
    sleeve = plaster(f"{R}.sleeve.suit", 0x86603A, 0x4A3220)
    at, size, seat = (-2.6, 3.1), 0.98, 15.4
    skeleton()
    m = Suit("figure").on("l")
    skin_ = figure(WOMAN, bust=0.30)
    woman(m, c, skin_)
    dress(m, c, skin_, 14.2)
    for s in "lr":
        arm(m, s, sleeve, 0.92, 0.52, rows=9, grow=lambda v: 0.26 * smoothstep(0.50, 0.40, v) * smoothstep(0.1, 0.3, v), shape=crumple(0.06, 1.0), slim=True)
    body = posed(m, {
        "spine": (4, 0, 0), "chest": (3, 0, 8), "neck": (-3, 0, 0), "head": (-3, 0, 6),
        "upperarm_l": (30, -30, 0), "forearm_l": (-26, 0, 0), "upperarm_r": (-28, 10, 0), "forearm_r": (-50, 0, 24)}, size, (at[0], at[1], seat - 13.0 * size), 4600)
    p = Prop("wings")
    with p.at((at[0], at[1], 0)):
        rock(p, [(4.6, 0, 0, -1), (4.7, 2, 0, -1), (4.4, 8, 0, -0.9), (4.2, 13.6, 0, -0.6), (3.4, seat - 0.5, 0, -0.3)], c["rock"], seed=4.1)
        # A long skirt falls from the lap over her knees to the ground, where
        # its train spreads beside her over a pale underskirt.
        skirt = Flesh(0.8)
        fall = lambda line, radii, blend=None: skirt.limb(line, radii, "cloth", blend)
        skirt.lump((0, 0.1, 15.9), (2.5, 2.2, 2.1), "cloth")
        skirt.lump((0, 3.2, 6.5), (2.7, 3.6, 7.6), "cloth")
        for s in (-1, 1):
            fall([(1.2 * s, 0.6, 15.8), (1.55 * s, 6.3, 15.4), (1.75 * s, 6.8, 12.5), (1.9 * s, 6.2, 6.0), (2.2 * s, 5.8, 0.8)], [1.75, 1.6, 1.45, 1.4, 1.7])
            fall([(2.0 * s, 1.0, 14.6), (3.0 * s, 1.7, 8.0), (4.1 * s, 2.4, 0.8)], [1.0, 0.75, 1.3], 0.35)
            fall([(2.2 * s, 3.8, 14.2), (3.0 * s, 4.4, 7.0), (4.3 * s, 5.0, 0.6)], [0.8, 0.65, 1.2], 0.3)
        fall([(0, 6.0, 13.6), (0.1, 7.2, 7.0), (0.2, 7.5, 0.6)], [0.6, 0.6, 1.1], 0.3)
        fall([(2.9, 7.0, 12.0), (3.4, 7.4, 6.0), (4.2, 7.4, 0.6)], [0.5, 0.6, 1.0], 0.3)
        fall([(-2.9, 7.0, 12.0), (-3.4, 7.4, 6.0), (-4.2, 7.2, 0.6)], [0.5, 0.6, 1.0], 0.3)
        fall([(3.0, 2.6, 2.6), (6.0, 1.7, 1.5), (8.8, 0.7, 0.9), (10.8, 0.0, 0.5)], [2.6, 2.2, 1.5, 0.7])
        skirt.skin(p, cloth, 0.25, 2300, floor=0.0)
        for s in (-1, 1):
            p.ball((1.9 * s, 7.35, 0.62), (0.8, 1.5, 0.6), c["skin"], sides=10, rings=6)
        under = Flesh(0.5)
        under.limb([(4.0, 4.6, 0.5), (7.0, 3.0, 0.5), (9.6, 1.4, 0.4)], [1.5, 1.4, 0.8], "cloth")
        under.skin(p, c["blouse"], 0.25, 160, floor=0.0)
        # Folded at her sides; the long feathers trail straight back.
        edge, tips = [(0.6, 20.6), (2.6, 20.8), (3.6, 17.4), (2.6, 12.8), (0.6, 8.6)], [(6.4, 16.0), (11.2, 13.8), (13.6, 10.8), (13.8, 7.8), (13.2, 4.6)]
        wing(p, 1, (0.9, -0.9, 0), edge, tips, c, 0.10, 8, 1.0)
        wing(p, -1, (-0.9, -0.9, 0), edge, tips, c, 0.05, 8, 1.0)
    finish(body, p, size=1024, angle=50, occlusion=1.8)


USES = ["creature_parts.py", "flesh_parts.py", "statue_parts.py", "statue_people_parts.py", "civilian_parts.py", "humanoid_parts.py"]
HIDDEN = ["far wing", "face", "hands", "back"]
MODELS = {
    "winged-statue-landing": prop(landing, ["28F201"], HIDDEN),
    "winged-statue-seated": prop(seated, ["28F203"], HIDDEN),
}
