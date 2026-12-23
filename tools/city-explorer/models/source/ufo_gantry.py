"""The two missile gantries of UFO 6: a drilled steel block that slides over a
frame on two pistons, with a piece of the hull on its outer face."""

from ufo_fitting_parts import *

USES = SHARED
L, Rt, LOW, TOP = 11, 61, 8 * T, 31 * T
MID, DEEP = 18.2 * T, 28.4 * T  # between the rows of holes; the bottom of the channels


def gantry(p, end, tiles, middle):
    """Three tiles wide and two storeys high. The block runs toward -y from the
    joint at 61, the frame toward +y, for `end` units. `middle` is the y of the footprint's middle."""
    m = ground(p)
    m.xf = m.xf @ Matrix.Translation((-36, -middle, 0))
    grey, bright, black = steel(p, "plate", 0x7E7F80, 0.45, 0.75, 0x989A9B), steel(p, "frame.plate", 0x8A8B8C, 0.42, 0.75, 0xA6A7A8), f"{p}.dark"
    material(black, 0x29292A, 0.6, 0.4, bevel=0)
    material(f"{p}.bore.trim", 0x77787A, 0.5, 0.6, bevel=0)
    material(f"{p}.piston.grip", 0x2A2A22, 0.42, 0.3, vary=(0x3A3A30, 0.4, 0.5), bevel=0)
    material(f"{p}.rod.paint", 0x2C828E, 0.25, 0.5, bevel=0)
    skin, bore = hull(p), f"{p}.bore.trim"
    wide, a0, a1 = 8.3, 11.4, 61.0

    def drilled(x, way):
        """A side wall with two rows of round, blind holes, each in its own
        rectangle."""
        for z, Z, h, centers in ((MID, TOP, 24.2 * T, (21.7, 39.0, 56.3)), (LOW, MID, 13.2 * T, (30.35, 47.65))):
            edge = a0
            for y in centers:
                lo, hi = max(a0, y - wide), min(a1, y + wide)
                if lo > edge + 1e-6:
                    patch(m, [(x, edge, z), (x, lo, z), (x, lo, Z), (x, edge, Z)], (way, 0, 0), grey)
                angle = lambda i: i * TAU / 24 + pi / 4

                def rim(i):
                    c, s = cos(angle(i)), sin(angle(i))
                    k = max(abs(c), abs(s))
                    return (x, y + c / k * (hi - y if c > 0 else y - lo), h + s / k * (Z - h if s > 0 else h - z))
                hole = lambda i, deep, r: (x - way * deep, y + r * cos(angle(i)), h + r * sin(angle(i)))
                for i in range(24):
                    patch(m, [rim(i), rim(i + 1), hole(i + 1, 0, 4.4), hole(i, 0, 4.4)], (way, 0, 0), grey)
                    q = hole(i + 0.5, 0, 1)
                    patch(m, [hole(i, 0, 4.4), hole(i + 1, 0, 4.4), hole(i + 1, 3.6, 4.2), hole(i, 3.6, 4.2)], (0, y - q[1], h - q[2]), bore)
                patch(m, [hole(i, 3.6, 4.2) for i in range(24)], (way, 0, 0), bore)
                edge = hi
            if edge < a1 - 1e-6:
                patch(m, [(x, edge, z), (x, a1, z), (x, a1, Z), (x, edge, Z)], (way, 0, 0), grey)
    drilled(Rt, 1)
    drilled(L, -1)
    # The top is three strips, with a channel for a piston rod on either side.
    slots, near = ((20, 25.4), (46.6, 52)), a0 + 4
    flat = lambda x, X, y, Y, z, mat, way=1: patch(m, [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z)], (0, 0, way), mat)
    for x, X in ((L, 20), (25.4, 46.6), (52, Rt)):
        flat(x, X, a0, a1, TOP, grey)
    for x, X in slots:
        flat(x, X, a0, near, TOP, grey)
        flat(x, X, near, a1, DEEP, black)
        for u, way in ((x, 1), (X, -1)):
            patch(m, [(u, near, DEEP), (u, a1, DEEP), (u, a1, TOP), (u, near, TOP)], (way, 0, 0), bore)
        patch(m, [(x, near, DEEP), (X, near, DEEP), (X, near, TOP), (x, near, TOP)], (0, 1, 0), bore)
        rod(m, ((x + X) / 2, near, DEEP + 2.1), ((x + X) / 2, a1 + 1, DEEP + 2.1), 1.5, f"{p}.rod.paint", 10)
    flat(L, Rt, a0, a1, LOW, black, -1)
    # The inner face is dark behind a row of slats.
    for x, X, z, Z in ((L, Rt, LOW, DEEP), (L, 20, DEEP, TOP), (25.4, 46.6, DEEP, TOP), (52, Rt, DEEP, TOP)):
        patch(m, [(x, a1, z), (X, a1, z), (X, a1, Z), (x, a1, Z)], (0, 1, 0), black)
    for i in range(13):
        m.box((17 + i * 3, a1 - 0.1, 10.5 * T), (18.6 + i * 3, a1 + 0.9, 27 * T), grey, 0.12)
    # The outer face is hull, and bulges.
    n, k = 13, 9
    bulge = lambda u, v: (L + u * (Rt - L), a0 - 0.3 - 3.0 * (max(0, sin(u * pi)) * max(0, sin(v * pi))) ** 0.5, LOW + v * (TOP - LOW))
    sheet(m, [[bulge(i / (n - 1), j / (k - 1)) for i in range(n)] for j in range(k)], (0, -1, 0), skin)
    for line, out in (([bulge(i / 12, 0) for i in range(13)], (0, 0, -1)), ([bulge(i / 12, 1) for i in range(13)], (0, 0, 1)), ([bulge(0, j / 8) for j in range(9)], (-1, 0, 0)), ([bulge(1, j / 8) for j in range(9)], (1, 0, 0))):
        a, b = line[0], line[-1]
        patch(m, [a, b, (b[0], a0, b[2]), (a[0], a0, a[2])], out, skin)

    # The frame: posts and rails with round holes, and two pistons.
    def beam(lo, hi, bevel=0.2):
        m.box((lo[0], a1 + lo[1], lo[2]), (hi[0], a1 + hi[1], hi[2]), bright, bevel)

    def dot(at, way, r=1.9):
        u, v = ((0, 1, 0), (0, 0, 1)) if way[0] else ((1, 0, 0), (0, 0, 1)) if way[1] else ((1, 0, 0), (0, 1, 0))
        c = Vector(at) + Vector(way) * 0.06
        patch(m, [c + (Vector(u) * cos(i * TAU / 12) + Vector(v) * sin(i * TAU / 12)) * r for i in range(12)], way, black)
    for x, s in ((L, -1), (57, 1)):
        beam((x, 0, 28 * T), (x + 4, end, TOP))
        f = 5.0
        while f < end - 3:
            dot((x + 2, a1 + f, TOP), (0, 0, 1), 0.7)
            f += 8
        rail = x if s < 0 else 58.5
        beam((rail, 7.2, LOW), (rail + 2.5, end - 6.4, LOW + 3.6))
        for f in (0.9, end - 6.4):
            X = x if s < 0 else 53
            beam((X, f, LOW), (X + 8, f + 6.3, 28 * T))
            for i in range(4):
                z = (11.4 + i * 4.4) * T
                dot((L if s < 0 else Rt, a1 + f + 3.15, z), (s, 0, 0))
                dot((X + 4, a1 + f + 6.3, z), (0, 1, 0))
    beam((15, end - 3, 28 * T), (57, end, TOP))
    beam((19, 1.2, LOW), (53, 3.4, LOW + 3.2))
    beam((19, end - 2.6, LOW), (53, end - 0.4, LOW + 3.2))
    for x in (22.7, 49.3):
        rod(m, (x, a1 - 0.1, 26.0 * T), (x, a1 + end - 2.9, 26.0 * T), 3.1, f"{p}.piston.grip", 14)
        rod(m, (x, a1 + 0.3, 26.0 * T), (x, a1 + 2.4, 26.0 * T), 3.8, bright, 14)
    finish(m, 1024, tiles=(3, tiles))


UPPER = "56F43 56F44 56F209 56F210 56F211 56F212 56F213 56F214 56F215 56F216 56F217 56F218 56F219 56F220 56F221 56F223 56F227 56F228 56F229"
LOWER = "56F230 56F231 56F232 56F234 56F235 56F236 56F238 56F239 56F240 56F242 56F243 56F244 56F245 56F247 56F249 56F250 56F251 56F252"
SHARED_ROW = "56F233 56F237 56F241 56F246 56F248 56F254 56F255"
GUESS = ["the posts, rails and wall in tiles that the original leaves empty"]
MODELS = {
    "ufo-missile-gantry": (lambda: gantry("ufo-missile-gantry", 65.4, 6, 72), prop(f"{UPPER} {SHARED_ROW}", inferred=GUESS)),
    "ufo-missile-gantry-short": (lambda: gantry("ufo-missile-gantry-short", 60.9, 5, 62), prop(LOWER, inferred=GUESS)),
}
