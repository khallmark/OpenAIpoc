"""Sconces on a wall: a cup with a lamp in it, a tall lit glass over a cup, and a
globe on a scrolled arm. The wall keeps its own paint, so every backplate has the
outline of the painted lamp and covers it from the side. The viewers draw a light
in the nearest color of the game's palette, so the lights here are palette colors.

Points are (d, a, h): out from the wall's face, along the wall and up, from the
mount. They follow a left wall; a right wall is its mirror image."""

from kit import *


def mesh(name):
    m = Mesh(name)
    m.xf = Matrix.Diagonal((1, -1, 1, 1))
    m.mirror = True
    return m


def band(m, rows, mat, middle, out=True, smooth=True, wrap=False):
    """Join rows of points, facing away from the middle or, for a hollow, toward it."""
    turn = 0
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a) - 1):
            p, q, r, s = (Vector(v) for v in (a[i], a[i + 1], b[i + 1], b[i]))
            turn += (r - p).cross(s - q).dot((p + q + r + s) / 4 - Vector(middle))
    ids = [[m.v(p) for p in row] for row in rows]
    m.grid(ids, mat, smooth=smooth, wrap=wrap, flip=(turn < 0) == out)


def plate(m, outline, mat, middle, thick=0.3, dome=0.35, rim=None):
    """A plate against the wall. Its face rises a little toward the middle."""
    ca, ch = middle
    ring = lambda k, d: [(d, ca + (a - ca) * k, ch + (h - ch) * k) for a, h in [*outline, outline[0]]]
    behind = (-20, ca, ch)
    band(m, [ring(1, 0), ring(1, thick)], rim or mat, (thick / 2, ca, ch), smooth=False)
    if rim:
        band(m, [ring(1, thick), ring(0.9, thick + 0.12)], rim, behind, smooth=False)
    band(m, [ring(0.9 if rim else 1, thick + (0.1 if rim else 0)), ring(0.6, thick + dome * 0.75), ring(0, thick + dome)], mat, behind)


def oval(a, h, wide, tall, sides=20):
    return [(a + wide * cos(i * TAU / sides), h + tall * sin(i * TAU / sides)) for i in range(sides)]


def cup(m, profile, mat, inside, wall=0.3, sides=10):
    """Half a bowl with its open side against the wall. profile: (h, half width, depth), upward."""
    row = lambda h, wide, deep: [(0.25 + deep * cos(t), wide * sin(t), h)
                                 for t in (pi * (i / sides - 0.5) for i in range(sides + 1))]
    lip, wide, deep = profile[-1]
    axis = (0, 0, (profile[0][0] + lip) / 2)
    band(m, [row(profile[0][0], 0.02, 0.02), row(*profile[0])], mat, (0, 0, lip))
    band(m, [row(*p) for p in profile], mat, axis)
    band(m, [row(lip, wide, deep), row(lip, wide - wall, deep - wall)], mat, (0, 0, -20), smooth=False)
    low = lip - 1.3
    band(m, [row(lip, wide - wall, deep - wall), row(low, wide * 0.7, deep * 0.7), row(low, 0.02, 0.02)], inside, (0.5, 0, lip + 3), out=False)


def finish(m, glows, size):
    bake([m.object()], size, margin=4)
    # What only shines has no picture, so the bake doesn't finish its material.
    for name in glows:
        publish(bpy.data.materials[name], PAINT[name], {})


