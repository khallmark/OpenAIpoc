"""X-COM's Biochemist, Mechanic and Quantum Physicist.

The game draws all three with the same sprites, so one model serves them. The
sprites decide the colours and the cut of the coat. The older painted model
adds the person: hair in a bun, glasses, the card and pens in the pocket, a
gathered front over the blue belt, creased slacks and laced sneakers. The hip
pockets and buttons are from the game's picture of a scientist."""

from civilian_parts import *

BODICE = [(14.6, 1.80, 1.44, 0.10), (15.0, 1.92, 1.56, 0.08), (15.6, 2.14, 1.74, 0.05), (16.4, 2.12, 1.70, 0.02), (17.4, 2.10, 1.62, 0.0), (18.9, 2.42, 1.70, 0.05), (19.9, 2.42, 1.56, 0.10), (20.5, 1.78, 1.22, 0.15), (21.0, 1.06, 0.98, 0.16), (21.5, 0.80, 0.86, 0.14)]
SKIRT = [(5.6, 2.98, 2.22, 0.40), (8.0, 2.95, 2.20, 0.38), (10.5, 2.90, 2.14, 0.34), (12.6, 2.74, 2.00, 0.28), (13.6, 2.54, 1.88, 0.22), (14.6, 2.14, 1.66, 0.14), (15.3, 1.96, 1.58, 0.08), (16.0, 1.98, 1.60, 0.05)]
SEAT = [(11.75, 1.80, 1.02, 0.12), (12.2, 2.20, 1.10, 0.12), (12.9, 2.38, 1.36, 0.14), (13.6, 2.26, 1.52, 0.16), (14.4, 1.94, 1.42, 0.12), (15.2, 1.66, 1.30, 0.08)]
WAIST, HEM = 15.45, 6.25


def neck(z):
    """Half of the open angle of the collar at height z."""
    return 0.4 + 33 * smoothstep(18.75, 21.3, z)


BUN = (1.62, 24.05)  # back and up, where the strands meet


def swept(name, color, dark, light):
    """Hair combed back: every strand runs to the middle of the bun."""
    def custom(n, c, r):
        x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
        up = n.math("SUBTRACT", z, BUN[1])
        turn = n.math("ARCTAN2", x, up)
        far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", up, up)))
        # The seam of the angle lies below the bun, in the shade of the neck.
        at = lambda k, along: n.new("CombineXYZ", {0: n.math("MULTIPLY", turn, k), 1: n.math("MULTIPLY", y, along), 2: n.math("MULTIPLY", far, along)}).outputs[0]
        lock = n.noise(1.0, 3, at(3.2, 0.30), 0.55, 0.35)
        strand = n.noise(1.0, 4, at(11.0, 0.35), 0.65, 0.25)
        h = n.math("ADD", n.math("MULTIPLY", lock, 0.55), n.math("MULTIPLY", strand, 0.45))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.50, 0.38), 0.85), c, rgb(dark))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.52, 0.64), 0.80), c, rgb(light))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", strand, 0.5), 0.3)), (h, 0.14)
    return material(name, color, 0.42, 0.0, custom=custom, grime=(0x140C08, 0.75), bevel=0.02, grime_size=0.5)


