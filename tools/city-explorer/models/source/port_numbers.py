"""The Space Port's gate numbers, 1 to 8: a tall blue numeral on a pink slab with
a white finial at each corner. The sprites see them at a slant, so the strokes
are laid out here as they read from the front."""

from statue_parts import *

# Strokes of (across, up, half width), with thick stems and thin hairlines. Up
# runs from the slab at 0 to 24.
STROKES = [
    [[(0.5, 0, 1.5), (0.5, 12, 1.5), (0.5, 24, 1.5)], [(0.2, 22.6, 1.1), (-1.6, 21, 0.8), (-2.9, 19.6, 0.45)], [(-2.6, 0.6, 0.6), (3.6, 0.6, 0.6)]],
    [[(-3, 16.4, 0.45), (-2.9, 20, 0.7), (-1.4, 22.7, 0.95), (0.9, 22.7, 1.2), (2.3, 20, 1.5), (2, 15.6, 1.5), (0.3, 9.4, 1.3), (-1.7, 3.6, 1), (-2.4, 1, 0.8)], [(-3.3, 0.95, 0.95), (3.5, 0.95, 0.95)]],
    [[(-3, 19, 0.5), (-2.3, 21.9, 0.8), (0, 23, 0.95), (2, 20.8, 1.35), (2.1, 16.8, 1.45), (1, 13.8, 1.1), (-1.2, 12.7, 0.65)],
     [(-1.1, 12.5, 0.6), (1.3, 11.8, 1.1), (2.5, 8.5, 1.5), (2.3, 4, 1.5), (0.4, 1, 1), (-2, 1.8, 0.8), (-3.1, 5, 0.5)]],
    [[(1.3, 0, 1.35), (1.3, 12, 1.35), (1.3, 23.8, 1.25)], [(0.9, 23, 0.7), (-1.2, 14.8, 0.7), (-3.2, 6.8, 0.7)], [(-3.8, 6.4, 0.85), (3.9, 6.4, 0.85)]],
    [[(-2.7, 23, 0.95), (3, 23, 0.95)], [(-2.1, 22.6, 0.65), (-2.4, 18, 0.65), (-2.6, 13, 0.6)],
     [(-2.8, 12.8, 0.5), (-0.6, 14.6, 0.85), (1.6, 13.3, 1.3), (2.5, 9.3, 1.5), (2.2, 4, 1.5), (0.2, 1, 1), (-2.1, 1.8, 0.8), (-3.1, 5, 0.5)]],
    [[(2.9, 19.6, 0.5), (2, 22.2, 0.75), (0.2, 22.9, 0.95), (-1.6, 20, 1.4), (-2.1, 13, 1.55), (-2, 5.5, 1.5), (-0.5, 1.1, 1.05)],
     [(-0.8, 1, 0.95), (1.3, 1.2, 0.95), (2.5, 4.6, 1.05), (2.5, 9.4, 1.05), (1.2, 12.9, 0.85), (-0.8, 12.6, 0.6), (-2.2, 10.6, 0.45)]],
    [[(-3.3, 22.9, 1.1), (3.3, 22.9, 1.1)], [(2.4, 22.6, 0.95), (1.3, 15, 1.25), (-0.2, 7, 1.4), (-0.5, 0, 1.5)]],
    [[(0, 12.9, 0.85), (2.3, 9.3, 1.35), (2.4, 4.4, 1.3), (0, 1, 1), (-2.4, 4.4, 1.1), (-2.3, 9.3, 1.05), (0, 12.9, 0.85)],
     [(0, 12.9, 0.8), (-1.9, 15.6, 1.1), (-2, 19.8, 1.05), (0, 23, 0.95), (2, 19.8, 0.95), (1.9, 15.6, 0.95), (0, 12.9, 0.8)]],
]
THICK, FOOT, TALL = 1.25, 1.5 * T, 1.08


def draw(m, stroke, mat, thick):
    n = len(stroke) - 1
    ring = stroke[0] == stroke[-1]
    table = [(i, *row) for i, row in enumerate(stroke)]
    if ring:
        table = [(-1, *stroke[-2]), *table, (n + 1, *stroke[1])]
    steps = n * 3
    path = [curve(table, i / 3) for i in range(steps + 1)]
    rings = []
    for i, (x, z, w) in enumerate(path):
        a, b = (path[(i - 1) % steps], path[(i + 1) % steps]) if ring else (path[max(0, i - 1)], path[min(steps, i + 1)])
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        p, q = w * d.y, -w * d.x
        # The feet sink a little into the slab.
        up = lambda h: FOOT + max(-0.15, h * TALL - 0.15)
        rings.append([(x + p, thick, up(z + q)), (x + p, -thick, up(z + q)), (x - p, -thick, up(z - q)), (x - p, thick, up(z - q))])
    m.loft(rings, mat, caps=not ring)


def gate(number):
    R = f"port-number-{number}"

    def build():
        blue = lacquer(f"{R}.numeral.paint", 0x7FA3D2, 0.3, 0x305D92)
        pink = stone(f"{R}.slab.plate", 0xC7928A, 0xA2807C, 0.5)
        white = lacquer(f"{R}.finial.trim", 0xEFEFF4, 0.34, 0x8AAEDB)
        m = Prop()
        # Mesh.box works in the mirrored frame too: it is symmetrical here.
        m.box((-9.4, -9.4, 0), (9.4, 9.4, FOOT), pink, 0.35)
        for x in (-9.55, 9.55):
            for y in (-9.55, 9.55):
                with m.at((x, y, 0)):
                    m.loft([square(r, z * T) for r, z in ((2.4, 0), (2.3, 0.35), (1.35, 3.3), (1.1, 3.5))], white)
                    m.turned([(r, z * T) for r, z in ((0.9, 3.4), (1.6, 3.95), (1.75, 4.6), (1.35, 5.3), (0.5, 5.7))], white, 10)
        # Later strokes are a little thinner, so faces never share a plane.
        for i, stroke in enumerate(STROKES[number - 1]):
            draw(m, stroke, blue, THICK - 0.1 * i)
        finish(m, angle=42)
    return build


USES = ["statue_parts.py"]
MODELS = {f"port-number-{n}": prop(gate(n), [f"08F{171 + n}"], ["back", "thickness of the numeral"]) for n in range(1, 9)}
