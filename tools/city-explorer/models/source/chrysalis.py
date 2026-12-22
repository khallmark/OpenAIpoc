"""Chrysalis, both looks. The 03CHRYSL plates give the scaled grub, the
toad-skinned sacs, thin arms, fingers and sores; each look has sprites from
one side only, which give the layout, the swelling and the burst."""

from pod_parts import *

R = "chrysalis"
LOOKS = {
    R: {"art": "chrys1", "sac": ((0, 7.4, 13.5), (4.4, 5.1, 4.1)), "swell": 0.64,
        "grub": ([(0, -11.0, 2.5), (-0.3, -8.4, 3.2), (0.2, -4.6, 3.8), (0.3, -0.6, 4.2), (0.1, 3.4, 4.5), (0, 6.6, 4.2)], (2.4, 3.4, 4.1, 4.2, 3.6, 2.3)),
        "buds": [((1.5, -9.2, 5.5), (2.3, 2.5, 2.1))], "maw": (-0.4, -4.9),
        "legs": [((2.8, 5.2, 11.6), (7.7, -6.7)), ((3.4, 7.2, 11.4), (8.8, -1.9)), ((2.9, 10.2, 11.8), (7.0, 15.5)), ((-3.2, 5.8, 11.5), (-8.4, -1.2)), ((-3.0, 9.8, 11.7), (-7.8, 13.4))]},
    f"{R}-budded": {"art": "chrys2", "sac": ((0, 7.2, 12.4), (4.7, 5.5, 2.7)), "swell": 0.55,
        "grub": ([(0, -9.4, 3.3), (-0.2, -6.6, 4.0), (0, -2.8, 4.2), (0.2, 1.2, 4.3), (0.1, 5.0, 4.7), (0, 8.0, 5.0)], (2.5, 3.2, 3.9, 4.1, 3.8, 2.9)),
        "buds": [((0.6, -10.4, 4.8), (2.5, 2.6, 2.4)), ((-0.5, -6.6, 10.4), (2.2, 2.5, 2.2)), ((1.8, -1.4, 7.0), (2.0, 2.3, 1.7))], "maw": (-1.9, -3.4),
        "legs": [((3.2, 4.4, 10.8), (6.2, -7.8)), ((3.7, 6.4, 10.6), (7.0, -2.0)), ((3.0, 10.4, 10.9), (4.4, 13.8)), ((-3.6, 5.2, 10.7), (-7.6, -3.4)), ((-3.2, 10.2, 10.9), (-8.8, 12.4))]},
}
# They hang from the middle of the collapsed sac, over the grub.
RAGS = [((1.8 * cos(math.radians(a)), 6.0 + 2.2 * sin(math.radians(a)), 0.0), a, long * 1.45, wide * 1.6) for a, long, wide in ((8, 6.4, 1.7), (52, 6.8, 1.6), (96, 6.0, 1.8), (140, 6.6, 1.6), (186, 6.2, 1.7), (228, 6.8, 1.5), (274, 6.0, 1.8), (318, 6.4, 1.6))]
FAR = (7.0, 21.0)


