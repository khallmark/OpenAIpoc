"""Anthropod. The 01ANTHPD plate gives the hunched head, the fanged mouth
between two tubes, the claws and the corded hide; the unit sprites give the
proportions and the ridge down the back."""

from beast_parts import *
from floor_parts import keep, padded, settle
from humanoid_parts import skeleton, sockets

R = "anthropod"
HIDE, VEIN, CLAW, GILL, EYE, TOOTH = (f"{R}.{s}" for s in ("hide", "vein", "claw", "gill", "visor", "tooth.claw"))

TRUNK = [
    (0, 0.30, 12.7, 0.3, 0.3, "hips"), (0, 0.30, 13.0, 1.9, 1.60, "hips"), (0, 0.28, 13.8, 2.72, 2.28, "hips"), (0, 0.28, 15.2, 2.90, 2.55, "spine"), (0, 0.36, 16.6, 3.10, 2.70, "spine"),
    (0, 0.48, 18.0, 3.46, 2.88, "chest"), (0, 0.62, 19.6, 3.86, 3.06, "chest"), (0, 0.80, 21.0, 3.84, 2.86, "chest"), (0, 1.00, 22.3, 3.30, 2.62, "chest"), (0, 1.05, 23.5, 2.45, 2.15, "chest"), (0, 0.95, 24.3, 0.9, 0.9, "chest"),
]
HEAD = [
    (0, 0.25, 19.3, 0.4, 0.4, "neck"), (0, 0.30, 19.7, 2.10, 1.85, "neck"), (0, 0.24, 20.9, 2.95, 2.90, "neck"), (0, 0.18, 22.2, 3.22, 3.16, "head"), (0, 0.22, 23.7, 2.98, 3.00, "head"),
    (0, 0.28, 25.0, 2.24, 2.38, "head"), (0, 0.32, 25.9, 1.40, 1.52, "head"), (0, 0.32, 26.3, 0.6, 0.65, "head"), (0, 0.32, 26.4, 0.06, 0.06, "head"),
]


def paints():
    leather(HIDE, 0x6E74A8, 0x383A6C, 0xA2B0CE, 0x5E4A84, grain=7.6, folds=0.85, stretch=(0.5, 0.5, 3.0), grime=(0x0E0A20, 0.92), bump=0.28)

    def cord(n, c, r):
        knot = n.noise(1.9, 5, rough=0.65)
        c = n.mix(n.math("MULTIPLY", n.ramp(knot, 0.44, 0.68), 0.75), c, rgb(0x84A8AC))
        return n.mix(n.math("MULTIPLY", n.ramp(knot, 0.44, 0.28), 0.5), c, rgb(0x3A3C70)), r, (knot, 0.2)
    material(VEIN, 0x5C6C92, 0.36, 0.0, custom=cord, grime=(0x1A1838, 0.8), bevel=0, grime_size=0.8)

    def horn(n, c, r):
        streak = n.noise(1.4, 5, n.scaled((2.6, 0.5, 2.6)), 0.65)
        return n.mix(n.math("MULTIPLY", n.ramp(streak, 0.36, 0.68), 0.65), c, rgb(0x54403A)), r, (streak, 0.05)
    material(CLAW, 0x8E7464, 0.28, 0.0, custom=horn, grime=(0x3E2A20, 0.75), bevel=0, grime_size=0.6)
    material(TOOTH, 0xDCCFB6, 0.22, 0.0, vary=(0xB09A78, 1.8, 0.6), grime=(0x3A2024, 0.75), bevel=0, grime_size=0.5)
    material(GILL, 0x2C1834, 0.3, 0.0, vary=(0x120816, 1.1, 0.7), bevel=0)
    material(EYE, 0x6E5A4C, 0.12, 0.0, vary=(0x9C846C, 2.4, 0.5), bevel=0)


