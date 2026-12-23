"""Roof vents, tube frames and instrument pylons of an X-COM base."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]


def gable(vent):
    """A gabled housing whose steep side looks down the x axis. A vent has slats
    in it and a louvered front gable. A hatch is open, and its other gable has
    the louvers."""
    def draw(k):
        near, far = 23.6, 0.4
        side = [(0.4, 0), (0.4, 2.8), (8.6, 17.3), (14.6, 17.3), (23.6, 4.6), (23.6, 0)]
        with k.joined():
            for i, ((x, z), (X, Z)) in enumerate(zip(side, side[1:])):
                strips = [(far, near, 0, 1)] if i != 3 else [(far, 3.4, 0, 1), (20.6, near, 0, 1), (3.4, 20.6, 0, 0.1), (3.4, 20.6, 0.84, 1)]
                for a, b, c, d in strips:
                    k.face([(lerp(x, X, c), a, lerp(z, Z, c)), (lerp(x, X, c), b, lerp(z, Z, c)), (lerp(x, X, d), b, lerp(z, Z, d)), (lerp(x, X, d), a, lerp(z, Z, d))], (12, 12, 2), "case")
        for y, d in ((near, -1), (far, 1)):
            k.face([(x, y, z) for x, z in side], (12, y + d, 6), "end")
        # Along the steep side: a across it, b from its lower edge up, c out of it.
        rx, rz = -9, 12.7 * TALL
        size = math.hypot(rx, rz)
        with k.within(lambda p: (23.6 + (rx * p[1] + rz * p[2]) / size, p[0], 4.6 + (rz * p[1] - rx * p[2]) / size / TALL)):
            low, high, deep = 0.16 * size, 0.9 * size, -1.4 if vent else -4.5
            hole = [(3.4, low), (20.6, low), (20.6, high), (3.4, high)]
            for (a, b), (A, B) in zip(hole, hole[1:] + hole[:1]):
                u, v = (a + A) / 2, (b + B) / 2
                k.face([(a, b, 0), (A, B, 0), (A, B, deep), (a, b, deep)], (u + (u - 12) * 0.2, v + (v - (low + high) / 2) * 0.2, deep / 2), "frame")
            k.face([(*p, deep) for p in hole], (12, 8, deep - 1), "back" if vent else "well")
            # A bright rim round the opening.
            for a, b, A, B in ((2.6, high - 0.8, 21.4, high), (2.6, low, 21.4, low + 0.8), (2.6, high, 3.4, low), (20.6, high, 21.4, low)):
                k.face([(a, b, 0.12), (A, b, 0.12), (A, B, 0.12), (a, B, 0.12)], ((a + A) / 2, (b + B) / 2, -1), "rim")
            if vent:
                for i in range(7):
                    b = low + 0.3 + i * (high - low) / 7
                    k.face([(3.4, b, -1.2), (20.6, b, -1.2), (20.6, b + 1.7, -0.1), (3.4, b + 1.7, -0.1)], (12, b + 1.2, -2), "slat")
        louver, out = (near + 0.02, 0.36) if vent else (far - 0.02, -0.36)
        left = lambda h: max(1.6, 0.4 + (h - 2.8) * 8.2 / 14.5 + 1.4)
        right = lambda h: min(22.6, 23.6 - (h - 4.6) * 9 / 12.7 - 1.6)
        for i in range(5):
            z = 1.6 + i * 3
            Z = z + 1.7
            k.face([(left(z), louver + out, z), (right(z), louver + out, z), (right(Z), louver, Z), (left(Z), louver, Z)], (12, 12, z - 4), "louver")
            k.face([(left(z), louver + out, z), (right(z), louver + out, z), (right(z), louver, z), (left(z), louver, z)], (12, louver, z + 2), "dark")
        # Small warning lights along the foot.
        for i in range(4):
            y = 2.6 + i * 5.2
            k.face([(23.68, y, 1.2), (23.68, y + 3.2, 1.2), (23.68, y + 3.2, 3), (23.68, y, 3)], (20, 4 + i * 5.2, 2), "light")
    return draw


def frame(k):
    """Bent tubes that rise from one foot to a bar at the wall. Rows stand side by side."""
    def bow(end, top, r):
        keys = [(0, 12, 22, 0.8), (1, 12 + (end - 12) * 0.35, 20.6, top * 0.34), (2, 12 + (end - 12) * 0.68, 17, top * 0.66), (3, 12 + (end - 12) * 0.88, 11.6, top * 0.88), (4, end, 6, top * 0.98), (5, end, 1.6, top)]
        k.hose([curve(keys, i / 2) for i in range(11)], r, "tube", 9, (False, False))

    for s in (-1, 1):
        bow(12 + s * 9.4, 14.6, 1.15)
        bow(12 + s * 4.4, 9.4, 0.95)
    k.slab((1, 0.6, 14), (23, 2.6, 15.6), "bar")
    k.slab((6, 0.6, 8.8), (18, 2.4, 10.2), "bar")
    for x in (2.6, 21.4):
        k.slab((x - 1.2, 2.4, 13.9), (x + 1.2, 5.4, 15.7), "bar")
    k.block((9.8, 20.4, 0.02), (14.2, 23.6, 1.3), "foot", 0.4)


def frame_end(k):
    """The padded end of a row: tubes that curl down from the next frame's bar."""
    for y, r, top in ((5, 1.15, 14.8), (19, 1.15, 14.8), (9.4, 0.95, 10.6), (14.6, 0.95, 10.6)):
        keys = [(0, 23.7, top), (1, 17, top + 0.5), (2, 11, top - 0.4), (3, 7.4, top - 2.4), (4, 6, top - 5)]
        k.hose([(x, y, z) for x, z in (curve(keys, i / 2) for i in range(9))], r, "tube", 9)
    for z, y in ((9, 3), (4.8, 7.6)):
        long = 24 - 2 * y
        k.turned((6, y, z), (6, 24 - y, z), [(0, 0), (1.7, 0), (2.3, 0.35), (2.45, 0.9), (2.45, long - 0.9), (2.3, long - 0.35), (1.7, long), (0, long)], "pad", 18)
    k.slab((14, 4, 13.6), (15.8, 20, 14.6), "bar")


