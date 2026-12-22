"""X-COM's base turret (the unit sprites `gun`).

The Laser and the Disruptor turret share their sprites, portrait and
body in the game and differ only in the built-in weapon, so one model serves
both. Everything above the ring is its own node, "gun", with its origin on the
turning axis. Sizes are read off the eight standing sprites; the riveted
straps, faceted housings, muzzle clamps, plated column and hammered metal
follow the older painted model."""

from kit import *

SIDE = 4.0  # from the middle to the axis of the barrels
LEVELS = (9.95, 15.95)  # heights of the lower and the upper barrels
NOSE, TAIL = 6.45, -5.35  # front of the muzzles, back of the frames


def hammered(light, deep, size=1.0, dent=0.045):
    """Forged plate: broad brush marks, small dents and dark stains."""
    def paint(n, c, r):
        dents = n.noise(2.6 * size, 3, rough=0.55)
        pits = n.cells(3.4 * size)
        # Short, crisp strokes at two sizes, like dry paint over dark metal.
        broad = n.noise(1.0, 5, n.scaled((3.2 * size, 1.1 * size, 1.5 * size)), 0.70, 1.1)
        dry = n.noise(1.0, 5, n.scaled((9.0 * size, 2.6 * size, 3.4 * size)), 0.75, 0.8)
        cuts = n.noise(1.0, 2, n.scaled((1.2 * size, 9.0 * size, 14.0 * size)), 0.5, 0.4)
        c = n.mix(n.math("MULTIPLY", n.ramp(broad, 0.50, 0.58), 0.55), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(dry, 0.55, 0.62), 0.45), c, rgb(light))
        c = n.mix(n.math("MULTIPLY", n.ramp(dents, 0.45, 0.36), 0.70), c, rgb(deep))
        c = n.mix(n.math("MULTIPLY", n.ramp(pits, 0.13, 0.07), 0.85), c, rgb(deep))
        c = n.mix(n.math("MULTIPLY", n.ramp(cuts, 0.68, 0.71), 0.60), c, n.mix(0.35, rgb(light), (1, 1, 1)))
        h = n.math("ADD", n.math("MULTIPLY", dents, 0.7), n.math("MULTIPLY", n.ramp(pits, 0.02, 0.16), 0.3))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 0.5, broad), 0.35)), (h, dent)
    return paint


def chipped(under, amount=0.58):
    """Paint worn through to what lies under it, with runs and scratches."""
    def paint(n, c, r):
        chips = n.noise(1.5, 6, rough=0.72)
        runs = n.noise(1.0, 4, n.scaled((3.0, 1.0, 3.0)), 0.6, 0.6)
        c = n.mix(n.math("MULTIPLY", n.ramp(runs, 0.52, 0.42), 0.50), c, n.mix(0.72, c, (0.02, 0.008, 0.004)))
        k = n.ramp(chips, amount, amount + 0.015)
        return n.mix(k, c, rgb(under)), n.math("ADD", r, n.math("MULTIPLY", k, 0.15)), (n.math("SUBTRACT", runs, k), 0.025)
    return paint


def surfaces(p):
    grit = dict(grime=(0x07090C, 0.9), grime_size=1.1)
    kinds = {
        "steel": ("plate", 0x435055, 0.42, 0.40, dict(custom=hammered(0x687A80, 0x1A2426), wear=(0xB4C0CA, 0.85), bevel=0.09, **grit)),
        "body": ("hull.plate", 0x303E40, 0.46, 0.35, dict(custom=hammered(0x51646A, 0x141A1E), wear=(0x97A6AE, 0.80), bevel=0.10, **grit)),
        "strap": ("strap.plate", 0x566569, 0.40, 0.45, dict(custom=hammered(0x7E9096, 0x243032, 1.5, 0.03), wear=(0xC8D3DB, 0.90), bevel=0.07, **grit)),
        "frame": ("trim", 0x8A9AA2, 0.38, 0.45, dict(custom=hammered(0xB2C0CA, 0x4C5A78, 1.4, 0.02), wear=(0xE2EAEE, 0.7), bevel=0.05, **grit)),
        "black": ("dark", 0x1A2024, 0.55, 0.30, dict(custom=hammered(0x323C42, 0x0A0D0F), wear=(0x66727A, 0.6), bevel=0.06)),
        "coil": ("coil.trim", 0xB9B5AB, 0.42, 0.25, dict(custom=chipped(0x8E1A0E, 0.60), wear=(0xECEAE2, 0.6), bevel=0.05, grime=(0x140A08, 0.9), grime_size=0.7)),
        "red": ("paint", 0xD0240F, 0.32, 0.15, dict(custom=chipped(0x3C1410, 0.63), wear=(0xF08A68, 0.7), bevel=0.08, grime=(0x200503, 0.85), grime_size=0.8)),
        "rust": ("rust.paint", 0x4E2E22, 0.62, 0.20, dict(custom=hammered(0x7A4632, 0x20110C), bevel=0.04)),
        "stripe": ("stripe.paint", 0x6E100C, 0.42, 0.15, dict(custom=chipped(0x2A0806, 0.60), wear=(0xB0564A, 0.5), bevel=0.05, grime=(0x140202, 0.7))),
        "yellow": ("yellow.paint", 0xEFC812, 0.36, 0.10, dict(custom=chipped(0x35301C, 0.62), wear=(0xFFF09A, 0.6), bevel=0.08, grime=(0x3A2404, 0.85), grime_size=0.8)),
    }
    out = {}
    for k, (slot, color, rough, metal, more) in kinds.items():
        out[k] = f"{p}.{slot}"
        material(out[k], color, rough, metal, **more)
    return out


