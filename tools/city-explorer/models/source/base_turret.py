"""X-COM's base turret (the unit sprites `gun`).

The Laser and the Disruptor turret share their sprites, portrait and
body in the game and differ only in the built-in weapon, so one model serves
both. Everything above the ring is its own node, "gun", with its origin on the
turning axis. Sizes are read off the eight standing sprites."""

from kit import *

SIDE = 4.0  # from the middle to the axis of the barrels
LEVELS = (9.95, 15.95)  # heights of the lower and the upper barrels
NOSE, TAIL = 6.45, -5.35  # front of the muzzles, back of the frames


def streaks(light, across=0.6):
    """Milled metal, with fine marks along the barrels."""
    def paint(n, c, r):
        s = n.noise(1.0, 4, n.scaled((5, across, 5)), 0.7)
        big = n.noise(0.55, 4)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.35, 0.72), 0.55), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(big, 0.5, 0.72), 0.35), c, rgb(0x141C1C))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.28)), (s, 0.012)
    return paint


def surfaces(p):
    grit = dict(grime=(0x080B0B, 0.8), grime_size=1.4)
    kinds = {
        "steel": ("plate", 0x4A5A5E, 0.44, 0.40, dict(custom=streaks(0x6B7A7E), wear=(0xA9B6BA, 0.65), bevel=0.07, **grit)),
        "body": ("hull.plate", 0x2C3A3A, 0.50, 0.35, dict(custom=streaks(0x3E4C50), wear=(0x8A9AA2, 0.6), bevel=0.08, **grit)),
        "frame": ("trim", 0x8A9AA2, 0.40, 0.40, dict(vary=(0x758ECF, 0.8, 0.35), wear=(0xD6DEE2, 0.6), bevel=0.05, **grit)),
        "black": ("dark", 0x171D1D, 0.55, 0.30, dict(vary=(0x283030, 2.0, 0.7), wear=(0x5E6A6C, 0.5), bevel=0.05)),
        "coil": ("coil.trim", 0x9A9C98, 0.36, 0.50, dict(vary=(0x5C605E, 2.4, 0.6), wear=(0xE2E4E2, 0.6), bevel=0.04, grime=(0x100C0A, 0.8), grime_size=0.7)),
        "red": ("paint", 0xCB1C0C, 0.32, 0.20, dict(vary=(0x8E1208, 1.4, 0.6), wear=(0xE8A090, 0.4), bevel=0.05, grime=(0x1E0402, 0.6), grime_size=0.7)),
        "brick": ("brick.paint", 0x924134, 0.48, 0.25, dict(vary=(0x5E241C, 1.8, 0.6), bevel=0.03, grime=(0x140604, 0.7), grime_size=0.7)),
        "rust": ("rust.paint", 0x4E2A20, 0.55, 0.25, dict(vary=(0x2E1610, 1.8, 0.6), wear=(0x924134, 0.5), bevel=0.04)),
        "stripe": ("stripe.paint", 0x5A0A08, 0.40, 0.20, dict(vary=(0x3A0604, 1.2, 0.6), wear=(0x9A6A60, 0.4), bevel=0.04)),
        "yellow": ("yellow.paint", 0xEBD718, 0.38, 0.10, dict(vary=(0xB8940E, 1.6, 0.5), wear=(0x4A4A40, 0.5), bevel=0.05, grime=(0x3A2C04, 0.6), grime_size=0.7)),
    }
    out = {}
    for k, (slot, color, rough, metal, more) in kinds.items():
        out[k] = f"{p}.{slot}"
        material(out[k], color, rough, metal, **more)
    return out


def ring(m, M, at, f0, f1, r0, r1, mat, sides):
    """Closed band round a barrel from f1 to f0, both measured forward."""
    m.lathe([(-f1, r0), (-f1, r1 - 0.09), (-f1 + 0.09, r1), (-f0 - 0.09, r1), (-f0, r1 - 0.09), (-f0, r0)], M[mat], at=at, sides=sides, caps=False, flow=1)


