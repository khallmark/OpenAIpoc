"""Spitter. The unit sprites give the thin build, the level funnel and the legs
that lean back; the 13SPTTER plate gives the funnel mouth, hands and feet."""

from beast_parts import *
from motion_parts import *

R = "spitter"
HIDE, CORD, CLAW, MAW = (f"{R}.{s}" for s in ("hide", "vein", "claw", "gill"))

BONES = {
    "root": (None, (0, 0, 0), (0, 0, 2)),
    "hips": ("root", (0, 0.3, 11.8), (0, 0.2, 14.6)),
    "chest": ("hips", (0, 0.0, 14.8), (0, 0.1, 21.0)),
    "neck": ("chest", (0, 0.1, 21.4), (0, -2.2, 23.0)),
    "funnel": ("neck", (0, -2.2, 23.0), (0, -6.9, 22.9)),
    "upperarm_l": ("chest", (2.9, 0.1, 20.2), (3.75, 0.35, 16.0)),
    "forearm_l": ("upperarm_l", (3.75, 0.35, 16.0), (4.05, -0.3, 12.6)),
    "hand_l": ("forearm_l", (4.05, -0.3, 12.6), (4.1, -0.6, 10.8)),
    "thigh_l": ("hips", (1.35, 0.3, 11.6), (1.45, 0.65, 6.7)),
    "shin_l": ("thigh_l", (1.45, 0.65, 6.7), (1.55, 1.4, 1.5)),
    "foot_l": ("shin_l", (1.55, 1.4, 1.5), (1.7, -1.6, 0.4)),
}

TRUNK = [
    (0, 0.20, 10.2, 0.3, 0.3, "hips"), (0, 0.15, 10.7, 1.5, 1.15, "hips"), (0, 0.10, 12.0, 2.15, 1.6, "hips"), (0, -0.10, 13.6, 2.1, 1.65, "hips"),
    (0, -0.25, 15.7, 1.95, 1.6, "chest"), (0, -0.55, 17.6, 2.75, 2.0, "chest"), (0, -0.40, 19.3, 3.45, 2.15, "chest"), (0, -0.20, 20.7, 3.2, 1.95, "chest"),
    (0, -0.55, 22.0, 1.95, 1.5, "neck"), (0, -1.70, 22.75, 1.45, 1.3, "neck"), (0, -3.30, 22.95, 1.16, 1.12, "funnel"), (0, -5.00, 22.9, 1.2, 1.18, "funnel"),
    (0, -6.10, 22.85, 1.42, 1.4, "funnel"), (0, -6.55, 22.8, 1.72, 1.68, "funnel"), (0, -6.85, 22.8, 1.66, 1.62, "funnel"),
]
# Roots from the funnel over chest, shoulders and back: (key in TRUNK, degrees
# from the left towards the front).
VEINS = [[(12.2, 90), (10, 96), (8, 84), (6.6, 92), (5.4, 80)], [(12, 60), (10, 52), (8.3, 58), (7, 48), (5.8, 62), (4.8, 55)], [(12, 125), (10, 122), (8.2, 130), (7, 122), (6, 136)],
         [(11.8, 20), (9.6, 12), (8, 24), (7, 8)], [(11.8, 160), (9.6, 170), (8, 158), (7, 172)], [(11.6, 270), (9.5, 262), (8, 276), (6.4, 268), (5, 280)], [(8, 52), (7.3, 30), (6.6, 26)], [(8, 132), (7.3, 150), (6.6, 156)],
         [(2.9, 5), (2.6, 40), (3.1, 70), (2.7, 100), (3.0, 140), (2.7, 178)],
         [(12.6, 75), (10.6, 70), (9, 76), (7.4, 66), (6.2, 76), (5.2, 68), (4.2, 78)], [(12.6, 108), (10.4, 112), (8.8, 104), (7.2, 112), (5.9, 104), (4.6, 114)], [(7.2, 112), (6.4, 128), (5.4, 122), (4.4, 134)], [(7.4, 66), (6.6, 40), (5.4, 44)],
         [(12.4, 35), (10.4, 32), (8.6, 40), (7.4, 28)], [(12.4, 148), (10.4, 150), (8.6, 142), (7.4, 154)], [(12.2, 235), (10, 240), (8, 232), (6, 242), (4.4, 234)], [(12.2, 305), (10, 298), (8, 308), (6, 296), (4.4, 306)],
         [(3.4, 8), (3.7, 50), (3.3, 90), (3.8, 130), (3.4, 172)], [(2.8, 188), (3.2, 230), (2.7, 270), (3.1, 310), (2.8, 352)]]


