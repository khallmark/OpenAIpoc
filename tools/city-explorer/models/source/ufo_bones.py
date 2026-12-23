"""Furniture grown from bone: the stands that join into racks, their outer pads
and horned corners, rails, a stool and a pillar."""

from ufo_fitting_parts import *

USES = SHARED


def stand(p, feet, waists, stout):
    """Four knobbed legs under a ring of bones. Racks repeat it tile by tile."""
    m, mat, f, c = ground(p), bone(p), Flesh(1.3), 8.1
    corners = [(c, c), (-c, c), (-c, -c), (c, -c)]
    for i, (x, y) in enumerate(corners):
        r, w = feet[i], waists[i]
        f.limb([(x, y, r * 0.9), (x, y, 6.5), (x * 0.99, y * 0.99, 11.5), (x * 0.98, y * 0.98, 18), (x, y, 23.5), (x * 1.02, y * 1.02, 26)], (r, r * 0.94, w, w * 0.95, 2.7, 2.7), "b")
        X, Y = corners[(i + 1) % 4]
        k, mid = (3.5 if i == stout else 2.5), (0.5 * (x + X) * 0.96, 0.5 * (y + Y) * 0.96, 22.0 + 1.5 * (i == stout))
        f.limb([(x, y, 24), mid, (X, Y, 24)], (2.3, k, 2.3), "b", 1.8)
    f.skin(m, mat, 0.55, 520, floor=0.0)
    finish(m, organic=True)


def rail():
    """Two dark stumps between bone knuckles carry a bar."""
    p = "ufo-bone-rail"
    m, B, S = ground(p), bone(p), sinew(p)
    f = Flesh(1.0)
    f.limb([(-9.2, 0, 7.6), (-9.0, 0, 10.0), (-3, 0, 9.6), (3.5, 0, 9.0), (9.0, 0, 9.6), (9.2, 0, 7.6)], (2.0, 2.6, 1.75, 1.75, 2.7, 2.0), "b")
    f.skin(m, B, 0.4, 170)
    for s in (-1, 1):
        g = Flesh(0.8)
        g.lump((s * 9.2, 0, 1.6), (2.5, 2.5, 2.3), "b")
        g.skin(m, B, 0.4, 70, floor=0.0)
        m.tube([(s * 9.2, 0, 1.8), (s * 9.2, 0, 5), (s * 9.2, 0, 8.4)], lambda t: 1.75 - 0.15 * sin(pi * t), S, sides=8, caps=False)
    finish(m, 256, organic=True)


def pad():
    """A plump back that leans on the rack over a rolled lip, facing +x."""
    p = "ufo-bone-rack-pad"
    m, mat = ground(p), bone(p)
    side = [(4.6, 0.2), (9.0, 0.2), (10.7, 1.8), (10.2, 4.4), (8.3, 5.7), (8.0, 7.2), (7.8, 10.6), (6.4, 13.8), (4.2, 15.0), (2.4, 13.6), (2.9, 7.0), (3.4, 2.4)]
    rows, keyed = [], [(i, *q) for i, q in enumerate(side[-1:] + side + side[:2])]
    ring = [curve(keyed, 1 + i * 12 / 18) for i in range(18)]
    stations = [(-1, 0.55), (-0.97, 0.84), (-0.80, 1.0), (-0.4, 1.05), (0, 0.97), (0.4, 1.05), (0.80, 1.0), (0.97, 0.84), (1, 0.55)]
    for t, k in stations:
        rows.append([m.v((5.8 + (x - 5.8) * k, t * (9.7 - 0.09 * z), 7 + (z - 7) * (0.35 + 0.65 * k))) for x, z in ring])
    m.grid(rows, mat, wrap=True, flip=True)
    for row, flip in ((rows[0], False), (rows[-1], True)):
        m.f(row[::-1] if flip else row, mat)
    finish(m, 256, organic=True)


