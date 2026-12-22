"""X-COM's Biochemist, Mechanic and Quantum Physicist.

The game draws all three with the same sprites and the same large picture, so
one model serves them. The sprites decide the colours and the cut of the coat;
the picture adds the cap, lapels, buttons, badge and pockets."""

from civilian_parts import *

COAT = [(5.6, 2.98, 2.28, 0.26), (7.5, 2.92, 2.22, 0.24), (10.0, 2.80, 2.16, 0.20), (12.2, 2.72, 2.06, 0.18), (13.8, 2.50, 1.90, 0.14), (15.2, 2.36, 1.80, 0.08), (16.6, 2.36, 1.80, 0.03), (17.4, 2.46, 1.86, 0.02), (18.9, 2.68, 1.98, 0.05), (19.9, 2.48, 1.74, 0.10),
        (20.5, 1.92, 1.42, 0.16), (21.0, 1.36, 1.28, 0.16), (21.5, 1.22, 1.22, 0.14)]
TOP, HEM = 21.1, 6.25
WAIST = 16.55  # the last button; the skirts part below it


def gap(z):
    """Half of the open angle of the coat at height z."""
    return 1.0 + 27 * smoothstep(18.7, 21.2, z) + 36 * smoothstep(WAIST, 14.4, z) + 12 * smoothstep(14.6, 8.0, z)


