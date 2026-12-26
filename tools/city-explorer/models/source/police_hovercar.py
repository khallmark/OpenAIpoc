"""Police Hovercar. Side view from the 03POLIC2 blueprint, plan from its plate
and the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "police-hovercar"
PAINT_, WHITE, TRIM, DARK, VISOR, LAMP, RED, BLUE = (f"{R}.{n}" for n in ("paint", "plate", "trim", "dark", "visor", "lamp.trim", "red.glow", "blue.glow"))
SEAMS = [("f", 1.55, 0.2, 1.75), ("f", -2.9, 0.2, 1.75), ("f", -4.3, 1.62, 2.4)]
WHITE_SEAMS = [("f", 5.55, 0.9, 2.0)]

# f, half width, floor, fender (x, z), hood edge (x, z), centre z
BODY = [
    (-7.40, 1.90, 0.50, 1.45, 1.70, 0.80, 1.66, 1.62),
    (-6.20, 2.10, 0.20, 1.65, 1.80, 0.90, 1.74, 1.70),
    (-4.00, 2.32, 0.12, 1.85, 1.92, 1.00, 1.84, 1.80),
    (-1.00, 2.46, 0.10, 1.95, 1.98, 1.25, 1.90, 1.86),
    (1.60, 2.50, 0.10, 1.95, 2.00, 1.35, 1.84, 1.80),
    (3.60, 2.50, 0.10, 1.90, 2.00, 1.30, 1.66, 1.60),
    (5.40, 2.42, 0.16, 1.85, 1.92, 1.25, 1.36, 1.32),
    (6.50, 2.25, 0.30, 1.75, 1.62, 1.20, 1.12, 1.10),
]


def section(f, shrink=1.0, push=0.0):
    w, low, fx, fz, hx, hz, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.60, low), (w * 0.88, low + 0.12), (w * 0.98, lerp(low, fz, 0.35)), (w, lerp(low, fz, 0.60)),
                   (fx + 0.36, fz - 0.20), (fx, fz), (fx - 0.28, lerp(hz, fz, 0.70)), (hx, hz), (hx * 0.5, c), (0, c)], 3)
    return ring([(x * shrink, f + push, 0.9 + (z - 0.9) * shrink) for x, z in half])


def build():
    finishes(R, "police", SEAMS, WHITE_SEAMS)
    m = Mesh("body")
    fs = [lerp(-7.40, 6.50, k / 21) for k in range(22)]
    rows = [section(-7.40, 0.78, -0.12), section(-7.40, 0.93, -0.08)] + [section(f) for f in fs] + [section(6.50, 0.93, 0.10), section(6.50, 0.80, 0.14)]
    n = len(rows[0])
    # White panels: the hood on the plate, the rear deck in the sprites.
    solid(m, rows, lambda i, j: WHITE if min(j, n - 1 - j) >= 24 and (i >= 15 or i <= 6) else PAINT_)

    # Hood ridge that grows into the central intake.
    rows = []
    for f, a, b, z in [(1.3, 0.25, 0.14, 1.74), (2.6, 0.40, 0.30, 1.66), (4.2, 0.52, 0.46, 1.50), (5.6, 0.62, 0.60, 1.32), (6.6, 0.66, 0.68, 1.22), (7.15, 0.60, 0.64, 1.18), (7.20, 0.50, 0.54, 1.18), (6.95, 0.46, 0.50, 1.18)]:
        rows.append(oval(0, f, z, a, b, 24))
    solid(m, rows, lambda i, j: WHITE if i < 3 else TRIM if i < 6 else DARK)
    for k in range(7):
        z = 1.18 + (k - 3) * 0.135
        w = 0.47 * math.sqrt(max(0.05, 1 - ((z - 1.18) / 0.52) ** 2))
        m.box((-w, -7.12, z - 0.025), (w, -6.92, z + 0.025), TRIM, 0.01)

    # Bubble canopy in a chrome ring, with the beacons on top.
    m.ball((0, 1.25, 1.62), (1.72, 2.82, 1.42), VISOR, 28, 12)
    ringed = [(1.76 * cos(t), -1.25 + 2.88 * sin(t), 1.88 - 0.07 * sin(t)) for t in (k * TAU / 36 for k in range(36))]
    pts = [Vector((x, -f, z)) for x, f, z in ringed]
    rows = []
    for k, p in enumerate(pts):
        d = (p - Vector((0, 1.25, p.z))).normalized()
        rows.append([m.v(p + d * 0.07 * cos(a) + Vector((0, 0, 0.07 * sin(a)))) for a in (i * TAU / 6 for i in range(6))])
    m.grid(rows + rows[:1], TRIM, wrap=True)
    m.lathe([(0.95, 0.30), (1.05, 0.34), (1.75, 0.30), (1.95, 0.16)], WHITE, at=(0, 0, 3.12), sides=16)
    m.lathe([(0.96, 0.24), (0.92, 0.0)], LAMP, at=(0, 0, 3.12), sides=14, flow=-1)
    for s in (-1, 1):
        m.tube([(s * 0.72, 1.45, 2.80), (s * 0.78, 1.45, 3.05)], 0.05, TRIM, 6)
        egg(m, (s * 0.79, -1.45, 3.18), (0.19, 0.19, 0.19), RED if s > 0 else BLUE, 12, 8)

        # Twin headlamps in a slanted oval pod: the outer lamp sits higher.
        tilt = s * math.radians(24)
        rows = [[(x, f - 0.55 * (z - 1.3) * (f > 6), z) for x, f, z in oval(s * x0, f, z0, a, b, 24, tilt)] for f, x0, z0, a, b in
                [(4.4, 1.86, 1.62, 0.50, 0.28), (5.6, 1.80, 1.48, 0.78, 0.46), (6.7, 1.74, 1.36, 0.90, 0.54), (7.20, 1.72, 1.32, 0.86, 0.52), (7.24, 1.72, 1.32, 0.78, 0.45), (7.05, 1.72, 1.32, 0.74, 0.41)]]
        solid(m, rows, lambda i, j: TRIM if i < 4 else DARK)
        for d in (-0.38, 0.38):
            x, z = s * 1.72 + d * cos(tilt), 1.32 + d * sin(tilt)
            lamp(m, (x, 7.20 - 0.55 * (z - 1.3), z), 0.35, TRIM, LAMP)

        # Bumper overriders: a small pod above a large one, splayed outwards.
        egg(m, (s * 2.95, 6.30, 0.42), (0.50, 1.38, 0.42), TRIM, 16, 10, s * 9)
        egg(m, (s * 2.64, 5.95, 0.92), (0.40, 1.15, 0.36), TRIM, 14, 9, s * 7)
        # Spotlight ahead of the canopy.
        m.tube([(s * 1.95, -3.15, 1.90), (s * 2.00, -3.15, 2.20)], 0.05, TRIM, 6)
        m.lathe([(-3.46, 0.13), (-3.44, 0.17), (-3.10, 0.17), (-2.85, 0.10), (-2.80, 0.0)], TRIM, at=(s * 2.0, 0, 2.27), sides=12)
        # Canard with a tip rod; the weapon hangs from it.
        plate(m, [(3.95, 0.0), (3.65, 1.25), (2.95, 1.25), (2.65, 0.0)], 0.14, WHITE, (s * 2.30, 0, 0.80), s * 90)
        m.lathe([(-4.00, 0.09), (-2.55, 0.09)], TRIM, at=(s * 3.55, 0, 0.80), sides=8)
        # Chrome spear along the flank.
        rail(m, [(s * x, f, z) for x, f, z in ((2.46, 5.2, 1.22), (2.53, 3.0, 1.20), (2.54, 0.5, 1.22), (2.46, -1.6, 1.24), (2.36, -3.6, 1.24))], 0.035, 0.05, TRIM, 6)

        # Rear nacelle: banded scoop, painted body and open nozzle.
        rows = []
        for f, a, b, z in [(-2.95, 0.22, 0.24, 1.22), (-3.15, 0.46, 0.50, 1.20), (-3.55, 0.60, 0.68, 1.18), (-3.75, 0.64, 0.73, 1.16), (-3.80, 0.58, 0.67, 1.16), (-3.95, 0.58, 0.67, 1.16), (-4.00, 0.64, 0.73, 1.16), (-4.25, 0.64, 0.73, 1.16), (-4.30, 0.60, 0.69, 1.16),
                           (-6.0, 0.56, 0.66, 1.14), (-7.2, 0.46, 0.56, 1.12), (-7.62, 0.44, 0.54, 1.12), (-7.62, 0.36, 0.46, 1.12), (-7.30, 0.32, 0.42, 1.12)]:
            rows.append(oval(s * 2.58, f, z, a, b, 20))
        # Two white bands separated by the recessed seam on the plate.
        solid(m, rows, lambda i, j: WHITE if i in (2, 3, 5, 6, 7) else DARK if i in (4, 12) else TRIM if i >= 10 else PAINT_)
        # Tall fin above, two small blades outside and below.
        plate(m, [(-3.9, 0.0), (-4.35, 0.50), (-4.85, 0.80), (-5.4, 0.86), (-7.78, 0.88), (-7.55, 0.45), (-7.35, 0.0)], 0.18, PAINT_, (s * 2.30, 0, 1.70), s * 4, 0.05)
        m.lathe([(5.70, 0.0), (5.95, 0.07), (7.75, 0.07), (7.95, 0.0)], TRIM, at=(s * 2.36, 0, 2.12), sides=8, caps=False)
        plate(m, [(-3.7, 0.0), (-4.7, 0.62), (-6.6, 0.66), (-7.1, 0.0)], 0.12, PAINT_, (s * 2.90, 0, 0.85), s * 140)
        plate(m, [(-4.9, 0.0), (-5.6, 0.42), (-6.8, 0.42), (-6.9, 0.0)], 0.10, PAINT_, (s * 3.06, 0, 1.35), s * 62)

    # Tail lamps, red in the rear sprites.
    for s in (-1, 1):
        m.lathe([(7.44, 0.21), (7.58, 0.21), (7.60, 0.17)], TRIM, at=(s * 1.02, 0, 1.12), sides=14)
        m.lathe([(7.59, 0.17), (7.70, 0.0)], RED, at=(s * 1.02, 0, 1.12), sides=14, caps=False)

    # Chrome valance and the wide two-tier bumper.
    solid(m, [oval(0, f, z, a, b, 24, power=0.6) for f, a, b, z in [(5.6, 2.30, 0.36, 0.86), (6.7, 2.25, 0.36, 0.84), (7.05, 2.05, 0.28, 0.82)]], TRIM)
    for z, a, b, d in ((0.74, 0.30, 0.23, 0.0), (0.36, 0.48, 0.31, 0.14)):
        half = [(0, 7.28 + d, z), (0.9, 7.22 + d, z), (1.8, 7.0 + d, z), (2.5, 6.62 + d, z), (2.85, 6.1, z)]
        path = spline(half, 3)
        rail(m, [(-x, f, h) for x, f, h in reversed(path[1:])] + path, a, b, TRIM, 10)

    ob = m.object()
    bake([ob], 1024, occlusion=1.5)
    for i, s in ((0, 1), (1, -1)):
        socket(f"slot_{i:02d}", (s * 3.05, -2.80, 0.73), ob, aim=(0, -1, 0))
    # The engine bay is the 2 x 2 block under the hood.
    socket("slot_02", (0, -3.90, 0.90), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 7.6, 1.12), ob, aim=(0, 1, 0))


# General modules (slots 3 to 8) sit inside the hull and have no mount.
MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_POLICE_HOVERCAR"],
    "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "engine"}, "hidden": ["slot_02"],
    "inferred": ["underside", "tail panel", "position of slot_02 inside the hull", "weapons hang from the canards"]})}
