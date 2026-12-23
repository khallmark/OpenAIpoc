"""The Posh Apartments' round tub armchair, and the red swivel recliners thrown
out in the scrapyard: upright, slumped with a broken back, or lying on one."""

from seat_parts import *

USES = ["seat_parts.py"]


def tub():
    """One padded wall runs from arm to arm round the seat."""
    k, name, steps = Seat(), "tub-armchair", 12
    teal, foot = cloth(f"{name}.cloth", 0x65C3AA), flat(f"{name}.foot", 0x303034)
    path = [(cos(pi * i / steps), -sin(pi * i / steps)) for i in range(steps + 1)]
    walls = [(6.4, 5.4, 8.2, 1, 0), *((c * 6.5, s * 6.4 - 0.2, 8.4 + 1.9 * max(0, -s) ** 1.3, c, s) for c, s in path), (-6.4, 5.4, 8.2, -1, 0)]
    rings = []
    for x, y, h, c, s in walls:
        at = lambda d, z: (x - c * d, y - s * d, z)
        rings.append([at(0.5, 0.8), at(0, 1.4), at(0, h - 0.6), at(0.7, h), at(1.4, h), at(2.1, h - 0.6), at(2.1, 4)])
    for a, b in zip(rings, rings[1:]):
        inside = mean([a[1], a[5], b[1], b[5]])
        for j in range(6):
            k.face([a[j], a[j + 1], b[j + 1], b[j]], inside, teal)
    # The arms end in rounded fronts.
    for ring in (rings[0], rings[-1]):
        ring = [*ring[:-1], (ring[-1][0], ring[-1][1], 0.8)]
        m = (ring[1][0] + ring[5][0]) / 2
        nose = [(m + (x - m) * 0.72, 6.4, z - (0.35 if 1 < i < 6 else 0)) for i, (x, _, z) in enumerate(ring)]
        for i in range(1, len(ring)):
            k.face([ring[i - 1], ring[i], nose[i], nose[i - 1]], (m, 5, 4), teal)
        k.face(nose, (m, 5, 4), teal)
    front = [(6.1, 0.9), (6.4, 2.8), (6.3, 4.2), (5.5, 5)]
    for a, b in zip(front, front[1:]):
        k.face([(-5, *a), (5, *a), (5, *b), (-5, *b)], (0, 0, 2), teal)
    k.face([(-5, 5.5, 5), (5, 5.5, 5), *((c * 5, s * 4.8 - 0.2, 4.6) for c, s in path)], (0, 0, 0), teal)
    ring = [(5 * cos(i * TAU / 10), 5 * sin(i * TAU / 10) - 0.2) for i in range(10)]
    k.push(ring, 0, 0.9, foot, (False, False), "z")
    k.finish()


def recliner(name, how):
    def build():
        k = Seat()
        shell, pad = leather(f"{name}.shell", 0x82201C), cloth(f"{name}.pad", 0xA68A71)
        rest, post = flat(f"{name}.armrest", 0x201818, "dark", 0.5), flat(f"{name}.post", 0x413838, "dark")
        leg, tip = metal(f"{name}.leg", 0x616569, 0.4), metal(f"{name}.tip", 0xBEBEBE, 0.35)

        def back():
            # It narrows to a headrest.
            rows = [(4.6, 6, 1.7), (8, 5.9, 1.7), (12.2, 4.9, 1.5), (14.4, 3, 1)]
            side = lambda z, w, t, y, by: [(x, -5.2 - (z - 5) * 0.16 + y * t, z) for x in (by - w, w - by)]
            k.loft([[*side(*r, -1, 1), *side(*r, 0.6, 0)[::-1]] for r in rows], shell)
            inner = [(z + (-0.1 if i else 1), w - 1.1, t) for i, (z, w, t) in enumerate(rows[:3])]
            k.loft([[*side(*r, 0.5, 0), *side(*r, 1.4, 0.7)[::-1]] for r in inner], pad)

        def snapped(p):
            x, y, z = p
            h, a = (z - 5) * TALL, 0.75
            return x + h * 0.12, max(-9.5, -5 + (y + 5) * cos(a) - h * sin(a) * 0.42), 5 + (h * cos(a) * 0.72 + (y + 5) * sin(a) * 0.5) / TALL

        def seat():
            k.slab(rounded((-5.4, 4.1), (6.4, 5.4), 0.7), -6.2, 6.2, shell, 0.6)
            k.slab(rounded((-4.4, 5.2), (5.9, 6.5), 0.7), -5, 5, pad, 0.5)
            with k.within(snapped if how == "slumped" else lambda p: p):
                back()
            for s in SIDES if how != "slumped" else (1,):
                k.rod([(s * 6.2, 3.6, 4.8), (s * 7.1, 3.9, 6.6), (s * 7, 3.4, 8)], 0.55, shell, 5)
                k.rod([(s * 7, 4.8, 8.1), (s * 7, -4.8, 8.4)], 0.8, rest, 6)

        def base():
            k.rod([(0, 0, 1.3), (0, 0, 4.4)], [1.1, 0.8], post, 6)
            for i in range(4):
                a = (i + 0.5) * pi / 2
                c, s = cos(a), sin(a)
                k.rod([(0, 0, 1.7), (c * 4, s * 4, 1.4), (c * 7.4, s * 7.4, 0.6)], [0.8, 0.65, 0.5], leg, 5)
                k.rod([(c * 6.6, s * 6.6, 0.4), (c * 8.2, s * 8.2, 0.4)], 0.6, tip, 6)

        def tipped(p):
            # Over backward, so the legs point forward.
            x, y, z = p
            h, c, s = z * TALL, cos(1.36), sin(1.36)
            return x, (y + 5) * c - (h - 8) * s * 0.8 + 0.5, max(0.05, ((y + 7.6) * s + (h - 7) * c * 0.8) / TALL)

        if how == "fallen":
            with k.within(tipped):
                base()
                seat()
        else:
            base()
            with k.within((lambda p: (p[0], p[1], p[2] - 0.6 + p[0] * 0.05)) if how == "slumped" else lambda p: p):
                seat()
        k.finish()
    return build


MODELS = {
    "tub-armchair": entry(tub, "15F40", "15F41", "15F42", "15F43"),
    "scrap-recliner-upright": entry(recliner("scrap-recliner-upright", "upright"), "33F180", "33F184"),
    "scrap-recliner-slumped": entry(recliner("scrap-recliner-slumped", "slumped"), "33F183", guessed=["pose"]),
    "scrap-recliner-fallen": entry(recliner("scrap-recliner-fallen", "fallen"), "33F185", guessed=["pose"]),
}
