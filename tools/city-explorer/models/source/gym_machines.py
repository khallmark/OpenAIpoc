"""Exercise bikes and the treadmill."""

from arcade_gym_parts import *

USES = ["arcade_gym_parts.py"]


def bike(name, rounded):
    """The sprites round the housing under the saddle in one facing and under the handlebars in the other."""
    def build():
        mat = surface(name)
        body = mat("housing", "paint", 0x0F1012, 0.32, 0.1, bevel=0.3)
        rail = mat("rail", "trim", 0xA2AEAE, 0.25, 0.8)
        bronze = mat("leg", "plate", 0xBA6128, 0.35, 0.45, bevel=0.15)
        foot = mat("foot", "grip", 0xD2BCAA, 0.6, bevel=0.1)
        grip = mat("grip", "grip", 0x3A3A3C, 0.75, bevel=0.1)
        seat = mat("saddle", "suit", 0x8A9AA2, 0.5, vary=(0x98A6AE, 0.6, 0.5), bevel=0.2)
        m = Mesh(name)
        s = 1 if rounded == "saddle" else -1
        line = [(-6.4, 0.9), (-6.6, 1.6), (-6.6, 5.7), (-5.6, 6.7), (-2, 6.8), (2.6, 6.6), (4.7, 5.9), (6.1, 4.3), (6.5, 2.7), (6, 1.3), (5.4, 0.8)]
        m.prism([(s * x, z * H) for x, z in line], -3.1, 3.1, body, axis="y", bevel=0.35)
        for t in (-1, 1):
            # A steel rail follows the top edge; the legs stand outside it.
            m.tube([(s * -6.3, t * 3.1, 6.2 * H), (s * 1.8, t * 3.2, 6.1 * H), (s * 5.6, t * 3.1, 3.6 * H)], 0.38, rail, sides=5)
            for x in (-4.9, 4.3):
                m.lathe([(0, 1.45), (0.8, 1.3), (0.8, 1.3)], foot, axis="z", at=(s * x, t * 3.4, 0), sides=8, caps=False)
                m.lathe([(0.8, 1.26), (7.6, 1.2), (8.5, 0.55)], bronze, axis="z", at=(s * x, t * 3.4, 0), sides=8)
            y = t * 3.0
            m.lathe([(y, 1.6), (y + t * 0.7, 1.55), (y + t * 0.95, 0.9)], bronze, axis="y", at=(-0.6 * s, 0, 5.9), sides=10, flow=t)
            # The cranks point opposite ways.
            c = (-0.6 * s + t * 1.2, 5.9 - t * 2.1)
            m.tube([(-0.6 * s, t * 4.1, 5.9), (c[0], t * 4.2, c[1])], 0.34, rail, sides=5)
            slab(m, (c[0] - 0.85, min(t * 4.1, t * 5.6), c[1] - 0.35), (c[0] + 0.85, max(t * 4.1, t * 5.6), c[1] + 0.35), foot)
        # Handlebars on a raked stem.
        m.tube([(-2.6, 0, 10.6), (-4.3, 0, 15.0), (-5.4, 0, 18.6)], lambda t: 0.62 - 0.15 * t, rail, sides=7)
        m.tube([(-4.5, -5.8, 18.8), (-5.4, -4.2, 18.8), (-5.4, 4.2, 18.8), (-4.5, 5.8, 18.8)], 0.46, rail, sides=6)
        for t in (-1, 1):
            m.tube([(-4.95, t * 5.0, 18.8), (-4.1, t * 6.5, 18.8)], 0.66, grip, sides=7)
        m.lathe([(10.5, 0.62), (14.4, 0.58)], rail, axis="z", at=(3.7, 0, 0), sides=7, caps=False)
        # The saddle is broad behind and narrow in front.
        half = [(-0.2, 0.5), (1.0, 0.95), (2.6, 1.4), (4.4, 2.5), (5.9, 2.6), (6.6, 1.5)]
        ring = lambda z, g: [(3.4 + (x - 3.4) * g, -w * g, z) for x, w in half] + [(3.4 + (x - 3.4) * g, w * g, z) for x, w in half[::-1]]
        smooth_loft(m, [ring(14.0, 0.62), ring(14.9, 0.98), ring(15.8, 1.0), ring(16.5, 0.74)], seat)
        finish(m)
    return build


