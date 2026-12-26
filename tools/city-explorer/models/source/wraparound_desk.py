"""The control desk of the sewage works and water plants, bent round its operator.

machine_consoles.py still lists the first, narrower version of four of these. An
edit there would call for a new build of 39 other models, so the repaired desk has a
file of its own. build.py runs this file later, and its models are the ones kept."""

from functools import partial

from machine_prop_parts import *

USES = ["machine_prop_parts.py"]


def wraparound(p, part=None):
    """A control desk in three facets round its operator, who stands to the right
    of the middle. `part` (-1, 0, 1) makes one tile of the desk with its cut ends
    closed; without it the desk is whole. One map repeats the middle tile: "wide"
    is that whole desk, with a middle facet one tile longer. The back lies 11
    units behind the middle of the tiles, with the open side to the front."""
    pale, wide = part is not None, part == "wide"
    # `mid` is the middle of the model, counted from the middle of the tile with the bend.
    mid, part = (12, None) if wide else (24 * (part or 0), part)
    M = surfaces(p, case=("enamel", 0xB6B6B6 if pale else 0xA6A6A6), face=("enamel", 0x8A968E if pale else 0x8A9AA2), roof=("enamel", 0x8E8E8E if pale else 0x787878),
                 rust=("enamel", 0xBA6128), panel=("black", 0x17181A), plate=("steel", 0x9ABEA6 if pale else 0x8A9AA2), red=("light", 0xCB2A1C, 0.7),
                 yellow=("light", 0xE7CF5D, 0.7), blue=("light", 0x309EFF, 0.7), white=("light", 0xE8E8E8, 0.6), rim=("steel", 0x8A8E92),
                 redcap=("plastic", 0xCB2A1C), yellowcap=("plastic", 0xE8CE30), orangecap=("plastic", 0xCC7A28), bluecap=("plastic", 0x3C82E0), cap=("plastic", 0xE4E4E0))
    bend = 44.75 if wide else 20.75
    path = [((-23.05, 14.9), (0.707, 0.707)), ((-8.75, 0.6), (0.414, 1)), ((bend, 0.6), (-0.414, 1)), ((bend + 14.3, 14.9), (-0.707, 0.707))]
    lo, hi = (-99, 99) if part is None else (24 * part - 12, 24 * part + 12)
    m = Mesh(p)

    def cut(poly, limit, sign):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = sign * (a[0] - limit), sign * (b[0] - limit)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append(tuple(lerp(u, v, t) for u, v in zip(a, b)))
        return out

    def put(poly, mat):
        """poly in map axes (x, y to the front, z), ordered to face outward here."""
        kept = cut(cut(list(poly), lo, 1), hi, -1)
        kept = [q for i, q in enumerate(kept) if math.dist(q, kept[i - 1]) > 1e-5]
        if len(kept) > 2:
            m.f([m.v((x - mid, 11.6 - y, z)) for x, y, z in kept], mat, smooth=False)

    def at(i, d, z):
        (x, y), (a, b) = path[i]
        return x + a * d, y + b * d, z

    def section(x, line):
        """The slice of a swept shape at one x, for closing a cut."""
        rings = [[at(i, d, z) for d, z in line] for i in range(4)]
        out = []
        for j in range(len(line)):
            for a, b in zip(rings, rings[1:]):
                p0, p1 = a[j], b[j]
                if p0[0] <= x <= p1[0]:
                    t = (x - p0[0]) / (p1[0] - p0[0])
                    out.append(tuple(lerp(u, v, t) for u, v in zip(p0, p1)))
                    break
        return out

    def sweep(line, mats):
        """line runs clockwise seen from the desk's left end: (depth, height)."""
        mats = [mats] * len(line) if isinstance(mats, str) else mats
        rings = [[at(i, d, z) for d, z in line] for i in range(4)]
        for a, b in zip(rings, rings[1:]):
            for j in range(len(line)):
                k = (j + 1) % len(line)
                put((a[j], b[j], b[k], a[k]), mats[j])
        put(rings[0], M.case)
        put(rings[-1][::-1], M.case)
        if part is not None:
            for x, turn in ((lo, 1), (hi, -1)):
                if abs(x) < 23:
                    s = section(x, line)
                    if len(s) == len(line):
                        m.f([m.v((q[0] - mid, 11.6 - q[1], q[2])) for q in s[::turn]], M.case, smooth=False)

    C = M.case
    # One outline: kick plate, knee space, drawers, key shelf, screens and roof.
    sweep([(0, 0), (10.6, 0), (10.6, 1.6), (5.4, 3.6), (2.6, 8.2), (2.6, 10.2), (11.8, 11), (12.2, 12.8), (11.8, 14.6), (11.8, 15.7), (6.4, 17.1),
           (6.4, 18.1), (4.4, 23.1), (3.2, 23.7), (0, 23.7)],
          [M.plate, M.plate, M.plate, M.plate, C, C, M.rust, M.rust, C, M.panel, C, M.face, M.roof, M.roof, C])

    def spot(i, low, high):
        """Places on facet i: u runs along it, t up the slope, h out of it."""
        (d, z), (D, Z) = low, high
        n = math.hypot(D - d, Z - z)

        def at_(u, t, h):
            e, w = d + (D - d) * t + h * (Z - z) / n, z + (Z - z) * t + h * (d - D) / n
            return tuple(lerp(q, r, u) for q, r in zip(at(i, e, w), at(i + 1, e, w)))
        return at_

    def cell(P, u, t, U, T, mat, h=0.12):
        """A flat light."""
        put((P(u, t, h), P(U, t, h), P(U, T, h), P(u, T, h)), mat)

    def cap(P, u, t, U, T, mat, h=0.6):
        """A keycap or a fader."""
        e, f = (U - u) * 0.14, (T - t) * 0.14
        low = [P(*q, 0) for q in ((u, t), (U, t), (U, T), (u, T))]
        top = [P(*q, h) for q in ((u + e, t + f), (U - e, t + f), (U - e, T - f), (u + e, T - f))]
        put(top, mat)
        for a in range(4):
            b = (a + 1) % 4
            put((low[a], low[b], top[b], top[a]), mat)

    def window(P, u, t, U, T, h=0.45):
        """A black screen in a raised steel frame."""
        e, f = (U - u) * 0.05, (T - t) * 0.09
        rings = [[P(*q) for q in ((u + k * e, t + k * f, g), (U - k * e, t + k * f, g), (U - k * e, T - k * f, g), (u + k * e, T - k * f, g))]
                 for k, g in ((0, 0), (0, h), (1, h), (1, 0.15))]
        for a, b in zip(rings, rings[1:]):
            for q in range(4):
                put((a[q], a[(q + 1) % 4], b[(q + 1) % 4], b[q]), M.rim)
        put(rings[3], M.panel)

    shelf, face = ((11.8, 15.7), (6.4, 17.1)), ((6.4, 18.1), (4.4, 23.1))
    # Facet 0: a fader on a two-tone track for each channel, under a red readout.
    P = spot(0, *shelf)
    for j in range(7):
        u, t = (j + 0.5) / 7, (0.3, 0.6, 0.45, 0.75, 0.2, 0.55, 0.35)[j]
        for y0, y1, mat in ((0.1, 0.5, (M.red, M.blue)[j % 2]), (0.5, 0.92, (M.yellow, M.white)[j % 2])):
            cell(P, u - 0.022, y0, u + 0.022, y1, mat)
        cap(P, u - 0.05, t - 0.1, u + 0.05, t + 0.1, M.cap, 0.8)
    P = spot(0, *face)
    for u, U in ((0.06, 0.48), (0.54, 0.94)):
        window(P, u, 0.12, U, 0.88)
        for t, row in ((0.28, "110111"), (0.56, "111011")):
            w = (U - u - 0.1) / 6
            for j, c in enumerate(row):
                if c == "1":
                    cell(P, u + 0.05 + (j + 0.1) * w, t, u + 0.05 + (j + 0.9) * w, t + 0.17, M.red, 0.22)
    # Facet 1: three rows of keys that end in a blue one, a blue level screen, a
    # yellow one, and two dials with their switches between them. The wide desk has
    # two such sets.
    runs = 2 if wide else 1

    def run(P, n):
        return lambda u, t, h: P((u + n) / runs, t, h)

    for n in range(runs):
        P = run(spot(1, *shelf), n)
        for r in range(3):
            for j in range(11):
                mat = M.bluecap if j == 10 else (M.redcap, M.yellowcap, M.redcap, M.orangecap)[(j + r * 3) % 4]
                cap(P, (j + 0.14) / 11, 0.07 + r * 0.31, (j + 0.86) / 11, 0.3 + r * 0.31, mat)
        P = run(spot(1, *face), n)
        for u, U, mat, bars in ((0.04, 0.34, M.blue, (0.9, 0.45, 0.8, 0.6)), (0.66, 0.96, M.yellow, (0.8, 0.8, 0.95, 0.5))):
            window(P, u, 0.12, U, 0.88)
            for j, v in enumerate(bars):
                x = u + 0.035 + j * 0.061
                cell(P, x, 0.24, x + 0.036, 0.24 + 0.54 * v, mat, 0.22)
        for u in (0.43, 0.57):
            ring = [(u + 0.055 * cos(a), 0.63 + 0.25 * sin(a)) for a in (i * TAU / 10 for i in range(10))]
            for a, b in zip(ring, ring[1:] + ring[:1]):
                put((P(*a, 0), P(*b, 0), P(*b, 0.5), P(*a, 0.5)), M.rim)
            put([P(*q, 0.5) for q in ring], M.panel)
            put((P(u - 0.007, 0.6, 0.56), P(u + 0.007, 0.6, 0.56), P(u + 0.03, 0.81, 0.56), P(u + 0.02, 0.83, 0.56)), M.white)
            for k in (-0.03, 0.03):
                cap(P, u + k - 0.016, 0.08, u + k + 0.016, 0.32, M.redcap if k < 0 else M.yellowcap, 0.8)
    # Facet 2: rows of paired keys under a yellow readout.
    P = spot(2, *shelf)
    for r in range(3):
        for j in range(6):
            cap(P, (j + 0.14) / 6, 0.07 + r * 0.31, (j + 0.86) / 6, 0.3 + r * 0.31, M.yellowcap if (j + r) % 2 else M.orangecap)
    P = spot(2, *face)
    for u, U in ((0.06, 0.48), (0.54, 0.94)):
        window(P, u, 0.12, U, 0.88)
        for j in range(3):
            for t in (0.26, 0.44, 0.62):
                if (j, t) != (1, 0.62):
                    x = u + 0.05 + j * 0.115
                    cell(P, x, t, x + 0.08, t + 0.12, M.yellow, 0.22)
    # The rust drawers under the shelf, split by gray posts.
    for i in range(3):
        for P in (spot(i, (11.8, 11), (12.2, 12.8)), spot(i, (12.2, 12.8), (11.8, 14.6))):
            for u in ((0.02, 0.5, 0.98) if i != 1 else [lerp(0.02, 0.98, k / (4 * runs)) for k in range(4 * runs + 1)]):
                cell(P, u - 0.012, 0, u + 0.012, 1, C, 0.1)
    done(m, size=1024 if part is None else 512)


BACK = "back"
MODELS = {
    "wraparound-control-desk": (partial(wraparound, "wraparound-control-desk"), prop(["19F9", "19F10", "19F11"], BACK)),
    "wraparound-control-desk-wide": (partial(wraparound, "wraparound-control-desk-wide", "wide"), prop(["20F9", "20F10", "20F11"], BACK)),
    "wraparound-control-desk-left": (partial(wraparound, "wraparound-control-desk-left", -1), prop(["20F11"], BACK)),
    "wraparound-control-desk-middle": (partial(wraparound, "wraparound-control-desk-middle", 0), prop(["20F9"], BACK)),
    "wraparound-control-desk-right": (partial(wraparound, "wraparound-control-desk-right", 1), prop(["20F10"], BACK)),
}
