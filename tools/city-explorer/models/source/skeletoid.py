"""Skeletoid. The 12SKELTD plate gives the forward head with its round fanged
mouth, the open shoulder stumps, the pierced legs and the shell in the hand;
its colour and its creased, veined hide. The unit sprites give the back."""

from beast_parts import *
from floor_parts import keep, settle
from humanoid_parts import skeleton, sockets

R = "skeletoid"
HIDE, VEIN, CLAW, GILL, LIP, EYE = (f"{R}.{s}" for s in ("hide", "vein", "claw", "gill", "skin", "visor"))

TRUNK = [
    (0, 0.15, 11.0, 0.4, 0.4, "hips"), (0, 0.15, 11.5, 1.75, 1.45, "hips"), (0, 0.05, 12.9, 2.55, 2.05, "hips"), (0, 0.10, 15.2, 2.42, 2.36, "spine"), (0, 0.40, 17.2, 2.40, 2.28, "spine"),
    (0, 0.70, 19.2, 2.66, 2.30, "chest"), (0, 0.88, 20.8, 2.44, 2.06, "chest"), (0, 0.92, 21.9, 1.50, 1.45, "chest"), (0, 0.92, 22.4, 0.4, 0.4, "chest"),
]
# From the back of the head down to the mouth.
HEAD = [
    (0, 1.10, 24.1, 0.25, 0.25, "head"), (0, 0.80, 24.15, 1.40, 1.15, "head"), (0, -0.2, 24.1, 2.10, 1.70, "head"), (0, -1.4, 23.6, 2.22, 1.95, "head"), (0, -2.5, 22.8, 1.86, 1.90, "head"), (0, -3.3, 22.1, 1.34, 1.72, "head"),
    (0, -3.8, 21.65, 1.14, 1.62, "head"), (0, -4.1, 21.4, 1.08, 1.56, "head"),
]


def paints():
    leather(HIDE, 0x8E8230, 0x4A4A16, 0xB8A656, 0x96582E, grain=9.0, folds=0.8, grime=(0x140E06, 0.92), bump=0.24)

    def cord(n, c, r):
        knot = n.noise(1.9, 5, rough=0.65)
        c = n.mix(n.math("MULTIPLY", n.ramp(knot, 0.44, 0.68), 0.7), c, rgb(0xC29C76))
        return n.mix(n.math("MULTIPLY", n.ramp(knot, 0.44, 0.28), 0.5), c, rgb(0x5E4A20)), r, (knot, 0.12)
    material(VEIN, 0x9A7850, 0.36, 0.0, custom=cord, grime=(0x2C1C10, 0.8), bevel=0, grime_size=0.7)

    def horn(n, c, r):
        streak = n.noise(1.2, 5, n.scaled((3.0, 0.5, 0.5)), 0.65)
        return n.mix(n.math("MULTIPLY", n.ramp(streak, 0.36, 0.68), 0.6), c, rgb(0x8C9058)), r, (streak, 0.05)
    material(CLAW, 0xD8D8A8, 0.24, 0.0, custom=horn, grime=(0x30301A, 0.75), bevel=0, grime_size=0.6)
    material(GILL, 0x4A1420, 0.26, 0.0, vary=(0x1C060C, 1.2, 0.7), bevel=0)

    def lip(n, c, r):
        bead = n.cells(3.2)
        return n.mix(n.math("MULTIPLY", n.ramp(bead, 0.35, 0.8), 0.65), c, rgb(0x6E3428)), r, (n.math("SUBTRACT", 1.0, bead), 0.12)
    material(LIP, 0xB07864, 0.3, 0.0, custom=lip, grime=(0x3C1018, 0.75), bevel=0, grime_size=0.5)
    material(EYE, 0x14100C, 0.08, 0.0, vary=(0x3A2C1C, 1.6, 0.5), bevel=0)


