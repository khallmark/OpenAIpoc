"""Ordinary civilians. Only the eight-way unit sprites show them. The one in
the balloon dress is in balloon_dress.py."""

from civilian_parts import *


def white_suit(name):
    """nm1: white suit that wraps across the chest, with a high collar, a dark
    belt that dips to a point, dark panels and white boots with dark cuffs."""
    def build():
        def tailoring(n, c):
            d = Draw(n, c)
            d.shoulders()
            d.seam([(-1.15, 20.3), (-1.35, 18.6), (-0.95, 16.8), (-1.1, 15.2)])
            d.seam([(1.95, 18.9), (1.75, 17.2), (1.35, 15.4)])
            # Yoke and wrap at the back.
            d.seam([(0, 20.8), (0, 15.3)], "back")
            d.seam([(-2.5, 18.9), (-0.6, 17.2), (1.6, 15.5)], "back")
            # Trousers: dark thigh panels, knee pads and a seam down the front.
            leg = d.both(n.ramp(d.out, 1.95, 2.10), n.ramp(d.out, 3.4, 3.3))
            thigh = d.oval(0.25, 10.2, 0.62, 1.75, d.y)
            d.fill(d.both(leg, n.ramp(thigh, 1.03, 0.97)), 0x3B3638, -0.4)
            d.ribs(d.both(leg, n.ramp(thigh, 0.9, 0.8)), d.z, 2.6)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", thigh, 1.0)), leg, wide=0.06)
            knee = d.oval(1.62, 7.75, 0.50, 0.80, d.out)
            front = n.ramp(d.y, -0.35, -0.6)
            d.fill(d.both(front, n.ramp(knee, 1.03, 0.97)), 0x3B3638, 0.8)
            d.ribs(d.both(front, n.ramp(knee, 0.9, 0.8)), d.z, 3.0)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", knee, 1.0)), front, wide=0.07)
            d.seam([(1.05, 13.6), (1.55, 11.0), (1.6, 8.9)], mirror=True, where=(3.0, 2.8))
            return d.done()
        c = kinds(name, "tan", {
            "cloth": ("suit", fabric, 0xF2F2F2, 0x8E8C98, {"fold": 0.07, "pattern": tailoring, "sheen": 0.3}),
            "lapel": ("suit", fabric, 0xF6F6F6, 0x9A98A4, {"fold": 0.04, "sheen": 0.35}),
            "pin": ("trim", leather, 0x9A948C, 0xF4F0E8, {"rough": 0.2}),
            "belt": ("dark", leather, 0x262022, 0x6D6969),
            "cuff": ("dark", leather, 0x454040, 0x8A8482, {"rough": 0.5}),
            "boots": ("trim", leather, 0xD9D8D6, 0xFFFFFF, {"rough": 0.45}),
            "toe": ("trim", leather, 0xA67448, 0xDBB68E),
        }, eyes=0x3A2A1C, brow="brown", crinkle=0.7)
        skin_ = figure(MAN)
        # The blouse sags over the belt.
        blouse = pleats(torso([(14.8, 2.02, 1.55, 0.08), (15.15, 2.25, 1.76, 0.05), (15.7, 2.34, 1.82, 0.03), (16.6, 2.28, 1.74, 0.02), (17.4, 2.38, 1.78, 0.02), (18.9, 2.70, 1.96, 0.05), (19.9, 2.50, 1.70, 0.10),
                       (20.5, 1.90, 1.38, 0.15), (21.0, 1.32, 1.20, 0.15), (21.5, 1.12, 1.12, 0.12), (22.2, 1.10, 1.16, 0.06)]), 0.07, 9, 18.5, 15.3, 0.4)

        def body(m):
            trunk(m, skin_, c["cloth"], 21.1)
            drape(m, blouse, 21.2, 14.95, c["cloth"], weight=lambda p: trunk_weight(p.z), sides=36, rows=12)
            # The collar stands to the jaw and is open at the left.
            drape(m, lambda u, z, d=0.0: blouse(u, z, d + 0.06), lambda u: 22.45 - 0.22 * cos(math.radians(u)), 20.9, c["cloth"], weight=lambda p: trunk_weight(min(21.5, p.z)), arc=(34, 372), sides=26, rows=5, thick=0.12)
            # The wide lapel runs from the left shoulder to the right hip.
            fall = lambda t: lerp(47, -13, t ** 0.9)
            slanted(m, blouse, fall, lambda t: lerp(18.5, 14.5, t), 20.5, 14.75, c["cuff"], 0.06, sides=5, rows=9)
            slanted(m, blouse, fall, lambda t: lerp(16.5, 12.5, t), 20.42, 14.75, c["lapel"], 0.13, sides=5, rows=9)
            slanted(m, blouse, lambda t: lerp(-20, 6, t), lambda t: lerp(7, 5, t), 20.9, 17.0, c["lapel"], 0.05, sides=3, rows=6)
            m.on("l").rigid("chest")
            m.ball(blouse(38, 19.35, 0.22), (0.11, 0.07, 0.15), c["pin"], sides=8, rings=5)
            waist = torso(MAN)
            dip = lambda u: bell((u + 180) % 360 - 180, 34)
            drape(m, lambda u, z, d=0.0: waist(u, z, d + 0.19), lambda u: 15.12 - 0.42 * dip(u), lambda u: 14.35 - 1.05 * dip(u), c["belt"], weight=lambda p: trunk_weight(p.z), sides=30, rows=3, thick=0.20)
            buckle(m, waist, 0, 14.05, 0.30, 0.36, c["boots"], c["belt"], 0.24)

        def legs(m):
            trousers(m, c["cloth"], round_leg(0.96), end=0.72, shape=lambda s: crumple(0.030, 1.0 if s == "l" else 2.2))
            for s in "lr":
                shoe(m, s, c["boots"], c["belt"], 2.6, 0.76, 1.05, 0.5, toe=c["toe"], heel=1)
                m.on(s)
                shin = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(0, 1.14), (0.4, 1.12), (0.75, 0.86), (1.1, 0.80)], v)[0])
                drape(m, shin, 0.40, 1.08, c["boots"], weight=f"shin_{s}", sides=18, rows=6)
                drape(m, lambda u, v, d=0.0: shin(u, v, d + 0.12), lambda u: 0.10 - 0.05 * cos(math.radians(u)), 0.56, c["cuff"], weight=f"shin_{s}", sides=18, rows=5)

        def helmet(m):
            h = Head(m, c, MAN)
            # Brushed up and back from the brow.
            quiff = lambda u, t: 0.16 * bell((u + 180) % 360 - 180, 55) * bell(t - 0.90, 0.12)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.20 - 0.10 * cos(math.radians(u)) + quiff(u, t) + 0.06 * strands(u, t, 11), hairline(u, t, 0.80, 0.50, 0.20)))

        def sleeve(s):
            def make(m):
                arm(m, s, c["cloth"], 1.0, 0.95, shape=crumple(0.045, 0.4 if s == "l" else 1.9))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.64), 0.80, 0.98, c["cloth"], weight=f"forearm_{s}", sides=16, rows=3, thick=0.12)
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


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
            sling = lambda u: 14.15 + 0.62 * sin(math.radians(u))
            drape(m, lambda u, z, d=0.0: jacket(u, max(13.9, z), d + 0.17), lambda u: sling(u) + 0.24, lambda u: sling(u) - 0.24, c["glove"], weight=lambda p: trunk_weight(p.z), sides=30, rows=2, thick=0.14)
            buckle(m, jacket, 24, sling(24), 0.42, 0.36, c["gold"], c["waist"], 0.24)
            m.rigid("hips")
            m.shell(lambda u, v, d=0.0: jacket(u, max(13.9, v), d + 0.10), (118, 158, 7), 12.75, 14.25, c["lapel"], 0.42, 6)
            m.shell(lambda u, v, d=0.0: jacket(u, max(13.9, v), d + 0.40), (116, 160, 7), 13.6, 14.35, c["lapel"], 0.16, 4)
            m.ball(jacket(138, 13.9, 0.62) - Vector((0, 0, 0.15)), 0.09, c["gold"], sides=7, rings=4)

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