BONES_ALL = both(BONES)


def paints():
    leather(HIDE, 0xA070BE, 0x5C3A80, 0xC092DA, 0x32243E, grain=6.4, folds=0.2, height=(3, 25), grime=(0x140C1C, 0.9), rough=0.40, bump=0.36, web=(0x345E42, 0.34, 0.045, (0.44, 0.56)))

    def gnarl(n, c, r):
        knot = n.noise(3.4, 5, rough=0.65)
        c = n.mix(n.math("MULTIPLY", n.ramp(knot, 0.48, 0.70), 0.7), c, rgb(0x649A6C))
        return n.mix(n.math("MULTIPLY", n.ramp(knot, 0.46, 0.30), 0.6), c, rgb(0x3A2A4A)), r, (knot, 0.12)
    material(CORD, 0x345E42, 0.36, 0.0, custom=gnarl, grime=(0x0E1612, 0.8), bevel=0, grime_size=0.7)
    material(CLAW, 0xC9BBCB, 0.28, 0.0, vary=(0x8E7C94, 1.6, 0.6), grime=(0x2E2036, 0.7), bevel=0, grime_size=0.5)

    def gullet(n, c, r):
        ring = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
        rib = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.math("ADD", ring, n.math("MULTIPLY", n.noise(1.2, 3), 0.9)), 11.0)), 0.5), 0.5)
        lip = n.ramp(ring, -6.1, -6.7)
        c = n.mix(n.math("MULTIPLY", rib, 0.5), c, rgb(0x3A3444))
        return n.mix(n.math("MULTIPLY", lip, 0.85), c, rgb(0x4E6A58)), r, (rib, 0.12)
    material(MAW, 0x17121C, 0.34, 0.0, custom=gullet, grime=(0x08060A, 0.8), bevel=0, grime_size=1.4)


