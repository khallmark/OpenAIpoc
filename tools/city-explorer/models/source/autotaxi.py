"""Autotaxi. Side view from the 08TAXI1 blueprint, plan and nose from its
plate, width from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "autotaxi"
PAINT_, TRIM, DARK, VISOR, LAMP, CHECK, SIGN, RED = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "check.plate", "sign.plate", "red.glow"))
SEAMS = [("f", 4.35, 1.2, 1.95), ("x", 1.62, 2.3, 5.4, 1.0), ("f", 2.35, 1.5, 2.0), ("f", -0.50, 1.55, 1.95), ("x", 1.55, -5.6, -3.7, 1.0)]

# f, half width, floor, fender (x, z), valley (x, z), centre z
BODY = [
    (-5.90, 2.30, 0.34, 1.90, 1.22, 1.20, 1.02, 1.04),
    (-5.20, 2.54, 0.16, 2.02, 1.58, 1.25, 1.36, 1.42),
    (-3.60, 2.70, 0.10, 2.10, 1.80, 1.30, 1.72, 1.77),
    (0.00, 2.76, 0.08, 2.15, 1.82, 1.40, 1.80, 1.86),
    (2.20, 2.76, 0.08, 2.15, 1.80, 1.35, 1.73, 1.87),
    (4.20, 2.74, 0.10, 2.12, 1.72, 1.30, 1.42, 1.72),
    (5.30, 2.62, 0.16, 2.08, 1.56, 1.25, 1.10, 1.45),
    (5.90, 2.44, 0.28, 2.02, 1.32, 1.20, 0.86, 1.14),
]


def section(f, shrink=1.0, push=0.0):
    w, low, fx, fz, vx, vz, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.60, low), (w * 0.90, low + 0.07), (w * 0.985, low + 0.36), (w, lerp(low, fz, 0.60)),
                   (fx + 0.36, fz - 0.20), (fx, fz), (fx - 0.34, lerp(vz, fz, 0.68)), (vx, vz), (vx * 0.55, lerp(vz, c, 0.72)), (0, c)], 3)
    return ring([(x * shrink, f + push, 0.75 + (z - 0.75) * shrink) for x, z in half])


def build():
    finishes(R, "autotaxi", SEAMS)
    m = Mesh("body")
    hull(m, section, -5.90, 5.90, 30, PAINT_, lip=(0.95, 0.84))

    # Upright cabin with a split windscreen.
    top = [(-3.70, 1.72), (-3.10, 2.18), (-2.40, 2.62), (-1.40, 2.96), (-0.20, 3.10), (0.80, 3.06), (1.30, 2.92), (1.80, 2.34), (2.25, 1.80)]
    stops = [-3.70, -3.55, -3.30, -3.05, -2.55, -2.30, -2.10, -1.80, -1.20, -0.66, -0.52, -0.38, 0.30, 0.95, 1.02, 1.20, 1.34, 1.44, 1.70, 1.92, 2.05, 2.15, 2.25]

    def glass(f, k):
        if k < 2:
            return PAINT_
        if 1.44 < f < 2.15:
            return VISOR if k >= 3 or f < 2.05 else TRIM
        if -3.30 < f < -2.55:
            return VISOR if k >= 4 else PAINT_
        if (-2.10 < f < -0.66 or -0.38 < f < 0.95) and 3 <= k <= 4:
            return VISOR
        return TRIM if k == 2 and -3.3 < f < 2.15 else PAINT_

    cabin(m, top, stops, 2.02, 1.50, 1.86, glass, power=4.2)
    m.tube([(0, -f, curve(top, f)[0] + 0.02) for f in (1.46, 1.62, 1.80, 1.98, 2.14)], 0.035, TRIM, 6)

    # TAXI sign between two lamps on a chrome foot.
    m.box((-0.72, -0.02, 3.04), (0.72, 0.36, 3.16), TRIM, 0.04)
    outline = [(-0.46, 3.14), (0.46, 3.14), (0.46, 3.40), (0.34, 3.56), (0.14, 3.64), (-0.14, 3.64), (-0.34, 3.56), (-0.46, 3.40)]
    m.prism(outline, 0.04, 0.30, SIGN, axis="y", bevel=0.03)
    text(m, "TAXI", (0, -0.04, 3.23), 0.24, DARK, 0.03)

    # Bullet nose: a deep chrome dish with a cone in the middle.
    c = (0, 0, 0.80)
    m.lathe([(-5.2, 0.55, PAINT_), (-5.9, 0.70, PAINT_), (-6.12, 0.74), (-6.36, 0.71), (-6.38, 0.63), (-6.22, 0.54), (-6.12, 0.32), (-6.10, 0.0)], TRIM, at=c, sides=24, caps=False, flow=-1)
    m.lathe([(-6.08, 0.24), (-6.2, 0.19), (-6.50, 0.0)], TRIM, at=c, sides=14, caps=False)
    # Open mouth below the hood lip.
    solid(m, [oval(0, f, 0.42, a, b, 20, power=0.7) for f, a, b in ((5.2, 1.7, 0.26), (6.02, 1.62, 0.26), (6.04, 1.55, 0.20))], DARK)
    # Moustache bar, stacked corner ribs and the waved bumper.
    path = lambda z, o: spline([(0, 6.16 + o, z + 0.10), (0.75, 6.14 + o, z + 0.05), (1.45, 6.10 + o, z), (2.10, 6.16 + o, z - 0.06), (2.62, 5.72 + o, z - 0.02), (2.84, 4.95, z + 0.02)], 3)
    half = path(0.12, 0.14)
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.27, 0.17, TRIM, 8)

    for s in (-1, 1):
        # Stop at the rim so the bar does not cross the recessed dish.
        rail(m, [(s * 0.66, 6.16, 0.72)] + [(s * x, f, h) for x, f, h in path(0.66, 0.02)[3:]], 0.12, 0.10, TRIM, 8)
        for k in range(4):
            rail(m, [(s * x, f, 0.24 + k * 0.105) for x, f in ((1.40, 5.98), (1.52, 6.12), (2.10, 6.16), (2.60, 5.76), (2.80, 5.05))], 0.10, 0.045, TRIM, 6)
        # Round lamp in the end of the fender.
        rows = [oval(s * x, f, z, a, a, 20) for f, x, z, a in ((4.3, 2.12, 1.24, 0.34), (5.2, 2.08, 1.14, 0.50), (5.9, 2.05, 1.06, 0.54), (6.10, 2.05, 1.04, 0.52))]
        solid(m, rows, PAINT_)
        lamp(m, (s * 2.05, 6.16, 1.04), 0.50, TRIM, LAMP, 0.12)
        # Checkered door in a chrome frame.
        low = [(-2.80, 0.62), (-2.45, 0.36), (-1.70, 0.24), (3.75, 0.20), (4.05, 0.36)]
        high = [(-2.80, 0.98), (-2.45, 1.24), (-1.60, 1.42), (0.80, 1.50), (2.40, 1.42), (3.80, 1.22), (4.05, 1.08)]
        door(m, section, low, high, CHECK, TRIM, s)
        # Chrome sill that flares out at the tail.
        rail(m, [(s * (flank(section(f), 0.45) + 0.03), f, 0.14) for f in (4.8, 3.4, 1.5, -0.5, -2.5, -4.0, -5.0, -5.6, -5.95)], 0.17, 0.13, TRIM, 8)
        # Low tail fin and lamp.
        plate(m, [(-3.7, -0.20), (-4.5, 0.02), (-5.0, 0.12), (-5.4, 0.06), (-5.85, -0.30), (-5.9, -0.7), (-4.2, -0.7)], 0.24, PAINT_, (s * 2.10, 0, 2.00), s * 6, 0.09)
        m.lathe([(5.55, 0.12), (5.95, 0.12), (6.0, 0.10)], TRIM, at=(s * 2.14, 0, 1.40), sides=12)
        m.lathe([(5.98, 0.09), (6.14, 0.0)], RED, at=(s * 2.14, 0, 1.40), sides=12, caps=False)
        # Door mirror.
        m.tube([(s * 2.18, -2.75, 1.76), (s * 2.24, -2.75, 2.08)], 0.03, TRIM, 6)
        egg(m, (s * 2.25, 2.70, 2.16), (0.13, 0.07, 0.14), TRIM, 12, 6)
        # Winged badge.
        m.prism([(0, -5.45), (s * 0.12, -5.20), (s * 0.44, -4.75), (s * 0.14, -4.90), (0, -4.15)], 1.40, 1.72, TRIM, axis="z", bevel=0.02)
    m.box((-1.9, 5.72, 0.12), (1.9, 6.22, 0.38), TRIM, 0.10)

    ob = m.object()
    bake([ob], 1024, occlusion=1.5)
    # The engine bay is the 2 x 2 block under the hood.
    socket("slot_00", (0, -4.00, 0.80), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 6.1, 0.5), ob, aim=(0, 1, 0))


MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_AUTOTAXI"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "tail panel and rear bumper", "position of slot_00 inside the hull"]})}
