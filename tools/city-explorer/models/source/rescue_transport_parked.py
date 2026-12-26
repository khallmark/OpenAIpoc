"""The Rescue Transport as its station has it: longer and taller at the tail than in the
city, with a pod on either side, swept struts below them and a black windscreen."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "rescue-transport-parked"
PAINT_, TRIM, DARK, VISOR, LAMP, RED, BLUE = (f"{R}.{n}" for n in ("paint", "trim", "dark", "screen.visor", "lamp.trim", "red.glow", "blue.glow"))
UNDER, COAT, STRIPE = f"{R}.under.paint", f"{R}.coat.paint", f"{R}.stripe.plate"
SEAMS = [("f", -0.55, 0.3, 4.9), ("f", -4.95, 0.3, 4.9)]

# f, half width at the sill, half width of the roof, roof z
BODY = [(-6.10, 2.62, 1.98, 4.88), (-5.40, 2.70, 2.06, 4.92), (-4.20, 2.76, 2.10, 4.74), (-2.80, 2.80, 2.08, 4.42), (-1.40, 2.82, 2.06, 4.10), (-0.10, 2.84, 2.06, 3.80), (1.10, 2.84, 2.10, 3.52), (2.45, 2.84, 2.14, 3.30)]
SILL = 1.95


def roof(f):
    return curve(BODY, f)[2]


def body(f, shrink=1.0, push=0.0):
    w, top, c = curve(BODY, f)
    half = [(0, 0.16), (w * 0.80, 0.16), (w * 0.97, 0.38), (w, 1.0), (w * 1.01, SILL), (w * 0.99, lerp(SILL, c, 0.35)), (lerp(w, top, 0.55), lerp(SILL, c, 0.78)), (top, c - 0.10), (top * 0.88, c), (0, c + 0.05)]
    return ring([(x * shrink, f + push, 2.3 + (z - 2.3) * shrink) for x, z in spline(half, 2)])


def build():
    finishes(R, "rescue", SEAMS)
    lacquer(UNDER, 0x33241A, 0.42, 0.25, SEAMS)
    material(VISOR, 0x0B0B0D, 0.10, 0.25, bevel=0)

    def hazard(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        band = n.math("FLOORED_MODULO", n.math("ADD", x, n.math("MULTIPLY", z, 0.9)), 0.40)
        return n.mix(n.math("GREATER_THAN", band, 0.20), rgb(0x14130C), rgb(0x9C9A22)), r, None

    material(STRIPE, 0x9C9A22, 0.35, 0.1, custom=hazard, grime=(STYLE["grime"], 0.4), bevel=0)

    def two_tone(n, c, r):
        # Gold above the sill and nearly black below it, as the station's own sprites have it.
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        gold = STYLE["rescue"]
        streak = n.noise(1.0, 4, n.scaled((5, 0.5, 5)), 0.65)
        coat = n.mix(n.ramp(n.noise(0.45, 4), 0.32, 0.68), rgb(dim(gold, 0.78)), rgb(gold))
        coat = n.mix(n.ramp(z, SILL - 0.03, SILL + 0.03), rgb(0x33241A), n.mix(n.ramp(z, SILL, 3.3), rgb(dim(gold, 0.55)), coat))
        coat = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.45, 0.8), 0.35), coat, rgb(dim(gold, 0.45)))
        gap = groove(n, SEAMS)
        return n.mix(n.math("MULTIPLY", gap, 0.85), coat, rgb(dim(gold, 0.12))), r, (n.math("SUBTRACT", 1.0, gap), 0.03)

    material(COAT, STYLE["rescue"], 0.36, 0.3, custom=two_tone, wear=(STYLE["chip"], 0.45), grime=(STYLE["grime"], 0.55), bevel=0.05, grime_size=0.8)
    m = Mesh("body")
    hull(m, body, -6.10, 2.45, 14, COAT, lip=(0.97, 0.92), push=0.06)

    # Frame behind the cab with a square hole in each shoulder.
    outline = [(-2.98, 0.12), (2.98, 0.12), (3.04, 1.4), (2.98, 2.5), (2.70, 3.20), (2.34, 3.62), (-2.34, 3.62), (-2.70, 3.20), (-2.98, 2.5), (-3.04, 1.4)]
    m.prism(outline, -2.90, -2.42, PAINT_, axis="y", bevel=0.09)
    for s in (-1, 1):
        m.box((s * 1.90 - 0.24, -2.93, 3.04), (s * 1.90 + 0.24, -2.86, 3.42), DARK, 0.02)
    m.box((-1.05, -3.45, 2.95), (1.05, -2.70, 3.44), PAINT_, 0.12, taper=lambda p: (p.x, p.y, p.z - 0.22 * max(0, -p.y - 2.8)))
    m.box((-0.62, -3.10, 3.42), (0.34, -2.66, 3.56), PAINT_, 0.04)

    # Black windscreen, one smooth wedge down to the nose.
    top = [(1.8, 3.20), (2.7, 3.24), (3.4, 3.06), (4.2, 2.72), (5.0, 2.28), (5.7, 1.84), (6.2, 1.48), (6.45, 1.20)]
    stops = [1.8, 2.4, 2.85, 3.2, 3.6, 4.0, 4.4, 4.8, 5.2, 5.5, 5.8, 6.05, 6.25, 6.38, 6.45]
    cabin(m, top, stops, 2.46, 0.55, 1.16, lambda f, k: VISOR, power=3.6, round_=0.35)

    # Beacons on a chrome tray that lies on the roof, red and blue either side of three lamps.
    m.box((-2.20, -1.98, 3.60), (2.20, -1.16, 3.72), TRIM, 0.05)
    for s in (-1, 1):
        m.box((min(s * 0.98, s * 2.08), -1.86, 3.70), (max(s * 0.98, s * 2.08), -1.28, 4.10), RED if s > 0 else BLUE, 0.08, taper=lambda p: (p.x * (1 - 0.10 * max(0, p.z - 3.7)), p.y, p.z))
    for x in (-0.60, 0.0, 0.60):
        m.lathe([(-1.36, 0.12), (-1.52, 0.23), (-1.86, 0.25), (-1.90, 0.22)], TRIM, at=(x, 0, 3.95), sides=14)
        m.lathe([(-1.88, 0.21), (-1.95, 0.0)], LAMP, at=(x, 0, 3.95), sides=14, caps=False, flow=-1)

    # Chrome nose: jet intake between two square lamp pods.
    solid(m, [oval(0, f, z, a, b, 26, power=0.8) for f, a, b, z in ((4.6, 2.2, 0.50, 0.90), (5.8, 1.9, 0.62, 0.86), (6.6, 1.35, 0.68, 0.80), (6.9, 1.12, 0.68, 0.78))], TRIM)
    solid(m, [oval(0, f, 0.78, a, b, 20, power=0.5) for f, a, b in ((5.4, 1.9, 0.44), (6.86, 1.75, 0.42), (6.90, 1.66, 0.34))], DARK)
    fan(m, (0, 7.46, 0.80), 0.66, TRIM, DARK, deep=0.65, blades=6, squash=(1.38, 1), rim=0.15)

    for s in (-1, 1):
        rows = ((2.95, 2.66, 1.62, 0.05, 0.05), (3.6, 2.62, 1.46, 0.24, 0.24), (4.5, 2.52, 1.22, 0.44, 0.50), (5.5, 2.42, 1.00, 0.58, 0.72), (6.5, 2.34, 0.88, 0.66, 0.76), (7.15, 2.30, 0.86, 0.66, 0.74), (7.25, 2.30, 0.86, 0.58, 0.66))
        solid(m, [oval(s * x, f, z, a, b, 20, power=0.45) for f, x, z, a, b in rows], TRIM)
        lamp(m, (s * 2.32, 7.28, 0.60), 0.32, TRIM, LAMP, 0.14)
        egg(m, (s * 1.93, 7.24, 1.20), (0.07, 0.07, 0.07), f"{R}.amber.glow", 8, 6)

        # Black bars round the pod and back to the foot of the strut.
        high = [(1.40, 7.42, 1.42), (1.62, 7.60, 1.46), (2.20, 7.62, 1.38), (2.75, 7.62, 1.22), (3.10, 7.30, 1.18), (3.22, 6.60, 1.22), (3.24, 5.2, 1.34), (3.22, 4.0, 1.46), (3.20, 3.0, 1.52), (3.16, 2.2, 1.55)]
        low = [(1.40, 7.42, 0.46), (1.62, 7.60, 0.34), (2.10, 7.66, 0.18), (2.70, 7.62, 0.12), (3.10, 7.30, 0.16), (3.24, 6.60, 0.24), (3.32, 5.4, 0.30), (3.46, 4.4, 0.32), (3.72, 3.2, 0.32), (4.05, 2.3, 0.34)]
        high, low = ([(s * x, -f, z) for x, f, z in spline(p, 2)] for p in (high, low))
        m.tube([(s * 1.40, -6.65, high[0][2]), *high, (s * 2.6, -1.9, 1.55)], 0.095, DARK, 5)
        m.tube([(s * 1.40, -6.65, low[0][2]), *low], 0.095, DARK, 5)
        for k in (0, 3, 9, 13, 17):
            m.tube([high[k], low[k]], 0.085, DARK, 6)
        spot(m, (s * 2.30, 3.15, 3.02), 0.22, TRIM, LAMP, stem=0.6)

        # Side pod: a gold barrel whose striped mouth looks forward, with a fin on its back.
        pod = ((-7.55, 4.42, 2.86, 0.86, 0.90), (-7.35, 4.42, 2.86, 1.04, 1.08), (-6.2, 4.38, 2.84, 1.16, 1.18), (-5.0, 4.20, 2.72, 1.16, 1.12), (-3.9, 3.84, 2.48, 1.02, 0.96), (-3.0, 3.52, 2.24, 0.86, 0.80), (-2.7, 3.46, 2.20, 0.80, 0.74))
        solid(m, [oval(s * x, f, z, a, b, 20, power=0.85) for f, x, z, a, b in pod], PAINT_)
        solid(m, [oval(s * x, f, z, a, b, 20, power=0.85) for f, x, z, a, b in ((-2.90, 3.50, 2.22, 0.82, 0.76), (-2.46, 3.44, 2.18, 0.78, 0.72), (-2.38, 3.44, 2.18, 0.64, 0.58))], STRIPE)
        solid(m, [oval(s * 3.44, f, 2.18, a, b, 14, power=0.85) for f, a, b in ((-2.60, 0.46, 0.42), (-2.35, 0.48, 0.43), (-2.33, 0.36, 0.31))], DARK)
        solid(m, [oval(s * 4.42, f, 2.86, a, b, 14, power=0.85) for f, a, b in ((-7.40, 0.70, 0.74), (-7.60, 0.70, 0.74), (-7.62, 0.56, 0.60))], DARK)
        plate(m, [(-4.2, 0.0), (-5.8, 0.70), (-7.40, 1.45), (-7.55, 1.40), (-7.10, 0.0)], 0.16, PAINT_, (s * 4.44, 0, 3.72), s * 4, 0.05)
        # What joins the pod to the hull.
        m.box((min(s * 2.4, s * 3.6), 3.4, 1.90), (max(s * 2.4, s * 3.6), 6.0, 2.90), UNDER, 0.15)
        m.box((min(s * 2.5, s * 4.6), 2.3, 0.62), (max(s * 2.5, s * 4.6), 7.3, 2.10), UNDER, 0.20)

        # Two swept blades run from the mouth of the pod to one point low down beside the frame.
        foot = (s * 4.05, -2.35, 0.22)
        for path, r in (([(s * 3.95, 3.0, 2.30), (s * 4.30, 1.6, 2.10), (s * 4.45, -0.5, 1.30), foot], 0.52), ([(s * 3.30, 2.8, 1.75), (s * 3.62, 1.2, 1.42), (s * 4.00, -0.8, 0.86), foot], 0.40)):
            line = spline(path, 5)
            n = len(line) - 1
            solid(m, [oval(x, -y, z, 0.18 * (1 - 0.6 * k / n), r * (1 - 0.8 * k / n), 10) for k, (x, y, z) in enumerate(line)], PAINT_)

        # Two chrome strakes along the dark flank.
        for z, x, a, b in ((1.72, 4.66, -1.6, -7.3), (0.98, 4.64, 0.9, -7.3)):
            m.box((min(s * (x - 0.10), s * (x + 0.10)), -a, z - 0.15), (max(s * (x - 0.10), s * (x + 0.10)), -b, z + 0.15), TRIM, 0.05)
        # Small fin under the strut, large one at the tail.
        for f, z, r, c in ((-0.10, 0.62, 1.35, 1.5), (-5.9, 1.06, 1.9, 2.2)):
            plate(m, [(f + c * 0.5, 0.0), (f - c * 0.10, r * 0.72), (f - c * 0.45, r), (f - c * 0.66, r), (f - c * 0.62, r * 0.6), (f - c * 0.70, 0.0)], 0.20, PAINT_, (s * (3.0 if f > -1 else 4.2), 0, z), s * 112, 0.06)

        # Ridges on the roof, then the raised panel at the tail with its chrome vent and corner fin.
        f0, f1 = (0.3, -1.3) if s > 0 else (-1.0, -2.5)
        m.tube([(s * 1.45, -f0, roof(f0) + 0.04), (s * 1.45, -f1, roof(f1) + 0.10)], 0.11, PAINT_, 6)
        solid(m, [oval(s * 0.98, f, roof(f) + h, a, b, 16, power=0.5) for f, h, a, b in ((-4.72, 0.10, 0.62, 0.06), (-4.80, 0.14, 0.72, 0.11), (-5.50, 0.14, 0.72, 0.13), (-5.60, 0.12, 0.62, 0.08))], TRIM)
        for k in (-0.3, 0.3):
            egg(m, (s * 0.98 + k, -5.15, roof(-5.15) + 0.25), (0.17, 0.17, 0.06), f"{R}.lamp.trim", 8, 5)
        plate(m, [(-3.9, 0.0), (-5.6, 0.86), (-6.20, 1.10), (-6.10, 0.20), (-4.6, -0.10)], 0.12, PAINT_, (s * 2.16, 0, 4.42), s * 10, 0.03)
    solid(m, [[(x, f, roof(f) + h) for x, h in ((-2.02, -0.05), (2.02, -0.05), (2.02, 0.12), (-2.02, 0.12))] for f in (-4.55, -5.40, -6.04)], PAINT_, smooth=False)
    for x in (-1.35, -0.45, 0.45, 1.35):
        m.box((x - 0.38, 5.90, 4.78), (x + 0.38, 6.12, 5.62), PAINT_, 0.04, taper=lambda p: (p.x, p.y + 0.5 * (p.z - 4.78), p.z))

    # Hatch, step and bumper at the tail.
    m.box((-1.50, 6.02, 0.75), (1.50, 6.24, 3.05), TRIM, 0.08)
    m.box((-1.28, 6.18, 0.95), (1.28, 6.28, 2.85), DARK, 0.03)
    m.box((-1.9, 6.1, 0.20), (1.9, 6.75, 0.40), TRIM, 0.06)
    half = [(0, -7.55, 0.42), (2.0, -7.52, 0.42), (2.9, -7.36, 0.42), (3.26, -6.95, 0.42), (3.30, -6.3, 0.42)]
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.20, 0.26, TRIM, 10)
    bake([m.object()], 1024, occlusion=2)


MODELS = {R: (build, {
    "kind": "prop", "space": "ground", "status": "pilot", "covers": ["05F176", "05F178", "05F187", "05F188", "05F201", "05F208", "05F212", "05F220", "05F230", "05F250"],
    "inferred": ["underside", "tail and hatch", "the far side, taken as a mirror image"]})}
