"""The stone garden pavilion over 2 by 2 tiles. Its columns and roof are separate
models, because one school map sets the roof straight on the ground. The sprites
show the two near sides; the far two and the ceiling are taken to match."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
CORNERS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]


def square(x, y, r, z, cut=0.2):
    """A square ring with cut corners, half width r."""
    c = r * cut
    return [(x + u * a, y + v * b, z) for u, v in CORNERS for a, b in
            ([(r, r - c), (r - c, r)] if u * v > 0 else [(r - c, r), (r, r - c)])]


def finishes(name):
    stone = dict(custom=weathered(0x858279, 0x77746A), bevel=0.14, grime=(0x3A3A36, 0.35), grime_size=2.0)
    material(f"{name}.stone.plate", 0x7D7B70, 0.82, **stone)
    material(f"{name}.edge.trim", 0xA8927E, 0.74, bevel=0.14, custom=weathered(0xAC9886, 0xA08A78), grime=(0x4A4238, 0.25), grime_size=1.2)
    return f"{name}.stone.plate", f"{name}.edge.trim"


def columns():
    name = "garden-pavilion-columns"
    stone, edge = finishes(name)
    ball = f"{name}.ball.claw"
    material(ball, 0xBCB4A2, 0.2, bevel=0, vary=(0xA29A86, 0.7, 0.6))
    m = Garden(name)
    for u, v in CORNERS:
        x, y = u * 20, v * 20
        m.ball((x, -y, 1.75 * T), (2.9, 2.9, 1.75 * T), ball, sides=20, rings=12)
        # A torus foot, a plain shaft that swells a little, and a necking ring.
        m.turned([(1.7, 2.9), (2.2, 3.05), (2.3, 3.3), (2.2, 3.5), (1.75, 3.7), (1.6, 4.2), (1.66, 7.5), (1.6, 11), (1.45, 14.1),
                  (1.45, 14.2), (1.95, 14.3), (2, 14.5), (1.95, 14.7), (1.55, 14.85), (1.5, 15)], stone, (x, y), 16)
        m.loft([square(x, y, r, z, .45) for r, z in [(1.5, 14.8), (1.75, 15.3), (2.3, 15.9), (2.9, 16.3), (3.2, 16.7)]], stone)
        m.loft([square(x, y, r, z) for r, z in [(3.5, 16.65), (3.7, 16.85), (3.7, 17.5), (3.4, 17.7), (2.8, 17.99)]], edge)
    finish(m, 1024)


# A side seen from the front as (x, underside, top): an arch each side of the
# keystone, under a gable.
WALL = [(17.2, 1.5, 8), (16.7, 3.2, 8.2), (16, 4.7, 8.6), (15, 6, 9), (13.8, 6.95, 9.7), (12.4, 7.7, 10.4), (11, 8.15, 11.1), (9, 8.55, 11.9), (7, 8.72, 12.4), (2.3, 8.75, 14.4)]
# Ridge and valley of the roof as (distance from the middle, height).
RIDGE = [(19, 13.4), (16, 14.7), (13, 16), (10, 17.2), (7, 18.2), (3.6, 19.1), (0, 19.6)]
VALLEY = [(19, 6.6), (16.6, 8.9), (14, 11.4), (11, 14), (7.6, 16.6), (4, 18.6), (0, 19.6)]
HALF = math.sqrt(0.5)


def tiled(light, dark):
    """Rows of clay tiles. The joints run down the slope of each gable roof."""
    def make(n, c, r):
        x, y, _ = split(n)[:3]
        ax, ay = n.math("ABSOLUTE", x), n.math("ABSOLUTE", y)
        front = n.math("GREATER_THAN", ay, ax)
        along = n.math("ADD", n.math("MULTIPLY", ax, front), n.math("MULTIPLY", ay, n.math("SUBTRACT", 1.0, front)))
        out = n.math("MAXIMUM", ax, ay)
        # Half a tile of shift every other course.
        row = n.math("FLOOR", n.math("DIVIDE", out, 1.5))
        at = n.math("ADD", n.math("DIVIDE", along, 1.5), n.math("MULTIPLY", row, 0.5))
        side = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", at), 0.5))
        end = n.math("FRACT", n.math("DIVIDE", out, 1.5))
        joint = n.math("MAXIMUM", n.ramp(side, 0.42, 0.49), n.ramp(end, 0.86, 0.97))
        cell = n.new("CombineXYZ", {0: n.math("FLOOR", at), 1: row, 2: front}).outputs[0]
        tone = n.new("TexWhiteNoise", {"Vector": cell}, noise_dimensions="3D").outputs[0]
        c = n.mix(tone, rgb(light), rgb(dark))
        return n.mix(n.math("MULTIPLY", joint, 0.75), c, rgb(0x301810)), r, (n.math("SUBTRACT", end, n.math("MULTIPLY", joint, 0.8)), 0.16)
    return make


def roof(name, light, dark):
    def build():
        stone, edge = finishes(name)
        tile, gutter, ceiling = f"{name}.tile.paint", f"{name}.gutter.claw", f"{name}.ceiling.dark"
        material(tile, light, 0.7, bevel=0.1, custom=tiled(light, dark))
        material(gutter, 0xBEBA9A, 0.6, bevel=0.12, vary=(0xA8A284, 0.8, 0.5))
        material(ceiling, 0x4A4840, 0.9, bevel=0, vary=(0x383830, 0.5, 0.6))
        m = Garden(name)
        for u, v in CORNERS:
            m.block((u * 20 - 2.9, v * 20 - 2.9, 0), (u * 20 + 2.9, v * 20 + 2.9, 6.6), stone, 0.3)
            # A pale gutter stone runs up from each corner.
            at = lambda d, w, z: (u * (d - w * HALF), v * (d + w * HALF), z)
            m.loft([[at(d, -w, a), at(d, w, a), at(d, w * .55, b), at(d, -w * .55, b)] for d, w, a, b in
                    [(21.6, 1.6, 6.3, 7.7), (18, 1.5, 7, 9.3), (13.6, .5, 11, 12.9)]], gutter)
        for quarter in range(4):
            c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][quarter]
            r = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])
            ring = lambda pts: [r(p) for p in pts]
            stations = [(-x, a, b) for x, a, b in WALL] + WALL[::-1]
            m.loft([ring([(x, 18.8, a), (x, 21.8, a), (x, 21.8, b), (x, 18.8, b)]) for x, a, b in stations], stone)
            for side in (-1, 1):
                # Two courses of molding climb to the keystone.
                for near, far, lo, hi, mat in [(18.4, 22.5, -.35, .35, stone), (18, 23.1, .35, 1, edge)]:
                    m.loft([ring([(side * x, near, z + lo), (side * x, far, z + lo), (side * x, far, z + hi), (side * x, near, z + hi)])
                            for x, z in [(22.6, 6.1), (2.2, 14.6)]], mat)
                for i in range(1, len(RIDGE)):
                    lap = 0.26 if i > 1 else 0
                    (d0, h0), (d1, h1), (e0, g0), (e1, g1) = RIDGE[i - 1], RIDGE[i], VALLEY[i - 1], VALLEY[i]
                    low = [(0, d0, h0 + lap), (side * e0, e0, g0 + lap)]
                    m.face(ring(low + [(side * e1, e1, g1), (0, d1, h1)]), (0, 0, -30), tile)
                    if lap:
                        m.face(ring(low + [(side * e0, e0, g0), (0, d0, h0)]), (0, 0, h0), tile)
            for steps, mat in [([(1.7, 6.2), (2.4, 6.8), (2.4, 12.4)], stone), ([(2.6, 12.4), (3.1, 12.7), (3.1, 13.3), (2.4, 13.6)], edge),
                               ([(2.3, 13.5), (2.3, 15.95)], stone), ([(2.7, 15.9), (3.1, 16.2), (3.1, 17), (2.3, 17.5)], edge)]:
                m.loft([ring(square(0, 20.6, q, z)) for q, z in steps], mat)
        m.face([(-18.9, -18.9, 8.6), (18.9, -18.9, 8.6), (18.9, 18.9, 8.6), (-18.9, 18.9, 8.6)], (0, 0, 30), ceiling)
        finish(m, 1024)
    return build


GUESS = ["far sides", "ceiling"]
MODELS = {
    "garden-pavilion-columns": prop(columns, [f"04F{n}" for n in range(101, 105)] + [f"11F{n}" for n in range(154, 158)]),
    "garden-pavilion-roof-red": prop(roof("garden-pavilion-roof-red", 0x924134, 0x7D3C20), [f"04F{n}" for n in range(97, 101)], inferred=GUESS),
    "garden-pavilion-roof-brown": prop(roof("garden-pavilion-roof-brown", 0x84401F, 0x6A3218), [f"11F{n}" for n in range(150, 154)], inferred=GUESS),
}
