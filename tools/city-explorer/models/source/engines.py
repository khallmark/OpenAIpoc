"""Engines: a turbine and a slim booster in different numbers, with drives and
hover pads bolted on (plates V09 to V25; VEHEQUIP icons 18 to 23 and 30 to 34).
The origin is the mount, on the engine's axis; the nozzle points aft.

`fan` nodes turn about their own Z axis in the exported file and `flame` nodes
follow the throttle. `effects.js` finds both by name; an engine with several
numbers them alike.

The icons decide what sits where. They are drawn at 16 pixels per cell, and all
widths, lengths and distances here are read off them. The plates add the open
fan, the ribs and the brass of the Metro engines. The icons decide the wear: dark,
sooty metal on every engine, iron or brass. The shapes of blades, spinner and lip follow photographs of real turbofans."""

from equipment_parts import *

USES = ["equipment_parts.py"]


def sooty(light, soot, heavy=0.62):
    """Used metal: a cast grain, thin scratches along the engine and a film of
    soot that is thickest in the scratches."""
    def paint(n, c, r):
        film = n.ramp(n.noise(3.2, 6, rough=0.75), 0.42, 0.72)
        scratch = n.ramp(n.noise(1.0, 5, n.scaled((30, 2.2, 30)), 0.75), 0.50, 0.66)
        grain = n.noise(48, 2, rough=0.6)
        k = n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", film, 0.45), n.math("MULTIPLY", scratch, 0.55)), heavy)
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.40, 0.65), 0.5), c, rgb(light))
        return n.mix(k, c, rgb(soot)), n.math("ADD", r, n.math("MULTIPLY", k, 0.3)), (grain, 0.004)
    return paint


def machinery(bright):
    """The crowded core of the plates in relief: pipes along the engine,
    crossed by clamps, with dark gaps."""
    def paint(n, c, r):
        x = axes(n)
        turn = n.math("MULTIPLY", n.math("ARCTAN2", x[2], x[0]), 1 / TAU)
        row = n.math("FRACT", n.math("MULTIPLY", turn, 40.0))
        pipe_ = n.math("SINE", n.math("MULTIPLY", row, pi))
        clamp = n.math("GREATER_THAN", n.math("FRACT", n.math("MULTIPLY", x[1], 4.5)), 0.80)
        some = n.math("GREATER_THAN", n.noise(1.0, 0, n.new("CombineXYZ", {0: n.math("FLOOR", n.math("MULTIPLY", turn, 40.0)), 1: n.math("FLOOR", n.math("MULTIPLY", x[1], 4.5))}).outputs[0]), 0.36)
        k = n.math("MULTIPLY", n.ramp(pipe_, 0.35, 0.8), n.math("MAXIMUM", some, clamp))
        return n.mix(n.math("MULTIPLY", k, 0.8), c, rgb(bright)), r, (n.math("ADD", pipe_, clamp), 0.03)
    return paint


def crisp(profile, angle=0.5):
    """Repeat the stations where a turned profile has a corner, so that smooth
    curves stay smooth and real edges stay sharp."""
    out = []
    for k, at in enumerate(profile):
        out.append(at)
        if 0 < k < len(profile) - 1:
            a, b = (Vector((y[0] - x[0], y[1] - x[1])) for x, y in ((profile[k - 1], at), (at, profile[k + 1])))
            if a.length > 1e-6 and b.length > 1e-6 and a.angle(b) > angle:
                out.append(at)
    return out


def arc(a, b, bulge, n=8):
    """Stations of a half ellipse from a to b that swells forwards by bulge."""
    (y0, r0), (y1, r1) = a, b
    return [((y0 + y1) / 2 + (y0 - y1) / 2 * cos(t) - bulge * sin(t), (r0 + r1) / 2 + (r0 - r1) / 2 * cos(t)) for t in (pi * i / n for i in range(n + 1))]


