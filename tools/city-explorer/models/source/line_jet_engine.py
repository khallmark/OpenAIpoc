"""The jet engines on the Launch Facility's assembly lines: a silver intake drum,
a core wrapped in pipes, a riveted casing and a nozzle. One is six Ground tiles
long, two wide and two floors high, and its nozzle points along the map's x axis.
The lines hold loose and repeated sections as well as whole engines, so the
engine is also closed on every plane between two tiles."""

from vat_parts import *

USES = ["vat_parts.py"]
Y, Z, SIDES = 28, 16.5, 12
# (x, radius, part of the band that ends here)
SKIN = [(0.2, 17.4, None), (0.2, 19.0, "drum"), (1.2, 19.5, "drum"), (23.9, 19.5, "drum"),
        (26.4, 17.7, "frame"), (72, 17.1, "core"), (77, 16.6, "black"), (77, 19.6, "frame"), (81, 19.6, "frame"),
        (81, 17.7, "black"), (83, 18.6, "casing"), (110, 16.6, "casing"), (110, 17.3, "black"), (113.5, 17.1, "black"),
        (113.5, 16, "casing"), (130, 13.4, "casing"), (138, 12.3, "tip"), (142.6, 11.8, "black"), (142.6, 10.8, "black"), (127, 8.6, "black")]


def at(x, r, a):
    return (x, Y + 1.04 * r * cos(a), Z + 1.04 * r * sin(a) / TALL)


def ring(x, r):
    return [at(x, r, (i + 0.5) * TAU / SIDES) for i in range(SIDES)]


def radius(x):
    for (a, r, _), (b, s, _) in zip(SKIN, SKIN[1:]):
        if a <= x <= b and b > a:
            return r + (s - r) * (x - a) / (b - a)
    return SKIN[-1][1]


def around(n):
    """Distance along the engine in map steps, and the turn round it from 0 to 1."""
    x = axes(n)
    turn = n.math("ARCTAN2", n.math("SUBTRACT", x[2], high(Z)), n.math("ADD", x[1], Y - 24))
    return n.math("ADD", x[0], 72), n.math("ADD", n.math("DIVIDE", turn, TAU), 0.5)


def dots(n, rows, count, size, shift=0.0):
    """Round marks in rings: 1 inside a mark."""
    x, turn = around(n)
    best = None
    for i, row in enumerate(rows):
        a = n.math("SUBTRACT", x, row)
        t = n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("MULTIPLY", turn, count), shift * i)), 0.5)
        b = n.math("MULTIPLY", t, TAU * 15 / count)
        d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b)))
        k = n.math("SUBTRACT", 1.0, n.ramp(d, size * 0.75, size))
        best = k if best is None else n.math("MAXIMUM", best, k)
    return best


def riveted(n, c, r):
    k = dots(n, (85, 93, 107.5, 115.2, 128), 28, 0.55)
    return n.mix(n.math("MULTIPLY", k, 0.7), c, rgb(0xD4D8DE)), r, (k, 0.3)


def pierced(n, c, r):
    """Two rings of dark holes round the end of the nozzle."""
    k = dots(n, (132.2, 135.6), 20, 1.25, 0.5)
    return n.mix(k, c, rgb(0x0C0D0E)), n.math("ADD", r, n.math("MULTIPLY", k, 0.4)), (n.math("SUBTRACT", 1.0, k), 0.4)


