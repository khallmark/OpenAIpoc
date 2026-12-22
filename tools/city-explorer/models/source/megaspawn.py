"""Megaspawn. The unit sprites give the bulk, the four arms and the hoses; the
06MGTRON plate gives the skull, the split claws, the barrels and the toes."""

from beast_parts import *

R = "megaspawn"
C = f"{R}.clay"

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


def cuff(m, at, to, w, h, bone, rings=3):
    """Ribbed collar where a weapon leaves the flesh."""
    a, b = Vector(at), Vector(to)
    keys = [(*a, w * 0.9, h * 0.9, bone)]
    for k in range(rings):
        for f, r in ((0.15, 1.0), (0.6, 1.08), (0.95, 0.97)):
            keys.append((*a.lerp(b, (k + f) / rings), w * r, h * r, bone))
    m.loft([*keys, (*b, w * 0.8, h * 0.8, bone)], C, 14, 1)


def build():
    material(C, 0x9A9A96, 0.7, 0.0)
    arm = rig("rig", both(BONES))
    m = Beast(R)
    trunk = m.loft(TRUNK, C, 32, 2, power=2.5)
    first = len(m.verts)
    skull = m.loft(SKULL, C, 32, 3)
    spots = [[skull(3.75, math.radians(270 + turn), size)[0] for size in (1, 1.2)] for turn in (36, -36)]
    sockets = [(p, (q - p).normalized()) for p, q in spots]
    for v in m.verts[first:]:
        # Two deep eye sockets with a raised rim.
        for eye, d in sockets:
            r = (v - eye).length / 1.75
            v += d * (0.4 * smoothstep(0.7, 1.05, r) * smoothstep(1.6, 1.1, r) - 2.0 * smoothstep(1.0, 0.25, r))

    # The skull: brow, sunken eyes, a clenched grin and the jaw under it.
    m.loft([(0, -3.0, 34.6, 2.5, 1.5, "neck"), (0, -5.0, 33.9, 4.6, 1.9, "neck"), (0, -8.0, 33.2, 3.9, 1.6, "neck"), (0, -10.0, 33.2, 2.4, 1.1, "neck"), (0, -10.7, 33.4, 0.8, 0.5, "neck")], C, 20)
    m.bone = "neck"
    for k in range(-4, 5):
        a = k * 0.27
        x, y = 4.3 * sin(a), -6.6 - 5.0 * cos(a)
        m.loft([(x, y + 0.2, 36.3 - 0.1 * abs(k), 0.55, 0.55, "neck"), (x, y - 0.35, 34.7, 0.42, 0.42, "neck"), (x, y - 0.1, 32.9, 0.03, 0.03, "neck")], C, 7, 1)
        if k < 4:
            x, y = 4.0 * sin(a + 0.135), -6.2 - 4.5 * cos(a + 0.135)
            m.loft([(x, y + 0.2, 33.0, 0.42, 0.42, "neck"), (x, y - 0.1, 34.1, 0.3, 0.3, "neck"), (x, y, 35.2, 0.03, 0.03, "neck")], C, 7, 1)

    for s in ("l", "r"):
        m.on(s)
        # Upper arm: a tall teardrop that ends in a split claw.
        upper = m.loft([(10.4, 7.7, 37.6, 0.6, 1.0, "claw_l"), (10.4, 7.1, 37.8, 2.2, 4.2, "claw_l"), (10.6, 5.0, 38.0, 3.4, 6.3, "claw_l"), (10.9, 2.0, 38.0, 3.8, 6.9, "claw_l"), (11.2, -2.5, 37.8, 3.6, 6.1, "claw_l"),
                        (11.4, -7.0, 37.0, 3.2, 5.0, "claw_l"), (11.6, -11.0, 36.4, 2.6, 3.7, "claw_l"), (11.6, -12.0, 36.3, 1.8, 2.6, "claw_l")], C, 24, 2)
        cuff(m, (11.6, -10.6, 36.4), (11.7, -14.4, 36.1), 2.4, 3.2, "claw_l")
        m.loft([(11.7, -13.6, 37.0, 1.8, 1.6, "claw_l"), (11.75, -15.4, 37.3, 1.95, 1.9, "claw_l"), (11.8, -18.4, 36.7, 1.4, 1.4, "claw_l"), (11.85, -21.8, 35.3, 0.06, 0.06, "claw_l")], C, 12)
        m.loft([(11.7, -13.6, 34.6, 1.5, 0.9, "claw_l"), (11.75, -15.3, 34.1, 1.6, 1.1, "claw_l"), (11.8, -17.6, 34.1, 1.05, 0.8, "claw_l"), (11.8, -19.8, 34.7, 0.05, 0.05, "claw_l")], C, 12)

        # Lower arm: a slimmer bag with four barrels.
        lower = m.loft([(11.6, 7.4, 26.0, 0.5, 0.6, "barrel_l"), (11.7, 6.8, 26.0, 2.0, 2.6, "barrel_l"), (12.0, 3.0, 26.2, 3.2, 4.2, "barrel_l"), (12.4, -3.0, 26.4, 3.2, 3.7, "barrel_l"), (12.8, -8.5, 26.4, 2.7, 2.9, "barrel_l"),
                        (12.9, -11.0, 26.4, 2.0, 2.2, "barrel_l")], C, 20, 2)
        cuff(m, (12.9, -9.8, 26.4), (13.0, -12.8, 26.4), 2.35, 2.5, "barrel_l")
        m.loft([(13.0, -11.6, 26.4, 1.3, 1.4, "barrel_l"), (13.05, -14.6, 26.4, 1.2, 1.3, "barrel_l")], C, 8, 1)
        for x, z in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            m.pipe((13.0 + 1.05 * x, -12.0, 26.4 + 1.1 * z), (13.05 + 1.1 * x, -15.2, 26.4 + 1.15 * z), 1.1, C, "barrel_l", 12)

        # Legs like pillars; every toe is an open tube.
        leg = m.loft([(5.0, 0.8, 22.5, 1.5, 1.5, "hips"), (5.4, 1.0, 21.0, 4.2, 5.6, "hips"), (5.9, 1.2, 17.0, 5.1, 6.7, "thigh_l"), (6.1, 1.5, 12.0, 4.9, 6.4, "thigh_l"), (6.2, 1.5, 8.0, 4.7, 6.1, "shin_l"),
                      (6.25, 0.9, 4.6, 5.1, 7.0, "foot_l"), (6.25, 0.6, 2.0, 5.3, 7.5, "foot_l"), (6.25, 0.6, 0.6, 4.9, 7.0, "foot_l"), (6.25, 0.6, 0.0, 4.2, 6.2, "foot_l")], C, 28, 2, power=2.3)
        for k in (-1, 0, 1):
            m.pipe((6.25 + 3.0 * k, -3.6, 2.6), (6.25 + 3.25 * k, -8.6 + 0.8 * abs(k), 1.85), 1.72, C, "foot_l", 14)
        # The plate shows more stubs on the left leg than on the right.
        for z, a in ((14.2, -52), (10.6, -58), (7.0, -50), (12.4, 215), (8.6, 212))[: 5 if s == "l" else 4]:
            t = 2 + (17 - z) / 5 if z > 12 else 3 + (12 - z) / 4 if z > 8 else 4 + (8 - z) / 3.4
            p, _ = leg(t, math.radians(a))
            q = (p - Vector((6.1, 1.5, p.z))).normalized()
            m.pipe(p - q * 1.0, p + q * 1.7 + Vector((0, 0, 0.3)), 0.95, C, "thigh_l" if z > 11 else "shin_l", 8)

        # Hoses: shoulder to skull, down the back of the arms, round the leg.
        m.hose([(11.0, 1.0, 43.6), (10.6, 0.9, 46.6), (8.6, 0.8, 48.0), (6.6, 0.4, 46.8), (5.4, -0.4, 43.6)], 0.62, C, ("claw_l", "neck"))
        m.hose([(10.8, 5.5, 42.0), (11.6, 8.0, 40.0), (12.2, 9.2, 35.0), (12.4, 9.0, 30.0), (12.2, 7.6, 26.6), (12.0, 5.0, 25.5)], 0.62, C, ("claw_l", "barrel_l"))
        m.hose([(13.0, -11.0, 24.3), (12.9, -6.0, 22.8), (12.4, 1.0, 21.8), (12.0, 6.5, 22.8), (11.9, 8.2, 26.0), (11.9, 8.6, 30.0), (10.8, 5.6, 34.6)], 0.6, C, ("barrel_l", "claw_l"))
        m.hose([(8.0, 6.4, 24.0), (10.6, 8.6, 21.0), (11.6, 7.0, 17.6), (11.6, 2.0, 15.6), (10.4, -2.8, 15.4), (8.4, -3.2, 15.8)], 0.6, C, ("hips", "thigh_l"))
        m.hose([(3.6, 5.6, 41.4), (5.0, 7.8, 39.6), (6.8, 8.3, 36.5), (9.0, 8.2, 32.0), (10.6, 8.0, 27.5), (11.4, 5.0, 25.6)], 0.5, C, ("chest", "barrel_l"))
        for z, y, x in ((41.0, 3.5, 13.4), (37.0, 5.0, 14.2)):
            m.pipe((x - 1.4, y, z), (x + 1.3, y + 0.9, z + 0.7), 0.85, C, "claw_l", 8)

        for path in ([(1.6, 10), (2.6, -12), (3.6, 6), (4.8, -8), (5.8, 4)], [(2.6, -12), (3.2, -40), (4.2, -52)], [(2.0, 60), (3.0, 44), (4.2, 58), (5.4, 48)]):
            m.vein(upper, path, 0.3, C)
        m.vein(lower, [(1.4, 6), (2.4, -10), (3.4, 8)], 0.26, C)
        m.vein(trunk, [(5.4, 48), (4.6, 62), (3.9, 50), (3.1, 66), (2.3, 58)], 0.32, C)
        m.vein(leg, [(1.6, 285), (2.6, 268), (3.6, 288), (4.6, 270)], 0.3, C)
        m.vein(leg, [(2.6, 268), (3.2, 240), (3.9, 246)], 0.24, C)
    bake([m.object(arm)], 512, occlusion=3.0)
    # The game gives it a launcher on the left and a disruptor on the right.
    for s, x in (("l", 1), ("r", -1)):
        socket(f"muzzle_{s}", (13.05 * x, -15.4, 26.4), arm, aim=(0, -1, 0), bone=f"barrel_{s}")
    gait(arm, lead=17, trail=24, knee=(6, 10), lift=9, sway=3, seconds=1.4, drop=0.0, heel=0.2)


USES = ["beast_parts.py"]
MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "blockout", "covers": ["AGENTTYPE_MEGASPAWN"], "rig": "own",
                      "inferred": ["soles", "which arm carries which weapon"]})}
