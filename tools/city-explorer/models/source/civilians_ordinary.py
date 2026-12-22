"""Ordinary civilians. Only the eight-way unit sprites show them."""

from civilian_parts import *


def white_suit(name):
    """nm1: white blouse and trousers with a high collar, dark belt, and white
    boots with dark cuffs and tan toes."""
    def build():
        c = kinds(name, "tan", {
            "cloth": ("suit", fabric, 0xF2F2F2, 0xA8A6B0, {"fold": 0.07}),
            "belt": ("dark", leather, 0x262022, 0x6D6969),
            "cuff": ("dark", leather, 0x454040, 0x8A8482, {"rough": 0.5}),
            "boots": ("trim", leather, 0xD9D8D6, 0xFFFFFF, {"rough": 0.45}),
            "toe": ("trim", leather, 0xA67448, 0xDBB68E),
        }, eyes=0x3A2A1C, brow="brown")
        skin_ = figure(MAN)
        # The blouse sags over the belt.
        blouse = pleats(torso([(14.8, 2.02, 1.55, 0.08), (15.15, 2.25, 1.76, 0.05), (15.7, 2.34, 1.82, 0.03), (16.6, 2.28, 1.74, 0.02), (17.4, 2.38, 1.78, 0.02), (18.9, 2.70, 1.96, 0.05), (19.9, 2.50, 1.70, 0.10),
                       (20.5, 1.90, 1.38, 0.15), (21.0, 1.32, 1.20, 0.15), (21.5, 1.12, 1.12, 0.12), (22.2, 1.10, 1.16, 0.06)]), 0.07, 9, 18.5, 15.3, 0.4)

        def body(m):
            trunk(m, skin_, c["cloth"], 21.1)
            drape(m, blouse, 21.2, 14.95, c["cloth"], weight=lambda p: trunk_weight(p.z), sides=36, rows=12)
            # The collar stands to the jaw and is open at the left.
            drape(m, blouse, lambda u: 22.45 - 0.22 * cos(math.radians(u)), 20.9, c["cloth"], weight=lambda p: trunk_weight(min(21.5, p.z)), arc=(34, 372), sides=26, rows=5, thick=0.12)
            strap(m, blouse, [(6, 20.9), (5, 19.0), (4, 17.0), (4, 15.4)], 0.42, c["cloth"], 0.07, 0.08)
            band(m, torso(MAN), 14.45, 15.05, c["belt"], 0.17, thick=0.20)
            m.on("l").rigid("hips")
            y = skin_(0, 14.75, 0.17).y
            m.box((-0.34, y - 0.09, 14.42), (0.34, y + 0.06, 15.08), c["boots"], 0.05)
            m.box((-0.20, y - 0.12, 14.56), (0.20, y - 0.04, 14.94), c["belt"], 0.03)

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
            h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.20 - 0.10 * cos(math.radians(u)) + 0.045 * strands(u, t, 11), hairline(u, t, 0.80, 0.50, 0.20)))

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
    with pale inside legs, pale gloves and blue and teal shoes."""
    def build():
        def inseam(n, c):
            x = n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.pos}).outputs[0])
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.1, 3), 0.5), 1.1)
            k = n.math("MULTIPLY", n.ramp(n.math("ADD", x, wob), 1.55, 1.30), n.ramp(z, 12.6, 11.4))
            return n.mix(k, c, n.mix(n.ramp(n.noise(1.4, 3), 0.42, 0.6), rgb(0x8AA2DC), rgb(0xD5E2EC)))
        c = kinds(name, "dark", {
            "jacket": ("suit", fabric, 0x2238D6, 0x0A1260, {"fold": 0.07, "sheen": 0.2}),
            "shirt": ("suit", fabric, 0xEFF1F4, 0x8A96B4, {}),
            "jeans": ("suit", fabric, 0x3048DC, 0x0C1879, {"pattern": inseam, "fold": 0.06}),
            "cap": ("suit", fabric, 0x3851EF, 0x0E1C8C, {"fold": 0.03}),
            "peak": ("trim", fabric, 0x8EA6E0, 0x34448C, {"fold": 0.02}),
            "waist": ("dark", fabric, 0x34344D, 0x14142A, {"scale": 3.0}),
            "glove": ("grip", leather, 0xC9C6C0, 0xF4F2EC, {"rough": 0.6}),
            "shoes": ("paint", leather, 0x2C44DC, 0x6C86FF, {"rough": 0.35}),
            "toe": ("paint", leather, 0x30A294, 0x7CDCCB, {"rough": 0.35}),
            "sole": ("grip", leather, 0xB6B2AE, 0xE6E4E0, {"rough": 0.7}),
        }, lips=0x7A3A30, eyes=0x24160E, brow="black")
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
                drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.25, 17.6, c["jacket"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t * 0.53) - 1, gap(t * 0.53) + lerp(26, 2, t ** 1.6)), sides=5, rows=7, thick=0.12)
            m.on("l")
            drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.55, 20.65, c["jacket"], weight=lambda p: trunk_weight(p.z), arc=(40, 320), sides=20, rows=3, thick=0.12)
            band(m, jacket, 13.95, 14.65, c["waist"], 0.03, thick=0.18)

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


def balloon_dress(name):
    """nw3: strapless yellow balloon dress, wide disc hat and pointed boots."""
    def build():
        def sun(n, c):
            # Orange at the front of the brim, gold towards the back.
            y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
            return n.mix(n.ramp(n.math("ADD", y, n.math("MULTIPLY", n.noise(0.7, 3), 1.6)), -0.4, 2.2), c, rgb(0xDC9E1C))
        c = kinds(name, "pale", {
            "dress": ("suit", fabric, 0xEBD718, 0xB4640E, {"fold": 0.05, "sheen": 0.6}),
            "brim": ("suit", fabric, 0xEB4D18, 0x8E2410, {"pattern": sun, "sheen": 0.4, "fold": 0.03}),
            "crown": ("suit", fabric, 0xEBD718, 0xB06A10, {"sheen": 0.5, "fold": 0.03}),
            "shoes": ("paint", leather, 0xE8CE18, 0xFFF39A, {"rough": 0.25}),
            "shaft": ("paint", leather, 0xE2561A, 0xF2B62A, {"rough": 0.28}),
        }, lips=0xD8401C, eyes=0x3A5A78, brow="blonde")
        skin_, over = figure(WOMAN, 0.65), figure(WOMAN, 0.65, cloth=True)
        balloon = torso([(9.6, 2.35, 1.98, 0.40), (10.0, 3.12, 2.64, 0.45), (11.4, 3.64, 3.16, 0.42), (12.8, 3.52, 3.10, 0.35), (14.3, 2.78, 2.42, 0.25), (15.8, 1.85, 1.50, 0.10), (16.8, 1.66, 1.30, 0.03)])

        def dress(u, z, lift=0.0):
            # Gathers at the waist and the hem, full in between.
            a = math.radians(u)
            tuck = 0.085 * sin(11 * a + 1.5 * sin(2 * a)) * (smoothstep(12.0, 10.0, z) + 0.6 * bell(z - 14.9, 1.1)) + 0.11 * sin(4 * a + 1.5 * z) * bell(z - 13.0, 2.6)
            return balloon(u, z, lift + tuck).lerp(over(u, z, lift + 0.12), smoothstep(16.0, 17.2, z))

        def neckline(u):
            # Low at the back, a shallow dip between the cups at the front.
            front = cos(math.radians(u))
            return lerp(17.7, 19.75, smoothstep(-0.55, 0.25, front)) - 0.45 * max(0, front) ** 12

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, dress, neckline, 9.8, c["dress"], weight=lambda p: hang(p, 0.75, 3.2), sides=54, rows=13, thick=0.14)
            m.on("l")
            strap(m, dress, [(u, neckline(u) - 0.10) for u in range(0, 361, 20)], 0.22, c["dress"], 0.07, 0.1, n=40, ends=False)

        def legs(m):
            hips(m, c["skin"], 0.78)
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["shaft"], 2.75, 0.60, 0.95, 0.05, heel=1)
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 0.64 + 0.12 * (1 - v)), lambda u: 0.52 - 0.06 * cos(math.radians(u)), 1.10, c["shaft"], weight=f"shin_{s}", sides=18, rows=6, thick=0.10)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.09 + 0.03 * strands(u, t, 7), hairline(u, t, 0.80, 0.46, 0.30)), 12, 24)
            hat(m, (0, 0.05, 24.60), [(0.02, 0), (0.0, 1.5), (-0.02, 2.6), (0.0, 3.88), (0.05, 4.04), (0.15, 4.06), (0.21, 3.90), (0.24, 2.6), (0.30, 1.66, c["crown"]), (0.95, 1.52, c["crown"]), (1.22, 1.10, c["crown"]), (1.28, 0, c["crown"])], c["brim"], tilt=11, sides=44)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def pillbox(name):
    """nm3: flat-topped teal cap, white tunic long at the back with a teal V,
    teal shoulders, green trousers and white strapped boots."""
    def build():
        def vee(n, c):
            x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
            inside = n.math("SUBTRACT", n.math("MULTIPLY", n.math("SUBTRACT", z, 15.3), 0.27), n.math("ABSOLUTE", x))
            return n.mix(n.math("MULTIPLY", n.ramp(inside, 0.0, 0.10), n.ramp(y, 0.2, -0.1)), c, rgb(0x1C8E7C))

        def stripe(n, c):
            y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
            return n.mix(n.ramp(n.math("ADD", y, n.math("MULTIPLY", n.noise(0.9, 3), 0.8)), 0.95, 1.35), c, rgb(0x12A23C))
        c = kinds(name, "dark", {
            "tunic": ("suit", fabric, 0xE6E4E2, 0x8A8884, {"pattern": vee, "fold": 0.07}),
            "sleeve": ("suit", fabric, 0xDEDCD8, 0x86847E, {"fold": 0.06}),
            "teal": ("suit", fabric, 0x30A294, 0x0E5048, {"sheen": 0.3}),
            "crown": ("suit", fabric, 0x127A5E, 0x0A3A2C, {"fold": 0.02}),
            "trousers": ("suit", fabric, 0x125236, 0x07180F, {"pattern": stripe, "fold": 0.06}),
            "boots": ("trim", leather, 0xD6D4D0, 0xFFFFFF, {"rough": 0.42}),
            "strap": ("dark", leather, 0x282022, 0x6A6462),
        }, lips=0x7A2E24, eyes=0x20140E, brow="black", value=0.5)
        skin_ = figure(MAN)
        tunic = pleats(torso([(10.6, 2.86, 2.16, 0.22), (12.2, 2.80, 2.06, 0.18), (13.8, 2.52, 1.90, 0.14), (15.2, 2.34, 1.80, 0.08), (16.6, 2.30, 1.76, 0.03), (17.4, 2.42, 1.80, 0.02), (18.9, 2.72, 1.98, 0.05), (19.9, 2.52, 1.74, 0.10),
                              (20.5, 1.90, 1.38, 0.15), (21.0, 1.30, 1.20, 0.15), (21.4, 1.12, 1.12, 0.14)]), 0.08, 8, 17.0, 12.0, 0.3)

        def body(m):
            trunk(m, skin_, c["skin"], bare=False)
            drape(m, tunic, 21.05, lambda u: 12.7 + 1.7 * cos(math.radians(u)), c["tunic"], sides=40, rows=13)
            for q in (1, -1):
                strap(m, tunic, [(q * 40, 20.9), (q * 27, 19.0), (q * 13, 17.0), (q * 2, 15.2)], 0.30, c["teal"], 0.04, 0.08, n=14)
            band(m, tunic, 20.75, 21.3, c["teal"], 0.05, thick=0.12)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.90), end=0.80, shape=lambda s: crumple(0.035, 0.6 if s == "l" else 2.0))
            for s in "lr":
                shoe(m, s, c["boots"], c["strap"], 2.75, 0.76, 1.05, 0.5)
                m.on(s)
                shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(0, 1.02), (0.4, 1.00), (0.75, 0.84), (1.1, 0.78)], v)[0])
                drape(m, shaft, lambda u: 0.34 + 0.08 * cos(math.radians(u)), 1.10, c["boots"], weight=f"shin_{s}", sides=18, rows=6)
                for v in (0.50, 0.66, 0.82):
                    drape(m, lambda u, w, d=0.0: shaft(u, w, d + 0.07), v, v + 0.075, c["strap"], weight=f"shin_{s}", arc=(-115, 115), sides=12, rows=2, thick=0.12)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.05, hairline(u, t, 0.80, 0.50, 0.24)), 12, 24)
            hat(m, (0, 0.17, 24.12), [(0.05, 0), (0.05, 1.1), (-0.05, 1.42), (0.0, 1.50), (0.55, 1.53), (0.62, 1.47, c["crown"]), (1.22, 1.58, c["crown"]), (1.36, 1.50, c["crown"]), (1.32, 1.2, c["crown"]), (1.26, 0, c["crown"])], c["teal"], tilt=2, squash=(0.88, 1.08))

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.92, 0.96, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["teal"], 1.05, 0.31, rows=8, shape=crumple(0.02))
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def visor_dress(name):
    """nw1: cropped pale hair under a dark visor band, white halter top with a
    pink back, short grey skirt, bare legs and black shoes."""
    def build():
        def back(n, c):
            y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in (1, 2))
            wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.9, 3), 0.5), 1.6)
            c = n.mix(n.ramp(n.math("ADD", z, wob), 16.6, 15.6), c, n.mix(n.ramp(n.noise(1.3, 3), 0.44, 0.56), rgb(0x9A9894), rgb(0xC9CCC8)))
            k = n.math("MULTIPLY", n.ramp(y, 0.25, 0.55), n.math("MULTIPLY", n.ramp(n.math("ADD", z, wob), 15.4, 15.9), n.ramp(z, 19.9, 19.5)))
            pink = n.mix(n.ramp(n.noise(1.0, 3), 0.55, 0.62), rgb(0xC94E7C), rgb(0x6D6969))
            return n.mix(k, c, pink)

        def weave(n, c):
            y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in (1, 2))
            c = marble((0x75726E, 1.1, 0.55), (0xCFCFCB, 1.5, 0.60))(n, c)
            # White over the seat, darker towards the hem.
            c = n.mix(n.math("MULTIPLY", n.ramp(y, 0.5, 1.0), n.ramp(z, 11.6, 12.4)), c, rgb(0xDAD9D6))
            dots = n.math("MULTIPLY", n.ramp(n.cells(0.9), 0.20, 0.14), n.ramp(y, 0.3, -0.2))
            return n.mix(n.math("MULTIPLY", dots, n.ramp(z, 11.5, 10.8)), c, rgb(0x3851EF))
        c = kinds(name, "pale", {
            "top": ("suit", fabric, 0xE2E2E0, 0x8E8A88, {"pattern": back, "fold": 0.05, "sheen": 0.25}),
            "skirt": ("suit", fabric, 0xA8A6A0, 0x4A4644, {"pattern": weave, "fold": 0.05}),
            "visor": ("dark", leather, 0x35302F, 0x8A8684, {"rough": 0.16}),
            "pink": ("trim", fabric, 0xC94E7C, 0x6A1638, {"sheen": 0.4}),
            "shoes": ("dark", leather, 0x100E10, 0x4A4648, {"rough": 0.22}),
        }, lips=0xC06A72, eyes=0x5A6A78, brow="platinum")
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        seat = torso([(8.0, 2.52, 1.76, 0.16), (10.5, 2.66, 1.90, 0.22), (12.4, 2.68, 1.98, 0.26), (13.6, 2.36, 1.80, 0.22), (15.0, 1.92, 1.46, 0.12), (16.2, 1.58, 1.24, 0.06)])

        def neckline(u):
            # A halter: high at the throat, under the arms, low at the back.
            f = cos(math.radians(u))
            return lerp(19.1, 20.75, smoothstep(0.25, 0.85, f)) if f > 0 else lerp(19.1, 19.4, -f)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            top = lambda u, z, d=0.0: over(u, z, d + 0.13)
            drape(m, top, neckline, 14.3, c["top"], weight=lambda p: trunk_weight(p.z), sides=40, rows=11, thick=0.12)
            band(m, skin_, 20.62, 21.05, c["pink"], 0.12, thick=0.12)

        def legs(m):
            hips(m, c["skin"], 0.78)
            drape(m, pleats(seat, 0.045, 6, 13.0, 9.0), 15.3, 8.3, c["skirt"], weight=lambda p: hang(p, 1.0, 1.7), sides=40, rows=12, thick=0.14)
            m.on("l")
            drape(m, lambda u, z, d=0.0: seat(u, z, d + 0.09), 15.35, 14.75, c["pink"], weight=lambda p: trunk_weight(p.z), sides=28, rows=2, thick=0.16)
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["shoes"], 2.6, 0.62, 0.72, 0.15, heel=1, ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.24 + 0.035 * strands(u, t, 11), hairline(u, t, 0.80, 0.48, 0.22)), 15, 28)
            visor = lambda u, t, d=0.0: h.at(u, t, d + 0.20)
            drape(m, visor, lambda u: 0.565 + 0.02 * cos(math.radians(u)), lambda u: 0.485 - 0.045 * cos(math.radians(u)), c["visor"], weight="head", sides=36, rows=4, thick=0.12)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.52), 0.66, 0.86, c["pink"], weight=f"forearm_{s}", sides=16, rows=3, thick=0.10)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def beehive(name):
    """nw2: tall black hair, grey dress with a white bib and green figures on
    the back, black shoulder puffs and grey shoes."""
    def build():
        def figures(n, c):
            x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
            sq = lambda a: n.math("MULTIPLY", a, a)
            behind = n.ramp(y, 0.4, 0.7)
            # A ring on the seat and a hook between the shoulders.
            for cz, r in ((12.7, 1.25), (18.9, 1.05)):
                far = n.math("SQRT", n.math("ADD", sq(x), n.math("MULTIPLY", sq(n.math("SUBTRACT", z, cz)), 1.5)))
                ring = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", far, r)), 0.34, 0.24)
                gap = n.ramp(n.noise(0.55, 2), 0.36, 0.42)
                c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", ring, gap), behind), c, rgb(0x86AE4E))
            # The bib: white, with a dark drop in the middle.
            wide = n.math("MULTIPLY", n.math("SUBTRACT", z, 15.9), 0.62)
            bib = n.math("MULTIPLY", n.ramp(n.math("SUBTRACT", wide, n.math("ABSOLUTE", x)), 0.0, 0.12), n.ramp(y, 0.1, -0.2))
            return n.mix(bib, c, rgb(0xDCDCD8))
        flecks = marble((0x86AE4E, 1.0, 0.60), (0x9A9894, 1.4, 0.58))
        c = kinds(name, "gold", {
            "dress": ("suit", fabric, 0x6E6B68, 0x322C2C, {"pattern": figures, "fold": 0.06, "sheen": 0.2}),
            "sleeve": ("suit", fabric, 0x807D7A, 0x3A3434, {"pattern": flecks, "sheen": 0.2}),
            "puff": ("dark", fabric, 0x131113, 0x050405, {"sheen": 0.35, "scale": 1.5}),
            "drop": ("dark", leather, 0x2A2224, 0x6A6264, {"rough": 0.2}),
            "slit": ("suit", fabric, 0xC9BDB8, 0xC94E7C, {"pattern": marble((0xC94E7C, 0.8, 0.56))}),
            "shoes": ("grip", leather, 0x77746F, 0xC9C6C0, {"rough": 0.35}),
            "sole": ("dark", leather, 0x141214, 0x4A4648),
        }, lips=0xA8402C, eyes=0x2A1C12, brow="black")
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        seat = torso([(6.4, 2.66, 1.52, 0.32), (9.0, 2.74, 1.80, 0.24), (12.2, 2.66, 1.96, 0.24), (13.6, 2.38, 1.80, 0.22), (15.0, 1.98, 1.50, 0.12), (16.4, 1.66, 1.28, 0.05)])
        dress = lambda u, z, d=0.0: pleats(seat, 0.05, 7, 13.5, 8.0)(u, z, d).lerp(over(u, z, d + 0.14), smoothstep(15.4, 16.8, z))

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, dress, 20.95, 14.4, c["dress"], weight=lambda p: trunk_weight(p.z), sides=38, rows=11, thick=0.13)
            strap(m, dress, [(0, 18.9), (0, 17.9), (0, 16.7)], lambda t: 0.16 + 0.75 * sin(pi * t) ** 0.8, c["drop"], 0.10, 0.10, n=12)

        def legs(m):
            hips(m, c["skin"], 0.78)
            wide = lambda u, z, d=0.0: dress(u, z, d + 0.02)
            drape(m, wide, 15.4, 6.7, c["dress"], weight=lambda p: hang(p, 1.0, 1.7), sides=36, rows=11, thick=0.14)
            band(m, dress, 14.55, 15.15, c["drop"], 0.12, thick=0.18)
            for q in (62, -62):
                strap(m, dress, [(q, 12.0), (q, 9.6), (q, 6.9)], lambda t: 0.10 + 0.70 * t, c["slit"], 0.10, 0.08, weight=lambda p: hang(p, 1.0, 1.7), n=10)
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["sole"], 2.6, 0.62, 0.85, 0.15, heel=1, toe=c["sole"], ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)

            def lift(u, t):
                back = 0.5 - 0.5 * cos(math.radians(u))
                full = 0.34 + 0.30 * back + 0.85 * smoothstep(0.62, 1.0, t)
                return lerp(-0.14, full + 0.05 * strands(u, t, 8), hairline(u, t, 0.72, 0.36, 0.13, 0.07))
            h.hair(m, c["hair"], lift, 15, 28)
            fall = torso([(20.5, 1.35, 0.80, 0.92), (21.4, 1.55, 1.05, 0.72), (22.6, 1.62, 1.45, 0.45), (23.8, 1.45, 1.55, 0.38)])
            drape(m, pleats(fall, 0.05, 13, 23.5, 21.0), 23.7, 20.6, c["hair"], weight="head", arc=(84, 276), sides=26, rows=7, thick=0.5)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.74, 0.94, shape=crumple(0.05, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["puff"], 0.92, 0.30, rows=8, grow=lambda v: 0.10 * sin(pi * min(1, v / 0.30)), shape=lambda t, a: 1 + 0.03 * sin(9 * a), slim=True)
                arm(m, s, c["skin"], 0.64, 0.97, rows=18, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "civilian-male": entry(white_suit("civilian-male"), ["AGENTTYPE_CIVILIAN_MALE"], ["the features of the face", "placket and buckle"]),
    "civilian-male-1": entry(denim("civilian-male-1"), ["AGENTTYPE_CIVILIAN_MALE_1"], ["eyes under the peak"]),
    "civilian-female-2": entry(balloon_dress("civilian-female-2"), ["AGENTTYPE_CIVILIAN_FEMALE_2"], ["face and hair under the hat", "legs under the dress"]),
    "civilian-male-2": entry(pillbox("civilian-male-2"), ["AGENTTYPE_CIVILIAN_MALE_2"], ["the features of the face", "straps on the boots"]),
    "civilian-female": entry(visor_dress("civilian-female"), ["AGENTTYPE_CIVILIAN_FEMALE"], ["eyes behind the visor", "pink collar and waistband"]),
    "civilian-female-1": entry(beehive("civilian-female-1"), ["AGENTTYPE_CIVILIAN_FEMALE_1"], ["the features of the face", "belt"]),
}
