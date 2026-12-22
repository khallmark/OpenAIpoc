"""Heavy Launcher missiles, plates W19 to W21: a coloured warhead over a ring of
silver boosters. Drawn nose up in pixels of the side views, from the tail."""

from item_parts import *

USES = ["item_parts.py"]


def around(m, count, radius, draw, first=0.0):
    for k in range(count):
        with moved(m, (first + 360 * k / count, "Z"), (0, -radius, 0)):
            draw(m)


def nozzle(m, look, size, neck, top):
    """Concertina bell, open to the tail."""
    mat = look.new("bell.plate", 0x857C6E, 0.46, 0.85, vary=(0x5E564A, 2.4, 0.6), grime=(0x14110D, 0.8), wear=(0xBDB4A4, 0.5))
    rows = [(0, size - 5), (0, size - 5), (0, size)]
    for k in range(3):
        z = 3 + k * top / 5
        rows += [(z + top / 12, size * (1 + 0.03 * (1 - k))), (z + top / 5.5, size * (0.90 - 0.03 * k))]
    m.lathe([*rows, (top * 0.82, neck * 1.25), (top, neck)], mat, axis="z", sides=20, caps=False, flow=1)
    n = 16
    ring = lambda z, r: [m.v((r * cos(i * TAU / n), r * sin(i * TAU / n), z)) for i in range(n)]
    rows = [ring(0, size - 5), ring(top * 0.5, neck * 1.2)]
    m.grid(rows, look.void, wrap=True, flip=True)
    m.cap(rows[-1], look.void, flip=True)


def gas():
    look = Look("heavy-launcher-ag-missile")
    m = begin("missile", 0.0122, (0, 0, 206))
    nozzle(m, look, 60, 22, 76)
    m.lathe([(74, 24), (76, 47), (76, 47), (210, 47)], look.olive, axis="z", sides=20)
    m.lathe([(196, 47), (200, 55), (200, 55), (206, 59), (256, 59), (262, 55), (262, 55), (264, 50)], look.chrome, axis="z", sides=24, caps=False)

    def waves(n, c, r):
        h = n.noise(1.5, 3, n.scaled((0.8, 0.8, 1.9)), 0.5, 0.8)
        return n.mix(n.ramp(h, 0.35, 0.65), rgb(0x747A18), c), r, (h, 0.06)

    m.lathe([(256, 55), (276, 57), (320, 58), (348, 57), (374, 49), (394, 34), (407, 16), (412, 0)], look.new("warhead.paint", 0x9CA42A, 0.30, 0.05, custom=waves), axis="z", sides=24, caps=False)
    around(m, 8, 56, lambda m: m.lathe([(78, 9), (78, 12.5), (84, 14), (185, 14), (206, 10), (222, 0)], look.chrome, axis="z", sides=8, caps=False))
    around(m, 8, 56, lambda m: m.lathe([(78, 9), (78, 0)], look.gunmetal, axis="z", sides=8, caps=False, flow=-1))
    done(m.object())


def explosive():
    look = Look("heavy-launcher-he-missile")
    m = begin("missile", 0.0132, (0, 0, 207))
    nozzle(m, look, 35, 19, 70)
    black, red = look.gunmetal, look.red
    m.lathe([(68, 20), (70, 38), (76, 43), (105, 46), (278, 47), (278, 47)], black, axis="z", sides=24)
    m.lathe([(278, 46.5), (279, 48.5), (302, 49), (302, 49), (303, 47.8), (303, 47.8), (304, 49), (320, 48.5), (345, 44), (372, 35), (394, 23), (408, 11), (414, 0)], red, axis="z", sides=24, caps=False)
    # Drop-shaped boosters: blunt at the tail, drawn out towards the nose.
    around(m, 8, 44, lambda m: m.lathe([(112, 0), (116, 8), (128, 11), (190, 9.5), (240, 6), (272, 0)], look.chrome, axis="z", sides=7, caps=False, squash=(1.0, 1.15)))
    around(m, 8, 45, lambda m: m.ball((0, 0, 97), 7.5, red, sides=6, rings=4), 22.5)
    done(m.object())


def fire():
    look = Look("heavy-launcher-in-missile")
    m = begin("missile", 0.0112, (0, 0, 190))
    orange, chrome, copper = look.orange, look.chrome, look.copper
    m.lathe([(248, 40), (256, 62), (266, 73), (282, 78), (346, 78), (360, 74), (369, 64), (373, 54), (373, 54), (384, 53), (396, 47), (405, 34), (410, 15)], orange, axis="z", sides=20)
    m.lathe([(400, 15), (411, 15), (414, 12)], chrome, axis="z", sides=6)
    m.lathe([(20, 38), (24, 42), (205, 42), (226, 36)], look.rust, axis="z", sides=12)
    m.lathe([(212, 40), (218, 50), (238, 52), (246, 46), (252, 40)], chrome, axis="z", sides=16, caps=False)

    def booster(m):
        m.lathe([(0, 12), (0, 16), (112, 16.5), (138, 11), (152, 5)], chrome, axis="z", sides=8, caps=False)
        m.lathe([(0, 12), (0, 0)], look.gunmetal, axis="z", sides=8, caps=False, flow=-1)
        m.tube([(0, 0, 148), (0, 1, 176), (0, 10, 204), (0, 26, 224)], 5.5, copper, sides=5, caps=False)

    # Four groups of three, as in the end view.
    for k in range(4):
        for d in (-25, 0, 25):
            with moved(m, (90 * k + d, "Z"), (0, -74 if d else -80, 0)):
                booster(m)
    done(m.object())


MODELS = {
    "heavy-launcher-ag-missile": entry(gas, "HEAVY_LAUNCHER_AG_MISSILE", "inside of the nozzle"),
    "heavy-launcher-he-missile": entry(explosive, "HEAVY_LAUNCHER_HE_MISSILE", "inside of the nozzle"),
    "heavy-launcher-in-missile": entry(fire, "HEAVY_LAUNCHER_IN_MISSILE", "tail ends of the boosters"),
}
