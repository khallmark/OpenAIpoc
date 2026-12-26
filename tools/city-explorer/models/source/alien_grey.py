"""Alien Grey. No plate shows it, so the unit sprites give everything: the long
egg of a head on a thread of a neck, thin limbs and the pale upper side."""

from beast_parts import *
from motion_parts import *

R = "alien-grey"
SKIN, EYE, MAW = (f"{R}.{s}" for s in ("skin", "visor", "gill"))

BONES = both({
    "root": (None, (0, 0, 0), (0, 0, 2)),
    "hips": ("root", (0, 0.1, 9.4), (0, 0.05, 11.4)),
    "chest": ("hips", (0, 0.05, 11.6), (0, 0.0, 15.4)),
    "neck": ("chest", (0, 0.1, 15.5), (0, 0.0, 17.0)),
    "head": ("neck", (0, 0.0, 17.0), (0, 0.1, 22.0)),
    "upperarm_l": ("chest", (1.95, 0.05, 14.8), (2.5, 0.25, 11.4)),
    "forearm_l": ("upperarm_l", (2.5, 0.25, 11.4), (2.75, -0.15, 8.2)),
    "hand_l": ("forearm_l", (2.75, -0.15, 8.2), (2.8, -0.35, 6.2)),
    "thigh_l": ("hips", (0.85, 0.1, 9.2), (0.95, 0.0, 5.1)),
    "shin_l": ("thigh_l", (0.95, 0.0, 5.1), (1.0, 0.5, 0.95)),
    "foot_l": ("shin_l", (1.0, 0.5, 0.95), (1.1, -1.7, 0.3)),
})

TRUNK = [
    (0, 0.1, 8.5, 0.2, 0.2, "hips"), (0, 0.1, 8.8, 1.0, 0.75, "hips"), (0, 0.1, 9.6, 1.42, 0.95, "hips"), (0, 0.0, 10.9, 1.16, 0.80, "hips"), (0, -0.1, 12.2, 1.28, 0.90, "chest"),
    (0, -0.12, 13.6, 1.72, 1.08, "chest"), (0, 0.0, 14.7, 1.86, 1.0, "chest"), (0, 0.08, 15.4, 1.15, 0.78, "chest"), (0, 0.08, 16.0, 0.62, 0.60, "neck"), (0, 0.0, 16.9, 0.54, 0.56, "neck"), (0, 0.0, 17.6, 0.5, 0.5, "head"),
]
HEAD = [
    (0, -1.22, 15.95, 0.12, 0.12, "head"), (0, -1.14, 16.1, 0.55, 0.50, "head"), (0, -0.90, 16.7, 1.04, 1.08, "head"), (0, -0.45, 17.7, 1.52, 1.62, "head"), (0, -0.10, 18.8, 1.90, 2.02, "head"),
    (0, 0.10, 19.9, 2.10, 2.22, "head"), (0, 0.16, 21.0, 1.98, 2.10, "head"), (0, 0.14, 21.8, 1.45, 1.55, "head"), (0, 0.12, 22.25, 0.78, 0.84, "head"), (0, 0.12, 22.4, 0.12, 0.12, "head"),
]


def paints():
    def flesh(n, c, r):
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        pore, blot = n.cells(9.0), n.noise(0.55, 5, rough=0.6)
        fold, line = creases(n, (0.55, 0.55, 2.2), 0.6)
        c = n.mix(n.math("MULTIPLY", n.ramp(z, 13, 21), 0.6), c, rgb(0xBFC0BD))
        c = n.mix(n.math("MULTIPLY", n.ramp(blot, 0.42, 0.66), 0.8), c, rgb(0x524E4C))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.7, 4), 0.55, 0.75), 0.3), c, rgb(0x72625F))
        # The mask darkens joints, eye hollows and the inside of the limbs.
        c = n.mix(n.math("MULTIPLY", n.ramp(n.attr(), 0.1, 0.9), 0.75), c, rgb(0x2C292A))
        wrinkle = n.math("ADD", n.math("MULTIPLY", fold, 0.5), n.math("MULTIPLY", line, 0.35))
        c = n.mix(n.math("MULTIPLY", wrinkle, 0.35), c, rgb(0x2E2A2C))
        c = n.mix(n.math("MULTIPLY", n.ramp(pore, 0.40, 0.85), 0.35), c, rgb(0x3A3636))
        up = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, pore), 0.45), n.math("MULTIPLY", n.noise(1.5, 5, rough=0.65), 0.6))
        return c, r, (n.math("SUBTRACT", up, n.math("MULTIPLY", wrinkle, 0.7)), 0.05)
    material(SKIN, 0x72706E, 0.33, 0.0, custom=flesh, grime=(0x211C1E, 0.8), bevel=0, grime_size=1.1)
    material(EYE, 0x0A0A0E, 0.08, 0.0, vary=(0x1A1C26, 0.8, 0.5), bevel=0)
    material(MAW, 0x2A1E20, 0.4, 0.0, vary=(0x140C0E, 1.4, 0.6), bevel=0)


