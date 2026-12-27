"""Caged light tubes: the Laser Pod (W11) and the Energy Pod (W54), which is two
of them end to end. Drawn upright from the foot of the cup."""

from item_parts import *

USES = ["item_parts.py"]


def cage(m, look, cup, height, tube, top, collar, bulge, bar, rods, core, sides=20, seat_sides=12, offset=1):
    """cup and collar are (radius, height); top is where the collar starts."""
    chrome, wide = look.chrome, look.steel
    r, h = cup
    m.lathe([(h - 3, tube + 2), (h, tube + 5), (h, r - 4), (h - 4, r), (0, r), (0, r), (0, r - 14), (0, r - 14), (8, r - 18), (8, 0)], wide, axis="z", sides=sides, caps=False, flow=-1)
    m.lathe([(h - 3, tube + 2), (h - 3, 0)], look.gunmetal, axis="z", sides=seat_sides, caps=False, flow=1)
    c, ch = collar
    m.lathe([(top, 0), (top, c - 3), (top + 3, c), (top + ch - 3, c), (top + ch, c - 3), (top + ch, 0)], chrome, axis="z", sides=sides, caps=False, flow=1)
    m.lathe([(h - 4, tube), (top + 1, tube)], look.glass("tube", 0xB8BCA8, 0.30, 0.06), axis="z", sides=16, caps=False)
    gold = look.new("rod.trim", 0xE8B030, 0.3, 0.8, vary=(0xB87818, 3, 0.5))
    for k in range(rods):
        a = (k + 0.5) * TAU / rods
        m.lathe([(h - 4, tube * 0.055), (top + 1, tube * 0.055)], gold, axis="z", at=(tube * 0.78 * cos(a), tube * 0.78 * sin(a), 0), sides=5, caps=False)
    core(m, h - 4, top + 1)
    keys = [(0, r + offset, 3), (0.2, r + 1, h * 0.8), (0.42, lerp(r, bulge, 0.9), lerp(h, top, 0.26)), (0.6, bulge, lerp(h, top, 0.5)), (0.82, lerp(c, bulge, 0.66), lerp(h, top, 0.8)), (1, c + offset, top + ch * 0.3)]
    path = [curve(keys, i / (sides // 2 - 1)) for i in range(sides // 2)]
    for k in range(4):
        with moved(m, (90 * k + 22, "Z")):
            strap(m, chrome, [(0, -y, z) for y, z in path], (-1, 0, 0), bar, bar * 0.28)


def panel(m, look, radius, z, wide, high, rows, turn):
    """Raised plate with rows of indicator lamps."""
    with moved(m, (turn, "Z"), (0, -radius, z)):
        m.box((-wide / 2, -wide * 0.06, 0), (wide / 2, wide * 0.4, high), look.steel, wide * 0.05)
        lamp, off = look.glow("lamp", 0xFF3A5A, 1.6), look.black
        for i in range(4):
            for j in range(rows):
                x, up = (i - 1.5) * wide * 0.21, high * (j + 0.5) / rows
                m.lathe([(-wide * 0.055, wide * 0.07), (-wide * 0.10, wide * 0.05), (-wide * 0.10, 0)], lamp if (i + j) % 3 else off, at=(x, 0, up), sides=5, caps=False, flow=-1)


def laser():
    look = Look("megapol-laser-pod")

    def core(m, low, high):
        m.lathe([(low, 19), (high, 19)], look.glow("beam", 0xC8221E, 0.35), axis="z", sides=10, caps=False)
        m.ball((-22, -44, lerp(low, high, 0.52)), 8, look.glow("spark", 0xFFB030, 1.6), sides=7, rings=5)
        m.ball((-34, -40, lerp(low, high, 0.2)), 7, look.glow("arc", 0x7CB4FF, 1.4), sides=7, rings=5)

    m = begin("pod", 0.0105, (0, 0, 150))
    cage(m, look, (112, 54), 300, 70, 226, (88, 50), 130, 27, 8, core)
    m.lathe([(274, 50), (280, 48), (290, 56), (302, 56), (305, 52)], look.black, axis="z", sides=14)
    panel(m, look, 87, 236, 52, 32, 3, 67)
    done(m.object())


def energy():
    look = Look("energy-pod")

    def core(m, low, high):
        m.box((-9, -1.5, low), (9, 1.5, high), look.glow("cell", 0x7CE090, 0.8), 0)

    m = begin("pod_0", 0.0250, (0, 0, 150))
    # The narrow straps need to reach inside the flats of both 14-sided rings.
    cage(m, look, (44, 36), 150, 26, 114, (29, 18), 52, 9, 6, core, sides=14, seat_sides=14, offset=-1)
    neck = look.new("neck.dark", 0x3A0C0C, 0.4, 0.2, vary=(0x200606, 3, 0.6))
    m.lathe([(131, 21), (131, 21), (134, 21), (137, 18), (140, 21), (143, 18), (146, 21), (150, 18)], neck, axis="z", sides=12, caps=False)
    panel(m, look, 28, 117, 17, 12, 2, 67)
    m = m.object()
    done([m, place(m, "pod_1", turn=180, axis="X")])


MODELS = {
    "megapol-laser-pod": entry(laser, "MEGAPOL_LASER_POD", "top of the black plug"),
    "energy-pod": entry(energy, "ENERGY_POD", "inside of the cups"),
}