def clips(act):
    """The original frames set the poses: eight for the walk, twelve for the
    spit and six for the fall."""
    rest = {}
    breath = {"chest": (3.0, 0, 0), "neck": (-6, 0, 3), "funnel": (-5, 0, 2), "move": (0.18, 0, -0.10), **pair(upperarm=(2, -4, 0), forearm=(-5, 0, 0))}
    sniff = {"chest": (0.5, 0, -2), "neck": (3, 0, -7), "funnel": (4, 0, -6), "move": (-0.15, 0, -0.04), **pair(upperarm=(1, -1, 0), forearm=(-2, 0, 0))}
    act.play("idle", [(0, rest), (1.2, breath), (2.3, {}), (3.2, sniff), (4.2, rest)], loop=True, lag={"neck": 0.10, "funnel": 0.18, "forearm_l": 0.12, "forearm_r": 0.16})

    # Left foot, starting at the original stride; the right is half a cycle on.
    foot = [(0, -6.6, 0.3, -14), (0, -7.0, 0, -2), (0, -5.0, 0, 0), (0, -0.7, 0, 0), (0, 5.2, 0.9, 24), (0, 7.3, 1.5, 40), (0, 4.2, 2.4, 48), (0, -1.0, 1.7, 24)]
    drop, sway = [-1.7, -1.9, -0.7, -0.15] * 2, [0.1, 0.35, 0.5, 0.4, -0.1, -0.35, -0.5, -0.4]
    walk = []
    for k in range(8):
        turn = cos((k - 1) * TAU / 8)
        l, r = foot[k], foot[(k + 4) % 8]
        walk.append((k * 0.12, {
            "move": (sway[k], 0, drop[k]), "hips": (3, -2.5 * sway[k], -8 * turn), "chest": (2 - 2 * drop[k], 2 * sway[k], 13 * turn), "neck": (-4 + 2 * drop[k], 0, -6 * turn), "funnel": (1.5 * drop[k] + 2, 0, 0),
            "ankle_l": l, "ankle_r": r, "upperarm_l": (13 * turn, -4, 0), "upperarm_r": (-16 * turn, 5, 0), "forearm_l": (-9 + 6 * turn, 0, 0), "forearm_r": (-10 - 7 * turn, 0, 0)}))
    act.play("walk", [*walk, (8 * 0.12, walk[0][1])], loop=True, lag={"chest": 0.03, "neck": 0.06, "funnel": 0.09, "forearm_l": 0.07, "forearm_r": 0.07})

    # Breathes in, rears up with the funnel to the sky, then throws the whole
    # body forward and spits.
    fire = [
        (0, rest),
        (0.16, {"chest": (4, 0, 0), "neck": (4, 0, 0), "move": (0, 0.1, -0.25), **pair(upperarm=(-6, 2, 0), forearm=(-14, 0, 0))}),
        (0.32, {"chest": (7, 0, 0), "neck": (7, 0, 0), "move": (0, 0.2, -0.5), **pair(upperarm=(-8, 4, 0), forearm=(-22, 0, 0))}),
        (0.46, {"chest": (7, 0, 0), "neck": (2, 0, 0), "move": (0, 0.1, -0.5), **pair(upperarm=(-8, 2, 0), forearm=(-28, 0, 0))}),
        (0.60, {"hips": (-3, 0, 0), "chest": (8, 0, 0), "neck": (-36, 0, 0), "funnel": (-14, 0, 0), "move": (0, -0.2, -0.1), **pair(upperarm=(-8, 14, 0), forearm=(-38, 0, 0))}),
        (0.74, {"hips": (-5, 0, 0), "chest": (-10, 0, 0), "neck": (-36, 0, 0), "funnel": (-25, 0, 0), "move": (0, -0.4, -0.05), **pair(upperarm=(-14, 16, 6), forearm=(-24, 0, 0))}),
        (0.98, {"hips": (-6, 0, 0), "chest": (-20, 0, 0), "neck": (-42, 0, 0), "funnel": (-30, 0, 0), "move": (0, -0.5, -0.05), **pair(upperarm=(-14, 12, 6), forearm=(-20, 0, 0))}),
        (1.08, {"hips": (-6, 0, 0), "chest": (26, 0, 0), "neck": (-58, 0, 0), "funnel": (-12, 0, 0), "move": (0, 0.8, -1.0), **pair(upperarm=(14, -14, 0), forearm=(-18, 0, 0))}),
        (1.18, {"hips": (4, 0, 0), "chest": (76, 0, 0), "neck": (-62, 0, 0), "funnel": (0, 0, 0), "move": (0, 1.9, -1.6), **pair(upperarm=(38, -56, -20), forearm=(-5, 0, 0))}),
        (1.40, {"hips": (3, 0, 0), "chest": (68, 0, 0), "neck": (-54, 0, 0), "funnel": (0, 0, 0), "move": (0, 2.0, -1.3), **pair(upperarm=(28, -58, -14), forearm=(-3, 0, 0))}),
        (1.62, {"hips": (-6, 0, 0), "chest": (52, 0, 0), "neck": (-38, 0, 0), "move": (0, 1.6, -0.8), **pair(upperarm=(8, -48, 0), forearm=(-8, 0, 0))}),
        (1.84, {"hips": (5, 0, 0), "chest": (16, 0, 0), "neck": (-16, 0, 0), "move": (0, 0.5, -0.3), **pair(upperarm=(2, -20, 0), forearm=(-8, 0, 0))}),
        (2.10, rest),
    ]
    act.play("fire", fire, lag={"funnel": 0.03, "forearm_l": 0.04, "forearm_r": 0.05})

    # Jolts back, folds to its knees and drops on its chest.
    dead = {"hips": (82, -2, -4), "chest": (18, 0, 0), "neck": (0, 0, 40), "funnel": (8, 0, 40), "upperarm_l": (-14, -30, 0), "forearm_l": (-128, 0, 0), "upperarm_r": (0, 82, 0), "forearm_r": (-20, 98, 0),
            "thigh_l": (-128, 0, 36), "thigh_r": (-122, 0, -8), "shin_l": (136, 0, 0), "shin_r": (132, 0, 0), "foot_l": (36, 0, 0), "foot_r": (48, 0, 0), "move": (0, 4.6, 0)}
    fall = [
        (0, rest),
        (0.14, {"hips": (-16, 0, 0), "chest": (8, 0, 4), "neck": (-46, 0, 6), "funnel": (-10, 0, 0), "move": (0, 0.1, 0), **pair(upperarm=(24, -10, 0), forearm=(-8, 0, 0), thigh=(-2, 0, 0), shin=(38, 0, 0), foot=(-14, 0, 0))}),
        (0.34, {"hips": (2, 0, 0), "chest": (22, 0, 3), "neck": (-14, 0, 4), "move": (0, 0.4, 0), **pair(upperarm=(-4, 6, 0), forearm=(-34, 0, 0), thigh=(-46, 0, 0), shin=(88, 0, 0), foot=(12, 0, 0))}),
        (0.58, {"hips": (18, 0, 0), "chest": (46, 0, -3), "neck": (-28, 0, 0), "move": (0, 1.8, 0), **pair(upperarm=(-24, 4, 0), forearm=(-34, 0, 0), thigh=(-44, -5, 0), shin=(92, 0, 0), foot=(14, 0, 0))}),
        (0.78, {"hips": (52, 0, -3), "chest": (50, 0, -8), "neck": (-6, 0, 0), "move": (0, 2.8, 0), **pair(upperarm=(-34, 2, 0), forearm=(-38, 0, 0), thigh=(-64, -8, 0), shin=(98, 0, 0), foot=(20, 0, 0))}),
        (1.02, dead),
        (1.12, {**dead, "chest": (13, 0, 0), "neck": (-6, 0, 40)}),
        (1.30, dead),
    ]
    act.play("fall", fall, legs=False, floor="rest", lag={"funnel": 0.05, "neck": 0.03})
    act.play("dead", [(0, fall[-1][1]), (0.1, fall[-1][1])], legs=False, floor="rest")