def ring(m, mat, at, f0, f1, r0, r1, sides):
    """Closed band round a barrel from f0 to f1, both measured forward."""
    m.lathe([(-f1, r0), (-f1, r1 - 0.10), (-f1 + 0.10, r1), (-f0, r1), (-f0, r0)], mat, at=at, sides=sides, caps=False, flow=1)


def bar(m, a, b, wide, thick, mat, out=(0, 1, 0)):
    """Flat strap from a to b whose face looks along out."""
    a, b, out = Vector(a), Vector(b), Vector(out).normalized()
    d = (b - a).normalized()
    side = d.cross(out).normalized() * wide / 2
    rows = [[m.v(p + side * q + out * h) for q, h in ((-1, 0), (-0.86, thick), (0.86, thick), (1, 0))] for p in (a, b)]
    m.grid(rows, mat, wrap=True, smooth=False)
    m.cap(rows[0], mat, flip=True)
    m.cap(rows[-1], mat)


def rivet(m, at, out, mat, r=0.15):
    """Domed head."""
    at, out = Vector(at), Vector(out).normalized()
    u = out.cross(Vector((0.31, 0.17, 0.93))).normalized()
    w = out.cross(u)
    rows = [[m.v(at + (u * cos(i * TAU / 5) + w * sin(i * TAU / 5)) * r * k + out * r * h) for i in range(5)] for k, h in ((1, -0.1), (0.72, 0.55))]
    m.grid(rows, mat, wrap=True)
    m.cap(rows[1], mat)


def facets(x, z, r, turn=0.5):
    """Outline of an eight sided housing."""
    return [(x + r * cos((i + turn) * TAU / 8), z + r * sin((i + turn) * TAU / 8)) for i in range(8)]


def barrel(m, M, x, z):
    at, s = (x, 0, z), 1 if x > 0 else -1
    # Faceted housing with a collar at the front, and the block behind it.
    m.prism(facets(x, z, 1.94), -2.35, 1.75, M["steel"], axis="y", bevel=0.13)
    m.prism(facets(x, z, 1.66), -2.75, -2.25, M["black"], axis="y", bevel=0.10)
    m.prism(facets(x, z, 1.84), 2.45, 4.55, M["body"], axis="y", bevel=0.16)
    # Raised spines along the housing.
    for a in (0, 2, 4):
        q = a * TAU / 8 if s > 0 else pi - a * TAU / 8
        d = Vector((cos(q), 0, sin(q)))
        c = Vector(at) + d * 1.76
        bar(m, c + Vector((0, -2.05, 0)), c + Vector((0, 1.4, 0)), 0.62, 0.16, M["strap"], d)
    # Yellow clamp with a pin through its outer lug.
    m.prism(facets(x, z, 2.10), 1.50, 2.72, M["yellow"], axis="y", bevel=0.12)
    m.lathe([(1.25, 0.0), (1.25, 0.24), (1.40, 0.30), (3.95, 0.30), (4.10, 0.22), (4.10, 0.0)], M["frame"], at=(x + s * 1.62, 0, z + 1.12), sides=6, caps=False, flow=1)
    # Pale insulator with ridges between the red hoops.
    core = [(-2.60, 1.20)]
    for i in range(3):
        f = 3.02 + 0.98 * i
        core += [(-f, 1.12), (-f - 0.10, 1.36), (-f - 0.52, 1.36), (-f - 0.62, 1.12)]
    m.lathe([*core, (-6.05, 1.12)], M["coil"], at=at, sides=10, caps=False)
    for f in (2.72, 3.74, 4.72):
        m.lathe([(-f - 0.26, 1.05), (-f - 0.26, 1.56), (-f, 1.56), (-f, 1.05)], M["red"], at=at, sides=10, caps=False, flow=1)
    ring(m, M["red"], at, 5.72, NOSE, 1.0, 1.66, 14)
    # Muzzle: a dark dish round a pale bore.
    m.lathe([(-6.38, 1.12), (-6.05, 0.95), (-5.85, 0.52)], M["black"], at=at, sides=12, caps=False, flow=-1)
    m.lathe([(-5.85, 0.52), (-6.26, 0.50), (-6.26, 0.32), (-5.20, 0.30), (-5.20, 0.0)], M["coil"], at=at, sides=8, caps=False, flow=-1)


