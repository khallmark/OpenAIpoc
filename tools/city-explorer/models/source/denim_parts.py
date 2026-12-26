from civilian_parts import *


def denim(name):
    """nm2: blue cap with a pale peak, blue jacket open on a white shirt, jeans
    with pale inside legs, a slanting belt with a gold buckle, a hip pouch, pale
    gloves and blue and teal shoes."""
    def build():
        def inseam(n, c):
            x = n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.pos}).outputs[0])
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.1, 3), 0.5), 1.1)
            k = n.math("MULTIPLY", n.ramp(n.math("ADD", x, wob), 1.55, 1.30), n.ramp(z, 12.6, 11.4))
            d = Draw(n, n.mix(k, c, n.mix(n.ramp(n.noise(1.4, 3), 0.42, 0.6), rgb(0x8AA2DC), rgb(0xD5E2EC))))
            # Outside seam, pocket, quilted knee and the edge of the inside panel.
            d.seam([(0.15, 14.6), (0.05, 11.0), (0.05, 7.5), (0.35, 2.4)], "side", where=(1.95, 2.10))
            d.seam([(0.85, 14.6), (1.15, 13.5), (2.1, 13.1)], mirror=True)
            knee = d.oval(1.62, 7.6, 0.62, 1.0, d.out)
            front = n.ramp(d.y, -0.35, -0.6)
            d.ribs(d.both(front, n.ramp(knee, 1.0, 0.92)), d.z, 2.4, 0.6, 0.35)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", knee, 1.0)), front, wide=0.05)
            for a in (0.95, 2.35):
                d.seam([(a, 13.0), (a, 11.9), (a + 0.05, 11.8)], "back", mirror=True)
            d.seam([(0.95, 13.0), (2.35, 13.0)], "back", mirror=True)
            return d.done()

        def flying(n, c):
            d = Draw(n, c)
            d.shoulders()
            d.seam([(1.55, 20.2), (1.75, 18.4), (1.45, 16.4), (1.6, 14.6)], mirror=True, where=(2.9, 2.7))
            d.seam([(1.0, 18.3), (2.15, 18.45)], mirror=True)
            d.seam([(-2.4, 19.0), (0, 18.5), (2.4, 19.0)], "back")
            d.seam([(1.0, 18.7), (0.85, 16.5), (1.1, 14.6)], "back", mirror=True)
            # Ribbed cuffs and a patch on the elbow.
            d.ribs(d.both(n.ramp(d.out, 3.2, 3.4), n.ramp(d.z, 15.1, 15.0), n.ramp(d.z, 13.9, 14.0)), d.z, 3.2, 0.5, 0.35)
            return d.done()

        def panels(n, c):
            d = Draw(n, c)
            a = n.math("ARCTAN2", d.x, n.math("SUBTRACT", d.y, 0.1))
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", d.x, d.x), n.math("MULTIPLY", d.y, d.y)))
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", a, 3))), n.math("MULTIPLY", far, 0.33)), n.ramp(d.z, 24.1, 24.2), wide=0.045)
            return d.done()
        c = kinds(name, "dark", {
            "jacket": ("suit", fabric, 0x2238D6, 0x070D4A, {"fold": 0.07, "sheen": 0.45, "pattern": flying}),
            "lapel": ("suit", fabric, 0x2C46E6, 0x0A1260, {"fold": 0.04, "sheen": 0.45}),
            "gold": ("trim", leather, 0xB98A2C, 0xFFE59A, {"rough": 0.22}),
            "shirt": ("suit", fabric, 0xEFF1F4, 0x8A96B4, {}),
            "jeans": ("suit", fabric, 0x3048DC, 0x081258, {"pattern": inseam, "fold": 0.06, "sheen": 0.3}),
            "cap": ("suit", fabric, 0x3851EF, 0x0E1C8C, {"fold": 0.03, "pattern": panels, "sheen": 0.3}),
            "peak": ("trim", fabric, 0x8EA6E0, 0x34448C, {"fold": 0.02}),
            "waist": ("dark", fabric, 0x34344D, 0x14142A, {"scale": 3.0}),
            "glove": ("grip", leather, 0xC9C6C0, 0xF4F2EC, {"rough": 0.6}),
            "shoes": ("paint", leather, 0x2C44DC, 0x6C86FF, {"rough": 0.35}),
            "toe": ("paint", leather, 0x30A294, 0x7CDCCB, {"rough": 0.35}),
            "sole": ("grip", leather, 0xB6B2AE, 0xE6E4E0, {"rough": 0.7}),
        }, lips=0x7A3A30, eyes=0x24160E, brow="black", crinkle=0.8)
        skin_ = figure(MAN)
        jacket = pleats(torso([(13.9, 2.20, 1.72, 0.10), (14.4, 2.28, 1.80, 0.08), (15.4, 2.36, 1.84, 0.05), (16.6, 2.34, 1.80, 0.03), (17.4, 2.46, 1.86, 0.02), (18.9, 2.78, 2.02, 0.05), (19.9, 2.58, 1.80, 0.10),
                       (20.6, 1.90, 1.44, 0.16), (21.1, 1.36, 1.28, 0.16), (21.5, 1.24, 1.24, 0.14)]), 0.06, 8, 18.0, 14.8, 0.4)
        gap = lambda t: 27 - 21 * smoothstep(0.12, 0.62, t)

        def body(m):
            trunk(m, skin_, c["shirt"], 21.4)
            band(m, skin_, 20.9, 21.75, c["shirt"], 0.17, thick=0.14)
            drape(m, jacket, 21.1, 14.5, c["jacket"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t), 360 - gap(t)), sides=36, rows=11)
            for s in "lr":
                m.on(s)
                drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.25, 17.6, c["lapel"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t * 0.53) - 1, gap(t * 0.53) + lerp(26, 2, t ** 1.6)), sides=5, rows=7, thick=0.12)
            m.on("l")
            drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.55, 20.65, c["jacket"], weight=lambda p: trunk_weight(p.z), arc=(40, 320), sides=20, rows=3, thick=0.12)
            band(m, jacket, 13.95, 14.65, c["waist"], 0.03, thick=0.18)
            # A second belt hangs from the left hip across to the right thigh.
            # Below the jacket the jeans widen at the sides. Keep the jacket's
            # front and back clearance while following the seat down the hip.
            seat = torso(PELVIS)

            def hip(u, z, lift):
                p = jacket(u, z, lift)
                p.x = lerp(p.x, seat(u, z, lift).x, smoothstep(14.4, 13.9, z))
                return p

            sling = lambda u: 14.15 + 0.62 * sin(math.radians(u))
            drape(m, lambda u, z, d=0.0: hip(u, z, d + 0.17), lambda u: sling(u) + 0.24, lambda u: sling(u) - 0.24, c["glove"], sides=30, rows=2, thick=0.14)
            buckle(m, jacket, 24, sling(24), 0.42, 0.36, c["gold"], c["waist"], 0.24)
            m.rigid("hips")
            m.shell(lambda u, v, d=0.0: hip(u, v, d + 0.10), (118, 158, 7), 12.75, 14.25, c["lapel"], 0.42, 6)
            m.shell(lambda u, v, d=0.0: hip(u, v, d + 0.40), (116, 160, 7), 13.6, 14.35, c["lapel"], 0.16, 4)
            m.ball(hip(138, 13.75, 0.62), 0.09, c["gold"], sides=7, rings=4)

        def legs(m):
            trousers(m, c["jeans"], round_leg(0.98), shape=lambda s: crumple(0.035, 0.3 if s == "l" else 1.6))
            for s in "lr":
                shoe(m, s, c["shoes"], c["sole"], 2.7, 0.78, 1.0, 0.6, toe=c["toe"])
                m.on(s)
                m.bone = f"foot_{s}"
                # Pale heel counter.
                m.shell(lambda u, v, d=0.0: Vector((1.72 + (0.70 + d) * sin(math.radians(u)), 0.42 - (0.80 + d) * cos(math.radians(u)), v)), (100, 260, 9), 0.28, 1.25, c["sole"], 0.12, 5)

        def helmet(m):
            h = Head(m, c, MAN)
            # The cap reaches the nape and hides the hair.
            edge = lambda u, t: hairline(u, t, 0.70, 0.24, 0.13, 0.06)
            h.hair(m, c["cap"], lambda u, t: lerp(-0.16, 0.20 - 0.06 * cos(math.radians(u)), edge(u, t)), rows=26, sides=36)
            cap_peak(m, h, c["peak"], 0.68, 1.35)
            m.ball(h.at(0, 1.0, 0.13), (0.14, 0.14, 0.08), c["peak"], sides=10, rings=5)

        def sleeve(s):
            def make(m):
                arm(m, s, c["jacket"], 1.02, 0.96, shape=crumple(0.05, 0.7 if s == "l" else 2.1))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.68), 0.80, 0.97, c["waist"], weight=f"forearm_{s}", sides=16, rows=3, thick=0.12)
                hand(m, s, c["glove"], 0.98)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build
