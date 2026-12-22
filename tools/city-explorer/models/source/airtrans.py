"""Airtrans. Side view from the 08TRANS2 blueprint, nose and cab from its
plate, widths and tail from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "airtrans"
PAINT_, TRIM, DARK, VISOR, LAMP, RED = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "red.glow"))
SEAMS = [("f", -0.9, 1.2, 3.3), ("f", -4.4, 1.5, 4.2)]

# The cab is a stack of plans: height, front end, half width.
CAB = [(0.30, 6.60, 2.05), (0.80, 6.95, 2.42), (1.40, 7.05, 2.56), (1.85, 6.98, 2.54), (2.20, 6.66, 2.42), (2.55, 6.22, 2.20), (2.80, 5.72, 1.86), (2.95, 5.10, 1.36), (3.02, 4.30, 0.60)]
MID = 2.6


def cab(a, z):
    """Point on the cab at bearing a from the nose and height z."""
    front, w = curve(CAB, z)
    e = 2 / 2.35
    return (math.copysign(w * abs(sin(a)) ** e, a), MID + (front - MID) * max(0.0, cos(a)) ** e, z)


def window(a):
    """Lower and upper edge of the windscreen at bearing a."""
    t = min(1.0, abs(a) / 1.22)
    k = (1 - t**3.2) ** 0.5
    mid = 2.30 - 0.02 * t
    return mid - 0.45 * k, mid + (0.50 - 0.04 * t) * k


def build():
    finishes(R, "airtrans", SEAMS)
    m = Mesh("body")

    # Rounded cab; its rows follow the windscreen edges.
    # Bearings crowd towards the round ends of the windscreen.
    turns = [-TAU / 4, -1.40] + [-1.22 * cos(k * pi / 44) for k in range(45)] + [1.40, TAU / 4]
    rows = [[cab(a, z) for a in turns] for z in (0.30, 0.80, 1.35)]
    rows += [[cab(a, lerp(*window(a), k / 5)) for a in turns] for k in range(6)]
    rows += [[cab(a, lerp(window(a)[1], 2.98, k)) for a in turns] for k in (0.35, 0.7)]
    rows += [[cab(a, z) for a in turns] for z in (3.0, 3.02)]
    solid(m, rows, lambda i, j: VISOR if 3 <= i < 8 and j < 48 and abs(turns[j] + turns[j + 1]) / 2 < 1.21 else PAINT_)
    edge = [cab(a, window(a)[0]) for a in turns if abs(a) < 1.23] + [cab(a, window(a)[1]) for a in reversed(turns) if abs(a) < 1.21]
    edge = [Vector((x * 1.006, -f - 0.02, z)) for x, f, z in edge]
    m.tube(edge + edge[:1], 0.065, TRIM, 6)

    # Cargo body: slanted front. The belly is as deep as in the sprites.
    low = [(4.2, 0.24), (0.0, 0.26), (-3.0, 0.32), (-6.2, 0.46)]
    top = [(4.2, 3.10), (2.4, 3.25), (-0.5, 3.40), (-6.2, 3.40)]
    wide = [(4.2, 2.30), (2.4, 2.62), (0.0, 2.78), (-3.0, 2.80), (-6.2, 2.70)]
    half = spline([(0, 0), (0.62, 0), (0.94, 0.05), (1.0, 0.20), (1.0, 0.55), (0.985, 0.80), (0.93, 0.95), (0.80, 1.0), (0, 1.0)], 3)
    rows = []
    for t, k in ((0, 0.90), (0.012, 0.97), (0.03, 1), (0.18, 1), (0.34, 1), (0.5, 1), (0.66, 1), (0.82, 1), (0.965, 1), (0.985, 0.97), (1, 0.90)):
        r = []
        for x, u in half:
            f = lerp(4.2 - 1.85 * u, -6.2 + 0.25 * u, t)
            z = lerp(curve(low, f)[0], curve(top, f)[0], 0.5 + (u - 0.5) * k)
            r.append((x * k * curve(wide, f)[0], f, z))
        rows.append(ring(r))
    solid(m, rows, PAINT_)

    # Raised rear roof.
    rows = []
    for f, h, w in ((-0.35, 3.36, 1.55), (-0.9, 3.55, 1.88), (-1.6, 3.90, 2.08), (-2.3, 4.18, 2.16), (-3.0, 4.28, 2.18), (-4.2, 4.29, 2.18), (-5.1, 4.24, 2.14), (-5.6, 4.06, 2.04), (-5.95, 3.70, 1.90)):
        rows.append(ring(spline([(0, 3.0), (w, 3.0), (w * 1.02, lerp(3.0, h, 0.55)), (w * 0.95, h - 0.12), (w * 0.80, h), (0, h + 0.03)], 3)))
        rows[-1] = [(x, f, z) for x, z in rows[-1]]
    solid(m, rows, PAINT_)

    # Nose ring with its propeller and four stays.
    fan(m, (0, 7.62, 0.88), 0.74, TRIM, DARK, deep=0.85, blades=6, squash=(1.50, 1), rim=0.17)
    for a in (0.0, TAU / 4, TAU / 2, 3 * TAU / 4):
        m.tube([(0.14 * cos(a), -7.42, 0.88 + 0.14 * sin(a)), (1.02 * cos(a), -7.45, 0.88 + 0.68 * sin(a))], 0.03, TRIM, 6)
    solid(m, [oval(0, f, 0.88, a, b, 28) for f, a, b in ((5.6, 2.10, 0.70), (6.4, 1.72, 0.85), (6.85, 1.32, 0.88))], TRIM)

    # Chrome skirt round the foot of the cab, out to the side lamps.
    half = spline([(0.9, 6.92, 0.52), (1.75, 6.62, 0.50), (2.40, 5.95, 0.50), (2.72, 5.20, 0.54), (3.05, 4.62, 0.62), (3.42, 4.36, 0.68)], 3)
    upper = spline([(4.30, 0.82), (2.65, 1.56), (0.73, 2.55), (-1.2, 3.25), (-3.1, 3.64), (-5.95, 3.95)], 4)
    lower = spline([(4.30, 0.62), (2.65, 0.92), (0.73, 1.08), (-1.2, 1.34), (-3.1, 1.66), (-5.95, 2.34)], 4)
    out = lambda f: curve([(4.3, 3.42), (2.0, 3.34), (-3.0, 3.26), (-6.0, 3.20)], f)[0]
    for s in (-1, 1):
        rail(m, [(s * x, f, z) for x, f, z in half], 0.40, 0.42, TRIM, 12)
        # Lamp on a stalk below the windscreen.
        m.lathe([(-5.5, 0.12), (-5.7, 0.30), (-6.1, 0.35), (-6.98, 0.37), (-7.04, 0.35)], TRIM, at=(s * 2.40, 0, 0.62), sides=18)
        lamp(m, (s * 2.40, 7.04, 0.62), 0.36, TRIM, LAMP, 0.10)
        # Flat side lamp at the root of the fin.
        solid(m, [oval(s * 3.46, f, 0.68, a, b, 20) for f, a, b in ((3.4, 0.10, 0.10), (3.8, 0.34, 0.26), (4.3, 0.56, 0.37), (4.78, 0.62, 0.38), (4.84, 0.57, 0.34))], TRIM)
        solid(m, [oval(s * 3.46, f, 0.68, a, b, 20) for f, a, b in ((4.82, 0.57, 0.33), (4.91, 0.42, 0.25), (4.95, 0.10, 0.06))], LAMP)
        # Fin: green web between chrome edges, joined to the body below.
        rows = []
        for (f, zu), (_, zl) in zip(upper, lower):
            x = out(f)
            rows.append([(s * (x + 0.07), f, zu), (s * (x + 0.07), f, zl), (s * (x - 0.07), f, zl), (s * (x - 0.07), f, zu)])
        solid(m, rows, PAINT_, smooth=False)
        rows = [[(s * out(f), f, z + 0.06), (s * out(f), f, z - 0.06), (s * 2.5, f, z - 0.16), (s * 2.5, f, z + 0.16)] for f, z in lower]
        solid(m, rows, PAINT_, smooth=False)
        for line, r in ((upper, 0.10), (lower, 0.10)):
            m.tube([(s * out(f), -f, z) for f, z in line], r, TRIM, 7)
        m.tube([(s * 3.20, 5.95, 3.97), (s * 3.20, 6.02, 3.2), (s * 3.20, 5.95, 2.30)], 0.13, TRIM, 8)
        # Rear leg down to its foot.
        m.tube([(s * 3.20, 5.92, 2.45), (s * 3.55, 6.75, 1.25), (s * 3.72, 7.45, 0.22)], 0.25, DARK, 8)
        m.tube([(s * 2.30, 5.95, 0.95), (s * 3.55, 7.25, 0.30)], 0.16, DARK, 7)
        m.tube([(s * 2.55, 5.95, 1.55), (s * 3.55, 6.75, 1.20)], 0.09, TRIM, 6)
        rail(m, [(s * 3.70, f, 0.16) for f in (-6.55, -6.8, -7.45, -7.75)], 0.48, 0.16, TRIM, 10)

    # Tail: door panel above a red lamp strip.
    m.box((-1.75, 5.95, 2.25), (1.75, 6.16, 3.25), PAINT_, 0.06)
    m.box((-1.95, 6.08, 1.62), (1.95, 6.28, 2.02), TRIM, 0.05)
    m.box((-1.80, 6.20, 1.70), (1.80, 6.33, 1.94), RED, 0.03)

    # Roof plank with the warning lamp.
    for s in (-1, 1):
        m.box((s * 1.35 - 0.10, 3.75, 4.15), (s * 1.35 + 0.10, 4.45, 4.62), PAINT_, 0.03)
        plate(m, [(-4.10, 0.0), (-5.05, 0.30), (-5.05, -0.22), (-4.60, -0.12)], 0.07, PAINT_, (s * 2.40, 0, 4.66), 0, 0.02)
    m.box((-2.42, 3.62, 4.56), (2.42, 4.85, 4.68), PAINT_, 0.04)
    lightbar(m, (0, -4.12, 4.82), 1.80, 0.17, f"{R}.amber.glow", TRIM)

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # The engine bay is the 4 x 4 block at the middle of the layout.
    socket("slot_00", (0, -0.60, 1.55), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 6.4, 1.4), ob, aim=(0, 1, 0))


# General modules sit inside the body and have no mount.
MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_AIRTRANS"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "tail panel and shape of the rear feet", "position of slot_00 inside the hull"]})}