def cone_lamp(name):
    """The slums' lamp: a chipped enamel cone with a bare bulb."""
    def build():
        enamel = material(f"{name}.cup.paint", 0xF7EFD2, 0.45, vary=(0xD2BF94, 0.9, 0.5),
                          grime=(0x8A7350, 0.5), wear=(0x8A6540, 0.7)).name
        back = material(f"{name}.plate.paint", 0x8A7350, 0.7, vary=(0x5E4A34, 0.8, 0.7), grime=(0x33271B, 0.6), wear=(0xB29A6C, 0.6)).name
        light = material(f"{name}.bulb.glow", 0xF7DB75, 0.3, glow=1).name
        m = mesh("mount")
        # The painted cup hangs a little to one side of the bulb.
        plate(m, [(3.2, 2.6), (2.3, 3.5), (-0.4, 3.9), (-3.0, 3.5), (-4.2, 2.6), (-4.5, 0.4), (-4.0, -1.9), (-2.9, -3.9),
                  (-1.5, -4.8), (0, -4.3), (1.6, -2.2), (2.8, 0.4)], back, (-0.6, 0))
        cup(m, [(-3.0, 0.5, 0.6), (-2.3, 1.15, 1.1), (-0.4, 2.1, 2.0), (2.0, 2.8, 2.65), (3.1, 3.0, 2.85)], enamel, enamel)
        finish(m, [light], 128)
        g = mesh("bulb")
        g.ball((1.6, 0, 4.7), (1.75, 2.35, 2.7), light, sides=12, rings=8)
        g.object()
    return build


def uplighter(name, pane, rim, tall, wide, dish):
    """A tall pane of lit glass in a thin frame, over a white cup. dish is the oval
    (along, up, half width, half height) that covers the painted cup."""
    def build():
        white = material(f"{name}.cup.paint", 0xE0E0E0, 0.35, vary=(0xC4CCCC, 0.6, 0.5), grime=(0x5F7770, 0.6), wear=(0xF6F6F6, 0.4)).name
        frame = material(f"{name}.frame.trim", rim, 0.35, 0.5, vary=(0x2B3A5A, 1.2, 0.3), wear=(0xD0DCE8, 0.5)).name
        glass = material(f"{name}.pane.glow", pane, 0.3, glow=1).name
        lamp = material(f"{name}.lamp.glow", 0xFFFFFF, 0.3, glow=1).name
        m = mesh("mount")
        middle = tall - 2.6
        plate(m, oval(*dish), white, dish[:2], thick=0.15, dome=0.1)
        plate(m, oval(0, middle, wide, tall), frame, (0, middle), dome=0)
        cup(m, [(-2.9, 0.7, 0.7), (-2.3, 1.5, 1.4), (-0.8, 2.4, 2.3), (1.1, 2.85, 2.75), (2.4, 2.95, 2.85)], white, white)
        # A dark clip holds the foot of the cup.
        m.box((0.2, -0.5, -3.3), (0.9, 0.5, -2.6), frame, 0.12)
        finish(m, [glass, lamp], 128)
        g = mesh("pane")
        plate(g, oval(0, middle, wide - 0.45, tall - 0.45), glass, (0, middle), thick=0.42, dome=0.75)
        g.ball((1.5, 0, 1.9), (0.9, 1.5, 0.8), lamp, sides=10, rings=6)
        g.object()
    return build


# The painted scroll and globe together, from the rosette at the mount.
SPRAY = [(2.6, 0.2), (1.9, 2.0), (0, 2.6), (-2.0, 1.7), (-3.4, 0.6), (-4.4, 0.9), (-6.2, 0.2), (-8.2, -0.9), (-9.0, -2.8), (-9.1, -4.2), (-9.9, -5.4),
         (-9.8, -8.0), (-8.1, -9.8), (-5.9, -9.5), (-4.3, -8.0), (-3.6, -5.8), (-3.9, -4.6), (-2.9, -3.5), (-1.7, -3.1), (0, -2.5), (1.9, -1.7)]


