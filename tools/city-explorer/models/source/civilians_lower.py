"""Lower class civilians: worn, patched and torn clothes with their belts and
straps. Only the eight-way unit sprites show them."""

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


def rivets(d, where, size=1.5, color=0xE8DCB0):
    """Rivets scattered over a hide."""
    n = d.n
    q = n.cells(size, jitter=0.45)
    d.dark(n.math("MULTIPLY", n.ramp(q, 0.26, 0.15), where), 0.8)
    d.fill(n.math("MULTIPLY", n.ramp(q, 0.12, 0.07), where), color, 2.0)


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


def ragged(base, deep, n, seed):
    """Torn hem round height base."""
    def hem(u):
        tooth = abs((u / 360 * n + 0.25 * sin(u / 25 + seed)) % 1 - 0.5) * 2
        return base + deep * (tooth ** 1.5 - 0.5) + 0.3 * deep * sin(u / 13 + seed)
    return hem


def dented(n, c):
    """Beaten iron with dents, scratches and bolts, for a shoulder or a knee."""
    d = Tailor(n, c)
    dent = n.noise(0.9, 1)
    d.dark(n.ramp(dent, 0.56, 0.70), 0.75)
    d.fill(n.ramp(dent, 0.60, 0.72), None, -1.5)
    d.fill(n.math("MULTIPLY", n.ramp(dent, 0.50, 0.54), n.ramp(dent, 0.58, 0.55)), 0xF4F2EE, 0.0, 0.6)
    scratch = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(1.0, 2, n.scaled((0.7, 0.7, 2.6)), 0.5, 1.2), 0.5))
    d.dark(n.ramp(scratch, 0.016, 0.004), 0.6)
    rivets(d, 1.0, 1.0, 0xD8D4CC)
    return d.done()


IRON = ("trim", fabric, 0x94949A, 0x2E2C2C, {"pattern": dented, "fold": 0.03, "weave": 0.0, "sheen": 0.8, "rough": 0.5, "value": 0.85, "crinkle": 0.0})
chest = lambda p: trunk_weight(p.z)