def paints(R, look, spots, sores, maw):
    SAC, GRUB, WET, HORN = (f"{R}.{k}" for k in ("skin", "hide", "gill", "claw"))
    (_, cy, cz), (_, _, rz) = look["sac"]

    def toad(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.24, 0.38, 0.62), 0x8A6A2C, 0.65)
        # A pale front and belly under a dark warty back, which starts at the
        # crease over the front: on the big sac and on every bud.
        up = s.add(s.add(s.z, s.mul(s.add(s.y, -cy), 0.32)), s.mul(s.add(n.noise(0.5, 3), -0.5), 2.2))
        back = s.ramp(up, cz + rz * 0.08, cz + rz * 0.50)
        for (bx, by, bz), (_, _, br) in look["buds"]:
            near = s.near([(bx, by + br * 0.4, bz + br)], br * 0.95, br * 1.55)
            back = n.math("MAXIMUM", back, near)
        s.over(s.ramp(up, cz + rz * 0.35, cz - rz * 0.7), 0xE2CC88, 0.80)
        s.over(s.mul(back, s.add(0.75, s.mul(s.blot(0.5, 0.35, 0.62), 0.25))), 0x2C2608, 0.94)
        grain, warts = s.beads(2.3), s.beads(1.0)
        s.over(s.mul(back, s.ramp(warts, 0.74, 0.94)), 0x94803A, 0.50)
        s.over(s.ramp(grain, 0.55, 0.26), 0x3A2A0C, 0.25)
        s.over(s.mul(s.ramp(s.z, cz - rz - 0.2, cz - rz - 2.5), s.blot(0.5, 0.38, 0.58)), 0x7A602A, 0.75)
        crack = net(s, 0.62, 0.075, 1.1)
        s.over(s.mul(crack, s.blot(0.4, 0.34, 0.52)), 0x3E2A0C, 0.50)
        s.raise_(crack, -0.70)
        s.over(s.ramp(s.z, 1.6, 0.3), 0xA0503A, 0.60)  # reddened fingers
        fold = s.folds(s.add(s.z, s.mul(s.y, 0.45)), 2.7, 2.6, 0.35)
        s.over(s.ramp(fold, 0.24, 0.02), 0x4E3C12, 0.45)
        s.over(s.near(spots, 0.18, 0.62), 0x5A2014, 0.85)
        s.aged(grain, 0x2C2006, 0xE4CC74, low=0.75, high=0.18)
        s.over(s.mul(back, s.add(0.55, s.mul(s.blot(0.7, 0.35, 0.62), 0.45))), 0x2A2408, 0.62)  # the light must not wash out the back
        s.raise_(grain, 0.42)
        s.raise_(s.mul(warts, s.add(0.25, back)), 0.75)
        s.raise_(fold, 0.55)
        s.gloss(s.blot(0.6, 0.45, 0.7), -0.04)
        s.scales(2.0, 0x3A2C0A, 0xFFF0B0, dark=0.45, lit=0.32, depth=0.6)
        return s.done(0.19)

    def grub(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.30, 0.36, 0.62), 0x542224, 0.75)
        s.over(s.blot(0.62, 0.48, 0.66), 0xC87874, 0.60)
        s.over(s.blot(0.42, 0.52, 0.68, distort=0.6), 0x642840, 0.55)
        s.over(s.mul(s.ramp(s.z, 4.0, 7.5), s.blot(0.45, 0.38, 0.58)), 0x8A6A34, 0.35)
        s.over(s.ramp(s.z, 1.8, 0.2), 0x2C0E0C, 0.75)
        ring = s.folds(s.add(s.y, s.mul(n.noise(0.25, 3), 3.0)), 2.3, 0.8, 0.30)
        s.over(s.ramp(ring, 0.30, 0.03), 0x3A140E, 0.65)
        scale = s.beads(2.5)
        # Ochre cords lace the hide, with blisters between them.
        cord, blister = net(s, 0.34, 0.075, 1.6), s.beads(0.85)
        s.over(s.mul(cord, s.blot(0.3, 0.34, 0.50)), 0xA84468, 0.60)
        s.over(s.ramp(blister, 0.72, 0.95), 0xC88878, 0.35)
        s.raise_(cord, 1.30)
        s.raise_(blister, 1.10)
        s.over(s.ramp(scale, 0.55, 0.26), 0x3E1810, 0.55)
        s.over(s.ramp(scale, 0.80, 0.97), 0xD89080, 0.28)
        s.over(s.near(sores, 0.18, 0.66), 0x3A0A0A, 0.85)
        s.over(s.near([maw], 1.3, 2.4), 0x5A1818, 0.80)
        s.aged(scale, 0x260A0C, 0xECA898)
        s.raise_(ring, 1.0)
        s.raise_(scale, 0.50)
        s.gloss(s.blot(0.6, 0.46, 0.68), -0.05)
        s.scales(2.0, 0x2C080E, 0xFFD0C0, dark=0.60, lit=0.55, depth=0.7)
        return s.done(0.24)

    def wet(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(1.1, 0.42, 0.62), 0x4A0A0E, 0.80)
        s.over(s.blot(2.4, 0.56, 0.68), 0xD86058, 0.50)
        s.raise_(s.beads(2.2), 0.8)
        return s.done(0.14)

    material(SAC, 0xA48C36, 0.44, custom=toad, grime=(0x1A1006, 0.85), bevel=0, grime_size=1.7)
    material(GRUB, 0xA85048, 0.42, custom=grub, grime=(0x160606, 0.88), bevel=0, grime_size=1.9)
    material(WET, 0x9A2222, 0.16, custom=wet, grime=(0x180204, 0.80), bevel=0, grime_size=1.2)
    material(HORN, 0xC06048, 0.28, vary=(0xE8C8A0, 2.0, 0.7), grime=(0x3A120A, 0.80), bevel=0, grime_size=0.4)
    return SAC, GRUB, WET, HORN


