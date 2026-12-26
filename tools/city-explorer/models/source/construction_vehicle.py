"""Construction Vehicle. Side view from the 12CONSTR blueprint, cab and bed
from its plate, widths and tail from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "construction-vehicle"
PAINT_, TRIM, DARK, VISOR, LAMP, RED = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "red.glow"))
SEAMS = [("f", 2.05, 0.5, 4.2), ("f", -2.9, 0.4, 3.4)]

# f, half width, floor, shoulder z, centre z
BODY = [
    (-0.75, 3.85, 0.45, 3.45, 3.86), (0.60, 3.88, 0.45, 3.45, 3.92), (1.50, 3.70, 0.45, 3.42, 3.88), (2.10, 3.36, 0.46, 3.20, 3.74),
    (2.80, 2.98, 0.48, 2.78, 3.30), (3.60, 2.74, 0.52, 2.30, 2.55), (4.80, 2.58, 0.58, 1.86, 1.96), (5.80, 2.42, 0.68, 1.62, 1.66), (6.60, 2.12, 0.86, 1.42, 1.44),
]


def body(f, shrink=1.0, push=0.0):
    w, low, sh, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.62, low), (w * 0.90, low + 0.06), (w * 0.99, low + 0.36), (w, lerp(low, sh, 0.60)), (w * 0.96, sh - 0.08), (w * 0.86, lerp(sh, c, 0.45)), (w * 0.68, lerp(sh, c, 0.85)), (w * 0.40, c), (0, c)], 3)
    return ring([(x * shrink, f + push, 1.4 + (z - 1.4) * shrink) for x, z in half])


def build():
    finishes(R, "works", SEAMS)
    m = Mesh("body")
    hull(m, body, -0.75, 6.60, 22, PAINT_, lip=(0.96, 0.88), push=0.08)

    # Open cargo bed: painted walls round a dark well.
    half = [(0, 0.45), (3.40, 0.45), (3.74, 0.60), (3.88, 0.95), (3.88, 3.10), (3.82, 3.26), (3.66, 3.30), (3.50, 3.26), (3.44, 3.10), (3.40, 1.15), (0, 1.15)]
    rows = [ring([(x, f, z) for x, z in half]) for f in (-0.70, -2.2, -3.8, -5.2, -6.40)]
    n = len(rows[0])
    solid(m, rows, lambda i, j: DARK if min(j, n - 1 - j) >= 9 else PAINT_, smooth=False)
    m.box((-3.46, 0.70, 1.0), (3.46, 0.78, 3.26), PAINT_, 0)
    m.box((-3.80, 6.18, 0.50), (3.80, 6.42, 3.18), PAINT_, 0.05)
    m.box((-3.40, 6.10, 1.10), (3.40, 6.20, 3.02), DARK, 0)
    m.tube([(-3.70, 6.30, 3.20), (3.70, 6.30, 3.20)], 0.13, PAINT_, 8)
    for s in (-1, 1):
        for f in (-2.4, -4.3):
            m.box((s * 3.42 - 0.08, -f - 0.10, 1.10), (s * 3.42 + 0.08, -f + 0.10, 3.14), PAINT_, 0.02)

    # Canopy bubble, with a dark seal where it meets the body.
    top = [(1.0, 3.40), (2.4, 3.52), (3.4, 3.42), (4.2, 3.26), (4.9, 2.98), (5.6, 2.52), (6.2, 1.98), (6.62, 1.45)]
    stops = [1.0, 1.6, 2.2, 2.7, 3.2, 3.7, 4.2, 4.7, 5.1, 5.5, 5.85, 6.15, 6.38, 6.53, 6.62]
    cabin(m, top, stops, 2.12, 1.0, 1.42, lambda f, k: DARK if k <= 2 else VISOR, power=2.7, round_=0.35)

    # Roof box with its hatch and rolled front edge.
    m.box((-0.95, -3.35, 3.30), (0.95, -2.20, 3.92), PAINT_, 0.12, taper=lambda p: (p.x, p.y, p.z - 0.10 * max(0, -p.y - 2.5)))
    m.lathe([(-0.90, 0.0), (-0.84, 0.14), (0.84, 0.14), (0.90, 0.0)], PAINT_, axis="x", at=(0, -3.48, 3.62), sides=10, caps=False)
    m.box((-0.40, -2.86, 3.84), (0.40, -2.36, 3.955), DARK, 0.03)

    # Warning lamp on a chrome plank, and the rack that leans back behind it.
    m.box((-3.05, -0.92, 3.86), (3.05, -0.22, 3.98), TRIM, 0.03)
    m.box((-2.5, -0.76, 3.96), (2.5, -0.38, 4.10), DARK, 0.03)
    lightbar(m, (0, 0.57, 4.30), 2.55, 0.25, f"{R}.amber.glow", TRIM)
    foot, head = (-0.72, 3.36), (-1.45, 4.36)
    for k in range(6):
        x = lerp(-3.40, 3.40, k / 5)
        m.tube([(x, -foot[0], foot[1]), (x, -head[0], head[1])], 0.07, TRIM, 6)
    for f, z in (foot, head):
        m.tube([(-3.46, -f, z), (3.46, -f, z)], 0.08, TRIM, 6)

    # Nose: small jet intake and a curved bumper with two clamps.
    solid(m, [oval(0, f, z, a, b, 22) for f, a, b, z in ((5.5, 0.70, 0.40, 1.30), (6.4, 0.90, 0.60, 1.30), (6.8, 0.92, 0.64, 1.30))], TRIM)
    fan(m, (0, 7.40, 1.30), 0.60, TRIM, DARK, deep=0.55, blades=6, squash=(1.42, 1), rim=0.16)
    solid(m, [oval(0, f, 1.02, a, b, 20, power=0.5) for f, a, b in ((5.9, 1.95, 0.30), (6.80, 1.85, 0.30), (6.84, 1.70, 0.22))], DARK)
    half = spline([(0, 7.52, 0.72), (0.9, 7.48, 0.72), (1.75, 7.26, 0.72), (2.40, 6.84, 0.74), (2.78, 6.25, 0.80), (2.92, 5.70, 0.88)], 3)
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.22, 0.30, TRIM, 12)
    m.tube([(-1.8, -6.75, 1.12), (0, -6.95, 1.05), (1.8, -6.75, 1.12)], 0.09, TRIM, 6)

    for s in (-1, 1):
        # Bumper clamp and its lamp.
        m.box((s * 1.52 - 0.24, -7.66, 0.36), (s * 1.52 + 0.24, -6.85, 1.14), TRIM, 0.10)
        m.box((s * 1.52 - 0.17, -7.55, 1.10), (s * 1.52 + 0.17, -6.30, 1.30), TRIM, 0.07)
        m.lathe([(-7.64, 0.17), (-7.74, 0.15), (-7.76, 0.0)], LAMP, at=(s * 1.52, 0, 0.72), sides=12, caps=False, flow=-1)
        spot(m, (s * 1.90, 3.25, 3.42), 0.19, TRIM, LAMP, stem=0.90)
        m.lathe([(-3.53, 0.18), (-3.56, 0.18), (-3.57, 0.13)], TRIM, at=(s * 1.90, 0, 3.42), sides=12)

        # Side pod: a deep rounded nose that sweeps up to a pointed tail.
        rows = [oval(s * x, f, z, a, b, 22, power=0.9) for f, x, z, a, b in (
            (0.30, 4.42, 1.40, 0.10, 0.16), (0.14, 4.44, 1.42, 0.42, 0.66), (-0.30, 4.48, 1.46, 0.68, 1.02), (-1.00, 4.54, 1.54, 0.86, 1.24), (-2.00, 4.60, 1.72, 0.94, 1.22),
            (-3.20, 4.62, 1.98, 0.92, 1.02), (-4.50, 4.62, 2.25, 0.84, 0.80), (-5.80, 4.60, 2.46, 0.72, 0.60), (-6.90, 4.58, 2.60, 0.52, 0.42), (-7.55, 4.56, 2.68, 0.28, 0.24), (-7.80, 4.55, 2.71, 0.06, 0.06))]
        solid(m, rows, PAINT_)
        # Chrome belly under the pod, crossed by four hoops.
        shoe = []
        for f, x, z, a, b in ((-1.7, 4.86, 1.02, 0.18, 0.22), (-2.4, 4.96, 1.20, 0.42, 0.52), (-3.4, 4.98, 1.52, 0.48, 0.58), (-4.7, 4.96, 1.82, 0.46, 0.52), (-5.9, 4.92, 2.08, 0.38, 0.42), (-6.9, 4.84, 2.32, 0.24, 0.26), (-7.35, 4.80, 2.42, 0.06, 0.08)):
            shoe.append(oval(s * x, f, z, a, b, 14))
        solid(m, shoe, TRIM)
        for f in (-3.55, -4.35, -5.15, -5.95):
            x, z, a, b = curve([(-7.35, 4.80, 2.42, 0.10, 0.10), (-5.9, 4.92, 2.08, 0.38, 0.42), (-4.7, 4.96, 1.82, 0.46, 0.52), (-3.4, 4.98, 1.52, 0.48, 0.58)], f)
            m.tube([(s * (x + (a + 0.03) * cos(t)), -f, z + (b + 0.03) * sin(t)) for t in (lerp(-2.0, 0.9, i / 8) for i in range(9))], 0.055, DARK, 5)
        # Fin between pod and bed with a chrome trailing edge.
        plate(m, [(-3.70, 0.0), (-6.62, 0.86), (-6.92, 0.86), (-6.75, -0.9), (-3.70, -0.9)], 0.16, PAINT_, (s * 3.98, 0, 3.12), s * 6, 0.05)
        plate(m, [(-6.86, 0.92), (-7.14, 0.92), (-6.98, -1.0), (-6.70, -1.0)], 0.22, TRIM, (s * 3.98, 0, 3.12), s * 6, 0.05)
        # Rear frame, bumper horns and tail lamps.
        m.box((s * 3.72 - 0.16, 6.36, 0.20), (s * 3.72 + 0.16, 6.60, 3.02), TRIM, 0.05)
        m.box((s * 2.5 - 0.14, 6.40, 0.30), (s * 2.5 + 0.14, 7.30, 0.62), TRIM, 0.05)
        m.lathe([(7.42, 0.21), (7.54, 0.20), (7.56, 0.16)], TRIM, at=(s * 3.05, 0, 0.55), sides=12)
        m.lathe([(7.52, 0.17), (7.66, 0.15), (7.72, 0.0)], RED, at=(s * 3.05, 0, 0.55), sides=12)
        m.lathe([(6.58, 0.17), (6.68, 0.15), (6.74, 0.0)], RED, at=(s * 3.72, 0, 2.62), sides=12, caps=False)
    # Tail bumper: a deep chrome channel with a rolled lip above and below.
    m.box((-4.05, 7.20, 0.22), (4.05, 7.46, 0.92), TRIM, 0.08)
    for z in (0.16, 0.98):
        half = [(0, -7.52, z), (2.6, -7.52, z), (3.8, -7.42, z), (4.20, -7.05, z), (4.24, -6.50, z)]
        rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.20, 0.13, TRIM, 8)

    ob = m.object()
    bake([ob], 1024, occlusion=1.5)
    # The engine bay is the 2 x 2 block at the front of the layout.
    socket("slot_00", (0, -5.10, 1.05), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 7.5, 0.8), ob, aim=(0, 1, 0))


# General modules sit inside the body and have no mount.
MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_CONSTRUCTION_VEHICLE"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "tailgate and shape of the rear bumper", "floor of the cargo bed", "position of slot_00 inside the hull"]})}
