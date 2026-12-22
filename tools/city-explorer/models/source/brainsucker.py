"""Brainsucker. The 02BRSUCK plate gives the brow, trunk, pores and pointed
legs; the sprites give the size, the low walking stance and the jump."""

from flesh_parts import *

R = "brainsucker"
CLAY, WET, HORN = f"{R}.clay", f"{R}.wet.clay", f"{R}.horn.clay"

# hip, knee and tip of each leg in the plate's stance, which is also the jump
LEGS = {
    "fl": ((1.5, -1.9, 4.1), (3.1, -2.7, 4.3), (3.4, -3.3, 0.0)),
    "fr": ((-1.5, -1.9, 4.1), (-3.1, -2.7, 4.3), (-3.4, -3.3, 0.0)),
    "rl": ((1.7, 1.5, 4.1), (3.5, 2.1, 4.2), (3.8, 2.5, 0.0)),
    "rr": ((-1.7, 1.5, 4.1), (-3.5, 2.1, 4.2), (-3.8, 2.5, 0.0)),
}
TRUNK = [(0, -4.3, 4.7), (0, -4.9, 3.8), (0, -5.05, 2.8), (0, -4.95, 1.7)]


def build():
    material(CLAY, 0xB4A898, 0.7, bevel=0)
    material(WET, 0x6E5A58, 0.35, bevel=0)
    material(HORN, 0xD8D0BE, 0.45, bevel=0)

    bones = {"root": (None, (0, 0, 0), (0, 0, 1)), "hips": ("root", (0, 0.4, 4.6), (0, 0.4, 6.6)), "head": ("hips", (0, -1.8, 5.4), (0, -4.3, 5.0)),
             "trunk_1": ("head", TRUNK[0], TRUNK[2]), "trunk_2": ("trunk_1", TRUNK[2], TRUNK[3])}
    for k, (hip, knee, tip) in LEGS.items():
        bones[f"thigh_{k}"] = ("hips", hip, knee)
        bones[f"shin_{k}"] = (f"thigh_{k}", knee, tip)
    arm = rig("rig", bones)

    f = Flesh(0.8)
    f.lump((0, 0.35, 5.45), (2.85, 3.05, 2.55), "hips")
    f.lump((0, 0.2, 4.0), (2.2, 2.6, 1.45), "hips")
    for s in (-1, 1):  # swollen temples, where the pores sit
        f.lump((s * 1.75, -1.35, 5.85), (1.15, 1.3, 1.1), "hips")
        f.limb([(s * 0.30, -5.35, 5.05), (s * 1.30, -4.75, 5.62)], (0.42, 0.40), "head", 0.3)  # brow
    f.limb([(0, -1.2, 5.7), (0, -3.1, 5.45), (0, -4.2, 5.05)], (2.1, 1.75, 1.4), ["head", "head"])
    f.limb(TRUNK, (1.2, 1.02, 0.82, 0.52), ["trunk_1", "trunk_1", "trunk_2"], 0.5)
    for k, (hip, knee, tip) in LEGS.items():
        s = 1 if k[1] == "l" else -1
        mid = tuple(lerp(a, b, 0.42) + c for a, b, c in zip(knee, tip, (s * 0.12, 0, 0)))
        f.limb([hip, knee], (1.05, 0.92), f"thigh_{k}", 0.6)
        f.limb([knee, mid, (tip[0], tip[1], 0.14)], (0.92, 0.74, 0.13), f"shin_{k}", 0.35)

    # Pores: three on each temple and two on the inner side of each leg.
    pores = []
    for s in (-1, 1):
        for turn, up, r in ((42, 25, 0.24), (60, 22, 0.30), (80, 25, 0.32)):
            a, b = math.radians(turn), math.radians(up)
            pores.append((*f.on((s * 0.4, -0.2, 5.2), (s * sin(a) * cos(b), -cos(a) * cos(b), sin(b))), r, "hips"))
        for k in ("fl", "rl") if s > 0 else ("fr", "rr"):
            _, knee, tip = LEGS[k]
            for t in (0.28, 0.52):
                c = Vector(knee).lerp(Vector(tip), t)
                pores.append((*f.on(c, (-s * 0.75, -1, 0)), 0.21, f"shin_{k}"))
    # The mouth of the trunk and the eye sockets.
    end = Vector(TRUNK[-1])
    f.cut(end + Vector((0, 0.02, -0.52)), (0.27, 0.27, 0.55), 0.08)
    eyes = []
    for s in (-1, 1):
        p, q = f.on((s * 0.70, -3.4, 4.72), (s * 0.12, -1, 0.0))
        eyes.append((p, q))
        f.cut(p + q * 0.12, (0.42, 0.42, 0.40), 0.12)
    for p, q, r, _ in pores:
        f.cut(p + q * r * 0.35, (r, r, r), 0.1)

    m = Mesh(R)
    f.skin(m, CLAY, 0.16, 9000, soft=0.28, floor=0.0, inside=WET)
    for p, q, r, bone in pores:  # a raised lip round each pore
        m.bone = bone
        m.xf = Matrix.Translation(p) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m.lathe([(-0.10, r * 1.55), (0.05, r * 1.32), (0.07, r * 1.08), (-0.10, r * 0.95), (-0.10, r * 1.55)], CLAY, axis="z", sides=12, caps=False, flow=1)
    m.xf = Matrix()
    m.bone = "head"
    for p, q in eyes:
        m.ball(p - q * 0.20, 0.34, WET, 14, 9)
    ob = m.object(arm)
    bake([ob], 512, occlusion=1.2)

    # The sprites stand low, with one diagonal pair of legs reaching out.
    def stance(feet, move=(0, 0, 0), nod=0.0, sniff=0.0):
        pose = {"move": move, "head": (nod, 0, 0), "trunk_1": (sniff, 0, 0), "trunk_2": (sniff, 0, 0)}
        for k, (x, y, z) in feet.items():
            s = 1 if k[1] == "l" else -1
            pose |= reach(bones, f"thigh_{k}", f"shin_{k}", (x, y, z), (s * 1.0, 0.45 if k[0] == "f" else -0.45, 0.35), move)
        return pose

    def step(phase):
        """The body stays level while the diagonal pairs shuffle."""
        feet = {}
        for k, (x, y) in {"fl": (1.7, -2.6), "fr": (-1.6, -3.0), "rl": (3.0, 3.2), "rr": (-2.9, 3.1)}.items():
            t = phase + (0.5 if k in ("fl", "rr") else 0)
            feet[k] = (x, y - 0.75 * cos(t * TAU), max(0, 0.8 * sin(t * TAU)))
        return stance(feet, (0.3, -0.45, -0.45 + 0.08 * sin(phase * 2 * TAU)), -16, 9)

    rest = {"fl": (1.8, -2.6, 0.4), "fr": (-1.4, -3.7, 0), "rl": (3.0, 3.6, 0), "rr": (-2.9, 3.4, 0.1)}
    calm = lambda k: stance(rest, (0.3, -0.45, -0.45 + 0.07 * sin(k * TAU)), -17 + 1.5 * sin(k * TAU), 9 + 4 * sin(k * TAU))
    clip(arm, "idle", [(k * 0.25, calm(k / 8)) for k in range(9)])
    clip(arm, "walk", [(k / 12, step(k / 8)) for k in range(9)])
    # The jump leaves the ground behind it: the body tips back over its feet.
    still = stance({"fl": (3.0, -0.9, 0), "fr": (-3.0, -0.9, 0), "rl": (3.3, 3.9, 0), "rr": (-3.3, 3.9, 0)}, (0, 1.9, 0.55), 6)
    clip(arm, "jump", [(0, still), (1 / 24, still)])


MODELS = {R: (build, {"kind": "alien", "space": "ground", "status": "blockout", "covers": ["AGENTTYPE_BRAINSUCKER"], "rig": "own",
                      "inferred": ["back of the dome"]})}
USES = ["flesh_parts.py"]