def cotton(name, color, shade, light, rough=0.70, pattern=None, folds=1.0, gathers=(0, 0)):
    """Pressed cloth in soft light: long folds that hang down, creases at the
    elbow and knee, and gathers that fan out between two heights."""
    def custom(n, c, r):
        x, y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in range(3))
        base = c
        hang_ = n.noise(1.0, 3, n.scaled((1.25, 1.25, 0.16)), 0.45, 0.35)
        sag = n.noise(1.0, 3, n.scaled((0.65, 0.65, 1.15)), 0.5, 0.7)
        h = n.math("ADD", n.math("MULTIPLY", hang_, 0.72), n.math("MULTIPLY", sag, 0.28))
        if gathers[1]:
            fine = n.noise(1.0, 2, n.scaled((4.2, 4.2, 0.35)), 0.5, 0.25)
            k = n.math("MULTIPLY", n.ramp(z, gathers[0], gathers[0] + 0.2), n.ramp(z, gathers[1], gathers[0] + 0.5))
            h = n.math("ADD", h, n.math("MULTIPLY", n.math("MULTIPLY", n.math("SUBTRACT", fine, 0.5), 0.9), k))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.53, 0.33), 0.60 * folds), c, n.mix(0.72, base, rgb(shade)))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.44, 0.32), 0.32 * folds), c, rgb(shade))
        c = n.mix(n.math("MULTIPLY", n.ramp(h, 0.54, 0.66), 0.55), c, rgb(light))
        if pattern:
            c = pattern(n, c)
        weave = n.noise(1.0, 2, n.scaled((24, 24, 30)))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", weave, 0.5), 0.12))
        return c, r, (n.math("ADD", h, n.math("MULTIPLY", weave, 0.04)), 0.20 * folds)
    return material(name, color, rough, 0.0, custom=custom, grime=(shade, 0.9), bevel=0.03, grime_size=1.0)


def seams(*lines):
    """Stitched seams: (axis across, position, axis along, from, to, side), a
    dark line with a lit edge, painted where side * y is positive."""
    def paint(n, c):
        xyz = n.new("SeparateXYZ", {0: n.pos}).outputs
        for across, at, along, lo, hi, side in lines:
            d = n.math("SUBTRACT", xyz[across], at)
            on = n.math("MULTIPLY", n.ramp(xyz[along], lo, lo + 0.1), n.ramp(xyz[along], hi, hi - 0.1))
            on = n.math("MULTIPLY", on, n.ramp(n.math("MULTIPLY", xyz[1], side), 0.15, 0.5))
            dark = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", d), 0.075, 0.02), on)
            lit = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", d, 0.11)), 0.07, 0.02), on)
            c = n.mix(n.math("MULTIPLY", lit, 0.45), c, (1, 1, 1))
            c = n.mix(n.math("MULTIPLY", dark, 0.62), c, n.mix(0.80, c, (0.05, 0.045, 0.07)))
        return c
    return paint


def pressed(n, c):
    """Slacks: a pressed crease down each leg, a fly and slanted pockets."""
    xyz = n.new("SeparateXYZ", {0: n.pos}).outputs
    x = n.math("ABSOLUTE", xyz[0])
    line = n.math("ADD", 1.74, n.math("MULTIPLY", xyz[2], -0.022))
    d = n.math("SUBTRACT", x, line)
    lit = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", d), 0.11, 0.02), n.ramp(xyz[2], 14.6, 13.6))
    fall = n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(d, 0.03, 0.12), n.ramp(d, 0.62, 0.16)), n.ramp(xyz[2], 14.6, 13.0))
    c = n.mix(n.math("MULTIPLY", fall, 0.42), c, rgb(0x5E4030))
    c = n.mix(n.math("MULTIPLY", lit, 0.60), c, rgb(0xD0A98C))
    front = n.ramp(xyz[1], -0.3, -0.6)
    fly = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", xyz[0], 0.10)), 0.07, 0.02), n.ramp(xyz[2], 12.7, 12.9))
    slant = n.math("SUBTRACT", x, n.math("ADD", 1.42, n.math("MULTIPLY", n.math("SUBTRACT", 14.5, xyz[2]), 0.42)))
    pocket = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", slant), 0.07, 0.02), n.ramp(xyz[2], 12.7, 12.9))
    return n.mix(n.math("MULTIPLY", n.math("MULTIPLY", n.math("MAXIMUM", fly, pocket), front), 0.75), c, rgb(0x3E281C))


