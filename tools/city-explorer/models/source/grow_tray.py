"""The Hydro Farm's bed of cultured flesh in a tray of nutrient, fed by a lamp
over its head. It is two Ground tiles wide and three long. The middle tile
repeats, so the maps make trays from two to nine tiles long. One set of sprites
runs down the map and the other, a mirror image, across it."""

from vat_parts import *

USES = ["vat_parts.py"]
X, W, BACK, FRONT = 24.5, 20.5, 2.0, 69.0
LOW, RIM, BED = 6.3, 12.0, 10.7


class Bed(Plan):
    """Settles the tray and lifts the lamp to where the sprites show them."""

    def spot(self, p):
        keys = ((0, 0), (4, 0), (6, -1), (21.2, -1), (36, 1), (40, 1))
        z = p[2]
        a, b = next((a, b) for a, b in zip(keys, keys[1:]) if z <= b[0])
        return super().spot((p[0], p[1], z + lerp(a[1], b[1], (z - a[0]) / (b[0] - a[0]))))


def folds(y, a):
    """The outline of the flesh; it repeats every tile."""
    return 1 + 0.075 * sin(y * pi / 4 + 2 * a) + 0.055 * sin(y * pi * 5 / 12 - 3 * a + 1) + 0.03 * sin(y * pi / 12 + 7 * a)


def wet(axis):
    """Glistening ridges across the bed, purple in the folds."""
    def pattern(n, c, r):
        ridge = looped(n, 0.16, along=5.2, detail=4, rough=0.6, axis=axis)
        lump = looped(n, 0.5, along=1.3, detail=3, axis=axis)
        c = n.mix(n.ramp(ridge, 0.50, 0.36), c, rgb(0x3A1424))
        c = n.mix(n.math("MULTIPLY", n.ramp(ridge, 0.54, 0.70), 0.7), c, rgb(0xCC8680))
        c = n.mix(n.math("MULTIPLY", n.ramp(lump, 0.55, 0.72), 0.5), c, rgb(0x8A3A6E))
        return c, r, (n.math("ADD", ridge, n.math("MULTIPLY", lump, 0.4)), 1.6)
    return pattern


def tray(p, across):
    axis = "x" if across else "y"
    look = lambda slot, *a, **k: coat(f"{p}.{slot}", *a, axis=axis, **k)
    m = Bed("tray", (3, 2) if across else (2, 3), across)
    shell = look("paint", 0x8C978E, 0.42, 0.2, tint=0x848F87, edge=0xB8C2B8)
    bed = look("nutrient.visor", 0x3A5688 if across else 0x4A86D4, 0.1, 0.0, soot=0.3, bevel=0)
    chrome = look("trim", 0xD0D4D8, 0.15, 0.95)
    flesh = look("gill", 0xA04A48, 0.24, 0.0, soot=0.5, bevel=0, pattern=wet(axis))
    gold = look("bulb.paint", 0xE8902C if across else 0xF0B428, 0.14, 0.1, soot=0.1, bevel=0)
    pipe = look("pipe.paint", 0xE2C440, 0.3, 0.1, soot=0.1, bevel=0)

    ring = lambda e, z: [(X - W + e, BACK + e, z), (X + W - e, BACK + e, z), (X + W - e, FRONT - e, z), (X - W + e, FRONT - e, z)]
    inside = (X, 35, 9)
    for a, b in ((ring(0.4, LOW), ring(0, LOW + 0.4)), (ring(0, LOW + 0.4), ring(0, RIM))):
        for i in range(4):
            m.face([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], inside, shell)
    m.face(ring(0.4, LOW), inside, shell)
    a, b, c = ring(0, RIM), ring(1.4, RIM), ring(1.6, BED)
    for i in range(4):
        j = (i + 1) % 4
        m.face([a[i], a[j], b[j], b[i]], (X, 35, 0), shell)
        mx, my = (b[i][0] + b[j][0]) / 2, (b[i][1] + b[j][1]) / 2
        m.face([b[i], b[j], c[j], c[i]], (2 * mx - X, 2 * my - 35.5, BED), shell)
    m.face(c, (X, 35, 0), bed)
    # The headboard, with a control panel on its end.
    m.slab((X - W, BACK, RIM), (X + W, 8.5, 21.2), shell, 0.35)
    end = X + W
    m.slab((end - 0.3, 3, 12.8), (end + 0.35, 7.6, 19.4), look("panel.dark", 0x24282A, 0.4, 0.2, bevel=0), 0)
    for i, (slot, color) in enumerate((("red.paint", 0xD8301C), ("yellow.paint", 0xE8C83C), ("blue.paint", 0x4D8ADB))):
        m.slab((end, 4.2, 13.5 + i * 2), (end + 0.7, 6.4, 14.5 + i * 2), look(slot, color, 0.3, 0.0, bevel=0), 0)
    # Bent chrome feet at the corners.
    for s in (-1, 1):
        for y, t in ((BACK + 3, -1), (FRONT - 3, 1)):
            x = X + s * (W - 3)
            m.pipe([(x, y, LOW + 0.3), (x + s * 0.3, y + t * 0.3, 3.7), (x + s * 2.6, y + t * 2.4, 2.6)], 0.8, chrome, sides=5)
    # The flesh is closed at both ends and open underneath.
    first, last, sides = 9.6, 66.0, 12
    lines = [first + 0.2, 10.8, 13.2, *[15.6 + 2.4 * i for i in range(19)], 61.2, 63.6, last - 0.2]
    rows = []
    for y in lines:
        d = min(y - first, last - y)
        s = math.sqrt(1 - ((11 - d) / 11) ** 2) * 0.88 + 0.12 if d < 11 else 1
        rows.append([(24 + 14.2 * s * folds(y, a) * cos(a), y, BED - 0.2 + 7.7 * s * folds(y, a) * sin(a) ** 0.85) for a in (pi * i / sides for i in range(sides + 1))])
    m.sheet(rows, (24, 38, BED), flesh, test=(9, 6))
    for row in (rows[0], rows[-1]):
        m.face(row, (24, 38, BED), flesh, True)
    # The feeding lamp: a gold pod on a chrome stem, and the pipe to the bed.
    lx, ly = 26.4, 5.2
    m.pipe([(lx, ly, 21.2), (lx, ly, 25)], 1.4, chrome, sides=8, caps=False)
    pod = [(24.3, 0.1), (24.6, 1.5), (26.4, 2.9), (29, 3.5), (31.6, 3.1), (33.8, 1.9), (34.9, 0.6)]
    m.sheet([[(lx + r * cos(i * TAU / 12), ly + r * sin(i * TAU / 12), z) for i in range(12)] for z, r in pod], (lx, ly, 29), gold, wrap=True, test=(3, 0))
    m.pipe([(lx, ly, 34.4), (lx, ly, 37.2), (lx, ly + 1.4, 38.4), (lx, 17.2, 38.4), (lx, 18.6, 37.2), (lx, 18.6, 17)], 0.75, pipe, sides=6)
    bake([m.object()], 1024, occlusion=4, margin=16)


GUESSES = ["back of the headboard", "underside"]
MODELS = {
    "grow-tray": (lambda: tray("grow-tray", False), prop(["18F77-84"], *GUESSES)),
    "grow-tray-across": (lambda: tray("grow-tray-across", True), prop(["18F85-92"], *GUESSES)),
}