def barrel(m, M, x, z):
    at = (x, 0, z)
    # Housing, from the breech behind the yellow band to its rounded front.
    m.lathe([(4.55, 1.05), (4.40, 1.20), (3.00, 1.30), (2.95, 1.62), (1.45, 1.72), (1.40, 1.80), (-2.20, 1.80), (-2.50, 1.66), (-2.62, 1.30)], M["steel"], at=at, sides=16, caps=False)
    ring(m, M, at, -2.75, -1.55, 1.70, 1.98, "yellow", 16)
    # The coil: a grey core with ridges between three red hoops.
    core = [(-2.55, 1.16)]
    for i in range(4):
        f = 2.95 + 0.76 * i
        core += [(-f, 1.10), (-f - 0.06, 1.30), (-f - 0.30, 1.30), (-f - 0.36, 1.10)]
    m.lathe([*core, (-6.05, 1.10)], M["coil"], at=at, sides=10, caps=False)
    for f in (3.42, 4.94):
        m.lathe([(-f - 0.28, 1.05), (-f - 0.28, 1.54), (-f, 1.54), (-f, 1.05)], M["red"], at=at, sides=14, caps=False, flow=1)
    ring(m, M, at, 5.90, NOSE, 0.95, 1.60, "red", 16)
    # Muzzle face: a brick red dish, four dark ports round a bore.
    m.lathe([(-6.30, 1.22), (-6.22, 1.10), (-6.02, 0.62), (-6.10, 0.52)], M["brick"], at=at, sides=16, caps=False, flow=-1)
    m.lathe([(-6.10, 0.52), (-6.30, 0.50), (-6.34, 0.42), (-6.30, 0.34), (-5.20, 0.32), (-5.20, 0.0)], M["coil"], at=at, sides=10, caps=False, flow=-1)
    for i in range(4):
        a = (i + 0.5) * TAU / 4
        m.lathe([(-6.20, 0.20), (-6.24, 0.17), (-6.24, 0.0)], M["black"], at=(x + 0.86 * cos(a), 0, z + 0.86 * sin(a)), sides=6, caps=False, flow=-1)


def beam(m, a, b, w, mat):
    """Square bar between two points, thicker across than deep."""
    m.tube([a, b], w * 2**0.5, mat, sides=4)


def housing(m, M, s):
    x = SIDE * s
    lo, hi = LEVELS[0] - 1.95, LEVELS[1] + 1.95
    for z in LEVELS:
        barrel(m, M, x, z)
    # The spine that joins the two barrels, and the cheek towards the middle.
    m.prism([(-1.0, LEVELS[0]), (-1.0, LEVELS[1]), (2.2, LEVELS[1]), (2.2, LEVELS[0])], x - 0.95, x + 0.95, M["black"], bevel=0.12)
    a, b = sorted((s * 2.0, s * 3.4))
    m.prism([(-1.2, 8.6), (-1.6, 9.6), (-1.6, 16.2), (-1.0, 17.0), (2.0, 17.0), (2.4, 16.2), (2.4, 9.6), (2.0, 8.6)], a, b, M["body"], bevel=0.18)
    # Rear frame: four rails to each barrel, a border and a cross behind each.
    back = -TAIL
    for z in LEVELS:
        for q in (-1, 1):
            for h in (-1, 1):
                beam(m, (x + 1.30 * q, 2.3, z + 1.34 * h), (x + 1.62 * q, back - 0.2, z + 1.62 * h), 0.15, M["frame"])
                beam(m, (x, back - 0.22, z), (x + 1.62 * q, back - 0.22, z + 1.62 * h), 0.19, M["steel"])
        m.lathe([(2.4, 0.95), (3.8, 0.95), (3.95, 0.80), (4.5, 0.55), (back - 0.05, 0.50), (back, 0.42), (back, 0.0)], M["black"], at=(x, 0, z), sides=10, caps=False, flow=1)
    d0, d1 = back - 0.42, back
    for q in (-1, 1):
        c = x + 1.78 * q
        m.box((c - 0.19, d0, lo), (c + 0.19, d1, hi), M["frame"], 0.07)
    for z in (lo + 0.19, (LEVELS[0] + LEVELS[1]) / 2, hi - 0.19):
        m.box((x - 1.70, d0 + 0.03, z - 0.19), (x + 1.70, d1 - 0.03, z + 0.19), M["frame"], 0.07)


