"""Psimorph. The unit sprites give the dome, the arms held wide, the stump legs
and a mouth on both sides; the 10PSMRPH plate gives the ribbed digits, the
wounds all over the hide and the raised cords."""

from beast_parts import *
from motion_parts import *

R = "psimorph"
HIDE, SKIN, VEIN, GILL, CORD = (f"{R}.{s}" for s in ("hide", "skin", "vein", "gill", "cord.vein"))
HOVER = 17.7  # the sprites float this far above the ground point
SINK = 0.7  # the shapes below are drawn this far above their own floor

BONES = {name: (parent, (*a[:2], a[2] - SINK * (name != "root")), (*b[:2], b[2] - SINK * (name != "root"))) for name, (parent, a, b) in both({
    "root": (None, (0, 0, 0), (0, 0, 2)),
    "hips": ("root", (0, 0, 12.5), (0, 0, 16)),
    "chest": ("hips", (0, 0, 16), (0, 0, 25)),
    "arm_l": ("chest", (5.4, 0, 20.4), (9.4, 0, 18.4)),
    "hand_l": ("arm_l", (11.2, 0, 17.0), (13.4, 0, 14.6)),
    "fingers_l": ("hand_l", (13.4, 0, 14.6), (15.4, 0, 11.4)),
    "thigh_l": ("hips", (4.5, 0, 11.8), (4.6, 0, 7.4)),
    "shin_l": ("thigh_l", (4.6, 0, 7.4), (4.7, 0, 3.4)),
    "foot_l": ("shin_l", (4.7, 0, 3.4), (4.7, -5, 1.2)),
}).items()}

TRUNK = [
    (0, 0, 7.6, 1.6, 0.8, "hips"), (0, 0, 8.2, 4.6, 2.6, "hips"), (0, 0, 10.0, 6.8, 4.0, "hips"), (0, 0, 13.0, 7.5, 5.3, "hips"), (0, 0, 16.0, 7.6, 6.5, "chest"),
    (0, 0, 19.0, 7.7, 7.1, "chest"), (0, 0, 22.0, 7.1, 6.8, "chest"), (0, 0, 24.6, 5.5, 5.5, "chest"), (0, 0, 26.4, 3.2, 3.3, "chest"), (0, 0, 27.0, 0.9, 0.9, "chest"),
]
# Wounds as (key in TRUNK, degrees from the left towards the front, half
# height, tilt), after the plate; the back repeats the look, not the places.
WOUNDS = [(6.9, 112, .62, 10), (7.0, 84, .72, -6), (6.5, 66, .66, 12), (6.2, 140, .50, 20), (5.6, 128, .62, 14), (5.7, 60, .85, 8), (5.2, 44, .82, -14), (5.9, 30, .70, 18), (4.9, 132, .55, -10), (4.0, 118, .85, 6), (3.8, 84, .85, 12),
          (3.2, 122, .72, -8), (3.0, 72, .90, 10), (3.5, 48, .72, 0), (4.3, 60, .5, 20), (7.7, 40, .55, 0), (2.4, 104, .5, 5), (7.8, 200, .5, 5),
          (6.8, 292, .66, 8), (6.4, 250, .72, -12), (6.0, 316, .7, 14), (5.6, 228, .82, 8), (5.2, 300, .78, -8), (4.6, 236, .62, 16), (4.1, 304, .85, 4), (3.6, 262, .8, -10), (3.1, 232, .72, 8), (3.0, 290, .8, 12), (7.4, 270, .55, 0)]