def treadmill():
    mat = surface("treadmill")
    base = mat("base", "plate", 0x515555, 0.5, 0.4, bevel=0.08)
    belt = mat("belt", "grip", 0xCC5A82, 0.75, vary=(0xC04E76, 0.5, 0.5), bevel=0.15)
    red = mat("edge", "paint", 0xCB1C0C, 0.4, bevel=0.1)
    wall = mat("wall", "paint", 0x0F1012, 0.35, 0.1, bevel=0.22)
    trim = mat("trim", "paint", 0x0A2AC4, 0.35, bevel=0.15)
    yellow = mat("mark", "paint", 0xEBD718, 0.4, bevel=0.1)
    hoop = mat("hoop", "trim", 0x4D8ADB, 0.3, 0.3)
    m = Mesh("treadmill")
    slab(m, (-6.1, -11.6, 0), (6.1, 11.6, 0.9), base)
    # The belt climbs between two solid walls. The runner gets on at the front.
    line = [(-11, 1.4), (-11.4, 2.4), (-10.9, 3.4), (9.6, 6.0), (10.2, 5.2), (10, 1.4)]
    m.prism(line, -3.6, 3.6, red, axis="x", bevel=0)
    m.prism([(y * 1.012, z + (0.16 if z > 3 else 0)) for y, z in line], -2.6, 2.6, belt, axis="x", bevel=0)
    for s in (-1, 1):
        x0, x1 = sorted((s * 3.6, s * 6.0))
        m.prism([(-11.2, 0.8), (-11.2, 5.7), (-9.8, 7.3), (6.4, 8.6), (9.2, 10.4), (11.2, 10.1), (11.2, 0.8)], x0, x1, wall, axis="x", bevel=0)
        m.tube([(s * 4.8, -11.15, 5.9), (s * 4.8, -9.8, 7.45), (s * 4.8, 6.4, 8.75)], 0.5, trim, sides=6)
        slab(m, (x0 - 0.12, -11.75, 1.1), (x1 + 0.12, -10.9, 2.4), trim)
        slab(m, (x0 + 0.25, -11.6, 2.4), (x1 - 0.25, -10.9, 4.0), yellow)
        slab(m, (x0 + 0.25, -11.6, 4.0), (x1 - 0.25, -10.9, 5.6), red)
        # A grip block stands on the far end of each wall.
        m.box((x0, 8.4, 9.9), (x1, 10.9, 13.0), trim, 0.35)
        quad_front(m, (x0 + 0.4, x1 - 0.4), 8.36, (10.6, 11.9), yellow)
    m.tube([(-3.2, 7, 4.9), (-3.2, 7, 21), (-2.6, 7, 22.7), (-1.3, 7, 23.6), (1.3, 7, 23.6), (2.6, 7, 22.7), (3.2, 7, 21), (3.2, 7, 4.9)], 0.66, hoop, sides=7)
    finish(m)


def quad_front(m, x, y, z, mat):
    m.f([m.v(p) for p in ((x[0], y, z[0]), (x[1], y, z[0]), (x[1], y, z[1]), (x[0], y, z[1]))], mat, False)


MODELS = {
    "exercise-bike": entry(bike("exercise-bike", "saddle"), ["02F73", "04F48"], "far side", "underside"),
    "exercise-bike-round-front": entry(bike("exercise-bike-round-front", "bars"), ["02F74", "04F49", "10F170"], "far side", "underside"),
    "treadmill": entry(treadmill, ["03F183", "03F182"], "head end", "underside"),
}
