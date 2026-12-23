"""Two-tile control desk: a bed of keys on a deck that sweeps up into a high
back with three windows. One shape in nine colours."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

# Building: (body, window, front tile, back tiles)
COLOURS = {
    "police": (0x2C2828, 0xDBDFE7, "02F76", "02F77"),
    "school": (0x2D1A15, 0xC3DBEB, "04F149", "04F150"),
    "corporate": (0x301810, 0xDFDFDF, "07F127", "07F128"),
    "astrodome": (0x3C2820, 0xC7CBC7, "10F177", "10F178"),
    "residence": (0x2C1C18, 0xC3DBEB, "15F90", "15F91"),
    "armory": (0x3B2013, 0xDFDFDF, "22F112", "22F113", "26F85"),
    "robotics": (0x412414, 0xE7EFF7, "23F125", "23F126"),
    "construction": (0x2D1A15, 0x8AAEDB, "27F85", "27F86"),
    "warehouse": (0x1E2018, 0xC3DBEB, "30F214", "30F215"),
}
# Walls are 3 units deep, so everything on the face of the back clears 3.
FACE = 3.4
DECK = [(FACE, 15.5), (3.55, 14), (4.1, 12.6), (5.1, 11.2), (6.6, 9.9), (8.5, 8.9), (11, 8.2), (23.6, 7.5)]
WINDOWS = [(4.5, 10.5), (13.5, 28.5), (33.5, 44.5)]
BED = (8.2, 21.8)


def slope(x):
    return z(9.25 - (x - BED[0]) * 0.0956)


def keyed(n, c, r):
    """One of three greys for each key."""
    x, y = n.new("SeparateXYZ", {0: n.pos}).outputs[:2]
    cell = n.new("CombineXYZ", {
        0: n.math("FLOOR", n.math("DIVIDE", n.math("SUBTRACT", x, BED[0] - 12), (BED[1] - BED[0]) / 7)),
        1: n.math("FLOOR", n.math("DIVIDE", y, 2)),
    }).outputs[0]
    v = n.new("TexWhiteNoise", {"Vector": cell}).outputs[0]
    c = n.mix(n.math("GREATER_THAN", v, 0.45), rgb(0x86888E), c)
    return n.mix(n.math("GREATER_THAN", v, 0.8), c, rgb(0x64666A)), r, None


def console(name, body, pane):
    def build():
        def look(part, *args, **options):
            return material(f"{name}.{part}", *args, **options).name

        paint = look("body.paint", body, 0.75, bevel=0.2)
        chrome = look("edge.trim", 0xCDD0D0, 0.28, 0.35, bevel=0.12)
        steel = look("frame.plate", 0x5C5F60, 0.45, 0.3, bevel=0.1)
        bed = look("bed.dark", 0x2C2E30, 0.7)
        keys = look("keys.paint", 0xBBBCBA, 0.45, bevel=0.08, custom=keyed)
        glass = look("window.glass", pane, 0.4, alpha=0.88, bevel=0)

        m = tiled("desk", 24, 48)
        y0, y1 = 0.3, 47.7
        # The sweep is smooth; the straight sides are flat.
        profile = [(x, z(h)) for x, h in DECK]
        skin(m, [[(x, y0, h), (x, y1, h)] for x, h in profile], [paint] * (len(profile) - 1), smooth=True)
        outline = [(0.3, 0), (0.3, profile[0][1]), *profile, (23.6, 0)]
        for y in (y0, y1):
            points = [(x, y, h) for x, h in outline]
            face(m, points if y == y1 else points[::-1], paint)
        face(m, [(23.6, y0, 0), (23.6, y1, 0), (23.6, y1, profile[-1][1]), (23.6, y0, profile[-1][1])], paint)
        face(m, [(0.3, y1, 0), (0.3, y0, 0), (0.3, y0, profile[0][1]), (0.3, y1, profile[0][1])], paint)

        face(m, [(0.3, y1, 0), (23.6, y1, 0), (23.6, y0, 0), (0.3, y0, 0)], paint)
        face(m, [(0.3, y0, profile[0][1]), (FACE, y0, profile[0][1]), (FACE, y1, profile[0][1]), (0.3, y1, profile[0][1])], paint)

        # The back stands on the deck: a steel sill, posts, a beam and a rail.
        m.box((0.3, y0, z(15.5)), (FACE, y1, z(17)), steel, 0)
        m.box((FACE - 0.2, y0, z(15.4)), (FACE + 0.3, y1, z(15.65)), chrome, 0)
        ends = [y0, *(y for w in WINDOWS for y in w), y1]
        for a, b in zip(ends[::2], ends[1::2]):
            m.box((0.3, a, z(17)), (FACE, b, z(19.3)), paint, 0)
        m.box((0.3, y0, z(19.3)), (FACE, y1, z(19.55)), paint, 0)
        m.box((0.1, y0, z(19.5)), (FACE + 0.1, y1, z(19.95)), steel, 0.12)
        for y in (0.9, 2.8, 11.0, 12.6, 29.5, 31.6):
            m.box((FACE - 0.1, y, z(15.65)), (FACE + 0.3, y + 0.5, z(19.5)), chrome, 0)
        for a, b in WINDOWS:
            m.box((FACE - 0.1, a, z(16.9)), (FACE + 0.15, b, z(17.15)), steel, 0)

        # Bright edging round the near end and along the front.
        m.box((0.1, y1 - 0.1, 0), (FACE + 0.1, 48, z(19.9)), chrome, 0.1)
        m.box((FACE, y1 - 0.1, z(6.3)), (24, 48, z(7.1)), chrome, 0)
        m.box((23.5, 0, z(6.3)), (24, y1, z(6.9)), chrome, 0)
        m.prism([(BED[0], z(7)), (BED[1], z(7)), (BED[1], slope(BED[1])), (BED[0], slope(BED[0]))], 5.7, 44.3, bed, axis="y", bevel=0)

        w = tiled("windows", 24, 48)
        for a, b in WINDOWS:
            lo, hi = z(16.95), z(19.35)
            face(w, [(3.12, a, lo), (3.12, b, lo), (3.12, b, hi), (3.12, a, hi)], glass)
            face(w, [(0.5, b, lo), (0.5, a, lo), (0.5, a, hi), (0.5, b, hi)], glass)

        # Three rows of keys, repeated along the bed.
        wide, rows, objects = (BED[1] - BED[0]) / 7, [], [m.object(), w.object()]
        for k in range(3):
            r = tiled(f"keys_{k}", 24, 48)
            for i in range(7):
                u, v = BED[0] + (i + 0.5) * wide, 7 + 2 * k
                ring = lambda s, h: [(u + a * s, v + b * s, slope(u + a * s) + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                low, top = ring(0.84, 0), ring(0.66, 0.95)
                for j in range(4):
                    face(r, [low[j], low[(j + 1) % 4], top[(j + 1) % 4], top[j]], keys)
                face(r, top, keys)
            rows.append(r.object())
        order = [0, 1, 2, 1, 0, 2, 0, 1, 0, 2, 1, 2, 0, 1, 2, 0, 2, 1, 0]
        for j, k in enumerate(order[3:], 3):
            place(rows[k], f"keys_{k}_{j}", (0, -2 * (j - k), 0))
        bake([*objects, *rows], 512, margin=3)
    return build


MODELS = {
    f"keyboard-console-{where}": prop(console(f"keyboard-console-{where}", body, pane), tiles, ["plain rear", "far end"])
    for where, (body, pane, *tiles) in COLOURS.items()
}
