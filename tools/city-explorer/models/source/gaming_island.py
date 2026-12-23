"""Eight-sided gaming table on a pedestal, two tiles square. Every side is a station:
a sloping desk of keys, a small upright display, and a pale fin on each side of it.
The sprite shows the front ones; the rest repeat them."""

from arcade_gym_parts import *
from casino_parts import Screens

USES = ["arcade_gym_parts.py", "casino_parts.py"]


def ring(r, z):
    c = r / cos(pi / 8)
    return [(c * cos((i + 0.5) * TAU / 8), c * sin((i + 0.5) * TAU / 8), z * H) for i in range(8)]


def staves(other, count, share, deep=0.08):
    """Upright bars all round: share of each step stays in the main colour."""
    def paint(n, c, r):
        p = n.new("SeparateXYZ", {"Vector": n.pos}).outputs
        # Measure along the flat side, so that the bars keep one width.
        a = n.math("ARCTAN2", p["Y"], p["X"])
        side = n.math("MULTIPLY", n.math("ROUND", n.math("DIVIDE", a, TAU / 8)), TAU / 8)
        u = n.math("DIVIDE", n.math("TANGENT", n.math("SUBTRACT", a, side)), 2 * math.tan(pi / 8))
        t = n.math("PINGPONG", n.math("MULTIPLY", n.math("ADD", u, 0.5), count), 0.5)
        k = n.ramp(t, 0.5 - share / 2 - 0.04, 0.5 - share / 2 + 0.04)
        return n.mix(k, rgb(other), c), r, (k, deep)
    return paint


def island():
    mat = surface("gaming-island")
    pedestal = mat("pedestal", "dark", 0x343437, 0.5, 0.2, custom=staves(0x0E0E0F, 3, 0.7))
    under = mat("under", "dark", 0x202020, 0.7, bevel=0)
    skirt = mat("skirt", "paint", 0x96432F, 0.45, custom=staves(0x30180F, 8, 0.6))
    edge = mat("edge", "trim", 0x969696, 0.35, 0.5, bevel=0.15)
    desk = mat("desk", "plate", 0x8A968E, 0.45, 0.1, bevel=0.1)
    shell = mat("shell", "plate", 0x798686, 0.45, 0.15, bevel=0.15)
    fin = mat("fin", "paint", 0xC4C6C4, 0.35, bevel=0.15)
    keys = {
        "t": mat("board", "paint", 0x967149, 0.5, bevel=0), "y": mat("yellow", "paint", 0xEBD718, 0.35, bevel=0),
        "o": mat("orange", "paint", 0xEF7D34, 0.35, bevel=0), "p": mat("pad", "plate", 0xA2AEAE, 0.45, bevel=0),
        "w": mat("white", "paint", 0xD2D2D2, 0.35, bevel=0), "k": mat("black", "dark", 0x3A3C3C, 0.45, bevel=0),
    }
    lights = (("y", "amber", 0xEBD718, 1.2), ("o", "orange", 0xEF7D34, 1.2), ("g", "green", 0x349251, 1.1), ("r", "red", 0xE02412, 1.3),
              ("m", "magenta", 0xC33892, 1.2), ("c", "cyan", 0x65C3AA, 1.1))
    # The map viewer pulses what blinks and plays a game on each screen. Some screens
    # lie over a tile edge, so each has its own clock.
    lamp = {k: mat(f"blink-{name}", "glow", c, glow=g) for k, name, c, g in lights}
    m = Mesh("gaming-island")
    screens = Screens(m, mat)
    games = (("poker", 0x3C5CB4), ("blackjack", 0x349251), ("reels", 0xDBC7B6))
    loft(m, [ring(11.6, 0), ring(11.6, 8.4), ring(12.6, 8.8), ring(19.4, 9.9), ring(19.8, 10), ring(19.8, 12.4), ring(19.9, 12.5), ring(19.9, 12.9),
             ring(19.2, 13), ring(9.4, 14.4), ring(8.4, 16.3), ring(5.2, 16.6)],
         lambda b: [pedestal, under, under, under, skirt, edge, edge, edge, desk, shell, shell][b])
    desks = (["ttttttt", "tytotyt", "ttttttt", "totytot", "ttttttt"], ["pppppp", "pwkwkp", "pkwkwp", "pwkwkp", "pppppp"])
    for i in range(8):
        with moved(m, turn(45 * i)):
            xf, n = slope((-18.9, 13.05 * H), (-9.7, 14.4 * H))
            with moved(m, xf):
                # The desk narrows toward the middle, so its keys do too.
                picture(m, 5.7, n - 0.5, desks[i % 2], keys, 0.1, lambda x, y: (x * (1 - 0.42 * (y + n) / (2 * n)), y))
            xf, n = slope((-9.4, 14.4 * H), (-8.4, 16.3 * H))
            with moved(m, xf):
                quad(m, -3.1, 0.25 - n, 3.1, n - 0.25, edge, 0.05)
                # Wide and low, so only the middle of the picture shows: the cards or the reels.
                game, color = games[i % 3]
                screens.add(f"{game}-{i // 3 + 1}", color, 1.0, 3.0, n - 0.3, 0.12, (0.21, 0.79))
        # Fins from the rim to the middle, rising inward.
        with moved(m, turn(45 * i + 22.5)):
            rows = [[m.v((x, -y, z)) for x, z in ((-b, 21.0), (b, 21.0), (a, t * H - 0.5), (0, t * H), (-a, t * H - 0.5))]
                    for y, t, a, b in ((20.5, 13.2, 0.35, 0.5), (16, 14.2, 0.75, 1.2), (10.4, 16.1, 1, 1.5), (7, 16.8, 0.7, 0.9))]
            m.grid(rows, fin, wrap=True, smooth=False, flip=True)
            m.cap(rows[0], fin)
            m.cap(rows[-1], fin, flip=True)
    # A turret of coloured lamps.
    m.lathe([(26.8, 5.2), (27.6, 4.9), (27.9, 3.4), (28.6, 3.2), (28.75, 2.4)], edge, axis="z", sides=16)
    for i, k in enumerate("rygomcry"):
        m.lathe([(27.5, 0.78), (28.4, 0.68), (28.8, 0.3)], lamp[k], axis="z", at=(4.2 * cos(i * TAU / 8), 4.2 * sin(i * TAU / 8), 0), sides=8)
    m.lathe([(28.6, 1.55), (29.05, 1.3), (29.3, 0.6)], lamp["r"], axis="z", sides=12)
    screens.finish(1024, 4.0)


MODELS = {"gaming-island": entry(island, [f"{s}F{n + i}" for s, n in (("05", 80), ("08", 238)) for i in range(4)], "far stations", "underside")}