def helmet(arm):
    m = Beast("helmet")
    m.loft([(0, 0.45, 20.6, 0.6, 0.6, "chest"), (0, 0.45, 21.2, 1.35, 1.25, "neck"), (0, 0.40, 22.4, 1.15, 1.15, "neck"), (0, 0.20, 23.3, 1.25, 1.20, "head"), (0, 0.0, 23.8, 0.6, 0.6, "head")], HIDE, 18, 2, mask=0.3)
    skull = m.loft(HEAD, HIDE, 26, 2, bore=((-0.02, 0.90), (0.2, 0.80), (1.0, 0.72), (2.0, 0.40)), inner=GILL, mask=lambda t: 0.24 + 0.36 * smoothstep(4.0, 7.0, t))
    m.bone = "head"

    def rim(path, radius, sides):
        rows = m.tube(path, radius, LIP, sides, caps=False)
        # Parallel transport can rotate the section on its way around the rim.
        first = rows[0]
        k = min(range(sides), key=lambda i: (m.verts[first[i]] - m.verts[rows[-1][0]]).length)
        m.grid([rows[-1], first[k:] + first[:k]], LIP, wrap=True, flip=True)

    # A path that runs forward and down: turn 90 is the chin, 270 the brow.
    end = len(HEAD) - 1
    rim([skull(end, k * TAU / 22, 1.0, -0.06)[0] for k in range(22)], 0.19, 7)
    for turn, spread, count, long in ((270, 34, 4, 0.95), (90, 40, 5, 0.72)):
        for k in range(count):
            a = math.radians(turn + spread * (2 * k / (count - 1) - 1))
            p, mid, tip = skull(end, a, 0.80, 0.18)[0], skull(end, a, 0.80 - 0.32 * long, 0.02)[0], skull(end, a, 0.80 - 0.62 * long, 0.10)[0]
            m.loft([(*p, 0.13, 0.13, "head"), (*mid, 0.09, 0.09, "head"), (*tip, 0.015, 0.015, "head")], CLAW, 6, 1)
    for x in (-1, 1):
        # Eyes that bulge out of the brow in wrinkled rings.
        c = Vector((1.26 * x, -2.05, 24.85))
        look = Vector((0.42 * x, -1, 0.10)).normalized()
        m.loft([(*(c - look * 1.35 - Vector((0.25 * x, 0, 0.7))), 0.5, 0.5, "head"), (*(c - look * 0.7 - Vector((0.05 * x, 0, 0.15))), 0.86, 0.84, "head"), (*(c - look * 0.1), 0.84, 0.82, "head"), (*(c + look * 0.28), 0.62, 0.60, "head"), (*(c + look * 0.36), 0.48, 0.46, "head")], HIDE, 16, 2,
               bore=((0.12, 0.85),), mask=lambda t: 0.25 + 0.15 * t)
        m.ball(c + look * 0.12, (0.47, 0.47, 0.46), EYE, 14, 10)
        q = look.to_track_quat("Z", "Y").to_matrix()
        rim([c + look * 0.42 + q @ Vector((0.52 * cos(a), 0.50 * sin(a), 0)) for a in [k * TAU / 14 for k in range(14)]], 0.075, 5)
        # Slit behind the jaw.
        p = skull(3.6, math.radians(180 if x < 0 else 0))[0]
        m.ball(p, (0.10, 0.30, 0.16), GILL, 8, 6)
    for path in ([(1.4, 290), (2.4, 304), (3.2, 292), (4.2, 306), (5.4, 296)], [(1.4, 250), (2.2, 238), (3.4, 250), (4.4, 236), (5.4, 246)], [(2.4, 304), (3.0, 334), (4.2, 344)], [(2.2, 238), (3.0, 208), (4.2, 198)], [(1.6, 20), (2.8, 30), (4.2, 50)], [(1.6, 160), (2.8, 150), (4.2, 130)]):
        m.vein(skull, path, 0.14, VEIN, 5)
    # The sprites carry the head well back over the pod.
    # The plate gives it a head half as wide again as the sprites do.
    for v in m.verts:
        v.x, v.y, v.z = 1.24 * v.x, 0.9 + 1.18 * (v.y - 0.4), 22.3 + 1.18 * (v.z - 22.3)
    ob = m.object(arm)
    # Cut the skin where the mouth meets the hide, or the unwrap can lay one over the other.
    me, sides = ob.data, {}
    for f in me.polygons:
        for k in f.edge_keys:
            sides.setdefault(k, set()).add(f.material_index)
    for e in me.edges:
        e.use_seam = len(sides[e.key]) > 1
    return ob