def patch(m, fn, at, long, wide, tilt, mat, dome, sink=0.05, n=12, k=6):
    """Almond on a skin. at is (key, degrees); long and wide are in units."""
    t0, a0 = at
    centre = fn(t0, math.radians(a0))[0]
    across = (fn(t0, math.radians(a0 + 2))[0] - centre) / 2
    up = (fn(t0 + 0.02, math.radians(a0))[0] - centre) / 0.02
    c, s = cos(math.radians(tilt)), sin(math.radians(tilt))

    def spot(u, v, lift):
        x, y = u * long * c - v * wide * s, u * long * s + v * wide * c
        return m.v(*fn(t0 + y / up.length, math.radians(a0 + x / across.length), lift=lift))
    rows = []
    for j in range(1, k + 1):
        f = j / k
        row = []
        for i in range(n):
            b = i * TAU / n
            x = cos(b)
            y = sin(b) * (1 - 0.35 * x * x) * (1 - 0.15 * x)
            row.append(spot(x * f, y * f, dome * (1 - f * f) - sink * f))
        rows.append(row)
    # Close the lens behind the socket and share one vertex at the highlight.
    centre = spot(0, 0, dome)
    m.grid([[centre] * n, *rows], mat, wrap=True)
    m.cap(rows[-1], mat)


