"""Two benches of public halls: the wooden pew of the People Tubes, one tile long
between solid ends, and the two-tile bench of the Offices and the Church on
painted cast iron. Its back is a burgundy panel under a wooden rail, or all wood
with a gold line. The maps set pews end to end, so theirs fill the tile."""

from seat_parts import *

USES = ["seat_parts.py"]


def plate(k, outline, x, X, face, rim, ease=0.35):
    """An upright end cut to an outline. Its edge has a paint of its own."""
    small = inset(outline, ease)
    rings = [[(v, *p) for p in o] for v, o in ((x, small), (x + ease, outline), (X - ease, outline), (X, small))]
    k.loft(rings, rim, (False, False))
    k.face(rings[0], (X, *outline[0]), face)
    k.face(rings[-1], (x, *outline[0]), face)


def grain(streak, amount):
    """Wood along the bench with short darker streaks, as the sprites draw it."""
    def make(n, c, r):
        k = n.ramp(n.noise(1.0, 4, n.scaled((0.22, 1.5, 1.5)), 0.6), 0.42, 0.7)
        return n.mix(n.math("MULTIPLY", k, amount), c, rgb(streak)), r, (k, 0.02)
    return make


# ------------------------------------------------------------ People Tubes

# From the side as (y, z): a post with a square head, a step at its foot and a low arm.
PEW = [(-6.5, 0), (6.5, 0), (6.5, 4.6), (6.1, 4.95), (-0.9, 4.95), (-1.7, 5.4), (-2, 6.3), (-2, 11.7), (-2.5, 12.4),
       (-4, 12.7), (-6, 12.3), (-6.5, 11.8), (-6.5, 10.3), (-5.6, 9.8), (-5.6, 4.7), (-6.5, 4.1)]


def pew():
    k, name = Seat(), "tube-pew"
    olive, rim = flat(f"{name}.end", 0x504C28, "paint", 0.55), flat(f"{name}.rim", 0xA89F6E, "paint", 0.5)
    wood = named(f"{name}.wood.paint", 0xD08F38, 0.42, bevel=0.12, custom=grain(0x9A6829, 0.65))
    dark = flat(f"{name}.rail", 0x3A2A18, "paint", 0.6)
    for s in SIDES:
        plate(k, PEW, *sorted((s * 11.999, s * 10.3)), olive, rim)
    k.push(rounded((-2.7, 3.3), (5.9, 4.4), 0.35), -10.4, 10.4, wood, (False, False))
    k.push(leaned(rounded((-4.4, 5.7), (-3.2, 11.5), 0.35), -0.03, 5.7), -10.4, 10.4, wood, (False, False))
    # A rail under the front and the back of the seat.
    for y in (-2, 4.6):
        k.push([(y, 2.4), (y + 0.8, 2.4), (y + 0.8, 3.4), (y, 3.4)], -10.4, 10.4, dark, (False, False))
    k.finish()


# ----------------------------------------------------- Offices and Church

HALF = 23
# One casting: a scrolled foot behind, a post with a rolled head, an arm that
# falls to the front leg, and the arch between the legs.
IRON = [(-7.9, 0), (-8.1, 0.7), (-7.4, 1.3), (-6.6, 1.7), (-6.3, 2.6), (-6.9, 3.6), (-8, 4.2), (-8.3, 5.2), (-7.9, 6.2), (-7, 6.9),
        (-6.4, 7.8), (-6.3, 11.6), (-7.6, 11.9), (-8.3, 12.6), (-8.1, 13.6), (-7, 14.2), (-5.2, 14.4), (-3.9, 14), (-3.4, 13.1),
        (-3.4, 8.3), (-2.7, 7.7), (0.5, 7.3), (4, 6.9), (6.6, 6.4), (7.8, 5.7), (8.2, 4.8), (8.1, 3.5), (7.6, 2.2), (7.7, 1.1), (8.2, 0.5),
        (8.1, 0), (5, 0), (4.8, 0.7), (5.3, 1.7), (5.1, 2.9), (4, 3.8), (1.8, 4.3), (-1, 4.3), (-2.8, 3.8), (-3.7, 2.7), (-3.9, 1.2), (-3.9, 0)]


def bench(name, panel=None):
    def build():
        k = Seat()
        iron, wood = flat(f"{name}.iron", 0x99A198, "paint", 0.45), named(f"{name}.wood.paint", 0xDCAE74, 0.42, bevel=0.2, custom=grain(0xB08558, 0.4))
        black = flat(f"{name}.board", 0x141414, "paint", 0.6)
        end = HALF - 1.9
        for s in SIDES:
            plate(k, IRON, *sorted((s * (HALF - 0.3), s * end)), iron, iron)
            # The raised eyes of the scrolls at the head and the knee.
            for y, z in ((-6, 13), (6.4, 4.7)):
                k.rod([(s * (HALF - 0.6), y, z), (s * (HALF - 0.15), y, z), (s * HALF, y, z)], [0.95, 0.95, 0.6], iron, 8)
        far = end + 0.3
        # The seat rolls over its front edge. What ends in a casting stays inside its outline.
        seat = [(-3.7, 4.5), (2, 4.5), (5.6, 3.7), (7, 2.9), (7.5, 3.1), (7.4, 3.9), (6.4, 4.7), (4, 5.25), (0, 5.5), (-3.3, 5.5), (-3.7, 5.2)]
        k.push(seat, -far, far, wood, (False, False))
        k.push([(-3.65, 3.75), (-2.95, 3.75), (-2.95, 4.6), (-3.65, 4.6)], -far, far, black, (False, False))
        lean = lambda line: [(y - 4 - (z - 8) * 0.36, z) for y, z in line]
        if panel:
            k.push(lean([(-0.9, 8), (-0.5, 8), (-0.5, 11.9), (-0.9, 11.9)]), -far, far, black, (False, False))
            k.push(lean([(-0.5, 8), (-0.1, 8), (0.25, 8.35), (0.25, 11.4), (-0.1, 11.8), (-0.5, 11.8)]), -far, far, leather(f"{name}.panel", panel), (False, False))
            k.push(lean([(-0.9, 11.7), (0.3, 11.7), (0.6, 12.1), (0.6, 12.9), (0.1, 13.4), (-1, 13.4), (-1.4, 12.9), (-1.4, 12.2)]), -far, far, wood, (False, False))
        else:
            k.push(lean([(-0.9, 8.3), (-0.6, 8), (-0.1, 8), (0.3, 8.3), (0.3, 12.9), (-0.1, 13.4), (-0.9, 13.4), (-1.3, 12.9), (-1.3, 12.2), (-0.9, 11.7)]), -far, far, wood, (False, False))
            k.push(lean([(0.2, 11.9), (0.5, 12), (0.5, 12.45), (0.2, 12.55)]), -far, far, flat(f"{name}.line", 0xF0C24A, "paint", 0.4), (False, False))
        k.finish()
    return build


MODELS = {
    "tube-pew": entry(pew, "35F142", "35F143", "35F144", "35F145"),
    "iron-bench-burgundy": entry(bench("iron-bench-burgundy", 0x7A2E36), "06F11", "06F12", "06F13", "06F14"),
    "iron-bench-tan": entry(bench("iron-bench-tan"), "06F15", "06F16", guessed=["back"]),
}