def pillbox(name):
    """nm3: soft teal cap, white vest crossed over a teal shirt, round badges on
    the teal shoulders, a black belt with a pouch, a white flap behind, green
    trousers, knee plates and white strapped boots."""
    def build():
        def shirt(n, c):
            d = Draw(n, c)
            d.seam([(0, 21.3), (0, 15.4)], wide=0.05)
            d.ribs(d.both(d.facing("front"), n.ramp(d.out, 1.9, 1.7)), n.math("SUBTRACT", d.z, n.math("MULTIPLY", d.out, 0.9)), 1.6, 0.45, 0.30)
            return d.done()

        def vest(n, c):
            d = Draw(n, c)
            d.seam([(-1.9, 18.6), (0.2, 17.0), (1.7, 15.2)], "back")
            d.seam([(-2.3, 19.9), (0, 20.3), (2.3, 19.9)], "back")
            d.seam([(1.95, 19.6), (2.0, 17.8), (1.6, 15.4)], mirror=True, where=(2.7, 2.5))
            return d.done()

        def flap(n, c):
            d = Draw(n, c)
            d.seam([(-1.75, 12.4), (1.75, 12.4)], "back")
            d.seam([(0.75, 14.0), (0.75, 12.9), (1.75, 12.9), (1.75, 14.0), (0.75, 14.0)], "back")
            return d.done()

        def stripe(n, c):
            y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
            d = Draw(n, n.mix(n.ramp(n.math("ADD", y, n.math("MULTIPLY", n.noise(0.9, 3), 0.8)), 0.95, 1.35), c, rgb(0x12A23C)))
            d.seam([(0.45, 14.6), (0.40, 11.0), (0.35, 7.5), (0.6, 4.6)], "side", where=(1.95, 2.10))
            d.seam([(0.9, 14.6), (1.2, 13.4), (2.2, 13.0)], mirror=True)
            d.seam([(1.6, 12.8), (1.6, 9.0)], mirror=True)
            return d.done()
        c = kinds(name, "dark", {
            "tunic": ("suit", fabric, 0xE6E4E2, 0x7C7A76, {"pattern": vest, "fold": 0.07, "sheen": 0.2}),
            "flap": ("suit", fabric, 0xE2E0DC, 0x7C7A76, {"pattern": flap, "fold": 0.05}),
            "shirt": ("suit", fabric, 0x2C9A88, 0x0A3F38, {"pattern": shirt, "sheen": 0.45, "fold": 0.04}),
            "sleeve": ("suit", fabric, 0xDEDCD8, 0x7A7872, {"fold": 0.06, "sheen": 0.2}),
            "teal": ("suit", fabric, 0x30A294, 0x0B443C, {"sheen": 0.45}),
            "badge": ("paint", leather, 0x4E9FC4, 0xD8F2FF, {"rough": 0.12}),
            "ring": ("trim", leather, 0x0F6A58, 0x74D8C4, {"rough": 0.25}),
            "plate": ("grip", leather, 0x6C6A6C, 0xDAD8D8, {"rough": 0.25}),
            "crown": ("suit", fabric, 0x1A8A70, 0x0A3A2C, {"fold": 0.03, "sheen": 0.4}),
            "trousers": ("suit", fabric, 0x125236, 0x07180F, {"pattern": stripe, "fold": 0.06, "sheen": 0.3}),
            "boots": ("trim", leather, 0xD6D4D0, 0xFFFFFF, {"rough": 0.42}),
            "strap": ("dark", leather, 0x282022, 0x6A6462),
        }, lips=0x7A2E24, eyes=0x20140E, brow="black", value=0.55, crinkle=0.8)
        skin_ = figure(MAN)
        tunic = pleats(torso([(10.6, 2.86, 2.16, 0.22), (12.2, 2.80, 2.06, 0.18), (13.8, 2.42, 1.84, 0.14), (14.7, 2.16, 1.70, 0.10), (15.4, 2.30, 1.78, 0.08), (16.6, 2.30, 1.76, 0.03), (17.4, 2.42, 1.80, 0.02), (18.9, 2.72, 1.98, 0.05), (19.9, 2.52, 1.74, 0.10),
                              (20.5, 1.90, 1.38, 0.15), (21.0, 1.30, 1.20, 0.15), (21.4, 1.12, 1.12, 0.14)]), 0.08, 8, 17.0, 12.0, 0.3)

        def body(m):
            trunk(m, skin_, c["shirt"], 21.1)
            band(m, tunic, 20.7, 21.45, c["teal"], 0.05, thick=0.12)
            # The vest is open to the waist in front, where its left side
            # crosses over its right.
            gap = lambda t: 47 * (1 - smoothstep(0.0, 0.92, t)) ** 0.8
            drape(m, tunic, 20.95, 14.6, c["tunic"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t) + 1, 359 - gap(t)), sides=34, rows=11)
            slanted(m, tunic, lambda t: lerp(50, -26, t ** 0.85), lambda t: lerp(8, 13, t), 20.8, 14.6, c["tunic"], 0.07, sides=4, rows=10, thick=0.12)
            slanted(m, tunic, lambda t: lerp(-50, 6, t ** 0.85), lambda t: lerp(8, 9, t), 20.8, 15.6, c["tunic"], 0.03, sides=3, rows=8, thick=0.10)
            # Belt, pouch and the flap behind.
            band(m, tunic, 14.35, 14.95, c["strap"], 0.10, thick=0.20)
            buckle(m, tunic, 0, 14.65, 0.44, 0.33, c["plate"], c["strap"], 0.14)
            m.on("l").rigid("hips")
            m.shell(lambda u, v, d=0.0: tunic(u, v, d + 0.06), (-62, -34, 6), 13.55, 14.75, c["flap"], 0.36, 5)
            drape(m, tunic, 14.6, lambda u: 11.7 + 0.5 * cos(math.radians(2 * u)), c["flap"], arc=(106, 254), sides=16, rows=6, thick=0.13)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.90), end=0.80, shape=lambda s: crumple(0.035, 0.6 if s == "l" else 2.0))
            for s in "lr":
                shoe(m, s, c["boots"], c["strap"], 2.75, 0.76, 1.05, 0.5)
                m.on(s)
                shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(0, 1.02), (0.4, 1.00), (0.75, 0.84), (1.1, 0.78)], v)[0])
                drape(m, shaft, lambda u: 0.34 + 0.08 * cos(math.radians(u)), 1.10, c["boots"], weight=f"shin_{s}", sides=18, rows=6)
                # Plates over the knee.
                m.bone = f"shin_{s}"
                m.shell(lambda u, v, d=0.0: shaft(u, v, d + 0.06), (-62, 62, 8), 0.02, 0.24, c["plate"], 0.20, 6, bulge=0.12)
                m.shell(lambda u, v, d=0.0: shaft(u, v, d + 0.04), (-52, 52, 7), 0.25, 0.36, c["plate"], 0.14, 4)
                for v in (0.50, 0.66, 0.82):
                    drape(m, lambda u, w, d=0.0: shaft(u, w, d + 0.07), v, v + 0.075, c["strap"], weight=f"shin_{s}", arc=(-115, 115), sides=12, rows=2, thick=0.12)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.05, hairline(u, t, 0.80, 0.50, 0.24)), 12, 24)

            def soft(q):
                # Gathers in the crown, which leans back and to one side.
                a, r = math.atan2(q.x, -q.y), math.hypot(q.x, q.y)
                k = smoothstep(0.55, 0.95, q.z) * smoothstep(0.1, 1.2, r)
                q.z += 0.05 * k * sin(9 * a) - 0.10 * smoothstep(0.7, 1.3, q.z) * (q.x * 0.5 - q.y * 0.35)
                return q * (1 + 0.025 * k * sin(9 * a + 1)) if k else q
            hat(m, (0, 0.17, 24.12), [(0.05, 0), (0.05, 1.1), (-0.05, 1.42), (0.0, 1.50), (0.48, 1.53), (0.55, 1.47, c["crown"]), (0.72, 1.66, c["crown"]), (1.02, 1.74, c["crown"]), (1.26, 1.60, c["crown"]), (1.38, 1.15, c["crown"]), (1.42, 0.12, c["crown"]), (1.50, 0.10, c["teal"]), (1.50, 0, c["teal"])], c["teal"], tilt=2, squash=(0.88, 1.06), warp=soft)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.92, 0.96, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["teal"], 1.05, 0.33, rows=8, shape=crumple(0.02))
                m.on(s)
                m.bone = f"upperarm_{s}"
                keep = m.xf
                m.xf = keep @ Matrix.Translation((4.10, 0.08, 18.75)) @ Matrix.Rotation(math.radians(82), 4, "Y")
                m.lathe([(-0.25, 0.74), (0.05, 0.74), (0.12, 0.66), (0.12, 0.54), (0.05, 0.48)], c["ring"], axis="z", sides=14, caps=False, flow=1)
                m.lathe([(0.05, 0.48), (0.13, 0.32), (0.17, 0.0)], c["badge"], axis="z", sides=14, caps=False, flow=1)
                m.xf = keep
                m.on(s)
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def visor_dress(name):
    """nw1: pale hair in a coil under a dark visor band, a white dress over one
    shoulder with set stones, a pink back and a banded hem, black shoes."""
    def build():
        def frames(d, n, mask):
            # Raised pale frames round uneven cells, as if grown.
            v = n.new("Mapping", {"Vector": n.pos, "Location": (0.3, 0.9, 0.2), "Scale": (1.0, 0.7, 0.72)}).outputs[0]
            e = n.cells(0.92, "DISTANCE_TO_EDGE", v, "Distance", 0.8)
            d.dark(n.math("MULTIPLY", n.ramp(e, 0.16, 0.09), mask), 0.55)
            d.fill(n.math("MULTIPLY", n.ramp(e, 0.075, 0.03), mask), 0xD8D2CC, 1.6, 0.9)
            tint = n.cells(0.92, "F1", v, "Color", 0.8)
            d.c = n.mix(n.math("MULTIPLY", n.ramp(e, 0.10, 0.22), n.math("MULTIPLY", mask, 0.28)), d.c, n.mix(0.55, tint, rgb(0xB9A8C4)))

        def back(n, c):
            d = Draw(n, c)
            wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 1.0)
            pink = n.mix(n.ramp(n.noise(1.0, 3), 0.55, 0.62), rgb(0xC94E7C), rgb(0x7A4456))
            low = n.math("SUBTRACT", d.z, n.math("MULTIPLY", d.x, 0.35))
            k = d.both(n.ramp(d.y, 0.25, 0.55), n.ramp(n.math("ADD", low, wob), 15.0, 15.2), n.ramp(n.math("ADD", d.z, n.math("MULTIPLY", d.x, 0.45)), 19.5, 19.3))
            d.fill(k, pink)
            d.seam([(-2.2, 20.4), (0.2, 19.35), (2.2, 18.5)], "back")
            frames(d, n, d.both(d.facing("front"), n.ramp(n.math("ADD", d.z, wob), 17.6, 17.0)))
            d.seam([(-1.8, 20.2), (-0.75, 18.9), (-0.55, 17.4), (-1.0, 16.0)])
            d.seam([(1.9, 19.0), (0.70, 18.6), (0.40, 17.4), (0.9, 16.0)])
            return d.done()

        def weave(n, c):
            d = Draw(n, marble((0x8E8A86, 1.1, 0.58), (0xD6D4D0, 1.5, 0.56))(n, c))
            # White over the seat, with the pink running down the right hip.
            d.fill(n.math("MULTIPLY", n.ramp(d.y, 0.5, 1.0), n.ramp(d.z, 10.6, 11.2)), 0xDAD9D6)
            swirl = [(2.0, 15.6), (-0.4, 14.9), (-1.7, 13.6), (-1.95, 12.0), (-1.2, 10.9)]
            q = d.path(swirl, d.x)
            d.fill(n.math("MULTIPLY", n.ramp(q, 0.50, 0.42), d.facing("back")), 0xC94E7C, 0.5)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", q, 0.47)), d.facing("back"), wide=0.05)
            frames(d, n, n.math("MULTIPLY", d.facing("front"), n.ramp(d.z, 10.7, 11.0)))
            # Bands above the hem, with a blue glint in front.
            for z in (10.55, 9.75, 9.15):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.z, n.math("MULTIPLY", d.x, 0.06)), z)), wide=0.075)
            band_ = n.math("MULTIPLY", n.ramp(d.z, 9.72, 9.82), n.ramp(d.z, 10.52, 10.42))
            d.ribs(band_, n.math("ADD", d.x, d.z), 1.8, 0.5, 0.45)
            dots = d.both(n.ramp(n.cells(0.9), 0.24, 0.18), n.ramp(d.y, 0.3, -0.2), band_)
            d.fill(dots, 0x3851EF, 0.6)
            return d.done()
        c = kinds(name, "pale", {
            "top": ("suit", fabric, 0xE2E2E0, 0x8E8A88, {"pattern": back, "fold": 0.05, "sheen": 0.25}),
            "skirt": ("suit", fabric, 0xB4B1AB, 0x4A4644, {"pattern": weave, "fold": 0.05, "sheen": 0.25}),
            "blue": ("paint", leather, 0x7FB4BC, 0xE4FBFF, {"rough": 0.08}),
            "lilac": ("paint", leather, 0x8E6A9C, 0xE8CCF2, {"rough": 0.10}),
            "green": ("paint", leather, 0x93AE98, 0xE6F6E8, {"rough": 0.10}),
            "setting": ("trim", leather, 0x8A7F7C, 0xE8DED6, {"rough": 0.35}),
            "pearl": ("trim", leather, 0xC9C6C4, 0xFFFFFF, {"rough": 0.1}),
            "visor": ("dark", leather, 0x35302F, 0x8A8684, {"rough": 0.16}),
            "pink": ("trim", fabric, 0xC94E7C, 0x6A1638, {"sheen": 0.4}),
            "shoes": ("dark", leather, 0x100E10, 0x4A4648, {"rough": 0.22}),
        }, lips=0xC06A72, eyes=0x5A6A78, brow="platinum", crinkle=0.45)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        seat = torso([(8.0, 2.52, 1.76, 0.16), (10.5, 2.66, 1.90, 0.22), (12.4, 2.68, 1.98, 0.26), (13.6, 2.36, 1.80, 0.22), (15.0, 1.92, 1.46, 0.12), (16.2, 1.58, 1.24, 0.06)])

        def neckline(u):
            # Up to the right shoulder, under the left arm.
            u = (u + 180) % 360 - 180
            return 19.05 + 0.25 * cos(math.radians(u)) ** 2 + 1.35 * bell(u + 38, 34) + 1.25 * bell(u + 148, 30)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            top = lambda u, z, d=0.0: over(u, z, d + 0.13)
            drape(m, top, neckline, 14.3, c["top"], weight=lambda p: trunk_weight(p.z), sides=36, rows=10, thick=0.12)
            strap(m, skin_, [(-33, 19.5), (-42, 20.35), (-62, 20.74), (-90, 20.84), (-118, 20.70), (-140, 20.2), (-147, 19.4)], lambda t: 0.95 - 0.25 * sin(pi * t), c["top"], 0.09, 0.10, n=14)
            band(m, skin_, 21.55, 21.95, c["pink"], 0.07, thick=0.10)
            m.on("l").rigid("spine")
            jewel(m, top, 4, 16.35, 0.42, 0.62, c["setting"], c["blue"])

        def legs(m):
            hips(m, c["skin"], 0.78)
            drape(m, pleats(seat, 0.045, 6, 13.0, 9.0), 15.3, 8.3, c["skirt"], weight=lambda p: hang(p, 1.0, 1.7), sides=40, rows=12, thick=0.14)
            m.on("l")
            drape(m, lambda u, z, d=0.0: seat(u, z, d + 0.09), 15.35, 14.75, c["pink"], weight=lambda p: trunk_weight(p.z), sides=28, rows=2, thick=0.16)
            m.on("l").rigid("hips")
            for u, z, w, h, stone in ((24, 14.35, 0.30, 0.42, "lilac"), (-14, 14.15, 0.32, 0.46, "green"), (8, 13.25, 0.30, 0.28, "blue"), (-34, 13.35, 0.24, 0.42, "lilac"), (36, 13.1, 0.24, 0.34, "green")):
                jewel(m, seat, u, z, w, h, c["setting"], c[stone])
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["shoes"], 2.6, 0.62, 0.72, 0.15, heel=1, ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.24 + 0.035 * strands(u, t, 11), hairline(u, t, 0.80, 0.48, 0.22)), 15, 26)
            # The coil at the back of the head.
            hub = h.at(180, 0.66, 0.02)
            m.tube([hub + Vector((cos(a) * r, 0.18 + 0.10 * r, sin(a) * r)) for a, r in ((i * 0.78, 0.62 - 0.027 * i) for i in range(15))], lambda t: lerp(0.21, 0.16, t), c["hair"], sides=6)
            earrings(m, h, c["pearl"], 0.30)
            visor = lambda u, t, d=0.0: h.at(u, t, d + 0.20)
            drape(m, visor, lambda u: 0.565 + 0.02 * cos(math.radians(u)), lambda u: 0.485 - 0.045 * cos(math.radians(u)), c["visor"], weight="head", sides=36, rows=4, thick=0.12)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                m.on(s)
                wrap = around(LIMBS["forearm"][1], LIMBS["hand"][1], lambda u, v: 0.56 + 0.02 * sin(v * 60))
                drape(m, wrap, lambda u: 0.62 + 0.03 * cos(math.radians(u)), lambda u: 0.90 + 0.03 * cos(math.radians(u)), c["pink"] if s == "r" else c["top"], weight=f"forearm_{s}", sides=14, rows=5, thick=0.10)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def beehive(name):
    """nw2: tall black hair with a fringe, grey suit with pale lapels, a black
    drop at the chest, a belt with an oval clasp, a green bag behind, a slit
    skirt, black shoulder puffs and grey shoes."""
    def build():
        def jacket(n, c):
            d = Draw(n, c)
            # A green yoke behind.
            yoke = n.math("SUBTRACT", d.z, n.math("ADD", 17.7, n.math("MULTIPLY", n.math("MULTIPLY", d.x, d.x), 0.45)))
            d.fill(n.math("MULTIPLY", n.ramp(yoke, -0.03, 0.03), d.facing("back")), 0x6E8E48, 0.3, 0.85)
            d.seam_at(n.math("ABSOLUTE", yoke), d.facing("back"))
            d.seam([(1.35, 18.2), (1.05, 16.4), (1.35, 14.6)], mirror=True, where=(2.6, 2.4))
            return d.done()

        def tweed(n, c):
            # Snakeskin weave, a seam behind and a pocket line.
            d = Draw(n, c)
            v = n.new("Mapping", {"Vector": n.pos, "Scale": (1.0, 1.0, 0.7)}).outputs[0]
            e = n.cells(3.6, "DISTANCE_TO_EDGE", v)
            d.dark(n.ramp(e, 0.12, 0.03), 0.40)
            d.fill(n.ramp(e, 0.10, 0.35), None, 0.45)
            d.seam([(0, 11.4), (0, 6.7)], "back")
            d.seam([(0.3, 14.0), (1.9, 9.8), (2.4, 7.0)])
            return d.done()

        def satchel(n, c):
            d = Draw(n, c)
            d.seam([(-1.05, 11.75), (1.05, 11.75)], "back")
            d.seam([(-1.25, 12.0), (-1.25, 13.8)], "back")
            d.seam([(1.25, 12.0), (1.25, 13.8)], "back")
            return d.done()
        flecks = marble((0x86AE4E, 1.0, 0.60), (0x9A9894, 1.4, 0.58))
        c = kinds(name, "gold", {
            "dress": ("suit", fabric, 0x625F5E, 0x221E20, {"pattern": jacket, "fold": 0.06, "sheen": 0.3}),
            "skirt": ("suit", fabric, 0x6E6B68, 0x2A2628, {"pattern": tweed, "fold": 0.05, "sheen": 0.2}),
            "lapel": ("suit", fabric, 0xDCDCD8, 0x8A8494, {"fold": 0.04, "sheen": 0.35}),
            "bag": ("suit", fabric, 0x86AE4E, 0x2E4418, {"pattern": satchel, "fold": 0.04, "sheen": 0.2}),
            "clasp": ("trim", leather, 0xA8A4A0, 0xFFFFFF, {"rough": 0.15}),
            "sleeve": ("suit", fabric, 0x807D7A, 0x3A3434, {"pattern": flecks, "sheen": 0.2}),
            "puff": ("dark", fabric, 0x131113, 0x050405, {"sheen": 0.35, "scale": 1.5}),
            "drop": ("dark", leather, 0x2A2224, 0x6A6264, {"rough": 0.2}),
            "shoes": ("grip", leather, 0x77746F, 0xC9C6C0, {"rough": 0.35}),
            "sole": ("dark", leather, 0x141214, 0x4A4648),
        }, lips=0xA8402C, eyes=0x2A1C12, brow="black", crinkle=0.6)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        seat = torso([(6.4, 2.66, 1.52, 0.32), (9.0, 2.74, 1.80, 0.24), (12.2, 2.66, 1.96, 0.24), (13.6, 2.38, 1.80, 0.22), (15.0, 1.98, 1.50, 0.12), (16.4, 1.66, 1.28, 0.05)])
        dress = lambda u, z, d=0.0: pleats(seat, 0.05, 7, 13.5, 8.0)(u, z, d).lerp(over(u, z, d + 0.14), smoothstep(15.4, 16.8, z))

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, dress, 20.95, 14.4, c["dress"], weight=lambda p: trunk_weight(p.z), sides=34, rows=10, thick=0.13)
            # A white blouse between pale lapels that meet at the waist.
            slanted(m, dress, lambda t: 0, lambda t: lerp(30, 3, t ** 0.8), 20.95, 16.3, c["lapel"], 0.03, sides=6, rows=7, thick=0.08)
            for q in (1, -1):
                notch = lambda t: 15 - 7 * smoothstep(0.30, 0.34, t) - 6 * smoothstep(0.34, 0.8, t)
                slanted(m, dress, lambda t, q=q: q * lerp(40, 4, t ** 0.85), notch, 21.0, 15.9, c["lapel"], 0.12, sides=3, rows=11, thick=0.12)
            strap(m, dress, [(0, 18.9), (0, 17.9), (0, 16.7)], lambda t: 0.10 + 0.72 * sin(pi * t) ** 1.2, c["drop"], 0.26, 0.10, n=12)

        def legs(m):
            hips(m, c["skin"], 0.78)
            wide = lambda u, z, d=0.0: dress(u, z, d + 0.02)
            # The slit opens over the right thigh.
            slit = lambda t: 0.6 + 13 * smoothstep(0.38, 1.0, t)
            drape(m, wide, 15.4, 6.7, c["skirt"], weight=lambda p: hang(p, 1.0, 1.7), arc=lambda t: (-38 + slit(t), 322 - slit(t)), sides=32, rows=10, thick=0.14)
            band(m, dress, 14.5, 15.1, c["drop"], 0.12, thick=0.18)
            buckle(m, dress, 0, 14.8, 0.56, 0.38, c["clasp"], c["clasp"], 0.17)
            m.rigid("hips")
            m.shell(lambda u, v, d=0.0: dress(u, v, d + 0.05), (150, 210, 8), 11.5, 14.1, c["bag"], 0.42, 6)
            m.shell(lambda u, v, d=0.0: dress(u, v, d + 0.40), (149, 211, 8), lambda q: 12.9 - 0.35 * sin(pi * q), 14.15, c["bag"], 0.15, 5)
            m.ball(dress(180, 12.75, 0.60), 0.10, c["clasp"], sides=7, rings=4)
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["sole"], 2.6, 0.62, 0.85, 0.15, heel=1, toe=c["sole"], ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)

            def lift(u, t):
                back = 0.5 - 0.5 * cos(math.radians(u))
                full = 0.34 + 0.30 * back + 0.85 * smoothstep(0.62, 1.0, t)
                return lerp(-0.14, full + 0.05 * strands(u, t, 8), hairline(u, t, 0.64 + 0.02 * sin(0.4 * u), 0.36, 0.13, 0.05))
            h.hair(m, c["hair"], lift, 15, 26)
            fall = torso([(20.5, 1.35, 0.80, 0.92), (21.4, 1.55, 1.05, 0.72), (22.6, 1.62, 1.45, 0.45), (23.8, 1.45, 1.55, 0.38)])
            drape(m, pleats(fall, 0.05, 13, 23.5, 21.0), 23.7, 20.6, c["hair"], weight="head", arc=(80, 280), sides=26, rows=5, thick=0.5)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.74, 0.94, shape=crumple(0.05, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["puff"], 0.92, 0.30, rows=8, grow=lambda v: 0.10 * sin(pi * min(1, v / 0.30)), shape=lambda t, a: 1 + 0.03 * sin(9 * a), slim=True)
                arm(m, s, c["skin"], 0.64, 0.97, rows=14, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "civilian-male": entry(white_suit("civilian-male"), ["AGENTTYPE_CIVILIAN_MALE"], ["the features of the face", "placket and buckle"]),
    "civilian-male-1": entry(denim("civilian-male-1"), ["AGENTTYPE_CIVILIAN_MALE_1"], ["eyes under the peak"]),
    "civilian-male-2": entry(pillbox("civilian-male-2"), ["AGENTTYPE_CIVILIAN_MALE_2"], ["the features of the face", "straps on the boots"]),
    "civilian-female": entry(visor_dress("civilian-female"), ["AGENTTYPE_CIVILIAN_FEMALE"], ["eyes behind the visor", "pink collar and waistband"]),
    "civilian-female-1": entry(beehive("civilian-female-1"), ["AGENTTYPE_CIVILIAN_FEMALE_1"], ["the features of the face", "belt"]),
}