def body(arm):
    m = Beast("body")
    trunk = m.loft(TRUNK, HIDE, 28, 2, power=2.1, mask=lambda t: 0.26 + 0.14 * smoothstep(2.6, 0.8, t))
    for path in ([(6.4, 124), (5.8, 112), (5.2, 118), (4.7, 100), (4.0, 94), (3.6, 72), (3.7, 46), (3.4, 18)], [(4.0, 94), (3.6, 120), (3.7, 146), (3.3, 168)], [(3.6, 120), (3.0, 112), (2.6, 120)], [(6.4, 58), (5.8, 70), (5.2, 56), (4.6, 62), (4.0, 48)], [(4.6, 62), (4.0, 48), (3.0, 40), (2.2, 50), (1.6, 42)],
                 [(5.8, 112), (5.6, 146), (5.0, 168), (4.4, 176)], [(5.2, 56), (5.0, 26), (4.4, 10)], [(2.4, 168), (2.1, 130), (1.8, 104)], [(6.2, 250), (5.4, 240), (4.6, 252), (3.6, 240), (2.6, 254)], [(6.2, 290), (5.4, 300), (4.6, 288), (3.6, 302), (2.6, 288)], [(5.4, 240), (5.0, 212), (4.2, 200)], [(5.4, 300), (5.0, 328), (4.2, 342)],
                 [(3.6, 240), (3.0, 214), (2.4, 206)], [(3.6, 302), (3.0, 326), (2.4, 334)]):
        m.vein(trunk, path, 0.17, VEIN, 5)
    for t, a in ((3.4, 60), (3.0, 72), (4.2, 74), (2.6, 58), (3.1, 48)):
        (p, w), (q, _) = trunk(t, math.radians(a)), trunk(t, math.radians(a), lift=1)
        m.bone = w
        m.ball(p, 0.13, HIDE, 7, 5)
    m.bone = "root"
    # The spine shows as a furrow between two long cords.
    for a in (264, 276):
        m.vein(trunk, [(6.8, a), (5.6, a), (4.4, a), (3.2, a), (2.0, a)], 0.2, HIDE, 5)
    return m.object(arm)


