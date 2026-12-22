"""Engines: a turbine and a slim booster in different numbers, with drives and
hover pads bolted on (plates V09 to V25; VEHEQUIP icons 18 to 23 and 30 to 34).
The origin is the mount, on the engine's axis; the nozzle points aft.

`fan` nodes turn about their own Z axis in the exported file and `flame` nodes
follow the throttle. `effects.js` finds both by name; an engine with several
numbers them alike.

The icons decide what sits where. They are drawn at 16 pixels per cell, and all
widths, lengths and distances here are read off them. The plates add the open
fan, the ribs and the colours: SD engines are silver, Metro engines are brass."""

from equipment_parts import *

USES = ["equipment_parts.py"]


def fan(m, M, q, k, y, hub, tip, blades):
    """Swept blades in front of the station y, from the hub to the cowl. Three
    are polished, so that the eye can follow the turning."""
    for i in range(blades):
        a, b = i * TAU / blades, (i + 0.75) * TAU / blades
        ids = [m.v((f * q * cos(t), (y + d) * k, f * q * sin(t))) for t, f, d in ((a, hub, 0), (a, tip, 0), (b, tip, -0.18 * tip / 0.7), (b, hub, -0.10 * tip / 0.7))]
        m.f(ids, M.chrome if i % (blades // 3) == 0 else M.graphite, smooth=False)


def wheel(m, M, q, k, y, tip, blades=8):
    """Turbine wheel at the other end of the fan's shaft, dark against the
    fire. The blades are single triangles: one budget holds four engines."""
    for i in range(blades):
        a, b, c = (t * TAU / blades for t in (i + 0.3, i, i + 0.6))
        ids = [m.v((f * q * cos(t), (y + d) * k, f * q * sin(t))) for t, f, d in ((a, 0.04, 0), (b, tip, 0.06), (c, tip, -0.02))]
        m.f(ids[::-1], M.graphite, smooth=False)


def turbine(M, r, k, cowl="steel", rib="copper", tail="steel", n=24):
    """The casing and, as its own node, the fan on the shaft that turns in it.
    r is the radius of the cowl and k stretches the length. n is the number of
    sides: engines that carry several turbines use fewer."""
    q = r / 0.90
    m = Mesh("turbine")
    cowl, rib, tail = (getattr(M, x) for x in (cowl, rib, tail))
    s = lambda pts: [(a * k, b * q, *c) for a, b, *c in pts]
    # Fan cowl with a polished lip, open to the blades.
    m.lathe(s([(-1.75, 0.70), (-2.2, 0.71), (-2.36, 0.78, M.chrome), (-2.42, 0.83, M.chrome), (-2.36, 0.88), (-1.52, 0.90), (-1.48, 0.83), (-1.38, 0.83), (-1.34, 0.90), (-1.20, 0.89), (-1.18, 0.95, M.copper), (-0.99, 0.95), (-0.96, 0.86), (-0.7, 0.85), (-0.68, 0.60)]), cowl, sides=n, caps=False, flow=1)
    m.lathe(s([(-1.74, 0.0), (-1.75, 0.71)]), M.black, sides=n, caps=False, flow=-1)
    f = Mesh("fan")
    f.lathe(s([(-1.72, 0.17), (-1.9, 0.16), (-2.54, 0.0)]), M.graphite, sides=n // 2, caps=False, flow=-1)
    fan(f, M, q, k, -1.80, 0.13, 0.69, n * 3 // 4)
    wheel(f, M, q, k, 1.86, 0.41)
    # Core: ribs over black machinery, then a clamp ring.
    m.lathe(s([(-0.75, 0.62), (0.5, 0.62)]), M.black, sides=n // 2, caps=False)
    ribs = 8 if n > 13 else 6
    for i in range(ribs):
        a = (i + 0.5) * TAU / ribs
        m.tube([(0.71 * q * cos(a), f * k, 0.71 * q * sin(a)) for f in (-0.8, -0.2, 0.55)], 0.055 * q, rib, sides=5 if n > 17 else 4, caps=False)
    m.lathe(s([(-0.22, 0.60), (-0.20, 0.79), (-0.10, 0.79), (-0.08, 0.60)]), rib, sides=n, caps=False)
    for i in range(4):
        # Accessory boxes between the ribs, and a hose over each.
        keep = m.xf.copy()
        m.xf = Matrix.Rotation(i * TAU / 4, 4, "Y")
        m.box((-0.17 * q, 0.02 * k, 0.58 * q), (0.17 * q, 0.40 * k, 0.76 * q), M.graphite, 0.03 if n > 20 else 0)
        m.xf = keep
        if n > 20:
            # Bright pipes looped over the ribs, and a ribbed hose.
            t = (i + 0.72) * TAU / 4
            m.tube([(0.80 * q * cos(t + u), f * k, 0.80 * q * sin(t + u)) for u, f in ((0, -0.72), (0.05, 0.16), (0.30, 0.30), (0.62, 0.30), (0.72, 0.52))], 0.035 * q, M.chrome, sides=5, caps=False)
            m.tube([(w * q * cos(t - 0.35), f * k, w * q * sin(t - 0.35)) for w, f in ((0.80, -0.80), (0.86, -0.55), (0.84, -0.30), (0.70, -0.22))], 0.065 * q, M.rubber, sides=6, caps=False)
    # Nozzle.
    m.lathe(s([(0.45, 0.60), (0.45, 0.80), (0.55, 0.84), (0.72, 0.84), (0.74, 0.79), (1.3, 0.78), (2.1, 0.69), (2.75, 0.57), (2.78, 0.51), (2.5, 0.49), (1.7, 0.42), (1.7, 0.0)]), tail, sides=n, caps=False)
    m.lathe(s([(1.75, 0.43), (1.72, 0.0)]), M.jet, sides=n * 2 // 3, caps=False, flow=1)
    for i in range(n // 2):
        m.xf = Matrix.Rotation((i + 0.5) * TAU / (n // 2), 4, "Y")
        m.prism(s([(1.95, 0.66), (1.95, 0.745), (2.74, 0.615), (2.74, 0.54)]), -0.03 * q, 0.03 * q, M.black, bevel=0)
        m.xf = Matrix()
    return m.object(), f.object()


def booster(M, q, k, cowl="steel", rib="copper", n=16):
    m = Mesh("booster")
    cowl, rib = getattr(M, cowl), getattr(M, rib)
    s = lambda pts: [(a * k, b * q) for a, b in pts]
    m.lathe(s([(-0.72, 0.21), (-0.90, 0.215), (-0.95, 0.25), (-0.90, 0.28), (-0.50, 0.28), (-0.48, 0.22), (-0.38, 0.22), (-0.36, 0.28), (-0.10, 0.28), (-0.10, 0.20)]), cowl, sides=n, caps=False, flow=1)
    m.lathe(s([(-0.72, 0.0), (-0.72, 0.215)]), M.black, sides=n, caps=False, flow=-1)
    f = Mesh("fan")
    f.lathe(s([(-0.71, 0.06), (-1.03, 0.0)]), M.graphite, sides=6, caps=False, flow=-1)
    fan(f, M, q, k, -0.74, 0.05, 0.205, n * 3 // 4)
    wheel(f, M, q, k, 1.70, 0.125)
    m.lathe(s([(-0.12, 0.21), (0.75, 0.21)]), M.black, sides=n * 3 // 4, caps=False)
    for i in range(6):
        a = i * TAU / 6
        m.tube([(0.235 * q * cos(a), f * k, 0.235 * q * sin(a)) for f in (-0.14, 0.3, 0.8)], 0.036 * q, rib, sides=5, caps=False)
    m.lathe(s([(0.27, 0.20), (0.28, 0.33), (0.38, 0.33), (0.39, 0.20)]), M.graphite, sides=n, caps=False)
    m.lathe(s([(0.70, 0.22), (0.72, 0.28), (1.35, 0.27), (2.1, 0.21), (2.12, 0.17), (1.6, 0.13), (1.6, 0.0)]), M.steel, sides=n, caps=False)
    m.lathe(s([(1.64, 0.13), (1.62, 0.0)]), M.jet, sides=12, caps=False, flow=1)
    return m.object(), f.object()


def flame(M, q, k):
    """The short blue-white flame of the city sprites; its own node, so a
    viewer can hide or animate it."""
    m = Mesh("flame")
    m.lathe([(1.75 * k, 0.34 * q), (2.5 * k, 0.38 * q), (3.1 * k, 0.24 * q), (3.6 * k, 0.0)], M.jet, sides=14, caps=False)
    return m.object()


def drive(m, M, at, w, l, h, casing="black"):
    """Gravity drive: a box with a silver disc in a tray, a hose and two caps."""
    x, y, z = at
    m.box((x - w / 2, y - l / 2, z - h / 2), (x + w / 2, y + l / 2, z + h / 2), getattr(M, casing), 0.04)
    top = z + h / 2
    d = min(w * 0.42, l * 0.26)
    m.lathe([(top - 0.01, d * 1.08), (top + 0.05, d * 1.08), (top + 0.05, d * 0.95), (top + 0.03, d * 0.93), (top + 0.03, d * 0.28)], M.chrome, axis="z", at=(x, y - l * 0.20, 0), sides=18, caps=False)
    m.lathe([(top, d * 0.30), (top + 0.10, d * 0.26)], M.black, axis="z", at=(x, y - l * 0.20, 0), sides=10)
    # Control panel with caps, and the hose that joins it to the disc.
    m.box((x - w * 0.42, y + l * 0.10, top - 0.03), (x + w * 0.42, y + l * 0.44, top + 0.05), M.steel, 0.02)
    for s in (-1, 1):
        m.lathe([(top + 0.03, w * 0.10), (top + 0.13, w * 0.10)], M.black, axis="z", at=(x + s * w * 0.20, y + l * 0.35, 0), sides=8)
    m.tube([(x, y - l * 0.20, top + 0.06), (x, y - l * 0.10, top + 0.18), (x + w * 0.10, y + l * 0.04, top + 0.19), (x + w * 0.16, y + l * 0.16, top + 0.04)], 0.055, M.rubber, sides=7, caps=False)


def pad(m, M, at, r, skin="steel"):
    """Hover pad: a flared disc with two silver balls, seen edge-on in a car."""
    x, y, z = at
    skin = getattr(M, skin)
    m.lathe([(z - 0.10, r * 0.80), (z - 0.10, r), (z + 0.02, r), (z + 0.05, r * 0.93), (z + 0.05, r * 0.80, M.black), (z + 0.06, r * 0.74), (z + 0.17, r * 0.42), (z + 0.17, r * 0.24)], skin, axis="z", at=(x, y, 0), sides=16)
    for a in (-0.45, 0.45):
        m.ball((x + r * 0.84 * sin(a), y - r * 0.84 * cos(a), z + 0.06), r * 0.15, M.chrome, sides=6, rings=4)
    m.ball((x, y, z + 0.20), r * 0.42, M.steel, sides=10, rings=5)


def pipe(m, mat, path, r=0.09):
    m.tube(path, r, mat, sides=8)


SIDES = "l", "r", "top"  # the order of a row


def engine(p, cores, extra=None, small=(), metro=False, cowl=None, tail="steel", sides=24, slim=16):
    """cores: [(x, y, z, radius, stretch)]; small: the same for boosters, with
    a scale instead of a radius. Rows of one size share one mesh. slim is the
    number of sides of a booster, and of a turbine beside a larger one."""
    def make():
        M = coat(p, "steel", "black", "copper", "jet", "chrome", "graphite", "rubber", *(["brass"] if metro else []))
        ribs = "brass" if metro else "copper"
        big = max((row[3] for row in cores), default=0)
        built, parts, copies, aft = {}, [], [], []
        for kind, rows in (("turbine", cores), ("booster", small)):
            for n, (x, y, z, r, k) in enumerate(rows):
                at, name = (x, y, z), kind if len(rows) == 1 else f"{kind}_{SIDES[n]}"
                jet, blades = (f if len(cores) + len(small) == 1 else f"{f}_{len(aft) + 1}" for f in ("flame", "fan"))
                aft.append((x, y + k * (2.78 if kind == "turbine" else 2.12), z))
                if (kind, r, k) in built:
                    copies += zip(built[kind, r, k], (name, jet, blades), (at, at, at))
                    continue
                if kind == "turbine":
                    ob, spin = turbine(M, r, k, cowl or ("brass" if metro else "steel"), ribs, tail if r < big else "steel", sides if r == big else slim)
                    fire = flame(M, r / 0.90, k)
                else:
                    (ob, spin), fire = booster(M, r, k, "brass" if metro else "steel", ribs, slim), flame(M, r * 0.36, k * 0.72)
                built[kind, r, k] = ob, fire, spin
                for part, called in zip(built[kind, r, k], (name, jet, blades)):
                    part.name, part.matrix_world = called, Matrix.Translation(at)
                    parts.append(part)
        if extra:
            m = Mesh("fittings")
            extra(m, M)
            parts.append(m.object())
        # Copies share one map, so nothing may cast a shadow on the first.
        home = [ob.matrix_world.copy() for ob in parts]
        for n, ob in enumerate(parts if copies else []):
            ob.location.z += 50 * n
        main = aft[:len(cores)] or aft
        finish(parts, exhaust=[sum(v) / len(main) for v in zip(*main)])
        for ob, at in zip(parts, home):
            ob.matrix_world = at
        for ob, name, at in copies:
            place(ob, name, at)
    return make


def rail(m, M, x, s):
    """The thin rail that runs along a large turbine; x is the turbine's axis."""
    m.tube([(x + s * a, f, 0.04) for a, f in ((1.18, 1.05), (1.32, 0.40), (1.41, 0.30), (1.41, -1.15), (1.22, -1.32))], 0.05, M.black, sides=5)


def standard(m, M):
    for s in (-1, 1):
        pad(m, M, (s * 1.10, 0.12, -0.10), 0.36)
        pipe(m, M.steel, [(s * 0.50, 0.12, 0.10), (s * 0.78, 0.12, 0.16), (s * 1.08, 0.12, 0.10)])


def deluxe(m, M):
    for s in (-1, 1):
        pad(m, M, (s * 1.08, 0.06, 0.02), 0.36)
        drive(m, M, (s * 1.13, 1.05, -0.06), 0.58, 0.84, 0.46)
        pipe(m, M.steel, [(s * 0.60, 0.06, 0.20), (s * 0.85, 0.06, 0.27), (s * 1.06, 0.06, 0.20)])
        pipe(m, M.steel, [(s * 1.08, 0.20, 0.05), (s * 1.10, 0.45, 0.08), (s * 1.08, 0.68, 0.02)], 0.10)


def turbo(m, M):
    # Side boxes with their silver balls beside the nozzle.
    for s in (-1, 1):
        drive(m, M, (s * 1.20, 1.78, -0.12), 0.50, 1.66, 0.44)
        m.ball((s * 1.22, 1.12, 0.06), 0.24, M.steel, sides=12, rings=7)
        rail(m, M, 0, s)


def sports(m, M):
    drive(m, M, (0, 0.05, 0.44), 0.50, 1.15, 0.40)
    m.box((-0.45, 0.62, -0.10), (0.45, 0.80, 0.08), M.graphite, 0.03)
    for s in (-1, 1):
        m.box((s * 1.30 - 0.14, 0.55, -0.26), (s * 1.30 + 0.14, 1.42, 0.14), M.black, 0.03)
        m.ball((s * 1.30, 0.78, 0.12), 0.16, M.steel, sides=10, rings=6)
        pipe(m, M.steel, [(s * 1.32, 0.78, 0.08), (s * 1.37, 0.40, 0.10), (s * 1.32, -0.02, 0.05)], 0.06)
    pipe(m, M.steel, [(-0.50, 0.95, 0.02), (0.0, 1.02, 0.12), (0.50, 0.95, 0.02)], 0.10)


def elite(m, M):
    for s in (-1, 1):
        rail(m, M, 0, s)
        for y in (0.10, 1.35):
            lo, hi = sorted((s * 0.80, s * 1.60))
            m.box((lo, y - 0.07, -0.06), (hi, y + 0.07, 0.06), M.black, 0)


def special(m, M):
    for y in (-0.4, 0.95):
        m.box((-0.95, y, -0.12), (0.95, y + 0.22, 0.10), M.black, 0)
        for s in (-1, 1):
            m.box((s * 0.70 - 0.07, y, 0.05), (s * 0.70 + 0.07, y + 0.20, 1.40), M.graphite, 0)
    for s in (-1, 1):
        rail(m, M, s * 1.46, s)
    drive(m, M, (0, 0.40, -0.95), 0.80, 1.5, 0.36)


def roadhog(m, M):
    for y, mat, h in ((-0.10, M.graphite, 0.07), (0.33, M.black, 0.12), (0.80, M.graphite, 0.07)):
        m.box((-0.50, y - h, -h), (0.50, y + h, h), mat, 0.02)


def roadgrav(m, M):
    drive(m, M, (-0.98, 0.38, 0.02), 0.76, 1.6, 0.55, "copper")
    m.ball((-1.08, 1.24, 0.06), 0.24, M.steel, sides=12, rings=7)
    m.box((-1.36, 1.12, -0.24), (-0.60, 1.46, 0.02), M.black, 0.03)
    pipe(m, M.brass, [(-1.10, 1.22, 0.12), (-1.33, 0.95, 0.18), (-1.35, 0.15, 0.16), (-1.28, -0.62, 0.06), (-0.60, -0.90, 0.0)], 0.07)
    pipe(m, M.steel, [(-0.70, 1.05, 0.0), (-0.45, 1.10, -0.02), (-0.20, 0.92, 0.0)], 0.13)


def turbograv(m, M):
    drive(m, M, (0, -0.15, 0.06), 0.66, 2.1, 0.50)
    m.ball((0, 1.25, 0.10), 0.25, M.steel, sides=12, rings=7)
    m.box((-0.42, 1.0, -0.22), (0.42, 1.62, 0.04), M.graphite, 0.03)
    for s in (-1, 1):
        pipe(m, M.brass, [(s * 0.14, 1.22, 0.10), (s * 0.30, 1.02, 0.20), (s * 0.30, -1.0, 0.24), (s * 0.48, -1.22, 0.10)], 0.07)


def powergrav(m, M):
    for s in (-1, 1):
        drive(m, M, (s * 1.12, 0.25, -0.05), 0.58, 1.9, 0.50)
        pipe(m, M.brass, [(s * 1.14, -0.62, 0.05), (s * 1.24, -0.98, 0.12), (s * 1.10, -1.28, 0.05), (s * 0.72, -1.38, 0.0)], 0.10)
        pipe(m, M.brass, [(s * 1.14, 1.12, 0.0), (s * 1.10, 1.42, 0.05), (s * 0.55, 1.54, 0.0)], 0.10)


def multipower(m, M):
    # The brass gearbox slung under the nozzles, and the cradle for the third turbine.
    m.lathe([(-1.42, 0.0), (-1.42, 0.24), (-1.22, 0.26), (-0.85, 0.15), (-0.45, 0.34), (-0.30, 0.40), (0.30, 0.40), (0.45, 0.34), (0.85, 0.15), (1.22, 0.26), (1.42, 0.24), (1.42, 0.0)], M.brass, axis="x", at=(0, 2.45, -0.98), sides=10, caps=False, flow=1)
    for x in (-0.33, 0.33):
        m.lathe([(x - 0.03, 0.42), (x + 0.03, 0.42)], M.black, axis="x", at=(0, 2.45, -0.98), sides=10)
    m.ball((0, 2.80, -0.96), 0.20, M.steel, sides=8, rings=5)
    pipe(m, M.black, [(0, 1.00, 0.0), (0, 2.40, -0.90)], 0.10)
    drive(m, M, (0, 0.40, 0.0), 0.72, 1.6, 0.40)
    for y in (-0.15, 0.95):
        m.box((-1.0, y, 0.40), (1.0, y + 0.18, 0.62), M.black, 0)


K, L = 0.55, 1.06  # stretch for engines of two and of four cells
SPEC = {
    "sd-standard": ("SD_STANDARD", [2, 2], dict(cores=[(0, 0, 0, 0.73, K)], extra=standard)),
    "sd-deluxe": ("SD_DELUXE", [2, 2], dict(cores=[(0, 0, 0, 0.865, K)], extra=deluxe, sides=22)),
    "sd-sports": ("SD_SPORTS", [2, 2], dict(cores=[(0.73, 0, 0, 0.69, K), (-0.73, 0, 0, 0.69, K)], extra=sports, sides=18)),
    "sd-turbo": ("SD_TURBO", [2, 4], dict(cores=[(0, 0, 0, 1.28, L)], extra=turbo)),
    "sd-elite": ("SD_ELITE", [4, 4], dict(cores=[(0, 0, 0, 1.28, L)], small=[(1.73, 0.38, 0, 1.5, 1.04), (-1.73, 0.38, 0, 1.5, 1.04)], extra=elite, slim=12)),
    "sd-special": ("SD_SPECIAL", [4, 4], dict(cores=[(1.46, 0, 0, 1.28, L), (-1.46, 0, 0, 1.28, L)], small=[(0.84, -0.41, 1.55, 1.55, 1.29), (-0.84, -0.41, 1.55, 1.55, 1.29)], extra=special, sides=14, slim=8)),
    "metro-roadhog": ("METRO_ROADHOG", [2, 2], dict(cores=[], small=[(0.73, -0.35, 0, 1.46, 0.92), (-0.73, -0.35, 0, 1.46, 0.92)], extra=roadhog, metro=True)),
    "metro-roadgrav": ("METRO_ROADGRAV", [2, 2], dict(cores=[(0.36, 0, 0, 1.05, K)], extra=roadgrav, metro=True)),
    "metro-turbograv": ("METRO_TURBOGRAV", [2, 3], dict(cores=[], small=[(0.87, -0.55, 0, 1.92, 1.32), (-0.87, -0.55, 0, 1.92, 1.32)], extra=turbograv, metro=True)),
    "metro-powergrav": ("METRO_POWERGRAV", [2, 4], dict(cores=[(0, 0, 0, 0.82, 1.08)], extra=powergrav, metro=True, cowl="steel")),
    "metro-multipower-plus": ("METRO_MULTIPOWER_PLUS", [4, 4], dict(cores=[(1.28, 0, 0, 0.82, L), (-1.28, 0, 0, 0.82, L), (0, 0.42, 1.60, 1.23, 0.91)], extra=multipower, metro=True, cowl="steel", tail="brass", sides=14, slim=12)),
}
MODELS = {p: (engine(p, **how), pod(size, "engine", item, inferred=["underside"])) for p, (item, size, how) in SPEC.items()}
