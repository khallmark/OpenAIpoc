"""A cane double bed with bowed ends and cream bedding. It stands on four tiles."""

from bed_parts import *

USES = ["bed_parts.py"]
ID = "cane-bed"
W, L = 15.4, 19.0


def build():
    post = wood(f"{ID}.post.paint", 0x6A4530, 0x3C2820, "z")
    rim = wood(f"{ID}.rim.paint", 0x866138, 0x5C3A22, "x")
    cane = wood(f"{ID}.cane.paint", 0x6C4630, 0x4A2E20, "z", bevel=0)
    dark = wood(f"{ID}.shade.paint", 0x443024, 0x2C1E18, "z", bevel=0)
    frame = material(f"{ID}.frame.dark", 0x1E2216, rough=0.7, bevel=0.15)
    sheet = fabric(f"{ID}.sheet.suit", 0xC0BA9C, shade=0.12, bevel=0.45)
    cover = fabric(f"{ID}.cover.suit", 0xCFBCA8, shade=0.12, size=8)
    pillow = fabric(f"{ID}.pillow.suit", 0xBAA28A, shade=0.07, size=6, deep=0.8)

    m = Bed(ID)
    for y, low, high, sill in ((L, 16.6, 25.5, 8.2), (-L, 12.4, 19.6, 9.8)):
        over = bow(W, low, high)
        for x in (-W, W):
            m.slab((x - 0.65, y - 0.65, 0), (x + 0.65, y + 0.65, low + 0.3), post)
        m.bent_rail(W, low, high, y, 0.8, rim, n=11)
        for i in range(1, 16):
            x = -W + i * 2 * W / 16
            m.bar(x, y, sill, over(x), 0.56, cane if i % 2 else dark, sides=4)
        # Two woven bands tie the canes together.
        for z in (sill, 4.2):
            m.slab((-W + 0.5, y - 0.45, z), (W - 0.5, y + 0.45, z + 1.25), rim)

    m.slab((-W + 0.6, -L + 0.4, 3.9), (W - 0.6, L - 0.4, 7.2), frame)
    m.slab((-W + 0.5, -L + 0.6, 6.6), (W - 0.5, L - 0.6, 10.6), sheet)
    # A loose cover ends in a rolled edge, short of the pillows.
    line = lambda y, up: [(-W + 0.1, y, 7.8), (-W + 0.1, y, 10.6 + up), (-W + 1.0, y, 11.6 + up), (0, y, 12.0 + up), (W - 1.0, y, 11.6 + up), (W - 0.1, y, 10.6 + up), (W - 0.1, y, 7.8)]
    out = lambda p: p - Vector((0, p.y, 5))
    m.sheet([line(-L + 0.9, -0.7), line(-L + 1.8, 0), line(7.0, 0), line(7.5, 0.6), line(8.6, 0.6), line(9.1, -0.3)], cover, out)
    m.flat(line(-L + 0.9, -0.7), cover, (0, -1, 0))
    m.flat(line(9.1, -0.3), cover, (0, 1, 0))
    for x in (-7.3, 7.3):
        m.pillow((x, 13.1, 13.6), (6.9, 5.2, 1.7), pillow, tilt=31)
    finish(m)


MODELS = {ID: (build, extras(["28F171", "28F172", "28F173", "28F174"], "back of the headboard", "far side"))}
