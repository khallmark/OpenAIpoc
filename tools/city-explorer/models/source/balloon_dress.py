"""The ordinary civilian in a yellow balloon dress, which moves like cloth. She
is apart from the others because she depends on the clips as well."""

from civilian_parts import *
from skirt_parts import Skirt


def balloon_dress(name):
    """nw3: yellow balloon dress with one strap and orange folds at the hips, a
    wide turned-up hat with yellow patches and ankle boots with ribbed cuffs."""
    balloon = torso([(9.6, 2.35, 1.98, 0.40), (10.0, 3.12, 2.64, 0.45), (11.4, 3.64, 3.16, 0.42), (12.8, 3.52, 3.10, 0.35), (14.3, 2.78, 2.42, 0.25), (15.8, 1.85, 1.50, 0.10), (16.8, 1.66, 1.30, 0.03)])
    skirt = Skirt(balloon, (15.2, 13.6, 11.7, 9.8), 1.15)

    def build():
        def sun(n, c):
            # Inside of the turned-up brim: gold with yellow patches, a dark red
            # one and rows of stitches. The wall at the back is orange like the
            # outside, so the hat is orange from the front and gold from behind.
            d = Draw(n, c)
            d.fill(n.ramp(n.math("ADD", d.y, n.math("MULTIPLY", n.noise(0.7, 3), 1.6)), 3.1, 2.1), 0xDC9E1C)
            for a, b, r, ink in ((3.0, 0.2, 1.4, 0xEBD718), (1.2, -3.0, 1.1, 0xEBD718), (-1.9, -2.5, 0.75, 0x7E1C14)):
                u, v = n.math("DIVIDE", n.math("SUBTRACT", d.x, a), r), n.math("DIVIDE", n.math("SUBTRACT", d.y, b), r * 0.8)
                q = n.math("ADD", n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", v, v))), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.2, 2), 0.5), 0.5))
                d.fill(n.ramp(q, 1.04, 0.96), ink, 0.4)
                d.seam_at(n.math("ABSOLUTE", n.math("SUBTRACT", q, 1.0)), wide=0.05, k=0.5)
            y = n.math("SUBTRACT", d.y, 0.05)
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", d.x, d.x), n.math("MULTIPLY", y, y)))
            d.ribs(n.ramp(far, 1.7, 1.9), far, 3.0, 0.45, 0.22)
            return d.done()

        def drawn(n, c):
            # Fine folds that wind round the body from the left breast to the
            # right hip, where the orange lining shows.
            d = Draw(n, c)
            a = n.math("ARCTAN2", d.x, n.math("MULTIPLY", d.y, -1.0))
            bend = n.math("MULTIPLY", n.noise(0.45, 2), 7.0)
            wave = n.math("SINE", n.math("ADD", n.math("ADD", n.math("MULTIPLY", d.z, 4.6), n.math("MULTIPLY", a, 3.2)), bend))
            some = n.ramp(n.noise(0.5, 2, n.scaled((1, 1, 1.4))), 0.34, 0.58)
            d.dark(n.math("MULTIPLY", n.ramp(wave, -0.55, -0.98), some), 0.34)
            d.fill(n.math("MULTIPLY", n.ramp(wave, 0.45, 0.98), some), 0xFFF27A, 0.5, 0.5)
            return d.done()
        c = kinds(name, "pale", {
            "dress": ("suit", fabric, 0xEBD718, 0xA8520A, {"fold": 0.05, "sheen": 0.7, "pattern": drawn}),
            "lining": ("suit", fabric, 0xE2561A, 0x5A140A, {"fold": 0.05, "sheen": 0.5}),
            "brim": ("suit", fabric, 0xEB4D18, 0x8E2410, {"pattern": sun, "sheen": 0.4, "fold": 0.03}),
            "under": ("suit", fabric, 0xEB4D18, 0x8E2410, {"sheen": 0.4, "fold": 0.03}),
            "crown": ("suit", fabric, 0xEBD718, 0xB06A10, {"sheen": 0.5, "fold": 0.03}),
            "shoes": ("paint", leather, 0xE8CE18, 0xFFF39A, {"rough": 0.25}),
            "shaft": ("paint", leather, 0xE2461A, 0xF28A2A, {"rough": 0.32}),
            "pearl": ("trim", leather, 0xC9C6C4, 0xFFFFFF, {"rough": 0.1}),
        }, lips=0xD8401C, eyes=0x3A5A78, brow="blonde", crinkle=0.5)
        skin_, over = figure(WOMAN, 0.65), figure(WOMAN, 0.65, cloth=True)

        def dress(u, z, lift=0.0):
            # Gathers at the waist and the hem, full in between.
            a = math.radians(u)
            tuck = 0.085 * sin(11 * a + 1.5 * sin(2 * a)) * (smoothstep(12.0, 10.0, z) + 0.6 * bell(z - 14.9, 1.1)) + 0.11 * sin(4 * a + 1.5 * z) * bell(z - 13.0, 2.6)
            return balloon(u, z, lift + tuck).lerp(over(u, z, lift + 0.12), smoothstep(16.0, 17.2, z))

        def neckline(u):
            # Low at the back; in front it slants from the right breast down
            # to the left, where the strap starts.
            front = cos(math.radians(u))
            return lerp(17.7, 19.72, smoothstep(-0.55, 0.25, front)) - 0.40 * max(0, front) ** 12 - 0.22 * max(0, front) * sin(math.radians(u))

        def body(m):
            trunk(m, skin_, c["skin"], bare=True)
            drape(m, dress, neckline, 9.8, c["dress"], weight=skirt.weight, sides=54, rows=13, thick=0.14)
            m.on("l")
            strap(m, dress, [(u, neckline(u) - 0.10) for u in range(0, 361, 20)], 0.22, c["dress"], 0.07, 0.1, n=40, ends=False)
            strap(m, skin_, [(30, 19.35), (34, 20.1), (52, 20.72), (90, 20.92), (128, 20.6), (146, 19.4), (146, 17.4)], 0.30, c["dress"], 0.05, 0.08, n=22)
            # The dress parts over the hips and shows its lining.
            for q in (1, -1):
                strap(m, dress, [(q * 74, 15.7), (q * 82, 14.4), (q * 98, 13.2), (q * 118, 12.1)], lambda t: 0.10 + 1.05 * sin(pi * min(1, t * 1.02)) ** 0.8, c["lining"], 0.03, 0.08, weight=skirt.weight, n=12)
                for off in (-1, 1):
                    edge = [(q * (u + off * w), z + 0.12 * off) for u, z, w in ((74, 15.8, 1), (81, 14.5, 13), (97, 13.25, 13), (120, 12.0, 1))]
                    strap(m, dress, edge, 0.26, c["dress"], 0.10, 0.12, weight=skirt.weight, n=12)

        def legs(m):
            hips(m, c["skin"], 0.78)
            for s in "lr":
                leg(m, s, c["skin"], 0.73)
                shoe(m, s, c["shoes"], c["shaft"], 2.75, 0.60, 0.95, 0.05, heel=1)
                m.on(s)
                drape(m, around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 0.64 + 0.12 * (1 - v)), lambda u: 0.74 - 0.03 * cos(math.radians(u)), 1.10, c["shoes"], weight=f"shin_{s}", sides=18, rows=4, thick=0.10)
                cuff = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: 0.66 + 0.045 * sin(v * 84))
                drape(m, cuff, 0.56, 0.78, c["shaft"], weight=f"shin_{s}", sides=16, rows=9, thick=0.10)

        def helmet(m):
            h = Head(m, c, WOMAN, 3.3, 0.96, 1.0, 22.0, bare=True)
            h.hair(m, c["hair"], lambda u, t: lerp(-0.12, 0.09 + 0.03 * strands(u, t, 7), hairline(u, t, 0.80, 0.46, 0.30)), 12, 24)
            earrings(m, h, c["pearl"], 0.34)
            hat(m, (0, 0.05, 24.60), [(0.02, 0), (-0.04, 1.5), (0.0, 2.5), (0.22, 3.1), (0.72, 3.66), (1.32, 4.02), (1.40, 4.08), (1.45, 4.02), (1.36, 3.92, c["brim"]), (0.80, 3.54, c["brim"]), (0.32, 3.0, c["brim"]), (0.12, 2.4, c["brim"]), (0.26, 1.66, c["crown"]), (0.95, 1.52, c["crown"]), (1.22, 1.10, c["crown"]), (1.28, 0, c["crown"])], c["under"], tilt=14, sides=40)

        def sleeve(s):
            def make(m):
                arm(m, s, c["skin"], 0.62, 0.97, rows=22, hollow=False, wrist=0.385, slim=True, onto=skin_)
                hand(m, s, c["skin"], 0.80)
            return make
        person({"body": body, "legs": legs, "helmet": helmet, "left_arm": sleeve("l"), "right_arm": sleeve("r")}, skirt=skirt)
    build.finish = skirt.write
    return build


USES = ["civilian_parts.py", "humanoid_clips.py", "humanoid_parts.py", "skirt_parts.py"]
MODELS = {
    "civilian-female-2": entry(balloon_dress("civilian-female-2"), ["AGENTTYPE_CIVILIAN_FEMALE_2"], ["face and hair under the hat", "legs under the dress"]),
}
