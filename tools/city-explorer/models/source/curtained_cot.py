"""A slum cot made of sticks. A gray blanket hangs along its -X side and a striped
throw lies over the middle, where the bed sags.

The maps join the halves in more than one way: a head with a foot, two feet, or
a head alone. Each half is therefore a model of its own on one tile. Its open end
lies on the tile's edge and matches every other half."""

from bed_parts import *

USES = ["bed_parts.py"]
W, L, HIGH = 7.9, 22.0, 17.3

# Half of the throw, from the middle of the cot outward: (where it ends, color).
STRIPES = [(1.3, 0x7A5B36), (2.5, 0x8E8651), (3.7, 0xDBB68E), (4.7, 0xC7928A)]


def half(name, t, seed):
    """t is +1 for the head and -1 for the foot. y here runs from the join (0)
    to the end of the cot (L); at() moves it onto the tile."""
    at = lambda x, y, z: (x, t * (y - 12), z)
    sag = lambda y: 3.4 * (1 - (y / L) ** 2)

    def striped(n, c, r):
        y = n.math("ADD", n.math("MULTIPLY", n.new("SeparateXYZ", {0: n.pos}).outputs[1], t), 12.0)
        c = rgb(STRIPES[0][1])
        for (end, _), (_, color) in zip(STRIPES, STRIPES[1:]):
            c = n.mix(n.math("GREATER_THAN", y, end), c, rgb(color))
        return folds(shade=0.08, size=5, seed=seed, deep=0.9)(n, c, r)

    def build():
        stick = wood(f"{name}.stick.paint", 0x654934, 0x3C2820, "z", rough=0.75, bevel=0)
        plank = wood(f"{name}.plank.paint", 0x866138, 0x5C3E22, "x", rough=0.75)
        sheet = fabric(f"{name}.sheet.suit", 0xC2B79C, shade=0.07, size=7, seed=seed, deep=1.0)
        throw = material(f"{name}.throw.suit", STRIPES[0][1], rough=0.95, bevel=0, custom=striped)
        curtain = material(f"{name}.curtain.suit", 0x7E7C7F, rough=0.95, bevel=0, custom=folds(shade=0.3, size=4.5, seed=seed + 9))
        scrap = fabric(f"{name}.scrap.suit", 0xA68A71)

        m = Bed(name)
        up = lambda p: Vector((0, 0, 1))
        # The end frame: a tall post for the curtain, a short one and a rail.
        m.bar(-W, t * (L - 12), 0, HIGH + 1, 0.45, stick, sides=5)
        m.bar(W, t * (L - 12), 0, 11.8, 0.45, stick, sides=5)
        for x, z in ((-W, HIGH + 1), (W, 11.8)):
            m.flat([(x + 0.45 * cos((i + 0.5) * TAU / 5), t * (L - 12) + 0.45 * sin((i + 0.5) * TAU / 5), z) for i in range(5)], stick, (0, 0, 1))
        m.tube([at(-W, L, 11), at(W, L, 10.6)], 0.38, stick, sides=5, caps=False)
        y = sorted((at(0, L - 0.05, 0)[1], at(0, L - 0.75, 0)[1]))
        m.slab((-W + 0.3, y[0], 4.2), (W - 0.3, y[1], 6.7), plank)
        m.tube([at(-W, 0, HIGH), at(-W, L + 0.3, HIGH)], 0.3, stick, sides=5)

        # Side poles and the mattress sag toward the middle.
        ys = [0, 5.5, 11, 16.5, L - 0.8]
        for s in (-1, 1):
            m.tube([at(s * (W - 0.2), k, 4.2 - sag(k)) for k in (0, 7, 14.5, L)], 0.42, stick, sides=5)
        ring = [(-W + 0.4, 4.4), (-W + 0.4, 6.9), (-W + 1, 7.5), (0, 7.8), (W - 0.5, 7.5), (W + 0.1, 6.9), (W + 0.1, 4.4)]
        rows = [[at(x, k, z - sag(k)) for x, z in ring] for k in ys]
        m.sheet(rows, sheet)
        m.flat(rows[0], sheet, (0, -t, 0))
        m.flat(rows[-1], sheet, (0, t, 0))

        # The throw hangs over the open side.
        line = lambda y, h: [at(x, y, z - sag(y) + (h if k < 5 else 0)) for k, (x, z) in enumerate([(-W + 0.35, 7), (-W + 0.95, 7.55), (0, 7.85), (W - 0.45, 7.55), (W + 0.4, 6.95), (W + 0.5, 3.6)])]
        m.sheet([line(0, 0.35), line(4.4, 0.35), line(4.7, 0.05)], throw, lambda p: p - Vector((0, p.y, -2)))
# Its cut end is only as thick as the cloth.
        lip = [at(x, 0, z - sag(0)) for x, z in ((-W + 0.4, 6.8), (-W + 1, 7.5), (0, 7.8), (W - 0.5, 7.5), (W + 0.1, 6.9), (W + 0.1, 3.6))]
        m.sheet([line(0, 0.35), lip], throw, lambda p: Vector((0, -t, 0)))

        # The hung blanket: one closed skin in deep folds, over the line.
        n, a, b = 15, 1.0, L - 0.7
        fold = lambda k: 0.6 * sin(k * pi * 9 + seed) + 0.25 * sin(k * pi * 4 + seed)
        rows = []
        for i in range(n):
            k = i / (n - 1)
            y, f = a + (b - a) * k, fold(k)
            hem = 5.6 - 0.85 * sag(y) + 0.4 * sin(k * 11 + seed)
            rows.append([at(-W + dx + f * deep, y, z) for dx, deep, z in ((-0.55, 0.1, 14.2), (-0.35, 0, HIGH + 0.45), (0.35, 0, HIGH + 0.45), (0.5, 0.8, 11.5), (0.6, 1.1, hem), (0.4, 1.1, hem), (0.15, 0.8, 11.5), (0.0, 0.1, 14.2))])
        middle = lambda p: p - Vector((-W + 0.05 + fold((t * p.y + 12 - a) / (b - a)) * 0.6, p.y, 14.0))
        m.sheet(rows, curtain, middle, wrap=True)
        m.flat(rows[0], curtain, (0, -t, 0))
        m.flat(rows[-1], curtain, (0, t, 0))

        # Half of a scrap pegged over the line where the two halves meet.
        lap = [(-W - 0.85, 14), (-W - 0.7, HIGH + 0.6), (-W + 0.7, HIGH + 0.6), (-W + 1.15, 14.6)]
        inside = [(-W + 0.95, 14.6), (-W + 0.55, HIGH + 0.42), (-W - 0.55, HIGH + 0.42), (-W - 0.65, 14)]
        rows = [[at(x, y, z) for x, z in lap + inside] for y in (0, 2.2)]
        m.sheet(rows, scrap, lambda p: Vector((p.x + W, 0, p.z - 15)), wrap=True, smooth=False)
        m.flat(rows[0], scrap, (0, -t, 0))
        m.flat(rows[1], scrap, (0, t, 0))

        # The poles arrive at a slant. Square their ends to the tile's edge.
        for v in m.verts:
            v.y = max(-12, min(12, v.y))
        finish(m, 512)
    return build


MODELS = {
    "curtained-cot-head": (half("curtained-cot-head", 1, 0.4), extras(["28F183", "28F186"], "side behind the curtain", "cut end")),
    "curtained-cot-foot": (half("curtained-cot-foot", -1, 2.3), extras(["28F184", "28F185"], "side behind the curtain", "cut end")),
}
