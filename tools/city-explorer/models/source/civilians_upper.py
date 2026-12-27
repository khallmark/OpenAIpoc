"""Upper class civilians. Only the eight-way unit sprites show them."""

from civilian_parts import *


def coat_man(name):
    """rm2: ragged crimson coat with embroidered edges and short sleeves over a
    blue tunic that wraps across, a white cravat with a brooch, marbled shirt
    and tights, and a flat black hat with a wide brim."""
    def build():
        GOLD = 0xB08038

        def worked(n, c):
            # Tendrils between two cords: down the back and round the hem.
            d = Draw(n, c)
            wide = n.math("ABSOLUTE", d.x)
            back = d.facing("back")
            d.scrolls(d.both(back, n.ramp(wide, 0.80, 0.74), n.ramp(d.z, 20.2, 20.0)), GOLD, 1.25, seed=0.4)
            for a in (0.0, 0.88):
                q = n.math("ABSOLUTE", n.math("SUBTRACT", wide, a))
                d.fill(n.math("MULTIPLY", n.ramp(q, 0.075, 0.03), back), GOLD, 1.0)
                d.dark(d.both(n.ramp(q, 0.16, 0.08), n.ramp(q, 0.05, 0.08), back), 0.5)
            low = n.math("SUBTRACT", d.z, n.math("ADD", 9.9, n.math("MULTIPLY", d.x, -0.24)))
            d.scrolls(d.both(n.ramp(low, 0.75, 0.70), n.ramp(low, 0.02, 0.08), n.ramp(d.y, -1.2, -0.9)), GOLD, 1.25, seed=2.1)
            q = n.math("ABSOLUTE", n.math("SUBTRACT", low, 0.85))
            d.fill(n.ramp(q, 0.075, 0.03), GOLD, 0.8)
            d.seam([(2.05, 19.2), (2.2, 16.0), (2.2, 10.5)], "back", mirror=True)
            return d.done()

        def facing_(n, c):
            d = Draw(n, c)
            d.scrolls(1.0, GOLD, 1.3, seed=1.2)
            return d.done()

        def wrapped(n, c):
            # Drawn across to a button at the left hip.
            d = Draw(n, c)
            u, v = n.math("SUBTRACT", d.x, 1.0), n.math("SUBTRACT", d.z, 14.6)
            a = n.math("ARCTAN2", v, u)
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", a, 15.0), n.math("MULTIPLY", n.noise(0.6, 2), 5.0)))
            front = d.facing("front")
            d.dark(n.math("MULTIPLY", n.ramp(wave, -0.3, -0.95), front), 0.55)
            d.fill(n.math("MULTIPLY", n.ramp(wave, 0.4, 0.95), front), 0x4C6AF0, 0.8, 0.55)
            d.seam([(-1.0, 16.2), (0.9, 14.6), (1.7, 11.2)], wide=0.07)
            return d.done()

        def tights(n, c):
            d = Draw(n, spots(n, c))
            d.seam([(0.1, 13.5), (0.05, 7.5), (0.35, 2.6)], "side", where=(1.95, 2.10))
            return d.done()
        spots = marble((0x8AAEDB, 1.1, 0.53), (0x0B7A6C, 1.4, 0.59), (0x3851EF, 1.7, 0.66))
        c = kinds(name, "pale", {
            "coat": ("suit", fabric, 0xA83266, 0x4E0E1A, {"fold": 0.07, "sheen": 0.45, "pattern": worked}),
            "lapel": ("suit", fabric, 0x9A2C50, 0x4E0E1A, {"fold": 0.04, "sheen": 0.45, "pattern": facing_}),
            "cord": ("trim", fabric, 0xB08038, 0x5A3410, {"sheen": 0.6, "fold": 0.02, "value": 0.8}),
            "collar": ("dark", fabric, 0x1A1838, 0x06060F, {"sheen": 0.4}),
            "lace": ("suit", fabric, 0xE6E4E2, 0x8E8A94, {"fold": 0.05, "sheen": 0.3}),
            "brooch": ("trim", leather, 0x3A3028, 0xC8A060, {"rough": 0.25}),
            "tunic": ("suit", fabric, 0x14269E, 0x04082E, {"sheen": 0.6, "pattern": wrapped}),
            "chest": ("suit", fabric, 0x3F62EE, 0x0C1879, {"pattern": marble((0x0E8C7E, 1.5, 0.50), (0x9CC0E8, 1.9, 0.58)), "sheen": 0.4}),
            "shirt": ("suit", fabric, 0xD2D4D2, 0x6A6A70, {"pattern": tights, "sheen": 0.4}),
            "felt": ("dark", fabric, 0x141114, 0x050405, {"rough": 0.85, "fold": 0.02}),
            "boots": ("dark", leather, 0x121012, 0x4A4444),
            "toe": ("trim", leather, 0xD8D5CC, 0xFFFFFF),
        }, lips=0xA8505A, eyes=0x4A6A8C, brow="black", value=0.55, crinkle=0.7)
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
            drape(m, tunic, 16.0, lambda u: 10.1 + 0.4 * (1 - cos(math.radians(u))), c["tunic"], thick=0.14, sides=28, rows=5)
            band(m, skin_, 15.75, 16.15, c["tunic"], 0.17)
            band(m, skin_, 20.9, 21.72, c["chest"], 0.10, thick=0.12)
            drape(m, coat, 21.5, hem, c["coat"], arc=lambda t: (gap(t), 360 - gap(t)), sides=44, rows=9)
            for s in "lr":
                m.on(s)
                fold = lambda t: lerp(25, 4, t ** 1.5)
                drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.10), 21.55, 16.8, c["cord"], arc=lambda t: (gap(t * 0.37) - 1, gap(t * 0.37) + fold(t) + 2.6), sides=5, rows=8, thick=0.10, weight=lambda p: trunk_weight(p.z))
                drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.16), 21.5, 17.0, c["lapel"], arc=lambda t: (gap(t * 0.36) - 1, gap(t * 0.36) + fold(t)), sides=5, rows=8, thick=0.12, weight=lambda p: trunk_weight(p.z))
            m.on("l")
            drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.05), lambda u: 22.25 - 0.10 * cos(math.radians(u)), 21.0, c["collar"], arc=(38, 322), sides=18, rows=3, thick=0.14, weight=lambda p: trunk_weight(min(21.5, p.z)))
            for z, half, long in ((20.0, 20, 1.5), (21.2, 26, 1.5)):
                tier = lambda u, w, d=0.0, z=z: skin_(u, w, d + 0.22 + 0.22 * (z - w) / 1.5 + 0.08 * sin(math.radians(u) * 15) * (z - w) / 1.5)
                drape(m, tier, z, lambda u, z=z, long=long, half=half: z - long * (1 - 0.35 * (u / half) ** 2), c["lace"], weight=lambda p: trunk_weight(p.z), arc=(-half, half), sides=8, rows=3, thick=0.10)
            m.on("l").rigid("chest")
            jewel(m, skin_, 0, 19.75, 0.30, 0.34, c["cord"], c["brooch"], 0.42)
            m.rigid("hips")
            m.ball(tunic(26, 14.6, 0.10), 0.12, c["cord"], sides=8, rings=5)

        def legs(m):
            trousers(m, c["shirt"], round_leg(0.84), end=0.95, shape=lambda s: crumple(0.030, 1.0))
            for s in "lr":
                shoe(m, s, c["boots"], c["boots"], 2.65, 0.74, 1.05, 0.5, toe=c["toe"], heel=1)
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.88), 0.80, 1.06, c["boots"], weight=f"shin_{s}", sides=16, rows=4)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.10 - 0.04 * cos(math.radians(u)), hairline(u, t, 0.78, 0.48, 0.24)), 10, 22)
            hat(m, (0, 0.0, 24.45), [(0.10, 0), (0.05, 1.4), (-0.06, 2.3), (0.04, 2.66), (0.13, 2.68), (0.18, 2.56), (0.10, 1.95), (0.15, 1.62), (0.40, 1.58), (0.92, 1.50), (1.08, 1.38), (1.12, 1.0), (1.06, 0)], c["felt"], squash=(0.96, 1.0))
            band_rows = m.lathe([(0.17, 1.60), (0.19, 1.68), (0.44, 1.65), (0.46, 1.55)], c["boots"], axis="z", at=(0, 0, 24.45), sides=32, squash=(0.96, 1.0), caps=False)
            m.grid([band_rows[-1][0], band_rows[0][0]], c["boots"], wrap=True, smooth=False)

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
    """rw3: ankle-length skirt printed with roses, crimson bodice ruched at the
    back, white shawl whose end crosses the front to a rose at the hip, fur on
    the right shoulder, and a soft crimson hat."""
    def build():
        def ruched(n, c):
            d = Draw(n, c)
            back = d.both(d.facing("back"), n.ramp(d.out, 1.5, 0.7))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", d.z, n.math("MULTIPLY", n.math("MULTIPLY", d.x, d.x), 0.35)), 8.0), n.math("MULTIPLY", n.noise(0.8, 2), 3.0)))
            d.dark(n.math("MULTIPLY", n.ramp(wave, -0.3, -0.95), back), 0.5)
            d.fill(n.math("MULTIPLY", n.ramp(wave, 0.4, 0.95), back), 0xE878A4, 0.8, 0.4)
            # In front the folds spread from the rose at the left hip.
            a = n.math("ARCTAN2", n.math("SUBTRACT", d.z, 14.9), n.math("SUBTRACT", d.x, 1.9))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", a, 14.0), n.math("MULTIPLY", n.noise(0.6, 2), 4.0)))
            low = n.math("MULTIPLY", d.facing("front"), n.ramp(d.z, 17.6, 16.6))
            d.dark(n.math("MULTIPLY", n.ramp(wave, -0.3, -0.95), low), 0.5)
            d.fill(n.math("MULTIPLY", n.ramp(wave, 0.4, 0.95), low), 0xE878A4, 0.8, 0.4)
            d.seam([(0, 19.5), (0, 12.6)], "back")
            return d.done()

        def hem_print(n, c):
            c = marble((0xDF75BA, 0.55, 0.56), (0xEFEFF2, 1.2, 0.60))(n, c)
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            low = n.math("MULTIPLY", n.ramp(z, 5.6, 5.0), n.ramp(z, 3.3, 3.7))
            c = n.mix(n.math("MULTIPLY", low, n.ramp(n.noise(1.6, 3), 0.40, 0.52)), c, rgb(0x6A4468))
            c = n.mix(n.math("MULTIPLY", low, n.ramp(n.noise(2.4, 2), 0.56, 0.62)), c, rgb(0xC7517D))
            d = Draw(n, c)
            slope = n.math("ADD", d.z, n.math("MULTIPLY", d.x, -0.7))
            d.flowers(n.ramp(n.math("ADD", slope, n.math("MULTIPLY", n.noise(0.7, 2), 2.0)), 10.6, 9.4), (0xD65C96, 0xE0A080, 0x7E8A5A), 0.80)
            return d.done()
        c = kinds(name, "pale", {
            "skirt": ("suit", fabric, 0xDCDADC, 0x7E5A74, {"pattern": hem_print, "fold": 0.06, "sheen": 0.45}),
            "bodice": ("suit", fabric, 0xBC3F72, 0x540F2C, {"sheen": 0.65, "pattern": ruched}),
            "rose": ("suit", fabric, 0xC64A7E, 0x540F2C, {"sheen": 0.6, "fold": 0.03}),
            "fur": ("suit", fabric, 0xF0DCE4, 0xB07A94, {"fold": 0.02, "sheen": 0.2, "value": 0.7}),
            "pearl": ("trim", leather, 0xC9C6C4, 0xFFFFFF, {"rough": 0.1}),
            "shawl": ("suit", fabric, 0xE4E2E4, 0xA888A0, {"pattern": marble((0xDF75BA, 1.0, 0.63)), "fold": 0.07, "scale": 1.3}),
            "hat": ("suit", fabric, 0xAC3468, 0x5C1230, {"rough": 0.8, "scale": 1.5}),
            "lace": ("trim", fabric, 0xC9CBC9, 0x6D6969, {"scale": 3.0}),
            "shoes": ("dark", leather, 0xB83A66, 0xE88AB0, {"rough": 0.3}),
        }, lips=0xB02A50, eyes=0x3C5A48, brow="black", value=0.55, crinkle=0.7)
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
            slanted(m, bodice, lambda t: lerp(-52, 58, t), lambda t: lerp(24, 13, t), lambda u: 20.35, 14.95, c["shawl"], 0.24, sides=7, rows=16)
            m.on("l").rigid("hips")
            rose(m, bodice(58, 14.95, 0.30), bodice(58, 14.95, 1.3) - bodice(58, 14.95, 0.3), 0.52, c["rose"])

            def fur(k):
                # Three rows over the right shoulder.
                row, q = int(k * 3) / 3, k * 3 % 1
                u = lerp(-38, -142, q)
                p = over(u, 20.55 - 0.9 * row, 0.24)
                return p, over(u, 20.0, 1.0) - over(u, 20.4, 0) + Vector((-0.35, 0, -0.25)), {"chest": 0.75, "clavicle_r": 0.25}
            tufts(m, fur, c["fur"], 66, 0.80, 0.13, 7)

        def legs(m):
            # Tuck the front pleats against the shins. When both knees fold under
            # her, the centre hem must travel with the calves rather than the hips.
            def skirt(u, z, lift=0.0):
                p = cone(u, z, lift)
                p.y += 0.62 * max(0, -p.y) * smoothstep(10, 6.5, z) * smoothstep(2.5, 0.4, abs(p.x))
                return p

            def follow(p):
                weights = hang(p, 1.0, 1.7)
                if "hips" in weights:
                    weights["hips"] *= smoothstep(3, 7, p.z)
                return weights

            drape(m, skirt, 15.4, lambda u: 3.2 + 0.18 * sin(math.radians(u) * 3 + 1), c["skirt"], weight=follow, sides=44, rows=13)
            for s in "lr":
                leg(m, s, c["skin"], 0.74, span=(0.80, 0.95), rows=4)
                shoe(m, s, c["shoes"], c["shoes"], 2.5, 0.60, 0.88, 0.15, heel=1)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.10 + 0.03 * strands(u, t), hairline(u, t, 0.80, 0.42, 0.13)), 12, 24)
            earrings(m, h, c["pearl"], 0.32)
            m.ball((0, 1.08, 22.95), (0.92, 0.62, 0.80), c["hair"], sides=14, rings=8)
            brim = lambda p: (p.x, p.y, p.z + (0.10 * sin(3 * math.atan2(p.y, p.x) + 0.6) - 0.16) * smoothstep(1.7, 3.2, math.hypot(p.x, p.y)))
            hat(m, (0, 0.10, 24.15), [(0.12, 0), (0.08, 1.4), (0.02, 2.6), (0.0, 3.0), (0.03, 3.26, c["lace"]), (0.16, 3.30, c["lace"]), (0.24, 3.02, c["hat"]), (0.30, 2.3), (0.42, 1.92), (1.00, 1.92), (1.50, 1.66), (1.74, 1.08), (1.78, 0)], c["hat"], tilt=3, warp=brim)
            m.xf = Matrix.Translation((0, 0.10, 24.15)) @ Matrix.Rotation(math.radians(-3), 4, "X")
            band_rows = m.lathe([(0.33, 1.95), (0.38, 2.04), (0.66, 1.98), (0.70, 1.88)], c["lace"], axis="z", sides=32, caps=False)
            m.grid([band_rows[-1][0], band_rows[0][0]], c["lace"], wrap=True, smooth=False)
            m.xf = Matrix()

        def sleeve(s):
            def make(m):
                arm(m, s, c["shawl"], 0.84, 0.90, grow=lambda v: 0.16 * smoothstep(0.36, 0.2, v), shape=crumple(0.05, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.64, 0.97, rows=18, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "upper-class-male-1": entry(coat_man("upper-class-male-1"), ["AGENTTYPE_UPPER_CLASS_MALE_1"], ["face above the mouth, under the hat"]),
    "upper-class-female-2": entry(long_skirt("upper-class-female-2"), ["AGENTTYPE_UPPER_CLASS_FEMALE_2"], ["face and hair under the hat", "legs under the skirt"]),
}