def scarf_man(name):
    """sm1: thick black hair, worn grey shirt with an olive collar, yellow
    lapels and iron shoulders, a strapped back, ochre sleeves, charcoal
    trousers with two belts and a red cloth, and brown boots."""
    def build():
        def jacket(n, c):
            d = Tailor(n, stains((0xE0DCD4, 0.9, 0.50), (0x3A3432, 1.2, 0.60), much=0.75)(n, c))
            front, back = d.facing("front"), d.facing("back")
            pocket(d, d.x, 0.0, 17.2, 0.80, 0.60, back)
            pocket(d, d.x, 0.0, 18.7, 0.62, 0.40, back)
            d.seam([(1.25, 19.6), (1.15, 15.2)], "back", mirror=True, wide=0.07)
            studs(d, (1.45, 19.4), (1.35, 15.4), 8, back, across=d.out)
            pocket(d, d.out, 1.75, 17.9, 0.50, 0.55, front)
            d.seam([(2.4, 19.3), (1.1, 16.9)], "front", mirror=True)
            studs(d, (-2.1, 19.5), (2.1, 19.5), 9, back)
            dirty(d, 17.5, 13.5)
            return d.done()

        def cargo(n, c):
            d = Tailor(n, stains((0x7C7872, 0.8, 0.58), (0x1A3A2C, 1.4, 0.68))(n, c))
            out = n.ramp(d.out, 1.75, 1.95)
            pocket(d, d.y, 0.0, 10.4, 0.66, 0.85, out)
            d.seam([(0.1, 13.5), (0.05, 2.0)], "side", where=(1.95, 2.10))
            d.seam([(0.7, 11.4), (1.5, 10.7), (2.3, 11.2)], "front", mirror=True)
            d.seam([(0.8, 6.3), (1.6, 5.9), (2.4, 6.4)], "front", mirror=True)
            d.seam([(0.75, 13.3), (1.6, 12.1), (2.2, 12.0)], "back", mirror=True)
            pocket(d, d.out, 1.25, 12.9, 0.55, 0.55, d.facing("back"))
            dirty(d, 6.0, 1.0)
            return d.done()

        def placket(n, c):
            d = Tailor(n, c)
            q = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", d.z, 1.1)), 0.5))
            d.fill(n.ramp(q, 0.13, 0.08), 0x1A160A, -1.5)
            return d.done()

        def strapped(n, c):
            d = Tailor(n, stains((0x7C9C44, 1.1, 0.56), (0xE0C49C, 1.2, 0.58))(n, c))
            for z in (16.4, 14.9, 13.4):
                q = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.z, n.math("MULTIPLY", d.y, 0.3)), z))
                d.dark(n.ramp(q, 0.30, 0.20), 0.6)
                d.fill(n.ramp(q, 0.20, 0.16), 0x2C2018, 1.6)
                d.fill(n.math("MULTIPLY", n.ramp(q, 0.14, 0.10), n.ramp(n.math("ABSOLUTE", d.y), 0.22, 0.16)), 0xB8B0A0, 1.0)
            return d.done()
        c = kinds(name, "pale", {
            "shirt": ("suit", fabric, 0x8E8A84, 0x2C2826, {"pattern": relief(jacket, 0.95, 0.75, seed=1.7), "fold": 0.08}),
            "under": ("suit", fabric, 0x17403C, 0x060C0B, {"pattern": relief(stains((0x5E7A3A, 1.0, 0.58)), 0.9, 0.7, 1.3, seed=3.4, hang=0.0)}),
            "collar": ("suit", fabric, 0x5C5A2A, 0x1C1A0C, {"pattern": relief(stains((0xA88A30, 1.4, 0.56), (0x1E4A3A, 1.5, 0.60)), seed=5.1), "fold": 0.08}),
            "sleeve": ("suit", fabric, 0xB08C3E, 0x4A3614, {"pattern": relief(strapped, 0.9, 0.75, 1.4, seed=6.8), "fold": 0.07}),
            "trousers": ("suit", fabric, 0x625D5A, 0x181312, {"pattern": relief(cargo, 0.92, 0.75, seed=8.5), "fold": 0.08, "sheen": 0.3}),
            "placket": ("suit", fabric, 0xC0B04C, 0x5A4E1C, {"pattern": relief(placket, seed=1.2), "fold": 0.03}),
            "iron": IRON,
            "buckle": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "rag": ("suit", fabric, 0x8A221E, 0x2A0A0A, {"pattern": relief(None, 0.95, 0.8, 1.0, seed=2.9), "fold": 0.08}),
            "belt": ("dark", leather, 0x1C1617, 0x5A5250),
            "red": ("paint", leather, 0x6A1A16, 0xB0483C, {"rough": 0.35}),
            "shoes": cobbled(0x9A5E24, 0x34180A),
            "sole": ("paint", leather, 0x4A1A12, 0x8A4A34),
            "locks": locks("black"),
        }, eyes=0x2E241C, brow="black", value=0.5, crinkle=0.3)
        skin_ = figure(MAN)
        shirt = pleats(torso([(14.6, 2.30, 1.80, 0.08), (15.6, 2.34, 1.80, 0.04), (17.4, 2.44, 1.80, 0.02), (18.9, 2.72, 1.98, 0.05), (19.9, 2.52, 1.74, 0.10), (20.5, 1.92, 1.40, 0.15), (21.2, 1.24, 1.20, 0.15)]), 0.09, 8, 18.5, 15.0, 0.4)
        collar = torso([(20.0, 2.25, 1.62, 0.10), (20.7, 1.66, 1.42, 0.14), (21.3, 1.30, 1.34, 0.18), (22.2, 1.46, 1.52, 0.26)])
        gap = lambda t: 27 - 20 * smoothstep(0.1, 0.8, t)
        seat = torso(PELVIS)

        def body(m):
            trunk(m, skin_, c["under"], 21.1)
            drape(m, shirt, 21.0, ragged(15.0, 0.5, 9, 1.0), c["shirt"], weight=chest, arc=lambda t: (gap(t), 360 - gap(t)), sides=36, rows=8)
            for s in "lr":
                m.on(s)
                slanted(m, shirt, lambda t: gap(t) + 7, lambda t: 7 - 2 * t, 20.4, 15.2, c["placket"], 0.10, sides=2, rows=8, thick=0.08)
            m.on("l")
            drape(m, collar, lambda u: 22.15 - 0.5 * abs(cos(math.radians(u) / 2)) ** 6, lambda u: 20.45 - 0.35 * cos(math.radians(u)), c["collar"], weight=lambda p: trunk_weight(min(21.4, p.z)), arc=(34, 326), sides=24, rows=5, thick=0.16)
            for a, b in ((140, 205), (220, 155)):
                strap(m, shirt, [(a, 20.3), ((a + b) / 2, 18.2), (b, 15.8)], 0.55, c["belt"], 0.22, 0.14, n=9)

        def legs(m):
            trousers(m, c["trousers"], round_leg(1.0, [(0.0, 1.24), (0.06, 1.38), (0.16, 1.40), (0.32, 1.24), (0.45, 1.06), (0.52, 1.02), (0.63, 1.10), (0.73, 1.06), (0.84, 1.0), (0.91, 0.94), (0.95, 0.80)]), end=0.95, shape=lambda s: crumple(0.055, 0.6 if s == "l" else 2.0))
            band(m, seat, 14.75, 15.15, c["red"], 0.12, thick=0.20, sides=20)
            strap(m, seat, [(u, 14.2 + 0.35 * sin(math.radians(u + 40))) for u in range(0, 361, 24)], 0.36, c["belt"], 0.16, 0.12, weight=chest, n=26, ends=False)
            buckle(m, seat, 6, 14.95, 0.40, 0.28, c["buckle"], c["red"], 0.32)
            buckle(m, seat, -20, 14.32, 0.30, 0.26, c["buckle"], c["belt"], 0.28)
            # The red cloth is wound over the hips and hangs down behind.
            drape(m, lambda u, z, d=0.0: seat(u, z, d + 0.20 + 0.05 * sin(z * 15 + math.radians(u) * 2)), lambda u: 14.6 - 0.5 * sin(math.radians(u + 30)), lambda u: 13.5 - 0.6 * sin(math.radians(u + 30)), c["rag"], weight=chest, arc=(-70, 62), sides=12, rows=6, thick=0.10)
            strap(m, seat, [(188, 15.0), (188, 13.6), (191, 11.9)], lambda t: 1.15 - 0.2 * t, c["rag"], 0.22, 0.10, weight=chest, n=7)
            pouch(m, seat, 78, 13.6, 17, 0.62, c["belt"], c["buckle"])
            pouch(m, seat, -84, 13.5, 15, 0.52, c["belt"], c["buckle"])
            for s in "lr":
                boots(m, s, c["shoes"], c["sole"], 0.74, 0.92, 0.78, 2.9, point=0.5, heel=1)

        def helmet(m):
            h = Head(m, c, MAN)

            def lift(u, t):
                back = 0.5 - 0.5 * cos(math.radians(u))
                return lerp(-0.14, 0.24 + 0.30 * back * smoothstep(0.3, 0.7, t) + 0.12 * strands(u, t, 7), hairline(u, t, 0.71 + 0.05 * sin(u / 5.0), 0.40, 0.14))
            h.hair(m, c["locks"], lift, 17, 34)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.90, 0.95, rows=18, shape=crumple(0.07, 0.9 if s == "l" else 2.3))
                arm(m, s, c["shirt"], 1.06, 0.40, rows=8, shape=crumple(0.04))
                if s == "r":
                    arm(m, s, c["iron"], 1.18, 0.27, rows=4)
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def long_hair(name):
    """sm2: long golden hair, a torn cream wrap over a bare chest, iron
    shoulders, bandaged arms, an ochre hip cloth over torn red shorts, dark red
    shin wraps and pale shoes."""
    value = 0.62

    def build():
        def shirt(n, c):
            d = Tailor(n, stains((0xF6F2E8, 0.8, 0.50), (0xC8A060, 1.2, 0.64))(n, c))
            for pts, side in (([(-2.2, 19.6), (-0.4, 18.0), (1.8, 16.6)], "front"), ([(2.1, 19.4), (0.4, 18.0), (-1.7, 16.8)], "back")):
                d.seam(pts, side, wide=0.08)
            dirty(d, 17.4, 14.5, 0.5)
            return d.done()

        def bandaged(d, light, deep):
            # Strips of linen round the forearm and one round the upper arm.
            n = d.n
            n_ = n.math("ADD", d.z, n.math("ADD", n.math("MULTIPLY", d.y, 0.45), n.math("MULTIPLY", n.noise(0.9, 2), 0.9)))
            here = n.math("MAXIMUM", d.both(n.ramp(d.z, 15.1, 14.9), n.ramp(n.noise(0.9, 2), 0.66, 0.60)), d.both(n.ramp(d.z, 17.0, 16.9), n.ramp(d.z, 16.1, 16.2)))
            wave = n.math("ABSOLUTE", n.math("SINE", n.math("MULTIPLY", n_, 1.9 * pi)))
            d.fill(here, n.mix(n.ramp(wave, 0.75, 0.1), rgb(0xD8D4CC), rgb(0x4A4238)), 1.0)
            d.fill(n.math("MULTIPLY", n.ramp(n.noise(0.8, 2), 0.50, 0.70), n.math("SUBTRACT", 1.0, here)), deep, 0.0, 0.5)
            d.fill(d.both(n.ramp(d.oval(0.1, 17.3, 0.8, 1.0, d.y), 1.0, 0.1), n.ramp(d.out, 3.3, 3.6)), tuple(min(1, q * 1.2) for q in light), 0.0, 0.5)

        def knees(d, light, deep):
            n, front = d.n, d.facing("front")
            for pts, wide, k in (([(1.0, 9.1), (1.6, 8.0), (2.2, 9.1)], 0.30, 0.8), ([(1.25, 7.6), (1.65, 7.2), (2.05, 7.6)], 0.26, 0.6), ([(1.9, 11.4), (1.75, 9.4)], 0.26, 0.6)):
                d.fill(n.math("MULTIPLY", n.ramp(d.path(pts, d.out), wide, 0.0), front), deep, 0.0, k)
            d.fill(n.math("MULTIPLY", n.ramp(n.noise(0.7, 2), 0.50, 0.68), 1.0), deep, 0.0, 0.5)

        def hipcloth(n, c):
            d = Tailor(n, stains((0xE8C878, 1.0, 0.56), (0x7A4018, 1.1, 0.60))(n, c))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.x, 0.42)), 6.5), n.math("MULTIPLY", n.noise(0.7, 2), 4.0)))
            d.dark(n.ramp(wave, -0.2, -0.95), 0.75)
            d.fill(n.ramp(wave, 0.5, 1.0), 0xF4DCA0, 1.2, 0.35)
            dirty(d, 12.5, 9.5, 0.5)
            return d.done()
        def wound(n, c):
            d = Tailor(n, c)
            d.ribs(1.0, n.math("ADD", d.z, n.math("ADD", n.math("MULTIPLY", d.y, 0.5), n.math("MULTIPLY", n.noise(0.8, 2), 0.9))), 1.5, 1.4, 0.85)
            return d.done()
        holes = lambda pattern, much, where=None, size=0.75: ripped(pattern, "fair", value, where, size, much)
        c = kinds(name, "fair", {
            "torso": ("skin", bare, "fair", muscles),
            "arm": ("skin", bare, "fair", bandaged),
            "leg": ("skin", bare, "fair", knees),
            "shirt": ("suit", fabric, 0xE4D8B4, 0x7A6444, {"pattern": holes(relief(shirt, 0.75, 0.6, 1.7, seed=4.6, hang=0.0), 0.545, None, 0.5), "fold": 0.08}),
            "iron": IRON,
            "shorts": ("suit", fabric, 0x6E1E18, 0x220808, {"pattern": holes(relief(None, 0.9, 0.7, seed=8.0), 0.60), "fold": 0.08}),
            "wrap": ("suit", fabric, 0x5E1C1C, 0x1A0708, {"pattern": holes(relief(wound, 0.8, 0.7, seed=2.4), 0.60, None, 1.0)}),
            "sash": ("suit", fabric, 0xC0842C, 0x4E280E, {"pattern": holes(relief(hipcloth, 0.85, 0.75, seed=5.8), 0.62, lambda d: d.n.ramp(d.z, 13.8, 12.6)), "fold": 0.08}),
            "cord": ("trim", leather, 0x4A2E1A, 0x9A7448, {"rough": 0.6}),
            "metal": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "shoes": cobbled(0xDCD4C4, 0x6A5E50, 0x8A8074, wound=True),
            "sole": ("trim", leather, 0x8A7E6C, 0xC8BCA8, {"rough": 0.7}),
            "locks": locks("blonde"),
        }, eyes=0x4A5A3C, brow="blonde", value=value, crinkle=0.3)
        skin_ = figure(MAN)
        cloth = pleats(lambda u, z, d=0.0: skin_(u, z, d + 0.15), 0.05, 7, 19.0, 16.5, 0.4)
        cone = pleats(torso([(9.0, 2.86, 2.10, 0.16), (11.5, 2.86, 2.02, 0.16), (13.4, 2.66, 1.86, 0.14), (14.6, 2.24, 1.70, 0.10), (15.4, 2.06, 1.58, 0.08)]), 0.08, 8, 14.0, 10.5, 0.3)

        def body(m):
            trunk(m, skin_, c["torso"], bare=True)
            neck = lambda u: 20.75 - 2.6 * max(0, cos(math.radians(u - 6))) ** 7
            drape(m, cloth, neck, lambda u: ragged(16.5, 1.2, 9, 2.0)(u) - 0.5 * sin(math.radians(u)), c["shirt"], weight=chest, sides=36, rows=7, thick=0.12)
            strap(m, cloth, [(-46, 20.2), (-18, 18.3), (22, 16.9), (62, 15.9)], 0.42, c["shirt"], 0.12, 0.10, n=12)
            m.on("l").rigid("chest")
            buckle(m, cloth, 10, 17.35, 0.32, 0.26, c["metal"], c["cord"], 0.20)
            strap(m, cloth, [(-60, 19.9), (-95, 18.4), (-140, 18.2), (-190, 19.6)], 0.34, c["cord"], 0.10, 0.10, n=10)

        def legs(m):
            hips(m, c["shorts"], 1.0)
            for s in "lr":
                leg(m, s, c["leg"], 0.92, span=(0.05, 0.95), rows=14)
                m.on(s)
                thigh = around(LIMBS["thigh"][1], LIMBS["thigh"][2], lambda u, v: 1.42 - 0.14 * v + 0.04 * sin(math.radians(u) * 6))
                drape(m, thigh, 0.02, lambda u, k=(0.0 if s == "l" else 2.0): 0.66 + 0.10 * sin(u / 9 + k) + 0.05 * sin(u / 4), c["shorts"], weight=lambda p, s=s: mix("hips", f"thigh_{s}", (13.4 - p.z) / 1.6), sides=22, rows=6, thick=0.12)
                shin = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 1.02 - 0.32 * v + 0.05 * sin(v * 44 + math.radians(u)))
                drape(m, shin, lambda u: 0.20 + 0.05 * sin(math.radians(u) * 2), 0.80, c["wrap"], weight=f"shin_{s}", sides=14, rows=7, thick=0.12)
                boots(m, s, c["shoes"], c["sole"], 0.76, 0.86, 0.72, 2.7, point=0.4)

            m.on("l")

            def hem(u):
                f, right = cos(math.radians(u)), max(0.0, cos(math.radians(u + 48)))
                return 13.7 - 3.4 * right ** 2 - 1.9 * max(0.0, -f) ** 0.7 + 0.22 * sin(u / 6)
            drape(m, cone, 15.1, hem, c["sash"], weight=lambda p: hang(p, 0.9, 1.6), sides=34, rows=6, thick=0.12)
            strap(m, cone, [(u, 14.75 - 0.25 * sin(math.radians(u + 40))) for u in range(0, 361, 24)], 0.62, c["sash"], 0.12, 0.12, weight=chest, n=26, ends=False)
            strap(m, cone, [(u, 14.35 - 0.2 * sin(math.radians(u + 40))) for u in range(0, 361, 24)], 0.22, c["cord"], 0.20, 0.10, weight=chest, n=26, ends=False)
            strap(m, cone, [(40, 14.9), (38, 12.8), (41, 11.0)], lambda t: 0.95 - 0.2 * t, c["shorts"], 0.22, 0.10, weight=lambda p: hang(p, 0.9, 1.6), n=8)

        def helmet(m):
            h = Head(m, c, MAN, bare=True)
            h.hair(m, c["locks"], lambda u, t: lerp(-0.14, 0.19 + 0.09 * strands(u, t, 9), hairline(u, t, 0.77 + 0.05 * sin(u / 7.0 + 1), 0.40, 0.13)), 15, 30)
            fall = torso([(17.2, 0.85, 0.55, 1.95), (18.6, 1.20, 0.62, 1.78), (20.0, 1.42, 0.80, 1.35), (21.4, 1.32, 1.05, 0.80), (22.8, 1.24, 1.40, 0.42), (23.8, 1.16, 1.50, 0.36), (24.6, 0.92, 1.16, 0.36)])
            drape(m, pleats(fall, 0.09, 9, 23.5, 20.0, 0.4), 24.5, lambda u: 18.0 + 1.6 * (abs(u - 180) / 96) ** 2 + 0.5 * abs(sin(u / 11)), c["locks"], weight=lambda p: mix("chest", "head", (p.z - 18.5) / 3.2), arc=(84, 276), sides=26, rows=7, thick=0.30)

        def sleeve(s):
            def make(m):
                arm(m, s, c["arm"], 0.94, 0.97, rows=18, hollow=False, wrist=0.42)
                arm(m, s, c["iron"], 1.13, 0.34, rows=6, grow=lambda v: 0.05 * sin(pi * min(1, v / 0.34)))
                if s == "l":
                    arm(m, s, c["shirt"], 1.02, 0.42, rows=6, shape=crumple(0.05))
                hand(m, s, c["skin"], 0.95)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def patch_jacket(name):
    """sm3: cropped red hair, a bulky patched purple leather jacket with a high
    collar and studded shoulders over a white shirt, hide flaps at the hips,
    wide black and blue trousers, pale cuffs, and heavy red boots with orange
    toes."""
    def build():
        cloth = stains((0x8E8C88, 0.8, 0.58), (0xA06C9C, 1.2, 0.62), (0x3A4CC0, 1.4, 0.68))

        def patched(n, c):
            d = Tailor(n, cloth(n, c))
            front, back = d.facing("front"), d.facing("back")
            # Lilac hide over the wearer's left breast, blue below on the right.
            left = d.both(front, n.ramp(d.x, 0.5, 0.6), n.ramp(d.z, 15.4, 15.5))
            d.fill(left, 0xA878B8, 0.6, 0.85)
            rivets(d, left, 1.6, 0x2A1A30)
            d.fill(d.both(front, n.ramp(d.x, -0.5, -0.6), n.ramp(d.z, 17.4, 17.3)), 0x3E50A8, 0.4, 0.8)
            for a in ([(-2.8, 17.35), (-0.8, 17.35)], [(0.8, 15.45), (2.8, 15.45)], [(1.0, 18.6), (2.6, 17.4)], [(-2.4, 16.8), (-1.0, 15.0)]):
                d.seam(a, "front", wide=0.07)
            d.seam([(0.0, 14.6), (2.1, 18.9)], "back", mirror=True, wide=0.07)
            d.seam([(2.0, 18.9), (1.7, 14.4)], "back", mirror=True)
            d.fill(d.both(back, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, 19.15)), 0.30, 0.27), n.ramp(d.out, 2.2, 2.15)), 0xB09038, 1.6)
            studs(d, (-2.1, 19.15), (2.1, 19.15), 9, back, 0xF0E0B0)
            dirty(d, 17.0, 13.0)
            return d.done()

        def armoured(n, c):
            d = Tailor(n, cloth(n, c))
            for z in (17.0, 15.4):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.z, n.math("MULTIPLY", d.y, 0.4)), z)), 1.0, wide=0.07)
            q = d.oval(0.1, 16.3, 0.62, 0.70, d.y)
            out = n.ramp(d.out, 3.2, 3.35)
            d.fill(n.math("MULTIPLY", n.ramp(q, 1.0, 0.95), out), 0x4456B0, 1.2, 0.85)
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 0.6)), 0.7), out)
            return d.done()

        def lilac(n, c):
            d = Tailor(n, c)
            rivets(d, 1.0, 1.7, 0xD8D0C8)
            d.fill(n.ramp(d.z, 19.75, 19.85), 0xB09038, 1.2, 0.9)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, 19.75)), 1.0, wide=0.07)
            return d.done()

        def hide(n, c):
            d = Tailor(n, stains((0xF0E8D8, 0.8, 0.52), (0x9A7420, 1.0, 0.62), much=0.8)(n, c))
            rivets(d, 1.0, 1.35, 0x2E2010)
            d.scrolls(1.0, 0x5A4418, 0.9, 0.5, 1.6, thin=0.02)
            return d.done()

        def crossed(n, c):
            d = Tailor(n, behind(n, c))
            front = d.facing("front")
            d.seam([(0.9, 11.6), (2.3, 9.2), (0.9, 7.8), (2.3, 5.4)], "back", mirror=True, wide=0.09)
            d.seam([(2.3, 11.0), (0.9, 9.0), (2.3, 7.0)], "back", mirror=True, wide=0.07)
            d.seam([(0.1, 13.0), (0.1, 4.0)], "side", where=(1.95, 2.10))
            q = d.oval(-1.65, 9.9, 0.55, 0.85, d.x)
            patch = n.math("MULTIPLY", n.ramp(q, 1.0, 0.94), front)
            d.fill(patch, 0xB08C34, 1.4, 0.9)
            rivets(d, patch, 2.2, 0xF0E0B0)
            d.seam_at(n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), 0.7), front, wide=0.07)
            pocket(d, d.x, 1.65, 10.4, 0.55, 0.70, front)
            return d.done()

        def behind(n, c):
            y = n.new("SeparateXYZ", {0: n.pos}).outputs[1]
            blue = n.mix(n.ramp(n.noise(1.1, 3), 0.48, 0.58), rgb(0x2C44C8), rgb(0x7890E0))
            return n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", y, n.math("MULTIPLY", n.noise(0.9, 3), 0.8)), 0.45, 0.75), 0.88), c, blue)

        def cuffed(n, c):
            d = Tailor(n, c)
            studs(d, (-0.7, 14.1), (0.9, 14.1), 4, n.ramp(d.out, 3.6, 3.8), 0x8A6420, across=d.y)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, 14.4)), 1.0)
            return d.done()
        c = kinds(name, "fair", {
            "jacket": ("suit", fabric, 0x5A4668, 0x160E1C, {"pattern": relief(patched, 0.95, 0.85, seed=7.5), "fold": 0.08, "sheen": 0.45}),
            "arm": ("suit", fabric, 0x5A4668, 0x160E1C, {"pattern": relief(armoured, 0.95, 0.85, 1.4, seed=0.2, hang=0.0), "fold": 0.08, "sheen": 0.45}),
            "plate": ("suit", fabric, 0xA070B0, 0x3A2044, {"pattern": relief(lilac, 0.85, 0.85, seed=3.3), "fold": 0.05, "sheen": 0.5}),
            "metal": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "shirt": ("suit", fabric, 0xD8D4D0, 0x6A5E70, {"pattern": relief(None, 0.9, 0.6, 1.4, seed=1.9), "fold": 0.08}),
            "hide": ("suit", fabric, 0xD0B878, 0x5A4418, {"pattern": relief(hide, 0.85, 0.75, 1.2, seed=3.6), "fold": 0.07}),
            "trousers": ("suit", fabric, 0x343038, 0x0C0810, {"pattern": relief(crossed, 0.9, 0.75, seed=5.3), "fold": 0.08, "sheen": 0.3}),
            "cuff": ("suit", fabric, 0xD0C4CC, 0x7A5A72, {"pattern": relief(cuffed, 0.9, 0.7, 1.2, seed=7.0), "fold": 0.06}),
            "gloves": ("grip", leather, 0x5E1E18, 0xA04A34),
            "boots": cobbled(0x9A2E1A, 0x2C0806),
            "toe": cobbled(0xD07A22, 0x5A2408),
            "belt": ("dark", leather, 0x2A1412, 0x6A4A40),
            "locks": locks("red"),
        }, eyes=0x3A2E20, brow="red", value=0.52, crinkle=0.3)
        skin_ = figure(MAN)
        jacket = pleats(torso([(13.6, 2.90, 2.32, 0.12), (14.6, 2.80, 2.22, 0.08), (15.6, 3.02, 2.36, 0.04), (17.4, 3.10, 2.38, 0.02), (18.9, 3.20, 2.40, 0.05), (19.9, 2.86, 2.06, 0.10), (20.6, 2.10, 1.62, 0.16), (21.3, 1.42, 1.38, 0.15)]), 0.13, 7, 18.5, 14.5, 0.4)
        collar = torso([(20.2, 2.32, 1.80, 0.12), (20.8, 1.84, 1.62, 0.16), (21.4, 1.52, 1.50, 0.20), (22.4, 1.86, 1.86, 0.30)])
        gap = lambda t: 19 + 11 * sin(pi * t)
        seat = torso([(11.0, 3.40, 2.62, 0.12), (12.4, 3.26, 2.50, 0.12), (13.6, 3.06, 2.38, 0.12), (14.6, 2.82, 2.24, 0.10)])
        baggy = [(0.0, 1.30), (0.06, 1.50), (0.16, 1.66), (0.32, 1.64), (0.45, 1.52), (0.52, 1.50), (0.60, 1.56), (0.68, 1.46), (0.76, 1.16), (1.0, 1.0)]

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            blouse = lambda u, z, d=0.0: skin_(u, z, d + 0.18 + 0.30 * smoothstep(20.0, 18.0, z) + 0.05 * sin(8 * math.radians(u)))
            drape(m, blouse, lambda u: 20.9 - 2.3 * max(0, cos(math.radians(u))) ** 9, 14.3, c["shirt"], weight=chest, arc=(-60, 60), sides=16, rows=7, thick=0.12)
            drape(m, jacket, 21.2, ragged(14.3, 0.5, 9, 0.4), c["jacket"], weight=chest, arc=lambda t: (gap(t), 360 - gap(t)), sides=30, rows=8)
            for s in "lr":
                m.on(s)
                drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.12), 21.0, 17.6, c["plate"], weight=chest, arc=lambda t: (gap(t * 0.45) - 1, gap(t * 0.45) + lerp(30, 3, t ** 1.4)), sides=4, rows=6, thick=0.12)
            m.on("l")
            drape(m, collar, lambda u: 22.35 - 0.7 * abs(cos(math.radians(u) / 2)) ** 6, 20.5, c["jacket"], weight=lambda p: trunk_weight(min(21.4, p.z)), arc=(38, 322), sides=22, rows=4, thick=0.18)

        def legs(m):
            trousers(m, c["trousers"], round_leg(1.0, baggy), end=0.74, rows=14, shape=lambda s: crumple(0.075, 0.6 if s == "l" else 2.0))
            sway = lambda p: hang(p, 0.9, 1.4)
            for a, b, low in ((-66, -3, 11.9), (3, 66, 11.7), (112, 176, 11.8), (184, 248, 12.0)):
                drape(m, seat, 14.4, lambda u, a=a, b=b, low=low: low + 1.5 * abs((u - a) / (b - a) - 0.45) ** 1.3 + 0.10 * sin(u / 4), c["hide"], weight=sway, arc=(a, b), sides=8, rows=5, thick=0.16)
            strap(m, seat, [(u, 14.3 + 0.2 * sin(math.radians(u))) for u in range(0, 361, 24)], 0.46, c["belt"], 0.10, 0.12, weight=chest, n=26, ends=False)
            buckle(m, seat, 2, 14.3, 0.44, 0.34, c["metal"], c["belt"], 0.26)
            pouch(m, seat, 90, 13.3, 14, 0.55, c["belt"], c["metal"])
            for s in "lr":
                shoe(m, s, c["boots"], c["belt"], 3.0, 1.0, 1.2, 0.5, toe=c["toe"], heel=1, ankle=False)
                m.on(s)
                shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(0, 1.36), (0.4, 1.34), (0.75, 1.16), (1.1, 1.06)], v)[0] + 0.03 * sin(v * 30 + math.radians(u)))
                drape(m, shaft, lambda u: 0.32 - 0.05 * cos(math.radians(u)), 1.18, c["boots"], weight=lambda p, s=s: mix(f"shin_{s}", f"foot_{s}", (2.3 - p.z) / 1.2), sides=16, rows=7)
                for v in (0.42, 0.64, 0.86):
                    drape(m, lambda u, w, d=0.0: shaft(u, w, d + 0.08), v, v + 0.075, c["belt"], weight=f"shin_{s}", sides=14, rows=2, thick=0.10)
                    m.on(s).rigid(f"shin_{s}")
                    m.ball(shaft(-40 if s == "r" else 40, v + 0.035, 0.12), (0.20, 0.12, 0.17), c["metal"], sides=8, rings=4)
                    m.on(s)

        def helmet(m):
            h = Head(m, c, MAN, bare=True)
            h.hair(m, c["locks"], lambda u, t: lerp(-0.14, 0.08 + 0.06 * strands(u, t, 13) + 0.05 * smoothstep(0.93, 1.0, t), hairline(u, t, 0.84, 0.52, 0.22)), 14, 28)

        def sleeve(s):
            def make(m):
                arm(m, s, c["arm"], 1.18, 0.80, rows=17, shape=crumple(0.08, 0.9 if s == "l" else 2.3), grow=lambda v: 0.24 * smoothstep(0.25, 0.5, v))
                arm(m, s, c["plate"], 1.32, 0.29, rows=5, grow=lambda v: 0.08 * sin(pi * min(1, v / 0.3)))
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], lambda u, v: 1.28 - 0.30 * v), 0.36, 0.98, c["cuff"], weight=f"forearm_{s}", sides=16, rows=5, thick=0.14)
                hand(m, s, c["gloves"], 1.0)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def boot_look():
    return cobbled(0xDCCFBC, 0x6A5A4A, 0x8A7C6C, wound=True)