def build(name):
    def make():
        # Back seam and two shaping seams, a yoke, and the front of the shoulders.
        cut = seams((0, 0.0, 2, 6.4, 20.6, 1), (0, 1.12, 2, 12.0, 19.2, 1), (0, -1.12, 2, 12.0, 19.2, 1), (2, 19.35, 0, -2.4, 2.4, 1), (0, 1.30, 2, 15.6, 17.0, -1), (0, -1.30, 2, 15.6, 18.6, -1))
        c = kinds(name, "fair", {
            "coat": ("suit", cotton, 0xE6E4EE, 0x77758F, 0xFCFBFF, {"pattern": cut, "gathers": (14.9, 17.6)}),
            "sleeve": ("sleeve.suit", cotton, 0xE4E2EC, 0x77758F, 0xFCFBFF, {"folds": 1.15}),
            "lining": ("lining.suit", cotton, 0xB4B2C2, 0x5E5C74, 0xCDCBD8),
            "slacks": ("slacks.suit", cotton, 0xA67961, 0x523829, 0xC09378, {"pattern": pressed, "folds": 0.8}),
            "belt": ("belt.suit", cotton, 0x3560BC, 0x142A66, 0x6A96EC, {"rough": 0.5}),
            "button": ("trim", leather, 0xC9C7CE, 0xFFFFFF, {"rough": 0.3}),
            "card": ("card.trim", leather, 0xF0EEE8, 0xFFFFFF, {"rough": 0.25}),
            "photo": ("photo.paint", leather, 0xD98A2C, 0xF2C060, {"rough": 0.3}),
            "ink": ("ink.paint", leather, 0x2B3F86, 0x5A74C8, {"rough": 0.3}),
            "pen": ("pen.paint", leather, 0x8E3A24, 0xC87050, {"rough": 0.25}),
            "frame": ("dark", leather, 0x1C1412, 0x7A5A40, {"rough": 0.18}),
            "shoes": ("shoes.trim", leather, 0xE2E1E6, 0xFFFFFF, {"rough": 0.50}),
            "lace": ("lace.trim", fabric, 0xF6F5F8, 0x8A8898, {"fold": 0.02, "scale": 3.0}),
            "sole": ("grip", leather, 0xC9C7C8, 0xF4F3F2, {"rough": 0.65}),
        }, lips=0xB4523F, eyes=0x4A6A84, brow="brown")
        c["hair"] = f"{name}.bun.suit"
        swept(c["hair"], 0x5E3E29, 0x24140D, 0xB48A5E)
        skin_ = figure(WOMAN, 0.50)
        blouse = figure(BODICE, 0.45, cloth=True)
        chest = lambda p: trunk_weight(p.z)

        def front(u, z, lift=0.0):
            """Gathers run up from the belt and die out below the bust."""
            a = math.radians(u)
            tuck = (0.070 * sin(11 * a + 1.2 * sin(3 * a)) + 0.030 * sin(17 * a + 2)) * smoothstep(17.4, 15.4, z)
            pull = 0.035 * sin(7 * a + 1.6 * z) * bell(z - 17.6, 1.8)
            return blouse(u, z, lift + tuck + pull)
        skirt = pleats(torso(SKIRT), 0.070, 8, 14.6, 8.0, 0.3)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, front, 21.1, 14.95, c["coat"], weight=chest, arc=lambda t: (neck(lerp(21.1, 14.95, t)), 360 - neck(lerp(21.1, 14.95, t))), sides=40, rows=9, thick=0.12, lining=c["lining"])
            # The skirt starts at the hips and leaves the whole front open.
            side = lambda t: 50 + 11 * smoothstep(0.0, 0.35, t)
            drape(m, skirt, WAIST, HEM, c["coat"], weight=lambda p: hang(p, 1.0, 1.3), arc=lambda t: (side(t), 360 - side(t)), sides=24, rows=9, lining=c["lining"])
            m.on("l")
            drape(m, lambda u, z, d=0.0: torso(SKIRT)(u, z, d + 0.06), 15.25, 14.45, c["belt"], weight=chest, arc=(-66, 66), sides=16, rows=2, thick=0.24)
            # A half belt of the coat's own cloth across the back.
            strap(m, torso(SKIRT), [(66, 15.02), (123, 15.10), (180, 15.12), (237, 15.10), (294, 15.02)], 0.86, c["sleeve"], 0.24, 0.16, weight=chest, n=18)
            # Front placket with small buttons.
            strap(m, blouse, [(1.5, 18.85), (1.5, 17.0), (1.5, 15.35)], 0.46, c["sleeve"], 0.09, 0.09, n=8)
            for z in (18.6, 17.5, 16.4):
                m.bone = trunk_weight(z)
                m.ball(blouse(1.5, z, 0.12), (0.10, 0.06, 0.10), c["button"], sides=7, rings=4)
            for q in (1, -1):
                # Notched revers: a broad lapel, and the collar above it.
                edge = lambda t: neck(lerp(20.7, 18.8, t))
                wide = lambda t: lerp(27, 3, t ** 1.3) - 9 * smoothstep(0.16, 0.0, t)
                span = (lambda t: (edge(t) - 1, edge(t) + wide(t))) if q > 0 else (lambda t: (-edge(t) - wide(t), -edge(t) + 1))
                drape(m, lambda u, z, d=0.0: blouse(u, z, d + 0.16), 20.55, 18.8, c["sleeve"], weight=chest, arc=span, sides=5, rows=7, thick=0.10)
            # The collar stands behind the neck and lies flat at the front.
            def collar(u, t, d=0.0):
                back = smoothstep(0.2, -0.6, cos(math.radians(u)))
                z = lerp(21.62, lerp(20.35, 20.70, back), t)
                return blouse(u, z, d + 0.13 + 0.16 * sin(pi * t) + 0.10 * t)
            drape(m, collar, 0, 1, c["sleeve"], weight=chest, arc=(29, 331), sides=18, rows=4, thick=0.10)
            # Breast pocket with the card and two pens.
            patch(m, blouse, 37, 17.75, 1.02, 1.10, c["sleeve"], 0.08, chest)
            patch(m, blouse, 38, 17.80, 0.74, 0.78, c["card"], 0.15, chest, 3)
            patch(m, blouse, 43.5, 17.66, 0.24, 0.40, c["photo"], 0.19, chest, 2)
            patch(m, blouse, 33.5, 17.84, 0.26, 0.10, c["ink"], 0.19, chest, 2)
            patch(m, blouse, 33.5, 17.62, 0.26, 0.10, c["ink"], 0.19, chest, 2)
            for u, top, key in ((34, 18.78, "ink"), (42, 18.70, "pen")):
                m.tube([blouse(u, 18.0, 0.14), blouse(u, 18.45, 0.17), blouse(u, top, 0.19)], lambda t: 0.075 - 0.02 * t, c[key], sides=6, weight=trunk_weight(18.3))
            # Hip pockets with flaps.
            for q in (1, -1):
                patch(m, skirt, q * 84, 12.3, 1.4, 1.8, c["coat"], 0.07, hang)
                patch(m, skirt, q * 84, 13.2, 1.56, 0.55, c["coat"], 0.15, hang)

        def legs(m):
            trousers(m, c["slacks"], round_leg(0.88), seat=torso(SEAT), end=0.965, shape=lambda s: crumple(0.022, 0.5 if s == "l" else 1.8))
            for s in "lr":
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.80), 0.875, 0.985, c["slacks"], weight=f"shin_{s}", sides=16, rows=3, thick=0.10)
                shoe(m, s, c["shoes"], c["sole"], 2.45, 0.70, 0.92, 0.55, toe=c["shoes"])
                m.bone = f"foot_{s}"
                # Laces over the tongue, and the bow.
                for i in range(4):
                    y, z = -0.02 - 0.30 * i, 1.33 - 0.135 * i
                    m.tube([(1.76 - 0.36, y + 0.05, z - 0.13), (1.76 - 0.14, y, z + 0.03), (1.76 + 0.14, y, z + 0.03), (1.76 + 0.36, y + 0.05, z - 0.13)], 0.055, c["lace"], sides=5)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)

            def lift(u, t):
                # Swept back from a high hairline, with a roll above the brow.
                a = abs((u + 180) % 360 - 180)
                full = 0.17 + 0.20 * bell(a / 60, 0.8) * bell(t - 0.90, 0.09) + 0.08 * smoothstep(0.55, 0.85, t) - 0.10 * smoothstep(0.95, 1.0, t)
                locks = 0.055 * sin(9 * math.radians(u) + 5 * t) * smoothstep(1.0, 0.9, t) + 0.025 * strands(u, t, 13)
                return lerp(-0.14, full + locks, hairline(u, t, 0.83, 0.50, 0.17, 0.05))
            h.hair(m, c["hair"], lift, 14, 26)
            # The bun: a coil round a small knot.
            at = h.at(180, 0.62, 0.38)
            coil = [at + Vector((0.50 * cos(a), 0.04 + 0.10 * sin(a), 0.50 * sin(a))) for a in (TAU * 1.06 * i / 18 for i in range(19))]
            m.tube(coil, lambda t: 0.36 + 0.035 * sin(t * 44), c["hair"], sides=9, shape=lambda t, a: 1 + 0.07 * sin(4 * a + t * 25))
            m.ball(at + Vector((0, 0.20, 0)), (0.30, 0.24, 0.30), c["hair"], sides=9, rings=5)
            # Glasses: two rims, a bridge and the arms to the ears.
            eye = h.at(h.turn(0.125, 0.495), 0.495)
            plane = lambda x, z: Vector((x, eye.y - 0.23 + 0.16 * (abs(x) / 0.8) ** 2, z))
            zc = eye.z + 0.02
            for q in (1, -1):
                def rim(a):
                    k = (abs(cos(a)) ** 2.7 + abs(sin(a)) ** 2.7) ** (-1 / 2.7)
                    return plane(q * (abs(eye.x) + 0.03 + 0.35 * k * cos(a)), zc + 0.26 * k * sin(a) + (0.03 * cos(a) if sin(a) > 0 else 0))
                ring = [[m.v(rim(TAU * i / 14) + (rim(TAU * i / 14) - plane(q * (abs(eye.x) + 0.03), zc)).normalized() * 0.042 * cos(b) + Vector((0, 0.042 * sin(b), 0))) for b in (TAU * j / 4 for j in range(4))] for i in range(14)]
                m.grid([*ring, ring[0]], c["frame"], wrap=True, flip=q < 0)
                m.tube([rim(0.35), h.at(q * 62, 0.54, 0.09), h.at(q * 90, 0.525, 0.09), h.at(q * 104, 0.49, 0.07)], 0.045, c["frame"], sides=5)
            m.tube([plane(-0.11, zc + 0.07), plane(0, zc + 0.12) + Vector((0, -0.05, 0)), plane(0.11, zc + 0.07)], 0.045, c["frame"], sides=5)

        def sleeve(s):
            def part(m):
                arm(m, s, c["sleeve"], 0.77, 0.95, rows=18, grow=lambda v: 0.13 * bell(v - 0.80, 0.12), shape=crumple(0.080, 0.6 if s == "l" else 2.0))
                m.on(s)
                cuff = around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.56)
                drape(m, cuff, 0.80, 0.99, c["sleeve"], weight=f"forearm_{s}", sides=16, rows=3, thick=0.10)
                m.bone = f"forearm_{s}"
                m.ball(cuff(-60, 0.90, 0.03), 0.075, c["button"], sides=6, rings=4)
                # The small blue tab on the outside of the sleeve.
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.75), 0.18, 0.34, c["belt"], weight=f"forearm_{s}", arc=(66, 114), sides=4, rows=3, thick=0.10)
                hand(m, s, c["skin"], 0.86)
            return part
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return make


def patch(m, fn, u, z, wide, high, mat, lift, weight, n=5):
    """Flat pocket, flap or card on a surface, centred on (u, z)."""
    p = fn(u, z)
    turn = math.degrees(wide / 2 / max(0.8, math.hypot(p.x, p.y)))
    drape(m, lambda a, h, d=0.0: fn(a, h, d + lift), z + high / 2, z - high / 2, mat, weight=weight, arc=(u - turn, u + turn), sides=n, rows=2, thick=0.10)


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "xcom-scientist": entry(build("xcom-scientist"), ["AGENTTYPE_X-COM_BIOCHEMIST", "AGENTTYPE_X-COM_MECHANIC", "AGENTTYPE_X-COM_QUANTUM_PHYSICIST"],
                            ["face, glasses, bun, card, pens and laces, from the older painted model", "a woman; the game's picture of a scientist shows a man with a cap and gloves, its portraits show both", "the coat's half belt and seams", "hip pockets, from the picture"]),
}
