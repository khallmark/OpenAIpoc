"""The park bench: slats between two cast stone ends. Benches fill their tile
along the row, so the ends of two neighbors touch."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
CELL = 11.999
# The stone end from the side as (y, z), an L with rounded corners.
END = [(-5.9, 0), (5.2, 0), (5.9, .5), (5.9, 5.6), (5.5, 6.35), (4.7, 6.7), (-2.6, 6.7), (-3.3, 7.1), (-4, 11.2), (-4.4, 11.7), (-5.4, 11.7), (-5.9, 11.3)]
HEART = (-4.6, 4)  # sees every edge of the L


def inset(outline, by):
    """Move a (y, z) outline in by the same true distance on every side."""
    p, out = [(y, z * T) for y, z in outline], []
    for a, b, c in zip(p[-1:] + p[:-1], p, p[1:] + p[:1]):
        u, v = ((lambda d: (-d.y, d.x))((Vector(t) - Vector(s)).normalized()) for s, t in ((a, b), (b, c)))
        s = by / (1 + u[0] * v[0] + u[1] * v[1])
        out.append((b[0] + s * (u[0] + v[0]), (b[1] + s * (u[1] + v[1])) / T))
    return out


def end(m, s, stone):
    small, inside = inset(END, .4), (s * 10.9, *HEART)
    rings = [[(s * x, *p) for p in line] for line, x in ((small, CELL), (END, 11.65), (END, 10.15), (small, 9.8))]
    n = len(END)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j], b[i]], inside, stone)
    for ring in (rings[0], rings[-1]):
        for i in range(n):
            m.face([ring[i], ring[(i + 1) % n], (ring[0][0], *HEART)], inside, stone)


def slat(m, y, z, angle, wide, mat):
    c, s, t, w = cos(angle), sin(angle), .42, wide / 2
    line = [(-w, -t * .4), (-w + .3, -t), (w - .3, -t), (w, -t * .4), (w, t * .4), (w - .3, t), (-w + .3, t), (-w, t * .4)]
    # The ends are buried in the stone.
    m.loft([[(x, y + u * c - v * s, z + (u * s + v * c) / T) for u, v in line] for x in (-10.2, 10.2)], mat, caps=(False, False))
    m.rod([(0, y - (t - .06) * s, z + (t - .06) * c / T), (0, y - (t + .1) * s, z + (t + .1) * c / T)], .22, "park-bench.bolt.plate", 5)


def build():
    stone = "park-bench.stone.skin"
    material(stone, 0xA6A69E, .85, bevel=.12, custom=weathered(0xB2B2A6, 0x8C8C84))
    material("park-bench.bolt.plate", 0x5A5C5E, .45, .8, bevel=.05)
    for part, color in (("light", 0x9E7650), ("dark", 0x866138), ("batten", 0x71593C)):
        material(f"park-bench.{part}.grip", color, .72, bevel=.08, custom=grain)
    m = Garden("park-bench")
    for s in (-1, 1):
        end(m, s, stone)
    wood = lambda i: f"park-bench.{'light' if i % 2 else 'dark'}.grip"
    for i, (y, z) in enumerate([(4.75, 5), (2.9, 5.12), (1.05, 5.06), (-.8, 4.96), (-2.65, 4.86)]):
        slat(m, y, z, .05 if i else -.18, 1.6, wood(i))
    for i in range(5):
        slat(m, -3.75 - i * .2, 6.2 + i * 1.16, pi / 2 + .105, 1.6, wood(i))
    # Battens carry the slats at midspan.
    batten = "park-bench.batten.grip"
    m.loft([[(x, y, z) for x, y in ((-.5, -3.6), (.5, -3.6), (.5, 5.1), (-.5, 5.1))] for z in (4.15, 4.72)], batten)
    m.loft([[(x, y, z) for y, z in ((-4.5, 4.2), (-3.6, 4.2), (-4.15, 5.6), (-5.05, 11.3), (-5.35, 11.3))] for x in (-.5, .5)], batten)
    m.loft([[(x, y, z) for y, z in ((.4, 3.5), (1.2, 3.5), (1.2, 4.2), (.4, 4.2))] for x in (-10, 10)], batten)
    finish(m, 512, 3.0)


def grain(n, c, r):
    """Oiled wood with a fine grain along the slats."""
    fine = n.ramp(n.noise(1.0, 4, n.scaled((.16, 2.4, 2.4))), .4, .72)
    return n.mix(n.math("MULTIPLY", fine, .32), c, n.mix(1.0, c, (.5, .46, .42), "MULTIPLY")), r, (fine, .04)


MODELS = {"park-bench": prop(build, "02F13 02F14 02F15 02F16 04F18 04F19 04F20 04F21".split(), inferred=["underside", "bolts"])}
