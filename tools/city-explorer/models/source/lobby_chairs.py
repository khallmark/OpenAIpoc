"""The chairs and the stool that most buildings share: a cantilever armchair, a
white moulded side chair, a gilt dining chair and a round pedestal stool."""

from chair_parts import *

USES = ["chair_parts.py"]
UNDER = ["underside"]
OPEN = (False, False)


def bend(path, r=1.0):
    """Cut each corner of a path at r true units from it, so a tube turns twice."""
    pts = [Vector((x, y, z * TALL)) for x, y, z in path]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        out += [b + (q - b).normalized() * min(r, (q - b).length / 2.1) for q in (a, c)]
    return [(x, y, z / TALL) for x, y, z in (*out, pts[-1])]


def cantilever(k):
    """One bent tube carries two leather cushions. The sitter faces -y."""
    w, d, h, rise = 6, 5.5, 6, 5.25
    top, low = h + rise, h + 1.15
    back = lambda z: d - 0.7 + (z - h) * 0.13
    side, front, rear, rail, arm = w + 0.18, -d + 0.65, d - 0.65, h - 1.72, h + 3

    def seat(x, y, z):
        return x * w, y * d, h - 0.8 + 0.8 * z + 0.28 * x * x - 0.18 * y

    def rest(x, y, z):
        level = low + (top - low) * (y + 1) / 2
        return x * w * (0.97 + 0.03 * y), back(level) - 0.8 * z - 0.7 * x * x - 0.2 * (1 - y * y), level

    # Each cushion rolls over a piped edge into a crowned face.
    for place in (seat, rest):
        rings = [(0.92, -1), (0.99, -0.3), (1, 0.12), (0.93, 0.7), (0.6, 0.98), (0, 1)]
        k.skin([[place(x * s, y * s, z) for x, y in oval(16, 1, 1, 0.36)] for s, z in rings],
               lambda band, i: "trim" if band == 1 else "cloth")
    right = [(side, back(top), top), (side, rear, rail), (side, front, rail), (side, front, 0.3)]
    left = [(-x, y, z) for x, y, z in reversed(right)]
    k.tube(bend([(side, front + 1.5, 0.3), (side, rear, 0.3), (-side, rear, 0.3), *left, *right, (side, front + 1.5, 0.3)]), 0.49, "chrome", 4, OPEN)
    post = lambda z: rear + (z - rail) * (back(top) - rear) / (top - rail)
    for x in (-side, side):
        # The arm rises from the front leg and runs back into the upright.
        k.tube(bend([(x, front, rail - 0.6), (x, front, arm), (x, post(arm), arm)]), 0.4, "chrome", 4, OPEN)
        k.pad(oval(8, 0.58, 1.9, 0.5), [(0.9, arm), (1, arm + 0.2), (0.86, arm + 0.42)], "arm", (x, 1.4))
        for y in (front + 1.5, rear - 1.2):
            k.stick([(x, y - 0.6, 0.32), (x, y + 0.6, 0.32)], 1.12, 1.05, "glide")
    for y in (front + 1.4, rear - 1.2):
        k.tube([(-side, y, rail), (side, y, rail)], 0.5, "bar", 4, OPEN)
    z = low + 0.55
    y = back(z) + 0.56
    k.tube([(-side, post(z), z), (1 - side, y, z), (side - 1, y, z), (side, post(z), z)], 0.45, "bar", 4, OPEN)


def side_chair(shape):
    def draw(k):
        """A moulded shell with a loose cushion and short arms. The sitter faces +y."""
        rim = oval(16, 5.6, 5.2, 0.38)
        tilt = lambda s, z: [(x * s, y * s + 0.1, z - 0.018 * y * s) for x, y in rim]
        k.skin([tilt(s, z) for s, z in ((0.9, 4.5), (1, 4.85), (1, 5.35), (0.93, 5.6))], "shell")
        k.skin([tilt(s, z) for s, z in ((0.88, 5.5), (0.91, 5.75), (0.91, 6.08), (0.8, 6.29), (0.42, 6.43), (0, 6.45))], "seat", caps=(False, False))
        k.turned([(0.36, 6.4), (0.22, 6.54), (0, 6.56)], "seat", 6, (0, 0.1), OPEN)
        # The back leans, and its middle is dished away from the sitter.
        lean = lambda x, y, z: (x, y - 4.7 - (z - 5) * 0.2 - 0.7 * (1 - x * x / 32), z)
        low, high = 5.3, 12.4
        if shape == "panel":
            half = [(5.65, 1.25, 0.3), (5.4, 0.55, 0.5), (4.8, 0.13, 0.58), (2.6, 0, 0.58)]
            rings = []
            for x, drop, t in [(-x, *c) for x, *c in half] + half[::-1]:
                foot, top = low + drop * 0.3, high - drop
                rings.append([lean(x, y, z) for y, z in ((-t, foot + 0.2), (-t * 1.14, top - 0.5), (-t * 0.6, top), (t * 0.6, top), (t * 1.14, top - 0.5), (t, foot + 0.2))])
            k.skin(rings, "shell")
        else:
            # Four rails with the same outer corners surround the opening.
            middle, half = (low + high) / 2, (high - low) / 2
            loop = oval(20, 1, 1, 0.33)
            section = ((1, 0), (0.95, 0.55), (0.77, 0.55), (0.72, 0), (0.77, -0.55), (0.95, -0.55))
            rings = [[lean(x * 5.65 * s, y, middle + z * half * s) for s, y in section] for x, z in loop]
            k.skin([*rings, rings[0]], "shell", caps=OPEN)
        for s in SIDES:
            k.tube([(s * x, y, z) for x, y, z in ((4.3, 3.8, 4.95), (4.85, 4.4, 3.4), (5.5, 5.4, 0))], [0.95, 0.85, 0.52], "shell", 5, (False, True))
            k.tube([(s * x, y, z) for x, y, z in ((4.8, -5.35, 7), (4.85, -4.75, 5), (5.05, -5.1, 3.4), (5.7, -6.5, 0))], [0.4, 0.92, 0.85, 0.52], "shell", 5)
            # The short arms are cantilevered from the edges of the back.
            arm = ((5.15, -5.7, 8.12, 0.5, 0.7), (5.95, -3.8, 8.12, 0.82, 0.42), (6.05, -0.6, 7.75, 0.95, 0.36), (6.05, 0.75, 7.52, 0.5, 0.22))
            k.skin([[(s * (x + u), y, z + v) for u, v in oval(6, wide, thick, 0.7)] for x, y, z, wide, thick in arm], "shell")
    return draw


