"""Grenades with the pull-ring fuze: Alien Gas, Incendiary and PSI.

Plates W27, W59 and W31 show the same cross pin and doubled ring on a metal
head. The origin is the middle of the body, where the hand closes."""

from item_parts import *

USES = ["item_parts.py"]


def fuze(m, look, z, size, turn, ring, tilt, head="chrome"):
    """Cross pin and doubled pull ring at height z. ring is where its middle
    hangs, tilt leans it towards the viewer of the plate."""
    chrome, red = look.chrome, look.red
    with moved(m, (0, 0, z), (turn, "Z")):
        m.lathe([(-66 * size, 8 * size), (-60 * size, 11 * size), (50 * size, 11 * size), (50 * size, 6 * size), (63 * size, 6 * size)], chrome, axis="x", sides=8)
        m.lathe([(-69 * size, 7 * size), (-65 * size, 7 * size)], look.black, axis="x", sides=8)
    r, n = 31 * size, 24
    with moved(m, ring, (tilt, "X")):
        m.tube([(r * cos(a), r * sin(a), lerp(-7, 7, i / n) * size) for i in range(n + 1) for a in [i * 2 * TAU / n + 0.6]], 7.2 * size, red, sides=6)


def alien_gas():
    look = Look("alien-gas-grenade")
    unit = 2.9 / 534  # the cage is 534 pixels wide in the W27 top view

    def bands(n, c, r):
        # Black meridians lie under the two hoops.
        x, y = split(n)[:2]
        d = n.math("MINIMUM", n.math("ABSOLUTE", x), n.math("ABSOLUTE", y))
        edge = n.math("ADD", d, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(9, 3), 0.5), 0.015))
        band = n.math("SUBTRACT", 1.0, n.ramp(edge, 0.135, 0.15))
        moss = n.ramp(n.noise(2.6, 6, rough=0.7), 0.46, 0.66)
        return n.mix(band, n.mix(moss, c, rgb(0x4C520E)), rgb(0x101216)), n.math("SUBTRACT", r, n.math("MULTIPLY", band, 0.08)), (n.math("MULTIPLY", band, -1.0), 0.012)

    shell = look.new("shell.paint", 0x7E8610, 0.34, 0.1, custom=bands, grime=(0x20220A, 0.6))
    chrome = look.chrome
    body = begin("body", unit)
    body.ball((0, 0, 0), 195, shell, sides=20, rings=10)
    body.lathe([(-250, 11), (-207, 11), (-207, 24), (-185, 30)], chrome, axis="z", sides=8)
    body.lathe([(150, 88), (168, 88), (176, 97), (190, 97), (196, 88), (197, 75), (215, 72), (242, 60), (300, 53), (326, 49), (334, 41)], chrome, axis="z", sides=14)
    fuze(body, look, 289, 1.9, -24, (108, -112, 268), 16)
    body = body.object()
    # One hoop and one hub, placed again around the axis.
    arc = begin("hoop_0", unit)
    n, gap = 24, math.radians(12)
    arc.tube([(250 * sin(a), 0, 250 * cos(a)) for a in [lerp(gap, TAU - gap, i / n) for i in range(n + 1)]], 17, chrome, sides=5)
    arc = arc.object()
    hub = begin("hub_0", unit)
    hub.lathe([(165, 70), (188, 70), (207, 46), (207, 12), (240, 12)], chrome, axis="x", sides=10, flow=1)
    hub = hub.object()
    done([body, arc, hub, place(arc, "hoop_1", turn=90)] + [place(hub, f"hub_{i}", turn=90 * i) for i in (1, 2, 3)])


def incendiary():
    look = Look("incendiary-grenade")
    rust, chrome = look.rust, look.chrome
    m = begin("body", 0.0104, (0, 0, 122))
    # A doubled valley keeps each rib crisp.
    ribs = lambda z: [s for k in range(4) for s in ((z + 13 * k, 71), (z + 13 * k, 71), (z + 13 * k + 6.5, 77.5))] + [(z + 52, 71), (z + 52, 71)]
    m.lathe([(6, 71), *ribs(35), *ribs(157), (238, 71)], rust, axis="z", sides=20, caps=False)
    m.lathe([(8, 72), (6, 77), (1, 77), (-2, 73), (-1, 66), (3, 60), (3, 0)], chrome, axis="z", sides=20, caps=False, flow=-1)
    m.lathe([(234, 72), (237, 78), (243, 78), (247, 74), (245, 68), (236, 65), (236, 0)], chrome, axis="z", sides=20, caps=False, flow=1)
    m.lathe([(236, 45), (241, 40), (318, 28), (323, 25)], look.iron, axis="z", sides=14)
    fuze(m, look, 296, 0.95, -6, (52, -28, 278), 48)
    done(m.object())


def psi():
    look = Look("psi-grenade")

    def marble(n, c, r):
        s = n.noise(3.4, 6, rough=0.75, distort=0.6)
        return n.mix(n.ramp(s, 0.58, 0.7), n.mix(n.ramp(s, 0.3, 0.5), rgb(0x10101E), c), rgb(0x4A3A1A)), r, (s, 0.004)

    shell = look.new("shell.paint", 0x0A0A0D, 0.16, 0.1, custom=marble)
    chrome = look.chrome
    m = begin("body", 0.0078)
    for x in (-1, 1):
        for y in (-1, 1):
            m.ball((38 * x, 38 * y, 0), (66, 66, 138), shell, sides=12, rings=9)
    m.lathe([(-26, 96), (-26, 106), (-19, 113), (19, 113), (26, 106), (26, 96)], chrome, axis="z", sides=32, power=0.62)
    m.lathe([(96, 52), (110, 50), (190, 36), (196, 32)], chrome, axis="z", sides=14)
    fuze(m, look, 166, 1.05, 0, (78, -34, 164), 14)
    done(m.object())


MODELS = {
    "alien-gas-grenade": entry(alien_gas, "ALIEN_GAS_GRENADE", "back of the fuze head", "foot under the sphere"),
    "incendiary-grenade": entry(incendiary, "INCENDIARY_GRENADE", "underside"),
    "psi-grenade": entry(psi, "PSI-GRENADE", "underside", "back of the fuze head"),
}
