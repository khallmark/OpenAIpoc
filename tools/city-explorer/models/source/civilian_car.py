"""Civilian Car. Side view from the 01CIVIL blueprint, plan from its plate and
the city sprites, tail from the DOS intro."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "civilian-car"
PAINT_, TRIM, DARK, VISOR, LAMP, RED = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "red.glow"))
SEAMS = [("f", 0.62, 0.16, 1.40), ("f", -2.02, 0.16, 1.40), ("x", 1.62, 2.5, 5.0, 0.9), ("f", 2.46, 1.05, 2.0)]

# The sprites are narrower than the perspective of the plate suggests.
WIDTH = 0.93

# f, half width, floor, fender (x, z), valley (x, z), centre z, prow
BODY = [
    (-5.80, 2.25, 0.30, 2.02, 0.98, 1.35, 0.76, 0.72, 0.0),
    (-5.20, 2.42, 0.18, 2.12, 1.14, 1.40, 0.98, 0.98, 0.0),
    (-4.20, 2.58, 0.12, 2.18, 1.30, 1.40, 1.23, 1.24, 0.0),
    (-3.00, 2.66, 0.10, 2.20, 1.42, 1.35, 1.42, 1.45, 0.0),
    (-1.00, 2.70, 0.10, 2.22, 1.42, 1.30, 1.47, 1.52, 0.0),
    (1.00, 2.70, 0.10, 2.20, 1.50, 1.30, 1.47, 1.54, 0.0),
    (2.40, 2.70, 0.10, 2.16, 1.66, 1.25, 1.36, 1.50, 0.0),
    (3.80, 2.70, 0.12, 2.12, 1.78, 1.20, 1.12, 1.30, 0.05),
    (4.90, 2.66, 0.18, 2.10, 1.78, 1.15, 0.88, 1.02, 0.18),
    (5.55, 2.56, 0.26, 2.08, 1.70, 1.10, 0.68, 0.76, 0.40),
]


def section(f, inset=0.0, push=0.0):
    w, low, fx, fz, vx, vz, c, prow = curve(BODY, f)
    half = spline([(0, low), (w * 0.55, low), (w * 0.90, low + 0.06), (w, low + 0.34), (w * 0.985, lerp(low, fz, 0.62)),
                   (fx + 0.30, fz - 0.17), (fx, fz), (fx - 0.34, lerp(vz, fz, 0.72)), (vx, vz), (vx * 0.5, lerp(vz, c, 0.8)), (0, c)], 3)
    flat = ring(half)
    if inset:
        # The end lips step in along the skin. Shrinking the outline towards
        # its middle would carry the inner flank of each fender out over the
        # valley beside it, as a flap that shows its inside.
        n, turn = len(flat), 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:] + flat[:1])) > 0 else -1
        along = [(Vector(flat[(i + 1) % n]) - Vector(flat[i - 1])).normalized() for i in range(n)]
        flat = [(x - turn * t.y * inset, z + turn * t.x * inset) for (x, z), t in zip(flat, along)]
    out = []
    for x, z in flat:
        # The hood runs on past the fenders to a pointed nose.
        reach = prow * max(0, 1 - (x / 2.0) ** 2) - 0.25 * prow * smoothstep(2.1, 2.7, abs(x))
        out.append((x, f + reach + push, z))
    return out


def build():
    finishes(R, "civilian", SEAMS)
    m = Mesh("body")
    # One skin from tail to nose, closed by a rounded lip at each end.
    rows = [section(-5.80, 0.14, -0.10), section(-5.80, 0.05, -0.06)]
    rows += [section(lerp(-5.80, 5.55, k / 30)) for k in range(31)]
    rows += [section(5.55, 0.05, 0.10), section(5.55, 0.14, 0.14)]
    solid(m, rows, PAINT_)

    # Greenhouse: windscreen, side glass and back light in one curved shell.
    top = [(-3.45, 1.40), (-2.90, 1.74), (-2.20, 2.08), (-1.40, 2.31), (-0.50, 2.38), (0.30, 2.33), (0.70, 2.24), (1.30, 1.98), (1.90, 1.62), (2.20, 1.42)]
    stops = [-3.45, -3.30, -3.05, -2.72, -2.36, -2.28, -1.90, -1.56, -1.48, -0.90, -0.30, 0.20, 0.42, 0.56, 0.68, 1.00, 1.35, 1.65, 1.90, 2.08, 2.20]
    rows = []
    for f in stops:
        z, = curve(top, f)
        u = (f + 0.62) / 2.84
        w = 2.08 * max(0.02, 1 - abs(u) ** 2.8) ** (1 / 2.8)
        base, waist = 1.25, min(1.44, z - 0.02)
        h = z - waist
        half = [(0, base), (w, base), (w, waist), (w * 0.965, waist + 0.05 * h), (w * 0.90, waist + 0.45 * h), (w * 0.80, waist + 0.76 * h), (w * 0.76, waist + 0.82 * h), (w * 0.58, waist + 0.95 * h), (w * 0.30, z - 0.01 * h), (0, z)]
        rows.append(ring([(x, f, y) for x, y in half]))
    n = len(rows[0])

    def glass(i, j):
        f, k = (stops[i] + stops[i + 1]) / 2, min(j, n - 1 - j)
        if 0.56 < f < 0.68 or -2.36 < f < -2.28:
            return TRIM if k >= 2 else PAINT_
        if f > 0.68 or f < -2.36:
            return VISOR if k >= 3 else TRIM if k == 2 else PAINT_
        if -1.48 < f < 0.42 and 3 <= k <= 4:
            return VISOR
        return TRIM if k == 2 else PAINT_

    solid(m, rows, glass)

    for s in (-1, 1):
        # Tail fin with a chrome trailing edge and a bullet lamp.
        plate(m, [(-2.5, -0.1), (-3.6, 0.06), (-4.5, 0.22), (-5.2, 0.42), (-5.72, 0.62), (-5.52, 0.10), (-5.50, -0.15), (-5.60, -0.35), (-3.0, -0.35)], 0.20, PAINT_, (s * 2.08, 0, 1.36), s * 9, 0.05)
        plate(m, [(-5.62, 0.60), (-6.32, 0.72), (-5.98, 0.32), (-5.78, -0.08), (-5.88, -0.50), (-5.55, -0.50), (-5.44, -0.08)], 0.24, TRIM, (s * 2.08, 0, 1.36), s * 9, 0.05)
        m.lathe([(5.55, 0.17), (5.90, 0.17), (6.02, 0.12), (6.20, 0.0)], RED, at=(s * 2.08, 0, 1.17), sides=12)
        # Rear skirt: a long scoop that swells out of the door.
        rows = []
        for f, a, h in [(-5.72, 0.20, 0.30), (-5.4, 0.34, 0.56), (-4.4, 0.42, 0.86), (-3.0, 0.44, 1.02), (-1.7, 0.42, 1.06), (-1.35, 0.38, 1.02), (-1.18, 0.28, 0.86), (-1.16, 0.22, 0.76)]:
            rows.append(oval(s * 2.46, f, 0.10 + h / 2, a, h / 2, 18, power=0.8))
        solid(m, rows, lambda i, j: TRIM if i == 5 else DARK if i == 6 else PAINT_)
        # Hooded headlamp under the fender tip.
        rows = [[(x, f - 0.85 * (z0 + b - z) * smoothstep(3, 5.6, f), z) for x, f, z in oval(s * x0, f, z0, a, b, 20, power=0.75)] for f, x0, z0, a, b in
                [(2.6, 2.14, 1.42, 0.26, 0.24), (3.9, 2.10, 1.43, 0.42, 0.37), (5.2, 2.07, 1.37, 0.55, 0.42), (6.00, 2.06, 1.33, 0.56, 0.39), (6.02, 2.06, 1.33, 0.53, 0.36), (5.97, 2.06, 1.33, 0.48, 0.31), (5.80, 2.06, 1.33, 0.46, 0.29)]]
        solid(m, rows, lambda i, j: PAINT_ if i < 3 else TRIM if i < 5 else VISOR)
        egg(m, (s * 2.06, 5.50, 1.30), (0.40, 0.14, 0.26), LAMP, 14, 8)
        # Chrome crease on the fender.
        rail(m, [(s * x, f, z) for x, f, z in ((2.18, 1.9, 1.61), (2.14, 3.1, 1.75), (2.11, 4.4, 1.81), (2.09, 5.4, 1.74))], 0.045, 0.03, TRIM, 6)
        # Bumper bullets.
        m.lathe([(-5.70, 0.24), (-6.02, 0.22), (-6.05, 0.17)], TRIM, at=(s * 1.18, 0, 0.55), sides=14)
        m.lathe([(-6.04, 0.17), (-6.38, 0.0)], DARK, at=(s * 1.18, 0, 0.55), sides=14)
        # V badge on the nose.
        rail(m, [(0, 5.52, 0.93), (s * 0.20, 5.28, 1.02), (s * 0.42, 5.02, 1.08)], 0.05, 0.04, TRIM, 6)
        # Tail bumper.
        m.box((s * 1.85 - 0.62, 5.62, 0.06), (s * 1.85 + 0.62, 6.22, 0.66), TRIM, 0.14)
    # Front bumper: two bows that meet under the nose, wrapped round the sides.
    for z, a, b in ((0.42, 0.20, 0.17), (0.20, 0.17, 0.13)):
        half = [(0, 5.86, z + 0.10), (0.55, 5.82, z + 0.08), (1.18, 5.90, z), (1.85, 5.76, z - 0.02), (2.42, 5.36, z), (2.70, 4.75, z + 0.04), (2.72, 4.1, z + 0.06)]
        path = spline(half, 3)
        rail(m, [(-x, f, h) for x, f, h in reversed(path[1:])] + path, a, b, TRIM, 8)
    rail(m, [(-1.6, -5.95, 0.36), (0, -6.02, 0.36), (1.6, -5.95, 0.36)], 0.14, 0.20, TRIM, 8)

    for v in m.verts:
        v.x *= WIDTH
    ob = m.object()
    bake([ob], 1024, occlusion=1.5)
    # The engine bay is the 2 x 3 block under the hood.
    socket("slot_00", (0, -3.55, 0.75), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 6.0, 0.40), ob, aim=(0, 1, 0))


MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_CIVILIAN_CAR"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "tail panel between the fins", "position of slot_00 inside the hull"]})}