def paints():
    leather(HIDE, 0x4E7A40, 0x1C4230, 0xBCD070, 0x5E3A2A, height=(9, 26), grain=4.4, folds=0.9, stretch=(1.0, 1.0, 1.3), size=1.3, grime=(0x0C180C, 0.9), bump=0.5)

    def rib(n, c, r):
        t = n.attr()
        ring = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("ADD", n.math("MULTIPLY", t, 62.0), n.math("MULTIPLY", n.noise(0.8, 2), 2.0))), 0.5), 0.5)
        c = n.mix(n.math("MULTIPLY", n.ramp(t, 0.58, 0.16), 0.9), c, rgb(0x3E5A30))
        c = n.mix(n.math("MULTIPLY", n.ramp(t, 0.6, 1.0), 0.55), c, rgb(0xB8685A))
        c = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, ring), 0.35), c, rgb(0x4A1E1C))
        return c, r, (ring, 0.13)
    material(SKIN, 0x94403C, 0.28, 0.0, custom=rib, grime=(0x2A0E0E, 0.75), bevel=0, grime_size=0.9)

    def lip(n, c, r):
        bead = n.cells(2.6)
        return n.mix(n.math("MULTIPLY", n.ramp(bead, 0.4, 0.85), 0.6), c, rgb(0x3A2824)), r, (n.math("SUBTRACT", 1.0, bead), 0.16)
    material(VEIN, 0x7C5650, 0.3, 0.0, custom=lip, grime=(0x2C1014, 0.8), bevel=0, grime_size=0.5)
    def ridge(n, c, r):
        knot = n.noise(1.6, 5, rough=0.65)
        return n.mix(n.math("MULTIPLY", n.ramp(knot, 0.44, 0.68), 0.7), c, rgb(0x8AD084)), r, (knot, 0.14)
    material(CORD, 0x3E8450, 0.34, 0.0, custom=ridge, grime=(0x10301C, 0.8), bevel=0, grime_size=0.9)
    material(GILL, 0x1A080C, 0.25, 0.0, vary=(0x3C141A, 1.1, 0.7), bevel=0)


def wound(m, fn, t, angle, high, tilt, wide=0.5, sides=9, depth=0.0):
    """A torn hole with a swollen lip, pointed at its lower end."""
    a = math.radians(angle)
    (p, weight), (q, _) = fn(t, a), fn(t, a, lift=1)
    out = (q - p).normalized()
    up = (fn(t + 0.05, a)[0] - fn(t - 0.05, a)[0]).normalized()
    side = up.cross(out).normalized()
    up, side = (up * cos(math.radians(tilt)) + side * sin(math.radians(tilt))), (side * cos(math.radians(tilt)) - up * sin(math.radians(tilt)))

    def ring(size, lift):
        rows = []
        for k in range(sides):
            b = k * TAU / sides
            x, y = wide * high * sin(b) * (0.74 + 0.26 * cos(b)), high * cos(b)
            grow = (size - 1) * high * 0.5
            # Close to a slit, never past it, or the hole turns inside out.
            x = math.copysign(max(0.03 * high * abs(sin(b)), abs(x) + grow * abs(sin(b))), x)
            s = p + side * x + up * (y + grow * cos(b))
            # Follow the round body instead of a flat plate.
            rows.append(m.v(s - out * (0.075 * ((s - p).length) ** 2) + out * lift, weight))
        return rows
    lips = [ring(1.95, -0.25), ring(1.7, 0.22 * high ** 0.5), ring(1.25, 0.34 * high ** 0.5), ring(0.92, 0.2 * high ** 0.5)]
    m.grid(lips, VEIN, wrap=True, flip=True)
    throat = [ring(0.92, 0.2 * high ** 0.5), ring(0.5, 0.04 - depth), ring(0.02, 0.02 - depth)]
    m.grid(throat, GILL, wrap=True, flip=True)
    m.f(throat[-1][::-1], GILL)


def digit(m, at, way, droop, long, r, bone, tip):
    """Ribbed finger that bends towards the ground; mask runs along it."""
    at, way = Vector(at), Vector(way).normalized()
    keys, p, d = [], at - way * 1.4, way
    for k, (size, step) in enumerate(((1.15, 0.0), (1.08, 0.30 * long + 1.4), (0.98, 0.30 * long), (0.76, 0.27 * long), (0.12, 0.13 * long))):
        p = p + d * step
        d = (d + Vector((0, 0, -droop * (k > 0)))).normalized()
        keys.append((*p, r * size, r * size, bone if k < 2 else tip))
    m.loft(keys, SKIN, 8, 2, mask=lambda t: t / 4)


