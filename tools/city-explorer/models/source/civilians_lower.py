"""Lower class civilians. Only the eight-way unit sprites show them."""

from drapery_parts import *

HAIR["crimson"] = (0x451016, 0x96303A)


def studs(d, a, b, count, where, color=0xB8B0A0, size=0.075, across=None):
    """A row of rivets from a to b."""
    n, across = d.n, d.x if across is None else across
    du, dv = b[0] - a[0], b[1] - a[1]
    long = math.hypot(du, dv)
    u, v = n.math("SUBTRACT", across, a[0]), n.math("SUBTRACT", d.z, a[1])
    t = n.math("DIVIDE", n.math("ADD", n.math("MULTIPLY", u, du), n.math("MULTIPLY", v, dv)), long * long)
    off = n.math("DIVIDE", n.math("SUBTRACT", n.math("MULTIPLY", u, dv), n.math("MULTIPLY", v, du)), long)
    step = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", t, count)), 0.5), long / count)
    q = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", off, off), n.math("MULTIPLY", step, step)))
    here = d.both(where, n.ramp(t, -0.01, 0.0), n.ramp(t, 1.01, 1.0))
    d.dark(n.math("MULTIPLY", n.ramp(q, size * 2.0, size), here), 0.7)
    d.fill(n.math("MULTIPLY", n.ramp(q, size, size * 0.6), here), color, 2.0)


def pocket(d, across, a, z, wide, high, where):
    """A sewn-on pocket with a flap."""
    n = d.n
    u, v = n.math("ABSOLUTE", n.math("SUBTRACT", across, a)), n.math("SUBTRACT", d.z, z)
    q = n.math("MAXIMUM", n.math("DIVIDE", u, wide), n.math("DIVIDE", n.math("ABSOLUTE", v), high))
    inside = n.math("MULTIPLY", n.ramp(q, 1.0, 0.94), where)
    d.fill(inside, None, 1.4)
    d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), wide), where, wide=0.055)
    d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", v, high * 0.45)), inside, wide=0.055)
    spot = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("POWER", n.math("ABSOLUTE", n.math("SUBTRACT", v, high * 0.22)), 2.0)))
    d.fill(n.math("MULTIPLY", n.ramp(spot, 0.09, 0.05), where), 0xB8B0A0, 1.5)


def torn(d, mask, size=1.0, much=0.62, color=0x1A1210):
    """Holes and frayed spots."""
    n = d.n
    q = n.noise(size, 3)
    d.fill(n.math("MULTIPLY", n.ramp(q, much - 0.03, much - 0.01), mask), 0xE0D4C0, 0.8, 0.35)
    d.fill(n.math("MULTIPLY", n.ramp(q, much, much + 0.015), mask), color, -1.5, 0.85)


def ragged(base, deep, n, seed):
    """Torn hem round height base."""
    def hem(u):
        tooth = abs((u / 360 * n + 0.25 * sin(u / 25 + seed)) % 1 - 0.5) * 2
        return base + deep * (tooth ** 1.5 - 0.5) + 0.3 * deep * sin(u / 13 + seed)
    return hem