def helmet(arm):
    m = Beast("helmet")
    skull = m.loft(HEAD, HIDE, 28, 2, power=2.1, mask=lambda t: 0.35 * smoothstep(3.0, 1.0, t))
    # Deep-set eyes under a heavy brow.
    first = 0
    eyes = [skull(4.05, math.radians(90 + d))[0] for d in (-43, 43)]
    for i in range(first, len(m.verts)):
        v = m.verts[i]
        for e in eyes:
            r = (v - e).length
            v -= Vector((e.x, e.y, 0)).normalized() * 0.42 * smoothstep(0.95, 0.1, r)
            m.masks[i] = max(m.masks[i] or 0, 0.8 * smoothstep(1.1, 0.5, r))
    m.bone = "head"
    for d in (-1, 1):
        p, q = skull(4.05, math.radians(90 + 43 * d), lift=-0.34)[0], skull(3.98, math.radians(90 + 40 * d), lift=0.08)[0]
        m.ball(p, (0.46, 0.46, 0.44), EYE, 12, 9)
        m.ball(q, (0.13, 0.13, 0.16), GILL, 7, 5)
        m.tube([skull(t, math.radians(90 + a * d), lift=-0.10)[0] for t, a in ((3.90, 12), (4.28, 24), (4.52, 44), (4.42, 64), (3.95, 80))], lambda t: 0.46 * sin(pi * (0.14 + 0.72 * t)), HIDE, 8, mask=0.3)
    # The muzzle droops at both corners.
    droop = lambda x: 0.42 * (x / 1.5) ** 2
    first = len(m.verts)
    m.loft([(0, -1.0, 21.75, 1.55, 1.15, "head"), (0, -2.1, 21.75, 1.78, 1.32, "head"), (0, -2.9, 21.7, 1.76, 1.18, "head"), (0, -3.4, 21.66, 1.58, 0.94, "head"), (0, -3.58, 21.65, 1.42, 0.78, "head")], HIDE, 26, 2, power=2.3,
           bore=((-0.02, 0.88), (0.25, 0.80), (0.9, 0.72), (1.5, 0.45)), inner=GILL, mask=lambda t: 0.45 * smoothstep(1.5, 4, t))
    # Join the lip at a shared section rather than leaving two tilted ends.
    lip = m.tube([(1.50 * cos(a), -3.50 + 0.06 * cos(2 * a), 21.65 + 0.86 * sin(a)) for a in [k * TAU / 32 for k in range(32)]], 0.15, VEIN, 8, caps=False)
    m.grid([lip[-1], lip[0]], VEIN, wrap=True, flip=True)
    for row, z, up, size in ((8, 22.32, -1, 0.92), (7, 21.02, 1, 0.62)):
        for k in range(row):
            x = (k - (row - 1) / 2) * 2.36 / row
            long = size * (1 - 0.22 * abs(x)) * (1.0 if k % 2 else 0.84)
            z0 = z - (0.30 * x * x if up < 0 else -0.22 * x * x)
            m.loft([(x, -3.12, z0, 0.15, 0.15, "head"), (x, -3.30, z0 + up * 0.5 * long, 0.115, 0.115, "head"), (x * 0.97, -3.26, z0 + up * long, 0.015, 0.015, "head")], TOOTH, 6, 1)
    for v in m.verts[first:]:
        v.z -= droop(v.x)
    for s in (-1, 1):
        # Two dripping tubes hang from the corners of the mouth.
        m.loft([(1.15 * s, -2.0, 20.9, 0.5, 0.5, "head"), (1.38 * s, -2.7, 20.55, 0.54, 0.54, "head"), (1.55 * s, -3.35, 20.2, 0.46, 0.46, "head"), (1.62 * s, -3.75, 19.98, 0.52, 0.52, "head")], HIDE, 14, 2,
               bore=((-0.02, 0.84), (0.10, 0.66), (0.8, 0.5)), inner=GILL, mask=lambda t: 0.3 + 0.2 * t)
    # The plate's mouth spans most of the face and sits close to it.
    for v in m.verts[first:]:
        v.x *= 1.24
        v.y = -1.6 + 0.80 * (v.y + 1.6)
    for path in ([(6.6, 100), (5.6, 92), (5.0, 98), (4.5, 90)], [(6.3, 60), (5.4, 52), (5.1, 20), (4.2, 6), (3.2, 18)], [(6.3, 130), (5.6, 140), (5.0, 166), (4.0, 172), (3.0, 160)], [(6.2, 300), (5.0, 312), (4.0, 300), (3.0, 316)], [(6.2, 230), (5.2, 222), (4.2, 236), (3.2, 226)],
                 [(5.1, 20), (4.6, 340), (3.8, 334)], [(5.0, 166), (4.5, 200), (3.6, 206)], [(3.6, 40), (3.0, 52), (2.4, 44)], [(3.6, 140), (3.0, 128), (2.4, 138)]):
        m.vein(skull, path, 0.25, VEIN, 5)
    spine(m, skull, [6.5 - 0.42 * k for k in range(9)], 270)
    # The sprites hunch the head back between the shoulders.
    for v in m.verts:
        v.y += 0.4
    return m.object(arm)