def gilt(k):
    """A carved gilt chair with a blue medallion back. The sitter faces +y."""
    rim = oval(16, 4.9, 4.6, 0.72)
    rings = [(0.9, 5.3), (1.02, 5.55), (0.98, 5.8), (1.02, 6.1), (0.95, 6.35), (0.91, 6.85), (0.7, 7.27), (0, 7.44)]
    k.skin([[(x * s, y * s + 0.2, z) for x, y in rim] for s, z in rings], lambda band, i: "gold" if band < 4 else "cloth")
    lean = lambda x, y, z: (x, y - 4.1 - (z - 6) * 0.17, z)
    middle, wide, high = 11, 3.95, 5.15 / TALL
    loop = oval(16, 1, 1)
    at = lambda size, y: [lean(u * (wide + size), y, middle + v * (high + size / TALL)) for u, v in loop]
    frame = [[lean(u * (wide + r), y, middle + v * (high + r / TALL)) for r, y in ((0.58, 0), (0.1, 0.68), (-0.5, 0.35), (-0.5, -0.35), (0.1, -0.62))] for u, v in loop]
    k.skin([*frame, frame[0]], "gold", caps=OPEN)
    # The medallion domes on the sitter's side and is flatter behind.
    k.skin([at(-wide, -0.62), at(-1.7, -0.6), at(-0.35, -0.25), at(-0.35, 0.35), at(-1.2, 0.76), at(-2.6, 0.93), at(-wide, 0.96)],
           lambda band, i: "rear" if band < 2 else "cloth")
    for s in SIDES:
        k.tube([lean(*q) for q in ((s * 3.1, 0, 5.6), (s * 2.5, 0.1, 6.9), (s * 2.75, 0, 8.5))], [0.6, 0.42, 0.5], "gold", 4, OPEN)
        # The crest is two scrolls that curl round a carved shell.
        k.tube([lean(*q) for q in ((0, 0.1, 14.35), (s * 1, 0.15, 14.75), (s * 1.9, 0.1, 14.25), (s * 2.35, 0.05, 13.5))], [0.3, 0.45, 0.36, 0.2], "gold", 4, (False, True))
    fan = [(-0.62, 14.7), (-0.45, 15.05), (0, 15.2), (0.45, 15.05), (0.62, 14.7), (0, 14.25)]
    k.skin([[lean(x * s, y, 14.7 + (z - 14.7) * s) for x, z in fan] for s, y in ((0.6, -0.3), (1, 0), (0.6, 0.5))], "gold")
    # The same shell hangs from the middle of the front rail.
    k.skin([[(x * s, y, 5.4 - (z - 14.7) * s) for x, z in fan] for s, y in ((1, 4.5), (1, 4.95), (0.6, 5.3))], "gold", caps=(False, True))
    for x, y in corners(1, 1):
        # The knee swells outward, the ankle turns in and the toe kicks out.
        knee = ((3.6, 5.9, 0.75), (4.4, 5.35, 0.9), (4.65, 4.3, 0.76), (4.2, 2.4, 0.48), (3.9, 1.1, 0.38), (4.5, 0.32, 0.5), (5, 0.24, 0.3))
        k.tube([(x * r, y * r * 0.96 + 0.2, z) for r, z, _ in knee], [r for _, _, r in knee], "gold", 4, (False, True))