def green_scarf(name):
    """sw1: long teal hair in a green scarf, a laced gold leather bodice that
    leaves the shoulders bare, long green gloves, green trousers with two belts
    and a hip cloth, and pale boots."""
    def build():
        def laced(n, c):
            d = Tailor(n, stains((0xE8C890, 0.9, 0.56), (0x7A4620, 1.2, 0.60))(n, c))
            back = d.facing("back")
            d.seam([(1.75, 19.0), (1.30, 16.0), (1.7, 14.0)], "front", mirror=True, wide=0.07)
            d.seam([(0.95, 18.2), (0.75, 15.6)], "front", mirror=True)
            d.seam([(-2.0, 18.4), (0.0, 17.2), (2.0, 18.4)], "back", wide=0.07)
            d.seam([(0.0, 17.2), (0.0, 14.0)], "back", wide=0.07)
            d.seam([(1.5, 17.6), (1.1, 14.2)], "back", mirror=True)
            studs(d, (-1.8, 18.0), (0.0, 16.9), 5, back)
            studs(d, (0.0, 16.9), (1.8, 18.0), 5, back)
            dirty(d, 15.5, 12.5, 0.5)
            return d.done()

        def cargo(n, c):
            d = Tailor(n, leaf(n, c))
            pocket(d, d.y, 0.05, 10.0, 0.64, 0.85, n.ramp(d.out, 1.70, 1.90))
            d.seam([(0.1, 13.5), (0.05, 3.2)], "side", where=(1.85, 2.0), wide=0.07)
            d.seam([(0.8, 8.4), (1.6, 8.1), (2.3, 8.4)], "front", mirror=True)
            d.seam([(0.8, 6.8), (1.6, 6.5), (2.3, 6.8)], "front", mirror=True)
            pocket(d, d.out, 1.2, 12.8, 0.50, 0.48, d.facing("back"))
            dirty(d, 7.0, 2.0)
            return d.done()

        def wound(n, c):
            d = Tailor(n, n.mix(n.ramp(n.noise(0.7, 3), 0.50, 0.62), leaf(n, c), rgb(0x3A3440)))
            d.ribs(1.0, n.math("ADD", d.z, n.math("ADD", n.math("MULTIPLY", d.y, 0.45), n.math("MULTIPLY", n.noise(0.8, 2), 0.8))), 1.5, 1.3, 0.8)
            return d.done()

        def rolled(n, c):
            d = Tailor(n, stains((0x5CC4AC, 0.8, 0.56), (0x1E5A50, 1.2, 0.60))(n, c))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.out, 0.45)), 11.0), n.math("MULTIPLY", n.noise(0.6, 2), 3.0)))
            d.dark(n.ramp(wave, -0.1, -0.95), 0.8)
            d.fill(n.ramp(wave, 0.4, 1.0), 0x9AE0C0, 1.5, 0.4)
            return d.done()

        def hipcloth(n, c):
            d = Tailor(n, leaf(n, c))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ARCTAN2", n.math("SUBTRACT", d.z, 14.4), n.math("SUBTRACT", d.x, 0.6)), 17.0), n.math("MULTIPLY", n.noise(0.5, 2), 4.0)))
            d.dark(n.ramp(wave, 0.0, -0.95), 0.8)
            d.fill(n.ramp(wave, 0.4, 1.0), 0x7AD49A, 1.5, 0.4)
            return d.done()
        leaf = stains((0x3E9E84, 1.0, 0.60), (0x16505A, 1.2, 0.62), (0x7C9A44, 1.5, 0.66))
        c = kinds(name, "pale", {
            "scarf": ("suit", fabric, 0x2A8A60, 0x08281E, {"pattern": relief(rolled, 0.5, 0.4, seed=8.7), "fold": 0.08}),
            "bodice": ("suit", fabric, 0xC08A2C, 0x502A10, {"pattern": relief(laced, 0.92, 0.95, 1.5, seed=1.4), "fold": 0.06, "sheen": 0.6}),
            "green": ("suit", fabric, 0x1E7440, 0x06201A, {"pattern": relief(cargo, 0.92, 0.75, seed=3.1), "fold": 0.08}),
            "cloth": ("suit", fabric, 0x268A50, 0x08281E, {"pattern": relief(hipcloth, 0.4, 0.4, seed=5.2), "fold": 0.08}),
            "glove": ("suit", fabric, 0x237C48, 0x08261E, {"pattern": relief(wound, 0.8, 0.7, 1.3, seed=4.8), "fold": 0.06}),
            "belt": ("suit", leather, 0x7A4A1A, 0xC89448, {"rough": 0.42}),
            "dark": ("dark", leather, 0x2A1C12, 0x7A5A3A),
            "cord": ("trim", leather, 0xC8B48C, 0xF0E4C8, {"rough": 0.6}),
            "metal": ("trim", leather, 0x9A968E, 0xE8E4DC, {"rough": 0.3}),
            "hem": ("trim", fabric, 0xB88C2C, 0x5A3812, {"pattern": relief(seed=6.5)}),
            "shoes": boot_look(),
            "sole": ("trim", leather, 0x8A7E6C, 0xC8BCA8, {"rough": 0.7}),
            "locks": locks("teal"),
        }, lips=0xB87468, eyes=0x3E6A50, brow="brown", value=0.55, crinkle=0.3)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        hug = pleats(lambda u, z, d=0.0: over(u, z, d + 0.13), 0.05, 8, 18.0, 14.5)
        gap = lambda t: lerp(17, 2, smoothstep(0.0, 0.72, t))
        wrap_ = torso([(19.9, 1.80, 1.36, 0.02), (20.5, 1.62, 1.44, 0.06), (21.1, 1.22, 1.30, 0.12), (21.8, 0.92, 1.08, 0.12)])

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, hug, lambda u: 19.45 + 0.25 * cos(math.radians(u) * 2), ragged(13.6, 0.5, 9, 0.7), c["bodice"], sides=36, rows=10, thick=0.12, weight=chest, arc=lambda t: (gap(t), 360 - gap(t)))
            for z in (18.9, 18.0, 17.1):
                a = gap((19.6 - z) / 6.0) + 4
                for k in (1, -1):
                    strap(m, over, [(-a * k, z), (0, z - 0.32), (a * k * 0.9, z - 0.64)], 0.09, c["cord"], 0.24, 0.06, n=4, ends=False)
            roll = lambda u, z, d=0.0: wrap_(u, z, d + 0.10 * sin(z * 9 + 1.6 * sin(math.radians(u) + 0.6)))
            drape(m, roll, lambda u: 21.65 - 0.45 * cos(math.radians(u)), lambda u: 20.55 - 0.65 * cos(math.radians(u)), c["scarf"], weight=lambda p: trunk_weight(min(21.6, p.z)), sides=26, rows=8, thick=0.22)

        def legs(m):
            trousers(m, c["green"], round_leg(0.90), torso([(z, rx * 0.95, ry, cy) for z, rx, ry, cy in PELVIS]), end=0.80, top=14.2, shape=lambda s: crumple(0.06, 0.6 if s == "l" else 2.0))
            seat = torso([(z, rx + 0.10, ry + 0.12, cy) for z, rx, ry, cy in PELVIS])
            for k, z, wide, mat in ((-30, 13.85, 0.50, "belt"), (150, 13.75, 0.28, "dark")):
                strap(m, seat, [(u, z + 0.36 * sin(math.radians(u + k))) for u in range(0, 361, 24)], wide, c[mat], 0.10 if k < 0 else 0.20, 0.12, weight=chest, n=26, ends=False)
            m.on("l").rigid("hips")
            buckle(m, seat, 0, 13.68, 0.38, 0.34, c["metal"], c["belt"], 0.30)
            for u in (40, 60):
                at = seat(u, 13.0, 0.20)
                side = Vector((cos(math.radians(u)), sin(math.radians(u)), 0))
                m.tube([at + side * (0.28 * cos(a)) + Vector((0, 0, 0.34 * sin(a))) for a in (TAU * i / 10 for i in range(11))], 0.06, c["metal"], sides=5, caps=False)
            pouch(m, seat, 92, 12.9, 16, 0.60, c["belt"], c["metal"])
            pouch(m, seat, 150, 13.1, 14, 0.42, c["dark"], c["metal"])
            # A cloth is tucked into the belt over the right hip.
            cone = torso([(9.5, 2.86, 1.90, 0.10), (12.0, 2.74, 1.72, 0.10), (13.6, 2.52, 1.66, 0.12), (14.2, 2.30, 1.62, 0.12)])
            drape(m, pleats(cone, 0.10, 11, 14.0, 11.0), lambda u: 13.9 + 0.2 * sin(math.radians(u)), lambda u: 11.0 + 2.3 * abs((u + 62) / 58) ** 1.6, c["cloth"], weight=lambda p: hang(p, 0.95, 1.2), arc=(-120, -4), sides=16, rows=6, thick=0.10)
            for s in "lr":
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.88), 0.55, 0.63, c["hem"], weight=f"shin_{s}", sides=14, rows=2, thick=0.12)
                boots(m, s, c["shoes"], c["sole"], 0.60, 0.72, 0.66, 2.5, point=0.35)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            # Swept across the brow, then straight down into the scarf.
            h.hair(m, c["locks"], lambda u, t: lerp(-0.13, 0.17 + 0.05 * strands(u, t, 9) + 0.06 * smoothstep(0.85, 1.0, t), hairline(u, t, 0.74 + 0.07 * sin(math.radians(u) * 1.0 + 0.6), 0.42, 0.13)), 17, 32)
            fall = torso([(20.4, 1.30, 0.90, 0.52), (21.2, 1.24, 1.10, 0.46), (22.6, 1.26, 1.44, 0.36), (23.6, 1.26, 1.52, 0.32), (24.2, 1.14, 1.40, 0.30), (24.8, 0.88, 1.08, 0.30)])
            drape(m, pleats(fall, 0.07, 11, 23.8, 21.0, 0.3), 24.7, lambda u: 20.75 + 0.15 * sin(u / 7), c["locks"], weight=lambda p: mix("neck", "head", (p.z - 21.0) / 1.2), arc=(68, 292), sides=26, rows=7, thick=0.24)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.66, 0.60, rows=12, hollow=False, slim=True, onto=skin_)
                m.on(s)
                at, size = arm_line(True)
                sweep(m, [(at(v), size(v) * 0.90, mix(f"upperarm_{s}", f"forearm_{s}", (v - 0.435) / 0.13)) for v in (lerp(0.24, 0.97, i / 16) for i in range(17))], c["glove"], shape=crumple(0.07, 0.8 if s == "l" else 2.2), hollow=True)
                drape(m, around(at(0), at(0.5), 0.74), 0.46, 0.56, c["hem"], weight=f"upperarm_{s}", sides=14, rows=2, thick=0.12)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def patchwork(name):
    """sw2: cropped fair hair, a dark leather top with a cream strap, a wrapped
    skirt of riveted hide over torn cloth, belts with pouches, gold sleeves,
    iron knees and gold boots."""
    value = 0.55

    def build():
        def sewn(n, c):
            d = Tailor(n, c)
            front, back = d.facing("front"), d.facing("back")
            # Leather above, ochre cloth at the waist, brown hide below.
            wave = n.math("ADD", d.z, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.7, 2), 0.5), 0.8))
            waist = n.ramp(wave, 17.05, 16.95)
            ochre = n.mix(n.ramp(n.noise(1.0, 3), 0.42, 0.58), rgb(0xC88A34), rgb(0xE0CC78))
            d.fill(waist, ochre)
            d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", wave, 17.0)), 1.0, wide=0.07)
            hide = n.mix(n.ramp(n.noise(0.9, 3), 0.42, 0.60), rgb(0x744238), rgb(0xA8705C))
            for side, a, b in ((front, (-2.9, 13.2), (2.9, 14.6)), (back, (-2.9, 14.8), (2.9, 13.0))):
                line = n.math("SUBTRACT", d.z, n.math("ADD", (a[1] + b[1]) / 2, n.math("MULTIPLY", d.x, (b[1] - a[1]) / (b[0] - a[0]))))
                d.fill(n.math("MULTIPLY", n.ramp(line, 0.04, -0.04), side), hide, 1.2)
                d.seam_at(n.math("ABSOLUTE", line), side, wide=0.08)
            for side, a, b in (("front", (2.7, 13.4), (-1.9, 9.8)), ("back", (-2.7, 13.2), (2.0, 9.8)), ("front", (-2.6, 12.0), (-0.9, 13.0)), ("back", (2.6, 11.6), (0.6, 12.6))):
                d.seam([a, b], side, wide=0.09)
                studs(d, (a[0], a[1] - 0.38), (b[0], b[1] - 0.38), 8, d.facing(side))
            d.scrolls(d.both(front, n.ramp(wave, 17.1, 17.3)), 0xA8A49C, 0.9, 0.5, 0.6, thin=0.02)
            d.seam([(0.0, 20.6), (0.0, 17.0)], "back")
            d.seam([(1.1, 20.4), (1.7, 17.2)], "front", mirror=True)
            dirty(d, 12.0, 8.0, 0.6)
            return d.done()

        def folded(n, c):
            d = Tailor(n, stains((0xE8D06A, 1.0, 0.60), (0x7A3418, 1.1, 0.60))(n, c))
            for z in (18.4, 15.4):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", d.z, z)), 1.0, wide=0.07)
            return d.done()

        def plated(n, c):
            d = Tailor(n, stains((0xF0D880, 1.0, 0.60), (0x7A3A12, 1.2, 0.60))(n, c))
            for z in (6.0, 4.4, 2.6):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.z, n.math("MULTIPLY", d.y, 0.25)), z)), 1.0, wide=0.08)
            studs(d, (0.0, 6.6), (0.0, 2.4), 6, n.ramp(d.out, 1.9, 2.05), across=d.y)
            d.seam([(1.65, 6.8), (1.65, 1.6)], "front", mirror=True)
            dirty(d, 3.0, -0.5, 0.5)
            return d.done()

        def bound(n, c):
            d = Tailor(n, c)
            rivets(d, 1.0, 1.6, 0x4A3A20)
            return d.done()
        c = kinds(name, "fair", {
            "smock": ("suit", fabric, 0x4E4A4A, 0x120E0E, {"pattern": ripped(relief(sewn, 0.92, 0.9, seed=8.2), "dark", value, lambda d: d.n.ramp(d.z, 12.2, 11.0), 0.9, 0.59), "fold": 0.08, "sheen": 0.45}),
            "gold": ("suit", fabric, 0xC0902A, 0x5A2A10, {"pattern": ripped(relief(folded, 0.92, 0.9, 1.4, seed=2.6, hang=0.0), "fair", value, lambda d: d.n.ramp(d.z, 17.2, 18.0), 0.9, 0.60), "fold": 0.08, "sheen": 0.55}),
            "boots": ("paint", fabric, 0xC48A24, 0x52240A, {"pattern": relief(plated, 0.85, 0.95, 1.4, seed=1.1, hang=0.0), "weave": 0.0, "fold": 0.05, "sheen": 0.8, "rough": 0.55, "value": 0.8}),
            "hose": ("suit", fabric, 0x4A1E1A, 0x160706, {"pattern": relief(None, seed=6.6), "fold": 0.07}),
            "iron": IRON,
            "trim": ("suit", fabric, 0xD8CC90, 0x6A5828, {"pattern": relief(bound, 0.8, 0.8, 1.0, seed=6.0), "fold": 0.03, "sheen": 0.4}),
            "badge": ("trim", leather, 0xA88430, 0xF0DC90, {"rough": 0.3}),
            "metal": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "belt": ("dark", leather, 0x2E2018, 0x8A6A4A),
            "shoes": cobbled(0xC48A24, 0x52240A),
            "toe": ("dark", leather, 0x1C1718, 0x5A5250),
            "locks": locks("yellow"),
        }, eyes=0x4A4A30, brow="yellow", value=value, crinkle=0.3)
        skin_ = figure(WOMAN, 0.65)
        smock = pleats(torso([(7.6, 2.78, 2.10, 0.18), (9.5, 3.02, 2.28, 0.16), (12.0, 3.04, 2.40, 0.12), (13.6, 2.80, 2.26, 0.08), (15.2, 2.30, 1.92, 0.04), (16.2, 2.24, 1.86, 0.02), (17.6, 2.36, 2.06, 0.0), (18.9, 2.42, 2.12, 0.0), (19.9, 2.26, 1.62, 0.08), (20.5, 1.76, 1.24, 0.15), (21.1, 1.08, 1.02, 0.16)]), 0.09, 8, 15.0, 11.0, 0.3)
        sway = lambda p: hang(p, 0.9, 2.2)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, smock, 20.75, ragged(9.4, 0.9, 12, 1.2), c["smock"], weight=sway, sides=46, rows=15)
            # The cream strap runs under the chest, then down to the belt.
            strap(m, smock, [(u, 17.25 + 0.35 * cos(math.radians(u) * 2) - 0.3 * sin(math.radians(u))) for u in range(0, 361, 20)], 0.50, c["trim"], 0.10, 0.12, n=34, ends=False)
            strap(m, smock, [(-46, 20.65), (-46, 18.8), (-36, 17.0), (-22, 15.6), (-34, 14.4)], 0.62, c["trim"], 0.14, 0.12, n=14)
            strap(m, smock, [(46, 20.65), (54, 18.8), (46, 17.4)], 0.46, c["trim"], 0.14, 0.12, n=8)
            for z, k, wide in ((14.75, 70, 0.42), (14.15, 230, 0.26)):
                strap(m, smock, [(u, z + 0.34 * sin(math.radians(u + k))) for u in range(0, 361, 24)], wide, c["belt"], 0.10, 0.12, weight=sway, n=26, ends=False)
            m.on("l").rigid("chest")
            jewel(m, smock, 22, 19.3, 0.26, 0.26, c["badge"], c["belt"], 0.10)
            buckle(m, smock, -26, 14.98, 0.46, 0.34, c["metal"], c["belt"], 0.24)
            buckle(m, smock, 24, 14.05, 0.28, 0.24, c["metal"], c["belt"], 0.24)
            pouch(m, smock, 74, 13.6, 14, 0.62, c["belt"], c["metal"], weight="hips")
            pouch(m, smock, 205, 13.7, 14, 0.62, c["belt"], c["metal"], weight="hips")

        def legs(m):
            hips(m, c["hose"], 0.86)
            for s in "lr":
                leg(m, s, c["hose"], 0.86, span=(-0.05, 0.62), rows=15, shape=crumple(0.03, 0.7))
                knee_pad(m, s, c["iron"], 0.98)
                m.on(s)
                shaft = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: curve([(0, 0.92), (0.3, 1.04), (0.6, 0.92), (0.9, 0.68), (1.2, 0.74)], v)[0] + 0.02 * sin(v * 30))
                drape(m, shaft, lambda u: 0.22 - 0.06 * cos(math.radians(u)), 1.18, c["boots"], weight=lambda p, s=s: mix(f"shin_{s}", f"foot_{s}", (2.3 - p.z) / 1.2), sides=16, rows=9, thick=0.12)
                shoe(m, s, c["shoes"], c["toe"], 2.6, 0.72, 0.95, 0.4, ankle=False)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 0.9, 22.0, bare=True)
            h.hair(m, c["locks"], lambda u, t: lerp(-0.12, 0.06 + 0.04 * strands(u, t, 12), hairline(u, t, 0.82, 0.52, 0.24)), 16, 32)

        def sleeve(s):
            def make(m):
                arm(m, s, c["gold"], 0.90, 0.86, rows=19, shape=crumple(0.09, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.60, 0.97, rows=14, hollow=False, wrist=0.385, slim=True)
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.62), 0.70, 0.80, c["belt"], weight=f"forearm_{s}", sides=12, rows=2, thick=0.10)
                hand(m, s, c["skin"], 0.82)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