def spine(m, fn, ts, turn):
    """Low horny knobs down the middle of the back."""
    for t in ts:
        (p, w), (q, _), (up, _) = fn(t, math.radians(turn)), fn(t, math.radians(turn), lift=1), fn(t + 0.05, math.radians(turn))
        out, along = (q - p).normalized(), (up - p).normalized()
        old, m.bone = m.bone, w
        m.tube([p - out * 0.12 - along * 0.26, p + out * 0.17 - along * 0.05, p - out * 0.12 + along * 0.24], lambda x: 0.05 + 0.15 * sin(pi * x), CLAW, 6, weight=w)
        m.bone = old


def body(arm):
    m = Beast("body")
    trunk = m.loft(TRUNK, HIDE, 28, 2, power=2.3, mask=lambda t: 0.45 * smoothstep(3.0, 0.8, t))
    # A fold hangs over the hips, and the breast sags a little.
    for v in m.verts:
        front = smoothstep(0.3, -1.8, v.y)
        v.y -= 0.30 * front * (smoothstep(13.3, 14.4, v.z) * smoothstep(16.4, 14.6, v.z)) + 0.20 * front * smoothstep(16.8, 17.8, v.z) * smoothstep(19.4, 18.2, v.z)
    for path in ([(5.6, 172), (5.0, 150), (4.6, 128), (4.9, 104), (4.5, 84), (4.7, 62), (5.2, 44), (5.5, 14)], [(4.6, 128), (4.1, 112), (3.7, 96), (3.9, 74), (4.5, 62)], [(3.7, 96), (3.3, 120), (3.0, 150), (2.6, 172)], [(3.9, 74), (3.4, 52), (3.1, 24), (2.7, 6)],
                 [(3.0, 150), (2.5, 128), (2.2, 104)], [(3.4, 52), (2.7, 60), (2.2, 48)], [(6.4, 120), (5.9, 112), (5.3, 120), (5.0, 150)], [(6.4, 62), (5.8, 70), (5.2, 58), (5.2, 44)],
                 [(6.2, 236), (5.2, 226), (4.4, 238), (3.4, 226), (2.4, 240)], [(6.2, 304), (5.2, 314), (4.4, 302), (3.4, 314), (2.4, 300)], [(4.4, 238), (4.0, 256), (3.4, 252)], [(4.4, 302), (3.9, 286), (3.2, 290)], [(5.2, 226), (4.8, 200), (4.2, 186)], [(5.2, 314), (4.8, 340), (4.2, 354)]):
        m.vein(trunk, path, 0.29, VEIN, 5)
    spine(m, trunk, [7.0 - 0.45 * k for k in range(12)], 270)
    return m.object(arm)