def rotor(M, q, k, y, hub, tip, deep, blades, sides, wheel, fine=True):
    """Everything that turns, on one shaft: spinner, fan and turbine wheel.
    After real turbofans: wide titanium blades that overlap, set along the
    engine at the root and almost across it at the tip, round a smooth spinner
    with a white swirl. y is the front of the blades and deep their depth."""
    m = Mesh("fan")
    at = lambda f, d, t: m.v((f * q * cos(t), (y + d) * k, f * q * sin(t)))
    # The plates give it a pointed cone; only the tip is rounded.
    nose, cone = 1.9 * hub, ((0.0, 1.0), (0.12, 0.96), (0.45, 0.66), (0.80, 0.27), (0.95, 0.09), (1.0, 0.0))[0 if fine else 1:]
    m.lathe([((y + deep * 0.55) * k, hub * q)] + [((y - nose * a) * k, hub * q * b) for a, b in cone], M.spinner, sides=sides, caps=False, flow=-1)
    # The swirl lies just above the spinner and winds once towards its tip.
    paint, turns = [], 8 if fine else 5
    for i in range(turns + 1):
        f = i / turns
        t, u, wide = 0.35 + 0.95 * f, 2.8 * f, 0.30 * sin(pi * (f * 0.87 + 0.065))
        a = sin(t)
        radius = next(lerp(r0, r1, (a - a0) / (a1 - a0)) for (a0, r0), (a1, r1) in zip(cone, cone[1:]) if a <= a1)
        paint.append([at(1.03 * hub * radius + 0.002, -1.02 * nose * a, u + w * wide) for w in (-1, 1)])
    m.grid(paint, M.white)
    step = TAU / blades
    for i in range(blades):
        rows = []
        for f in (0.0, 0.3, 0.65, 1.0) if fine else (0.0, 0.45, 1.0):
            r = lerp(hub * 0.97, tip, f)
            turn = lerp(0.75, 1.5, f) * step  # how far round one blade reaches
            back = deep * lerp(1.0, 0.42, f)  # and how far along the engine
            lead = i * step - 0.35 * step * sin(pi * f) + 0.25 * step * f
            rows.append([at(r, back * (c + 0.35 * c * (1 - c)) + 0.10 * deep * (1 - f), lead + turn * c) for c in ((0.0, 0.33, 0.66, 1.0) if fine else (0.0, 0.5, 1.0))])
        m.grid(rows, M.blade, flip=True)
    # The wheel that the hot gas turns, with its round tail cone.
    y1, r1, n1 = wheel
    m.lathe([((y1 + r1 * 1.5 * sin(t)) * k, r1 * 0.45 * q * cos(t)) for t in (pi / 2 * i / 4 for i in range(5))], M.spinner, sides=12, caps=False, flow=1)
    for i in range(n1):
        a, b = i * TAU / n1, (i + 1.25) * TAU / n1
        ids = [m.v((f * q * cos(t), (y1 + d) * k, f * q * sin(t))) for t, f, d in ((b, r1 * 0.40, -0.08), (b, r1, -0.05), (a, r1, 0.05), (a, r1 * 0.40, 0.02))]
        m.f(ids, M.blade)
    return m.object()


def cans(m, M, q, k, skin):
    """Bright burner cans between the ribs, a toothed ring in front of them
    and rivets round both joints of the casing."""
    for i in range(8):
        a = i * TAU / 8
        at = (0.665 * q * cos(a), 0, 0.665 * q * sin(a))
        m.lathe([(f * k, w * q) for f, w in ((-0.74, 0.06), (-0.66, 0.105), (-0.36, 0.105), (-0.28, 0.05))], skin, at=at, sides=7, caps=False)
        if i % 2:
            m.lathe([(f * k, w * q) for f, w in ((-0.02, 0.05), (0.06, 0.10), (0.36, 0.10), (0.46, 0.05))], skin, at=at, sides=7, caps=False)
    for y, r, count in ((-1.24, 0.898, 30), (0.62, 0.845, 26)):
        for i in range(count):
            m.xf = Matrix.Rotation(i * TAU / count, 4, "Y")
            m.lathe([(r * q - 0.005, 0.024 * q), (r * q + 0.018 * q, 0.0)], M.graphite, axis="z", at=(0, y * k, 0), sides=4, caps=False, flow=1)
    m.xf = Matrix()


