"""Lengths of broken people tube round the landed ships, one tile each so that
they meet in any order, and the slatted ramps."""

from ufo_fitting_parts import *

USES = SHARED
R, H, E = 33.0, 35.2, 12.0  # the tube's radius, the height of its axis, half a tile
LEAN = math.asin(E / R)


def shell(m, glass, hoop, mid, floor, start, end, steps, joints=()):
    """An arc of the tube, seen along y. mid is the x of its axis and floor the
    height of the tile. Raised hoops close both ends of the tile."""
    loop = [(-E, -0.9), (-E, 0.9), (-10.6, 0.9), (-10.6, 0.5), (10.6, 0.5), (10.6, 0.9), (E, 0.9), (E, -0.9), (10.6, -0.9), (10.6, -0.5), (-10.6, -0.5), (-10.6, -0.9)]
    keep = lambda v, a, b: max(a, min(b, v))

    def at(i, y, d):
        a = lerp(start, end, i / steps)
        return (keep(mid + (R + d) * sin(a), -E, E), y, keep(H - (R + d) * cos(a) - floor, 0.0, LEVEL - 0.01))
    # Going up the left of the ring and down the right are opposite ways round.
    flip = end < start
    for k, (a, b) in enumerate(zip(loop, loop[1:] + loop[:1])):
        rows = [[m.v(at(i, *q)) for q in (a, b)] for i in range(steps + 1)]
        for i in range(steps):
            mat = glass if k in (3, 9) and i not in joints else hoop
            m.grid(rows[i:i + 2], mat, flip=flip)
    for i, way in ((0, -1), (steps, 1)):
        a, s = lerp(start, end, i / steps), way * (1 if end > start else -1)
        patch(m, [at(i, *q) for q in loop], (s * cos(a), 0, s * sin(a)), hoop)


def surfaces(p, tones):
    """tones are (colour, from height, to height), painted over the first."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        for tone, low, high in tones[1]:
            s.over(s.ramp(s.z, low, high), tone, 0.85)
        s.over(s.blot(0.12, 0.45, 0.7), tones[2], 0.35)
        return s.done(0.05)
    material(f"{p}.visor", tones[0], 0.36, 0.0, custom=paint, bevel=0)
    material(f"{p}.trim", 0x5C3A1C, 0.55, 0.6, vary=(0x3A2A18, 0.5, 0.6), bevel=0.1)
    return f"{p}.visor", f"{p}.trim"


SEA = (0x1B5A5A, [], 0x123F42)


def foot(p, tones):
    """Where the wall of the tube rises from its base plate. The tube is on the
    +x side."""
    m = ground(p)
    glass, hoop = surfaces(p, tones)
    metal = steel(p, "plate", 0x4A443A, 0.5, 0.6, 0x5E574A)
    shell(m, glass, hoop, 24, 0, -LEAN, -math.acos((H - 32.0) / R), 7, joints=(6,))
    m.box((-E, -E, 0), (E, E, 1.3), metal, 0)
    m.box((10.4, -E, 1.3), (E, E, 3.6), hoop, 0)
    for y in (-11.9, 10.9):
        m.prism([(-7.4, 1.3), (10.4, 1.3), (10.4, 4.0), (3.0, 6.0), (-2.6, 11.0)], y, y + 1.0, metal, axis="y", bevel=0)
    finish(m)


def piece(p, mid, floor, start, end, steps, tones=SEA):
    m = ground(p)
    shell(m, *surfaces(p, tones), mid, floor, start, end, steps)
    finish(m, 256)


def ramp():
    """Two tiles long, climbing one storey toward -y."""
    p = "ufo-slatted-ramp"
    m = ground(p)
    slat, back = steel(p, "plate", 0x77725C, 0.5, 0.6, 0x9A9474), steel(p, "dark", 0x3E372C, 0.6, 0.5, 0x51483A)
    z = lambda y: (9.7 - y * 0.395) * T
    count, step = 15, 47.4 / 15
    m.prism([(-23.9, z(-23.9) - 2.2), (23.9, max(0.0, z(23.9) - 2.2)), (23.9, z(23.9) - 0.9), (-23.9, z(-23.9) - 0.9)], -11.2, 11.2, back, bevel=0)
    for i in range(count):
        y = -23.7 + i * step
        a, b = y + 0.15, y + step * 0.64
        m.prism([(a, max(0.0, z(a) - 1.2)), (b, max(0.0, z(b) - 1.2)), (b, z(b) + 0.15), (a, z(a) + 0.35)], -11.3, 11.3, slat, bevel=0.14)
    for x in (-11.95, 11.15):
        m.prism([(-23.9, z(-23.9) - 2.4), (23.9, 0.0), (23.9, z(23.9) + 0.5), (-23.9, z(-23.9) + 0.5)], x, x + 0.8, back, bevel=0.1)
    finish(m, tiles=(1, 2))


SPRING = math.pi - LEAN  # where the crown meets the sides
WAIST = math.acos((H - LEVEL) / R)
SKY = (0x35A494, [(0x4F7F9C, 17, 23), (0x1E5F4E, 26, 31)], 0x4FB8A4)
MODELS = {
    "ufo-tube-foot": (lambda: foot("ufo-tube-foot", (SEA[0], [(0x241C18, 9.0, 3.0)], SEA[2])), prop("51F209 51F210", inferred=["the outside of the base"])),
    "ufo-tube-foot-teal": (lambda: foot("ufo-tube-foot-teal", SKY), prop("57F210 57F211", inferred=["the outside of the base"])),
    "ufo-tube-side": (lambda: piece("ufo-tube-side", 24, LEVEL, -WAIST, -SPRING, 9, (SEA[0], [(0x241C18, 15, 4)], SEA[2])), prop("51F207 51F208")),
    "ufo-tube-crown": (lambda: piece("ufo-tube-crown", 0, 2 * LEVEL, SPRING, TAU - SPRING, 6), prop("51F205")),
    "ufo-tube-floor": (lambda: piece("ufo-tube-floor", 0, 0, -LEAN, LEAN, 6), prop("51F206")),
    "ufo-slatted-ramp": (ramp, prop("57F213 57F214 57F215 57F216", inferred=["the underside"])),
}