def legs(arm):
    m = Beast("legs")
    m.loft([(0, 0.1, 11.6, 0.3, 0.3, "hips"), (0, 0.1, 11.9, 1.7, 1.35, "hips"), (0, 0.05, 12.8, 2.5, 1.95, "hips"), (0, 0.0, 13.8, 2.55, 2.0, "hips"), (0, 0, 14.4, 1.6, 1.3, "hips")], HIDE, 24, 2, power=2.3, mask=0.35)
    for s in ("l", "r"):
        m.on(s)
        leg = m.loft([(1.30, 0.1, 13.9, 0.4, 0.4, "hips"), (1.38, 0.1, 13.5, 1.25, 1.55, "hips"), (1.50, 0.05, 12.2, 1.52, 2.02, "thigh_l"), (1.57, 0.0, 10.0, 1.50, 2.02, "thigh_l"), (1.62, -0.05, 7.9, 1.36, 1.86, "thigh_l"), (1.65, 0.0, 6.6, 1.38, 1.90, "shin_l"),
                      (1.70, 0.08, 4.4, 1.38, 1.80, "shin_l"), (1.73, 0.0, 2.6, 1.50, 1.78, "foot_l"), (1.78, -0.25, 1.3, 1.84, 1.86, "foot_l"), (1.80, -0.32, 0.45, 1.84, 1.82, "foot_l"), (1.80, -0.32, 0.0, 1.42, 1.45, "foot_l")],
                     HIDE, 22, 2, power=2.2, mask=lambda t: 0.25 + 0.25 * smoothstep(5, 9, t))
        # The shared clips roll the foot over a point 2.95 before the ankle.
        for x, y, turn in ((-1.0, -1.10, -9), (0.05, -1.35, 0), (1.10, -1.10, 12)):
            # A blunt toe that ends in a horn claw.
            dx = math.tan(math.radians(turn))
            m.loft([(1.75 + x * 0.8, y + 0.9, 0.85, 0.4, 0.5, "foot_l"), (1.75 + x, y, 0.72, 0.56, 0.62, "foot_l"), (1.75 + x + 0.6 * dx, y - 0.6, 0.58, 0.44, 0.46, "foot_l"), (1.75 + x + 0.75 * dx, y - 0.75, 0.56, 0.3, 0.32, "foot_l")], HIDE, 12, 2, mask=0.55)
            m.loft([(1.75 + x + 0.45 * dx, y - 0.45, 0.58, 0.36, 0.38, "foot_l"), (1.75 + x + 0.9 * dx, y - 0.9, 0.56, 0.37, 0.38, "foot_l"), (1.75 + x + 1.3 * dx, y - 1.35, 0.40, 0.23, 0.23, "foot_l"), (1.75 + x + 1.6 * dx, y - 1.72, 0.22, 0.03, 0.03, "foot_l")], CLAW, 8, 1)
        for path in ([(1.6, 190), (2.2, 150), (2.8, 120), (2.6, 80), (3.2, 50), (3.0, 10)], [(2.8, 120), (3.4, 104), (3.9, 128), (3.5, 160)], [(3.4, 104), (4.2, 84), (4.8, 106)], [(5.2, 180), (5.0, 140), (5.5, 100), (5.2, 60), (5.8, 20)], [(5.5, 100), (6.2, 84), (6.9, 104)],
                     [(2.0, 330), (2.8, 300), (3.8, 316), (4.6, 290)], [(2.8, 300), (3.2, 260), (4.0, 246)]):
            m.vein(leg, path, 0.26, VEIN, 5)
    return m.object(arm)


