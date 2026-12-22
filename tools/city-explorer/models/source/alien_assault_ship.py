"""Alien Assault Ship: a blunt head with a row of windows on a folded,
muscular neck. One shape was fitted to the outlines of the 07UFO-F plate and
the city sprites. The colours follow the sprites, and all twelve frames share
them; the plate gives the detail they are too small to show. The plate cuts off
the foot, so its end follows the sprite."""

from saucer_parts import *

R = "alien-assault-ship"
USES = ["saucer_parts.py"]
RINGS = [(0, 7.29), (3.79, 6.55), (7.83, 5.13), (11.12, 3.13), (12.31, 0.95), (12.07, -1.71), (11.39, -3.94), (9.38, -5.75), (9.01, -8.62), (7.95, -11.56), (6.07, -14.51), (4.27, -16.39), (3.84, -19.48), (0, -19.69)]
LOBES = (0.0723, -0.0193, 0.0294, -0.0304)
# Read from the city sprites. They stand here and not in COLOURS, which has the
# plate's grey and purple.
TONES = {"hide": (0x74342A, 0x9C4A2C, 0x625A2E, 0xB47C4A), "under": (0x42241E, 0x5E3026), "neck": (0x0E2A20, 0x40443C, 0x1A3026, 0x5E4238), "plum": 0x54284E, "flesh": 0x542E26,
         "vein": (0x5E0A08, 0xA81A10), "sac": (0x4E0606, 0xB01810), "collar": (0x544828, 0xA8986A), "window": 0x7C6A1C, "frame": (0x34120E, 0x6A2A1C)}
K = 1 / 13  # places below count the rings of the fit


def cords(d, v):
    """Bundles of muscle down the neck: 1 on a cord, 0 between two."""
    a = math.radians(d)
    p = Vector((1.7 * sin(a), 1.7 * cos(a), 7.0 * v))
    twist = 2.6 * noise.noise(p) + 1.2 * noise.noise(p * 2.1 + Vector((5, 0, 0)))
    return 0.5 + 0.5 * sin(8 * a + 1.6 * sin(2 * a) + 0.9 * sin(3 * a + 1) + 1.2 * v + twist)