def turbine(M, r, k, cowl, rib, tail, n=48, busy=False):
    """The casing and, as its own node, the fan on the shaft that turns in it.
    r is the radius of the cowl and k stretches the length. n is the number of
    sides. Engines that carry several turbines use fewer, and up to 40 also
    leave out the pipes and the groove, so that the triangles go into round rims."""
    q, fine = r / 0.90, n > 40
    m = Mesh("turbine")
    cowl, rib, tail = (getattr(M, x) for x in (cowl, rib, tail))
    if busy:
        cans(m, M, q, k, rib if rib == getattr(M, "brass", None) else M.steel)
    s = lambda pts: crisp([(a * k, b * q, *c) for a, b, *c in pts])
    # The cowl runs in one curve from the fan round the polished lip and back.
    lip = arc((-2.30, 0.715), (-2.28, 0.885), 0.25, 8 if fine else 6)
    groove = [(-1.54, 0.90), (-1.52, 0.87), (-1.41, 0.87), (-1.39, 0.90)] if fine else []
    m.lathe(s([(-1.30, 0.70), (-2.05, 0.703)] + [(*at, M.chrome) for at in lip[:-1]] + [lip[-1], (-1.88, 0.908)] + groove + [(-1.16, 0.895), (-1.14, 0.945, M.copper), (-1.02, 0.945, M.copper), (-0.99, 0.90), (-0.80, 0.84), (-0.69, 0.62)]), cowl, sides=n, caps=False, flow=1)
    # The backing disc uses half as many sides. Its flats must span the intake.
    backing = max(0.71, 0.70 / cos(pi / (n // 2)))
    m.lathe(s([(-1.30, backing), (-1.29, 0.0)]), M.black, sides=n // 2, caps=False, flow=-1)
    fan = rotor(M, q, k, -1.98, 0.23, 0.692, 0.50, 22 if fine else 18, n // 2, (1.92, 0.42, 16 if fine else 12), fine)
    # Core: ribs over black machinery, then a clamp ring.
    m.lathe(s([(-0.75, 0.62), (0.5, 0.62)]), M.works, sides=n // 2, caps=False)
    ribs = 8
    for i in range(ribs):
        a = (i + 0.5) * TAU / ribs
        m.tube([(0.71 * q * cos(a), f * k, 0.71 * q * sin(a)) for f in (-0.8, 0.55)], 0.055 * q, rib, sides=6 if fine else 4, caps=False)
    m.lathe(s([(-0.22, 0.60), (-0.19, 0.79), (-0.11, 0.79), (-0.08, 0.60)]), rib, sides=n if fine else 20, caps=False)
    for i in range(4 if fine else 0):
        # Accessory boxes between the ribs, and a hose over each.
        keep = m.xf.copy()
        m.xf = Matrix.Rotation(i * TAU / 4, 4, "Y")
        m.box((-0.17 * q, 0.02 * k, 0.58 * q), (0.17 * q, 0.40 * k, 0.76 * q), M.graphite, 0)
        m.xf = keep
        # Bright pipes looped over the ribs, and a ribbed hose.
        t = (i + 0.72) * TAU / 4
        m.tube([(0.80 * q * cos(t + u), f * k, 0.80 * q * sin(t + u)) for u, f in ((0, -0.72), (0.05, 0.12), (0.12, 0.27), (0.30, 0.31), (0.55, 0.31), (0.67, 0.37), (0.72, 0.52))], 0.035 * q, M.chrome, sides=6, caps=False)
        m.tube([(w * q * cos(t - 0.35), f * k, w * q * sin(t - 0.35)) for w, f in ((0.80, -0.80), (0.86, -0.54), (0.83, -0.30), (0.70, -0.22))], 0.065 * q, M.rubber, sides=6, caps=False)
    # Nozzle: a smooth taper, a thin rim, and a throat round the turbine wheel.
    skin = [(0.74, 0.82), (1.3, 0.79), (1.9, 0.725), (2.4, 0.645), (2.76, 0.57), (2.79, 0.545)]
    m.lathe(s([(0.45, 0.60), (0.47, 0.82), (0.54, 0.845), (0.70, 0.845)] + skin + [(2.74, 0.52), (1.9, 0.45), (1.7, 0.44), (1.7, 0.0)]), tail, sides=n, caps=False, flow=1)
    m.lathe(s([(1.75, 0.44), (1.74, 0.0)]), M.jet, sides=n // 2, caps=False, flow=1)
    slots = 12
    for i in range(slots):
        # Dark slots, laid on the taper.
        t, w = (i + 0.5) * TAU / slots, 0.022
        rows = [[m.v((b * q * cos(t + side * w / b), a * k, b * q * sin(t + side * w / b))) for side in (-1, 1)] for a, b in ((1.95, 0.725), (2.4, 0.653), (2.70, 0.591))]
        m.grid(rows, M.black, flip=True)
    return m.object(), fan


def booster(M, q, k, cowl, rib, n=28):
    """A slim turbine. Below 24 sides it loses its groove and its clamp."""
    m, fine = Mesh("booster"), n >= 24
    cowl, rib = getattr(M, cowl), getattr(M, rib)
    s = lambda pts: crisp([(a * k, b * q, *c) for a, b, *c in pts])
    # A brass cowl has a bare steel lip.
    lip = arc((-0.94, 0.215), (-0.93, 0.278), 0.095, 7 if fine else 5)
    if cowl == getattr(M, "brass", None):
        lip = [(*at, M.chrome) for at in lip[:-1]] + lip[-1:]
    groove = [(-0.50, 0.28), (-0.48, 0.25), (-0.38, 0.25), (-0.36, 0.28)] if fine else []
    m.lathe(s([(-0.55, 0.212), (-0.74, 0.212)] + lip + [(-0.70, 0.284)] + groove + [(-0.14, 0.28), (-0.10, 0.20)]), cowl, sides=n, caps=False, flow=1)
    backing = max(0.215, 0.212 / cos(pi / (n // 2)))
    m.lathe(s([(-0.55, backing), (-0.545, 0.0)]), M.black, sides=n // 2, caps=False, flow=-1)
    fan = rotor(M, q, k, -0.77, 0.072, 0.208, 0.17, 14 if fine else 12, 16 if fine else 12, (1.74, 0.125, 9), fine)
    m.lathe(s([(-0.12, 0.21), (0.75, 0.21)]), M.works, sides=n // 2, caps=False)
    for i in range(6):
        a = i * TAU / 6
        m.tube([(0.235 * q * cos(a), f * k, 0.235 * q * sin(a)) for f in (-0.14, 0.8)], 0.036 * q, rib, sides=6 if fine else 4, caps=False)
    m.lathe(s([(0.27, 0.20), (0.29, 0.33), (0.37, 0.33), (0.39, 0.20)]), M.graphite, sides=n, caps=False)
    m.lathe(s([(0.70, 0.22), (0.73, 0.275), (1.05, 0.28), (1.6, 0.253), (2.09, 0.205), (2.12, 0.188), (2.05, 0.168), (1.6, 0.13), (1.6, 0.0)]), M.steel, sides=n, caps=False, flow=1)
    m.lathe(s([(1.64, 0.13), (1.63, 0.0)]), M.jet, sides=n // 2, caps=False, flow=1)
    return m.object(), fan


def flame(M, q, k):
    """The short blue-white flame of the city sprites; its own node, so a
    viewer can hide or animate it."""
    m = Mesh("flame")
    m.lathe([((1.78 + 1.82 * u) * k, 0.31 * q * (1 - u ** 1.7)) for u in (i / 6 for i in range(7))], M.jet, sides=14, caps=False)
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
    """Hover pad: a thick rim, a dark groove, a cone of plates and two silver
    balls, under the elbow of the pipe that feeds it."""
    x, y, z = at
    skin = getattr(M, skin)
    m.lathe([(z - 0.10, r * 0.80), (z - 0.10, r), (z + 0.02, r), (z + 0.05, r * 0.93), (z + 0.05, r * 0.84), (z + 0.035, r * 0.83, M.black), (z + 0.035, r * 0.75, M.black), (z + 0.06, r * 0.74), (z + 0.17, r * 0.42), (z + 0.17, r * 0.24)], skin, axis="z", at=(x, y, 0), sides=20)
    for i in range(12):
        # Joints between the plates of the cone.
        t = (i + 0.5) * TAU / 12
        m.grid([[m.v((x + a * r * cos(t + u / a), y + a * r * sin(t + u / a), h)) for u in (-0.018, 0.018)] for a, h in ((0.73, z + 0.066), (0.43, z + 0.174))], M.black)
    m.lathe([(z + 0.17, r * 0.30), (z + 0.19, r * 0.34), (z + 0.24, r * 0.34), (z + 0.26, r * 0.28)], M.black, axis="z", at=(x, y, 0), sides=12, caps=False)
    for a in (-0.45, 0.45):
        m.ball((x + r * 0.84 * sin(a), y - r * 0.84 * cos(a), z + 0.06), r * 0.15, M.chrome, sides=6, rings=4)
    m.ball((x, y, z + 0.24), r * 0.30, M.steel, sides=10, rings=5)


def pipe(m, mat, path, r=0.09):
    m.tube(path, r, mat, sides=8)


SIDES = "l", "r", "top"  # the order of a row


def engine(p, cores, extra=None, small=(), metro=False, cowl="steel", tail="steel", sides=48, slim=28, busy=False):
    """cores: [(x, y, z, radius, stretch)]; small: the same for boosters, with
    a scale instead of a radius. cowl and tail are the metal of the casings; the
    tail of the largest turbine is always steel. Rows of one size share one mesh. slim is the
    number of sides of a booster, and of a turbine beside a larger one."""
    def make():
        M = coat(p, "black", "jet", "graphite", "rubber")
        # The sprites show dark, used metal: iron, and on the Metro engines the
        # dull brass of their plates under the same soot.
        dirt = lambda edge: dict(grime=(0x0E0D0C, 0.85), grime_size=0.8, wear=(edge, 0.55), bevel=0.03)
        iron = 0x868687, 0.36, 0.9, 0xA2A2A0, 0x1E1C1A, 0xB4B4B0
        brass = 0x99946F, 0.44, 0.85, 0xB3AD86, 0x1B180F, 0xCDC9A6
        for name, slot, hue, rough, metal, light, soot, edge in (
            ("steel", "plate", *iron), ("copper", "rust.trim", 0x453A32, 0.55, 0.7, 0x5E5046, 0x14110F, 0xB4B4B0),
            ("chrome", "worn.trim", 0xAFB0B1, 0.32, 0.92, 0xC8C8C6, 0x2C2A28, 0xB4B4B0), ("brass", "brass.plate", *brass),
        )[:4 if metro else 3]:
            material(f"{p}.{slot}", hue, rough, metal, custom=sooty(light, soot), **dirt(edge))
            setattr(M, name, f"{p}.{slot}")
        for name, slot, *look in (("blade", "blade.plate", 0x4A4B4E, 0.46, 0.7), ("spinner", "spinner.dark", 0x1C1D20, 0.45, 0.45), ("white", "swirl.paint", 0x8A8986, 0.6, 0.0)):
            material(f"{p}.{slot}", *look, bevel=0)
            setattr(M, name, f"{p}.{slot}")
        # Joints, a hatch and rivets on the casings of the turbines.
        if cores:
            q, k = cores[0][3] / 0.90, cores[0][4]
            for name, slot, (hue, rough, metal, light, soot, edge) in (("steel", "plate", iron), ("brass", "brass.plate", brass))[:2 if "brass" in (cowl, tail) else 1]:
                COATS[f"cast {name}"] = (slot, hue, rough, metal, dict(custom=sooty(light, soot), **dirt(edge)))
                setattr(M, f"{name}_casing", worked(p, f"{name}.casing", f"cast {name}", seam(-1.72 * k, 0.014), rivets(-1.66 * k, 32, 0.90 * q, 0.020), seam(0.98 * k, 0.014), rivets(1.05 * k, 28, 0.82 * q, 0.020), panel(1.12 * k, 1.72 * k, 20, 62, 0.77 * q), deep=0.004))
        material(f"{p}.works.dark", 0x343435, 0.55, 0.3, custom=machinery(0xA8A278 if metro else 0xACACAB), bevel=0)
        M.works = f"{p}.works.dark"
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
                    ob, spin = turbine(M, r, k, f"{cowl}_casing", ribs, f"{tail if r < big else 'steel'}_casing", sides if r == big else slim, busy)
                    fire = flame(M, r / 0.90, k)
                else:
                    (ob, spin), fire = booster(M, r, k, cowl, ribs, slim), flame(M, r * 0.36, k * 0.72)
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
        # Close-set blades would bake almost black at full strength.
        finish(parts, occlusion=0.45, exhaust=[sum(v) / len(main) for v in zip(*main)])
        for ob, at in zip(parts, home):
            ob.matrix_world = at
        for ob, name, at in copies:
            place(ob, name, at)
    return make


def rail(m, M, x, s):
    """The thin rail that runs along a large turbine; x is the turbine's axis."""
    m.tube([(x + s * a, f, 0.04) for a, f in ((1.18, 1.05), (1.32, 0.40), (1.41, 0.30), (1.41, -1.15), (1.22, -1.32))], 0.05, M.black, sides=5)


def standard(m, M):
    # The plate shows transverse ovals under the intake and nozzle.
    for y in (-0.83, 0.90):
        m.xf = Matrix.Scale(1.86, 4, (1, 0, 0))
        pad(m, M, (0, y, -1.00), 0.56)
        m.xf = Matrix()
        pipe(m, M.steel, [(0, y, -0.78), (0, y * 0.90, -0.68), (0, y * 0.80, -0.54)], 0.11)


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
            # Hang the drive from the same crossbars as the upper boosters.
            x = s * 0.31
            m.box((x - 0.05, y + 0.07, -0.83), (x + 0.05, y + 0.17, -0.08), M.graphite, 0)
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
    "sd-standard": ("SD_STANDARD", [2, 2], dict(cores=[(0, 0, 0, 0.73, K)], extra=standard, busy=True)),
    "sd-deluxe": ("SD_DELUXE", [2, 2], dict(cores=[(0, 0, 0, 0.865, K)], extra=deluxe, busy=True, sides=44)),
    "sd-sports": ("SD_SPORTS", [2, 2], dict(cores=[(0.73, 0, 0, 0.69, K), (-0.73, 0, 0, 0.69, K)], extra=sports, sides=40)),
    "sd-turbo": ("SD_TURBO", [2, 4], dict(cores=[(0, 0, 0, 1.28, L)], extra=turbo, busy=True)),
    "sd-elite": ("SD_ELITE", [4, 4], dict(cores=[(0, 0, 0, 1.28, L)], small=[(1.73, 0.38, 0, 1.5, 1.04), (-1.73, 0.38, 0, 1.5, 1.04)], extra=elite, slim=18)),
    "sd-special": ("SD_SPECIAL", [4, 4], dict(cores=[(1.46, 0, 0, 1.28, L), (-1.46, 0, 0, 1.28, L)], small=[(0.84, -0.41, 1.55, 1.55, 1.29), (-0.84, -0.41, 1.55, 1.55, 1.29)], extra=special, sides=30, slim=16)),
    "metro-roadhog": ("METRO_ROADHOG", [2, 2], dict(cores=[], small=[(0.73, -0.35, 0, 1.46, 0.92), (-0.73, -0.35, 0, 1.46, 0.92)], extra=roadhog, metro=True, cowl="brass")),
    "metro-roadgrav": ("METRO_ROADGRAV", [2, 2], dict(cores=[(0.36, 0, 0, 1.05, K)], extra=roadgrav, metro=True, cowl="brass", busy=True)),
    "metro-turbograv": ("METRO_TURBOGRAV", [2, 3], dict(cores=[], small=[(0.87, -0.55, 0, 1.92, 1.32), (-0.87, -0.55, 0, 1.92, 1.32)], extra=turbograv, metro=True, cowl="brass")),
    "metro-powergrav": ("METRO_POWERGRAV", [2, 4], dict(cores=[(0, 0, 0, 0.82, 1.08)], extra=powergrav, metro=True, busy=True)),
    "metro-multipower-plus": ("METRO_MULTIPOWER_PLUS", [4, 4], dict(cores=[(1.28, 0, 0, 0.82, L), (-1.28, 0, 0, 0.82, L), (0, 0.42, 1.60, 1.23, 0.91)], extra=multipower, metro=True, tail="brass", sides=32, slim=26)),
}
MODELS = {p: (engine(p, **how), pod(size, "engine", item, inferred=["underside"])) for p, (item, size, how) in SPEC.items()}