def scroll_lamp(name, base, light, dark):
    """A leafy rosette and spray on the wall, and an arm that holds a globe."""
    def build():
        leaf = material(f"{name}.leaf.trim", base, 0.42, vary=(dark, 0.7, 0.6), grime=(dark, 0.7), wear=(light, 0.9), bevel=0.08).name
        bloom = material(f"{name}.bloom.paint", light, 0.38, vary=(base, 0.8, 0.45), grime=(base, 0.8), bevel=0.08).name
        globe = material(f"{name}.globe.glow", 0xF4F4F0, 0.3, glow=1).name
        m = mesh("mount")
        plate(m, SPRAY, leaf, (-4.2, -2.6), thick=0.25, dome=0.3)
        # A raised rib runs down the spray with a pair of side veins.
        m.tube([(0.5, 0, 0), (0.7, -2.6, -1.0), (0.75, -5.2, -2.6), (0.6, -6.6, -5.0), (0.4, -6.7, -7.6)], lambda t: 0.42 - 0.25 * t, leaf, sides=6)
        for a, h in ((-7.6, -1.2), (-4.6, -5.2)):
            m.tube([(0.6, -5.2, -2.6), (0.4, a, h)], lambda t: 0.28 - 0.16 * t, leaf, sides=5)
        # Eight petals round a boss.
        petal = lambda k, d: [(d, (k if i % 2 else k * 0.72) * cos(i * TAU / 16), (k if i % 2 else k * 0.72) * sin(i * TAU / 16)) for i in range(17)]
        band(m, [petal(2.35, 0.3), petal(2.2, 0.85), petal(1.2, 1.35), petal(0.02, 1.6)], bloom, (-9, 0, 0))
        arm = [(1.0, 0, 0.1), (2.0, -0.2, 1.3), (3.3, -0.8, 2.0), (4.6, -1.5, 1.9), (5.8, -1.9, 1.7), (6.5, -2.1, 0.9), (6.1, -2.0, 0.2), (5.6, -1.9, 0.6)]
        m.tube(arm, lambda t: 0.5 - 0.15 * t, leaf, sides=7)
        # A curl of leaf under the arm, and a leafy cap on the globe.
        m.tube([(1.2, 0, -0.6), (2.3, -0.4, -1.2), (3.0, -0.7, -0.4), (2.6, -0.5, 0.3)], lambda t: 0.42 - 0.24 * t, leaf, sides=6)
        c = Vector((4.8, -1.6, 0))
        ruff = lambda k, h: [(c.x + (k if i % 2 else k * 0.8) * cos(i * TAU / 14), c.y + (k if i % 2 else k * 0.8) * sin(i * TAU / 14), h) for i in range(15)]
        band(m, [ruff(2.4, -0.1), ruff(1.9, 0.9), ruff(0.8, 1.6), ruff(0.5, 2.3)], bloom, (c.x, c.y, -2))
        band(m, [ruff(2.4, -0.1), ruff(1.8, 0.4)], leaf, (c.x, c.y, -2), out=False)
        finish(m, [globe], 128)
        g = mesh("globe")
        g.ball((c.x, c.y, -1.5), 2.35, globe, sides=14, rings=9)
        g.object()
    return build


def fitting(build, covers, inferred):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": [*inferred, "sides away from the camera"]}


BLUE = ["10L47", "10L48", "10R46", "10R47", "08L20", "08R20"]
MODELS = {
    "wall-cone-lamp": fitting(cone_lamp("wall-cone-lamp"), ["28L22", "28R17"], ["backplate: the sprites show only the cup and its light"]),
    "wall-uplighter-blue": fitting(uplighter("wall-uplighter-blue", 0x4D8ADB, 0x4A6FC4, 7.1, 4.5, (-1, -1.1, 4.1, 3.3)), BLUE, ["the lit oval is a pane of glass"]),
    "wall-uplighter-white": fitting(uplighter("wall-uplighter-white", 0xDFDFDF, 0x8C8894, 5.6, 3.3, (-2.4, -1.7, 4.0, 3.3)), ["35R25"], ["the lit oval is a pane of glass"]),
    "wall-scroll-lamp-brass": fitting(scroll_lamp("wall-scroll-lamp-brass", 0x7C9222, 0xD8EA66, 0x2C4128), ["12L25", "12R23", "12R49"], ["spray of leaves behind the globe"]),
    "wall-scroll-lamp-silver": fitting(scroll_lamp("wall-scroll-lamp-silver", 0xA4BAD6, 0xF6F9FC, 0x4A6690), ["12L53"], ["spray of leaves behind the globe"]),
}