def housing(m, M, s):
    x = SIDE * s
    lo, hi = LEVELS[0] - 1.95, LEVELS[1] + 1.95
    mid = sum(LEVELS) / 2
    for z in LEVELS:
        barrel(m, M, x, z)
    # Each pair of muzzles shares one red clamp.
    for q in (-1, 1):
        bar(m, (x + 0.62 * q, -5.78, LEVELS[0] + 1.35), (x + 0.62 * q, -5.78, LEVELS[1] - 1.35), 0.66, 0.52, M["red"], (0, -1, 0))
        for z in (mid - 0.9, mid + 0.9):
            rivet(m, (x + 0.62 * q, -6.30, z), (0, -1, 0), M["strap"], 0.14)
    # The spine that joins the two barrels, and the cheek towards the middle.
    m.prism([(-1.5, LEVELS[0]), (-1.5, LEVELS[1]), (4.3, LEVELS[1]), (4.3, LEVELS[0])], x - 1.15, x + 1.15, M["black"], bevel=0.14)
    m.lathe([(s * 5.10, 0.62), (s * 5.32, 0.58), (s * 5.36, 0.44), (s * 5.24, 0.38), (s * 5.24, 0.0)], M["strap"], axis="x", at=(0, 0.6, mid), sides=12, caps=False, flow=s)
    a, b = sorted((s * 2.0, s * 3.4))
    m.prism([(-1.2, 8.6), (-1.6, 9.6), (-1.6, 16.2), (-1.0, 17.0), (2.0, 17.0), (2.4, 16.2), (2.4, 9.6), (2.0, 8.6)], a, b, M["body"], bevel=0.18)
    # Rear frame: a pale border, held by rails, and riveted straps that cross
    # behind each barrel.
    back = -TAIL
    for z in LEVELS:
        for q in (-1, 1):
            for h in (-1, 1):
                m.tube([(x + 1.52 * q, 2.6, z + 1.40 * h), (x + 1.66 * q, back - 0.2, z + 1.62 * h)], 0.17, M["frame"], sides=4)
            bar(m, (x - 1.62 * q, back - 0.62 + 0.12 * q, z - 1.55), (x + 1.62 * q, back - 0.62 + 0.12 * q, z + 1.55), 0.80, 0.24, M["strap"])
            for h in (-1, 1):
                rivet(m, (x + 1.22 * h * q, back - 0.38 + 0.12 * q, z + 1.17 * h), (0, 1, 0), M["frame"], 0.16)
        m.box((x - 1.5, 4.3, z - 1.5), (x + 1.5, back - 0.55, z + 1.5), M["black"], 0.16)
    d0, d1 = back - 0.42, back
    for q in (-1, 1):
        c = x + 1.78 * q
        m.box((c - 0.21, d0, lo), (c + 0.21, d1, hi), M["frame"], 0.07)
    for z in (lo + 0.19, mid, hi - 0.19):
        m.box((x - 1.70, d0 + 0.03, z - 0.21), (x + 1.70, d1 - 0.03, z + 0.21), M["frame"], 0.07)


def plate(m, a0, a1, z0, z1, r, mat, head, n=5):
    """Curved armour plate on the column, from angle a0 to a1 in degrees."""
    ts = [math.radians(lerp(a0, a1, i / n)) for i in range(n + 1)]
    inset = [math.radians(lerp(a0 + 3, a1 - 3, i / n)) for i in range(n + 1)]
    rim = lambda angles, rad, z: [m.v((rad * cos(a), rad * sin(a), z)) for a in angles]
    m.grid([rim(ts, r - 0.34, z0), rim(ts, r - 0.10, z0), rim(inset, r, z0 + 0.14), rim(inset, r, z1 - 0.14), rim(ts, r - 0.10, z1), rim(ts, r - 0.34, z1)], mat)
    for angles, flip in ((0, True), (-1, False)):
        t, i = ts[angles], inset[angles]
        ids = [m.v((rad * cos(a), rad * sin(a), z)) for a, rad, z in ((t, r - 0.34, z0), (t, r - 0.10, z0), (i, r, z0 + 0.14), (i, r, z1 - 0.14), (t, r - 0.10, z1), (t, r - 0.34, z1))]
        m.f(ids if flip else ids[::-1], mat, False)
    for a in (a0 + 14, a1 - 14):
        for z in (z0 + 0.42, z1 - 0.42):
            a_ = math.radians(a)
            rivet(m, (r * cos(a_), r * sin(a_), z), (cos(a_), sin(a_), 0), head, 0.12)


