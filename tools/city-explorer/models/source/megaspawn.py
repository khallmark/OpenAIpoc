"""Megaspawn. The unit sprites give the bulk, the four arms and the hoses; the
06MGTRON plate gives the skull, the split claws, the barrels and the toes."""

from beast_parts import *
from motion_parts import *

R = "megaspawn"
HIDE, VEIN, CLAW, PLATE, GILL = (f"{R}.{s}" for s in ("hide", "vein", "claw", "plate", "gill"))

BONES = {
    "root": (None, (0, 0, 0), (0, 0, 2)),
    "hips": ("root", (0, 0.5, 18), (0, 0.5, 25)),
    "chest": ("hips", (0, 0.5, 25), (0, 0.5, 40)),
    "neck": ("chest", (0, 0, 40.5), (0, -5, 39.5)),
    "claw_l": ("chest", (9.5, 3, 38), (11.6, -12, 35.7)),
    "barrel_l": ("chest", (10.5, 4, 27), (13.1, -12, 26.4)),
    "thigh_l": ("hips", (6.0, 1.0, 19), (6.1, 1.4, 11)),
    "shin_l": ("thigh_l", (6.1, 1.4, 11), (6.25, 1.0, 4.5)),
    "foot_l": ("shin_l", (6.25, 1.0, 4.5), (6.25, -6, 1.5)),
}

TRUNK = [
    (0, 0.2, 14.6, 1.0, 1.0, "hips"), (0, 0.2, 15.6, 5.5, 5.0, "hips"), (0, 0.1, 19, 9.3, 7.4, "hips"), (0, 0.0, 24, 10.8, 8.2, "hips"), (0, 0.0, 30, 11.0, 8.4, "chest"),
    (0, 0.2, 36, 10.4, 8.0, "chest"), (0, 1.3, 41, 9.0, 6.4, "chest"), (0, 3.0, 43.6, 7.8, 4.4, "chest"), (0, 3.9, 44.8, 6.4, 2.6, "chest"), (0, 4.1, 45.1, 4.6, 1.2, "chest"),
]
SKULL = [
    (0, 2.6, 40.8, 2.0, 1.0, "chest"), (0, 1.8, 41.0, 6.2, 3.6, "neck"), (0, -1.4, 41.3, 7.2, 4.6, "neck"), (0, -5.0, 39.9, 6.7, 4.7, "neck"), (0, -8.4, 38.2, 5.5, 4.0, "neck"),
    (0, -10.8, 36.9, 4.2, 2.9, "neck"), (0, -12.0, 36.0, 2.6, 1.5, "neck"), (0, -12.3, 35.7, 1.2, 0.6, "neck"),
]

BONES = both(BONES)


def cuff(m, at, to, w, h, bone, rings=3):
    """Ribbed collar where a weapon leaves the flesh."""
    a, b = Vector(at), Vector(to)
    keys = [(*a, w * 0.9, h * 0.9, bone)]
    for k in range(rings):
        for f, r in ((0.15, 1.0), (0.6, 1.08), (0.95, 0.97)):
            keys.append((*a.lerp(b, (k + f) / rings), w * r, h * r, bone))
    m.loft([*keys, (*b, w * 0.8, h * 0.8, bone)], VEIN, 14, 1)


def paints(eyes):
    leather(HIDE, 0xA06A46, 0x56283A, 0xD8A468, 0x4E2C5C, grain=2.5, folds=0.35, size=1.9, height=(4, 44), grime=(0x1E0D18, 0.95), rough=0.40, bump=0.6, web=(0x7C6A9C, 0.16, 0.055, (0.40, 0.52)), sockets=[(eye, 1.25) for eye, _ in eyes])

    def cord(n, c, r):
        ring = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.new("SeparateXYZ", {0: n.pos}).outputs[2], 9.0)), 0.5), 0.5)
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.9, 4), 0.38, 0.66), 0.7), c, rgb(0x8E84AA))
        return n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, ring), 0.35), c, rgb(0x241030)), r, (n.math("ADD", n.math("MULTIPLY", ring, 0.4), n.noise(2.4, 4)), 0.1)
    material(VEIN, 0x5A4274, 0.34, 0.0, custom=cord, grime=(0x1C0A22, 0.8), bevel=0, grime_size=1.2)

    def horn(n, c, r):
        streak = n.noise(1.0, 5, n.scaled((2.6, 0.35, 2.6)), 0.65)
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.36, 0.68), 0.6), c, rgb(0x75644E))
        return c, r, (streak, 0.05)
    material(CLAW, 0xC2B6A0, 0.26, 0.0, custom=horn, grime=(0x3A2418, 0.75), bevel=0, grime_size=1.0)
    material(PLATE, 0x8C8E9C, 0.36, 0.55, vary=(0x5E6072, 1.1, 0.7), grime=(0x201A2A, 0.8), bevel=0.06, wear=(0xC6C8D2, 0.5), grime_size=0.8)
    material(GILL, 0x1C0A18, 0.3, 0.0, vary=(0x3A1024, 0.9, 0.8), bevel=0)