def build():
    paints()
    arm = rig("rig", BONES_ALL)
    m = Beast(R)
    trunk = m.loft(TRUNK, HIDE, 28, bore=((-0.06, 0.93), (0.05, 0.86), (0.45, 0.72), (1.8, 0.50), (3.4, 0.34)), inner=MAW)
    for path in VEINS:
        m.vein(trunk, path, 0.17, CORD, 6)
    for s in ("l", "r"):
        m.on(s)
        # The plate's limbs are heavier than the sprites'.
        heavy = lambda keys, k: [(x, y, z, k * w, k * h, bone) for x, y, z, w, h, bone in keys]
        sleeve = m.loft(heavy([(1.6, 0.15, 20.7, 0.3, 0.3, "chest"), (2.0, 0.15, 20.65, 1.0, 1.1, "chest"), (2.9, 0.1, 20.0, 1.05, 1.15, "upperarm_l"), (3.4, 0.2, 18.2, 0.88, 1.0, "upperarm_l"),
                (3.72, 0.35, 16.2, 0.72, 0.8, "upperarm_l"), (3.9, 0.15, 14.8, 0.95, 1.05, "forearm_l"), (4.02, -0.2, 13.2, 0.62, 0.68, "forearm_l"),
                (4.08, -0.35, 12.3, 0.55, 0.62, "hand_l"), (4.1, -0.5, 11.4, 0.55, 0.72, "hand_l"), (4.08, -0.6, 10.9, 0.3, 0.45, "hand_l")], 1.2), HIDE, 16, mask=lambda t: 0.95 * smoothstep(3.6, 7.0, t))
        for k in range(3):
            # Three hooked claws.
            y = -1.05 + 0.48 * k
            m.loft([(4.1, y + 0.1, 11.3, 0.24, 0.24, "hand_l"), (4.12, y - 0.05, 10.6, 0.22, 0.22, "hand_l"), (4.0, y - 0.12, 10.0, 0.15, 0.15, "hand_l"), (3.75, y - 0.12, 9.55, 0.02, 0.02, "hand_l")], CLAW, 8, 2)
        leg = m.loft(heavy([(1.2, 0.3, 12.8, 0.3, 0.3, "hips"), (1.25, 0.3, 12.2, 1.0, 1.2, "hips"), (1.38, 0.3, 10.4, 1.25, 1.45, "thigh_l"), (1.42, 0.45, 8.3, 1.08, 1.2, "thigh_l"), (1.45, 0.7, 6.6, 0.86, 0.95, "thigh_l"),
                (1.5, 1.05, 4.7, 0.92, 1.02, "shin_l"), (1.52, 1.35, 2.7, 0.68, 0.78, "shin_l"), (1.55, 1.4, 1.4, 0.74, 0.9, "foot_l"), (1.55, 1.35, 0.7, 0.6, 0.8, "foot_l")], 1.14), HIDE, 18, mask=lambda t: 0.95 * smoothstep(3.0, 6.6, t))
        for path in ([(1.6, 200), (2.4, 150), (3.0, 90), (3.6, 60)], [(4.6, 200), (5.0, 140), (4.7, 80), (5.2, 20)], [(2.2, 330), (2.8, 280), (3.5, 300), (4.2, 250)], [(5.4, 330), (5.8, 270), (5.4, 210)]):
            m.vein(sleeve, path, 0.12, CORD)
        for path in ([(1.8, 180), (2.3, 240), (2.0, 300), (2.5, 350)], [(4.0, 190), (4.4, 250), (4.1, 310), (4.8, 350)], [(4.4, 250), (5.2, 262), (6.0, 280)],
                     [(2.6, 60), (3.1, 100), (2.8, 150), (3.3, 185)], [(3.6, 20), (4.0, 70), (3.7, 120), (4.1, 170)], [(5.0, 30), (5.4, 90), (5.0, 150)]):
            m.vein(leg, path, 0.13, CORD)
        m.loft([(1.55, 2.45, 0.55, 0.2, 0.2, "foot_l"), (1.55, 2.2, 0.62, 0.6, 0.55, "foot_l"), (1.58, 1.2, 0.85, 0.82, 0.82, "foot_l"), (1.62, -0.2, 0.72, 0.92, 0.7, "foot_l"),
                (1.66, -1.0, 0.55, 0.95, 0.53, "foot_l"), (1.68, -1.4, 0.45, 0.7, 0.38, "foot_l")], HIDE, 16, mask=0.9)
        for k in (-1, 1):
            # Two thick toes, split like a hoof.
            x = 1.68 + 0.44 * k
            m.loft([(x, -0.6, 0.55, 0.4, 0.45, "foot_l"), (x + 0.05 * k, -1.6, 0.52, 0.52, 0.5, "foot_l"), (x + 0.09 * k, -2.15, 0.42, 0.42, 0.38, "foot_l"), (x + 0.1 * k, -2.5, 0.25, 0.06, 0.06, "foot_l")], HIDE, 10, mask=0.9)
    bared(bake([m.object(arm)], 2048, occlusion=1.6))
    socket("muzzle", (0, -6.8, 22.8), arm, aim=(0, -1, 0), bone="funnel")
    clips(Motion(arm, m, BONES_ALL))


USES = ["beast_parts.py", "motion_parts.py"]
MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "pilot", "covers": ["AGENTTYPE_SPITTER"], "rig": "own",
                      "inferred": ["back of the hands and soles"]})}
