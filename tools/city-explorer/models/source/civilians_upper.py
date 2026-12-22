"""Upper class civilians. Only the eight-way unit sprites show them."""

from civilian_parts import *


def coat_man(name):
    """rm2: ragged crimson coat with short sleeves over a blue tunic, marbled
    shirt and tights, and a flat black hat with a wide brim."""
    def build():
        spots = marble((0x8AAEDB, 1.1, 0.53), (0x0B7A6C, 1.4, 0.59), (0x3851EF, 1.7, 0.66))
        c = kinds(name, "pale", {
            "coat": ("suit", fabric, 0xA83266, 0x5E1220, {"fold": 0.07, "sheen": 0.25}),
            "tunic": ("suit", fabric, 0x10209A, 0x060A3C, {"sheen": 0.45}),
            "chest": ("suit", fabric, 0x3F62EE, 0x0C1879, {"pattern": marble((0x0E8C7E, 1.5, 0.50), (0x9CC0E8, 1.9, 0.58)), "sheen": 0.4}),
            "shirt": ("suit", fabric, 0xD2D4D2, 0x77766E, {"pattern": spots, "sheen": 0.2}),
            "felt": ("dark", fabric, 0x141114, 0x050405, {"rough": 0.85, "fold": 0.02}),
            "boots": ("dark", leather, 0x121012, 0x4A4444),
            "toe": ("trim", leather, 0xD8D5CC, 0xFFFFFF),
        }, lips=0xA8505A, eyes=0x4A6A8C, brow="black", value=0.5)
        skin_ = figure(MAN)
        # The tails flare a little and stay outside the tunic.
        coat = pleats(torso([(8.0, 3.12, 2.45, 0.40), (10.5, 3.05, 2.38, 0.35), (12.4, 2.95, 2.25, 0.30), (14.2, 2.80, 2.05, 0.25), (15.8, 2.72, 1.92, 0.20), (17.4, 2.72, 1.96, 0.15), (18.9, 2.82, 2.08, 0.12),
                      (19.9, 2.62, 1.88, 0.12), (20.6, 2.02, 1.55, 0.18), (21.2, 1.36, 1.32, 0.18), (21.6, 1.22, 1.26, 0.15)]), 0.13, 7, 15.5, 9.0, 0.3)
        tunic = pleats(torso([(9.6, 2.66, 1.92, 0.05), (12.2, 2.62, 1.86, 0.08), (13.8, 2.44, 1.74, 0.12), (15.6, 2.06, 1.56, 0.08), (16.2, 1.98, 1.50, 0.05)]), 0.09, 9, 14.5, 10.0)
        gap = lambda t: lerp(23, 70, t ** 0.75)

        def hem(u):
            # Longer at the wearer's left, with torn points all round.
            tooth = abs((u / 360 * 13 + 0.22 * sin(u / 23)) % 1 - 0.5) * 2
            return 8.7 - 0.75 * sin(math.radians(u)) + 0.62 * tooth ** 1.6 + 0.25 * sin(u / 11.0)

        def body(m):
            trunk(m, skin_, c["chest"])
            drape(m, tunic, 16.0, lambda u: 10.1 + 0.4 * (1 - cos(math.radians(u))), c["tunic"], thick=0.14, sides=30, rows=6)
            band(m, skin_, 15.75, 16.15, c["tunic"], 0.17)
            band(m, skin_, 20.9, 21.72, c["chest"], 0.10, thick=0.12)
            drape(m, coat, 21.5, hem, c["coat"], arc=lambda t: (gap(t), 360 - gap(t)), sides=52, rows=11)
            for s in "lr":
                m.on(s)
                drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.13), 21.55, 17.0, c["coat"], arc=lambda t: (gap(t * 0.36) - 1, gap(t * 0.36) + lerp(24, 3, t ** 1.5)), sides=5, rows=8, thick=0.12, weight=lambda p: trunk_weight(p.z))

        def legs(m):
            trousers(m, c["shirt"], round_leg(0.84), end=0.95, shape=lambda s: crumple(0.030, 1.0))
            for s in "lr":
                shoe(m, s, c["boots"], c["boots"], 2.65, 0.74, 1.05, 0.5, toe=c["toe"], heel=1)
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.88), 0.80, 1.06, c["boots"], weight=f"shin_{s}", sides=16, rows=4)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.10 - 0.04 * cos(math.radians(u)), hairline(u, t, 0.78, 0.48, 0.24)), 12, 24)
            hat(m, (0, 0.0, 24.45), [(0.10, 0), (0.05, 1.4), (-0.06, 2.3), (0.04, 2.66), (0.13, 2.68), (0.18, 2.56), (0.10, 1.95), (0.15, 1.62), (0.40, 1.58), (0.92, 1.50), (1.08, 1.38), (1.12, 1.0), (1.06, 0)], c["felt"], squash=(0.96, 1.0))
            m.lathe([(0.17, 1.60), (0.19, 1.68), (0.44, 1.65), (0.46, 1.55)], c["boots"], axis="z", at=(0, 0, 24.45), sides=32, squash=(0.96, 1.0), caps=False)

        def sleeve(s):
            def make(m):
                arm(m, s, c["shirt"], 0.88, shape=crumple(0.045, 0.5 if s == "l" else 2.0))
                arm(m, s, c["coat"], 1.05, 0.33, rows=8, shape=crumple(0.02))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.66), 0.80, 0.99, c["coat"], weight=f"forearm_{s}", sides=16, rows=4, thick=0.12)
                hand(m, s, c["skin"], 0.92)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def long_skirt(name):
    """rw3: marbled ankle-length skirt, crimson bodice, white shawl whose end
    crosses the front as a sash, and a soft crimson hat."""
    def build():
        def hem_print(n, c):
            c = marble((0xDF75BA, 0.55, 0.52), (0xCFBAA6, 0.9, 0.58), (0xEFEFF2, 1.2, 0.60))(n, c)
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            low = n.math("MULTIPLY", n.ramp(z, 5.6, 5.0), n.ramp(z, 3.3, 3.7))
            c = n.mix(n.math("MULTIPLY", low, n.ramp(n.noise(1.6, 3), 0.40, 0.52)), c, rgb(0x6A4468))
            c = n.mix(n.math("MULTIPLY", low, n.ramp(n.noise(2.4, 2), 0.56, 0.62)), c, rgb(0xC7517D))
            return c
        c = kinds(name, "pale", {
            "skirt": ("suit", fabric, 0xDCDADC, 0x8A6A80, {"pattern": hem_print, "fold": 0.06, "sheen": 0.2}),
            "bodice": ("suit", fabric, 0xBC3F72, 0x6A1638, {"sheen": 0.45}),
            "shawl": ("suit", fabric, 0xE4E2E4, 0xA888A0, {"pattern": marble((0xDF75BA, 1.0, 0.63)), "fold": 0.07, "scale": 1.3}),
            "hat": ("suit", fabric, 0xAC3468, 0x5C1230, {"rough": 0.8, "scale": 1.5}),
            "lace": ("trim", fabric, 0xC9CBC9, 0x6D6969, {"scale": 3.0}),
            "shoes": ("dark", leather, 0xB83A66, 0xE88AB0, {"rough": 0.3}),
        }, lips=0xB02A50, eyes=0x3C5A48, brow="black", value=0.5)
        # Flatter than the bodice over it, so no skin comes through the cloth.
        skin_ = figure(WOMAN, 0.55)
        # The bodice hangs loose where the body narrows.
        over = figure([(z, max(rx, 1.95) if z < 19.5 else rx, max(ry, 1.32) if z < 19.5 else ry, cy) for z, rx, ry, cy in WOMAN], 0.85, cloth=True)
        below = torso([(9.5, 2.95, 2.12, 0.18), (11.5, 2.85, 2.05, 0.18), (13.3, 2.50, 1.90, 0.18), (14.6, 2.22, 1.66, 0.15), (15.6, 2.07, 1.45, 0.08)])
        cone = pleats(torso([(2.7, 3.12, 0.96, 0.52), (6.0, 3.06, 1.58, 0.36), (10.0, 2.98, 1.84, 0.20), (12.5, 2.62, 1.80, 0.18), (14.2, 2.08, 1.58, 0.15), (15.5, 1.90, 1.36, 0.10)]), 0.12, 8, 13.0, 4.0, 0.35)

        def bodice(u, z, lift=0.0):
            return below(u, z, lift).lerp(over(u, z, lift + 0.12), smoothstep(15.0, 16.0, z))

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, pleats(bodice, 0.06, 7, 16.5, 12.0), 20.35, lambda u: 11.9 - 1.3 * cos(math.radians(u)), c["bodice"], rows=10, sides=32, thick=0.14)
            drape(m, pleats(lambda u, z, d=0.0: over(u, z, d + lerp(0.27, 0.05, smoothstep(20.2, 20.9, z))), 0.05, 13, 20.8, 19.0), 20.9, lambda u: 19.5 - 0.6 * cos(math.radians(u)), c["shawl"], weight=lambda p: trunk_weight(p.z), rows=4, sides=32)
            # From the right shoulder over the breast to the left hip.
            strap(m, bodice, [(-62, 20.3), (-40, 19.7), (-12, 18.4), (18, 16.9), (52, 15.5), (84, 14.6)], lambda t: 1.35 - 0.55 * t, c["shawl"], 0.50, 0.16, n=26)

        def legs(m):
            drape(m, cone, 15.4, lambda u: 3.2 + 0.18 * sin(math.radians(u) * 3 + 1), c["skirt"], weight=lambda p: hang(p, 1.0, 1.7), sides=44, rows=13)
            for s in "lr":
                leg(m, s, c["skin"], 0.74, span=(0.80, 0.95), rows=4)
                shoe(m, s, c["shoes"], c["shoes"], 2.5, 0.60, 0.88, 0.15, heel=1)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.10 + 0.03 * strands(u, t), hairline(u, t, 0.80, 0.42, 0.13)), 12, 24)
            m.ball((0, 1.08, 22.95), (0.92, 0.62, 0.80), c["hair"], sides=16, rings=10)
            brim = lambda p: (p.x, p.y, p.z + (0.10 * sin(3 * math.atan2(p.y, p.x) + 0.6) - 0.16) * smoothstep(1.7, 3.2, math.hypot(p.x, p.y)))
            hat(m, (0, 0.10, 24.15), [(0.12, 0), (0.08, 1.4), (0.02, 2.6), (0.0, 3.0), (0.03, 3.26, c["lace"]), (0.16, 3.30, c["lace"]), (0.24, 3.02, c["hat"]), (0.30, 2.3), (0.42, 1.92), (1.00, 1.92), (1.50, 1.66), (1.74, 1.08), (1.78, 0)], c["hat"], tilt=3, warp=brim)
            m.xf = Matrix.Translation((0, 0.10, 24.15)) @ Matrix.Rotation(math.radians(-3), 4, "X")
            m.lathe([(0.33, 1.95), (0.38, 2.04), (0.66, 1.98), (0.70, 1.88)], c["lace"], axis="z", sides=32, caps=False)
            m.xf = Matrix()

        def sleeve(s):
            def make(m):
                arm(m, s, c["shawl"], 0.84, 0.90, grow=lambda v: 0.16 * smoothstep(0.36, 0.2, v), shape=crumple(0.05, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.64, 0.97, rows=18, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def cavalier(name):
    """rm1, also the Corporate Boss: black hat with a drooping brim, white
    jabot, gold shoulders, marbled purple doublet and tall russet boots."""
    def build():
        silk = marble((0xB06C98, 1.0, 0.57), (0x24309A, 1.2, 0.56), (0x86A4E0, 1.6, 0.66))

        def hose(n, c):
            c = silk(n, c)
            y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
            return n.mix(n.math("MULTIPLY", n.ramp(y, -0.75, -1.0), n.ramp(n.noise(1.1, 3), 0.40, 0.50)), c, rgb(0xC9A650))
        c = kinds(name, "tan", {
            "doublet": ("suit", fabric, 0x8A3A80, 0x2A1048, {"pattern": silk, "fold": 0.06, "sheen": 0.5}),
            "hose": ("suit", fabric, 0x8A3A80, 0x1C1450, {"pattern": hose, "sheen": 0.4}),
            "gold": ("trim", fabric, 0xD8B850, 0x8A5A18, {"sheen": 0.7, "scale": 1.6}),
            "lace": ("suit", fabric, 0xE8E7E6, 0x9A96A0, {"fold": 0.06, "sheen": 0.2}),
            "felt": ("dark", fabric, 0x161314, 0x050405, {"rough": 0.85, "fold": 0.02}),
            "sash": ("suit", fabric, 0x94402E, 0x40140E, {"sheen": 0.4}),
            "gloves": ("grip", leather, 0x151214, 0x4E4848, {"rough": 0.42}),
            "boots": ("paint", leather, 0x842A20, 0xC0643C, {"rough": 0.36}),
            "toe": ("trim", leather, 0xC8952C, 0xF0CC70, {"rough": 0.3}),
        }, eyes=0x3A2A1C, brow="brown", value=0.52)
        skin_ = figure(MAN)
        doublet = pleats(torso([(11.3, 2.95, 2.10, 0.16), (12.8, 2.82, 1.96, 0.15), (14.2, 2.32, 1.72, 0.10), (15.2, 2.10, 1.60, 0.07), (16.4, 2.14, 1.62, 0.04), (17.4, 2.36, 1.76, 0.02), (18.9, 2.70, 1.96, 0.05), (19.9, 2.50, 1.72, 0.10),
                                (20.5, 1.88, 1.36, 0.15), (21.0, 1.28, 1.18, 0.15), (21.4, 1.10, 1.10, 0.14)]), 0.08, 9, 14.6, 11.5)
        chest = lambda p: trunk_weight(p.z)
        cape = pleats(torso([(17.3, 2.96, 2.32, 0.06), (18.6, 2.92, 2.28, 0.08), (19.8, 2.66, 2.02, 0.12), (20.6, 1.96, 1.62, 0.16), (21.2, 1.32, 1.30, 0.16)]), 0.05, 14, 20.8, 18.0)

        def body(m):
            trunk(m, skin_, c["lace"], 21.1)
            drape(m, doublet, 20.9, lambda u: 11.9 + 0.5 * cos(math.radians(u) * 2), c["doublet"], sides=32, rows=9)
            band(m, doublet, 14.5, 15.2, c["sash"], 0.10, thick=0.2)
            strap(m, doublet, [(16, 14.8), (20, 13.6), (23, 12.2)], lambda t: 0.55 + 0.35 * t, c["sash"], 0.16, 0.10, n=8)
            # White collar with a gold edge, over the shoulder blades.
            drape(m, cape, 21.0, lambda u: 18.5 + 0.5 * cos(math.radians(u)), c["lace"], weight=chest, arc=(38, 322), sides=28, rows=5)
            strap(m, cape, [(u, 18.62 + 0.5 * cos(math.radians(u))) for u in range(40, 321, 20)], 0.62, c["gold"], 0.05, 0.10, n=22)
            band(m, skin_, 20.9, 21.95, c["lace"], 0.22, thick=0.16)
            for z, half, long in ((18.9, 25, 1.75), (20.0, 34, 1.75), (21.1, 44, 1.75)):
                tier = lambda u, w, d=0.0, z=z: skin_(u, w, d + 0.34 + 0.34 * (z - w) / 1.75 + 0.10 * sin(math.radians(u) * 13) * (z - w) / 1.75)
                drape(m, tier, z, lambda u, z=z, long=long, half=half: z - long * (1 - 0.35 * (u / half) ** 2), c["lace"], weight=chest, arc=(-half, half), sides=14, rows=3, thick=0.12)

        def legs(m):
            trousers(m, c["hose"], round_leg(0.90), end=0.60, rows=13, shape=lambda s: crumple(0.03, 0.6 if s == "l" else 2.0))
            for s in "lr":
                shoe(m, s, c["boots"], c["felt"], 2.75, 0.74, 1.05, 0.35, toe=c["toe"], heel=1)
                m.on(s)
                shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(-0.1, 1.16), (0.1, 1.04), (0.4, 1.00), (0.75, 0.80), (1.1, 0.78)], v)[0])
                drape(m, shaft, lambda u: 0.06 - 0.06 * cos(math.radians(u)), 1.10, c["boots"], weight=f"shin_{s}", sides=18, rows=8)
                drape(m, lambda u, v, d=0.0: shaft(u, v, d + 0.12), lambda u: 0.03 - 0.06 * cos(math.radians(u)), lambda u: 0.20 - 0.05 * cos(math.radians(u)), c["boots"], weight=f"shin_{s}", sides=18, rows=3, thick=0.14)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.12 + 0.04 * strands(u, t), hairline(u, t, 0.78, 0.42, 0.13)), 9, 22)
            droop = lambda p: (p.x, p.y, p.z - (0.50 + 0.10 * sin(2 * math.atan2(p.y, p.x) + 0.4)) * smoothstep(1.5, 2.9, math.hypot(p.x, p.y)))
            hat(m, (0, 0.12, 24.40), [(0.12, 0), (0.06, 1.4), (0.0, 2.2), (0.02, 2.74), (0.10, 2.82), (0.19, 2.70), (0.16, 2.0), (0.24, 1.70), (0.60, 1.72), (1.15, 1.58), (1.55, 1.18), (1.72, 0.60), (1.74, 0)], c["felt"], tilt=3, sides=26, warp=droop)
            m.xf = Matrix.Translation((0, 0.12, 24.40)) @ Matrix.Rotation(math.radians(-3), 4, "X")
            m.lathe([(0.20, 1.72), (0.24, 1.82), (0.50, 1.80), (0.54, 1.70)], c["gloves"], axis="z", sides=32, caps=False)
            m.xf = Matrix()

        def sleeve(s):
            def make(m):
                arm(m, s, c["doublet"], 0.92, 0.96, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["gold"], 1.08, 0.27, rows=7, shape=lambda t, a: 1 + 0.025 * sin(11 * a))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], lambda u, v: 0.98 - 0.42 * smoothstep(0.62, 1.0, v)), 0.62, 1.02, c["gloves"], weight=f"forearm_{s}", sides=18, rows=5, thick=0.12)
                hand(m, s, c["gloves"], 1.0)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def tall_hood(name):
    """rm3: tall white hood, white capelet, crimson vest worked in gold, grey
    trousers with crimson at the back of the calf and white shoes."""
    def build():
        def calf(n, c):
            y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in (1, 2))
            wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.0, 3), 0.5), 0.9)
            red = n.mix(n.ramp(n.noise(1.5, 3), 0.58, 0.64), rgb(0xBC3F72), rgb(0xC8A060))
            behind = n.math("MULTIPLY", n.ramp(n.math("ADD", y, wob), 0.05, 0.30), n.ramp(z, 9.4, 8.4))
            return n.mix(behind, c, red)
        c = kinds(name, "porcelain", {
            "hood": ("suit", fabric, 0xE6E6EA, 0x8EA0C0, {"fold": 0.05, "sheen": 0.3}),
            "cape": ("suit", fabric, 0xDEDEE2, 0x7C88A4, {"fold": 0.07}),
            "chest": ("dark", fabric, 0x171315, 0x060405, {"sheen": 0.3}),
            "vest": ("suit", fabric, 0xBC3F72, 0x5E1220, {"pattern": marble((0xC8A060, 1.3, 0.60)), "sheen": 0.5}),
            "trousers": ("suit", fabric, 0x6A6666, 0x2C2628, {"pattern": calf, "fold": 0.06}),
            "sleeve": ("suit", fabric, 0xD8CCC2, 0x8E7468, {}),
            "cuff": ("suit", fabric, 0xB03A68, 0x5E1220, {"sheen": 0.4}),
            "shoes": ("trim", leather, 0xDCDCE0, 0xFFFFFF, {"rough": 0.35}),
            "sole": ("dark", leather, 0x2A2426, 0x6A6462),
        }, lips=0xB08088, eyes=0x6A7C94, brow="white", value=0.55)
        skin_ = figure(MAN)
        vest = pleats(torso([(11.6, 2.78, 1.98, 0.14), (13.0, 2.68, 1.90, 0.14), (14.4, 2.22, 1.68, 0.10), (15.4, 2.08, 1.58, 0.06), (16.6, 2.16, 1.62, 0.03), (17.6, 2.42, 1.80, 0.02), (18.9, 2.68, 1.95, 0.05), (19.9, 2.48, 1.70, 0.10), (20.8, 1.55, 1.25, 0.15)]), 0.05, 8, 15.0, 12.0)
        cape = pleats(torso([(16.6, 2.88, 2.24, 0.10), (18.6, 2.86, 2.18, 0.10), (19.8, 2.56, 1.92, 0.12), (20.6, 1.86, 1.54, 0.16), (21.2, 1.38, 1.36, 0.16), (21.7, 1.30, 1.36, 0.16)]), 0.07, 9, 20.6, 17.0, 0.3)
        hood = torso([(21.0, 1.42, 1.48, 0.20), (22.0, 1.30, 1.58, 0.24), (23.2, 1.32, 1.74, 0.20), (24.4, 1.34, 1.70, 0.18), (25.6, 1.28, 1.50, 0.18), (26.5, 1.16, 1.28, 0.20), (26.85, 0.92, 1.02, 0.20), (27.0, 0.45, 0.50, 0.20), (27.02, 0.06, 0.06, 0.20)])
        chest = lambda p: trunk_weight(p.z)
        gap = lambda t: 18 + 20 * smoothstep(0.0, 0.5, t) + 20 * t

        def body(m):
            trunk(m, skin_, c["chest"], 21.4)
            band(m, skin_, 20.8, 21.7, c["chest"], 0.10, thick=0.12)
            # The vest opens in a deep V over the black chest.
            drape(m, vest, lambda u: 20.4 - 4.3 * math.exp(-((((u + 180) % 360) - 180) / 30) ** 2), lambda u: 12.1 - 0.4 * cos(math.radians(u) * 2), c["vest"], sides=40, rows=10)
            drape(m, cape, 21.55, lambda u: 17.9 + 0.5 * cos(math.radians(u)), c["cape"], weight=chest, arc=lambda t: (gap(t), 360 - gap(t)), sides=36, rows=8)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.88), end=0.95, shape=lambda s: crumple(0.035, 0.6 if s == "l" else 2.0))
            for s in "lr":
                shoe(m, s, c["shoes"], c["sole"], 3.0, 0.78, 1.15, 0.45, heel=1)

        def helmet(m):
            h = Head(m, c, MAN)
            opening = lambda t: 50 + 6 * sin(pi * t) - 14 * smoothstep(0.7, 1.0, t)
            drape(m, hood, 27.02, 24.2, c["hood"], weight="head", sides=32, rows=10, thick=0.14)
            drape(m, hood, 24.35, 21.1, c["hood"], weight=lambda p: mix("neck", "head", (p.z - 21.4) / 0.9), arc=lambda t: (opening(t), 360 - opening(t)), sides=30, rows=9, thick=0.14)
            band(m, hood, 24.15, 24.65, c["cape"], 0.06, weight="head", sides=32, thick=0.14)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.90, 0.92, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["cape"], 1.06, 0.32, rows=8, shape=crumple(0.025))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], lambda u, v: 0.86 - 0.24 * v), 0.42, 0.98, c["cuff"], weight=f"forearm_{s}", sides=16, rows=5, thick=0.12)
                hand(m, s, c["skin"], 0.92)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def wrap_skirt(name):
    """rw1: close teal cap, black bandeau, bare waist and a teal wrap skirt,
    short at the front and long at the back."""
    def build():
        c = kinds(name, "fair", {
            "wrap": ("suit", fabric, 0x30A294, 0x0E4A4C, {"fold": 0.08, "sheen": 0.45}),
            "cap": ("suit", fabric, 0x30A294, 0x0E4A4C, {"sheen": 0.7, "fold": 0.03}),
            "trim": ("trim", fabric, 0x8EAEE0, 0x30589A, {"sheen": 0.8}),
            "bandeau": ("dark", fabric, 0x141114, 0x050405, {"sheen": 0.45}),
            "shoes": ("dark", leather, 0x141214, 0x4A4648, {"rough": 0.22}),
        }, lips=0xA04038, eyes=0x3A4A3A, brow="black", value=0.5)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        cone = pleats(torso([(3.6, 2.76, 1.42, 0.42), (7.0, 2.80, 1.66, 0.34), (11.0, 2.74, 1.98, 0.25), (12.8, 2.46, 1.84, 0.22), (13.9, 2.20, 1.66, 0.18)]), 0.10, 7, 12.5, 6.0, 0.3)

        def hem(u):
            f = cos(math.radians(u))
            # A notch at the middle of the front shows the knees.
            return lerp(4.5, 6.6, smoothstep(-0.3, 0.8, f)) + 1.2 * math.exp(-((((u + 188) % 360) - 180) / 17) ** 2)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True, tuck=0.0)
            drape(m, lambda u, z, d=0.0: over(u, z, d + 0.13), lambda u: 19.3 + 0.12 * cos(math.radians(u) * 2), lambda u: 17.2 + 0.25 * cos(math.radians(u)), c["bandeau"], weight=lambda p: trunk_weight(p.z), sides=36, rows=6, thick=0.12)

        def legs(m):
            hips(m, c["skin"], 0.80)
            drape(m, cone, lambda u: 13.75 + 0.2 * cos(math.radians(u)), hem, c["wrap"], weight=lambda p: hang(p, 1.0, 1.7), sides=46, rows=14, thick=0.14)
            m.on("l")
            strap(m, cone, [(u, 13.62 + 0.2 * cos(math.radians(u))) for u in range(0, 361, 24)], 0.42, c["wrap"], 0.08, 0.12, n=36, ends=False)
            # The end of the wrap falls from a knot at the hip.
            strap(m, cone, [(52, 13.7), (46, 11.5), (40, 9.0), (36, 7.2)], lambda t: 0.45 + 0.75 * t, c["wrap"], 0.12, 0.10, weight=lambda p: hang(p, 1.0, 1.7), n=12)
            m.ball(cone(52, 13.6, 0.22), (0.30, 0.26, 0.30), c["trim"], sides=10, rings=7)
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["shoes"], 2.6, 0.62, 0.66, 0.15, heel=1, ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            edge = lambda u, t: hairline(u, t, 0.70, 0.40, 0.20, 0.05)
            h.hair(m, c["cap"], lambda u, t: lerp(-0.14, 0.17 + 0.10 * smoothstep(0.7, 1.0, t), edge(u, t)), rows=24, sides=32)
            rim = lambda u, w, d=0.0: h.at(u, w, d + 0.22)
            low = lambda u: lerp(0.70, 0.66, smoothstep(35, 70, abs((u + 180) % 360 - 180)))
            drape(m, rim, lambda u: low(u) + 0.045, low, c["trim"], weight="head", arc=(-70, 70), sides=18, rows=3, thick=0.10)
            m.ball(h.at(0, 0.78, 0.26), (0.20, 0.10, 0.22), c["trim"], sides=12, rings=7)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def bolero(name):
    """rw2: crested yellow hair, yellow and black bolero over a white shirt,
    yellow breeches, cream stockings and heavy black boots."""
    def build():
        def facing(n, c):
            y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in (1, 2))
            bust = n.math("MULTIPLY", n.ramp(z, 18.55, 18.45), n.ramp(y, 0.1, 0.0))
            return n.mix(bust, c, rgb(0x141114))
        c = kinds(name, "fair", {
            "jacket": ("suit", fabric, 0xEBD718, 0x9C6418, {"pattern": facing, "sheen": 0.45}),
            "yellow": ("suit", fabric, 0xEBD718, 0x9C6418, {"sheen": 0.45, "fold": 0.06}),
            "black": ("dark", fabric, 0x161314, 0x050405, {"sheen": 0.4}),
            "shirt": ("suit", fabric, 0xE4E2E0, 0x9A9290, {}),
            "stocking": ("suit", fabric, 0xDCD0B4, 0x86AE4E, {"fold": 0.02}),
            "boots": ("dark", leather, 0x141214, 0x5A5454),
            "stud": ("paint", leather, 0xE04A1C, 0xFFB080, {"rough": 0.2}),
        }, lips=0xB03A48, eyes=0x4A6A3C, brow="yellow")
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        coat = figure([(z, rx + 0.14, ry + 0.14, cy) for z, rx, ry, cy in WOMAN], 0.75, cloth=True)
        gap = lambda t: lerp(16, 30, t)
        chest = lambda p: trunk_weight(p.z)

        def body(m):
            trunk(m, skin_, c["shirt"], 21.1)
            band(m, skin_, 20.7, 21.4, c["shirt"], 0.06, thick=0.10)
            hem = lambda u: 16.7 - 0.5 * cos(math.radians(u) * 2)
            drape(m, coat, 20.9, hem, c["jacket"], weight=chest, arc=lambda t: (gap(t), 360 - gap(t)), sides=38, rows=9, thick=0.12)
            strap(m, coat, [(u, hem(u) + 0.12) for u in range(30, 331, 20)], 0.55, c["black"], 0.07, 0.10, n=34)
            drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.10 + 0.22 * smoothstep(20.6, 21.6, z)), 21.75, 20.15, c["black"], weight=chest, arc=lambda t: (30 - 13 * t, 330 + 13 * t), sides=26, rows=5, thick=0.12)

        def legs(m):
            trousers(m, c["yellow"], round_leg(0.90), end=0.66, shape=lambda s: crumple(0.03, 0.6 if s == "l" else 2.0))
            band(m, torso(PELVIS), 14.75, 15.3, c["yellow"], 0.10, thick=0.24)
            for s in "lr":
                leg(m, s, c["stocking"], 0.80, span=(0.55, 0.95), rows=9)
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.98), 0.24, 0.35, c["yellow"], weight=f"shin_{s}", sides=16, rows=3, thick=0.16)
                shoe(m, s, c["boots"], c["boots"], 2.8, 0.80, 1.25, 0.65, heel=1)
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 0.84 - 0.06 * v), 0.68, 1.08, c["boots"], weight=f"shin_{s}", sides=16, rows=4)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0)

            def lift(u, t):
                # A thin crest runs across the head at a slant.
                x, y, _ = h.flat(u, t)
                across = (x * CREST[0] + (y - 0.03) * CREST[1]) / 0.11
                crest = 1.75 * math.exp(-across ** 2) * smoothstep(0.66, 0.98, t)
                return lerp(-0.12, 0.20 + crest + 0.04 * strands(u, t, 10), hairline(u, t, 0.76, 0.40, 0.14))
            h.hair(m, c["hair"], lift, 20, 36)
            for s in "lr":
                m.on(s).rigid("head")
                m.ball(h.at(96, 0.33, 0.10), (0.09, 0.09, 0.13), c["stud"], sides=8, rings=6)

        def sleeve(s):
            def make(m):
                arm(m, s, c["yellow"], 0.84, 0.74, rows=18, shape=crumple(0.04, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.64, 0.97, rows=18, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


CREST = (0.71, 0.71)


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "upper-class-male-1": entry(coat_man("upper-class-male-1"), ["AGENTTYPE_UPPER_CLASS_MALE_1"], ["face above the mouth, under the hat"]),
    "upper-class-female-2": entry(long_skirt("upper-class-female-2"), ["AGENTTYPE_UPPER_CLASS_FEMALE_2"], ["face and hair under the hat", "legs under the skirt"]),
    "upper-class-male": entry(cavalier("upper-class-male"), ["AGENTTYPE_UPPER_CLASS_MALE", "AGENTTYPE_CORPORATE_BOSS"], ["face under the hat", "folds of the jabot"]),
    "upper-class-male-2": entry(tall_hood("upper-class-male-2"), ["AGENTTYPE_UPPER_CLASS_MALE_2"], ["face in the hood"]),
    "upper-class-female": entry(wrap_skirt("upper-class-female"), ["AGENTTYPE_UPPER_CLASS_FEMALE"], ["the features of the face", "knot of the skirt"]),
    "upper-class-female-1": entry(bolero("upper-class-female-1"), ["AGENTTYPE_UPPER_CLASS_FEMALE_1"], ["the features of the face"]),
}
