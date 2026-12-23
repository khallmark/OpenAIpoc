"""A pine double bed with bowed, slatted ends and a blue blanket turned down to
its pale lining. It stands on four tiles."""

from bed_parts import *

USES = ["bed_parts.py"]
ID = "pine-bed"
W, L = 13.6, 18.0


def beam(m, y, thick, low, high, mat, sides=((0, 1), (1, 2), (2, 3), (3, 0))):
    """A board between the posts, without the ends that they hide."""
    a, b = W - 0.6, thick / 2
    ring = [(y - b, low), (y + b, low), (y + b, high), (y - b, high)]
    for i, j in sides:
        (v, z), (V, Z) = ring[i], ring[j]
        m.flat([(-a, v, z), (a, v, z), (a, V, Z), (-a, V, Z)], mat, (0, (v + V) / 2 - y, (z + Z - low - high) / 2))


def build():
    post = wood(f"{ID}.post.paint", 0xCFA053, 0xA8713A, "z")
    rail = wood(f"{ID}.rail.paint", 0xD2A658, 0xA8713A, "x")
    slat = wood(f"{ID}.slat.paint", 0xC28E50, 0x9A6334, "z", bevel=0)
    panel = material(f"{ID}.panel.paint", 0x2C4128, rough=0.6, bevel=0)
    sheet = fabric(f"{ID}.sheet.suit", 0x1424A8, shade=0.1, bevel=0.45)
    blanket = fabric(f"{ID}.blanket.suit", 0x3044C4, shade=0.22, hang=12.2)
    lining = fabric(f"{ID}.lining.suit", 0x38AEF8, shade=0.2, hang=12.4, seed=5)
    pillow = fabric(f"{ID}.pillow.suit", 0xDBDFE7, shade=0.07, size=5, deep=0.8)

    m = Bed(ID)
    for y, low, high in ((L, 18.6, 25.8), (-L, 14.0, 20.6)):
        over = bow(W, low, high)
        for x in (-W, W):
            m.slab((x - 0.75, y - 0.75, 0), (x + 0.75, y + 0.75, low + 0.3), post)
        m.bent_rail(W, low, high, y, 0.85, rail, sides=5)
        for i in range(1, 8):
            x = -W + i * 2 * W / 8
            m.bar(x, y, 9.4, over(x), 0.62, slat, sides=4)
        # A green board between two rails.
        for z in (3.6, 8.5):
            beam(m, y, 0.84, z, z + 1.5, rail)
        beam(m, y, 0.4, 4.9, 8.7, panel, sides=((1, 2), (3, 0)))

    m.slab((-W + 1.3, -L + 0.75, 3.6), (W - 1.3, L - 0.75, 11), sheet)

    # The blanket hangs nearly to the floor and domes over the middle.
    line = lambda grow, y: [(x, y, z) for x, z in dome(W + grow - 0.1, 2.6, 16.4 + grow * 1.5, 9, 0.42, 0.8)]
    m.sheet([line(-0.6, -16.6), line(0, -15.4), line(0, 5)], blanket)
    m.flat(line(-0.6, -16.6), blanket, (0, -1, 0))
    m.sheet([line(-0.1, 4.4), line(0.6, 6.4), line(-0.3, 9.4)], lining)
    m.flat(line(-0.3, 9.4), sheet, (0, 1, 0))
    for x in (-6.4, 6.4):
        m.pillow((x, 13.0, 14.6), (6.2, 4.3, 2.1), pillow, tilt=34, sides=10)
    finish(m)


MODELS = {ID: (build, extras(["05F144", "05F145", "05F146", "05F147", "14F112", "14F113", "14F114", "14F115"], "back of the headboard", "far side"))}