def plum_suit(name):
    """sw3: dark red hair pinned up behind, a wine leather jacket with a high
    collar over a crossed magenta top, two belts with pouches, dark patched
    trousers and pale boots."""
    def build():
        hide = stains((0x9A2834, 0.8, 0.52), (0x2A0A12, 1.1, 0.60), (0x9A2E70, 1.3, 0.66), much=0.7)

        def worn(n, c):
            d = Tailor(n, hide(n, c))
            d.seam([(0.0, 20.6), (0.0, 12.6)], "back", wide=0.07)
            d.seam([(-2.4, 18.4), (0.6, 17.7), (2.4, 18.8)], "back", wide=0.08)
            studs(d, (-2.3, 18.1), (0.6, 17.4), 6, d.facing("back"))
            d.seam([(1.5, 18.2), (1.15, 15.8), (1.6, 12.8)], "back", mirror=True)
            d.seam([(1.75, 18.0), (1.3, 15.6), (1.7, 12.8)], "front", mirror=True, wide=0.07)
            studs(d, (-1.9, 13.3), (1.9, 13.3), 10, d.facing("back"))
            pocket(d, d.out, 1.55, 13.8, 0.52, 0.46, d.facing("front"))
            dirty(d, 15.0, 11.0, 0.5)
            return d.done()

        def sleeved(n, c):
            d = Tailor(n, hide(n, c))
            for z in (18.3, 16.2, 14.1):
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ADD", d.z, n.math("MULTIPLY", d.y, 0.25)), z)), 1.0, wide=0.07)
            d.seam([(0.15, 19.5), (0.2, 13.0)], "side", where=(3.0, 3.2), wide=0.07)
            studs(d, (-0.6, 13.6), (0.8, 13.6), 4, n.ramp(d.out, 3.3, 3.5), across=d.y)
            return d.done()

        def cargo(n, c):
            d = Tailor(n, stains((0x5A1A1C, 0.7, 0.55), (0x123A2A, 1.0, 0.67), much=0.75)(n, c))
            pocket(d, d.y, 0.0, 10.0, 0.64, 0.90, n.ramp(d.out, 1.70, 1.90))
            pocket(d, d.x, -1.65, 10.2, 0.55, 0.80, d.facing("front"))
            d.seam([(0.1, 13.5), (0.05, 2.4)], "side", where=(1.85, 2.0), wide=0.07)
            for z in (8.6, 6.4):
                d.seam([(0.8, z), (1.6, z - 0.25), (2.3, z)], "front", mirror=True)
            d.seam([(0.9, 7.6), (2.3, 6.9)], "back", mirror=True)
            dirty(d, 6.0, 1.5)
            return d.done()

        def crossed(n, c):
            # Folds run down from both shoulders to the waist and cross there.
            d = Tailor(n, stains((0xC84A98, 0.9, 0.55))(n, c))
            wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.math("ADD", d.z, n.math("MULTIPLY", d.x, 1.05)), 7.5), n.math("MULTIPLY", n.noise(0.6, 2), 2.5)))
            d.dark(n.ramp(wave, 0.0, -0.95), 0.75)
            d.fill(n.ramp(wave, 0.4, 0.95), 0xE07AC0, 1.6, 0.4)
            return d.done()
        c = kinds(name, "pale", {
            "jacket": ("suit", fabric, 0x5A1A26, 0x12040A, {"pattern": relief(worn, 0.95, 0.9, seed=0.4), "fold": 0.07, "sheen": 0.45}),
            "sleeve": ("suit", fabric, 0x5A1A26, 0x12040A, {"pattern": relief(sleeved, 0.95, 0.9, 1.4, seed=2.1, hang=0.0), "fold": 0.07, "sheen": 0.45}),
            "collar": ("suit", fabric, 0x381018, 0x0C0306, {"pattern": relief(None, 0.8, 0.9, 1.2, seed=3.8), "sheen": 0.45}),
            "top": ("suit", fabric, 0x8A2468, 0x300A24, {"pattern": relief(crossed, 0.4, 0.4, seed=3.8), "sheen": 0.5, "fold": 0.07}),
            "trousers": ("suit", fabric, 0x342426, 0x0A0607, {"pattern": relief(cargo, 0.92, 0.8, seed=5.5), "fold": 0.08, "sheen": 0.3}),
            "belt": ("paint", leather, 0x5A1620, 0xA84A50, {"rough": 0.35}),
            "sash": ("dark", leather, 0x17120F, 0x5A4A40),
            "clasp": ("trim", leather, 0x8E8A84, 0xE0DCD4, {"rough": 0.3}),
            "shoes": boot_look(),
            "sole": ("trim", leather, 0x8A7E6C, 0xC8BCA8, {"rough": 0.7}),
            "locks": locks("crimson"),
        }, lips=0x9A2A48, eyes=0x3A2A2A, brow="wine", value=0.75, crinkle=0.3)
        skin_, over = figure(WOMAN, 0.75), figure(WOMAN, 0.75, cloth=True)
        flare = torso([(11.6, 2.86, 2.08, 0.18), (13.3, 2.58, 1.92, 0.18), (14.6, 2.10, 1.62, 0.14), (15.8, 1.72, 1.32, 0.06)])
        jacket = pleats(lambda u, z, d=0.0: flare(u, z, d).lerp(over(u, z, d + 0.18), smoothstep(15.0, 16.4, z)), 0.06, 8, 15.0, 12.5)
        collar = torso([(20.0, 1.78, 1.36, 0.10), (20.7, 1.32, 1.20, 0.16), (21.3, 1.10, 1.16, 0.20), (22.3, 1.34, 1.42, 0.30)])
        gap = lambda t: 42 * (1 - smoothstep(0.05, 0.66, t)) + 3 + 10 * smoothstep(0.78, 1.0, t)

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            # Two crossed halves, so the neck is a deep V.
            for s, lift in (("r", 0.08), ("l", 0.14)):
                m.on(s)
                drape(m, lambda u, z, d=0.0, lift=lift: over(u, z, d + lift), lambda u: 20.35 - 2.7 * smoothstep(42, -16, u) - 0.2 * smoothstep(40, 62, u), 14.4, c["top"], weight=chest, arc=(-16, 62), sides=10, rows=7, thick=0.06)
            m.on("l")
            drape(m, jacket, 20.95, lambda u: 12.0 + 0.35 * cos(math.radians(u) * 2), c["jacket"], arc=lambda t: (gap(t), 360 - gap(t)), sides=36, rows=11, thick=0.13)
            for s in "lr":
                m.on(s)
                drape(m, lambda u, z, d=0.0: jacket(u, z, d + 0.11), 20.8, 17.3, c["collar"], weight=chest, arc=lambda t: (gap(t * 0.42) - 1, gap(t * 0.42) + lerp(28, 4, t ** 1.3)), sides=4, rows=6, thick=0.11)
            m.on("l")
            drape(m, collar, lambda u: 22.25 - 0.8 * abs(cos(math.radians(u) / 2)) ** 5, 20.45, c["collar"], weight=lambda p: trunk_weight(min(21.4, p.z)), arc=(44, 316), sides=20, rows=4, thick=0.15)
            band(m, jacket, 14.9, 15.45, c["belt"], 0.10, thick=0.18)
            m.on("l").rigid("spine")
            buckle(m, jacket, 4, 15.18, 0.46, 0.38, c["clasp"], c["belt"], 0.24)
            buckle(m, jacket, 28, 15.18, 0.28, 0.28, c["clasp"], c["belt"], 0.22)
            m.on("l")
            strap(m, jacket, [(u, 14.15 + 0.5 * sin(math.radians(u - 60))) for u in range(0, 361, 24)], 0.34, c["sash"], 0.14, 0.12, n=26, ends=False)
            buckle(m, jacket, -30, 13.68, 0.30, 0.26, c["clasp"], c["sash"], 0.30)
            pouch(m, jacket, 84, 13.6, 16, 0.60, c["sash"], c["clasp"])
            pouch(m, jacket, 216, 13.5, 15, 0.50, c["sash"], c["clasp"])

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.92), end=0.80, shape=lambda s: crumple(0.06, 0.6 if s == "l" else 2.0))
            for s in "lr":
                boots(m, s, c["shoes"], c["sole"], 0.62, 0.72, 0.66, 2.5, point=0.35)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)

            def lift(u, t):
                # Swept over from the wearer's right and pinned up behind.
                left = 0.5 + 0.5 * sin(math.radians(u))
                return lerp(-0.13, 0.18 + 0.14 * left * smoothstep(0.6, 0.85, t) + 0.07 * strands(u + 60 * t, t, 9), hairline(u, t, 0.78 - 0.05 * sin(math.radians(u)), 0.44, 0.16))
            h.hair(m, c["locks"], lift, 18, 34)
            at = h.at(180, 0.50, 0.24)
            for k, r in ((0, 0.62), (1, 0.42)):
                m.tube([(at.x + cos(a) * r * 0.62, at.y + 0.18 * k + 0.06 * sin(3 * a), at.z + sin(a) * r * 0.80) for a in (TAU * i / 12 for i in range(13))], 0.24 - 0.03 * k, c["locks"], sides=7)

        def sleeve(s):
            def make(m):
                arm(m, s, c["sleeve"], 0.90, 0.94, rows=20, shape=crumple(0.08, 1.0 if s == "l" else 2.4), slim=True)
                arm(m, s, c["skin"], 0.60, 0.97, rows=14, hollow=False, wrist=0.385, slim=True)
                m.on(s)
                drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.72), 0.62, 0.74, c["belt"], weight=f"forearm_{s}", sides=12, rows=2, thick=0.10)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return build


HIDDEN = "the features of the face"
USES = ["drapery_parts.py", "civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "lower-class-male": entry(scarf_man("lower-class-male"), ["AGENTTYPE_LOWER_CLASS_MALE"], [HIDDEN, "pouches and back straps"]),
    "lower-class-male-1": entry(long_hair("lower-class-male-1"), ["AGENTTYPE_LOWER_CLASS_MALE_1"], [HIDDEN, "tears in the shirt"]),
    "lower-class-male-2": entry(patch_jacket("lower-class-male-2"), ["AGENTTYPE_LOWER_CLASS_MALE_2"], [HIDDEN, "collar and rivets"]),
    "lower-class-female": entry(green_scarf("lower-class-female"), ["AGENTTYPE_LOWER_CLASS_FEMALE"], [HIDDEN, "hair or hood", "laces and pouches", "boots"]),
    "lower-class-female-1": entry(patchwork("lower-class-female-1"), ["AGENTTYPE_LOWER_CLASS_FEMALE_1"], [HIDDEN, "cream strap and pouches"]),
    "lower-class-female-2": entry(plum_suit("lower-class-female-2"), ["AGENTTYPE_LOWER_CLASS_FEMALE_2"], [HIDDEN, "belts and pouches", "boots"]),
}