def pylon(k):
    """A tall cabinet, two floors by two tiles. The front half narrows to a waist
    and stands on an arched foot, with a pale lamp curving round each corner."""
    # The rear half: a plain box with pale pilasters and a brace.
    k.slab((2, 0.6, 0.6), (22, 23.97, 28.2), "case")
    for s in (-1, 1):
        with k.within(lambda p, s=s: (12 + s * p[0], p[1], p[2])):
            for y, Y in ((2, 6.4), (12.6, 16.6)):
                k.slab((10, y, 1.6), (10.5, Y, 27.6), "pale")
            for y in (8, 10):
                k.face([(10.06, y, 1.6), (10.06, y + 0.9, 1.6), (10.06, y + 0.9, 27.6), (10.06, y, 27.6)], (8, y, 14), "groove")
            # A flat arrow that points at the waist.
            for (y, z), (Y, Z), w in (((0.8, 17.4), (23.97, 17.4), 0.8), ((10, 1.4), (26, 16.4), 1), ((0.8, 1.2), (23.97, 1.2), 0.8)):
                k.loft([[(10.4, u, v - w), (11.4, u, v - w), (11.4, u, v + w), (10.4, u, v + w)] for u, v in ((y, z), (Y, Z))], "brace")

    # The front half, as a rounded section that changes with height.
    def ring(w, y, z, r=3.0, n=4):
        bow = lambda cx, cy, a: [(cx + r * cos(a + i * pi / 2 / n), cy + r * sin(a + i * pi / 2 / n), z) for i in range(n + 1)]
        return [(12 + w, 24.01, z), *bow(12 + w - r, y - r, 0), *bow(12 - w + r, y - r, pi / 2), (12 - w, 24.01, z)]

    keys = [(0, 9.4, 42, 1.8), (1, 8.6, 40.6, 3.6), (2, 7.2, 38, 7), (3, 6.6, 36.6, 12), (4, 7.2, 37.6, 17), (5, 8.6, 40.6, 22), (6, 10, 43.4, 26), (7, 10.4, 44.2, 28.2)]
    k.loft([ring(*curve(keys, i / 2), 3.4) for i in range(15)], "smooth", (False, False))
    k.loft([ring(w, y, z, 2.6) for w, y, z in ((10.8, 45.4, 0), (10.8, 45.4, 1.2), (9.4, 42, 1.8))], "case")
    # Buttress toes on each side of a lit arch.
    for s in (-1, 1):
        k.loft([[(12 + s * a, 34, z), (12 + s * b, 34, z), (12 + s * b, y, z), (12 + s * a, y, z)] for a, b, y, z in ((4.6, 10.4, 46.4, 0.6), (4.9, 9.6, 43.6, 6), (5.6, 8, 39, 10.6))], "case")
    arch = [(7.6, 0.7), (16.4, 0.7), (16.4, 2.8), (15.6, 4.1), (14.2, 5.1), (12, 5.6), (9.8, 5.1), (8.4, 4.1), (7.6, 2.8)]
    k.loft([[(x, y, z) for x, z in arch] for y in (38, 44.6)], "lamp")

    # The lamps: crescents that follow the front corners.
    def point(s, t, low):
        u = t * 2 - 1
        rise = math.sqrt(1 - u * u * 0.999)
        z = 24.8 - low * 4.6 * rise - (1 - low) * 1.2 * rise
        f = max(0, min(1, (z - 17) / 9))
        w, y, r = 7.4 + 2.6 * f, 38 + 5 * f, 3.4
        spread = (w + 0.25, y - r - (0.5 - t) * 16) if t < 0.5 else (w - r - (t - 0.5) * 6, y + 0.25)
        q = min(1, abs(u) * 1.4)
        corner = (w - r + (r + 0.35) * cos(t * pi / 2), y - r + (r + 0.35) * sin(t * pi / 2))
        return (12 + s * lerp(corner[0], spread[0], q), lerp(corner[1], spread[1], q), z)

    n = 12
    for s in (-1, 1):
        with k.joined():
            for i in range(n):
                a, b = i / n, (i + 1) / n
                k.face([point(s, a, 1), point(s, b, 1), point(s, b, 0), point(s, a, 0)], (12, 34, point(s, (a + b) / 2, 0.5)[2]), "lamp")

    # A stepped lid overhangs all round.
    def lid(w, z, y, r=3.0):
        back = 12 - w * 0.98
        bow = lambda cx, a: [(cx + r * cos(a + i * pi / 8), y - r + r * sin(a + i * pi / 8), z) for i in range(5)]
        return [(12 - w, back, z), (12 + w, back, z), *bow(12 + w - r, 0), *bow(12 - w + r, pi / 2)]

    k.loft([lid(*p) for p in ((10.6, 28.2, 45), (11.4, 28.6, 46.4), (11.4, 30.2, 46.4), (10.8, 30.6, 45.6), (10.8, 32, 45.6), (10, 32.5, 44.6), (10, 33.8, 44.6), (8.6, 35, 42.6))], "lid")
    # Closes the front of the top tile, which the maps also use by itself.
    k.quad(3, 21, 20.02, 28, 24.02, "case", -6)
    k.face([(1.2, 24.02, 28.2), (22.8, 24.02, 28.2), (22.8, 24.02, 32), (20.6, 24.02, 34.6), (3.4, 24.02, 34.6), (1.2, 24.02, 32)], (12, 30, 30), "case")
    k.face([(5, 24.02, 20.02), (19, 24.02, 20.02), (19, 36, 20.02), (5, 36, 20.02)], (12, 30, 25), "case")


