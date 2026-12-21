"""The plain agent under every suit, cut into the same five parts the sprites
use (packs xcom1a to xcom1e). Geometry only: it fixes proportions and seams
and lends any part to an armoured agent."""

from humanoid_parts import *

R = "xcom-agent"
C = f"{R}.clay"
# The bare arm ends in a rounded shoulder; plate hides it on a suit.
ROUND = [(-0.13, 0.15), (-0.12, 0.45), (-0.09, 0.78), (-0.03, 1.0), (0.04, 1.08), *ARM[2:]]


def body(arm):
    m = Suit("body").on("l").rigid("chest")
    skin = torso(TRUNK)
    zs = [13.3, 13.8, 14.4, 15.0, 15.6, 16.2, 16.8, 17.5, 18.2, 18.9, 19.5, 20.0, 20.4, 20.8, 21.2, 21.6, 22.1]
    loft(m, skin, zs, C, trunk_weight, 24)
    m.rigid("chest")
    m.shell(skin, (-10, 10, 5), 16.2, 20.2, C, 0.12, 6)
    m.rigid("hips")
    m.shell(skin, (0, 360, 21), 14.3, 14.9, C, 0.16, 4)
    return m.deepen(1.2).object(arm)


def legs(arm):
    m = Suit("legs").on("l").rigid("hips")
    rows = loft(m, torso(TRUNK), [12.35, 12.8, 13.4, 14.0, 14.6, 15.1], C, trunk_weight, 24)
    m.cap(rows[0], C, flip=True)
    for s in ("l", "r"):
        m.on(s)
        limb(m, "thigh", "shin", LEG, C, "hips", 22, 14, None, (0, 0.93))
        ankle = Vector(LIMBS["foot"][1])
        m.bone = f"foot_{s}"
        m.tube([ankle + Vector((0, 0.05, 0.9)), ankle, ankle + Vector((0, -0.05, -0.75))], lambda t: 0.66 + 0.12 * t, C, sides=12,
               weight=lambda t: mix(f"shin_{s}", f"foot_{s}", t * 1.8))
        rows = []
        for y, w, h in [(1.25, 0.42, 0.95), (0.95, 0.70, 1.2), (0.2, 0.76, 1.3), (-0.6, 0.80, 1.1), (-1.5, 0.84, 0.9), (-2.2, 0.72, 0.72), (-2.6, 0.3, 0.45)]:
            x = 1.76 + 0.05 * -y
            rows.append([m.v((x + w * cos(a), y, h * max(0, sin(a)) ** 0.72)) for a in [pi * i / 10 for i in range(11)]])
        m.grid(rows, C, wrap=True)
        m.f(rows[0][::-1], C)
        m.f(rows[-1], C)
    return m.deepen(1.2).object(arm)


def head(arm):
    m = Suit("helmet").on("l").rigid("head")
    keys = [(21.9, 0.86, 0.95, 0.02), (22.4, 0.9, 1.0, -0.05), (22.75, 1.0, 1.45, -0.18), (23.3, 1.2, 1.62, -0.12), (24.1, 1.38, 1.72, 0.0), (24.9, 1.38, 1.72, 0.08), (25.6, 1.12, 1.45, 0.1), (26.0, 0.62, 0.85, 0.1), (26.13, 0.05, 0.05, 0.1)]
    loft(m, torso(keys), [k[0] for k in keys], C, lambda z: mix("neck", "head", (z - 21.8) / 0.8), 20)
    m.prism([(-1.5, 24.3), (-2.05, 23.6), (-1.5, 23.45)], -0.2, 0.2, C, bevel=0.04)
    for s in (-1, 1):
        m.ball((s * 1.34, 0.15, 24.0), (0.14, 0.32, 0.45), C, sides=8, rings=6)
    return m.object(arm)


def sleeve(side):
    def make(arm):
        m = Suit("left_arm" if side == "l" else "right_arm").on(side)
        limb(m, "upperarm", "forearm", ROUND, C, f"clavicle_{side}", 30, 12, None, (0, 1))
        m.rigid("clavicle")
        m.ball(Vector(LIMBS["upperarm"][1]) + Vector((-0.45, 0, -0.2)), (1.2, 1.12, 1.2), C, sides=12, rings=8)
        glove(m, C)
        return m.deepen(1.15).object(arm)
    return make


def build():
    material(C, 0x9A9A96, 0.7, 0.0)
    arm = skeleton()
    bake([f(arm) for f in (body, legs, head, sleeve("l"), sleeve("r"))], 512, occlusion=1.6)
    sockets(arm)
    animate(arm)


USES = ["humanoid_parts.py"]
MODELS = {R: (build, {"kind": "agent", "space": "ground", "status": "blockout", "rig": "humanoid",
                      "covers": [f"AGENTTYPE_X-COM_AGENT_{x}" for x in ("HUMAN", "HYBRID", "ANDROID")]})}
