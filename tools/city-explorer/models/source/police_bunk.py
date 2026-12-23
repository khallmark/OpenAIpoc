"""A steel bunk bed on two tiles. The +X side has full rails; the -X side is
lower, to climb in, and the bedding hangs over it.

The maps paint the panels toward the light gray and the others navy, so the bunk
comes in two paints: police-bunk has gray ends, police-bunk-navy-ends gray sides."""

from bed_parts import *

USES = ["bed_parts.py"]
W, L, P = 8.4, 16.0, 1.3


def berth(m, top, low, sheet, blanket, turned, pillow):
    """One mattress and its bedding. low is the top of the rail on the -X side."""
    m.slab((-W + 1.1, -L + 0.95, top - 4.2), (W - 1.1, L - 0.95, top - 0.45), sheet)

    def across(y, up):
        # From the hem outside the low rail, over the rail and the mattress.
        return [(-W - 0.3, y, low - 2.4), (-W - 0.35, y, low + 0.35), (-W, y, low + 0.8), (-W + 0.75, y, top - 0.25), (-W + 1.7, y, top + up), (W - 1.5, y, top + up), (W - 0.95, y, top - 0.5), (W - 0.95, y, top - 3)]

    out = lambda p: p - Vector((0, p.y, top - 4))
    m.sheet([across(-L + 1.45, 0), across(6.6, 0)], blanket, out)
    fold = [[(x + math.copysign(k, x) * 0.2, y, z + (k if z > top - 1 else 0)) for x, _, z in across(y, 0)] for y, k in ((6.4, 0), (6.6, 0.45), (8.4, 0.45), (8.7, -0.1))]
    m.sheet(fold, turned, out)
    m.pillow((0, 11.7, top + 0.45), (5.8, 3, 1.35), pillow)


def bunk(name, ends, sides):
    def build():
        post = material(f"{name}.post.paint", 0x305D92, rough=0.4, bevel=0.2)
        end = material(f"{name}.end.paint", ends, rough=0.42, bevel=0.15)
        side = material(f"{name}.side.paint", sides, rough=0.42, bevel=0.15)
        under = material(f"{name}.under.dark", 0x1C1C1E, rough=0.8, bevel=0)
        sheet = fabric(f"{name}.sheet.suit", 0xCFBAA6, bevel=0.45)
        blanket = fabric(f"{name}.blanket.suit", 0xAEAC9E, shade=0.09, hang=8.2, size=7, deep=0.9)
        turned = fabric(f"{name}.fold.suit", 0xC7CBC7, shade=0.09, hang=8.2, size=7, deep=0.9)
        pillow = fabric(f"{name}.pillow.suit", 0xE4E4E4, shade=0.08, size=4, deep=0.8)

        m = Bed(name)
        for s in (-1, 1):
            for t in (-1, 1):
                x, y = s * (W - P / 2), t * (L - P / 2)
                m.slab((x - P / 2, y - P / 2, 0), (x + P / 2, y + P / 2, 28.6), post)
        for t in (-1, 1):
            y = t * (L - 0.65)
            m.slab((-W + P, y - 0.25, 4.6), (W - P, y + 0.25, 14.7), end)
            m.slab((-W + P, y - 0.25, 21.2), (W - P, y + 0.25, 28.4), end)
            for s in (-1, 1):
                x = s * (W - P)
                m.prism([(x, 21.2), (x, 19), (x - s * 2.2, 21.2)], y - 0.25, y + 0.25, post, axis="y", bevel=0)
        # The rail toward -X is lower than the other.
        for s, low, high in ((1, (4.9, 11.1), (21.9, 28.4)), (-1, (4.6, 10.3), (20.9, 24.8))):
            x = s * (W - 0.65)
            for z, top in (low, high):
                m.slab((x - 0.25, -L + P, z), (x + 0.25, L - P, top), side)
                m.slab((x - 0.4, -L + P, top), (x + 0.4, L - P, top + 0.36), post)
            for t in (-1, 1):
                y = t * (L - P)
                m.prism([(y, high[0]), (y, high[0] - 2.9), (y - t * 2.6, high[0])], x - 0.25, x + 0.25, post, axis="x", bevel=0)
                m.prism([(y, low[1]), (y, low[1] + 2.9), (y - t * 2.6, low[1])], x - 0.25, x + 0.25, post, axis="x", bevel=0)
        for z in (8.7, 22):
            m.slab((-W + 0.9, -L + 0.9, z), (W - 0.9, L - 0.9, z + 0.5), under)
        berth(m, 13.4, 10.3, sheet, blanket, turned, pillow)
        berth(m, 26.8, 24.8, sheet, blanket, turned, pillow)
        finish(m)
    return build


MODELS = {
    "police-bunk": (bunk("police-bunk", 0x828EA2, 0x344171), extras(["02F212", "02F213"], "low side, taken from 02F214 and 02F215")),
    "police-bunk-navy-ends": (bunk("police-bunk-navy-ends", 0x344171, 0x828EA2), extras(["02F214", "02F215"], "high side, taken from 02F212 and 02F213")),
}