def legs(arm):
    m = Beast("legs")
    m.loft([(0, 0.1, 11.5, 0.3, 0.3, "hips"), (0, 0.1, 11.8, 1.5, 1.15, "hips"), (0, 0.0, 12.8, 2.2, 1.85, "hips"), (0, -0.1, 13.8, 2.2, 1.95, "hips"), (0, -0.1, 14.4, 1.3, 1.1, "hips")], HIDE, 22, 2, mask=0.3)
    for s in ("l", "r"):
        m.on(s)
        m.loft([(1.15, 0, 14.2, 0.5, 0.6, "hips"), (1.22, 0, 13.5, 1.36, 1.72, "hips"), (1.40, 0, 12.1, 1.28, 1.48, "thigh_l"), (1.50, -0.05, 10.9, 1.02, 1.06, "thigh_l"), (1.54, -0.06, 10.1, 0.5, 0.6, "thigh_l")], HIDE, 16, 2, mask=0.2)
        # Only the right leg splits into two cords above and below the knee.
        cords = ((0.52, 0.42), (-0.50, 0.44)) if s == "r" else ((0, 0.94),)
        for x, r in cords:
            m.loft([(1.50 + 0.5 * x, -0.05, 11.5, 0.3, 0.4, "thigh_l"), (1.52 + 0.85 * x, -0.05, 10.9, r, 0.66, "thigh_l"), (1.57 + 1.12 * x, -0.1, 9.6, r * 0.88, 0.56, "thigh_l"), (1.60 + 0.9 * x, -0.12, 8.5, r, 0.62, "thigh_l"), (1.62 + 0.5 * x, -0.15, 7.8, 0.3, 0.4, "thigh_l")], HIDE, 11, 2, mask=0.25)
            m.loft([(1.63 + 0.5 * x, -0.12, 7.2, 0.3, 0.4, "shin_l"), (1.64 + 0.9 * x, -0.08, 6.5, r, 0.64, "shin_l"), (1.68 + 1.18 * x, 0.05, 5.0, r * 0.86, 0.55, "shin_l"), (1.71 + 1.0 * x, 0.18, 3.4, r * 0.95, 0.60, "shin_l"), (1.72 + 0.5 * x, 0.22, 2.4, 0.3, 0.4, "shin_l")], HIDE, 11, 2, mask=0.35)
        knee = m.loft([(1.60, -0.12, 9.0, 0.2, 0.2, "thigh_l"), (1.61, -0.14, 8.5, 0.80, 0.76, "thigh_l"), (1.62, -0.12, 7.6, 0.92, 0.85, "shin_l"), (1.64, -0.12, 6.8, 0.82, 0.78, "shin_l"), (1.65, -0.08, 6.3, 0.2, 0.2, "shin_l")], HIDE, 16, 2, mask=0.25)
        ankle = m.loft([(1.70, 0.2, 3.5, 0.2, 0.2, "shin_l"), (1.71, 0.22, 3.1, 0.82, 0.84, "shin_l"), (1.73, 0.25, 1.9, 0.86, 1.0, "foot_l"), (1.75, 0.2, 0.9, 0.95, 1.25, "foot_l"), (1.75, 0.15, 0.3, 0.88, 1.2, "foot_l"), (1.75, 0.15, 0.02, 0.6, 0.9, "foot_l")], HIDE, 18, 2, mask=lambda t: 0.3 + 0.1 * t)
        # A long splayed foot with three clawed toes.
        first = len(m.verts)
        m.loft([(1.75, 1.1, 0.8, 0.3, 0.3, "foot_l"), (1.75, 0.7, 1.0, 0.9, 0.95, "foot_l"), (1.77, -0.7, 1.0, 1.10, 0.98, "foot_l"), (1.80, -1.9, 0.72, 1.30, 0.70, "foot_l"), (1.80, -2.6, 0.5, 1.1, 0.46, "foot_l"), (1.80, -2.9, 0.4, 0.5, 0.25, "foot_l")], HIDE, 18, 2, mask=0.45)
        for x, turn, long in ((-0.88, -16, 0.9), (0, 0, 1.05), (0.88, 18, 0.9)):
            dx = math.tan(math.radians(turn))
            at = lambda d, z: (1.80 + x + dx * d, -2.1 - d, z)
            m.loft([(*at(-0.5, 0.6), 0.28, 0.34, "foot_l"), (*at(0.3, 0.55), 0.34, 0.38, "foot_l"), (*at(0.95 * long, 0.46), 0.27, 0.30, "foot_l"), (*at(1.2 * long, 0.42), 0.17, 0.18, "foot_l")], HIDE, 8, 1, mask=0.5)
            m.loft([(*at(0.85 * long, 0.46), 0.20, 0.21, "foot_l"), (*at(1.35 * long, 0.42), 0.19, 0.20, "foot_l"), (*at(1.9 * long, 0.24), 0.11, 0.11, "foot_l"), (*at(2.25 * long, 0.08), 0.015, 0.015, "foot_l")], CLAW, 7, 1)
        # The shared clips roll the foot over a point 2.95 before the ankle.
        for v in m.verts[first:]:
            v.y *= 0.60 if v.y < 0 else 1
        for path in ([(1.0, 150), (1.6, 110), (2.2, 80), (3.0, 60)], [(1.6, 110), (2.0, 150), (2.8, 170)], [(1.0, 300), (2.0, 270), (3.0, 290)]):
            m.vein(knee, path, 0.13, VEIN, 5)
        for path in ([(0.8, 60), (1.8, 86), (2.8, 70)], [(0.8, 130), (1.8, 112), (2.8, 130)], [(1.0, 280), (2.0, 262), (3.0, 280)]):
            m.vein(ankle, path, 0.13, VEIN, 5)
    return m.object(arm)