def chrysalis(R):
    look = LOOKS[R]
    (cx, cy, cz), (rx, ry, rz) = look["sac"]
    path, radii = look["grub"]
    bones = {"root": (None, (0, 0, 0), (0, 0, 1)), "cradle": ("root", (0, cy, cz - rz), (0, cy, cz - rz + 1.5)), "sac": ("cradle", (0, cy, cz - rz * 0.75), (0, cy, cz + 1))}
    for i, (x, y, z) in enumerate(path):
        bones[f"grub_{i}"] = ("root", (x, y, 0), (x, y, 2))
    for i, (p, r) in enumerate(look["buds"]):
        bones[f"bud_{i}"] = (f"grub_{min(range(6), key=lambda j: abs(path[j][1] - p[1]))}", (p[0], p[1], p[2] - r[2] * 0.7), (p[0], p[1], p[2] + 1))
    core = Vector((0, cy, cz + rz + 18))  # the flesh inside, parked clear of the bake
    bones["core"] = ("cradle", tuple(core), tuple(core + Vector((0, 0, 1))))
    legs = []
    for i, (hip, (fx, fy)) in enumerate(look["legs"]):
        hip, foot = Vector(hip), Vector((fx, fy, 0.9))
        side = Vector((1 if fx > 0 else -1, 0, 0))
        knee = hip.lerp(foot, 0.44) + side * 1.7 + Vector((0, 0, 1.0))
        wrist = foot + (hip - foot) * 0.04
        legs.append((hip, knee, wrist, side))
        bones[f"arm_{i}"] = ("cradle", tuple(hip), tuple(knee))
        bones[f"shin_{i}"] = (f"arm_{i}", tuple(knee), tuple(wrist))
        bones[f"hand_{i}"] = (f"shin_{i}", tuple(wrist), (fx, fy - 1.5, 0.3))
    rag_bones(bones, RAGS, FAR)

    # The grub: fat rings, narrowing to a pale snout.
    g = Flesh(1.4)
    for i in range(5):
        a, b, ra, rb = Vector(path[i]), Vector(path[i + 1]), radii[i], radii[i + 1]
        for t in (0.0, 0.5):
            q, r = a.lerp(b, t), lerp(ra, rb, t)
            g.lump(q, (r * 1.14, r * 0.92, r), f"grub_{i if t < 0.5 else i + 1}" if t else f"grub_{i}", 0.75)
    g.lump(path[5], (radii[5],) * 3, "grub_5", 1.0)
    for i, (p, r) in enumerate(look["buds"]):  # a neck under each bud
        g.lump((p[0], p[1], p[2] - r[2] * 0.9), (r[0] * 0.9, r[1] * 0.9, r[2] * 0.9), f"bud_{i}", 1.0)
    mx, my = look["maw"]
    mouth, out = g.on((mx * 0.4, my, 3.5), (mx * 0.18, -0.12, 1))
    g.cut(mouth - out * 0.1, (1.15, 1.45, 1.5), 0.35)

    f = Flesh(1.0)
    f.lump((cx, cy + 0.5, cz + 0.1), (rx, ry * 0.92, rz), "sac")
    f.lump((cx, cy - ry * 0.45, cz - rz * 0.30), (rx * 0.78, ry * 0.55, rz * 0.66), "sac", 1.2)  # it hangs forward
    f.limb([(0, cy - 1.0, cz - rz * 0.7), (0, cy - 2.2, cz - rz - 1.2), (0, cy - 3.0, cz - rz - 3.2)], (2.0, 1.45, 1.05), "cradle", 1.0)
    f.lump((0, cy + 0.4, cz - rz * 0.86), (rx * 0.80, ry * 0.80, 1.05), "cradle", 0.8)
    tips = []
    for i, (hip, knee, wrist, side) in enumerate(legs):
        f.limb([hip, hip.lerp(knee, 0.5) + side * 0.15, knee], (0.90, 0.52, 0.41), f"arm_{i}", 0.7)
        f.limb([knee, knee.lerp(wrist, 0.45) + side * 0.12, wrist], (0.41, 0.36, 0.30), f"shin_{i}", 0.3)
        away = Vector((wrist.x - hip.x, wrist.y - hip.y, 0)).normalized()
        for k, spread in enumerate((-62, -20, 18, 58)):
            d = Matrix.Rotation(math.radians(spread), 3, "Z") @ away
            long = (1.9, 2.5, 2.4, 1.8)[k]
            mid, tip = wrist + d * long * 0.5 + Vector((0, 0, 0.10)), wrist + d * long + Vector((0, 0, 0.30 - wrist.z))
            f.limb([wrist, mid, tip], (0.31, 0.22, 0.15), f"hand_{i}", 0.16)
            tips.append((f"hand_{i}", tip, d))
    b = Flesh(0.8)
    for i, (p, r) in enumerate(look["buds"]):
        b.lump(p, r, f"bud_{i}")
        x, y, z = p
        b.lump((x * 0.9, y - r[1] * 0.45, z - r[2] * 0.40), (r[0] * 0.72, r[1] * 0.60, r[2] * 0.62), f"bud_{i}", 0.6)
        b.limb([(x * 0.9, y - r[1] * 0.80, z - r[2] * 0.55), (x * 0.9, y - r[1] * 1.06, z - r[2] * 0.85), (x * 0.9, y - r[1] * 1.12, z - r[2] * 1.25)], (0.42, 0.26, 0.12), f"bud_{i}", 0.45)
    h = Flesh(0.7)
    for x, y, z, r in ((0, 0, 0, 2.6), (2.0, 1.2, 0.1, 1.7), (-1.9, 1.4, 0.3, 1.8), (0.5, 3.0, -0.1, 1.7), (1.5, -2.0, 0.0, 1.8), (-1.6, -1.9, 0.3, 1.6), (0.3, 0.6, 1.8, 1.3), (-0.9, -0.6, 1.7, 1.1)):
        h.lump(core + Vector((x, y, z)), (r, r, r * 0.8), "core")

    spots = [f.on((0, cy, cz), (sin(a) * cos(e), -cos(a) * cos(e), sin(e))) for a, e in ((0.2, 0.0), (0.7, 0.25), (1.1, -0.1), (1.7, 0.2), (-0.5, 0.2), (-1.0, -0.05), (-1.5, 0.25), (2.4, 0.1), (-2.2, 0.15), (0.45, -0.25), (-0.15, 0.5))]
    sores = [g.on((0, y, 3.8), (sin(math.radians(a)), 0.05, cos(math.radians(a)))) for y, a in ((-7.2, 72), (-5.6, 58), (-3.8, 74), (-2.0, 56), (0.2, 70), (2.2, 52), (4.2, 72), (-6.4, -66), (-4.0, -56), (-1.6, -72), (0.8, -54), (3.2, -68), (0.6, 14), (2.6, -12))]
    SAC, GRUB, WET, HORN = paints(R, look, [p for p, _ in spots], [p for p, _ in sores], mouth)

    arm = rig("rig", bones)
    m = Mesh(R)
    g.skin(m, GRUB, 0.24, 4000, soft=1.0, floor=0.0, inside=WET)
    f.skin(m, SAC, 0.16, 5000, soft=0.45, floor=0.0)
    b.skin(m, SAC, 0.17, 480 * len(look["buds"]), soft=0.5)
    h.skin(m, WET, 0.26, 700, soft=0.5)
    for i, (p, r) in enumerate(look["buds"]):  # the plate's frown on each sac
        m.bone = f"bud_{i}"
        seam(b, m, [(p, (sin(a), -cos(a), 0.52 - 0.62 * a * a)) for a in (-1.05, -0.55, 0, 0.55, 1.05)], 0.20, SAC, 6)
    skin = len(m.verts)
    for e, w in ((0.42, 1.20), (0.74, 0.80)):
        seam(f, m, [((0, cy - 0.5, cz), (sin(a), -cos(a), e - 0.34 * a * a)) for a in (-w, -w / 2, 0, w / 2, w)], 0.30, SAC, 6)
    for p, q in spots:
        pit(m, p, q, 0.15, SAC, WET, 9)
    ride(f, m, skin, 0.45)
    skin = len(m.verts)
    for p, q in sores:
        pit(m, p, q, 0.20, GRUB, WET, 9)
    m.xf = Matrix.Translation(mouth) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m.lathe([(-0.9, 1.75), (0.0, 1.62), (0.30, 1.35), (0.18, 1.08), (-0.5, 0.95)], GRUB, axis="z", sides=20, caps=False, flow=1, squash=(0.92, 1.12))
    m.xf = Matrix()
    ride(g, m, skin, 1.0)
    for i, (hip, knee, wrist, side) in enumerate(legs):  # torn webs hang from the arms
        m.bone = f"arm_{i}"
        for t in (0.45, 0.8):
            p = hip.lerp(knee, t)
            horn(m, [p + Vector((0, 0, -0.25)), p + side * 0.2 + Vector((0, 0.15, -0.9)), p + side * 0.1 + Vector((0, 0.35, -1.7 + 0.4 * t))], 0.26, SAC, 6)
        m.ball(knee, (0.52, 0.52, 0.56), SAC, 8, 6)
    for bone, p, d in tips:
        m.bone = bone
        horn(m, [p - d * 0.10 + Vector((0, 0, 0.02)), p + d * 0.32 + Vector((0, 0, 0.05)), p + d * 0.62 + Vector((0, 0, -0.18))], 0.15, HORN, 5)
    rag_mesh(m, RAGS, FAR, SAC, WET)
    ob = m.object(arm)
    bake_hide(ob, 1024, occlusion=2.4)

    def solve(v):
        body = carry(bones, "cradle", v["tilt"], v["hang"])
        k = v["swell"]
        pose = {"cradle": {"turn": v["tilt"], "move": v["hang"]}, "sac": {"turn": v["loll"], "size": (v["wide"] * (1 + look["swell"] * k), v["wide"] * (1 + look["swell"] * k), v["tall"] * (1 + 0.10 * k))}}
        for i in range(6):
            t = v["pulse"][i]
            pose[f"grub_{i}"] = {"size": (v["fat"] * (1 + 0.6 * t), 1 + 0.3 * t, v["high"] * (1 + t)), "move": (v["squirm"][i], 0, 0)}
        for i in range(len(look["buds"])):
            t = v["buds"]
            pose[f"bud_{i}"] = {"size": (t, t, t * v["droop"]), "turn": (v["nod"] * (1 if i % 2 else -1), 0, 0)}
        for i, (hip, knee, wrist, side) in enumerate(legs):
            out_ = v["out"]
            goal = Vector((wrist.x * out_, wrist.y + (wrist.y - cy) * (out_ - 1), wrist.z)) + Vector((0, 0, v.get(f"lift_{i}", 0.0)))
            bend = side + Vector((0, 0, v["knee"]))
            pose |= reach(bones, f"arm_{i}", f"shin_{i}", goal, bend, body)
            up = body.to_3x3() @ rotation(pose[f"arm_{i}"]) @ rotation(pose[f"shin_{i}"])
            pose[f"hand_{i}"] = up.inverted().to_quaternion()
        k = v["gore"]
        pose["core"] = {"size": (k, k, k * v["mound"]), "move": tuple(Vector((0, cy, cz - rz * 0.55)) - core)}
        return pose | rag_pose(RAGS, FAR, v["rags"], v["fly"], v["drape"])

    calm = {"hang": (0, 0, 0), "tilt": (0, 0, 0), "loll": (0, 0, 0), "swell": 0.0, "wide": 1.0, "tall": 1.0, "pulse": (0,) * 6, "squirm": (0,) * 6, "fat": 1.0, "high": 1.0, "buds": 1.0, "droop": 1.0, "nod": 0.0, "out": 1.0, "rags": 0.0, "fly": cz - 1.0, "drape": 0.0, "knee": 0.55, "gore": 0.45, "mound": 0.8}

    def breathe(x):
        """The sac fills, holds and empties; the grub squirms under it."""
        k = smoothstep(0.0, 0.42, x) * (1 - smoothstep(0.58, 0.97, x))
        w = lambda n, p=0.0: sin(TAU * (n * x + p))
        c = lambda n, p=0.0: w(n, p) - w(0, p)
        return solve(calm | {"swell": k, "hang": (0.15 * c(1, 0.1), 0, -0.55 * k), "tilt": (-2.5 * k, 1.5 * c(1, 0.1), 0), "loll": (2.0 * c(2, 0.2), 2.4 * c(1, -0.05), 0), "pulse": tuple(0.05 * c(2, -0.13 * i) for i in range(6)),
                             "squirm": tuple(0.32 * c(1, 0.17 * i) for i in range(6)), "buds": 1 + 0.05 * c(2, 0.4), "nod": 4 * c(1, 0.3)})
    heap = calm | {"hang": (0.3, -1.0, -5.7), "tilt": (-7, 6, 0), "wide": 1.22, "tall": 0.24, "loll": (0, 0, 12), "fat": 1.12, "high": 0.62, "buds": 1.03, "droop": 1.10, "out": 1.16, "rags": 1.0, "fly": 5.8, "drape": 30.0, "knee": -0.35, "gore": 1.05, "mound": 0.75, "squirm": (0.5, 0.3, 0, -0.2, -0.3, -0.2)}
    die = track([
        (0.00, "l", calm),
        (0.12, "s", {"swell": 1.05, "tall": 1.06, "hang": (0, 0, 0.35), "tilt": (0, 0, 0)}),
        (0.20, "i", {"swell": 1.30, "tall": 1.14, "wide": 1.0, "hang": (0, 0, 0.6), "rags": 0.03, "gore": 0.80, "mound": 1.0, "pulse": (0.10, 0.06, 0, -0.04, 0, 0.05)}),
        (0.32, "o", {"swell": 0.45, "tall": 0.42, "wide": 1.10, "hang": (0.2, -0.3, -0.6), "tilt": (6, -5, 0), "rags": 0.72, "fly": cz + 1.5, "drape": -40.0, "gore": 1.05, "mound": 1.35}),
        (0.54, "i", {"swell": 0.10, "tall": 0.32, "wide": 1.18, "hang": (0.2, -0.6, -2.2), "rags": 0.95, "fly": cz - 2.5, "drape": 12.0, "mound": 1.0, "pulse": (0.0, 0.08, 0.10, 0.04, 0, 0)}),
        (0.86, "i", heap | {"hang": (0.3, -1.0, -6.0), "tall": 0.19, "high": 0.55, "swell": 0.0, "rags": 1.05, "drape": 42.0, "mound": 0.62}),
        (0.99, "o", {"hang": (0.3, -1.0, -5.4), "tall": 0.29, "high": 0.70, "drape": 28.0, "mound": 0.82, "pulse": (0,) * 6}),
        (1.60, "s", heap)], lag={"droop": 0.05, "buds": 0.05, "drape": 0.03})
    act(arm, "idle", 2.8, breathe, loop=True)
    act(arm, "die", 1.7, lambda t: solve(die(t)))
    hold(arm, "dead", solve(heap))


MODELS = {r: (lambda r=r: chrysalis(r), {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_CHRYSALIS"], "rig": "own", "art": LOOKS[r]["art"],
                                         "inferred": ["the sides the single sprite view does not show", "underside", "motion between the original frames"]}) for r in LOOKS}
USES = ["creature_parts.py", "flesh_parts.py", "pod_parts.py"]
