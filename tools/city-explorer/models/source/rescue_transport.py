"""Rescue Transport. Side view from the 11RESCUE blueprint, nose and cab from
its plate, widths and tail from the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "rescue-transport"
PAINT_, TRIM, DARK, VISOR, LAMP, RED, BLUE, STRIPE, GLASS = (f"{R}.{n}" for n in ("paint", "trim", "dark", "visor", "lamp.trim", "red.glow", "blue.glow", "stripe.plate", "tail.visor"))
SEAMS = [("f", -1.30, 0.3, 4.9), ("f", -4.95, 0.3, 4.9)]

# f, half width, floor, roof z
BODY = [(-6.95, 3.02, 0.30, 4.62), (-6.40, 3.18, 0.20, 4.84), (-4.50, 3.24, 0.12, 4.88), (-2.50, 3.20, 0.10, 4.84), (-0.95, 3.10, 0.10, 4.72), (-0.30, 3.04, 0.10, 4.42), (0.45, 2.96, 0.10, 3.98), (1.20, 2.90, 0.12, 3.80), (2.45, 2.80, 0.16, 3.68)]


def body(f, shrink=1.0, push=0.0):
    w, low, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.70, low), (w * 0.95, low + 0.08), (w, low + 0.42), (w * 1.0, 1.55), (w * 0.965, lerp(1.55, c, 0.40)), (w * 0.86, lerp(1.55, c, 0.74)), (w * 0.73, c - 0.22), (w * 0.58, c - 0.03), (0, c + 0.02)], 3)
    return ring([(x * shrink, f + push, 2.2 + (z - 2.2) * shrink) for x, z in half])


def build():
    finishes(R, "rescue", SEAMS)

    def hazard(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        band = n.math("FLOORED_MODULO", n.math("ADD", y, n.math("MULTIPLY", z, 0.8)), 0.62)
        return n.mix(n.math("GREATER_THAN", band, 0.31), rgb(0x17130C), rgb(0xD9A21C)), r, None

    material(STRIPE, 0xD9A21C, 0.3, 0.1, custom=hazard, grime=(STYLE["grime"], 0.4), bevel=0)
    m = Mesh("body")
    hull(m, body, -6.95, 2.45, 18, PAINT_, lip=(0.965, 0.90), push=0.08)

    # Pressed frame behind the cab: two raised shoulders, each with a round hole.
    outline = [(-2.92, 0.14), (2.92, 0.14), (3.02, 1.4), (2.92, 2.5), (2.62, 3.30), (2.26, 3.84), (0.98, 3.84), (0.72, 3.52), (-0.72, 3.52), (-0.98, 3.84), (-2.26, 3.84), (-2.62, 3.30), (-2.92, 2.5), (-3.02, 1.4)]
    m.prism(outline, -2.86, -2.48, PAINT_, axis="y", bevel=0.09)
    for s in (-1, 1):
        m.lathe([(-2.80, 0.31), (-2.89, 0.29), (-2.89, 0.25)], PAINT_, at=(s * 1.58, 0, 3.38), sides=16, caps=False)
        m.lathe([(-2.85, 0.27), (-2.875, 0.27), (-2.88, 0.0)], DARK, at=(s * 1.58, 0, 3.38), sides=16, flow=-1)
        # Slot pressed into the upright.
        solid(m, [oval(s * 2.60, f, 2.05, a, b, 16, power=0.7) for f, a, b in ((2.84, 0.18, 0.62), (2.885, 0.17, 0.60), (2.89, 0.10, 0.5))], DARK)

    # Canopy bubble.
    top = [(1.8, 3.34), (2.7, 3.38), (3.4, 3.22), (4.2, 2.90), (5.0, 2.44), (5.7, 1.96), (6.2, 1.55), (6.45, 1.20)]
    stops = [1.8, 2.4, 2.85, 3.2, 3.6, 4.0, 4.4, 4.8, 5.2, 5.5, 5.8, 6.05, 6.25, 6.38, 6.45]
    cabin(m, top, stops, 2.46, 0.55, 1.16, lambda f, k: TRIM if k < 2 else DARK if k == 2 else VISOR, power=3.2, round_=0.35)

    # Roof box over the canopy.
    m.box((-0.98, -3.62, 3.10), (0.98, -2.70, 3.68), PAINT_, 0.12, taper=lambda p: (p.x, p.y, p.z - 0.16 * max(0, -p.y - 2.8)))
    m.lathe([(-0.92, 0.0), (-0.86, 0.13), (0.86, 0.13), (0.92, 0.0)], PAINT_, axis="x", at=(0, -3.74, 3.28), sides=10, caps=False)
    m.box((-0.28, -3.25, 3.58), (0.42, -2.88, 3.74), PAINT_, 0.04)

    # Beacon bar on two posts: red and blue boxes either side of twin lamps.
    m.box((-2.16, -2.38, 4.14), (2.16, -1.72, 4.30), TRIM, 0.06)
    for s in (-1, 1):
        m.tube([(s * 1.45, -2.05, 3.55), (s * 1.45, -2.05, 4.18)], 0.13, TRIM, 8)
        m.box((min(s * 0.92, s * 2.02), -2.30, 4.29), (max(s * 0.92, s * 2.02), -1.80, 4.66), BLUE if s > 0 else RED, 0.07, taper=lambda p: (p.x * (1 - 0.08 * max(0, p.z - 4.3)), p.y, p.z))
        m.lathe([(-1.80, 0.12), (-2.0, 0.22), (-2.38, 0.25), (-2.42, 0.22)], TRIM, at=(s * 0.44, 0, 4.52), sides=14)
        m.lathe([(-2.40, 0.21), (-2.47, 0.0)], LAMP, at=(s * 0.44, 0, 4.52), sides=14, caps=False, flow=-1)

    # Chrome nose: central jet intake between two square lamp pods.
    solid(m, [oval(0, f, z, a, b, 26, power=0.8) for f, a, b, z in ((4.6, 2.2, 0.50, 0.90), (5.8, 1.9, 0.62, 0.86), (6.6, 1.35, 0.68, 0.80), (6.9, 1.12, 0.68, 0.78))], TRIM)
    solid(m, [oval(0, f, 0.78, a, b, 20, power=0.5) for f, a, b in ((5.4, 1.9, 0.44), (6.86, 1.75, 0.42), (6.90, 1.66, 0.34))], DARK)
    fan(m, (0, 7.46, 0.80), 0.66, TRIM, DARK, deep=0.65, blades=6, squash=(1.38, 1), rim=0.15)
    for s in (-1, 1):
        rows = [oval(s * x, f, z, a, b, 20, power=0.5) for f, x, z, a, b in ((2.95, 2.86, 1.72, 0.05, 0.05), (3.6, 2.72, 1.50, 0.22, 0.24), (4.5, 2.55, 1.22, 0.42, 0.52), (5.5, 2.42, 0.98, 0.56, 0.74), (6.5, 2.34, 0.88, 0.62, 0.80), (7.16, 2.30, 0.86, 0.62, 0.80), (7.24, 2.30, 0.86, 0.58, 0.76), (7.18, 2.30, 0.86, 0.52, 0.70))]
        solid(m, rows, TRIM)
        # One low headlight and a small amber marker per chrome pod.
        lamp(m, (s * 2.32, 7.28, 0.56), 0.30, TRIM, LAMP, 0.14)
        egg(m, (s * 1.93, 7.24, 1.18), (0.07, 0.07, 0.07), f"{R}.amber.glow", 8, 6)

        # Black tube bars round the pod and back along the flank.
        high = [(1.40, 7.42, 1.42), (1.62, 7.60, 1.46), (2.20, 7.62, 1.38), (2.75, 7.62, 1.22), (3.10, 7.30, 1.18), (3.22, 6.60, 1.24), (3.26, 5.2, 1.46), (3.30, 4.0, 1.78), (3.32, 3.0, 1.98), (3.34, 1.6, 2.04), (3.22, 1.0, 2.04)]
        low = [(1.40, 7.42, 0.52), (1.62, 7.60, 0.40), (2.10, 7.66, 0.18), (2.70, 7.62, 0.10), (3.10, 7.30, 0.14), (3.24, 6.60, 0.26), (3.30, 5.4, 0.34), (3.34, 4.4, 0.62), (3.36, 3.0, 0.76), (3.36, 1.6, 0.80), (3.22, 1.0, 0.80)]
        high, low = ([(s * x, -f, z) for x, f, z in spline(p, 2)] for p in (high, low))
        for path in (high, low):
            # Return both ends into the nose and the body side.
            m.tube([(s * 1.40, -6.65, path[0][2]), *path, (s * 2.75, -1.0, path[-1][2])], 0.095, DARK, 6)
        for k in (0, 3, 9, 12, 15, 17):
            m.tube([high[k], low[k]], 0.085, DARK, 6)
        spot(m, (s * 2.12, 3.22, 3.18), 0.22, TRIM, LAMP, stem=0.6)
        m.lathe([(-3.55, 0.21), (-3.58, 0.21), (-3.59, 0.15)], TRIM, at=(s * 2.12, 0, 3.18), sides=12)

        # Hazard panel, window and chrome strakes along the flank.
        door(m, body, [(-4.75, 2.40), (-1.55, 2.30)], [(-4.75, 3.42), (-1.55, 3.30)], STRIPE, PAINT_, s, 0.02, 8)
        door(m, body, [(-3.80, 2.62), (-2.50, 2.58)], [(-3.80, 3.20), (-2.50, 3.14)], VISOR, TRIM, s, 0.05, 6)
        for z in (2.12, 1.10):
            m.tube([(s * (flank(body(f), z) + 0.02), -f, z) for f in (2.2, 0.6, -1.0, -2.6, -4.2, -5.6, -6.7)], 0.065, TRIM, 6)
        for k in range(5):
            f = 0.35 - 0.34 * k
            x0, x1 = flank(body(f), 2.55), flank(body(f), 3.30)
            m.tube([(s * (x0 + 0.02), -f, 2.55), (s * (x1 + 0.02), -f, 3.30)], 0.05, DARK, 5)

        # Lower fins: a large one at the tail and a small one ahead of it.
        for f, z, r, c in ((-4.70, 1.62, 2.72, 2.1), (0.10, 0.90, 1.25, 1.5)):
            plate(m, [(f + c * 0.5, 0.0), (f - c * 0.10, r * 0.72), (f - c * 0.45, r), (f - c * 0.72, r), (f - c * 0.62, r * 0.6), (f - c * 0.75, 0.0)], 0.22, PAINT_, (s * 2.90, 0, z), s * 118, 0.06)

        # Roof pads, wing posts and end fins.
        m.box((s * 1.05 - 0.45, 1.75, 4.70), (s * 1.05 + 0.45, 3.05, 5.02), PAINT_, 0.10, taper=lambda p: (p.x, p.y + 0.35 * max(0, p.z - 4.8), p.z))
        m.tube([(s * 1.25, 4.35, 4.80), (s * 1.45, 4.75, 5.30)], 0.12, PAINT_, 8)
        m.tube([(s * 1.25, 5.65, 4.80), (s * 1.45, 5.45, 5.30)], 0.12, PAINT_, 8)
        plate(m, [(-5.0, 0.0), (-6.30, 0.62), (-6.42, 0.62), (-6.30, -0.12), (-5.0, -0.06)], 0.10, PAINT_, (s * 2.20, 0, 5.36), 0, 0.03)
        # Tail lamps and hand rails.
        m.lathe([(6.98, 0.17), (7.10, 0.15), (7.16, 0.0)], RED, at=(s * 1.20, 0, 3.72), sides=12, caps=False)
        m.tube([(s * 1.72, 7.0, 0.95), (s * 1.72, 7.22, 1.05), (s * 1.72, 7.22, 2.60), (s * 1.72, 7.0, 2.70)], 0.06, TRIM, 6)
    m.box((-2.24, 4.15, 5.28), (2.24, 5.90, 5.40), PAINT_, 0.05)
    lightbar(m, (0, -4.80, 5.60), 1.62, 0.21, f"{R}.amber.glow", TRIM)

    # Rear hatch with blue glass, step and bumper.
    m.box((-1.50, 6.90, 0.75), (1.50, 7.12, 3.05), TRIM, 0.08)
    m.box((-1.28, 7.05, 0.95), (1.28, 7.16, 2.85), DARK, 0.03)
    material(GLASS, 0x0A5FC4, 0.12, 0.30, bevel=0)
    for s in (-1, 1):
        m.box((s * 0.64 - 0.56, 7.10, 1.05), (s * 0.64 + 0.56, 7.19, 2.75), GLASS, 0.03)
    m.box((-1.9, 7.0, 0.20), (1.9, 7.55, 0.40), TRIM, 0.06)
    half = [(0, -7.55, 0.42), (2.0, -7.52, 0.42), (2.9, -7.36, 0.42), (3.26, -6.95, 0.42), (3.30, -6.3, 0.42)]
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.20, 0.26, TRIM, 10)

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # The engine bay is the 2 x 4 block at the tail of the layout.
    socket("slot_00", (0, 4.90, 1.30), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 7.4, 1.0), ob, aim=(0, 1, 0))


# General modules sit inside the body and have no mount.
MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_RESCUE_TRANSPORT"], "slots": {"slot_00": "engine"}, "hidden": ["slot_00"],
    "inferred": ["underside", "rear hatch: the blue square of two rear sprites is taken as its glass", "far ends of the side fins", "position of slot_00 inside the hull"]})}