def sleeve(side):
    def make(arm):
        m = Beast("left_arm" if side == "l" else "right_arm").on(side)
        fn = m.loft([(0.9, 0.6, 19.9, 0.6, 0.8, "clavicle_l"), (1.6, 0.5, 20.2, 1.40, 1.62, "clavicle_l"), (2.70, 0.38, 19.9, 1.24, 1.36, "upperarm_l"), (3.14, 0.28, 18.6, 0.84, 0.94, "upperarm_l"), (3.45, 0.18, 17.3, 0.52, 0.62, "upperarm_l"), (3.66, 0.2, 16.2, 0.62, 0.72, "forearm_l"),
                     (3.80, 0.08, 15.0, 0.56, 0.66, "forearm_l"), (3.98, -0.08, 13.5, 0.44, 0.52, "forearm_l"), (4.06, -0.16, 12.8, 0.52, 0.66, "hand_l"), (4.14, -0.28, 12.1, 0.66, 0.86, "hand_l"), (4.20, -0.33, 11.4, 0.70, 0.94, "hand_l"), (4.22, -0.34, 11.0, 0.64, 0.88, "hand_l")],
                    HIDE, 18, 2, bore=((-0.05, 0.88), (0.10, 0.76), (0.5, 0.55)), inner=GILL, mask=lambda t: 0.15 + 0.35 * smoothstep(6, 11, t))
        # The shoulder ends in an open stump with a cracked rim.
        m.loft([(2.78, 0.32, 19.4, 0.72, 0.8, "clavicle_l"), (2.82, 0.36, 20.2, 1.10, 1.24, "clavicle_l"), (2.84, 0.42, 20.8, 1.10, 1.26, "clavicle_l"), (2.80, 0.46, 21.2, 0.98, 1.10, "clavicle_l"), (2.74, 0.48, 21.4, 0.82, 0.94, "clavicle_l")], HIDE, 16, 2, bore=((-0.02, 0.84), (0.03, 0.66), (0.16, 0.45), (0.10, 0.2)), mask=lambda t: 0.5 * smoothstep(2, 4, t))
        # A pale shell fills the hand; its hook closes round a grip.
        m.loft([(4.30, -0.22, 11.7, 0.22, 0.45, "hand_l"), (4.42, -0.24, 11.1, 0.30, 0.74, "hand_l"), (4.42, -0.26, 10.5, 0.27, 0.70, "hand_l"), (4.20, -0.28, 10.12, 0.20, 0.52, "hand_l"), (3.86, -0.30, 9.92, 0.10, 0.28, "hand_l"), (3.58, -0.30, 9.9, 0.02, 0.05, "hand_l")], CLAW, 11, 2)
        m.loft([(3.72, -0.80, 11.9, 0.22, 0.24, "hand_l"), (3.56, -1.02, 11.3, 0.22, 0.24, "hand_l"), (3.58, -1.06, 10.85, 0.14, 0.15, "hand_l")], HIDE, 9, 2, mask=0.4)
        m.loft([(3.57, -1.04, 11.0, 0.16, 0.17, "hand_l"), (3.62, -1.10, 10.6, 0.14, 0.15, "hand_l"), (3.80, -1.08, 10.15, 0.02, 0.02, "hand_l")], CLAW, 7, 2)
        for path in ([(1.4, 40), (2.2, 70), (3.0, 52), (4.0, 74), (5.0, 58)], [(2.2, 70), (2.8, 110), (3.6, 126)], [(1.6, 330), (2.6, 350), (3.6, 330), (4.8, 350), (5.8, 336)], [(5.0, 58), (5.6, 88), (6.6, 74), (7.6, 92)], [(1.6, 260), (2.6, 276), (3.8, 262), (5.2, 278)], [(8.2, 20), (9.2, 40), (10.2, 24)], [(8.2, 90), (9.2, 110), (10.2, 92)]):
            m.vein(fn, path, 0.13, VEIN, 5)
        return m.object(arm)
    return make


def build():
    paints()
    arm = skeleton()
    bared(bake([f(arm) for f in (body, legs, helmet, sleeve("l"), sleeve("r"))], 2048, occlusion=1.6))
    sockets(arm)
    # Face down, the snout would go through the floor. It lies on a cheek.
    settle(arm, (("neck", "head"), HEAD_TURNS, lambda pose, k: {**pose, "gaze": tuple(lerp(a, b, k) for a, b in zip(pose["gaze"], (0, 40, 75)))}))


HEAD_TURNS = ["neck", "head"]
build.finish = keep(HEAD_TURNS)
USES = ["beast_parts.py", "floor_parts.py", "humanoid_clips.py", "humanoid_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_SKELETOID"], "rig": "humanoid", "turns": HEAD_TURNS,
                      "inferred": ["back of the head", "inside of the hands and shoulder stumps", "soles"]})}