def scarf_man(name):
    """sm1: thick black hair, grey patched shirt with an olive scarf, marbled
    sleeves, charcoal trousers with red rags and ochre shoes."""
    def build():
        def jacket(n, c):
            d = Tailor(n, stains((0xD6D4D0, 1.0, 0.54), (0x5E5856, 1.3, 0.62))(n, c))
            front, back = d.facing("front"), d.facing("back")
            d.seam([(0.0, 20.5), (0.0, 15.0)], "back")
            d.seam([(0.0, 18.9), (1.3, 19.4), (2.4, 18.6)], "back", mirror=True)
            d.seam([(1.1, 19.2), (1.05, 15.2)], "back", mirror=True)
            pocket(d, d.x, 0.0, 17.3, 0.72, 0.55, back)
            pocket(d, d.out, 1.75, 17.9, 0.48, 0.50, front)
            studs(d, (-2.1, 19.0), (2.1, 19.0), 9, back)
            torn(d, n.ramp(d.z, 16.6, 15.6), 1.2, 0.60)
            return d.done()

        def cargo(n, c):
            d = Tailor(n, stains((0x77746F, 0.8, 0.60), (0x1A4A36, 1.4, 0.68))(n, c))
            out = n.ramp(d.out, 1.75, 1.95)
            pocket(d, d.y, 0.0, 10.1, 0.62, 0.85, out)
            d.seam([(0.1, 13.5), (0.05, 2.0)], "side", where=(1.95, 2.10))
            q = d.oval(1.65, 7.5, 0.70, 0.95, d.out)
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), 0.75), n.ramp(d.y, -0.1, -0.35))
            d.seam([(0.75, 13.3), (1.6, 12.1), (2.2, 12.0)], "back", mirror=True)
            pocket(d, d.out, 1.25, 12.9, 0.55, 0.50, d.facing("back"))
            return d.done()

        def placket(n, c):
            d = Tailor(n, c)
            q = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", d.z, 1.25)), 0.5))
            d.fill(n.ramp(q, 0.10, 0.06), 0x2A2412, -1.0)
            return d.done()
        c = kinds(name, "pale", {
            "shirt": ("suit", fabric, 0xA6A49E, 0x4A4646, {"pattern": relief(jacket, seed=1.7), "fold": 0.07}),
            "under": ("suit", fabric, 0x1E4A46, 0x0A1614, {"pattern": relief(stains((0x8CA04A, 1.0, 0.56)), seed=3.4)}),
            "scarf": ("suit", fabric, 0x77722E, 0x2C2A12, {"pattern": relief(stains((0xBC9C34, 1.4, 0.56), (0x1E5A46, 1.5, 0.62)), seed=5.1), "fold": 0.08}),
            "sleeve": ("suit", fabric, 0xC09A48, 0x5E4A20, {"pattern": relief(stains((0x8CB04E, 1.1, 0.55), (0xDCC0A4, 1.2, 0.58)), seed=6.8)}),
            "trousers": ("suit", fabric, 0x45403F, 0x161212, {"pattern": relief(cargo, seed=8.5), "fold": 0.07}),
            "placket": ("suit", fabric, 0xA89C44, 0x4A4218, {"pattern": relief(placket, seed=1.2), "fold": 0.03}),
            "buckle": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "rag": ("suit", fabric, 0x8A2620, 0x34100E, {"pattern": relief(seed=2.9)}),
            "belt": ("dark", leather, 0x1C1617, 0x5A5250),
            "shoes": cobbled(0xC08A34, 0x5A3410),
            "sole": ("paint", leather, 0x7E241C, 0xB05A3C),
            "locks": locks("black"),
        }, eyes=0x2E241C, brow="black", value=0.5, crinkle=0.3)
        skin_ = figure(MAN)
        shirt = pleats(torso([(14.6, 2.30, 1.80, 0.08), (15.6, 2.34, 1.80, 0.04), (17.4, 2.44, 1.80, 0.02), (18.9, 2.72, 1.98, 0.05), (19.9, 2.52, 1.74, 0.10), (20.5, 1.92, 1.40, 0.15), (21.2, 1.24, 1.20, 0.15)]), 0.09, 8, 18.5, 15.0, 0.4)
        scarf = lambda u, z, d=0.0: torso([(19.4, 2.05, 1.75, 0.0), (20.2, 1.85, 1.62, 0.05), (20.9, 1.45, 1.42, 0.10), (21.5, 1.22, 1.28, 0.12)])(u, z, d + 0.10 * sin(9 * math.radians(u) + 5 * z))
        gap = lambda t: 25 - 19 * smoothstep(0.1, 0.8, t)

        def body(m):
            trunk(m, skin_, c["under"], 21.1)
            drape(m, shirt, 21.0, ragged(14.9, 0.5, 9, 1.0), c["shirt"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t), 360 - gap(t)), sides=44, rows=10)
            for s in "lr":
                m.on(s)
                slanted(m, shirt, lambda t: gap(t) + 5, lambda t: 5, 20.6, 15.2, c["placket"], 0.10, sides=2, rows=9, thick=0.08)
            m.on("l")
            drape(m, scarf, lambda u: 21.55 - 0.25 * cos(math.radians(u)), lambda u: 20.15 - 0.6 * cos(math.radians(u)), c["scarf"], weight=lambda p: trunk_weight(p.z), sides=36, rows=6, thick=0.24)
            strap(m, shirt, [(14, 20.2), (12, 18.6), (8, 17.0)], lambda t: 0.85 - 0.25 * t, c["scarf"], 0.22, 0.14, n=10)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.94), end=0.97, shape=lambda s: crumple(0.045, 0.6 if s == "l" else 2.0))
            seat = torso(PELVIS)
            band(m, seat, 14.35, 14.95, c["belt"], 0.10, thick=0.22)
            buckle(m, seat, 6, 14.65, 0.42, 0.30, c["buckle"], c["belt"], 0.36)
            strap(m, seat, [(-62, 14.2), (-20, 13.6), (24, 13.0), (52, 13.5)], lambda t: 0.75 - 0.15 * t, c["rag"], 0.24, 0.10, weight=lambda p: trunk_weight(p.z), n=12)
            for u in (-14, 188):
                strap(m, seat, [(u, 15.0), (u, 13.6), (u + 3, 12.1)], lambda t: 0.95 - 0.2 * t, c["rag"], 0.22, 0.10, weight=lambda p: trunk_weight(p.z), n=8)
            for s in "lr":
                shoe(m, s, c["shoes"], c["sole"], 2.9, 0.74, 1.0, 0.35)

        def helmet(m):
            h = Head(m, c, MAN)

            def lift(u, t):
                back = 0.5 - 0.5 * cos(math.radians(u))
                return lerp(-0.14, 0.28 + 0.42 * back * smoothstep(0.3, 0.7, t) + 0.09 * strands(u, t, 8), hairline(u, t, 0.72, 0.42, 0.16))
            h.hair(m, c["locks"], lift, 18, 34)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.86, 0.96, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["shirt"], 1.04, 0.36, rows=9, shape=crumple(0.03))
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def long_hair(name):
    """sm2: long golden hair down the back, ochre tunic with pale patches,
    white sleeves, red shorts, patched leggings and bare feet."""
    def build():
        def holed(n, c):
            d = Tailor(n, tunic_print(n, c))
            torn(d, 1.0, 1.0, 0.62, 0x6A4028)
            d.seam([(-1.9, 19.8), (-0.4, 17.8), (1.6, 16.0)], "front")
            d.seam([(1.9, 19.4), (0.4, 17.8), (-1.6, 16.2)], "back")
            stitch = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", d.z, 1.9)), 0.5))
            for pts, side in (([(-1.9, 19.8), (-0.4, 17.8), (1.6, 16.0)], "front"), ([(1.9, 19.4), (0.4, 17.8), (-1.6, 16.2)], "back")):
                d.fill(d.both(n.ramp(d.path(pts, d.x), 0.24, 0.20), n.ramp(stitch, 0.10, 0.06), d.facing(side)), 0x4A2C18, 1.0)
            return d.done()

        def bandage(n, c):
            d = Tailor(n, stains((0xE2DC8C, 0.9, 0.60))(n, c))
            low = n.ramp(d.z, 14.9, 14.7)
            d.ribs(low, n.math("ADD", d.z, n.math("MULTIPLY", d.y, 0.35)), 2.6, 0.8, 0.55)
            torn(d, n.math("SUBTRACT", 1.0, low), 1.1, 0.63, 0xB07850)
            return d.done()

        def dented(n, c):
            d = Tailor(n, c)
            q = n.noise(1.3, 2)
            d.dark(n.ramp(q, 0.60, 0.68), 0.6)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, 18.9)), 1.0)
            for y in (-0.55, 0.65):
                spot = d.oval(y, 19.5, 0.10, 0.10, d.y)
                d.fill(n.ramp(spot, 1.0, 0.7), 0x201C1A, -1.0)
            return d.done()
        def tunic_print(n, c):
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            wob = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.8, 3), 0.5), 3.0))
            c = n.mix(n.ramp(wob, 14.2, 15.4), c, n.mix(n.ramp(n.noise(1.1, 3), 0.44, 0.56), rgb(0xD8B088), rgb(0xE8E090)))
            return n.mix(n.math("MULTIPLY", n.ramp(wob, 17.0, 17.6), n.ramp(n.noise(0.9, 2), 0.50, 0.56)), c, rgb(0xE2E0DC))
        c = kinds(name, "fair", {
            "tunic": ("suit", fabric, 0xCE9A34, 0x74401A, {"pattern": relief(holed, seed=4.6), "fold": 0.07}),
            "sleeve": ("suit", fabric, 0xDCDCDC, 0x8C98B4, {"pattern": relief(bandage, seed=6.3), "fold": 0.07}),
            "shorts": ("suit", fabric, 0x7E1C1A, 0x340C0C, {"pattern": relief(seed=8.0)}),
            "legging": ("suit", fabric, 0xA87448, 0x4A2620, {"pattern": relief(stains((0xE0D888, 1.0, 0.58), (0x5A2A2C, 1.2, 0.60)), seed=0.7)}),
            "wrap": ("suit", fabric, 0x6E1E1C, 0x2A0E10, {"pattern": relief(seed=2.4), "scale": 2.0}),
            "plate": ("trim", fabric, 0xA8A8AE, 0x3A3836, {"pattern": relief(dented, seed=4.1), "fold": 0.02, "weave": 0.0, "sheen": 0.7, "rough": 0.4}),
            "sash": ("suit", fabric, 0xC08A34, 0x5E3416, {"pattern": relief(seed=5.8), "fold": 0.08}),
            "cord": ("trim", leather, 0x7A5432, 0xBC946A, {"rough": 0.6}),
            "locks": locks("blonde"),
        }, eyes=0x4A5A3C, brow="blonde", value=0.62, crinkle=0.3)
        skin_ = figure(MAN)
        tunic = pleats(torso([(9.8, 2.88, 2.08, 0.16), (12.2, 2.78, 1.98, 0.16), (13.8, 2.48, 1.82, 0.13), (15.2, 2.26, 1.72, 0.08), (16.6, 2.26, 1.70, 0.03), (17.4, 2.38, 1.76, 0.02), (18.9, 2.70, 1.95, 0.05), (19.9, 2.50, 1.72, 0.10), (20.5, 1.90, 1.38, 0.15), (21.2, 1.24, 1.18, 0.15)]), 0.09, 8, 16.5, 11.5, 0.3)

        def body(m):
            trunk(m, skin_, c["skin"], 21.4)
            drape(m, tunic, lambda u: 21.0 - 0.7 * max(0, cos(math.radians(u))) ** 6, lambda u: ragged(11.3, 0.9, 11, 2.0)(u) + 0.3 * cos(math.radians(u)), c["tunic"], sides=44, rows=13)
            strap(m, tunic, [(u, 14.55 - 1.0 * sin(math.radians(u + 40))) for u in range(0, 361, 24)], 1.0, c["sash"], 0.06, 0.12, n=30, ends=False)
            strap(m, tunic, [(48, 14.3), (44, 12.8), (46, 11.2)], lambda t: 0.8 - 0.25 * t, c["shorts"], 0.18, 0.10, n=8)
            strap(m, tunic, [(u, 15.0) for u in range(0, 361, 24)], 0.26, c["cord"], 0.10, 0.12, n=36, ends=False)

        def legs(m):
            trousers(m, c["legging"], round_leg(0.82), end=0.95, shape=lambda s: crumple(0.045, 0.6 if s == "l" else 2.0))
            for s in "lr":
                m.on(s)
                thigh = around(LIMBS["thigh"][1], LIMBS["thigh"][2], lambda u, v: 1.36 - 0.10 * v)
                drape(m, thigh, 0.12, lambda u: 0.62 + 0.05 * sin(u / 9), c["shorts"], weight=lambda p, s=s: mix("hips", f"thigh_{s}", (13.4 - p.z) / 1.6), sides=20, rows=5, thick=0.14)
                shin = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 1.00 - 0.30 * v + 0.045 * sin(v * 50 + math.radians(u)))
                drape(m, shin, 0.22, 0.74, c["wrap"], weight=f"shin_{s}", sides=16, rows=9, thick=0.12)
                foot(m, s, c["skin"], 1.0)

        def helmet(m):
            h = Head(m, c, MAN)

            def lift(u, t):
                return lerp(-0.14, 0.20 + 0.06 * strands(u, t, 9), hairline(u, t, 0.78, 0.40, 0.13))
            h.hair(m, c["locks"], lift, 16, 30)
            fall = torso([(17.2, 0.85, 0.55, 1.95), (18.6, 1.25, 0.62, 1.78), (20.0, 1.50, 0.80, 1.35), (21.4, 1.36, 1.05, 0.80), (22.8, 1.24, 1.40, 0.42), (23.8, 1.18, 1.55, 0.36)])
            drape(m, pleats(fall, 0.06, 11, 23.5, 20.0), 23.7, lambda u: 17.6 + 1.6 * (abs(u - 180) / 96) ** 2 + 0.25 * sin(u / 6), c["locks"], weight=lambda p: mix("chest", "head", (p.z - 18.5) / 3.2), arc=(84, 276), sides=28, rows=9, thick=0.35)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.94, 0.93, shape=crumple(0.07, 0.9 if s == "l" else 2.3))
                if s == "r":
                    # A dented shoulder plate on a strap.
                    arm(m, s, c["plate"], 1.10, 0.30, rows=6, grow=lambda v: 0.10 * sin(pi * min(1, v / 0.3)))
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def patch_jacket(name):
    """sm3: cropped red hair, patched purple and grey jacket over a white
    shirt, cream breeches, blue leggings, and big cream cuffs over red gloves."""
    def build():
        def patched(n, c):
            d = Tailor(n, stains((0x8E8C88, 0.8, 0.56), (0xB87CA8, 1.2, 0.62), (0x3851EF, 1.4, 0.68))(n, c))
            front, back = d.facing("front"), d.facing("back")
            # Lilac over the wearer's left breast, blue below on the right.
            d.fill(d.both(front, n.ramp(d.x, 0.7, 0.8), n.ramp(d.z, 15.4, 15.5)), 0xA878B0, 0.6, 0.75)
            d.fill(d.both(front, n.ramp(d.x, -0.7, -0.8), n.ramp(d.z, 17.4, 17.3)), 0x4458B0, 0.4, 0.7)
            for a in ([(-2.6, 17.35), (-0.8, 17.35)], [(0.8, 15.45), (2.6, 15.45)], [(1.0, 18.6), (2.6, 17.4)]):
                d.seam(a, "front")
            studs(d, (1.0, 19.6), (1.35, 15.7), 8, front)
            d.seam([(0.0, 14.6), (2.1, 18.9)], "back", mirror=True)
            d.fill(d.both(back, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, 19.15)), 0.26, 0.23), n.ramp(d.out, 2.2, 2.15)), 0xB09038, 1.4)
            studs(d, (-2.1, 19.15), (2.1, 19.15), 9, back, 0xE0D0A0)
            return d.done()

        def armoured(n, c):
            d = Tailor(n, stains((0x8E8C88, 0.8, 0.56), (0xB87CA8, 1.2, 0.62), (0x3851EF, 1.4, 0.68))(n, c))
            q = d.oval(0.1, 18.9, 1.05, 1.15, d.y)
            out = n.ramp(d.out, 3.2, 3.35)
            d.fill(n.math("MULTIPLY", n.ramp(q, 1.0, 0.95), out), 0xB09038, 1.6, 0.85)
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), 1.0), out)
            studs(d, (-0.6, 18.2), (0.8, 18.2), 4, out, 0xE8DCB0, across=d.y)
            return d.done()

        def quilted(n, c):
            d = Tailor(n, stains((0xC8AC30, 1.0, 0.64))(n, c))
            # Hide pieces, riveted along their edges.
            d.seam([(0.2, 13.6), (1.5, 11.6), (2.6, 11.9)], "front", mirror=True)
            studs(d, (0.35, 13.2), (1.5, 11.35), 5, d.facing("front"), across=d.out)
            d.seam([(0.3, 13.8), (1.3, 11.9), (2.5, 12.3)], "back", mirror=True)
            studs(d, (0.4, 13.4), (1.3, 11.65), 5, d.facing("back"), across=d.out)
            return d.done()

        def crossed(n, c):
            d = Tailor(n, behind(n, c))
            for a in ([(0.9, 9.6), (2.3, 8.2), (0.9, 6.8), (2.3, 5.4)],):
                d.seam(a, "back", mirror=True, wide=0.07)
            d.seam([(0.1, 11.0), (0.1, 4.0)], "side", where=(1.95, 2.10))
            return d.done()
        def behind(n, c):
            y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
            blue = n.mix(n.ramp(n.noise(1.1, 3), 0.48, 0.58), rgb(0x3851EF), rgb(0x7890D8))
            return n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", y, n.math("MULTIPLY", n.noise(0.9, 3), 0.8)), 0.45, 0.75), 0.92), c, blue)
        c = kinds(name, "fair", {
            "jacket": ("suit", fabric, 0x6A5C70, 0x241A2C, {"pattern": relief(patched, 0.9, 0.85, seed=7.5), "fold": 0.08, "sheen": 0.45}),
            "arm": ("suit", fabric, 0x6A5C70, 0x241A2C, {"pattern": relief(armoured, 0.9, 0.85, seed=0.2), "fold": 0.08, "sheen": 0.45}),
            "metal": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "shirt": ("suit", fabric, 0xE2E0DE, 0x9C90A0, {"pattern": relief(seed=1.9), "fold": 0.07}),
            "breeches": ("suit", fabric, 0xD8C8AE, 0x7A7430, {"pattern": relief(quilted, seed=3.6), "fold": 0.08}),
            "legging": ("suit", fabric, 0x3C3840, 0x14101A, {"pattern": relief(crossed, seed=5.3)}),
            "cuff": ("suit", fabric, 0xDED6D8, 0xA88098, {"pattern": relief(seed=7.0), "fold": 0.05}),
            "gloves": ("grip", leather, 0x7E2420, 0xB45A40),
            "boots": cobbled(0x9A2C20, 0x380C0A),
            "toe": ("trim", leather, 0xC8902C, 0xF0C868, {"rough": 0.3}),
            "sole": ("dark", leather, 0x2A1412, 0x6A4A40),
            "locks": locks("red"),
        }, eyes=0x3A2E20, brow="red", value=0.52, crinkle=0.3)
        skin_ = figure(MAN)
        jacket = pleats(torso([(13.6, 2.46, 1.92, 0.12), (14.6, 2.36, 1.86, 0.08), (16.0, 2.40, 1.84, 0.04), (17.4, 2.58, 1.92, 0.02), (18.9, 2.88, 2.08, 0.05), (19.9, 2.68, 1.84, 0.10), (20.6, 2.00, 1.50, 0.16), (21.3, 1.36, 1.32, 0.15)]), 0.10, 7, 18.5, 14.5, 0.4)
        gap = lambda t: 24 + 14 * sin(pi * t)

        def body(m):
            trunk(m, skin_, c["shirt"], 21.4)
            blouse = lambda u, z, d=0.0: skin_(u, z, d + 0.20 + 0.06 * sin(8 * math.radians(u)))
            drape(m, blouse, 21.6, 14.3, c["shirt"], weight=lambda p: trunk_weight(p.z), arc=(-60, 60), sides=14, rows=8, thick=0.12)
            drape(m, jacket, 21.2, ragged(14.2, 0.5, 9, 0.4), c["jacket"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t), 360 - gap(t)), sides=32, rows=9)
            for s in "lr":
                m.on(s)
                drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.35, 18.0, c["jacket"], weight=lambda p: trunk_weight(p.z), arc=lambda t: (gap(t * 0.45) - 1, gap(t * 0.45) + lerp(28, 3, t ** 1.4)), sides=5, rows=7, thick=0.12)

        def legs(m):
            trousers(m, c["legging"], round_leg(0.84), end=0.72, rows=14, shape=lambda s: crumple(0.045, 0.6 if s == "l" else 2.0))
            wide = [(0.0, 1.30), (0.10, 1.48), (0.20, 1.50), (0.27, 1.34), (0.34, 0.98), (0.5, 0.96)]
            seat = torso([(z, rx + 0.16, ry + 0.14, cy) for z, rx, ry, cy in PELVIS])
            trousers(m, c["breeches"], round_leg(1.0, wide), seat, end=0.34, hollow=False, shape=lambda s: lambda t, a: 1 + 0.035 * sin(9 * a + t * 20), rows=10)
            for s in "lr":
                # Gathered hems, which stay on the thigh when the knee bends.
                m.on(s)
                drape(m, around(LIMBS["thigh"][1], LIMBS["thigh"][2], 1.10), 0.62, 0.74, c["breeches"], weight=f"thigh_{s}", sides=16, rows=2, thick=0.24)
                shoe(m, s, c["boots"], c["sole"], 2.9, 0.84, 1.15, 0.6, toe=c["toe"], heel=1)
                m.on(s)
                shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(0, 1.12), (0.4, 1.08), (0.75, 0.90), (1.1, 0.86)], v)[0])
                drape(m, shaft, lambda u: 0.32 - 0.05 * cos(math.radians(u)), 1.10, c["boots"], weight=f"shin_{s}", sides=16, rows=6)
                drape(m, lambda u, v, d=0.0: shaft(u, v, d + 0.12), lambda u: 0.30 - 0.05 * cos(math.radians(u)), 0.42, c["boots"], weight=f"shin_{s}", sides=18, rows=3, thick=0.14)
                for v in (0.60, 0.80):
                    drape(m, lambda u, w, d=0.0: shaft(u, w, d + 0.07), v, v + 0.07, c["sole"], weight=f"shin_{s}", sides=16, rows=2, thick=0.10)
                    m.on(s).rigid(f"shin_{s}")
                    m.ball(shaft(-70 if s == "r" else 70, v + 0.035, 0.16), (0.12, 0.20, 0.17), c["metal"], sides=8, rings=4)
                    m.on(s)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["locks"], lambda u, t: lerp(-0.14, 0.09 + 0.05 * strands(u, t, 13) + 0.08 * smoothstep(0.93, 1.0, t), hairline(u, t, 0.84, 0.52, 0.22)), 14, 28)

        def sleeve(s):
            def make(m):
                arm(m, s, c["arm"], 0.98, 0.80, shape=crumple(0.05, 0.9 if s == "l" else 2.3))
                arm(m, s, c["arm"], 1.12, 0.30, rows=8, grow=lambda v: 0.08 * sin(pi * min(1, v / 0.3)), shape=crumple(0.03))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], lambda u, v: 0.98 - 0.20 * v), 0.36, 1.0, c["cuff"], weight=f"forearm_{s}", sides=18, rows=5, thick=0.14)
                hand(m, s, c["gloves"], 1.0)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def green_hood(name):
    """sw1: green hood, gold patched bodice that leaves the shoulders bare,
    long green gloves, green trousers and bare feet."""
    def build():
        def laced(n, c):
            d = Tailor(n, stains((0xE0C49C, 0.9, 0.56), (0x8E5A3C, 1.2, 0.62))(n, c))
            front, back = d.facing("front"), d.facing("back")
            # A panel narrows from the bust to the waist, bound with cord.
            d.fill(d.both(front, n.ramp(n.math("SUBTRACT", d.out, n.math("MULTIPLY", n.math("SUBTRACT", d.z, 15.2), 0.24)), 0.0, -0.04), n.ramp(d.z, 15.2, 15.3)), 0x5A3420, -0.6, 0.85)
            d.seam([(0.0, 15.2), (0.98, 19.3)], "front", mirror=True, wide=0.07)
            for k in (1, -1):
                w = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.x, 0.7 * k)), pi * 1.2)))
                d.fill(d.both(front, n.ramp(w, 0.20, 0.10), n.ramp(n.math("SUBTRACT", d.out, n.math("MULTIPLY", n.math("SUBTRACT", d.z, 15.2), 0.24)), 0.0, -0.04), n.ramp(d.z, 15.5, 15.6)), 0xD8C49C, 1.0)
            d.seam([(1.75, 19.0), (1.35, 16.0), (1.7, 14.0)], "front", mirror=True)
            d.seam([(-2.0, 18.4), (0.0, 17.2), (2.0, 18.4)], "back")
            d.seam([(0.0, 17.2), (0.0, 14.0)], "back")
            studs(d, (-1.8, 18.0), (0.0, 16.9), 5, back)
            studs(d, (0.0, 16.9), (1.8, 18.0), 5, back)
            return d.done()

        def cargo(n, c):
            d = Tailor(n, leaf(n, c))
            pocket(d, d.y, 0.05, 10.3, 0.60, 0.80, n.ramp(d.out, 1.70, 1.90))
            d.seam([(0.1, 13.5), (0.05, 3.2)], "side", where=(1.85, 2.0))
            d.seam([(0.8, 8.4), (1.6, 8.1), (2.3, 8.4)], "front", mirror=True)
            d.seam([(0.8, 6.8), (1.6, 6.5), (2.3, 6.8)], "front", mirror=True)
            pocket(d, d.out, 1.2, 12.8, 0.50, 0.48, d.facing("back"))
            return d.done()

        def wound(n, c):
            d = Tailor(n, leaf(n, c))
            d.ribs(1.0, n.math("ADD", d.z, n.math("MULTIPLY", d.y, 0.4)), 1.7, 0.8, 0.5)
            return d.done()
        leaf = stains((0x4CBAA4, 1.0, 0.60), (0x1E6A7A, 1.2, 0.62), (0x86AE4E, 1.5, 0.66))
        c = kinds(name, "pale", {
            "hood": ("suit", fabric, 0x359A72, 0x0E4034, {"pattern": relief(stains((0x5CC4AC, 0.8, 0.55), (0x2A8294, 1.2, 0.62)), seed=8.7), "fold": 0.07}),
            "bodice": ("suit", fabric, 0xCE9E40, 0x6E4022, {"pattern": relief(laced, 0.9, 0.85, seed=1.4), "fold": 0.05, "sheen": 0.45}),
            "green": ("suit", fabric, 0x2F9A54, 0x0C3A30, {"pattern": relief(cargo, seed=3.1), "fold": 0.06}),
            "glove": ("suit", fabric, 0x2F9A54, 0x0C3A30, {"pattern": relief(wound, seed=4.8), "fold": 0.05}),
            "belt": ("suit", leather, 0x8A5A24, 0xD8A858, {"rough": 0.5}),
            "metal": ("trim", leather, 0x9A968E, 0xE8E4DC, {"rough": 0.3}),
            "hem": ("trim", fabric, 0xC89C30, 0x6E4A18, {"pattern": relief(seed=6.5)}),
        }, lips=0xB87468, eyes=0x3E6A50, brow="brown", value=0.55, crinkle=0.3)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        chest = lambda p: trunk_weight(p.z)
        hood = pleats(torso([(20.4, 1.60, 1.48, 0.16), (21.2, 1.26, 1.32, 0.20), (22.2, 1.28, 1.50, 0.28), (23.4, 1.32, 1.68, 0.24), (24.4, 1.26, 1.58, 0.20), (25.1, 1.10, 1.38, 0.22), (25.6, 0.80, 1.02, 0.26), (25.9, 0.42, 0.56, 0.30), (26.0, 0.16, 0.20, 0.32)]), 0.05, 9, 24.0, 20.5)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, pleats(lambda u, z, d=0.0: over(u, z, d + 0.13), 0.05, 8, 18.0, 14.5), lambda u: 19.45 + 0.25 * cos(math.radians(u) * 2), ragged(13.6, 0.5, 9, 0.7), c["bodice"], sides=38, rows=11, thick=0.12, weight=chest)

        def legs(m):
            trousers(m, c["green"], round_leg(0.84), torso([(z, rx * 0.95, ry, cy) for z, rx, ry, cy in PELVIS]), end=0.86, top=14.2, shape=lambda s: crumple(0.045, 0.6 if s == "l" else 2.0))
            # A belt hangs at a slant with a pouch and two rings.
            seat = torso([(z, rx + 0.10, ry + 0.12, cy) for z, rx, ry, cy in PELVIS])
            m.on("l")
            strap(m, seat, [(u, 13.85 + 0.32 * sin(math.radians(u - 30))) for u in range(0, 361, 24)], 0.50, c["belt"], 0.10, 0.12, weight=lambda p: trunk_weight(p.z), n=32, ends=False)
            m.on("l").rigid("hips")
            buckle(m, seat, 0, 13.7, 0.36, 0.32, c["metal"], c["belt"], 0.28)
            for u in (44, 62):
                at = seat(u, 13.15, 0.16)
                side = Vector((cos(math.radians(u)), sin(math.radians(u)), 0))
                m.tube([at + side * (0.24 * cos(a)) + Vector((0, 0, 0.30 * sin(a))) for a in (TAU * i / 10 for i in range(11))], 0.055, c["metal"], sides=5, caps=False)
            drape(m, lambda u, z, d=0.0: seat(u, z, d + 0.26), 13.75, 12.55, c["belt"], weight="hips", arc=(-52, -24), sides=5, rows=4, thick=0.24)
            for s in "lr":
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.82), 0.68, 0.76, c["hem"], weight=f"shin_{s}", sides=16, rows=2, thick=0.12)
                leg(m, s, c["skin"], 0.74, span=(0.62, 0.95), rows=7)
                foot(m, s, c["skin"], 0.88)

        def helmet(m):
            Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            face = lambda t: 46 + 6 * sin(pi * t) - 26 * smoothstep(0.72, 1.0, t)
            drape(m, hood, 26.0, 24.05, c["hood"], weight="head", sides=32, rows=9, thick=0.14)
            drape(m, hood, 24.2, 21.2, c["hood"], weight=lambda p: mix("neck", "head", (p.z - 21.4) / 0.9), arc=lambda t: (face(t), 360 - face(t)), sides=28, rows=7, thick=0.14)
            drape(m, lambda u, z, d=0.0: hood(u, z, d + 0.12), lambda u: 21.75 - 0.2 * cos(math.radians(u)), lambda u: 20.45 - 0.35 * cos(math.radians(u)), c["hood"], weight=lambda p: trunk_weight(min(21.6, p.z)), sides=32, rows=5, thick=0.2)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.66, 0.60, rows=12, hollow=False, slim=True, onto=skin_)
                m.on(s)
                at, size = arm_line(True)
                sweep(m, [(at(v), size(v) * 0.90, mix(f"upperarm_{s}", f"forearm_{s}", (v - 0.435) / 0.13)) for v in (lerp(0.24, 0.97, i / 16) for i in range(17))], c["glove"], shape=crumple(0.05, 0.8 if s == "l" else 2.2), hollow=True)
                drape(m, around(at(0), at(0.5), 0.74), 0.46, 0.56, c["hem"], weight=f"upperarm_{s}", sides=16, rows=2, thick=0.12)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def patchwork(name):
    """sw2: cropped fair hair, grey yoke on a loose patchwork smock with a torn
    hem, gold sleeves and stockings."""
    def build():
        def sewn(n, c):
            d = Tailor(n, quilt(n, c))
            front, back = d.facing("front"), d.facing("back")
            # The skirt wraps over itself, riveted along the edge.
            for side, a, b in (("front", (2.7, 13.9), (-1.9, 10.2)), ("back", (-2.7, 13.6), (2.0, 10.2))):
                d.seam([a, b], side, wide=0.075)
                studs(d, (a[0], a[1] - 0.35), (b[0], b[1] - 0.35), 8, d.facing(side))
            for z in (16.2, 14.3):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.z, n.math("MULTIPLY", n.math("SINE", d.x), 0.25)), z)), 1.0)
            for a in ((-1.2, 18.4, 16.2), (1.3, 16.2, 14.3), (-0.4, 16.2, 14.3)):
                d.seam([(a[0], a[1]), (a[0], a[2])], "front")
                d.seam([(-a[0], a[1]), (-a[0], a[2])], "back")
            torn(d, n.ramp(d.z, 11.4, 10.4), 1.2, 0.62)
            return d.done()

        def plated(n, c):
            d = Tailor(n, stains((0x9A9894, 1.0, 0.58))(n, c))
            d.seam([(0.0, 20.6), (0.0, 18.2)], "back")
            d.seam([(1.1, 20.4), (1.5, 18.2)], "front", mirror=True)
            d.scrolls(d.facing("front"), 0xA8A49C, 0.9, 0.5, 0.6, thin=0.02)
            return d.done()

        def ridden(n, c):
            d = Tailor(n, stains((0xE0D47C, 1.0, 0.62), (0x9A4A2C, 1.1, 0.64))(n, c))
            for z in (18.4, 15.4, 5.6, 3.9):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, z)), 1.0)
            studs(d, (0.1, 6.4), (0.1, 2.4), 6, n.ramp(d.out, 1.9, 2.05), across=d.y)
            return d.done()
        def quilt(n, c):
            z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
            return n.mix(n.ramp(n.math("ADD", z, n.math("MULTIPLY", n.noise(1.0, 3), 1.2)), 11.8, 10.9), stains((0xE2D888, 0.6, 0.56), (0x8E8A86, 0.8, 0.60), (0xC89C30, 1.0, 0.64), (0x8E3A2C, 0.8, 0.66))(n, c), rgb(0x8E3A2C))
        c = kinds(name, "fair", {
            "smock": ("suit", fabric, 0xB07850, 0x4A2420, {"pattern": relief(sewn, 0.9, 0.85, seed=8.2), "fold": 0.07}),
            "yoke": ("suit", fabric, 0x6A6664, 0x2A2424, {"pattern": relief(plated, 0.9, 0.85, seed=0.9), "fold": 0.04, "sheen": 0.45}),
            "gold": ("suit", fabric, 0xC8A42C, 0x7A3A1E, {"pattern": relief(ridden, 0.9, 0.85, seed=2.6), "fold": 0.06, "sheen": 0.45}),
            "knee": ("suit", fabric, 0xD2CEC8, 0x6E6664, {"pattern": relief(seed=4.3)}),
            "trim": ("suit", fabric, 0xD8CC90, 0x7A6A38, {"pattern": relief(seed=6.0), "fold": 0.02}),
            "badge": ("trim", leather, 0xA88430, 0xF0DC90, {"rough": 0.3}),
            "belt": ("dark", leather, 0x3A2A20, 0x8A6A4A),
            "stitch": ("dark", fabric, 0x2A2223, 0x0E0A0B, {"pattern": relief(seed=7.7), "scale": 2.0}),
            "shoes": cobbled(0xC4A02C, 0x6A3A10),
            "toe": ("dark", leather, 0x1C1718, 0x5A5250),
            "locks": locks("yellow"),
        }, eyes=0x4A4A30, brow="yellow", crinkle=0.3)
        skin_ = figure(WOMAN, 0.65)
        smock = pleats(torso([(7.6, 2.78, 2.10, 0.18), (9.5, 3.02, 2.28, 0.16), (12.0, 3.04, 2.40, 0.12), (14.0, 2.86, 2.32, 0.06), (16.0, 2.58, 2.06, 0.00), (17.6, 2.46, 2.10, 0.0), (18.9, 2.42, 2.12, 0.0), (19.9, 2.26, 1.62, 0.08), (20.5, 1.76, 1.24, 0.15), (21.1, 1.08, 1.02, 0.16)]), 0.09, 8, 17.0, 11.0, 0.3)
        weight = lambda p: hang(p, 0.9, 2.2)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, smock, 20.6, lambda u: ragged(9.3, 0.8, 12, 1.2)(u), c["smock"], weight=weight, sides=48, rows=13)
            yoke = lambda u, z, d=0.0: smock(u, z, d + 0.14)
            low = lambda u: 18.5 + 0.35 * cos(math.radians(u) * 2)
            drape(m, yoke, 20.95, low, c["yoke"], weight=lambda p: trunk_weight(p.z), sides=34, rows=5, thick=0.12)
            strap(m, yoke, [(u, low(u) + 0.05) for u in range(0, 361, 20)], 0.42, c["trim"], 0.05, 0.10, n=36, ends=False)
            strap(m, smock, [(-52, 18.4), (-44, 16.6), (-30, 14.8)], 0.55, c["trim"], 0.08, 0.10, n=9)
            strap(m, smock, [(u, 14.55 + 0.35 * sin(math.radians(u + 70))) for u in range(0, 361, 24)], 0.36, c["belt"], 0.08, 0.12, n=32, ends=False)
            m.on("l").rigid("chest")
            jewel(m, yoke, 24, 19.5, 0.26, 0.26, c["badge"], c["belt"], 0.06)
            buckle(m, smock, -30, 14.75, 0.42, 0.34, c["badge"], c["belt"], 0.22)
            # A sewn-on patch over the hip and a pocket.
            for u, z in ((38, 13.4), (205, 14.2)):
                drape(m, lambda a, h, d=0.0: smock(a, h, d + 0.09), z + 0.95, z - 0.95, c["knee"] if u < 90 else c["stitch"], weight=weight, arc=(u - 19, u + 19), sides=6, rows=5, thick=0.08)

        def legs(m):
            hips(m, c["gold"], 0.86)
            for s in "lr":
                leg(m, s, c["gold"], 0.86, shape=crumple(0.03, 0.7))
                m.on(s)
                knee = around((1.60, -0.10, 9.0), (1.66, 0.0, 6.6), lambda u, v: 0.96 - 0.10 * v)
                drape(m, knee, 0.0, 0.62, c["knee"], weight=lambda p, s=s: mix(f"shin_{s}", f"thigh_{s}", (p.z - 6.9) / 1.4), sides=16, rows=5, thick=0.12)
                shoe(m, s, c["shoes"], c["toe"], 2.6, 0.72, 0.95, 0.4, toe=c["toe"])

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 0.9, 22.0, bare=True)
            h.hair(m, c["locks"], lambda u, t: lerp(-0.12, 0.08 + 0.04 * strands(u, t, 12), hairline(u, t, 0.82, 0.52, 0.24)), 18, 34)

        def sleeve(s):
            def make(m):
                arm(m, s, c["gold"], 0.84, 0.93, shape=crumple(0.06, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.60, 0.97, rows=16, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.82)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def plum_suit(name):
    """sw3: dark red hair swept to one side, plum and black wrap jacket with a
    deep neck, patched dark trousers and bare feet."""
    def build():
        def worn(n, c):
            d = Tailor(n, plum(n, c))
            d.seam([(0.0, 20.6), (0.0, 12.6)], "back")
            d.seam([(-2.2, 18.7), (0.6, 18.2), (2.2, 18.9)], "back")
            d.seam([(1.5, 18.2), (1.15, 15.8), (1.6, 12.8)], "back", mirror=True)
            d.seam([(1.75, 18.0), (1.3, 15.6), (1.7, 12.8)], "front", mirror=True)
            studs(d, (-1.9, 13.3), (1.9, 13.3), 10, d.facing("back"))
            pocket(d, d.out, 1.45, 13.9, 0.50, 0.42, d.facing("front"))
            return d.done()

        def sleeved(n, c):
            d = Tailor(n, plum(n, c))
            for z in (18.3, 14.1):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, z)), 1.0)
            d.seam([(0.15, 19.5), (0.2, 13.0)], "side", where=(3.3, 3.5))
            studs(d, (-0.6, 13.75), (0.8, 13.75), 4, n.ramp(d.out, 3.6, 3.8), across=d.y)
            return d.done()

        def cargo(n, c):
            d = Tailor(n, stains((0x5E1616, 0.7, 0.56), (0x12402E, 1.0, 0.67))(n, c))
            pocket(d, d.y, 0.0, 10.0, 0.60, 0.85, n.ramp(d.out, 1.70, 1.90))
            d.seam([(0.1, 13.5), (0.05, 2.4)], "side", where=(1.85, 2.0))
            for z in (8.6, 6.4):
                d.seam([(0.8, z), (1.6, z - 0.25), (2.3, z)], "front", mirror=True)
            d.seam([(0.9, 7.6), (2.3, 6.9)], "back", mirror=True)
            torn(d, n.ramp(d.z, 5.2, 4.2), 1.3, 0.62, 0x6A4A40)
            return d.done()

        def gathered(n, c):
            d = Tailor(n, stains((0x8A3A80, 0.9, 0.55))(n, c))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.out, -0.7)), 9.0), n.math("MULTIPLY", n.noise(0.7, 2), 3.0)))
            d.dark(n.ramp(wave, -0.3, -0.95), 0.5)
            d.fill(n.ramp(wave, 0.4, 0.95), 0xC868B0, 1.0, 0.25)
            return d.done()
        plum = stains((0x661616, 0.7, 0.54), (0xA82E64, 1.1, 0.64), (0x8A3A80, 1.3, 0.67))
        c = kinds(name, "pale", {
            "jacket": ("suit", fabric, 0x2E1E26, 0x0C0608, {"pattern": relief(worn, 0.9, 0.85, seed=0.4), "fold": 0.06, "sheen": 0.35}),
            "sleeve": ("suit", fabric, 0x2E1E26, 0x0C0608, {"pattern": relief(sleeved, 0.9, 0.85, seed=2.1), "fold": 0.06, "sheen": 0.35}),
            "lapel": ("suit", fabric, 0x8A2E68, 0x34102A, {"pattern": relief(gathered, 0.9, 0.85, seed=3.8), "sheen": 0.5}),
            "trousers": ("suit", fabric, 0x2A2022, 0x0A0607, {"pattern": relief(cargo, seed=5.5), "fold": 0.07}),
            "sash": ("suit", fabric, 0x17120F, 0x050303, {"pattern": relief(seed=7.2), "sheen": 0.3}),
            "clasp": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "locks": locks("crimson"),
        }, lips=0x9A2A48, eyes=0x3A2A2A, brow="wine", crinkle=0.3)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        flare = torso([(12.0, 2.74, 2.00, 0.18), (13.3, 2.54, 1.90, 0.18), (14.6, 2.10, 1.62, 0.14), (15.8, 1.72, 1.32, 0.06)])
        jacket = pleats(lambda u, z, d=0.0: flare(u, z, d).lerp(over(u, z, d + 0.16), smoothstep(15.0, 16.4, z)), 0.05, 8, 15.0, 12.5)
        # Deep neck that closes at the waist.
        gap = lambda t: 34 * (1 - smoothstep(0.0, 0.46, t)) + 2
        chest = lambda p: trunk_weight(p.z)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, jacket, 20.95, lambda u: 12.5 + 0.35 * cos(math.radians(u) * 2), c["jacket"], arc=lambda t: (gap(t), 360 - gap(t)), sides=42, rows=13, thick=0.13)
            for s in "lr":
                m.on(s)
                drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.11), 21.05, 17.1, c["lapel"], weight=chest, arc=lambda t: (gap(t * 0.46) - 1, gap(t * 0.46) + lerp(26, 5, t ** 1.3)), sides=5, rows=9, thick=0.11)
            m.on("l")
            drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.15, 20.3, c["lapel"], weight=chest, arc=(56, 304), sides=20, rows=3, thick=0.11)
            band(m, jacket, 14.8, 15.6, c["sash"], 0.10, thick=0.18)
            m.on("l").rigid("spine")
            buckle(m, jacket, 6, 15.2, 0.44, 0.36, c["clasp"], c["sash"], 0.24)
            m.on("l")
            strap(m, jacket, [(u, 14.35 + 0.5 * sin(math.radians(u - 60))) for u in range(0, 361, 24)], 0.34, c["sash"], 0.14, 0.12, n=30, ends=False)
            buckle(m, jacket, 40, 14.18, 0.30, 0.26, c["clasp"], c["sash"], 0.30)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.88), end=0.94, shape=lambda s: crumple(0.045, 0.6 if s == "l" else 2.0))
            for s in "lr":
                foot(m, s, c["skin"], 0.88)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)

            def lift(u, t):
                # Fuller at the wearer's left, where it falls to the shoulder.
                left = 0.5 + 0.5 * sin(math.radians(u))
                return lerp(-0.13, 0.20 + 0.18 * left + 0.05 * strands(u, t, 9), hairline(u, t, 0.78, 0.40, 0.13))
            h.hair(m, c["locks"], lift, 18, 32)
            fall = torso([(20.0, 1.26, 0.85, 0.85), (21.2, 1.36, 1.15, 0.62), (22.6, 1.32, 1.50, 0.38), (23.8, 1.28, 1.55, 0.34)])
            drape(m, pleats(fall, 0.05, 12, 23.5, 21.0), 23.7, lambda u: 20.3 + 1.4 * smoothstep(160, 270, u), c["locks"], weight="head", arc=(84, 272), sides=26, rows=8, thick=0.26)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.82, 0.94, shape=crumple(0.05, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.60, 0.97, rows=16, hollow=False, wrist=0.385, slim=True)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


HIDDEN = "the features of the face"
USES = ["drapery_parts.py", "civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "lower-class-male": entry(scarf_man("lower-class-male"), ["AGENTTYPE_LOWER_CLASS_MALE"], [HIDDEN, "how the scarf is tied"]),
    "lower-class-male-1": entry(long_hair("lower-class-male-1"), ["AGENTTYPE_LOWER_CLASS_MALE_1"], [HIDDEN, "belt cord"]),
    "lower-class-male-2": entry(patch_jacket("lower-class-male-2"), ["AGENTTYPE_LOWER_CLASS_MALE_2"], [HIDDEN, "lapels of the jacket"]),
    "lower-class-female": entry(green_hood("lower-class-female"), ["AGENTTYPE_LOWER_CLASS_FEMALE"], [HIDDEN, "gold trim of the gloves"]),
    "lower-class-female-1": entry(patchwork("lower-class-female-1"), ["AGENTTYPE_LOWER_CLASS_FEMALE_1"], [HIDDEN, "sewn patches"]),
    "lower-class-female-2": entry(plum_suit("lower-class-female-2"), ["AGENTTYPE_LOWER_CLASS_FEMALE_2"], [HIDDEN, "clasp and lapels"]),
}
