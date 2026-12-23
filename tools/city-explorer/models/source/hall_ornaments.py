"""A crystal ball on a stack of turned wooden rings, and a blue golf bag on
folding legs."""

from statue_parts import *

RINGS = [(4.4, 0), (5.7, 0.4), (6.2, 1.4), (5.9, 2.3), (5.2, 2.7), (5.8, 3.2), (6.25, 4.2), (5.95, 5.2), (5.25, 5.6), (6, 6.1), (6.55, 7.2), (6.5, 8.2), (6.1, 8.8), (5.5, 9)]


def wood(name):
    def grain(n, c, r):
        g = n.noise(1.0, 3, n.scaled((0.5, 0.5, 2.4)), 0.5, 0.6)
        return n.mix(n.math("MULTIPLY", n.ramp(g, 0.42, 0.66), 0.45), c, rgb(0xB4602E)), r, (g, 0.02)
    return coat(name, 0x8A4424, 0.3, custom=grain, grime=(0x301408, 0.7), bevel=0.1, grime_size=1.2)


def stand():
    R = "amber-stand"
    ring, groove = wood(f"{R}.ring.grip"), coat(f"{R}.groove.dark", 0x4A2412, 0.5, bevel=0.05)
    amber = lacquer(f"{R}.ball.paint", 0xF0CC62, 0.06, 0xC37528, 0)
    m = Prop()
    m.turned([(r, z * T) for r, z in RINGS], lambda k: groove if k in (3, 4, 7, 8) else ring, 18)
    r, rows = 5.4, 8
    m.turned([(max(0, r * cos(t)), 8.6 * T + r * sin(t)) for t in ((-0.05 + i / rows * 0.55) * pi for i in range(rows + 1))], amber, 20)
    finish(m, angle=60)


def golf():
    R = "golf-bag"
    cloth = coat(f"{R}.cloth.suit", 0x3C64C8, 0.55, vary=(0x2C4EA8, 0.6, 0.4), grime=(0x0C1879, 0.5))
    pocket = coat(f"{R}.pocket.suit", 0x3449CB, 0.55, grime=(0x0C1879, 0.6))
    trim = coat(f"{R}.rim.dark", 0x10184A, 0.4)
    steel, club = metal(f"{R}.club.trim", 0xD7D7DB, 0.16), lacquer(f"{R}.wood.paint", 0x28201E, 0.2)
    m = Prop()
    up = lambda *p: (p[0], p[1], p[2] * T)
    with m.at((1, -0.5, 0)):
        turned = lambda rows, mat: m.turned([(r, z * T) for r, z in rows], mat, 16)
        turned([(2.4, 1), (2.75, 1.15), (2.75, 1.9), (2.6, 1.95)], trim)
        turned([(2.6, 1.9), (2.7, 2.1), (2.7, 8.2), (2.6, 8.4)], cloth)
        turned([(2.75, 8.35), (2.95, 8.5), (2.95, 9.3), (2.75, 9.45), (2.5, 9.4), (2.4, 8.9), (0, 8.8)], trim)
        # Side pocket, a carrying strap and three legs.
        m.box((-1.5, 2, 2.6 * T), (1.5, 3.7, 6.2 * T), pocket, 0.5)
        strap = [(0, 2.6, -0.4, 8.4 * T), (1, 3.5, -0.6, 7.2 * T), (2, 3.6, -0.6, 5.2 * T), (3, 2.6, -0.4, 3.8 * T)]
        m.tube([curve(strap, i / 3) for i in range(10)], 0.28, trim, sides=6)
        for a in (0.5, 2.6, 4.7):
            m.tube([(2.2 * cos(a), 2.2 * sin(a), 2.2 * T), (4.4 * cos(a), 4.4 * sin(a), 0.3)], 0.24, steel, sides=6)
        # Clubs: a shaft and an angled head each, two of them woods.
        for i, (x, y, z, yaw) in enumerate(((-1.4, -0.9, 12, 20), (0.3, -1.6, 12.6, 75), (1.5, -0.2, 12.1, 140), (-0.2, 0.3, 13, 200), (-1.5, 1, 12.2, 260), (1, 1.4, 11.8, 320))):
            m.tube([up(x * 0.7, y * 0.7, 8.9), up(x, y, z)], 0.17, steel, sides=5)
            with m.at(up(x, y, z), yaw):
                if i % 3 == 1:
                    m.ball((0.5, 0, 0.1), (1.2, 0.9, 0.8), club, sides=10, rings=6)
                else:
                    m.box((-0.35, -0.3, -0.7), (1.6, 0.3, 0.9), steel, 0.14)
    finish(m, angle=40)


USES = ["statue_parts.py"]
MODELS = {
    "amber-stand": prop(stand, ["06F41"], ["back"]),
    "golf-bag": prop(golf, ["06F5"], ["back", "pocket, strap and legs", "that the object is a golf bag"]),
}
