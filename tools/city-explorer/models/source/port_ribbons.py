"""Eight blue ribbon sculptures from the Space Port, on a pink slab with a
white finial at each corner. No two sprites are the same object turned, so each
ribbon is traced from the face its sprite shows."""

from statue_parts import *

# Strokes of (across, down, half width) in sprite pixels.
STROKES = {
    "monolith": [[(24, 45.8, 2), (24, 34, 2), (24, 20, 2), (24.1, 14, 2), (24.6, 11.4, 1.6)], [(25, 13.4, 1.2), (23, 13.6, 0.9), (21.2, 14.2, 0.5)]],
    "cane": [[(27, 45.8, 1), (25, 44, 1.7), (23.6, 40, 2.1), (23.8, 33, 2.2), (24.8, 24, 2), (25.6, 16, 1.6), (25.3, 11, 1.2), (23.8, 9, 1.1), (22, 10.3, 0.9), (20.9, 13, 0.75), (20.6, 18, 0.65), (20.6, 23.8, 0.5)]],
    "swan": [[(20.5, 13.8, 0.5), (21.8, 10.8, 0.9), (24.2, 9.4, 1.3), (25.4, 13, 2), (25.1, 20, 2.2), (24.4, 25.4, 1.4), (25.2, 30, 1.9), (25.6, 36, 2.1), (25.3, 42, 1.6), (24.8, 45.8, 1.2)],
             [(24.2, 30.6, 1), (21.8, 33.3, 0.9), (20.7, 37, 0.8), (21.5, 41.8, 0.9), (24.2, 45.3, 1)]],
    "spike": [[(24, 45.8, 2.1), (23.7, 36, 2.4), (23.8, 26, 2.1), (24.6, 16, 1.2), (25.5, 8, 0.35)], [(23.2, 23.5, 0.9), (21.3, 27.6, 0.75), (20.4, 32, 0.65), (20, 36.8, 0.4)]],
    "lyre": [[(27.6, 11.6, 0.6), (25.6, 10.6, 1.3), (23.2, 9.8, 1.6), (21.9, 12.6, 1), (21.6, 16, 0.8), (22.6, 18.2, 1)],
             [(20.4, 19.6, 0.45), (22, 18, 0.9), (24, 18.8, 1.4), (25.2, 23, 2), (25.3, 30, 2.1), (25.2, 38, 2), (24.6, 45.8, 1.4)],
             [(20.7, 24.4, 0.45), (20.1, 30, 0.7), (20, 37, 0.75), (21, 41.6, 0.85), (23.8, 45, 1)]],
    "knot": [[(24.2, 45.8, 1.1), (22.9, 41, 1.7), (22, 34, 2), (21.7, 26, 2.1), (21.8, 18, 1.8), (22.6, 12.6, 1.3), (24.5, 9.5, 1.1), (26.3, 10.7, 0.85), (26.9, 15.6, 0.5)],
             [(24.2, 21.4, 0.6), (26, 23.4, 0.8), (27, 27, 0.8), (27.1, 32, 0.8), (27.1, 38, 0.85), (26.2, 43, 0.9), (24.4, 45.4, 1)]],
    "seven": [[(19.4, 9.8, 0.5), (21.6, 8.8, 1.1), (24.7, 9.9, 1.5), (26.3, 13.4, 1.6), (25.7, 20, 1.9), (24.8, 27, 2), (23.6, 34, 2), (23.3, 40, 1.8), (23.8, 45.8, 1.4)]],
    "loop": [[(27.9, 21, 0.45), (27.7, 15, 0.7), (26.6, 10.7, 0.85), (24.5, 9, 1.1), (22.2, 12, 1.3), (21.8, 18, 1.7), (23.2, 25, 2.2), (24.8, 31, 2.2), (25.8, 37, 1.7), (25.6, 42, 1.2), (24.4, 45.8, 1.1)],
             [(22.6, 26.4, 1), (21.1, 30.6, 0.8), (20.7, 36, 0.75), (21.6, 41, 0.85), (23.9, 45.2, 1)]],
}
THICK, FOOT = 1.25, 1.5 * T


def ribbon(m, stroke, mat, thick):
    table = [(i, *row) for i, row in enumerate(stroke)]
    steps = (len(stroke) - 1) * 3
    path = []
    for i in range(steps + 1):
        u, v, w = curve(table, i / 3)
        x = u - 23.9
        # Shortened to stand under the next floor.
        path.append((x, max(FOOT - 0.15, FOOT + (47 + x / 2 - v) * 0.66), w))
    rings = []
    for i, (x, z, w) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(steps, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        p, q = w * d.y, -w * d.x
        low = lambda h: max(FOOT - 0.15, h)
        rings.append([(x + p, thick, low(z + q)), (x + p, -thick, low(z + q)), (x - p, -thick, low(z - q)), (x - p, thick, low(z - q))])
    m.loft(rings, mat)


def sculpture(design):
    R = f"port-ribbon-{design}"

    def build():
        blue = lacquer(f"{R}.ribbon.paint", 0x7FA3D2, 0.3, 0x305D92)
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
        for i, stroke in enumerate(STROKES[design]):
            ribbon(m, stroke, blue, THICK - 0.1 * i)
        finish(m, angle=42)
    return build


USES = ["statue_parts.py"]
MODELS = {f"port-ribbon-{shape}": prop(sculpture(shape), [f"08F{172 + i}"], ["back", "thickness of the ribbon"]) for i, shape in enumerate(STROKES)}