def build(p):
    def make():
        M = surfaces(p)
        m = Mesh("base")
        # Column, a groove, and the wider drum that carries the turning ring.
        m.lathe([(0.0, 2.28), (0.45, 2.28), (0.55, 2.12), (3.75, 2.12), (3.85, 2.30), (3.98, 2.62), (6.15, 2.62), (6.30, 2.45), (6.30, 0.0)], M["body"], axis="z", sides=22, caps=False)
        for i in range(4):
            # Brown-red conduits up the column.
            a = i * TAU / 4
            at = lambda r, z: (r * cos(a), r * sin(a), z)
            m.tube([at(2.14, 0.10), at(2.14, 3.55), at(2.45, 4.05), at(2.62, 4.35), at(2.62, 5.75)], 0.24, M["rust"], sides=6)
        base = m.object()

        g = Mesh("gun")
        g.lathe([(6.30, 2.30), (6.55, 2.30), (6.62, 2.75), (7.25, 2.75), (7.40, 2.60), (7.40, 0.0)], M["steel"], axis="z", sides=22, caps=False)
        # The body between the housings leans back at the top.
        g.prism([(-2.0, 7.3), (-2.35, 8.3), (-2.35, 13.2), (-1.5, 16.3), (-1.1, 16.6), (1.9, 16.6), (2.6, 15.9), (2.6, 8.3), (2.2, 7.3)], -2.2, 2.2, M["body"], bevel=0.22)
        for s in (-1, 1):
            a, b = sorted((s * 0.60, s * 1.85))
            g.box((a, -2.52, 8.7), (b, -2.28, 13.0), M["steel"], 0.10)
        # Dark red stripe over the top and down the back.
        w = 0.52
        path = [(-2.36, 13.3), (-1.5, 16.32), (-1.1, 16.62), (1.9, 16.62), (2.62, 15.9), (2.62, 8.2)]
        for (y0, z0), (y1, z1) in zip(path, path[1:]):
            d = Vector((0, y1 - y0, z1 - z0)).normalized()
            out = Vector((0, -d.z, d.y))
            a, b = Vector((0, y0, z0)) - d * 0.03, Vector((0, y1, z1)) + d * 0.03
            ids = [[g.v(q + Vector((x, 0, 0)) + out * h) for x, h in ((-w, -0.05), (-w, 0.08), (w, 0.08), (w, -0.05))] for q in (a, b)]
            g.grid(ids, M["stripe"], smooth=False)
        # The bar that ties the two housings together at the back.
        g.tube([(-2.6, 3.3, 14.2), (2.6, 3.3, 14.2)], 0.42, M["steel"], sides=12)
        for s in (-1, 1):
            housing(g, M, s)
        gun = g.object()
        bake([base, gun], 1024, occlusion=2.0)
        socket("muzzle", (0, -NOSE, sum(LEVELS) / 2), gun, aim=(0, -1, 0))
    return make


MODELS = {
    "xcom-base-turret": (build("xcom-base-turret"), {
        "kind": "turret", "space": "ground", "status": "pilot",
        "covers": ["AGENTTYPE_X-COM_BASE_TURRET_LASER", "AGENTTYPE_X-COM_BASE_TURRET_DISRUPTOR"],
        "inferred": ["ports inside the muzzles", "four conduits on the column; the sprites show one, always on the left", "one muzzle point between the four barrels"],
    }),
}
