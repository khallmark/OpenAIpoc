"""Living ammunition: Brainsucker Pod (W57) and Entropy Pod (W58)."""

from item_parts import *

USES = ["item_parts.py"]


def brainsucker():
    look = Look("brainsucker-pod")

    def rind(n, c, r):
        """Gold crown over dark green, stippled all over."""
        z = split(n)[2]
        s = n.noise(3.0, 3)
        t = n.ramp(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.9)), 0.0, 1.8)
        h = n.noise(17.0, 3, n.scaled((1.0, 1.0, 0.6)))
        c = n.mix(t, rgb(0x15220E), c)
        return n.mix(n.math("MULTIPLY", n.ramp(h, 0.4, 0.7), 0.35), c, rgb(0x0C1406)), r, (h, 0.02)

    skin = look.new("rind.hide", 0xB48A34, 0.36, 0.0, custom=rind, grime=(0x060A04, 0.4))
    vein = look.new("vein.skin", 0x9A6228, 0.36, 0.0, vary=(0x5E3812, 3.0, 0.6), grime=(0x120A04, 0.6))
    wart = look.new("wart.skin", 0x7E7434, 0.4, 0.0, vary=(0x4E5020, 3.0, 0.6), grime=(0x0C1006, 0.7))
    m = begin("pod", 0.0110, (0, 0, 130))
    body = [(0, 0), (4, 50), (16, 98), (40, 137), (72, 157), (100, 158), (140, 143), (185, 118), (225, 93), (254, 69), (274, 42), (282, 20), (284, 0)]
    m.lathe(body, skin, axis="z", sides=22, caps=False, flow=1)

    def on(a, z, lift=0.0):
        r = next(lerp(r0, r1, (z - z0) / (z1 - z0)) for (z0, r0), (z1, r1) in zip(body, body[1:]) if z0 <= z <= z1) + lift
        return (r * sin(math.radians(a)), -r * cos(math.radians(a)), z)

    def branch(path, thick):
        m.tube([on(a, z, 0.5) for a, z in path], lambda t: thick * (1 - 0.8 * t), vein, sides=5 if thick > 5 else 4)

    # Creepers climb from the foot and fork, as on the front of the plate.
    for turn, count in ((0, 11), (128, 5), (243, 6)):
        for path, thick in (
            ([(28, 12), (26, 45), (29, 80), (24, 115), (12, 150), (3, 180), (4, 205), (-9, 232)], 7),
            ([(27, 95), (38, 120), (40, 145), (50, 168)], 4.5), ([(28, 62), (44, 82), (50, 105), (58, 118)], 4.5),
            ([(8, 165), (15, 190), (11, 212)], 3), ([(3, 185), (-10, 200), (-14, 216)], 3),
            ([(26, 50), (8, 62), (-6, 58), (-18, 66), (-22, 88)], 4.5), ([(-6, 58), (-9, 40), (-2, 22)], 3.5), ([(8, 62), (13, 84), (6, 98)], 3.5),
            ([(-8, 95), (-14, 112), (-6, 126), (-12, 146)], 4), ([(-38, 20), (-36, 50), (-46, 76), (-40, 104)], 4.5), ([(-37, 48), (-54, 66), (-62, 92)], 4),
        )[:count]:
            branch([(a + turn, z) for a, z in path], thick)
    # Pores with raised lips, and blunt thorns.
    for a, z, r in ((-22, 168, 13), (-36, 148, 11), (-26, 34, 12), (36, 172, 12), (-58, 102, 11), (70, 60, 11), (100, 130, 13), (92, 40, 10), (150, 150, 12), (190, 60, 12), (205, 140, 13), (232, 95, 11), (275, 150, 12), (285, 55, 11)):
        p = Vector(on(a, z))
        nz = 0.55 if z > 110 else (-0.3 if z < 60 else 0.1)
        with moved(m, tuple(p), (a, "Z"), (-math.degrees(math.atan(nz)), "X")):
            m.lathe([(8, r * 1.25), (-5, r), (-5, r * 0.62), (1, 0)], wart, sides=6, flow=-1)
    for a, z, r in ((-30, 108, 13), (12, 92, 12), (64, 98, 10), (-75, 45, 10), (128, 80, 13), (170, 110, 12), (250, 60, 12), (310, 110, 12)):
        m.ball(on(a, z, -2), (r, r, r * 1.7), wart, sides=6, rings=4)
    done(m.object())


def entropy():
    look = Look("entropy-pod")

    def membrane(n, c, r):
        """Smooth dark crown; below it, pale webbing over olive cells that redden towards the foot."""
        # The bake uses grip coordinates; the cells fade at the lobes' equator.
        z = n.math("SUBTRACT", split(n)[2], 60 * 0.0078)
        web = n.math("SUBTRACT", 1.0, n.ramp(n.cells(3.3, "DISTANCE_TO_EDGE"), 0.03, 0.13))
        low = n.math("SUBTRACT", 1.0, n.ramp(z, 0.0, 0.34))
        cell = n.mix(n.ramp(z, -0.45, 0.0), rgb(0x8E1410), rgb(0x5C5E30))
        c = n.mix(n.ramp(z, 0.1, 0.62), rgb(0xA29C84), c)
        c = n.mix(low, c, n.mix(web, cell, rgb(0xE4CFBC)))
        return c, r, (n.math("MULTIPLY", low, web), 0.06)

    pod = look.new("pod.skin", 0x1C1B1A, 0.16, 0.15, custom=membrane)
    meat = look.new("horn.hide", 0xB03034, 0.42, 0.0, custom=fleshy(7.0, 0x4C0A0E, 0.05), grime=(0x1C0406, 0.6))
    m = begin("pod", 0.0078, (0, 0, -60))
    for s in (-1, 1):
        with moved(m, (s * 82, -20, 0), (s * 14, "Y")):
            m.ball((0, 0, 0), (74, 128, 88), pod, sides=20, rings=14)
    m.ball((0, -30, -108), 60, look.leather, sides=16, rings=10)
    # A horn grows out between the pods and opens to the rear.
    path = [(0, -46, -70), (0, 0, -78), (0, 46, -92), (0, 92, -112), (0, 134, -134), (0, 170, -154)]
    horn = m.tube(path, lambda t: 26 + 8 * t + 30 * smoothstep(0.35, 1, t), meat, sides=14, caps=False)
    m.cap(horn[0], meat)
    d = (Vector(path[-1]) - Vector(path[-2])).normalized()
    turn = math.degrees(math.atan2(d.z, d.y))
    # The lathe starts half a segment later than the tube. Align their lip.
    with moved(m, path[-1], (turn, "X"), (180 / 14, "Y")):
        m.lathe([(0, 64), (5, 61), (4, 55), (-26, 38), (-60, 20), (-60, 0)], look.new("throat.dark", 0x2A0608, 0.5, 0.0, vary=(0x120203, 4.0, 0.6)), sides=14, caps=False, flow=1)
    for s in (-1, 1):
        m.tube([(s * 12, 74, -86), (s * 34, 72, -58), (s * 62, 62, -36), (s * 80, 44, -22)], lambda t: 17 + 8 * abs(t - 0.5), meat, sides=8)
    done(m.object())


MODELS = {
    "brainsucker-pod": entry(brainsucker, "BRAINSUCKER_POD", "back and underside"),
    "entropy-pod": entry(entropy, "ENTROPY_POD", "underside"),
}