def round_stool(k):
    """A buttoned leather seat on a chrome pedestal with a foot rail."""
    k.turned([(3.3, 0), (3.3, 0.25), (2.6, 0.6), (1.3, 1.3), (0.72, 2.6), (0.72, 3.3), (1.7, 4.1)], "chrome", 14, caps=(True, False))
    rail = [(2.7 * cos(i * TAU / 12), 2.7 * sin(i * TAU / 12), 2.55) for i in range(12)]
    around = [[(x * (1 + u / 2.7), y * (1 + u / 2.7), z + v / TALL) for u, v in ((0.28, 0), (0, 0.28), (-0.28, 0), (0, -0.28))] for x, y, z in rail]
    k.skin([*around, around[0]], "chrome", caps=OPEN)
    for x, y in ((2.7, 0), (0, 2.7)):
        k.tube([(-x, -y, 2.55), (x, y, 2.55)], 0.22, "chrome", 4, OPEN)
    k.turned([(4.3, 4), (4.85, 4.12), (4.85, 4.6), (4.6, 4.7)], "chrome", 18, caps=(True, False))
    k.turned([(4.75, 4.6), (5.3, 4.95), (5.2, 5.25), (4.95, 5.42)], "rim", 18, caps=OPEN)
    k.turned([(4.95, 5.42), (4.1, 5.72), (2.2, 5.92), (0, 5.95)], "top", 18, caps=OPEN)
    # One button in the middle and six around it.
    for x, y, z in [(0, 0, 5.93), *((2.9 * cos(i * TAU / 6), 2.9 * sin(i * TAU / 6), 5.83) for i in range(6))]:
        k.turned([(0.42, z - 0.06), (0.25, z + 0.1), (0, z + 0.13)], "rim", 6, (x, y), OPEN)


CHROME = ("trim", "chrome", 0xB6B6B6)


def lounge(name, cloth, trim, covers):
    return model(name, cantilever, {
        "cloth": ("suit", "leather", cloth), "trim": ("suit", "leather", trim), "chrome": CHROME,
        "bar": ("plate", "steel", 0x717986), "arm": ("grip", "plastic", 0x8A968E), "glide": ("dark", "plastic", 0x616161)}, covers, UNDER)


def moulded(name, shell, seat, covers, shape="panel"):
    return model(name, side_chair(shape), {"shell": ("paint", "plastic", shell), "seat": ("suit", "fabric", seat)}, covers, UNDER, 0.92)


def bar(name, top, rim, covers):
    return model(name, round_stool, {"top": ("suit", "leather", top), "rim": ("suit", "leather", rim), "chrome": CHROME}, covers, UNDER)


MODELS = {
    "cantilever-chair-black": lounge("cantilever-chair-black", 0x201818, 0x413838,
                                     "01F152 01F153 01F154 01F155 02F47 02F48 02F49 03F108 10F117 10F118 10F119"),
    "cantilever-chair-sand": lounge("cantilever-chair-sand", 0xCFBAA6, 0x928669, "01F170 01F171 01F172 01F173"),
    "cantilever-chair-slate": lounge("cantilever-chair-slate", 0x283030, 0x304541,
                                     "01F174 01F175 01F176 01F177 02F54 02F55 02F66 02F67 03F127 03F129 06F90"),
    "cantilever-chair-umber": lounge("cantilever-chair-umber", 0x2C2828, 0x595151, "25F76 25F78"),
    "cantilever-chair-graphite": lounge("cantilever-chair-graphite", 0x303034, 0x595151, "28F94 28F95 28F96 28F97"),
    "cantilever-chair-coal": lounge("cantilever-chair-coal", 0x181818, 0x413838, "30F85"),
    "cantilever-chair-silver": lounge("cantilever-chair-silver", 0xBEBEBE, 0x8A968E, "07F113 07F114 07F115 07F116"),
    "white-side-chair": moulded("white-side-chair", 0xB6B6B6, 0x201818,
                                "01F160 01F161 01F178 01F179 06F92 06F93 06F94 06F95 10F142 10F143"),
    "white-side-chair-olive": moulded("white-side-chair-olive", 0xB6B6B6, 0x1C1810, "04F78 04F79"),
    "white-side-chair-brown": moulded("white-side-chair-brown", 0xB6B6B6, 0x301810, "07F121 07F122"),
    "white-side-chair-ivory": moulded("white-side-chair-ivory", 0xB6B2AE, 0x1C2014, "28F98 28F99"),
    "white-side-chair-open": moulded("white-side-chair-open", 0xB6B6B6, 0x201818, "30F82", "open"),
    "gilt-dining-chair": model("gilt-dining-chair", gilt, {
        "gold": ("trim", "gilt", 0xCFAA5D), "cloth": ("suit", "fabric", 0x309EFF), "rear": ("suit", "fabric", 0x4D8ADB)},
        "15F188 15F189 15F190 15F191 15F192 15F193 15F194 15F195 50F127 50F129 50F130", UNDER, 0.93),
    "round-stool-gray": bar("round-stool-gray", 0x798686, 0x8A9AA2, "01F158 03F203 20F65 30F64"),
    "round-stool-blue": bar("round-stool-blue", 0x2861D3, 0x4D8ADB, "02F94 03F201 06F98"),
    "round-stool-tan": bar("round-stool-tan", 0xBA9669, 0xA67961, "10F196"),
}