def build():
    paints()
    arm = rig("rig", BONES)
    m = Beast(R)
    first = len(m.verts)
    trunk = m.loft(TRUNK, HIDE, 34, 3, power=2.15, mask=lambda t: 0.0)
    mouths = [(4.55, 90), (4.55, 270)]
    for v in m.verts[first:]:
        for t, a in mouths:
            c = trunk(t, math.radians(a))[0]
            r = math.hypot((v.x - c.x) / 1.8, (v.z - c.z) / 3.3) if (v.y - c.y) * c.y > -8 and v.y * c.y > 0 else 9
            v.y -= math.copysign(1.4 * smoothstep(1.1, 0.15, r), c.y)
    for t, a in mouths:
        # Keep the dark lining in front of the interpolated trunk, even at the lip corners.
        wound(m, trunk, t, a, 2.35, 0, wide=0.52, sides=22, depth=0.32)
    for w in WOUNDS:
        wound(m, trunk, *w)
    for path in ([(6.6, 48), (5.6, 36), (4.9, 52), (4.2, 40), (3.3, 58), (2.6, 74), (2.2, 96), (2.6, 118), (2.0, 138)], [(2.6, 118), (3.4, 138), (4.2, 150)], [(5.6, 36), (5.0, 16), (4.2, 22)],
                 [(6.4, 236), (5.4, 246), (4.6, 252), (3.4, 246), (2.6, 258), (2.2, 280), (2.7, 306), (3.6, 320)], [(2.7, 306), (2.1, 324)], [(4.6, 252), (4.3, 226), (3.6, 214)]):
        m.vein(trunk, path, 0.44, CORD, 6)

    for s in ("l", "r"):
        m.on(s)
        limb = m.loft([(0.6, 0, 21.5, 3.6, 4.0, "chest"), (3.0, 0, 21.4, 4.6, 5.0, "chest"), (6.0, 0, 20.6, 4.6, 4.4, "arm_l"), (9.0, 0, 18.9, 3.9, 3.3, "arm_l"), (11.4, 0, 17.0, 3.4, 2.7, "hand_l"), (13.0, 0, 15.3, 3.1, 2.4, "hand_l"), (13.8, 0, 14.4, 1.8, 1.4, "hand_l")],
                      HIDE, 22, 3, mask=lambda t: 0.95 * smoothstep(3.4, 5.6, t))
        # Nine fingers in two rows, longest in the middle.
        for k in range(5):
            y = -2.7 + 1.35 * k
            digit(m, (13.0, y, 15.9), (0.92, 0.30 * y, -0.42), 0.34, 4.4 - 0.22 * abs(k - 2), 0.80, "hand_l", "fingers_l")
        for k in range(4):
            y = -2.2 + 1.47 * k
            digit(m, (12.0, y, 14.4), (0.34, 0.22 * y, -0.95), 0.16, 4.2, 0.80, "hand_l", "fingers_l")
        leg = m.loft([(3.6, 0, 14.0, 1.6, 1.6, "hips"), (4.0, 0, 13.0, 3.6, 3.8, "hips"), (4.4, 0, 10.4, 3.7, 4.2, "thigh_l"), (4.6, 0, 7.4, 3.45, 4.0, "shin_l"), (4.7, 0, 4.6, 3.6, 4.2, "shin_l"), (4.7, 0, 2.5, 3.6, 4.2, "foot_l"), (4.7, 0, 1.5, 2.6, 3.1, "foot_l")],
                      HIDE, 24, 3, power=2.2, mask=lambda t: 0.9 * smoothstep(3.4, 5.4, t))
        for k in range(10):
            a = (k + 0.5) * TAU / 10
            digit(m, (4.7 + 2.9 * cos(a), 3.5 * sin(a), 2.65), (cos(a), 1.05 * sin(a), -0.34), 0.09, 3.6 if cos(a) > -0.5 else 1.9, 1.12, "foot_l", "foot_l")
        for t, a, h in ((3.0, 80, .7), (3.6, 40, .62), (2.6, 300, .7), (3.8, 250, .6), (4.1, 100, .5)):
            wound(m, leg, t, a, h, 8)
        for t, a, h in ((2.4, 70, .7), (3.2, 110, .55), (2.6, 200, .66), (3.1, 262, .6)):
            wound(m, limb, t, a, h, 60)
        m.vein(leg, [(1.6, 70), (2.5, 96), (3.2, 70), (4.2, 88)], 0.34, CORD, 6)
        m.vein(leg, [(1.7, 268), (2.6, 244), (3.4, 272), (4.3, 256)], 0.34, CORD, 6)
    for v in m.verts:
        v.z -= SINK
    ob = m.object(arm)
    bared(bake([ob], 2048, occlusion=3.0))
    for s, x in (("l", 1), ("r", -1)):
        socket(f"muzzle_{s}", (15.0 * x, 0, 12.6 - SINK), arm, aim=(x, 0, -0.8), bone=f"fingers_{s}")
    clips(Motion(arm, m, BONES))