def build():
    paints()
    arm = rig("rig", BONES)
    m = Beast(R)
    trunk = m.loft(TRUNK, SKIN, 20, 3, power=2.2, mask=lambda t: 0.25 * smoothstep(7.4, 8.4, t))
    first = len(m.verts)
    skull = m.loft(HEAD, SKIN, 32, 3)
    # Hollows for the eyes, a brow over them and a pinched jaw.
    eyes = [skull(3.65, math.radians(90 + d))[0] for d in (-37, 37)]
    for i in range(first, len(m.verts)):
        v = m.verts[i]
        for e in eyes:
            r = math.sqrt(((v.x - e.x) / 1.15) ** 2 + ((v.z - e.z) / 0.95) ** 2) if v.y < 0.6 else 9
            v.y += 0.22 * smoothstep(1.1, 0.2, r)
            m.masks[i] = max(m.masks[i] or 0, 0.8 * smoothstep(1.35, 0.8, r))
    for d in (-37, 37):
        patch(m, skull, (3.65, 90 + d), 1.42, 0.74, -30 if d > 0 else 30, EYE, 0.10, 0.24, 24)
    m.bone = "head"
    for x in (-0.13, 0.13):
        p = skull(2.35, math.radians(90 - x * 60))[0]
        m.ball(p, (0.06, 0.07, 0.10), MAW, 6, 5)
    m.tube([skull(1.62, math.radians(90 + a), lift=-0.03)[0] for a in (-38, -20, 0, 20, 38)], lambda t: 0.075 * sin(pi * (0.08 + 0.84 * t)), MAW, 6)
    # Ribs, collar bones and spine, almost flush under the thin skin.
    def bone(fn, path, r):
        keyed = [(k, *p) for k, p in enumerate(path)]
        spots = [fn(t, math.radians(a), lift=-0.72 * r) for t, a in (curve(keyed, k / 4) for k in range(4 * len(path) - 3))]
        m.tube([p for p, _ in spots], lambda t: r * (0.35 + 0.65 * min(1, 5 * t, 5 - 5 * t)), SKIN, 7, weight=lambda t: spots[round(t * (len(spots) - 1))][1])
    for z in (0.0, 0.42, 0.84):
        for side in (1, -1):
            bone(trunk, [(4.5 + z, 90 - 14 * side), (4.65 + z, 90 - 40 * side), (4.85 + z, 90 - 70 * side), (4.95 + z, 90 - 100 * side)], 0.12)
    for side in (1, -1):
        bone(trunk, [(6.7, 90 - 10 * side), (6.45, 90 - 45 * side), (6.35, 90 - 80 * side)], 0.15)
    bone(trunk, [(8.0, 270), (6.6, 270), (5.0, 270), (3.4, 270), (2.0, 270)], 0.13)
    for k in range(13):
        p, w = trunk(8.0 - 0.5 * k, math.radians(270), lift=-0.02)
        m.bone = w
        m.ball(p, (0.17, 0.13, 0.13), SKIN, 8, 6)
    # Shoulder blades and hip bones.
    for side in (1, -1):
        bone(trunk, [(6.5, 270 + 26 * side), (5.8, 270 + 38 * side), (5.0, 270 + 34 * side)], 0.17)
        bone(trunk, [(2.6, 90 - 72 * side), (2.2, 90 - 50 * side), (1.7, 90 - 32 * side)], 0.15)

    joint = lambda *at: lambda t: max(0.55 * smoothstep(0.55, 0.0, abs(t - a)) for a in at)
    for s in ("l", "r"):
        m.on(s)
        m.loft([(1.2, 0.05, 14.95, 0.2, 0.2, "chest"), (1.45, 0.05, 14.95, 0.55, 0.55, "chest"), (1.95, 0.05, 14.6, 0.56, 0.6, "upperarm_l"), (2.2, 0.12, 13.3, 0.45, 0.50, "upperarm_l"), (2.42, 0.22, 11.9, 0.28, 0.31, "upperarm_l"),
                (2.5, 0.25, 11.3, 0.37, 0.40, "forearm_l"), (2.6, 0.12, 10.5, 0.42, 0.45, "forearm_l"), (2.72, -0.1, 8.7, 0.20, 0.25, "forearm_l"), (2.76, -0.17, 8.0, 0.24, 0.32, "hand_l"), (2.79, -0.25, 7.3, 0.23, 0.46, "hand_l"), (2.8, -0.28, 7.0, 0.14, 0.36, "hand_l")],
               SKIN, 14, 3, mask=joint(5, 8))
        # Three long fingers and a thumb.
        for y, long in ((-0.58, 1.35), (-0.28, 1.6), (0.02, 1.4)):
            m.loft([(2.8, y, 7.3, 0.13, 0.13, "hand_l"), (2.84, y * 1.15 - 0.03, 7.0 - long * 0.42, 0.115, 0.115, "hand_l"), (2.78, y * 1.2 - 0.08, 7.0 - long * 0.82, 0.10, 0.10, "hand_l"), (2.70, y * 1.2 - 0.10, 7.0 - long, 0.03, 0.03, "hand_l")], SKIN, 7, 2, mask=lambda t: 0.25 + 0.15 * t)
        m.loft([(2.72, -0.42, 7.75, 0.13, 0.13, "hand_l"), (2.55, -0.78, 7.2, 0.115, 0.115, "hand_l"), (2.42, -0.92, 6.7, 0.09, 0.09, "hand_l"), (2.38, -0.95, 6.5, 0.02, 0.02, "hand_l")], SKIN, 7, 2, mask=0.3)
        m.loft([(0.7, 0.1, 9.9, 0.2, 0.2, "hips"), (0.75, 0.1, 9.6, 0.62, 0.66, "hips"), (0.86, 0.1, 8.7, 0.68, 0.76, "thigh_l"), (0.91, 0.05, 7.2, 0.60, 0.66, "thigh_l"), (0.95, 0.0, 5.7, 0.37, 0.41, "thigh_l"), (0.95, -0.04, 5.0, 0.47, 0.52, "shin_l"),
                (0.97, 0.28, 3.9, 0.46, 0.60, "shin_l"), (1.0, 0.42, 1.8, 0.22, 0.28, "shin_l"), (1.0, 0.5, 0.95, 0.32, 0.40, "foot_l"), (1.0, 0.5, 0.35, 0.28, 0.40, "foot_l")], SKIN, 16, 3, mask=joint(5, 8))
        m.loft([(1.0, 1.0, 0.36, 0.1, 0.1, "foot_l"), (1.0, 0.85, 0.40, 0.32, 0.34, "foot_l"), (1.02, 0.1, 0.52, 0.40, 0.46, "foot_l"), (1.06, -0.9, 0.34, 0.48, 0.32, "foot_l"), (1.08, -1.35, 0.26, 0.42, 0.24, "foot_l"), (1.08, -1.5, 0.24, 0.2, 0.12, "foot_l")], SKIN, 14, 2, mask=0.2)
        for x, long in ((-0.28, 0.72), (0.0, 0.78), (0.27, 0.62)):
            m.loft([(1.08 + x, -1.1, 0.22, 0.15, 0.17, "foot_l"), (1.10 + 1.15 * x, -1.35 - long * 0.5, 0.2, 0.14, 0.16, "foot_l"), (1.11 + 1.25 * x, -1.35 - long, 0.15, 0.04, 0.05, "foot_l")], SKIN, 7, 2, mask=0.3)
    bared(bake([m.object(arm)], 2048, occlusion=1.2))
    clips(Motion(arm, m, BONES))