def clips(act):
    """The original frames set the poses: ten for the walk, three for each
    shot at five heights and ten for the fall."""
    rest = {}
    slow = {"claw_l": 0.10, "claw_r": 0.14, "barrel_l": 0.16, "barrel_r": 0.12, "neck": 0.08}
    breath = {"chest": (1.6, 0, 0), "neck": (-3, 0, 4), "move": (0.25, 0, -0.35), "hips": (0, 0.8, 0), "claw_l": (3, 0, 0), "claw_r": (2, 0, 0), "barrel_l": (-3, 0, 0), "barrel_r": (-2, 0, 0)}
    shift = {"chest": (0.4, 0, -1.5), "neck": (2, 0, -5), "move": (-0.3, 0, -0.15), "hips": (0, -0.8, 0), "claw_l": (-2, 0, 0), "claw_r": (1, 0, 0), "barrel_l": (1, 0, 0), "barrel_r": (-2, 0, 0)}
    act.play("idle", [(0, rest), (1.5, breath), (2.8, {}), (4.0, shift), (5.2, rest)], loop=True, lag=slow)

    # Left foot, starting at the original stride; the right is half a cycle on.
    foot = [(0, -4.4, 0.4, -6), (0, -5.0, 0, 0), (0, -2.6, 0, 0), (0, -0.2, 0, 0), (0, 2.2, 0, 0), (0, 4.6, 0.2, 8), (0, 7.0, 0.8, 20), (0, 6.4, 1.6, 26), (0, 2.4, 1.9, 12), (0, -1.6, 1.3, -2)]
    drop, sway = [-0.9, -1.5, -0.8, -0.1, -0.3] * 2, [0.2, 0.7, 1.0, 0.9, 0.5, -0.2, -0.7, -1.0, -0.9, -0.5]
    walk = []
    for k in range(10):
        turn = cos((k - 1) * TAU / 10)
        walk.append((k * 0.14, {
            "move": (sway[k], 0, drop[k]), "hips": (0, -1.6 * sway[k], -4 * turn), "chest": (-1.2 * drop[k], 2.6 * sway[k], 6 * turn), "neck": (1.5 * drop[k], 0, -3 * turn), "ankle_l": foot[k], "ankle_r": foot[(k + 5) % 10],
            "claw_l": (3 * turn - 1.8 * drop[k], 0, 0), "claw_r": (-3 * turn - 1.8 * drop[k], 0, 0), "barrel_l": (4 * turn + 2 * drop[k], 0, 0), "barrel_r": (-4 * turn + 2 * drop[k], 0, 0)}))
    act.play("walk", [*walk, (10 * 0.14, walk[0][1])], loop=True, lag={k: v * 0.6 for k, v in slow.items()})

    # Plants itself, then the lower arms kick one after the other.
    for name, claw, barrel, body in (("", 0, 0, 0), ("_up1", -13, -14, -2), ("_up2", -27, -30, -4), ("_down1", 11, 11, 2), ("_down2", 23, 23, 4)):
        aim = {"chest": (body, 0, 0), "neck": (body, 0, 0), **pair(claw=(claw, 0, 0), barrel=(barrel, 0, 0))}
        act.play("aim" + name, [(0, aim), (0.1, aim)])
        kick = lambda l, r: {**aim, "move": (0, 0.35 * (l + r), -0.25 * (l + r)), "chest": (body - 1.8 * (l + r), 0, 2.5 * (r - l)), "neck": (body + 2 * (l + r), 0, 0), "barrel_l": (barrel - 7 * l, 0, 0), "barrel_r": (barrel - 7 * r, 0, 0),
                             "move:barrel_l": (0, 1.6 * l, 0), "move:barrel_r": (0, 1.6 * r, 0), "claw_l": (claw - 3 * l, 0, 0), "claw_r": (claw - 3 * r, 0, 0)}
        act.play("fire" + name, [(0, aim), (0.05, kick(0.2, 1)), (0.17, kick(1, 0.45)), (0.36, kick(0.3, 0.1)), (0.62, aim)])

    # The knees give way, it drops on them, and then the great arms sag.
    def down(hips, chest, neck, claw, barrel, thigh, shin, foot, back, turn=0):
        # Folded legs this thick only fit when the thighs slide back.
        slide = smoothstep(80, 150, shin)
        return {**{f"move:thigh_{s}": (0, 6.5 * slide, 2.0 * slide) for s in "lr"}, "hips": (hips, 0, 0), "chest": (chest, 0, turn), "neck": (neck, 0, 0), "move": (0, back, 0), "thigh_l": (thigh - 2, -5, 0), "thigh_r": (thigh + 2, 5, 0), "shin_l": (shin, 0, 0), "shin_r": (shin - 4, 0, 0), "foot_l": (foot, 0, 0), "foot_r": (foot, 0, 0),
                "claw_l": (claw, 0, 0), "claw_r": (claw + 3, 0, 0), "barrel_l": (barrel, 0, 0), "barrel_r": (barrel + 4, 0, 0)}
    fall = [(0, rest), (0.18, down(-1, -3, -5, -5, -4, -7, 14, -7, 0.3)), (0.36, down(1, 0, 2, 0, 0, -11, 26, -14, 0.8)), (0.54, down(3, 1, 4, 0, 0, -20, 58, -8, 1.2, 2)), (0.70, down(4, 1, 4, -2, -3, -36, 98, 10, 1.4, 2)),
            (0.86, down(3, 3, 7, 6, 6, -50, 138, 34, 1.2)), (0.98, down(3, 2, 3, 2, 2, -52, 141, 34, 1.0)), (1.12, down(3, 3, 5, 4, 4, -52, 141, 34, 1.0)), (1.42, down(6, 14, 14, 30, 24, -62, 150, 32, -0.6)),
            (1.76, down(10, 32, 26, 38, 29, -70, 158, 28, -3.0)), (1.88, down(9, 29, 22, 34, 25, -68, 156, 28, -3.2)), (2.1, down(10, 32, 26, 38, 29, -70, 158, 28, -3.0))]
    act.play("fall", fall, legs=False, floor="rest", lag={"barrel_l": 0.03, "barrel_r": 0.05, "neck": 0.04})
    end = fall[-1][1]
    act.play("dead", [(0, end), (0.1, end)], legs=False, floor="rest")
    act.play("rise", [(0, end), (0.5, fall[8][1]), (0.95, fall[7][1]), (1.4, fall[4][1]), (1.8, fall[2][1]), (2.1, down(0, -2, -4, -3, -3, -3, 6, -3, 0.2)), (2.4, rest)], legs=False, floor="rest", lag={"barrel_l": 0.05, "barrel_r": 0.08, "neck": 0.05})