def clips(act):
    """It never walks. It hangs in the air, drifts, throws its arms forward to
    fire, and falls on its back."""
    late = {"arm_l": 0.10, "arm_r": 0.14, "hand_l": 0.22, "hand_r": 0.26, "fingers_l": 0.32, "fingers_r": 0.36, "shin_l": 0.16, "shin_r": 0.20, "foot_l": 0.26, "foot_r": 0.30}
    up = lambda x=0.0, y=0.0, z=0.0: (x, y, HOVER + z)
    limbs = lambda arm, hand, finger, thigh, shin, foot: pair(arm=(0, arm, 0), hand=(0, hand, 0), fingers=(0, finger, 0), thigh=(thigh, 0, 0), shin=(shin, 0, 0), foot=(foot, 0, 0))
    rest = {"move": up()}
    act.play("idle", [(0, rest), (1.1, {"move": up(0.3, 0, 0.9), "chest": (1.5, 0, 0), **limbs(7, 8, 9, -3, 5, 6)}), (2.2, {"move": up(0, 0, 0.1), "chest": (-1, 1.5, 0), **limbs(-2, -3, -5, 2, 2, -4)}),
                      (3.3, {"move": up(-0.3, 0, -0.8), "chest": (-1.5, 0, 0), **limbs(-7, -9, -8, 3, 3, -6)}), (4.4, rest)], loop=True, legs=False, lag=late)
    # Drifts forward: it leans in, and the limbs row behind the body.
    drift = [(0, {"move": up(), "hips": (4, 0, 0), "chest": (3, 0, 0), **limbs(0, 0, 0, 2, 4, 2)}), (0.24, {"move": up(0.4, 0, 0.8), "hips": (6, 2, 1), "chest": (4, 1, 0), **limbs(6, 8, 10, 7, 8, 8)}),
             (0.48, {"move": up(0, 0, 0.3), "hips": (5, 0, 0), "chest": (3, 0, 0), **limbs(1, 3, 4, 5, 9, 6)}), (0.72, {"move": up(-0.4, 0, -0.7), "hips": (3, -2, -1), "chest": (2, -1, 0), **limbs(-6, -8, -8, -1, 3, -4)})]
    act.play("walk", [*drift, (0.96, drift[0][1])], loop=True, legs=False, lag={k: v * 0.5 for k, v in late.items()})

    # Arms sweep to the front; the charge jumps between the hands and is thrown.
    front = lambda sweep, drop, hand, curl: {"arm_l": (0, drop, -sweep), "arm_r": (0, -drop, sweep), "hand_l": (0, hand, 0), "hand_r": (0, -hand, 0), "fingers_l": (0, curl, 0), "fingers_r": (0, -curl, 0)}
    legs = lambda a, b: pair(thigh=(a, 0, 0), shin=(b, 0, 0))
    fire = [(0, rest), (0.16, {"move": up(0, 0.8, 0.5), "chest": (-8, 0, 0), **front(-10, -8, -10, -18), **legs(6, 4)}), (0.36, {"move": up(0, -0.2, 0.3), "chest": (-2, 0, 0), **front(52, -10, -34, -22), **legs(2, 6)}),
            (0.54, {"move": up(0, -0.2, 0.3), "chest": (-2, 0, 0), **front(56, -10, -36, -26), **legs(2, 6)}), (0.66, {"move": up(0, 0.9, 0.1), "chest": (-5, 0, 0), **front(56, -8, -24, -4), **legs(-5, 10)}),
            (0.86, {"move": up(0, 0.4, 0), "chest": (1, 0, 0), **front(54, -12, -14, -20), **legs(-3, 8)}), (1.06, {"move": up(0, 0.2, -0.2), "chest": (2, 0, 0), **front(50, -8, -10, -14), **legs(0, 5)}), (1.45, rest)]
    act.play("fire", fire, legs=False, lag={"hand_l": 0.03, "hand_r": 0.04, "fingers_l": 0.05, "fingers_r": 0.06})

    # Curls up around the hit, tips over backwards and lands flat.
    dead = {"hips": (-90, 0, 0), "chest": (-3, 0, 0), "move": (0, 6.2, -14), "move:chest": (0, 0, 2.4), "arm_l": (0, -6, 20), "arm_r": (0, 9, -16), "hand_l": (0, 4, 8), "hand_r": (0, -8, -8), "fingers_l": (0, -8, 6), "fingers_r": (0, 4, -6),
            "thigh_l": (-3, -5, -4), "thigh_r": (-6, 6, 5), "shin_l": (4, 0, 0), "shin_r": (6, 0, 0), "foot_l": (-10, 0, 0), "foot_r": (-14, 0, 0), **{f"move:shin_{s}": (0, 0, -1.4) for s in "lr"}}
    fall = [(0, rest), (0.18, {"move": up(0, 0.6, 0.4), "hips": (-14, 0, 0), "chest": (10, 0, 0), **front(52, -20, -14, 6), **legs(-30, -4)}), (0.36, {"move": up(0, 0.6, -5.6), "hips": (-26, 0, 0), "chest": (12, 0, 0), **front(58, -26, -10, 10), **legs(-52, 4)}),
            (0.56, {"move": up(0, 4.5, -10.4), "hips": (-50, 0, 0), "chest": (10, 0, 0), **front(50, -24, -10, 10), **legs(-42, 10)}), (0.78, {"move": up(0, 5.6, -16.5), "move:chest": (0, 0, 0.8), "hips": (-74, 0, 0), "chest": (0, 0, 0), **front(20, -10, 4, 4), **legs(-14, 8)}),
            (0.96, dead), (1.08, {**dead, "chest": (3, 0, 0), "thigh_l": (-12, -5, -4), "thigh_r": (-15, 6, 5), "arm_l": (0, -12, 10), "arm_r": (0, 16, -6)}), (1.35, dead)]
    act.play("fall", fall, legs=False, lag={"hand_l": 0.05, "hand_r": 0.06, "fingers_l": 0.08, "fingers_r": 0.09})
    end = fall[-1][1]
    act.play("dead", [(0, end), (0.1, end)], legs=False)
    act.play("rise", [(0, end), (0.5, {**fall[4][1], "move": (0, 3.6, 5)}), (0.95, {**fall[3][1], "move": up(0, 2.8, -3)}), (1.35, {**fall[1][1], "move": up(0, 1.0, 1.0)}), (1.9, rest)], legs=False, lag={"hand_l": 0.05, "hand_r": 0.06, "fingers_l": 0.08, "fingers_r": 0.09})


USES = ["beast_parts.py", "motion_parts.py"]
MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_PSIMORPH"], "rig": "own",
                      "inferred": ["undersides of the hands and feet", "places of the wounds on the back"]})}