def build():
    c = TONES
    head, neck, red, bag, dark, pale, lamp, rim, ring = (f"{R}.{k}" for k in ("hide", "neck.hide", "vein", "sac.gill", "gill", "claw", "window.glow", "frame.gill", "trim"))
    height = lambda n: n.math("ADD", n.new("SeparateXYZ", {0: n.pos}).outputs[2], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.5, 4), 0.5), 3.0))

    def brow(n, col, r):
        """The orange dome ends in a dark brow; everything below is red-brown."""
        low = n.mix(n.ramp(n.noise(0.7, 5, rough=0.65), 0.35, 0.65), rgb(c["under"][0]), rgb(c["under"][1]))
        return n.mix(n.ramp(height(n), 10.8, 9.0), col, low), r

    hide(head, c["hide"], relief=lambda n: pebbles(n, 1.1), depth=0.2, rough=0.4, size=1.1, after=brow)

    def strands(n):
        s = n.noise(1.0, 5, n.scaled((1.1, 1.1, 0.16)), 0.6)
        return None, n.math("ADD", s, n.math("MULTIPLY", n.noise(1.5, 4), 0.3))

    def between(n, col, r):
        z = height(n)
        col = n.mix(n.math("MULTIPLY", n.ramp(z, -3.0, 0.5), 0.85), col, rgb(c["flesh"]))
        col = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(z, -2.5, -5.0), n.ramp(n.noise(0.35, 3), 0.46, 0.58)), 0.85), col, rgb(c["plum"]))
        return n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(n.attr(), 0.1, 0.6)), 0.75), col, rgb(c["neck"][0])), r

    hide(neck, c["neck"], relief=strands, depth=0.7, rough=0.2, size=0.7, after=between)
    worm(red, c["vein"])
    sac(bag, c["sac"])
    hole(dark)
    claw(pale)
    # Full strength is for the dead of night. By day a viewer shows a twentieth.
    material(lamp, c["window"], 0.4, glow=5)
    worm(rim, c["frame"])
    material(ring, c["collar"][1], 0.45, 0.0, vary=(c["collar"][0], 1.8, 0.9), grime=(0x140D10, 0.8), bevel=0)

    hull = turned(RINGS, LOBES, lambda d, v: 1 + 0.10 * (cords(d, v) - 0.6) * smoothstep(6.6 * K, 8.2 * K, v) * smoothstep(12 * K, 10.6 * K, v))
    m = Mesh(R)
    skin(m, hull, [(head, 0, 7 * K, 26), (neck, 7 * K, 11.2 * K, 16), (ring, 11.2 * K, 1, 7)], sides=90, mask=cords)

    # Windows, traced on the plate and continued round the back.
    for at, half in ((-28, 11), (3, 8), (31, 10.5), (58, 7), (88, 10), (118, 9), (148, 10), (178, 9), (208, 10), (238, 9), (272, 10), (302, 7)):
        tilt = -0.1 if at == -28 else 0.05
        edge = []
        for i in range(18):
            u, w = cos(i * TAU / 18), sin(i * TAU / 18)
            u, w = (math.copysign(abs(x) ** 0.55, x) for x in (u, w))
            edge.append((at + half * u, (4.38 + tilt * u + 0.21 * w) * K))
        mid = [m.v(hull(at, 4.38 * K, 0.14))] * 18
        inner = [m.v(hull(lerp(at, d, 0.55), lerp(4.38 * K, v, 0.55), 0.14)) for d, v in edge]
        m.grid([mid, inner, [m.v(hull(d, v, 0.05)) for d, v in edge]], lamp, wrap=True)
        m.tube([hull(d, v, 0.05) for d, v in [*edge, edge[0]]], 0.23, rim, sides=5, caps=False)

    for d, v, size, turn in ((-26, 7.0, (2.6, 1.7, 1.1), -25), (43, 6.75, (1.7, 1.6, 0.9), 0), (165, 6.9, (2.2, 1.6, 0.9), 15)):
        m.xf = frame(hull, d, v * K, turn)
        m.ball((0, 0, 0), size, bag, sides=18, rings=10)
        m.xf = Matrix()
    for d, turn in ((39, 65), (47, 65)):
        m.xf = Matrix.Translation(hull(d, 6.75 * K, 0.75) - hull(d, 6.75 * K)) @ frame(hull, d, 6.75 * K, turn)
        m.ball((0, 0, 0), (0.72, 0.5, 0.22), dark, sides=12, rings=6)
        m.ball((0, 0, 0), (0.52, 0.33, 0.32), pale, sides=10, rings=6)
        m.xf = Matrix()
    slits(m, hull, -14, 3.2 * K, 0.8, dark, 3, 90)
    for v in (4.95, 5.2, 5.45):
        slits(m, hull, 31, v * K, 0.7, dark, 1, 90)
    slits(m, hull, 170, 5.2 * K, 0.8, dark, 3, 0)
    for size, path in (
        (0.24, [(16, 4.75), (18, 5.0), (20, 5.1), (14, 5.38), (7, 5.36), (1, 5.25), (-2, 5.42), (3, 5.8)]),
        (0.26, [(14, 5.38), (20, 5.75), (25, 6.3), (37, 6.5)]),
        (0.30, [(-52, 4.7), (-46, 5.4), (-41, 6.3), (-33, 6.85)]),
        (0.26, [(-24, 7.6), (-21, 8.4), (-24, 9.1), (-19, 9.5), (-6, 9.4), (5, 9.5)]),
        (0.26, [(46, 7.5), (45, 8.3), (38, 8.6), (50, 9.4), (60, 10.4)]),
        (0.22, [(-19, 6.9), (-10, 6.5), (-3, 6.95), (2, 7.6), (12, 7.5), (20, 7.25), (36, 6.9)]),
        # The far side, where no art shows the detail.
        (0.26, [(165, 6.4), (158, 5.9), (166, 5.4), (156, 5.0)]),
        (0.26, [(168, 7.6), (160, 8.5), (168, 9.4), (162, 10.4)]),
        (0.24, [(-120, 5.0), (-114, 5.8), (-122, 6.6), (-116, 7.8), (-122, 9.2)]),
        (0.24, [(104, 5.0), (98, 5.9), (106, 7.0), (100, 8.4)]),
    ):
        vein(m, hull, [(d, v * K) for d, v in path], size, red, tip=0.6, jag=0.5)
    for v in (11.35, 11.75, 12.15):
        m.tube([hull(i * 15, v * K) for i in range(25)], 0.34, ring, sides=6, caps=False)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_ASSAULT_SHIP"],
                      "inferred": ["end of the neck below the collar", "windows, sac and veins on the far side"]})}
