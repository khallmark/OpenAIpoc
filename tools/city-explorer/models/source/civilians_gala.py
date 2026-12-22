"""More upper class civilians. Only the eight-way unit sprites show them."""

from civilian_parts import *

HAIR["silver"] = (0xB2B4BE, 0xF6F6FA)


def cavalier(name):
    """rm1, also the Corporate Boss: black hat with a drooping brim, white
    jabot, gold shoulders, purple doublet worked in gold, a crossed sash with a
    round clasp and tall laced russet boots."""
    def build():
        GOLD = 0xC89A40

        def worked(n, c):
            d = Draw(n, silk(n, c))
            back, wide = d.facing("back"), d.out
            # A V of tendrils down the back, and a border round the tails.
            d.scrolls(d.both(back, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", wide, n.math("MULTIPLY", n.math("SUBTRACT", d.z, 14.6), 0.40))), 0.62, 0.56), n.ramp(d.z, 14.9, 15.1)), GOLD, 0.55, seed=0.7, thin=0.030)
            d.scrolls(d.both(n.ramp(d.z, 14.3, 14.1), n.ramp(wide, 0.35, 0.5)), GOLD, 0.55, seed=1.9, thin=0.030)
            d.seam([(0.0, 18.4), (0.0, 11.5)], "back")
            d.seam([(1.75, 18.6), (1.45, 15.4), (1.75, 11.6)], "back", mirror=True)
            d.seam([(1.9, 18.0), (1.5, 15.4)], "front", mirror=True)
            return d.done()

        def braid(n, c):
            d = Draw(n, c)
            d.scrolls(1.0, GOLD, 0.55, seed=0.3, thin=0.030)
            return d.done()

        def cuffed(n, c):
            d = Draw(n, silk(n, c))
            d.scrolls(d.both(n.ramp(d.z, 15.6, 15.4), n.ramp(d.out, 3.0, 3.2)), GOLD, 0.55, seed=2.6, thin=0.030)
            return d.done()

        def laced(n, c):
            # Crossed laces up the front of the shaft.
            d = Draw(n, c)
            front = n.ramp(d.y, -0.05, -0.35)
            u = n.math("SUBTRACT", d.out, 1.67)
            for k in (1, -1):
                w = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", u, 0.9 * k)), pi * 1.05)))
                line = d.both(front, n.ramp(w, 0.24, 0.12), n.ramp(n.math("ABSOLUTE", u), 0.42, 0.38), n.ramp(d.z, 1.9, 2.1), n.ramp(d.z, 6.2, 6.0))
                d.dark(d.both(front, n.ramp(w, 0.45, 0.24), n.ramp(n.math("ABSOLUTE", u), 0.46, 0.42), n.ramp(d.z, 1.9, 2.1), n.ramp(d.z, 6.2, 6.0)), 0.5)
                d.fill(line, 0xD89848, 1.2)
            return d.done()
        silk = marble((0xA862A0, 0.45, 0.58), (0x2A329C, 0.55, 0.57), (0x7C92DC, 0.7, 0.67))

        def hose(n, c):
            d = Draw(n, silk(n, c))
            # Gold tendrils on a gilt ground over the front of the thighs.
            gilt = n.math("MULTIPLY", n.ramp(d.y, -0.60, -0.95), n.ramp(n.noise(0.7, 2), 0.44, 0.50))
            d.fill(gilt, 0xC9A650, 0.4)
            d.scrolls(n.math("SUBTRACT", 1.0, gilt), GOLD, 0.55, seed=3.1, thin=0.030)
            d.seam([(0.1, 13.5), (0.05, 7.5)], "side", where=(1.95, 2.10))
            return d.done()
        c = kinds(name, "tan", {
            "doublet": ("suit", fabric, 0x8A3A80, 0x2A1048, {"pattern": worked, "fold": 0.06, "sheen": 0.5}),
            "arm": ("suit", fabric, 0x8A3A80, 0x2A1048, {"pattern": cuffed, "fold": 0.06, "sheen": 0.5}),
            "hose": ("suit", fabric, 0x8A3A80, 0x1C1450, {"pattern": hose, "sheen": 0.4}),
            "gold": ("trim", fabric, 0xD8B850, 0x8A5A18, {"sheen": 0.7, "scale": 1.6}),
            "collar": ("suit", fabric, 0xF0ECE2, 0xA89E90, {"fold": 0.05, "sheen": 0.4, "value": 0.62, "crinkle": 0.2, "pattern": braid}),
            "lace": ("suit", fabric, 0xE8E7E6, 0x9A96A0, {"fold": 0.06, "sheen": 0.2}),
            "felt": ("dark", fabric, 0x161314, 0x050405, {"rough": 0.85, "fold": 0.02}),
            "sash": ("suit", fabric, 0x94402E, 0x40140E, {"sheen": 0.4, "pattern": braid}),
            "clasp": ("trim", leather, 0xB88A38, 0xF4D890, {"rough": 0.25}),
            "gloves": ("grip", leather, 0x151214, 0x4E4848, {"rough": 0.42}),
            "boots": ("paint", leather, 0x842A20, 0xC0643C, {"rough": 0.36}),
            "shaft": ("paint", fabric, 0x842A20, 0x30100C, {"rough": 0.36, "fold": 0.03, "weave": 0.0, "sheen": 0.5, "pattern": laced}),
            "toe": ("trim", leather, 0xC8952C, 0xF0CC70, {"rough": 0.3}),
        }, eyes=0x3A2A1C, brow="brown", value=0.52, crinkle=0.6)
        skin_ = figure(MAN)
        doublet = pleats(torso([(11.3, 2.95, 2.10, 0.16), (12.8, 2.82, 1.96, 0.15), (14.2, 2.32, 1.72, 0.10), (15.2, 2.10, 1.60, 0.07), (16.4, 2.14, 1.62, 0.04), (17.4, 2.36, 1.76, 0.02), (18.9, 2.70, 1.96, 0.05), (19.9, 2.50, 1.72, 0.10),
                                (20.5, 1.88, 1.36, 0.15), (21.0, 1.28, 1.18, 0.15), (21.4, 1.10, 1.10, 0.14)]), 0.08, 9, 14.6, 11.5)
        chest = lambda p: trunk_weight(p.z)
        cape = pleats(torso([(17.3, 2.96, 2.32, 0.06), (18.6, 2.92, 2.28, 0.08), (19.8, 2.66, 2.02, 0.12), (20.6, 1.96, 1.62, 0.16), (21.2, 1.32, 1.30, 0.16)]), 0.05, 14, 20.8, 18.0)

        def body(m):
            trunk(m, skin_, c["lace"], 21.1)
            drape(m, doublet, 20.9, lambda u: 11.9 + 0.5 * cos(math.radians(u) * 2), c["doublet"], sides=32, rows=9)
            band(m, doublet, 14.5, 15.2, c["sash"], 0.10, thick=0.2)
            # The sash crosses the chest to a clasp, and its end falls at the hip.
            strap(m, doublet, [(-46, 17.0), (-14, 15.6), (16, 14.8)], lambda t: 0.75 - 0.2 * t, c["sash"], 0.14, 0.10, n=9)
            strap(m, doublet, [(16, 14.8), (20, 13.6), (23, 12.2)], lambda t: 0.55 + 0.35 * t, c["sash"], 0.16, 0.10, n=8)
            m.on("l").rigid("hips")
            jewel(m, doublet, 16, 14.85, 0.36, 0.36, c["clasp"], c["gloves"], 0.32)
            # White collar with a gold edge, over the shoulder blades.
            drape(m, cape, 21.0, lambda u: 18.5 + 0.5 * cos(math.radians(u)), c["collar"], weight=chest, arc=(38, 322), sides=26, rows=4)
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
                drape(m, shaft, lambda u: 0.06 - 0.06 * cos(math.radians(u)), 1.10, c["shaft"], weight=f"shin_{s}", sides=16, rows=8)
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
                arm(m, s, c["arm"], 0.92, 0.96, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["gold"], 1.08, 0.27, rows=7, shape=lambda t, a: 1 + 0.025 * sin(11 * a))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], lambda u, v: 0.98 - 0.42 * smoothstep(0.62, 1.0, v)), 0.62, 1.02, c["gloves"], weight=f"forearm_{s}", sides=18, rows=5, thick=0.12)
                hand(m, s, c["gloves"], 1.0)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def tall_hood(name):
    """rm3: white hair swept up high, silver mantle that falls to a point behind,
    black shirt with a pendant, crimson vest worked in gold, grey trousers with
    crimson at the back of the calf and white shoes."""
    def build():
        GOLD, SILVER = 0xC8A060, 0xD8DAE2

        def worked(n, c):
            d = Draw(n, c)
            low = n.ramp(d.z, 15.4, 15.0)
            d.scrolls(low, GOLD, 0.75, seed=0.9, thin=0.022)
            d.scrolls(d.both(d.facing("back"), n.ramp(d.out, 0.7, 0.6)), GOLD, 0.85, seed=2.2, thin=0.022)
            for a in ([(0.35, 17.0), (1.3, 14.9), (2.3, 13.6)], [(0.9, 18.2), (1.75, 16.0), (1.55, 14.4), (2.0, 12.2)]):
                d.seam(a, "front", mirror=True)
            for a in ([(0.0, 18.0), (0.0, 12.0)], [(0.25, 14.4), (1.2, 15.4), (2.2, 15.8)], [(0.25, 14.0), (1.2, 13.0), (2.2, 12.6)]):
                q = d.path(a, d.out)
                d.dark(n.math("MULTIPLY", n.ramp(q, 0.14, 0.07), d.facing("back")), 0.5)
                d.fill(n.math("MULTIPLY", n.ramp(q, 0.07, 0.03), d.facing("back")), SILVER, 0.9)
            return d.done()

        def plates(n, c):
            # Quilted lines run to the point behind and round the shoulders.
            d = Draw(n, c)
            d.seam([(0.0, 21.0), (0.0, 16.0)], "back")
            for a in ([(0.55, 21.0), (1.7, 19.4), (0.4, 16.9)], [(0.95, 20.8), (2.6, 19.0), (1.1, 17.0)]):
                d.seam(a, "back", mirror=True)
            for z in (19.35, 18.65):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, z)), n.ramp(d.out, 2.9, 3.2))
            return d.done()

        def ruled(n, c):
            d = Draw(n, c)
            d.ribs(d.facing("front"), n.math("ADD", d.z, n.math("MULTIPLY", d.out, 0.8)), 2.2, 0.5, 0.4)
            return d.done()

        def piped(n, c):
            d = Draw(n, calf(n, c))
            d.seam([(0.1, 13.5), (0.05, 7.5), (0.35, 2.0)], "side", where=(1.95, 2.10))
            q = n.math("ABSOLUTE", n.math("SUBTRACT", d.oval(1.75, 7.4, 0.75, 1.05, d.out), 1.0))
            d.seam_at(n.math("MULTIPLY", q, 0.8), n.ramp(d.y, -0.1, -0.35))
            d.fill(d.both(n.ramp(d.oval(1.75, 7.4, 0.75, 1.05, d.out), 1.0, 0.94), n.ramp(d.y, -0.1, -0.35)), 0xA8A6AA, 0.5, 0.6)
            return d.done()

        def trimmed(n, c):
            d = Draw(n, c)
            d.scrolls(1.0, SILVER, 0.9, seed=1.4, thin=0.022)
            return d.done()

        def combed(n, c):
            d = Draw(n, c)
            lock, thread = n.noise(1.0, 2, n.scaled((3.2, 3.2, 0.35)), 0.5, 0.5), n.noise(1.0, 2, n.scaled((15, 15, 0.9)), 0.6, 0.3)
            d.dark(n.ramp(lock, 0.50, 0.36), 0.45)
            d.dark(n.ramp(thread, 0.48, 0.34), 0.40)
            d.fill(n.ramp(thread, 0.54, 0.68), 0xFFFFFF, 0.8, 0.45)
            return d.done()

        def calf(n, c):
            y, z = (n.new("SeparateXYZ", {0: n.pos}).outputs[i] for i in (1, 2))
            wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.0, 3), 0.5), 0.9)
            red = n.mix(n.ramp(n.noise(1.5, 3), 0.58, 0.64), rgb(0xBC3F72), rgb(0xC8A060))
            behind = n.math("MULTIPLY", n.ramp(n.math("ADD", y, wob), 0.05, 0.30), n.ramp(z, 9.4, 8.4))
            return n.mix(behind, c, red)
        c = kinds(name, "porcelain", {
            "cape": ("suit", fabric, 0xDEDEE2, 0x7C88A4, {"fold": 0.04, "sheen": 0.6, "pattern": plates}),
            "chest": ("dark", fabric, 0x171315, 0x060405, {"sheen": 0.5, "pattern": ruled}),
            "vest": ("suit", fabric, 0xBC3F72, 0x5E1220, {"pattern": worked, "sheen": 0.6}),
            "facing": ("suit", fabric, 0xDEDEE2, 0x7C88A4, {"fold": 0.03, "sheen": 0.6}),
            "gem": ("paint", leather, 0xD8541C, 0xFFB070, {"rough": 0.2}),
            "gilt": ("trim", leather, 0xB07828, 0xF0CC70, {"rough": 0.3}),
            "trousers": ("suit", fabric, 0x6A6666, 0x2C2628, {"pattern": piped, "fold": 0.06}),
            "sleeve": ("suit", fabric, 0xD8CCC2, 0x8E7468, {}),
            "cuff": ("suit", fabric, 0xB03A68, 0x5E1220, {"sheen": 0.5, "pattern": trimmed}),
            "shoes": ("trim", leather, 0xDCDCE0, 0xFFFFFF, {"rough": 0.35}),
            "sole": ("dark", leather, 0x2A2426, 0x6A6462),
            "silver": ("suit", fabric, 0xCFD0D8, 0x7C8498, {"fold": 0.02, "weave": 0.0, "crinkle": 0, "sheen": 0.5, "value": 0.9, "pattern": combed}),
        }, lips=0xB08088, eyes=0x6A7C94, brow="silver", value=0.55, crinkle=0.6)
        skin_ = figure(MAN)
        vest = pleats(torso([(11.6, 2.78, 1.98, 0.14), (13.0, 2.68, 1.90, 0.14), (14.4, 2.22, 1.68, 0.10), (15.4, 2.08, 1.58, 0.06), (16.6, 2.16, 1.62, 0.03), (17.6, 2.42, 1.80, 0.02), (18.9, 2.68, 1.95, 0.05), (19.9, 2.48, 1.70, 0.10), (20.8, 1.55, 1.25, 0.15)]), 0.05, 8, 15.0, 12.0)
        cape = pleats(torso([(16.6, 2.88, 2.24, 0.10), (18.6, 2.86, 2.18, 0.10), (19.8, 2.56, 1.92, 0.12), (20.6, 1.86, 1.54, 0.16), (21.2, 1.38, 1.36, 0.16), (21.7, 1.30, 1.36, 0.16)]), 0.07, 9, 20.6, 17.0, 0.3)
        chest = lambda p: trunk_weight(p.z)
        gap = lambda t: 18 + 20 * smoothstep(0.0, 0.5, t) + 20 * t

        def body(m):
            trunk(m, skin_, c["chest"], 21.4)
            band(m, skin_, 20.8, 21.7, c["chest"], 0.10, thick=0.12)
            m.on("l").rigid("chest")
            jewel(m, skin_, 0, 19.7, 0.24, 0.30, c["gilt"], c["gem"], 0.12)
            for z in (19.2, 18.8, 18.4, 18.0):
                m.ball(skin_(0, z, 0.10), 0.075, c["gilt"], sides=6, rings=4)
            # The vest opens in a deep V over the black chest.
            drape(m, vest, lambda u: 20.4 - 4.3 * math.exp(-((((u + 180) % 360) - 180) / 30) ** 2), lambda u: 12.1 - 0.4 * cos(math.radians(u) * 2), c["vest"], sides=40, rows=10)
            for s in "lr":
                m.on(s)
                slanted(m, vest, lambda t: lerp(40, 4, t), lambda t: lerp(7, 4, t), 20.2, 15.6, c["facing"], 0.06, sides=3, rows=8, thick=0.10)
            m.on("l")
            point = lambda u: 1.5 * math.exp(-((u % 360 - 180) / 26) ** 2)
            drape(m, cape, 21.55, lambda u: 18.3 + 0.4 * cos(math.radians(u)) - point(u), c["cape"], weight=chest, arc=lambda t: (gap(t), 360 - gap(t)), sides=36, rows=7)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.88), end=0.95, shape=lambda s: crumple(0.035, 0.6 if s == "l" else 2.0))
            for s in "lr":
                shoe(m, s, c["shoes"], c["sole"], 3.0, 0.78, 1.15, 0.45, heel=1)

        def helmet(m):
            h = Head(m, c, MAN)
            # Combed smoothly up from the brow and the nape to a tall crown.
            tall = lambda t: 2.05 * smoothstep(0.66, 1.0, t) ** 1.25
            first = len(m.verts)
            h.hair(m, c["silver"], lambda u, t: lerp(-0.14, 0.16 + tall(t) + 0.04 * strands(u, t, 11), hairline(u, t, 0.78, 0.44, 0.15)), 22, 40)
            # It stands up as a column no wider than the head.
            for k in range(first, len(m.verts)):
                v = m.verts[k]
                q = math.hypot(v.x / 1.42, (v.y - 0.14) / 1.74)
                f = (1 + q ** 8) ** -0.125
                m.verts[k] = Vector((v.x * f, 0.14 + (v.y - 0.14) * f, v.z))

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
    """rw1: teal turban wound to a coil behind, black laced bandeau, bare waist
    and a draped teal wrap skirt, short at the front and long at the back."""
    def build():
        def draped(n, c):
            # Folds sweep from the knot at the left hip, and across behind.
            d = Draw(n, c)
            for side, (a, b), rate in (("front", (1.7, 13.8), 17.0), ("back", (-2.2, 14.6), 15.0)):
                u, v = n.math("SUBTRACT", d.x, a), n.math("SUBTRACT", d.z, b)
                t = n.math("ARCTAN2", v, u)
                far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v)))
                wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", t, rate), n.math("MULTIPLY", n.noise(0.45, 2), 6.0)))
                here = n.math("MULTIPLY", d.facing(side), n.ramp(far, 9.5, 5.0))
                d.dark(n.math("MULTIPLY", n.ramp(wave, -0.2, -0.95), here), 0.55)
                d.fill(n.math("MULTIPLY", n.ramp(wave, 0.3, 0.95), here), 0x7ADCCB, 1.3, 0.35)
            return d.done()

        def wound(n, c):
            # Bands of cloth cross over the brow and circle to the coil behind.
            d = Draw(n, c)
            v = n.math("SUBTRACT", d.z, 24.3)
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", d.x, d.x), n.math("MULTIPLY", v, v)))
            back = n.ramp(d.y, 0.3, 0.6)
            slope = n.math("ADD", v, n.math("MULTIPLY", d.out, 0.75))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", slope, n.math("SUBTRACT", 1.0, back)), n.math("MULTIPLY", far, back)), 11.0), n.math("MULTIPLY", n.noise(0.8, 2), 2.0)))
            d.dark(n.ramp(wave, -0.4, -0.95), 0.6)
            d.fill(n.ramp(wave, 0.3, 0.95), 0x7ADCCB, 1.6, 0.3)
            return d.done()

        def boned(n, c):
            d = Draw(n, c)
            for a in (0.75, 1.5):
                d.seam([(a, 19.4), (a * 0.92, 17.0)], "front", mirror=True)
                d.seam([(a, 19.4), (a * 0.92, 17.0)], "back", mirror=True)
            for k in (1, -1):
                w = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.x, 0.8 * k)), pi * 2.3)))
                d.fill(n.math("MULTIPLY", n.ramp(w, 0.22, 0.10), n.ramp(d.out, 0.24, 0.21)), 0xA08868, 1.0)
            return d.done()
        c = kinds(name, "fair", {
            "wrap": ("suit", fabric, 0x3CB4A4, 0x12585A, {"fold": 0.05, "sheen": 0.55, "value": 0.68, "pattern": draped}),
            "knot": ("suit", fabric, 0x3CB4A4, 0x12585A, {"sheen": 0.55, "value": 0.68}),
            "cap": ("suit", fabric, 0x3CB4A4, 0x12585A, {"sheen": 0.6, "fold": 0.03, "value": 0.68, "crinkle": 0, "pattern": wound}),
            "pearl": ("trim", leather, 0xD8D4CC, 0xFFFFFF, {"rough": 0.2}),
            "trim": ("trim", fabric, 0x8EAEE0, 0x30589A, {"sheen": 0.8}),
            "bandeau": ("dark", fabric, 0x141114, 0x050405, {"sheen": 0.45, "pattern": boned}),
            "shoes": ("dark", leather, 0x141214, 0x4A4648, {"rough": 0.22}),
        }, lips=0xA04038, eyes=0x3A4A3A, brow="black", value=0.5, crinkle=0.5)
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
            hips(m, c["skin"], 0.72)
            drape(m, cone, lambda u: 13.75 + 0.2 * cos(math.radians(u)), hem, c["wrap"], weight=lambda p: hang(p, 1.0, 1.7), sides=46, rows=14, thick=0.14)
            m.on("l")
            strap(m, cone, [(u, 13.62 + 0.2 * cos(math.radians(u))) for u in range(0, 361, 24)], 0.42, c["knot"], 0.08, 0.12, n=36, ends=False)
            # The end of the wrap falls from a knot at the hip.
            strap(m, cone, [(52, 13.7), (46, 11.5), (40, 9.0), (36, 7.2)], lambda t: 0.45 + 0.75 * t, c["knot"], 0.12, 0.10, weight=lambda p: hang(p, 1.0, 1.7), n=12)
            m.ball(cone(52, 13.6, 0.22), (0.30, 0.26, 0.30), c["trim"], sides=10, rings=7)
            for s in "lr":
                leg(m, s, c["skin"], 0.73, span=(0.18, 0.95))
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.58), 0.92, 0.985, c["shoes"], weight=f"shin_{s}", sides=14, rows=2, thick=0.10)
                shoe(m, s, c["shoes"], c["shoes"], 2.6, 0.62, 0.66, 0.15, heel=1, ankle=False)
                leg_end(m, s, c["skin"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            edge = lambda u, t: hairline(u, t, 0.70, 0.40, 0.20, 0.05)
            h.hair(m, c["cap"], lambda u, t: lerp(-0.14, 0.17 + 0.10 * smoothstep(0.7, 1.0, t), edge(u, t)), rows=20, sides=30)
            rim = lambda u, w, d=0.0: h.at(u, w, d + 0.22)
            low = lambda u: lerp(0.70, 0.66, smoothstep(35, 70, abs((u + 180) % 360 - 180)))
            drape(m, rim, lambda u: low(u) + 0.045, low, c["trim"], weight="head", arc=(-70, 70), sides=18, rows=3, thick=0.10)
            m.ball(h.at(0, 0.78, 0.26), (0.20, 0.10, 0.22), c["trim"], sides=12, rings=7)
            # The end of the turban winds to a coil behind.
            at = h.at(180, 0.72, 0.16)
            m.tube([(at.x + cos(a) * q, at.y + 0.16 * (1 - q / 0.75), at.z + sin(a) * q) for a, q in ((TAU * 1.9 * i / 20, 0.75 * (1 - i / 21)) for i in range(21))], lambda t: lerp(0.10, 0.20, t), c["knot"], sides=6)
            earrings(m, h, c["pearl"])

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def bolero(name):
    """rw2: crested yellow hair, glossy black bolero with a yellow yoke that
    runs to a round clasp, bare waist, yellow breeches with black sides, cream
    stockings and heavy black boots."""
    def build():
        BLACK = 0x141114

        def facing(n, c):
            d = Draw(n, c)
            front, back = d.facing("front"), d.facing("back")
            # In front a yellow stripe slopes from each shoulder to the clasp.
            mid = n.math("ADD", 18.25, n.math("MULTIPLY", d.out, 0.38))
            off = n.math("SUBTRACT", d.z, mid)
            half = n.math("ADD", 0.16, n.math("MULTIPLY", d.out, 0.20))
            stripe = n.math("SUBTRACT", n.math("ABSOLUTE", off), half)
            d.fill(n.math("MULTIPLY", n.ramp(stripe, -0.02, 0.02), front), BLACK)
            d.seam_at(n.math("ABSOLUTE", stripe), front, wide=0.045)
            # Behind, the yellow narrows to a point between black sides.
            edge = n.math("SUBTRACT", d.out, n.math("ADD", 0.25, n.math("MULTIPLY", n.math("SUBTRACT", d.z, 16.6), 1.15)))
            d.fill(n.math("MULTIPLY", n.ramp(edge, -0.02, 0.02), back), BLACK)
            d.seam_at(n.math("ABSOLUTE", edge), back, wide=0.045)
            d.seam([(0.0, 20.8), (0.0, 17.0)], "back")
            return d.done()

        def sides(n, c):
            d = Draw(n, c)
            q = d.oval(0.05, 11.4, 0.42, 2.7, d.y)
            out = n.ramp(d.out, 1.95, 2.10)
            d.fill(n.math("MULTIPLY", n.ramp(q, 1.02, 0.98), out), BLACK)
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), 0.45), out)
            d.seam([(0.75, 14.7), (1.1, 12.8), (1.7, 11.8)], "front", mirror=True)
            d.seam([(0.0, 14.8), (0.0, 12.4)], "front")
            d.seam([(0.6, 14.6), (1.2, 13.6), (2.1, 13.3)], "back", mirror=True)
            q = d.oval(1.7, 7.7, 0.8, 0.9, d.out)
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), 0.8), n.ramp(d.y, -0.1, -0.35))
            return d.done()

        def turned(n, c):
            # The collar is black in front and yellow behind.
            d = Draw(n, c)
            d.fill(n.ramp(d.y, 0.62, 0.68), 0xEBD718)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.y, 0.65)), wide=0.045)
            return d.done()

        def inside(n, c):
            d = Draw(n, c)
            d.fill(d.both(n.ramp(d.y, 0.10, 0.25), n.ramp(d.z, 18.6, 18.4)), BLACK)
            return d.done()
        c = kinds(name, "fair", {
            "jacket": ("suit", fabric, 0xEBD718, 0x4A3208, {"pattern": facing, "sheen": 0.6, "rough": 0.5}),
            "yellow": ("suit", fabric, 0xEBD718, 0x4A3208, {"sheen": 0.6, "fold": 0.06, "rough": 0.5, "pattern": sides}),
            "arm": ("suit", fabric, 0xEBD718, 0x4A3208, {"sheen": 0.6, "fold": 0.06, "rough": 0.5, "pattern": inside}),
            "black": ("dark", fabric, 0x161314, 0x050405, {"sheen": 0.6, "rough": 0.42}),
            "collar": ("suit", fabric, 0x161314, 0x050405, {"sheen": 0.6, "rough": 0.45, "crinkle": 0.2, "pattern": turned}),
            "ring": ("trim", leather, 0x8E9096, 0xF0F0F4, {"rough": 0.22}),
            "stocking": ("suit", fabric, 0xDCD0B4, 0x86AE4E, {"fold": 0.02}),
            "boots": ("dark", leather, 0x141214, 0x5A5454),
            "stud": ("paint", leather, 0xE04A1C, 0xFFB080, {"rough": 0.2}),
        }, lips=0xB03A48, eyes=0x4A6A3C, brow="yellow", crinkle=0.7)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        coat = figure([(z, rx + 0.14, ry + 0.14, cy) for z, rx, ry, cy in WOMAN], 0.75, cloth=True)
        gap = lambda t: 5 + 13 * abs(2 * t - 1.1) ** 1.3
        chest = lambda p: trunk_weight(p.z)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            hem = lambda u: 16.7 - 0.5 * cos(math.radians(u) * 2)
            drape(m, coat, 20.9, hem, c["jacket"], weight=chest, arc=lambda t: (gap(t), 360 - gap(t)), sides=38, rows=9, thick=0.12)
            strap(m, coat, [(u, hem(u) + 0.12) for u in range(30, 331, 20)], 0.55, c["black"], 0.07, 0.10, n=34)
            drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.10 + 0.22 * smoothstep(20.6, 21.6, z)), 21.75, 20.15, c["collar"], weight=chest, arc=lambda t: (30 - 13 * t, 330 + 13 * t), sides=24, rows=4, thick=0.12)
            m.on("l").rigid("chest")
            jewel(m, coat, 0, 18.25, 0.36, 0.36, c["ring"], c["black"], 0.10)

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
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)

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
                arm(m, s, c["arm"], 0.84, 0.74, rows=18, shape=crumple(0.04, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.64, 0.97, rows=18, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


CREST = (0.71, 0.71)


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "upper-class-male": entry(cavalier("upper-class-male"), ["AGENTTYPE_UPPER_CLASS_MALE", "AGENTTYPE_CORPORATE_BOSS"], ["face under the hat", "folds of the jabot"]),
    "upper-class-male-2": entry(tall_hood("upper-class-male-2"), ["AGENTTYPE_UPPER_CLASS_MALE_2"], ["the features of the face", "pendant"]),
    "upper-class-female": entry(wrap_skirt("upper-class-female"), ["AGENTTYPE_UPPER_CLASS_FEMALE"], ["the features of the face", "knot of the skirt"]),
    "upper-class-female-1": entry(bolero("upper-class-female-1"), ["AGENTTYPE_UPPER_CLASS_FEMALE_1"], ["the features of the face"]),
}
