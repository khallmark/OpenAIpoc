"""Alien Scout. The front follows the 03UFO-F plate and the city sprites.

The art shows this ship from one side only. Everything beyond about 100
degrees either side of the front, and the whole underside, is interpretation.
Angles are degrees round the hull: 0 is the plate's face, positive to the
viewer's right."""

from kit import *

R = "alien-scout"
FOLDS, PER = 12, 12
SCALE = 0.735  # the shape is authored 50 units wide, the sprites give 27
PROFILE = [(-13.8, 3.2), (-13.3, 7.4), (-12.2, 12.6), (-10, 16.4), (-7, 18.4), (-4, 18.6), (-1, 17.9), (0.9, 17.0), (1.9, 16.1),
           (2.6, 15.0), (3.5, 13.8), (5, 12.2), (7.5, 9.8), (10, 7.4), (11.6, 5.7), (12.4, 4.9)]


def surface(turn, z, out=0.0):
    """Smooth hull without gills. turn is in radians."""
    r = curve(PROFILE, z)[0]
    low = min(1, max(0, (4 - z) * 0.24))
    r *= 1 + 0.045 * cos(3 * turn + 0.37) * low
    r += (0.24 * sin(7 * turn + 0.8 * z) + 0.10 * cos(19 * turn - 0.6 * z)) * min(1, r / 9)
    p = Vector((sin(turn), -cos(turn), 0.21 * z))
    r += 0.55 * noise.noise(p * 2.6) * min(1, r / 9)
    r += out
    return Vector((r * sin(turn), -r * cos(turn), z + 0.27 * sin(3 * turn) * min(1, r / 6)))


def paints():
    def hide(n, c, r):
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        cells = n.cells(1.5)
        blot = n.ramp(n.noise(0.33, 6, rough=0.62, distort=0.8), 0.36, 0.66)
        fleck = n.ramp(n.noise(1.6, 5, rough=0.7), 0.42, 0.66)
        high = n.ramp(z, -9.0, 5.5)
        c = n.mix(high, rgb(0x4A3A06), rgb(0x80590A))
        c = n.mix(n.math("MULTIPLY", blot, 0.9), c, rgb(0x1E1703))
        c = n.mix(n.math("MULTIPLY", fleck, 0.6), c, rgb(0xA87C1A))
        # The shoulder catches a pale, stippled band on the plate.
        band = n.math("MULTIPLY", n.ramp(z, 0.2, 2.0), n.math("SUBTRACT", 1.0, n.ramp(z, 2.0, 4.4)))
        c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", band, n.ramp(n.noise(2.2, 4, rough=0.8), 0.40, 0.58)), 0.75), c, rgb(0xD2A848))
        r = n.math("SUBTRACT", r, n.math("MULTIPLY", band, 0.14))
        pebble = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, cells), 0.6), n.math("MULTIPLY", n.noise(0.9, 6, rough=0.65), 0.8))
        return c, r, (pebble, 0.34)

    material(f"{R}.hide", 0x8A6A12, 0.5, 0.0, custom=hide, grime=(0x140D03, 0.85), bevel=0, grime_size=1.6)

    def cap(n, c, r):
        s = n.noise(1.0, 4, n.scaled((1.3, 1.3, 0.25)), 0.6)
        x = n.ramp(n.noise(0.28, 3), 0.35, 0.65)
        return n.mix(n.math("MULTIPLY", n.ramp(s, 0.35, 0.7), 0.6), n.mix(x, rgb(0x9A4414), rgb(0x5E4A0C)), rgb(0x3C2507)), r, (s, 0.10)

    material(f"{R}.skin", 0x8A4A18, 0.3, 0.0, custom=cap, bevel=0)

    def gill(n, c, r):
        # mask: 0 in the central slit, 1 on the raised outer lip.
        k = n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.5, 4), 0.5), 0.22))
        c = n.mix(n.ramp(k, 0.04, 0.42), rgb(0x0C0204), rgb(0x5E0810))
        c = n.mix(n.ramp(k, 0.45, 0.72), c, rgb(0x9E1216))
        c = n.mix(n.ramp(k, 0.80, 1.0), c, rgb(0x8C5550))
        return c, r, (n.noise(1.0, 4, n.scaled((2.4, 2.4, 0.7))), 0.12)

    material(f"{R}.gill", 0xA01018, 0.2, 0.0, custom=gill, bevel=0)
    material(f"{R}.lip.gill", 0x5E0A12, 0.18, 0.0, vary=(0xB0383A, 1.4, 0.7), bevel=0)

    def sac(n, c, r):
        h = n.math("SUBTRACT", 1.0, n.cells(3.0))
        return n.mix(n.ramp(h, 0.35, 0.9), rgb(0x3A0212), rgb(0xA60A30)), r, (h, 0.22)

    material(f"{R}.sac.gill", 0x8A0A28, 0.24, 0.0, custom=sac, bevel=0)

    def worm(n, c, r):
        k = n.noise(1.3, 4)
        return n.mix(n.ramp(k, 0.35, 0.65), rgb(0x9A4418), rgb(0xBC8030)), r, (k, 0.14)

    material(f"{R}.vein", 0xB4641E, 0.32, 0.0, custom=worm, grime=(0x3A1406, 0.8), bevel=0, grime_size=0.8)
    material(f"{R}.claw", 0xEDE6DA, 0.22, 0.0, vary=(0xB9A98C, 2, 0.5), bevel=0)