def clips(act):
    """Eight original frames for the walk, eight for the run, eight for the fall."""
    late = {"neck": 0.06, "head": 0.12, "forearm_l": 0.08, "forearm_r": 0.11, "hand_l": 0.16, "hand_r": 0.19}
    rest = {}
    act.play("idle", [(0, rest), (1.3, {"chest": (2, 0, 0), "neck": (2, 0, 3), "head": (-4, 0, 6), "move": (0.12, 0, -0.06), **pair(upperarm=(2, -3, 0), forearm=(-5, 0, 0), hand=(-4, 0, 0))}), (2.4, {"head": (2, 3, -2)}),
                      (3.4, {"chest": (0.5, 0, -2), "neck": (1, 0, -4), "head": (1, -3, -9), "move": (-0.12, 0, -0.03), **pair(upperarm=(-1, -1, 0), forearm=(-2, 0, 0))}), (4.6, rest)], loop=True, lag=late)

    # Left foot, starting at the original stride; the right is half a cycle on.
    foot = [(0, -4.6, 0.2, -12), (0, -4.9, 0, -2), (0, -3.4, 0, 0), (0, -0.5, 0, 0), (0, 3.5, 0.6, 22), (0, 5.0, 1.0, 38), (0, 3.3, 1.7, 48), (0, -0.8, 1.2, 20)]
    drop, sway = [-1.0, -1.25, -0.45, -0.08] * 2, [0.05, 0.2, 0.3, 0.22, -0.05, -0.2, -0.3, -0.22]
    walk = []
    for k in range(8):
        turn = cos((k - 1) * TAU / 8)
        walk.append((k * 0.12, {"move": (sway[k], 0, drop[k]), "hips": (3, -3 * sway[k], -7 * turn), "chest": (3, 2 * sway[k], 12 * turn), "neck": (-2, 0, -3 * turn), "head": (-3 + 2 * drop[k], 0, -2 * turn), "ankle_l": foot[k], "ankle_r": foot[(k + 4) % 8],
                                "upperarm_l": (20 * turn, -5, 0), "upperarm_r": (-22 * turn, 6, 0), "forearm_l": (-10 + 8 * turn, 0, 0), "forearm_r": (-11 - 8 * turn, 0, 0)}))
    act.play("walk", [*walk, (0.96, walk[0][1])], loop=True, lag={k: v * 0.5 for k, v in late.items()})

    # Long bounds: the trailing shin folds level with the ground.
    foot = [(0, -5.4, 0.9, -14), (0, -0.4, 0, 0), (0, 4.2, 0.7, 28), (0, 6.6, 1.4, 48), (0, 5.6, 3.4, 84), (0, 4.0, 3.7, 86), (0, -0.8, 3.2, 34), (0, -3.9, 1.3, 0)]
    drop = [-0.2, -0.1, -0.7, -0.7] * 2
    run = []
    for k in range(8):
        turn = cos(k * TAU / 8)
        l, r = 0.5 + 0.5 * turn, 0.5 - 0.5 * turn
        run.append((k * 0.08, {"move": (0, 0.6, drop[k]), "hips": (9, 0, -9 * turn), "chest": (9, 0, 17 * turn), "neck": (-4, 0, -4 * turn), "head": (-9, 0, -3 * turn), "ankle_l": foot[k], "ankle_r": foot[(k + 4) % 8],
                               "upperarm_l": (lerp(-52, 44, l), -7, 0), "upperarm_r": (lerp(-52, 44, r), 7, 0), "forearm_l": (lerp(-62, -22, l), 0, 0), "forearm_r": (lerp(-62, -22, r), 0, 0)}))
    act.play("run", [*run, (0.64, run[0][1])], loop=True, lag={k: v * 0.3 for k, v in late.items()})

    # The knees go first; it folds forward and lands on its brow.
    dead = {"hips": (82, -2, -4), "chest": (20, 0, 0), "neck": (8, 0, 26), "head": (14, 0, 18), "upperarm_l": (-14, -30, 0), "forearm_l": (-120, 0, 0), "upperarm_r": (0, 82, 0), "forearm_r": (-20, 98, 0),
            "thigh_l": (-128, 0, 36), "thigh_r": (-122, 0, -8), "shin_l": (136, 0, 0), "shin_r": (132, 0, 0), "foot_l": (36, 0, 0), "foot_r": (48, 0, 0), "move": (0.6, 2.0, 0)}
    fall = [
        (0, rest),
        (0.14, {"chest": (4, 0, 2), "neck": (6, 0, 0), "head": (6, 0, 3), "move": (0, 0, 0), **pair(upperarm=(-8, -4, 0), forearm=(-12, 0, 0), thigh=(-8, 0, 0), shin=(22, 0, 0), foot=(-14, 0, 0))}),
        (0.32, {"hips": (4, 0, 0), "chest": (12, 0, 2), "neck": (6, 0, 0), "head": (6, 0, 4), "move": (0, 0.6, 0), **pair(upperarm=(-22, -6, 0), forearm=(-28, 0, 0), thigh=(-62, -3, 0), shin=(116, 0, 0), foot=(20, 0, 0))}),
        (0.50, {"hips": (12, 0, 0), "chest": (26, 0, 0), "neck": (10, 0, 0), "head": (-4, 0, 2), "move": (0, 1.0, 0), **pair(upperarm=(-34, -10, 0), forearm=(-30, 0, 0), thigh=(-46, -4, 0), shin=(116, 0, 0), foot=(38, 0, 0))}),
        (0.68, {"hips": (62, 0, -2), "chest": (30, 0, -2), "neck": (-6, 0, 0), "head": (-10, 0, 4), "move": (0, 1.2, 0), **pair(upperarm=(-84, -10, 0), forearm=(-26, 0, 0), thigh=(-94, -4, 0), shin=(114, 0, 0), foot=(38, 0, 0))}),
        (0.86, {**dead, "neck": (0, 0, 20), "head": (4, 0, 10), "thigh_l": (-112, 0, 22), "thigh_r": (-108, 0, -6)}),
        (0.98, {**dead, "chest": (14, 0, 0), "neck": (2, 0, 26), "head": (8, 0, 18)}),
        (1.20, dead),
    ]
    act.play("fall", fall, legs=False, floor="rest", lag={"neck": 0.03, "head": 0.05, "hand_l": 0.05, "hand_r": 0.06})
    act.play("dead", [(0, dead), (0.1, dead)], legs=False, floor="rest")


USES = ["beast_parts.py", "motion_parts.py"]
MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_ALIEN_GREY"], "rig": "own",
                      "inferred": ["face, hands, toes and ribs, which the sprites are too small to show"]})}