def sleeve(side):
    def make(arm):
        m = Beast("left_arm" if side == "l" else "right_arm").on(side)
        fn = m.loft([(1.75, 0.4, 21.0, 0.5, 0.6, "clavicle_l"), (2.15, 0.38, 20.95, 1.72, 1.96, "clavicle_l"), (2.95, 0.32, 20.0, 1.86, 2.02, "upperarm_l"), (3.36, 0.28, 18.2, 1.58, 1.72, "upperarm_l"), (3.60, 0.2, 16.6, 1.30, 1.42, "upperarm_l"), (3.72, 0.14, 15.5, 1.30, 1.42, "forearm_l"),
                     (3.92, 0.0, 14.1, 1.16, 1.28, "forearm_l"), (4.05, -0.15, 12.9, 0.78, 0.92, "hand_l"), (4.14, -0.24, 12.1, 0.66, 0.96, "hand_l"), (4.18, -0.28, 11.6, 0.42, 0.72, "hand_l")], HIDE, 20, 2, mask=lambda t: 0.1 + 0.45 * smoothstep(4.5, 9, t))
        for y, long in ((-0.80, 1.0), (-0.22, 1.12), (0.34, 1.0)):
            # Thick fingers bent round a grip, with claws as long again.
            m.loft([(4.22, y, 12.0, 0.26, 0.26, "hand_l"), (4.46, y * 1.05, 11.35, 0.28, 0.28, "hand_l"), (4.50, y * 1.05, 10.85, 0.24, 0.25, "hand_l"), (4.40, y * 1.05, 10.55, 0.14, 0.15, "hand_l")], HIDE, 9, 2, mask=0.55)
            m.loft([(4.49, y * 1.05, 10.95, 0.19, 0.20, "hand_l"), (4.40, y * 1.05, 10.45, 0.19, 0.20, "hand_l"), (4.08, y * 1.05 - 0.02, 10.45 - 0.42 * long, 0.12, 0.13, "hand_l"), (3.68, y * 1.05 - 0.03, 10.45 - 0.55 * long, 0.02, 0.02, "hand_l")], CLAW, 7, 1)
        m.loft([(3.86, -0.70, 12.2, 0.26, 0.26, "hand_l"), (3.66, -0.98, 11.6, 0.26, 0.26, "hand_l"), (3.62, -1.05, 11.2, 0.15, 0.15, "hand_l")], HIDE, 9, 2, mask=0.55)
        m.loft([(3.64, -1.02, 11.35, 0.18, 0.18, "hand_l"), (3.66, -1.10, 10.95, 0.17, 0.17, "hand_l"), (3.80, -1.12, 10.45, 0.02, 0.02, "hand_l")], CLAW, 7, 1)
        for path in ([(1.4, 10), (2.0, 34), (2.6, 14), (3.3, 40), (3.9, 70)], [(2.0, 34), (2.4, 70), (3.0, 88), (3.8, 74), (4.4, 96)], [(2.4, 340), (3.2, 354), (3.8, 330), (4.6, 350)], [(4.6, 350), (5.2, 20), (5.9, 4), (6.6, 26)], [(5.2, 20), (5.6, 60), (6.4, 74)],
                     [(2.0, 280), (2.8, 262), (3.6, 284), (4.8, 266), (5.8, 282)], [(4.8, 266), (5.4, 236), (6.2, 230)]):
            m.vein(fn, path, 0.27, VEIN, 5)
        return m.object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    bared(bake([f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))], 2048, occlusion=1.8))
    sockets(arm)
    # The feet, knees and elbows are thicker than a human's, so they lie higher.
    settle(arm, *((limb, limb, raised(s)) for s, limb in zip("lr", LEGS)), *((limb[:2], limb, padded) for limb in ARMS))


def raised(s):
    def change(pose, k):
        pose = padded(pose, k)
        if f"ankle_{s}" not in pose:
            return pose
        x, y, z, *way = pose[f"ankle_{s}"]
        return {**pose, f"ankle_{s}": (x, y, z + 1.5 * k, *way)}
    return change


LEGS, ARMS = ([[f"{b}_{s}" for b in limb] for s in "lr"] for limb in (("thigh", "shin", "foot"), ("upperarm", "forearm", "hand")))
TURNS = sum(LEGS + ARMS, [])
build.finish = keep(TURNS)
USES = ["beast_parts.py", "floor_parts.py", "humanoid_clips.py", "humanoid_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_ANTHROPOD"], "rig": "humanoid", "turns": TURNS,
                      "inferred": ["inner sides of the arms and legs", "soles", "knobs of the back ridge, seen only at sprite size"]})}
