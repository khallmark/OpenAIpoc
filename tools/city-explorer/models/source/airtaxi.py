"""Airtaxi. Side view from the 07TAXI2 blueprint, plan and nose from its
plate, width from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "airtaxi"
PAINT_, TRIM, DARK, VISOR, LAMP, CHECK, SIGN, RED = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "check.plate", "sign.plate", "red.glow"))
SEAMS = [("f", 2.1, 1.6, 2.3), ("x", 1.62, 2.1, 6.2, 1.0), ("x", 1.30, -7.0, -4.3, 1.2), ("f", -4.3, 1.75, 2.4)]

# f, half width, floor, fender (x, z), hood edge (x, z), centre z
BODY = [
    (-7.20, 1.90, 0.45, 1.50, 1.75, 0.80, 1.60, 1.55),
    (-5.50, 2.28, 0.20, 1.80, 2.06, 1.00, 1.84, 1.78),
    (-3.00, 2.55, 0.10, 2.00, 2.20, 1.20, 1.98, 1.92),
    (0.00, 2.66, 0.08, 2.05, 2.22, 1.30, 1.98, 1.92),
    (2.50, 2.66, 0.08, 2.05, 2.20, 1.30, 1.84, 1.80),
    (4.80, 2.62, 0.12, 2.02, 2.05, 1.25, 1.52, 1.50),
    (6.20, 2.46, 0.32, 1.94, 1.72, 1.20, 1.10, 1.12),
]


def section(f, shrink=1.0, push=0.0):
    w, low, fx, fz, hx, hz, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.62, low), (w * 0.90, low + 0.10), (w * 0.985, lerp(low, fz, 0.28)), (w, lerp(low, fz, 0.62)),
                   (fx + 0.36, fz - 0.22), (fx, fz), (fx - 0.32, lerp(hz, fz, 0.66)), (hx, hz), (hx * 0.5, c), (0, c)], 3)
    return ring([(x * shrink, f + push, 0.9 + (z - 0.9) * shrink) for x, z in half])


def build():
    finishes(R, "taxi", SEAMS)
    m = Mesh("body")
    hull(m, section, -7.20, 6.20, 28, PAINT_, lip=(0.93, 0.80))

    # Canopy: tall at the front, with a painted spine that ends in the sign.
    top = [(-3.90, 1.96), (-3.10, 2.42), (-2.10, 2.90), (-1.00, 3.28), (0.00, 3.50), (0.60, 3.52), (1.20, 3.24), (1.70, 2.62), (2.00, 1.98)]
    stops = [-3.90, -3.75, -3.45, -3.0, -2.4, -1.7, -1.0, -0.3, 0.3, 0.75, 1.1, 1.4, 1.65, 1.82, 1.93, 2.00]
    cabin(m, top, stops, 1.86, 1.55, 2.02, lambda f, k: PAINT_ if k < 2 else TRIM if k == 2 else PAINT_ if k >= 8 and f < 0.4 else VISOR, power=2.3, round_=0.0)
    bead(m, (0, -0.95, 2.13), (1.92, 3.02), 2.3, TRIM)
    spine = [(0.75, 0.30, 0.20), (0.4, 0.36, 0.22), (-0.6, 0.34, 0.17), (-1.8, 0.30, 0.13), (-3.0, 0.22, 0.10), (-3.8, 0.12, 0.08)]
    solid(m, [oval(0, f, curve(top, f)[0] + 0.02, a, b, 14, power=0.8) for f, a, b in spine], PAINT_)
    rows = [oval(0, f, 3.50, a, b, 18, power=0.6) for f, a, b in ((0.30, 0.46, 0.20), (0.42, 0.52, 0.23), (0.50, 0.52, 0.23), (0.98, 0.50, 0.22), (1.10, 0.44, 0.17))]
    solid(m, rows, lambda i, j: TRIM if i < 2 else SIGN)
    text(m, "TAXI", (0, 1.11, 3.41), 0.21, DARK, 0.03)

    # Hood ridge that swells into the round jet intake.
    rows = [oval(0, f, z, a, b, 20) for f, a, b, z in [(1.9, 0.20, 0.10, 1.80), (3.2, 0.42, 0.34, 1.62), (4.6, 0.62, 0.58, 1.42), (5.7, 0.76, 0.74, 1.28), (6.2, 0.80, 0.78, 1.24)]]
    solid(m, rows, PAINT_)
    fan(m, (0, 6.98, 1.22), 0.82, TRIM, DARK, deep=0.8, blades=8, rim=0.14)
    # Dark air gap and the chrome bars from the intake to the corners.
    solid(m, [oval(0, f, 0.78, a, b, 20, power=0.7) for f, a, b in ((5.5, 1.75, 0.34), (6.42, 1.62, 0.32), (6.44, 1.55, 0.26))], DARK)
    half = spline([(0.72, 6.74, 0.72), (1.6, 6.78, 0.66), (2.25, 6.55, 0.62), (2.68, 5.95, 0.64), (2.80, 5.1, 0.66)], 3)
    for s in (-1, 1):
        rail(m, [(s * x, f, h) for x, f, h in half], 0.07, 0.07, TRIM, 6)
    # Broad bumper.
    half = spline([(0, 7.06, 0.30), (1.0, 7.02, 0.30), (2.0, 6.80, 0.30), (2.70, 6.25, 0.30), (2.96, 5.5, 0.31), (2.84, 4.7, 0.32)], 3)
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.50, 0.27, TRIM, 12)
    solid(m, [oval(0, f, 0.34, a, b, 24, power=0.6) for f, a, b in ((4.6, 2.55, 0.20), (6.2, 2.45, 0.24), (6.75, 2.0, 0.22))], TRIM)

    for s in (-1, 1):
        # Fender lamp.
        solid(m, [oval(s * x, f, z, a, a, 20) for f, x, z, a in ((4.6, 2.04, 1.52, 0.38), (5.8, 2.00, 1.42, 0.54), (6.55, 1.98, 1.32, 0.55), (6.80, 1.98, 1.30, 0.53))], PAINT_)
        lamp(m, (s * 1.98, 6.86, 1.30), 0.51, TRIM, LAMP, 0.12)
        # Hood louvres.
        for k in range(4):
            f = 4.55 + 0.24 * k
            h = curve(BODY, f)[5]
            m.box((s * 1.05 - 0.26, -f - 0.05, h - 0.08), (s * 1.05 + 0.26, -f + 0.05, h + 0.06), DARK, 0.02)
        # Checkered door in a chrome frame.
        low = [(-3.35, 0.72), (-3.0, 0.46), (-2.3, 0.30), (4.7, 0.26), (5.05, 0.44)]
        high = [(-3.35, 1.02), (-3.0, 1.34), (-2.2, 1.56), (1.5, 1.72), (4.0, 1.62), (4.7, 1.46), (5.05, 1.20)]
        door(m, section, low, high, CHECK, TRIM, s)
        # Two canards with tip rods.
        for f, z, r in ((3.9, 1.12, 0.62), (3.9, 0.20, 0.80)):
            plate(m, [(f + 0.45, -0.30), (f + 0.15, r), (f - 0.35, r), (f - 0.65, -0.30)], 0.10, PAINT_, (s * 2.55, 0, z), s * 90, 0.03)
            m.lathe([(-f - 0.55, 0.06), (-f + 0.75, 0.06)], TRIM, at=(s * (2.57 + r), 0, z), sides=8)
        # Rear pod: louvred scoop, painted body, chrome nozzle.
        rows = [oval(s * x, f, z, a, b, 16) for f, x, z, a, b in [(-2.6, 2.60, 0.62, 0.06, 0.08), (-3.2, 2.66, 0.70, 0.30, 0.36), (-4.2, 2.70, 0.84, 0.48, 0.58), (-5.2, 2.70, 0.94, 0.54, 0.64), (-6.4, 2.66, 1.00, 0.46, 0.54), (-7.15, 2.62, 1.02, 0.38, 0.44),
                (-7.20, 2.62, 1.02, 0.42, 0.48), (-7.60, 2.62, 1.02, 0.40, 0.46), (-7.62, 2.62, 1.02, 0.32, 0.37), (-7.25, 2.62, 1.02, 0.28, 0.33)]]
        solid(m, rows, lambda i, j: PAINT_ if i < 5 else TRIM if i < 8 else DARK)
        # Follow the tapered pod instead of floating a fixed-radius arc over it.
        for k in range(3):
            rib = []
            for i in range(-2, 4):
                f = -4.0 - 0.32 * k + 0.22 * cos(i * TAU / 16)
                j = 1 if f > -4.2 else 2
                col = i if s > 0 else 8 - i
                a, b = rows[j][col], rows[j + 1][col]
                t = (f - a[1]) / (b[1] - a[1])
                rib.append((lerp(a[0], b[0], t), -f, lerp(a[2], b[2], t)))
            m.tube(rib, 0.03, TRIM, 5)
        # Tail fin on the fender.
        plate(m, [(-3.4, -0.25), (-4.6, 0.12), (-5.6, 0.46), (-6.3, 0.66), (-6.75, 0.40), (-7.05, -0.15), (-7.10, -0.5), (-4.0, -0.5)], 0.22, PAINT_, (s * 1.86, 0, 2.05), s * 8, 0.07)
        m.lathe([(7.2, 0.15), (7.42, 0.14)], TRIM, at=(s * 1.45, 0, 1.25), sides=12)
        m.lathe([(7.40, 0.12), (7.52, 0.0)], RED, at=(s * 1.45, 0, 1.25), sides=12, caps=False)
    m.box((-1.7, 7.15, 0.40), (1.7, 7.50, 0.72), TRIM, 0.12)

    ob = m.object()
    bake([ob], 1024, occlusion=1.5)
    # The engine bay is the 2 x 2 block under the hood.
    socket("slot_00", (0, -4.90, 0.95), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 7.6, 1.02), ob, aim=(0, 1, 0))


MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_AIRTAXI"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "tail panel and rear bumper", "position of slot_00 inside the hull"]})}