def corner():
    """A skirt round the corner of a rack, with three horns and red veins. It
    fans out from the rack at (-12, -12) toward +x and +y."""
    p = "ufo-bone-rack-corner"
    m, B = ground(p), bone(p)
    material(f"{p}.horn.claw", 0x2E2724, 0.34, vary=(0x57493F, 0.6, 0.6), bevel=0)
    material(f"{p}.vein", 0xA63A2E, 0.36, vary=(0x6E1A18, 0.8, 0.6), bevel=0)
    at = lambda r, deg, z: (-12 + r * cos(math.radians(deg)), -12 + r * sin(math.radians(deg)), z)
    f = Flesh(2.2)
    ways = (17, 45, 73)
    for deg in range(6, 85, 13):
        reach = 1.6 * sin(math.radians(2 * deg))
        f.lump(at(14.2 + reach, deg, 3.0), (4.6, 4.6, 4.4), "b")
    for deg, back in zip(ways, (3.0, 0.0, 3.0)):
        f.limb([at(16.8 + back * 0.4, deg, 2.4), at(14.4 + back * 0.6, deg, 8.5), at(12.4 + back, deg, 15), at(10.8 + back, deg, 20.5)], (3.5, 3.8, 3.0, 2.1), "b", 1.8)
    f.skin(m, B, 0.55, 640, floor=0.0)
    for deg, back, lean in zip(ways, (3.0, 0.0, 3.0), (-1, 0, 1)):
        horn(m, [at(11.2 + back, deg, 18.6), at(9.6 + back, deg + lean * 2, 23.4), at(9.7 + back, deg + lean * 6, 26.4), at(11.4 + back, deg + lean * 11, 28.8)], 1.75, f"{p}.horn.claw", sides=7)

        def line(points):
            """Along the skin, half sunk into it, seen from the rack's edge."""
            out = []
            for a, z in points:
                q, n = f.on(at(12.5, a, z), at(1000, a, z * 40))
                out.append(q + n * 0.08)
            m.tube(out, lambda t: 0.36 - 0.16 * t, f"{p}.vein", sides=4)
        fork = 5 if lean <= 0 else -5
        line([(deg, 13), (deg + fork * 0.4, 10), (deg, 7.5), (deg + fork * 0.5, 5.4), (deg + fork * 1.6, 3.4), (deg + fork * 2.2, 1.4)])
        line([(deg + fork * 0.5, 5.4), (deg - fork * 0.9, 3.6), (deg - fork * 1.5, 1.4)])
    finish(m, organic=True)


def stool():
    p = "ufo-bone-stool"
    m, B, S = ground(p), bone(p), sinew(p)
    f, g = Flesh(1.0), Flesh(1.0)
    for i in range(4):
        a, b = (i + 0.5) * TAU / 4, i * TAU / 4
        f.limb([(0, 0, 4.4), (7 * cos(a), 7 * sin(a), 3.0), (13.0 * cos(a), 13.0 * sin(a), 2.1)], (1.9, 1.7, 1.95), "b")
        g.limb([(0, 0, 16.2), (5 * cos(b), 5 * sin(b), 16.6), (9.3 * cos(b), 9.3 * sin(b), 17.6)], (2.1, 1.75, 2.05), "b")
    f.skin(m, B, 0.5, 220, floor=0.0)
    g.skin(m, B, 0.5, 220)
    m.tube([(0, 0, 4), (0, 0, 10), (0, 0, 16)], lambda t: 2.3 - 0.6 * sin(pi * t), S, sides=8, caps=False)
    finish(m, 256, organic=True)


def pillar():
    """Two storeys of swollen bone on splayed roots, stained violet below."""
    p = "ufo-bone-pillar"
    m, mat, f = ground(p), bone(p, stain=(0x8E79A8, 14, 30)), Flesh(2.4)
    f.limb([(0.6, 0.6, 3), (0.9, 0.9, 12), (0.3, 0.2, 20), (1.2, -1.0, 28), (0.6, -0.4, 34)], (4.8, 4.5, 4.2, 4.8, 6.0), "b")
    f.limb([(0.2, 0.2, 34), (0.0, 0.2, 40.5), (0.8, -0.4, 48), (1.4, -1.0, 56)], (6.6, 8.0, 7.2, 5.6), "b", 3.0)
    f.lump((-3.0, 3.0, 43), (5.0, 5.0, 6.5), "b", 3.0)
    f.lump((3.4, -3.2, 52), (4.0, 4.0, 5.5), "b", 3.0)
    f.lump((2.6, 2.0, 18.5), (3.4, 3.4, 4.0), "b", 1.6)
    f.lump((3.0, 1.2, 9.5), (3.2, 3.2, 4.4), "b", 1.6)
    for a, reach, r in ((2.3, 10.2, 2.3), (0.8, 9.8, 2.1), (-0.9, 10.0, 2.3), (3.9, 9.4, 2.0), (1.6, 8.6, 1.6)):
        x, y = cos(a), sin(a)
        f.limb([(x * 3, y * 3, 12), (x * 5.6, y * 5.6, 6), (x * reach * 0.8, y * reach * 0.8, 2.4), (x * reach, y * reach, 0.8)], (1.7, r, r * 0.75, 0.6), "b", 1.6)
    f.skin(m, mat, 0.7, 1100, floor=0.0)
    finish(m, organic=True)


MODELS = {
    "ufo-bone-stand": (lambda: stand("ufo-bone-stand", (2.9, 3.6, 3.2, 3.4), (1.9, 1.8, 2.1, 2.6), 2), prop("51F189 52F189", inferred=["the two far legs"])),
    "ufo-bone-stand-heavy": (lambda: stand("ufo-bone-stand-heavy", (3.1, 3.5, 3.2, 3.5), (2.2, 2.4, 2.2, 2.8), 1), prop("52F188 53F190 57F155", inferred=["the two far legs"])),
    "ufo-bone-rail": (rail, prop("51F178 51F179")),
    "ufo-bone-rack-pad": (pad, prop("54F186 54F187 54F188 54F189", inferred=["the back"])),
    "ufo-bone-rack-corner": (corner, prop("54F182 54F183 54F184 54F185")),
    "ufo-bone-stool": (stool, prop("56F167")),
    "ufo-bone-pillar": (pillar, prop("58F173 58F174", inferred=["the back"])),
}
