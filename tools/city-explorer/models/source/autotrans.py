"""Autotrans. Side view from the 10TRANS1 blueprint, cab from its plate,
widths from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "autotrans"
PAINT_, TRIM, DARK, VISOR, LAMP, RED = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "red.glow"))
SEAMS = [("f", -0.9, 2.5, 3.98), ("f", -3.4, 2.5, 3.98), ("f", 5.75, 1.72, 2.2), ("x", 1.35, 5.75, 7.4, 1.2)]

# f, half width, floor, shoulder z, top z
CAB = [(1.6, 2.50, 0.20, 1.80, 1.98), (4.0, 2.56, 0.20, 1.72, 1.94), (5.8, 2.56, 0.22, 1.62, 1.86), (6.8, 2.50, 0.30, 1.52, 1.74), (7.15, 2.40, 0.42, 1.34, 1.52)]


def cab(f, shrink=1.0, push=0.0):
    w, low, sh, c = curve(CAB, f)
    half = spline([(0, low), (w * 0.60, low), (w * 0.92, low + 0.04), (w, low + 0.28), (w, lerp(low, sh, 0.62)), (w * 0.98, sh - 0.10), (w * 0.90, sh + 0.04), (w * 0.62, lerp(sh, c, 0.42)), (w * 0.44, lerp(sh, c, 0.80)), (0, c)], 3)
    return ring([(x * shrink, f + push, 0.9 + (z - 0.9) * shrink) for x, z in half])


def build():
    finishes(R, "autotrans", SEAMS)
    m = Mesh("body")
    hull(m, cab, 1.6, 7.15, 16, PAINT_, lip=(0.96, 0.86), push=0.07)

    # Cargo box: slanted front wall, bevelled edges.
    half = [(0, 0.02), (2.70, 0.02), (2.92, 0.16), (2.98, 0.45), (2.97, 1.25), (2.96, 1.8), (2.78, 3.62), (2.68, 3.88), (2.44, 4.0), (0, 4.0)]
    front = lambda z: 3.55 - 0.70 * max(0, z - 1.3)
    back = lambda z: -6.38 + 0.27 * max(0, z - 1.2)
    rows = []
    for t, k in ((0, 0.95), (0.012, 1), (0.25, 1), (0.5, 1), (0.75, 1), (0.988, 1), (1, 0.95)):
        rows.append(ring([(x * k, lerp(front(z), back(z), t), 2 + (z - 2) * k) for x, z in half]))
    # Close both ends along level lines: the walls are bent.
    rows = [[(0, f, z) for x, f, z in rows[0]], *rows, [(0, f, z) for x, f, z in rows[-1]]]
    solid(m, rows, PAINT_, smooth=False)

    # Rounded cab roof running into the box, with a wide windscreen.
    top = [(-2.8, 1.9), (-1.0, 3.40), (1.2, 3.54), (2.4, 3.46), (3.4, 3.22), (4.4, 2.78), (5.2, 2.26), (5.75, 1.80)]
    stops = [-2.8, -1.0, 0.6, 1.6, 2.3, 2.75, 2.9, 3.3, 3.55, 3.75, 4.1, 4.5, 4.9, 5.2, 5.45, 5.6, 5.70, 5.75]

    def glass(f, k):
        if f < 2.9 or k < 2:
            return PAINT_
        if k == 2:
            return TRIM
        return VISOR if f > 3.3 else PAINT_

    cabin(m, top, stops, 2.36, 1.30, 1.90, glass, power=2.9)
    # Chrome frame along the brow, on the section of the roof at f = 3.3.
    z, = curve(top, 3.3)
    w = 2.36 * (1 - abs((3.3 - 1.475) / 4.275) ** 2.9) ** (1 / 2.9)
    prof = [(1.0, 0.0), (0.965, 0.05), (0.90, 0.45), (0.80, 0.76), (0.76, 0.82), (0.58, 0.95), (0.30, 0.99), (0, 1)]
    m.tube([(side * w * a, -3.3, 1.9 + (z - 1.9) * b + 0.01) for side, line in ((-1, prof), (1, prof[-2::-1])) for a, b in line], 0.055, TRIM, 6)

    # Grille mouth in the hood.
    rows = [oval(0, f, 1.26, a, b, 24, power=0.75) for f, a, b in ((5.9, 0.90, 0.36), (7.05, 0.98, 0.40), (7.34, 0.94, 0.37), (7.36, 0.84, 0.29), (7.22, 0.80, 0.26))]
    solid(m, rows, lambda i, j: PAINT_ if i < 3 else DARK)
    for k in range(9):
        x = (k - 4) * 0.175
        h = 0.27 * math.sqrt(max(0.1, 1 - (x / 0.84) ** 2))
        m.box((x - 0.028, -7.35, 1.26 - h), (x + 0.028, -7.20, 1.26 + h), PAINT_, 0)

    # Waved double bumper with a lattice in the middle.
    line = lambda z, o: spline([(0, 7.52 + o, z), (0.7, 7.50 + o, z), (1.4, 7.44 + o, z + 0.02), (1.95, 7.50 + o, z - 0.05), (2.42, 7.36 + o, z - 0.06), (2.74, 6.85 + o * 0.5, z), (2.74, 6.2, z + 0.02)], 3)
    for z, o, a, b in ((0.80, 0.0, 0.14, 0.08), (0.36, 0.05, 0.16, 0.10), (0.16, -0.02, 0.22, 0.15)):
        half = line(z, o)
        rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, a, b, TRIM, 8)
    solid(m, [oval(0, f, 0.56, a, b, 20, power=0.4) for f, a, b in ((6.9, 1.60, 0.26), (7.38, 1.42, 0.24), (7.40, 1.36, 0.20))], DARK)
    for k in range(13):
        x = (k - 6) * 0.205
        m.box((x - 0.014, -7.50, 0.36), (x + 0.014, -7.46, 0.78), TRIM, 0)
    for z in (0.50, 0.64):
        m.box((-1.30, -7.50, z - 0.014), (1.30, -7.46, z + 0.014), TRIM, 0)

    for s in (-1, 1):
        for x in (1.42, 2.02):
            lamp(m, (s * x, 7.26, 1.24), 0.285, TRIM, LAMP, 0.2)
        # Bumper bullet.
        m.lathe([(-6.9, 0.20), (-7.52, 0.22), (-7.60, 0.17)], TRIM, at=(s * 1.92, 0, 0.56), sides=14)
        m.lathe([(-7.58, 0.15), (-7.82, 0.0)], DARK, at=(s * 1.92, 0, 0.56), sides=14, caps=False)
        # Step rail beside the cab.
        x = s * 2.92
        for z in (0.72, 1.36):
            m.tube([(s * 2.50, -5.55, z), (x, -5.40, z), (x, -3.30, z), (s * 2.60, -3.15, z)], 0.055, TRIM, 6)
        for f in (5.38, 4.35, 3.32):
            m.tube([(x, -f, 0.72), (x, -f, 1.36)], 0.045, TRIM, 6)

        # Long side blister with a chrome lip in front and a slanted chrome tail.
        rows = []
        for f, a, h in ((3.25, 0.12, 0.35), (3.12, 0.45, 0.75), (2.70, 0.78, 1.02), (1.90, 0.98, 1.17), (0.0, 1.06, 1.20), (-2.5, 1.08, 1.17), (-5.0, 1.05, 1.12), (-6.55, 1.0, 1.08)):
            rows.append([(x, f - (0.34 * (z - 1.2) if f < -6 else 0), z) for x, f, z in oval(s * 3.10, f, 1.22, a, h, 24, power=0.72)])
        for f, k in ((-6.95, 1.03), (-7.20, 1.0), (-7.22, 0.90), (-7.10, 0.86)):
            rows.append([(x, f - 0.34 * (z - 1.2), z) for x, f, z in oval(s * 3.10, f, 1.22, 1.0 * k, 1.08 * k, 24, power=0.72)])
        solid(m, rows, lambda i, j: PAINT_ if i < 7 else TRIM if i < 10 else DARK)
        arc = [(x, -(2.72 - 0.1 * abs(z - 1.2)), z) for x, _, z in oval(s * 3.10, 0, 1.22, 0.82, 1.05, 24, power=0.72)]
        arc = [p for p in arc[-5:] + arc[:13]] if s > 0 else [p for p in arc[:18]]
        m.tube(arc, 0.055, TRIM, 6)
        for z in (1.95, 0.50):
            m.lathe([(7.0 + 0.34 * (z - 1.2), 0.16), (7.26 + 0.34 * (z - 1.2), 0.15), (7.34 + 0.34 * (z - 1.2), 0.0)], RED, at=(s * 3.10, 0, z), sides=12, caps=False)
    # Rear doors in shadow, and the bumper.
    m.box((-2.2, 6.10, 0.55), (2.2, 6.42, 2.95), DARK, 0.05, taper=lambda p: (p.x, p.y - 0.27 * max(0, p.z - 1.2), p.z))
    for s in (-1, 1):
        m.box((min(s * 0.05, s * 2.05), 6.2, 0.68), (max(s * 0.05, s * 2.05), 6.50, 2.82), PAINT_, 0.06, taper=lambda p: (p.x, p.y - 0.27 * max(0, p.z - 1.2), p.z))
        m.box((s * 0.25 - 0.05, 6.40, 1.45), (s * 0.25 + 0.05, 6.52, 1.95), TRIM, 0.02, taper=lambda p: (p.x, p.y - 0.10, p.z))
    m.box((-2.3, 6.35, 0.05), (2.3, 6.95, 0.40), TRIM, 0.10)

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # The engine bay is the 2 x 2 block between the cab and the cargo.
    socket("slot_00", (0, -2.60, 1.0), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 7.2, 0.5), ob, aim=(0, 1, 0))


# General modules (slots 1 to 16) sit inside the box and have no mount.
MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_AUTOTRANS"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "rear doors and bumper", "position of slot_00 inside the hull"]})}
