"""Police Car. Side view from the 04POLICE blueprint, plan and nose from its
plate, width from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "police-car"
PAINT_, WHITE, TRIM, DARK, VISOR, LAMP, RED, BLUE = (f"{R}.{n}" for n in ("paint", "plate", "trim", "dark", "visor", "lamp.trim", "red.glow", "blue.glow"))
SEAMS = [("f", 2.15, 0.16, 1.55), ("f", -0.92, 0.16, 1.60), ("f", -3.0, 0.16, 1.60)]
WHITE_SEAMS = [("f", -4.45, 1.3, 2.0)]

# f, half width, floor, fender (x, z), hood edge (x, z), centre z
BODY = [
    (-6.55, 2.42, 0.55, 2.22, 1.86, 1.50, 1.44, 1.46),
    (-5.50, 2.58, 0.18, 2.28, 1.88, 1.50, 1.55, 1.58),
    (-3.80, 2.66, 0.08, 2.30, 1.74, 1.50, 1.60, 1.65),
    (0.00, 2.70, 0.06, 2.30, 1.64, 1.50, 1.60, 1.66),
    (2.50, 2.70, 0.06, 2.30, 1.66, 1.50, 1.58, 1.67),
    (4.50, 2.70, 0.10, 2.30, 1.66, 1.50, 1.48, 1.57),
    (5.95, 2.60, 0.34, 2.28, 1.62, 1.50, 1.30, 1.40),
]


def section(f, shrink=1.0, push=0.0):
    w, low, fx, fz, hx, hz, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.60, low), (w * 0.93, low + 0.05), (w, low + 0.28), (w, lerp(low, fz, 0.60)), (w * 0.985, fz - 0.16),
                   (fx + 0.10, fz), (fx - 0.22, fz - 0.02), (hx + 0.18, lerp(hz, fz, 0.30)), (hx, hz), (hx * 0.5, lerp(hz, c, 0.75)), (0, c)], 3)
    return ring([(x * shrink, f + push, 0.8 + (z - 0.8) * shrink) for x, z in half])


def build():
    finishes(R, "police", SEAMS, WHITE_SEAMS)
    m = Mesh("body")
    n = len(section(0))
    # White hood and rear deck between blue fenders.
    hull(m, section, -6.55, 5.95, 26, lambda i, j: WHITE if min(j, n - 1 - j) >= 27 and (i >= 20 or i <= 7) else PAINT_, lip=(0.97, 0.90), push=0.06)
    rail(m, [(0, f, z) for f, z in ((2.3, 1.67), (3.5, 1.65), (4.6, 1.57), (5.5, 1.46), (6.0, 1.36))], 0.04, 0.04, TRIM, 6)

    # White cabin.
    top = [(-3.95, 1.58), (-3.35, 2.02), (-2.70, 2.48), (-1.80, 2.82), (-0.70, 2.98), (0.20, 2.95), (0.85, 2.80), (1.35, 2.22), (1.82, 1.66)]
    stops = [-3.95, -3.80, -3.55, -3.30, -2.85, -2.62, -2.42, -2.05, -1.50, -0.98, -0.86, -0.74, 0.00, 0.50, 0.62, 0.78, 0.92, 1.02, 1.28, 1.50, 1.62, 1.72, 1.82]

    def glass(f, k):
        if k < 2:
            return PAINT_
        if 1.02 < f < 1.72:
            return VISOR if k >= 3 else TRIM
        if -3.55 < f < -2.85:
            return VISOR if k >= 4 else WHITE
        if (-2.42 < f < -0.98 or -0.74 < f < 0.50) and 3 <= k <= 4:
            return VISOR
        return TRIM if k == 2 and -3.55 < f < 1.72 else WHITE

    cabin(m, top, stops, 2.02, 1.30, 1.66, glass, power=4.4)

    # Roof beacons: a hooded lamp between a blue and a red ball.
    m.prism([(-0.80, 2.86), (0.80, 2.86), (0.80, 2.98), (0.40, 3.08), (-0.40, 3.08), (-0.80, 2.98)], 0.62, 1.10, WHITE, axis="y", bevel=0.03)
    m.lathe([(0.56, 0.22), (0.58, 0.27), (1.05, 0.25), (1.20, 0.12)], WHITE, at=(0, 0, 3.26), sides=16)
    m.lathe([(0.57, 0.20), (0.52, 0.0)], LAMP, at=(0, 0, 3.26), sides=14, caps=False, flow=-1)

    # V grille under the hood: black throat behind a chrome lattice.
    solid(m, [[(x, f - 0.22 * abs(x) / 1.6, z) for x, f, z in oval(0, f, 0.88, a, b, 28, power=0.35)] for f, a, b in ((5.2, 1.70, 0.36), (6.16, 1.62, 0.36), (6.18, 1.55, 0.30))], DARK)
    for s in (-1, 1):
        m.xf = Matrix.Translation((0, -6.24, 0.86)) @ Matrix.Rotation(s * 0.137, 4, "Z")
        for k in range(4):
            z = -0.24 + 0.165 * k
            m.box((0.0, -0.02, z - 0.018) if s > 0 else (-1.58, -0.02, z - 0.018), (1.58, 0.03, z + 0.018) if s > 0 else (0.0, 0.03, z + 0.018), TRIM, 0)
        for k in range(7):
            x = s * (0.10 + 0.235 * k)
            m.box((x - 0.016, -0.025, -0.28), (x + 0.016, 0.03, 0.28), TRIM, 0)
        m.xf = Matrix()

        egg(m, (s * 0.80, -0.86, 3.24), (0.18, 0.18, 0.18), RED if s > 0 else BLUE, 12, 8)
        m.tube([(s * 0.76, 0.86, 2.90), (s * 0.80, 0.86, 3.12)], 0.05, TRIM, 6)
        # Stacked lamps in the slanted end of the fender.
        shape = lambda f, k: [(s * 2.20 + x * k, f + 0.16 * (z - 1.15) - 0.10 * abs(x), z) for x, _, z in oval(0, 0, 1.17, 0.34 * k, 0.60 * k, 20, power=0.8)]
        solid(m, [shape(4.6, 0.85), shape(5.6, 0.98), shape(6.16, 1.0), shape(6.20, 0.93), shape(6.14, 0.88)], lambda i, j: PAINT_ if i < 2 else TRIM if i == 2 else PAINT_)
        for z, f in ((1.43, 6.22), (0.94, 6.14)):
            lamp(m, (s * 2.20, f + 0.04, z), 0.27, TRIM, LAMP, 0.16)
        # Bullet overriders and the risers under the lamps.
        m.lathe([(-5.7, 0.10), (-6.0, 0.26), (-6.5, 0.29), (-6.9, 0.17), (-7.15, 0.0)], TRIM, at=(s * 1.25, 0, 0.52), sides=14, caps=False)
        egg(m, (s * 2.36, 5.75, 0.52), (0.44, 0.80, 0.34), TRIM, 16, 10, s * 8)
        # White tube in the hollow behind the front fender.
        low = [(1.95, 0.30), (2.15, 0.16), (2.6, 0.12), (5.0, 0.16), (5.25, 0.24)]
        high = [(1.95, 0.62), (2.15, 0.88), (2.6, 1.04), (4.7, 1.06), (5.25, 0.98)]
        door(m, section, low, high, DARK, TRIM, s, 0.012)
        m.lathe([(-5.35, 0.21), (-5.33, 0.24), (-2.3, 0.24), (-2.05, 0.14)], WHITE, at=(s * 2.72, 0, 0.38), sides=14)
        # Spear along the flank.
        rail(m, [(s * (flank(section(f), 1.18) + 0.01), f, 1.18) for f in (5.0, 3.0, 1.0, -1.0, -3.0, -4.6)], 0.035, 0.045, TRIM, 6)
        spot(m, (s * 2.25, 3.95, 2.02), 0.15, TRIM, LAMP)
        m.lathe([(-4.17, 0.14), (-4.195, 0.14), (-4.20, 0.10)], TRIM, at=(s * 2.25, 0, 2.02), sides=12)
        m.tube([(s * 2.20, -1.95, 1.62), (s * 2.32, -1.95, 1.90)], 0.03, TRIM, 6)
        egg(m, (s * 2.33, 1.90, 1.98), (0.14, 0.07, 0.13), TRIM, 12, 6)
        # Tail: chrome fin end over the lamp.
        plate(m, [(-6.45, -0.75), (-6.70, 0.02), (-6.95, 0.02), (-6.75, -0.75)], 0.34, TRIM, (s * 2.24, 0, 1.86), 0, 0.05)
        m.lathe([(6.70, 0.15), (6.92, 0.13), (7.02, 0.0)], RED, at=(s * 2.24, 0, 1.40), sides=12, caps=False)
    # Bumpers.
    half = spline([(0, 6.76, 0.28), (0.9, 6.66, 0.28), (1.9, 6.44, 0.28), (2.55, 6.10, 0.28), (2.80, 5.6, 0.28), (2.76, 5.0, 0.28)], 3)
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.38, 0.23, TRIM, 10)
    half = [(0, -6.72, 0.36), (1.4, -6.70, 0.36), (2.4, -6.52, 0.36), (2.76, -6.0, 0.36), (2.76, -5.4, 0.36)]
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.20, 0.24, TRIM, 8)

    ob = m.object()
    bake([ob], 1024, occlusion=1.5)
    # The turret bay is the 2 x 2 block at the middle of the car: on the roof,
    # behind the beacons. The engine bay is the 2 x 2 block under the hood.
    socket("slot_00", (0, 1.95, curve(top, -1.95)[0]), ob, aim=(0, -1, 0))
    socket("slot_01", (0, -4.00, 0.80), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 6.7, 0.5), ob, aim=(0, 1, 0))


MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_POLICE_CAR"], "slots": {"slot_00": "weapon", "slot_01": "engine"}, "hidden": ["slot_01"],
    "inferred": ["underside", "tail panel and rear bumper", "position of slot_01 inside the hull", "turret on the roof behind the beacons"]})}