def build():
    m = Beast(R)
    # Two deep eye sockets with a raised rim.
    skull = m.skin(SKULL)
    spots = [[skull(3.75, math.radians(270 + turn), size)[0] for size in (1, 1.2)] for turn in (36, -36)]
    eyes = [(p, (q - p).normalized()) for p, q in spots]
    paints(eyes)
    arm = rig("rig", BONES)
    trunk = m.loft(TRUNK, HIDE, 32, 2, power=2.5, mask=lambda t: 0.12 + 0.6 * smoothstep(5.0, 1.0, t))
    first = len(m.verts)
    m.loft(SKULL, HIDE, 32, 3)
    for v in m.verts[first:]:
        for eye, d in eyes:
            r = (v - eye).length / 1.75
            v += d * (0.4 * smoothstep(0.7, 1.05, r) * smoothstep(1.6, 1.1, r) - 1.3 * smoothstep(1.1, 0.0, r))

    # The skull: brow, sunken eyes, an open grin with purple gums and the jaw.
    m.loft([(0, -3.0, 33.4, 2.5, 1.5, "neck"), (0, -5.0, 32.7, 4.6, 1.8, "neck"), (0, -8.0, 32.0, 4.1, 1.5, "neck"), (0, -10.4, 32.0, 2.6, 1.1, "neck"), (0, -11.2, 32.3, 0.8, 0.5, "neck")], HIDE, 20, mask=0.45)
    m.bone = "neck"
    m.ball((0, -6.4, 34.6), (3.7, 4.0, 1.9), GILL, 12, 6)
    row = lambda k, r, z: (r * sin(k * 0.27), -6.4 - 1.12 * r * cos(k * 0.27), z)
    for r, z, up in ((4.5, 36.1, 1), (4.2, 33.0, -1)):
        m.tube([row(k, r, z) for k in range(-5, 6)], lambda t: 0.62, VEIN, 5)
        for k in range(-4, 5):
            k += 0.0 if up > 0 else 0.5
            if k < 4.4:
                long = 1.9 - 0.12 * abs(k) + (0.4 if abs(k) in (2, 1.5) else 0)
                m.loft([(*row(k, r, z), 0.5, 0.5, "neck"), (*row(k, r + 0.3, z - up * long * 0.55), 0.42, 0.42, "neck"), (*row(k, r, z - up * long), 0.03, 0.03, "neck")], CLAW, 6, 1)

    for s in ("l", "r"):
        m.on(s)
        # Upper arm: a tall teardrop that ends in a split claw.
        upper = m.loft([(10.4, 7.7, 37.6, 0.6, 1.0, "claw_l"), (10.4, 7.1, 37.8, 2.2, 4.2, "claw_l"), (10.6, 5.0, 38.0, 3.4, 6.3, "claw_l"), (10.9, 2.0, 38.0, 3.8, 6.9, "claw_l"), (11.2, -2.5, 37.8, 3.6, 6.1, "claw_l"),
                        (11.4, -7.0, 37.0, 3.2, 5.0, "claw_l"), (11.6, -11.0, 36.4, 2.6, 3.7, "claw_l"), (11.6, -12.0, 36.3, 1.8, 2.6, "claw_l")], HIDE, 24, 2, mask=lambda t: 0.85 * smoothstep(3.2, 6.4, t))
        cuff(m, (11.6, -10.6, 36.4), (11.7, -14.4, 36.1), 2.4, 3.2, "claw_l")
        m.loft([(11.7, -13.6, 37.0, 1.8, 1.6, "claw_l"), (11.75, -15.4, 37.3, 1.95, 1.9, "claw_l"), (11.8, -18.4, 36.7, 1.4, 1.4, "claw_l"), (11.85, -21.8, 35.3, 0.06, 0.06, "claw_l")], CLAW, 12)
        m.loft([(11.7, -13.4, 34.4, 1.5, 1.0, "claw_l"), (11.75, -15.4, 33.5, 1.6, 1.15, "claw_l"), (11.8, -17.8, 33.2, 1.1, 0.8, "claw_l"), (11.8, -20.2, 33.7, 0.05, 0.05, "claw_l")], CLAW, 12)

        # Lower arm: a slimmer bag with four barrels.
        lower = m.loft([(11.6, 7.4, 26.0, 0.5, 0.6, "barrel_l"), (11.7, 6.8, 26.0, 2.0, 2.6, "barrel_l"), (12.0, 3.0, 26.2, 3.2, 4.2, "barrel_l"), (12.4, -3.0, 26.4, 3.2, 3.7, "barrel_l"), (12.8, -8.5, 26.4, 2.7, 2.9, "barrel_l"),
                        (12.9, -11.0, 26.4, 2.0, 2.2, "barrel_l")], HIDE, 20, 2, mask=lambda t: 0.25 + 0.6 * smoothstep(2.4, 4.8, t))
        cuff(m, (12.9, -9.8, 26.4), (13.0, -12.8, 26.4), 2.35, 2.5, "barrel_l")
        m.loft([(13.0, -11.6, 26.4, 1.3, 1.4, "barrel_l"), (13.05, -14.6, 26.4, 1.2, 1.3, "barrel_l")], PLATE, 8, 1)
        for x, z in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            m.pipe((13.0 + 1.05 * x, -12.0, 26.4 + 1.1 * z), (13.05 + 1.1 * x, -15.2, 26.4 + 1.15 * z), 1.1, PLATE, "barrel_l", 12, GILL)

        # Legs like pillars; every toe is an open tube.
        leg = m.loft([(5.0, 0.8, 22.5, 1.5, 1.5, "hips"), (5.4, 1.0, 21.0, 4.2, 5.6, "hips"), (5.9, 1.2, 17.0, 5.1, 6.7, "thigh_l"), (6.1, 1.5, 12.0, 4.9, 6.4, "thigh_l"), (6.2, 1.5, 8.0, 4.7, 6.1, "shin_l"),
                      (6.25, 0.9, 4.6, 5.1, 7.0, "foot_l"), (6.25, 0.6, 2.0, 5.3, 7.5, "foot_l"), (6.25, 0.6, 0.6, 4.9, 7.0, "foot_l"), (6.25, 0.6, 0.0, 4.2, 6.2, "foot_l")], HIDE, 28, 2, power=2.3, mask=lambda t: 0.55 - 0.35 * smoothstep(1.0, 3.0, t) + 0.5 * smoothstep(3.8, 6.0, t))
        for k in (-1, 0, 1):
            m.pipe((6.25 + 3.0 * k, -3.6, 2.6), (6.25 + 3.25 * k, -8.6 + 0.8 * abs(k), 1.85), 1.72, VEIN, "foot_l", 14, GILL)
        # The plate shows more stubs on the left leg than on the right.
        for z, a in ((14.2, -52), (10.6, -58), (7.0, -50), (12.4, 215), (8.6, 212))[: 5 if s == "l" else 4]:
            t = 2 + (17 - z) / 5 if z > 12 else 3 + (12 - z) / 4 if z > 8 else 4 + (8 - z) / 3.4
            p, weight = leg(t, math.radians(a))
            q = (p - Vector((6.1, 1.5, p.z))).normalized()
            # Follow the skin across the knee, including when the legs fold under the body.
            first = len(m.verts)
            m.pipe(p - q * 1.0, p + q * 1.7 + Vector((0, 0, 0.3)), 0.95, VEIN, "shin_l", 8, GILL)
            for i in range(first, len(m.verts)):
                m.weights[i] = weight

        # Hoses: shoulder to skull, down the back of the arms, round the leg.
        m.hose([(11.0, 1.0, 43.6), (10.6, 0.9, 46.6), (8.6, 0.8, 48.0), (6.6, 0.4, 46.8), (5.4, -0.4, 43.6)], 0.62, VEIN, ("claw_l", "neck"))
        m.hose([(10.8, 5.5, 42.0), (11.6, 8.0, 40.0), (12.2, 9.2, 35.0), (12.4, 9.0, 30.0), (12.2, 7.6, 26.6), (12.0, 5.0, 25.5)], 0.62, VEIN, ("claw_l", "barrel_l"))
        m.hose([(13.0, -11.0, 24.3), (12.9, -6.0, 22.8), (12.4, 1.0, 21.8), (12.0, 6.5, 22.8), (11.9, 8.2, 26.0), (11.9, 8.6, 30.0), (10.8, 5.6, 34.6)], 0.6, VEIN, ("barrel_l", "claw_l"))
        m.hose([(8.0, 6.4, 24.0), (10.6, 8.6, 21.0), (11.6, 7.0, 17.6), (11.6, 2.0, 15.6), (10.4, -2.8, 15.4), (8.4, -3.2, 15.8)], 0.6, VEIN, ("hips", "thigh_l"))
        m.hose([(3.6, 5.6, 41.4), (5.0, 7.8, 39.6), (6.8, 8.3, 36.5), (9.0, 8.2, 32.0), (10.6, 8.0, 27.5), (11.4, 5.0, 25.6)], 0.5, VEIN, ("chest", "barrel_l"))
        for z, y, x in ((41.0, 3.5, 13.4), (37.0, 5.0, 14.2)):
            m.pipe((x - 1.4, y, z), (x + 1.3, y + 0.9, z + 0.7), 0.85, VEIN, "claw_l", 8, GILL)

        for path in ([(1.6, 10), (2.6, -12), (3.6, 6), (4.8, -8), (5.8, 4)], [(2.6, -12), (3.2, -40), (4.2, -52)], [(2.0, 60), (3.0, 44), (4.2, 58), (5.4, 48)]):
            m.vein(upper, path, 0.3, VEIN)
        m.vein(lower, [(1.4, 6), (2.4, -10), (3.4, 8)], 0.26, VEIN)
        m.vein(trunk, [(5.4, 48), (4.6, 62), (3.9, 50), (3.1, 66), (2.3, 58)], 0.32, VEIN)
        m.vein(leg, [(1.6, 285), (2.6, 268), (3.6, 288), (4.6, 270)], 0.3, VEIN)
        m.vein(leg, [(2.6, 268), (3.2, 240), (3.9, 246)], 0.24, VEIN)
    bared(bake([m.object(arm)], 2048, occlusion=3.0))
    # The game gives it a launcher on the left and a disruptor on the right.
    for s, x in (("l", 1), ("r", -1)):
        socket(f"muzzle_{s}", (13.05 * x, -15.4, 26.4), arm, aim=(0, -1, 0), bone=f"barrel_{s}")
    clips(Motion(arm, m, BONES))


USES = ["beast_parts.py", "motion_parts.py"]
MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_MEGASPAWN"], "rig": "own",
                      "inferred": ["soles", "which arm carries which weapon"]})}