def build(p):
    def make():
        M = surfaces(p)
        m = Mesh("base")
        # Column: armour plates over a brown core that shows in the gaps.
        m.lathe([(0.0, 0.0), (0.0, 2.05), (3.85, 2.05), (3.95, 2.30), (6.05, 2.30), (6.30, 2.10), (6.30, 0.0)], M["rust"], axis="z", sides=20, caps=False, flow=1)
        for i in range(4):
            plate(m, 90 * i + 8, 90 * i + 82, 0.0, 3.72, 2.32, M["steel"], M["strap"])
            plate(m, 90 * i + 6, 90 * i + 84, 3.95, 6.15, 2.66, M["body"], M["strap"])
        base = m.object()

        g = Mesh("gun")
        g.lathe([(6.30, 2.30), (6.55, 2.30), (6.62, 2.75), (7.25, 2.75), (7.40, 2.60), (7.40, 0.0)], M["steel"], axis="z", sides=20, caps=False)
        # The body between the housings leans back at the top.
        g.prism([(-2.0, 7.3), (-2.35, 8.3), (-2.35, 13.2), (-1.5, 16.3), (-1.1, 16.6), (1.9, 16.6), (2.6, 15.9), (2.6, 8.3), (2.2, 7.3)], -2.2, 2.2, M["body"], bevel=0.22)
        lean = Vector((0, -3.1, 0.85))
        for s in (-1, 1):
            # Two riveted jaws on the front with a channel between them.
            bar(g, (s * 1.18, -2.33, 7.9), (s * 1.18, -2.33, 13.25), 1.35, 0.34, M["steel"], (0, -1, 0))
            bar(g, (s * 1.18, -2.36, 13.1), (s * 1.18, -1.52, 16.2), 1.35, 0.34, M["steel"], lean)
            for z in (8.5, 10.6, 12.7):
                rivet(g, (s * 1.55, -2.67, z), (0, -1, 0), M["strap"], 0.17)
            rivet(g, (s * 1.55, -1.95, 15.5), lean, M["strap"], 0.17)
            # Side rails of the red stripe on the back.
            bar(g, (s * 0.95, 2.58, 8.6), (s * 0.95, 2.58, 15.8), 0.62, 0.24, M["strap"])
            for z in (9.2, 11.4, 15.3):
                rivet(g, (s * 0.95, 2.82, z), (0, 1, 0), M["frame"], 0.13)
        bar(g, (0, -2.36, 7.9), (0, -2.36, 13.2), 0.62, 0.14, M["black"], (0, -1, 0))
        # Dark red stripe over the top and down the back, then a grey plate.
        path = [(-2.36, 13.3), (-1.5, 16.32), (-1.1, 16.62), (1.9, 16.62), (2.62, 15.9), (2.62, 11.0)]
        for (y0, z0), (y1, z1) in zip(path, path[1:]):
            d = Vector((0, y1 - y0, z1 - z0)).normalized()
            bar(g, Vector((0, y0, z0)) - d * 0.03, Vector((0, y1, z1)) + d * 0.03, 1.10, 0.10, M["stripe"], (0, -d.z, d.y))
        bar(g, (0, 2.60, 7.6), (0, 2.60, 11.0), 1.24, 0.30, M["steel"])
        # The strap that ties the two housings together at the back.
        bar(g, (-2.75, 4.35, 14.2), (2.75, 4.35, 14.2), 1.05, 0.34, M["strap"])
        for s in (-1, 1):
            rivet(g, (s * 1.7, 4.69, 14.2), (0, 1, 0), M["frame"], 0.18)
            housing(g, M, s)
        gun = g.object()
        bake([base, gun], 1024, occlusion=2.0)
        socket("muzzle", (0, -NOSE, sum(LEVELS) / 2), gun, aim=(0, -1, 0))
    return make


MODELS = {
    "xcom-base-turret": (build("xcom-base-turret"), {
        "kind": "turret", "space": "ground", "status": "pilot",
        "covers": ["AGENTTYPE_X-COM_BASE_TURRET_LASER", "AGENTTYPE_X-COM_BASE_TURRET_DISRUPTOR"],
        "inferred": ["bores inside the muzzles", "four gaps between the column's plates; the sprites show one brown strip, always on the left", "rivets, straps and panel lines, from the older painted model", "one muzzle point between the four barrels"],
    }),
}