def build():
    paints()
    m = Mesh(R)
    n = FOLDS * PER
    heights = [-13.8, -13.3, -12.6, -11.4, -9.8, -7.8, -5.6, -3.4, -1.4, 0.2, 1.2, 1.9, 2.6, 2.75, 3.1, 3.8, 4.5, 5.4, 6.4, 7.4, 8.4, 9.3, 10.1, 10.75, 11.0, 11.7, 12.4]
    low, high = 2.6, 11.0
    rows, masks = [], []
    half = PER // 2
    for z in heights:
        # Teardrop slit: rounded at the shoulder, pointed towards the cap.
        t = (z - low) / (high - low)
        w = sin(pi * t**0.72) ** 0.62 if 0 < t < 1 else 0.0
        row = []
        for j in range(n):
            k = j % PER - half
            f = abs(k) / half
            inner = f < 0.7
            place = f * (0.10 + 0.94 * w) if inner and -0.12 <= t <= 1.12 else f
            turn = (j - k + (1 if k > 0 else -1) * place * half) * TAU / n
            relief = {0: -1.9, 1: -1.0, 2: 0.05, 3: 0.30, 4: 0.62, 5: 0.12, 6: 0.0}[abs(k)] * w
            p = surface(turn, z, relief)
            row.append(m.v(p, mask={0: 0.0, 1: 0.2, 2: 0.5, 3: 0.74, 4: 1.0}.get(abs(k), 1.0)))
        rows.append(row)
    for i in range(len(heights) - 1):
        slit = low <= heights[i] and heights[i + 1] <= high
        for j in range(n):
            k = j % PER
            inside = abs(k + 0.5 - half) < 4
            a, b = rows[i], rows[i + 1]
            q = (a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])
            m.f(q, f"{R}.gill" if slit and inside else f"{R}.hide")

    # Overhanging cap with its wet, wrinkled lip.
    def ring(z, r, wave=0.0, sides=48):
        out = []
        for i in range(sides):
            a = i * TAU / sides
            q = r + wave * (0.6 * sin(5 * a + 1) + 0.5 * sin(11 * a) + 0.35 * sin(17 * a + 2))
            out.append(m.v((q * sin(a), -q * cos(a), z + 0.22 * sin(3 * a) * min(1, r / 4) + wave * 0.7 * sin(9 * a))))
        return out

    lip = [ring(*k) for k in [(12.1, 4.6, 0), (12.15, 5.0, 0.09), (12.4, 5.4, 0.17), (12.8, 5.4, 0.17), (13.1, 5.05, 0.1), (13.05, 4.75, 0.04)]]
    m.grid(lip, f"{R}.lip.gill", wrap=True)
    dome = [ring(*k) for k in [(12.95, 4.8, 0.03), (13.4, 4.9, 0.02), (14.1, 4.6), (15.0, 3.7), (15.7, 2.5), (16.1, 1.2), (16.2, 0.02)]]
    m.grid(dome, f"{R}.skin", wrap=True)

    # Underside: a closed, puckered opening. Not shown in any original art.
    under = []
    for k, (z, r) in enumerate([(-13.8, 3.2), (-13.75, 2.5), (-13.3, 1.9), (-12.6, 1.3), (-12.0, 0.02)]):
        under.append([m.v(Vector(((r + 0.12 * k * cos(8 * j * TAU / 48)) * sin(j * TAU / 48), -(r + 0.12 * k * cos(8 * j * TAU / 48)) * cos(j * TAU / 48), z)), mask=1 - 0.24 * k) for j in range(48)])
    m.grid(under, f"{R}.gill", wrap=True, flip=True)
    collar = [m.v(surface(j * TAU / 48, -13.8)) for j in range(48)]
    m.grid([under[0], collar], f"{R}.hide", wrap=True, flip=False)

    # Raised worm-like veins. Each path is (degrees, height).
    def vein(path, size=0.46, mat="vein"):
        pts = []
        for (a0, z0), (a1, z1) in zip(path, path[1:]):
            pts += [(lerp(a0, a1, s / 6), lerp(z0, z1, s / 6)) for s in range(6)]
        pts.append(path[-1])
        # Round the corners, then hug the hull.
        for _ in range(3):
            pts = [pts[0]] + [tuple((a[i] + 2 * b[i] + c[i]) / 4 for i in (0, 1)) for a, b, c in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
        line = [surface(math.radians(a), z, size * 0.3) + Vector((0, 0, 0.30 * sin(1.15 * i))) for i, (a, z) in enumerate(pts)]
        last = len(line) - 1
        m.tube(line, lambda t: size * (0.35 + 0.65 * min(1, 5 * t, 5 * (1 - t))) * (1 + 0.2 * sin(t * last * 1.9)), f"{R}.{mat}", sides=7)

    def sac(a, z, r):
        at = surface(math.radians(a), z, -0.3)
        frame = Matrix.Translation(at) @ Matrix.Rotation(math.radians(a), 4, "Z")
        m.xf = frame
        rows = []
        for i in range(11):
            t = pi * i / 10
            wide = sin(t) * (1.0 - 0.45 * cos(t))
            rows.append([m.v((r[0] * wide * cos(j * TAU / 16), r[1] * wide * sin(j * TAU / 16), r[2] * cos(t))) for j in range(16)])
        m.grid(rows, f"{R}.sac.gill", wrap=True, flip=True)
        m.xf = Matrix()

    def tooth(a, z, size):
        at = surface(math.radians(a), z, -0.2)
        n_ = Vector((sin(math.radians(a)), -cos(math.radians(a)), 0.25)).normalized()
        up = Vector((0, 0, 1))
        line = [at + n_ * size * k + up * size * h for k, h in ((0, -0.4), (0.7, -0.1), (1.0, 0.5), (0.9, 1.3))]
        m.tube(line, lambda t: size * 0.62 * (1 - t) ** 0.7 + 0.01, f"{R}.claw", sides=9)
        m.tube([at - up * size * 0.6, at + n_ * 0.12 - up * size * 0.5], size * 0.95, f"{R}.hide", sides=9)

    vein([(-6, -5.0), (-5, 0.4), (-1, 0.7), (4, -0.8), (9, -1.4), (14, -0.5), (21, 1.0)])
    vein([(-12, -7.0), (-17, -6.6), (-19, -8.0), (-24, -7.2), (-29, -7.4), (-33, -4.8), (-40, -1.8), (-45, -3.4), (-51, -3.4)], 0.42)
    vein([(-2, -7.8), (4, -8.7), (10, -10.2), (18, -11.6), (25, -10.2), (31, -9.0), (33, -6.4), (37, -5.4), (48, -5.2)])
    vein([(19, -7.4), (22, -8.6), (24, -10.0)], 0.46)
    vein([(39, 1.4), (45, 0.0), (54, 0.6), (62, -0.4)], 0.5)
    # Continuation around the unseen back.
    vein([(96, -2.0), (104, -4.0), (112, -3.0), (121, -5.4), (130, -4.6), (137, -7.0)], 0.5)
    vein([(-98, 0.6), (-106, -1.6), (-116, -0.6), (-124, -3.2), (-131, -2.4)], 0.5)
    vein([(164, 0.8), (168, -2.4), (178, -3.0), (186, -6.2), (196, -5.4), (203, -8.4)], 0.5)
    sac(-6, -7.0, (2.1, 1.5, 3.1))
    sac(-84, -3.6, (1.5, 1.3, 1.6))
    sac(160, -6.0, (1.6, 1.3, 2.2))
    for a, z, s in [(18, -6.4, 0.95), (-46, -8.0, 0.8), (-41, -9.6, 0.62), (118, -7.2, 0.8), (-142, -6.2, 0.8)]:
        tooth(a, z, s)
    m.verts = [p * SCALE for p in m.verts]
    ob = m.object()
    bake([ob], 1024, occlusion=4)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ALIEN_SCOUT"],
                      "inferred": ["hull, gills, veins, sac and teeth beyond 100 degrees from the front", "whole underside and its closed opening"]})}