def build(name):
    def make():
        c = kinds(name, "tan", {
            "coat": ("suit", fabric, 0xF2F2F5, 0xBEBECA, {"fold": 0.045}),
            "lining": ("lining.suit", fabric, 0xB9B9C0, 0x6E6C76, {"fold": 0.05}),
            "shirt": ("shirt.suit", fabric, 0xE4E8EC, 0x8E98A6, {"fold": 0.03}),
            "piping": ("piping.dark", fabric, 0x3A3A40, 0x161618, {"fold": 0.02}),
            "trousers": ("trousers.suit", fabric, 0xA67961, 0x573628, {"fold": 0.06}),
            "belt": ("paint", leather, 0x6684CE, 0xB4C8F4, {"rough": 0.4}),
            "button": ("trim", leather, 0xDCDCDC, 0xFFFFFF, {"rough": 0.3}),
            "cross": ("cross.paint", fabric, 0xC23A1C, 0x7A1C0C, {"fold": 0.01}),
            "badge": ("dark", leather, 0x1E1E22, 0x6A6A70, {"rough": 0.3}),
            "shoes": ("shoes.trim", leather, 0xD2D2D2, 0xFFFFFF, {"rough": 0.42}),
            "sole": ("grip", leather, 0x4A4646, 0x8E8A88, {"rough": 0.7}),
        }, eyes=0x2E1E12, brow="black")
        skin_ = figure(MAN)
        coat = pleats(torso(COAT), 0.075, 7, 15.0, 8.0, 0.3)
        chest = lambda p: trunk_weight(p.z)
        z_at = lambda t: lerp(TOP, HEM, t)

        def body(m):
            trunk(m, skin_, c["shirt"], 21.4)
            # The high collar of the shirt.
            band(m, skin_, 20.85, 21.95, c["shirt"], 0.17, thick=0.14)
            drape(m, coat, TOP, HEM, c["coat"], weight=lambda p: hang(p, 1.0, 1.3), arc=lambda t: (gap(z_at(t)), 360 - gap(z_at(t))), sides=34, rows=14, lining=c["lining"])
            m.on("l")
            over = lambda u, z, d=0.0: coat(u, z, d + 0.06)
            # The left front buttons over the right one.
            strap(m, over, [(3, 18.75), (3, 17.7), (3, WAIST - 0.1)], 0.62, c["coat"], 0.03, 0.10, n=8)
            for z in (18.25, 17.45, 16.65):
                p = coat(2, z, 0.16)
                m.bone = trunk_weight(z)
                m.ball(p, (0.17, 0.09, 0.17), c["button"], sides=10, rings=6)
            for q in (1, -1):
                # Lapels, broad on the chest, with a dark edge.
                edge = lambda t: gap(lerp(21.2, 18.65, t))
                span = (lambda t: (edge(t) - 1, edge(t) + lerp(24, 3, t ** 1.5))) if q > 0 else (lambda t: (-edge(t) - lerp(24, 3, t ** 1.5), -edge(t) + 1))
                m.on("l")
                drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.13), 21.25, 18.65, c["coat"], weight=chest, arc=span, sides=6, rows=7, thick=0.12)
                strap(m, coat, [(q * (gap(z) - 0.5), z) for z in (21.2, 20.6, 20.0, 19.4, 18.8)], 0.13, c["piping"], 0.17, 0.10, n=9)
            drape(m, lambda u, z, d=0.0: coat(u, z, d + 0.13), 21.65, 20.75, c["coat"], weight=chest, arc=(42, 318), sides=20, rows=4, thick=0.12)
            # Breast pocket with the dark X, then a flap pocket on each hip.
            patch(m, coat, 33, 17.75, 0.95, 0.95, c["coat"], 0.05, chest)
            strap(m, coat, [(24, 18.24), (33, 18.28), (42, 18.24)], 0.10, c["piping"], 0.12, 0.05, n=8)
            for a, b in (((27, 18.05), (39, 17.40)), ((39, 18.05), (27, 17.40))):
                strap(m, coat, [a, b], 0.24, c["badge"], 0.13, 0.05, n=6)
            for q in (1, -1):
                patch(m, coat, q * 80, 12.3, 1.5, 1.9, c["coat"], 0.07, hang)
                patch(m, coat, q * 80, 13.25, 1.66, 0.62, c["coat"], 0.15, hang)
                strap(m, coat, [(q * 62, 12.92), (q * 80, 12.88), (q * 98, 12.92)], 0.09, c["piping"], 0.13, 0.05, weight=hang, n=8)
            # Seam down the back.
            strap(m, coat, [(180, 20.4), (180, 16.0), (180, 11.0)], 0.10, c["lining"], 0.03, 0.05, weight=hang, n=11)

        def legs(m):
            trousers(m, c["trousers"], round_leg(0.89), end=0.97, shape=lambda s: crumple(0.035, 0.5 if s == "l" else 1.8))
            band(m, torso(MAN), 14.55, 15.15, c["belt"], 0.17, thick=0.20)
            for s in "lr":
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], 0.83), 0.86, 0.985, c["trousers"], weight=f"shin_{s}", sides=16, rows=3, thick=0.10)
                shoe(m, s, c["shoes"], c["sole"], 2.6, 0.74, 0.94, 0.5, heel=1)

        def helmet(m):
            h = Head(m, c, MAN)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.14, 0.09 + 0.025 * strands(u, t, 11), hairline(u, t, 0.76, 0.40, 0.17)), 11, 20)
            # A round cap with a turned-up band, low at the nape.
            rim = lambda u: 0.70 - 0.13 * smoothstep(40, 100, abs((u + 180) % 360 - 180)) - 0.10 * smoothstep(110, 180, abs((u + 180) % 360 - 180))
            crown = lambda u, t: 0.20 + 0.10 * smoothstep(0.7, 0.9, t) - 0.03 * bell(t - 1.0, 0.05)
            m.on("l").rigid("head")
            drape(m, lambda u, t, d=0.0: h.at(u, t, d + crown(u, t)), 0.995, lambda u: rim(u), c["coat"], weight="head", sides=26, rows=7, thick=0.12)
            m.ball(h.at(0, 1.0, 0.22), (0.40, 0.40, 0.07), c["coat"], sides=12, rings=5)
            drape(m, lambda u, t, d=0.0: h.at(u, t, d + 0.34), lambda u: rim(u) + 0.13, lambda u: rim(u) - 0.005, c["coat"], weight="head", sides=26, rows=3, thick=0.16)
            face = lambda u, t, d=0.0: h.at(u, t, d + max(crown(u, t), 0.0) + 0.10)
            for q in (1, -1):
                strap(m, face, [(-17 * q, 0.90), (0, 0.825), (17 * q, 0.75)], 0.22, c["cross"], 0.04, 0.05, weight="head", n=8)

        def sleeve(s):
            def part(m):
                arm(m, s, c["coat"], 0.90, 0.97, rows=20, shape=crumple(0.040, 0.6 if s == "l" else 2.0))
                m.on(s)
                cuff = around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.66)
                drape(m, cuff, 0.76, 0.97, c["coat"], weight=f"forearm_{s}", sides=18, rows=3, thick=0.12)
                hand(m, s, c["skin"], 0.96)
            return part
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")})
    return make


def patch(m, fn, u, z, wide, high, mat, lift, weight, n=5):
    """Flat pocket or flap sewn on a surface, centred on (u, z)."""
    p = fn(u, z)
    turn = math.degrees(wide / 2 / max(0.8, math.hypot(p.x, p.y)))
    drape(m, lambda a, h, d=0.0: fn(a, h, d + lift), z + high / 2, z - high / 2, mat, weight=weight, arc=(u - turn, u + turn), sides=n, rows=4, thick=0.10)


USES = ["civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "xcom-scientist": entry(build("xcom-scientist"), ["AGENTTYPE_X-COM_BIOCHEMIST", "AGENTTYPE_X-COM_MECHANIC", "AGENTTYPE_X-COM_QUANTUM_PHYSICIST"],
                            ["the features of the face", "cap from the scientist picture; the sprites show only a pale back of the head", "where the coat starts to open", "bare hands, brown trousers and pale shoes as in the sprites; the picture has gloves, dark trousers and grey shoes", "collar at the back", "turned-up trousers"]),
}
