"""Ordinary civilians. Only the eight-way unit sprites show them."""

from civilian_parts import *


def balloon_dress(name):
    """nw3: strapless yellow balloon dress, wide disc hat and pointed ankle boots."""
    def build():
        c = clay(name, {"skin": 0xC8, "dress": 0x96, "hat": 0x78, "boots": 0x82})
        skin, over = figure(WOMAN, 0.65), figure(WOMAN, 0.65, cloth=True)
        balloon = torso([(9.7, 2.30, 2.0, 0.30), (10.2, 3.0, 2.65, 0.32), (11.5, 3.45, 3.05, 0.35), (12.8, 3.35, 2.95, 0.35), (14.3, 2.65, 2.30, 0.25), (15.8, 1.85, 1.50, 0.10), (16.8, 1.66, 1.30, 0.03)])

        def dress(u, z, lift=0.0):
            return balloon(u, z, lift).lerp(over(u, z, lift + 0.12), smoothstep(16.0, 17.2, z))

        def neckline(u):
            # Low at the back, a shallow dip between the cups at the front.
            front = cos(math.radians(u))
            return lerp(17.7, 19.75, smoothstep(-0.55, 0.25, front)) - 0.45 * max(0, front) ** 12

        def body(m):
            trunk(m, skin, c["skin"])
            drape(m, dress, neckline, 9.8, c["dress"], weight=lambda p: hang(p, 0.75, 3.2), sides=32, rows=16, thick=0.14)

        def legs(m):
            hips(m, skin, c["skin"])
            for s in "lr":
                leg(m, s, c["skin"], 0.74)
                shoe(m, s, c["boots"], 2.8, 0.62, 1.05, 0.22)
                shaft(m, s, around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 0.58 + 0.19 * (1 - v)), 0.52, 1.08, c["boots"], "shin")

        def helmet(m):
            head(m, c["skin"], 0.80, 0.96)
            hat(m, (0, 0.05, 24.55), [(0.05, 0), (0.0, 2.0), (0.0, 3.85), (0.10, 3.98), (0.22, 3.85), (0.34, 1.65), (0.62, 1.42), (0.78, 0.9), (0.82, 0)], c["hat"], tilt=11, sides=36)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.70)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "civilian-female-2": (balloon_dress("civilian-female-2"), {
        "kind": "agent", "space": "ground", "status": "blockout", "rig": "humanoid", "covers": ["AGENTTYPE_CIVILIAN_FEMALE_2"],
        "inferred": ["face and hair under the hat", "legs under the dress"]}),
}
