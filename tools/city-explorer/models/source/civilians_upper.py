"""Upper class civilians. Only the eight-way unit sprites show them."""

from civilian_parts import *


def coat_man(name):
    """rm2: long red coat with cap sleeves over a blue tunic, and a broad hat."""
    def build():
        c = clay(name, {"skin": 0xC8, "coat": 0x8C, "vest": 0x70, "tunic": 0x54, "shirt": 0xB4, "hat": 0x40})
        skin = figure(MAN)
        # The tails flare a little and stay outside the tunic.
        coat = torso([(8.0, 3.10, 2.45, 0.40), (10.5, 3.05, 2.38, 0.35), (12.4, 2.95, 2.25, 0.30), (14.2, 2.82, 2.05, 0.25), (15.8, 2.78, 1.95, 0.20), (17.4, 2.80, 1.98, 0.15), (18.9, 2.90, 2.10, 0.12),
                      (19.9, 2.75, 1.95, 0.12), (20.6, 2.25, 1.62, 0.18), (21.2, 1.45, 1.35, 0.18), (21.5, 1.22, 1.25, 0.15)])
        tunic = torso([(9.6, 2.80, 1.98, 0.05), (12.2, 2.70, 1.92, 0.08), (13.8, 2.25, 1.72, 0.10), (15.6, 2.02, 1.55, 0.08)])

        def body(m):
            trunk(m, skin, c["vest"])
            drape(m, tunic, 15.6, lambda u: 10.0 + 0.45 * (1 - cos(math.radians(u))), c["tunic"], thick=0.14)
            # Longer at the wearer's left, as in the two rear views.
            drape(m, coat, 21.45, lambda u: 8.9 - 0.8 * sin(math.radians(u)), c["coat"], arc=lambda t: (lerp(24, 74, t ** 0.7), 360 - lerp(24, 74, t ** 0.7)), sides=30, rows=14)

        def legs(m):
            hips(m, skin, c["shirt"])
            for s in "lr":
                leg(m, s, c["shirt"], 0.82)
                shoe(m, s, c["hat"], 2.7, 0.74, 1.2, 0.45)
                shaft(m, s, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.66), 0.82, 1.05, c["hat"], "shin")

        def helmet(m):
            head(m, c["skin"], 0.80, 1.05)
            hat(m, (0, -0.20, 23.55), [(0.10, 0), (0.0, 1.5), (-0.05, 2.35), (0.12, 2.52), (0.42, 2.42), (0.62, 1.95), (1.30, 1.85), (1.80, 1.45), (2.05, 0.8), (2.12, 0)], c["hat"], tilt=-5)

        def sleeve(s):
            def make(m):
                arm(m, s, c["shirt"], 0.82)
                arm(m, s, c["coat"], 1.0, 0.30)
                shaft(m, s, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.66), 0.80, 0.98, c["coat"], "forearm", rows=3)
                hand(m, s, c["skin"], 0.92)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def long_skirt(name):
    """rw3: ankle-length skirt, bodice with a dipping hem, shawl and soft hat."""
    def build():
        c = clay(name, {"skin": 0xC8, "skirt": 0xB4, "bodice": 0x82, "shawl": 0xD2, "hat": 0x6A})
        skin = figure(WOMAN, 0.85)
        # The bodice hangs loose where the body narrows.
        over = figure([(z, max(rx, 2.05) if z < 19.5 else rx, max(ry, 1.32) if z < 19.5 else ry, cy) for z, rx, ry, cy in WOMAN], 0.85, cloth=True)
        below = torso([(9.5, 2.95, 2.12, 0.18), (11.5, 2.85, 2.05, 0.18), (13.3, 2.45, 1.88, 0.18), (14.6, 2.25, 1.65, 0.15), (15.6, 2.17, 1.45, 0.08)])
        skirt = torso([(2.7, 3.0, 2.0, 0.10), (6.0, 2.88, 1.92, 0.12), (10.0, 2.78, 1.92, 0.15), (12.5, 2.42, 1.78, 0.18), (14.2, 2.08, 1.58, 0.15), (15.5, 1.92, 1.36, 0.10)])

        def bodice(u, z, lift=0.0):
            t = smoothstep(15.0, 16.0, z)
            return below(u, z, lift).lerp(over(u, z, lift + 0.12), t)

        def body(m):
            trunk(m, skin, c["skin"])
            drape(m, bodice, 20.4, lambda u: 11.9 - 1.3 * cos(math.radians(u)), c["bodice"], rows=13, thick=0.14)
            drape(m, lambda u, z, d=0.0: over(u, z, d + 0.27), 20.95, lambda u: 19.45 - 0.75 * cos(math.radians(u)), c["shawl"], weight=lambda p: trunk_weight(p.z), rows=5)

        def legs(m):
            hips(m, skin, c["skirt"])
            drape(m, skirt, 15.4, 2.9, c["skirt"], sides=32, rows=14)
            for s in "lr":
                leg(m, s, c["skin"], 0.74, 0.42)
                shoe(m, s, c["bodice"], 2.6, 0.60, 1.0, 0.25)

        def helmet(m):
            head(m, c["skin"], 0.82, 0.96)
            # Dark hair gathered at the nape; the rest is under the hat.
            m.ball((0, 0.95, 22.75), (0.85, 0.75, 0.85), c["hat"], sides=12, rings=8)
            hat(m, (0, 0.05, 23.75), [(0.15, 0), (0.05, 2.2), (0.0, 3.0), (0.22, 3.28), (0.55, 3.12), (0.72, 2.62), (0.95, 2.55), (1.45, 2.25), (1.85, 1.5), (2.02, 0)], c["hat"], tilt=3)

        def sleeve(s):
            def make(m):
                arm(m, s, c["shawl"], 0.80)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def entry(build, key, inferred):
    return build, {"kind": "agent", "space": "ground", "status": "blockout", "rig": "humanoid", "covers": key, "inferred": inferred}


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "upper-class-male-1": entry(coat_man("upper-class-male-1"), ["AGENTTYPE_UPPER_CLASS_MALE_1"], ["face above the mouth, under the hat"]),
    "upper-class-female-2": entry(long_skirt("upper-class-female-2"), ["AGENTTYPE_UPPER_CLASS_FEMALE_2"], ["face and hair under the hat", "legs under the skirt"]),
}