def packed(n, c, r):
    """Machinery: small plates of several metals between dark gaps."""
    x, turn = around(n)
    a, b = n.math("DIVIDE", x, 8.0), n.math("MULTIPLY", turn, 11)
    gap = None
    for v in (a, b):
        e = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
        k = n.ramp(e, 0.40, 0.45)
        gap = k if gap is None else n.math("MAXIMUM", gap, k)
    cell = n.new("CombineXYZ", {0: n.math("FLOOR", a), 1: n.math("FLOOR", b), 2: 0.0}).outputs[0]
    pick = n.new("TexWhiteNoise", {"Vector": cell}).outputs["Value"]
    c = n.mix(n.math("GREATER_THAN", pick, 0.45), c, rgb(0x2E3036))
    c = n.mix(n.math("GREATER_THAN", pick, 0.78), c, rgb(0x46301F))
    c = n.mix(n.math("GREATER_THAN", pick, 0.88), c, rgb(0x737883))
    # Thin pipes run along some of the plates.
    ribs = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", turn, TAU * 55)), 0.5), 0.5)
    ribs = n.math("MULTIPLY", ribs, n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", pick, 0.35)), 0.2))
    c = n.mix(n.math("MULTIPLY", ribs, 0.5), c, rgb(0x8C9099))
    return n.mix(gap, c, rgb(0x121314)), r, (n.math("SUBTRACT", ribs, gap), 0.6)


def engine():
    p = "line-jet-engine"
    m = Plan("engine", (6, 2))
    look = lambda slot, *a, **k: coat(f"{p}.{slot}", *a, axis="x", **k)
    mats = {
        "drum": look("drum.trim", 0xC4C8CC, 0.24, 0.85, edge=0xF4F6F8),
        "frame": look("frame.plate", 0xA6AAA8, 0.35, 0.7, edge=0xDCE0DE),
        "core": look("core.plate", 0x5A5E68, 0.45, 0.6, bevel=0, pattern=packed),
        "black": look("dark", 0x1E2022, 0.5, 0.4, edge=0x4A4E54),
        "casing": look("casing.plate", 0x8B8E90, 0.33, 0.75, tint=0x808488, pattern=riveted),
        "tip": look("tip.trim", 0xD6DAE0, 0.22, 0.85, bevel=0, pattern=pierced),
        "brown": look("brown.paint", 0x6E4426, 0.45, 0.3, edge=0x9A6A40),
        "cut": look("cut.dark", 0x3E4042, 0.65, 0.3, bevel=0),
    }
    rows = [ring(x, r) for x, r, _ in SKIN]
    m.sheet(rows, (10, Y, Z), lambda k: mats[SKIN[k + 1][2]], wrap=True, test=(2, 0))
    # The hollow intake, and the plug inside the nozzle.
    m.sheet([ring(0.2, 17.4), ring(3.4, 16.4)], at(1.8, 40, TAU / SIDES), mats["black"], wrap=True)
    m.face(ring(3.4, 16.5), (9, Y, Z), mats["black"])
    m.face(ring(127, 8.7), (120, Y, Z), mats["black"])
    m.sheet([[at(x, r, i * TAU / 6) for i in range(6)] for x, r in ((127, 5), (132, 3.6), (136, 0.3))], (120, Y, Z), mats["frame"], wrap=True)
    # Bars and covers on the core: (angle, from, to, half width, height, part).
    for deg, x, u, w, h, part in ((38, 28, 45, 1.1, 1.3, "frame"), (60, 30, 46, 1.1, 1.6, "black"), (128, 28, 46, 1.2, 1.4, "frame"), (8, 28, 66, 1.3, 1.2, "brown"),
                                  (-28, 29, 66, 1.2, 1.3, "frame"), (72, 50, 63, 6.2, 1.8, "black"), (34, 50, 68, 1.2, 1.5, "brown"), (142, 50, 67, 3.4, 1.6, "black")):
        a, r = math.radians(deg), 16.9
        c, s = cos(a), sin(a)
        q = lambda x, e, o: (x, Y + (r + o) * c - e * s, Z + ((r + o) * s + e * c) / TALL)
        lid = [q(x, -w, h), q(u, -w, h), q(u, w, h), q(x, w, h)]
        foot = [q(x, -w, 0), q(u, -w, 0), q(u, w, 0), q(x, w, 0)]
        mid = q((x + u) / 2, 0, 0.3)
        m.face(lid, mid, mats[part])
        for i in range(4):
            m.face([lid[i], lid[(i + 1) % 4], foot[(i + 1) % 4], foot[i]], mid, mats[part])
    # A brown band holds the pipes, and a black hose sags along the near side.
    m.sheet([[at(x, 17.4 + o, (i + 0.5) * TAU / SIDES) for i in range(SIDES)] for x, o in ((45.6, 0), (45.6, 1.0), (47.6, 1.0), (47.6, 0))], (46.6, Y, Z), mats["brown"], wrap=True, smooth=False, test=(1, 0))
    hose = [at(30 + 54 * t, 18.4, math.radians(-4 - 34 * sin(pi * t))) for t in (i / 5 for i in range(6))]
    m.pipe(hose, 0.8, mats["black"], sides=4, caps=False)
    # The gearbox slung underneath, with two dials.
    m.slab((28, 21, 2.2), (96, 45.5, 9.4), mats["black"], 0.5)
    for x in (36, 45.4):
        for r, out, part in ((4, 0.1, "frame"), (3.3, 0.2, "black")):
            m.face([(x + r * 0.9 * cos((i + 0.5) * TAU / 10), 45.5 + out, 5.8 + r / TALL * sin((i + 0.5) * TAU / 10)) for i in range(10)], (x, 40, 5.8), mats[part])
    # Closed where the maps cut it.
    for k in range(1, 6):
        for way in (-1, 1):
            x = 24 * k + way * 0.02
            m.face(ring(x, radius(x)), (x + way * 5, Y, Z), mats["cut"])
            if 28 < x < 96:
                m.face([(x, 21, 2.2), (x, 45.5, 2.2), (x, 45.5, 9.4), (x, 21, 9.4)], (x + way * 5, Y, 5), mats["cut"])
    parts = [3.5, 24, 48, 72, 96, 120, 126.9]
    for x, u in zip(parts, parts[1:]):
        x, u = x + 0.05, u - 0.05
        half = lambda x, d: math.sqrt(max(0, radius(x) ** 2 - d * d)) * 0.95
        for way in (-1, 1):
            y, z = 24 + way * 0.02, 20 + way * 0.02
            a, b, c, d = half(x, 4) / TALL, half(u, 4) / TALL, half(x, 3.5 * TALL), half(u, 3.5 * TALL)
            m.face([(x, y, Z - a), (u, y, Z - b), (u, y, Z + b), (x, y, Z + a)], (x, y + way * 5, Z), mats["cut"])
            m.face([(x, Y - c, z), (u, Y - d, z), (u, Y + d, z), (x, Y + c, z)], (x, Y, z + way * 5), mats["cut"])
    bake([m.object()], 1024, occlusion=5, margin=16)


MODELS = {"line-jet-engine": (engine, prop(["26F155-178"], "intake", "cut faces", "far side"))}