VENT = {"back": ("trim", 0x5C686C, "steel"), "case": ("plate", 0x666C6A, "steel"), "end": ("plate", 0x565C5C, "steel"), "frame": ("dark", 0x304541, "paint"), "rim": ("trim", 0xAAACAA, "steel"),
        "dark": ("dark", 0x181818, "paint"), "slat": ("trim", 0xA2AEAE, "steel"), "louver": ("paint", 0xAEAE9A, "satin"), "light": ("paint", 0x5E2412, "satin")}
TUBE = {"tube": ("trim", 0xB4B8B6, "chrome"), "bar": ("paint", 0xAEAE9A, "satin")}
MODELS = library(
    base_roof_vent=prop((140, 141), gable(True), VENT, size=256, guesses=["the plain far side"]),
    base_roof_hatch=prop((146, 147), gable(False), {**{n: VENT[n] for n in VENT if n not in ("slat", "back")}, "end": ("plate", 0x625C58, "steel"), "well": ("dark", 0x514C3A, "paint")}, size=256, guesses=["the plain far side", "the dark inside"]),
    base_tube_frame=prop((142, 143), frame, {**TUBE, "foot": ("dark", 0x3A2C1E, "rubber")}, size=256),
    base_tube_frame_end=prop((144,), frame_end, {**TUBE, "pad": ("grip", 0x61513C, "rubber")}, size=256),
    base_instrument_pylon=prop(range(132, 140), pylon, {
        "case": ("plate", 0x555B5B, "steel"), "smooth": ("plate", 0x5E686E, "steel"), "lid": ("dark", 0x2C3535, "satin"), "pale": ("paint", 0xCDBBA8, "satin"),
        "groove": ("dark", 0x2C2828, "paint"), "brace": ("plate", 0x646664, "steel"), "lamp": ("paint", 0xC8C2A6, "satin")}, (1, 2), 512, bevel=0.2,
        guesses=["the plain back", "the plates that close its front top tile where it stands alone"]),
)
