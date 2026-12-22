"""Space Liner. Side view from the 06SPACE blueprint, plan and engines from its
plate and the city sprites."""

from city_vehicle_parts import *

USES = ["city_vehicle_parts.py"]
R = "space-liner"
HULL, RIM, TRIM, DARK, VISOR, JET = (f"{R}.{n}" for n in ("hull.plate", "rim.plate", "engine.trim", "dark", "visor", "jet.glow"))

# f, floor, rim top, deck centre
DECK = [(19.0, 0.62, 1.66, 1.68), (17.5, 0.30, 1.84, 2.0), (14.5, 0.05, 2.0, 2.5), (10.0, 0.0, 2.0, 2.8), (4.0, 0.0, 2.0, 3.0), (-9.0, 0.0, 2.0, 3.0), (-14.0, 0.1, 2.0, 2.9), (-17.0, 0.4, 1.9, 2.6)]
STERN = [(-3.0, 12.1), (-9.0, 11.4), (-14.0, 9.6), (-17.0, 7.4)]
# f, half width, shoulder z, top z
BACK = [(17.5, 2.6, 2.50, 2.90), (16.9, 3.7, 2.90, 3.55), (15.0, 4.8, 3.40, 4.35), (11.0, 5.9, 3.95, 5.35), (6.0, 6.7, 4.35, 6.20), (0.0, 7.1, 4.80, 7.10),
        (-6.0, 7.0, 4.90, 7.40), (-11.0, 6.3, 4.80, 7.30), (-15.0, 5.2, 4.40, 6.60), (-16.6, 4.6, 4.10, 6.10)]


def plating(name, rim=False):
    """The plate's mosaic: large panels in uneven rows, most of them split,
    some with a second line inside the edge. Panels run along the hull and down
    over its sides."""
    wide, high = (5.0, 1.9) if rim else (5.4, 2.7)

    def custom(n, c, r):
        def op(kind, a, b=0.0):
            return n.math(kind, a, b)

        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        u, v = (op("MULTIPLY", op("ARCTAN2", x, op("ADD", y, 4.0)), 11.0), op("ADD", z, 0.2)) if rim else (y, op("ADD", op("SUBTRACT", op("ABSOLUTE", x), z), 40.0))
        dice = lambda a, b, k: n.new("SeparateColor", {"Color": n.new("TexWhiteNoise", {"Vector": n.new("CombineXYZ", {0: a, 1: b, 2: k}).outputs[0]}).outputs["Color"]}).outputs
        row = op("FLOOR", op("DIVIDE", v, high))
        u = op("ADD", u, op("MULTIPLY", dice(row, 0.5, 3.5)[0], wide))
        col = op("FLOOR", op("DIVIDE", u, wide))
        lu, lv = op("SUBTRACT", u, op("MULTIPLY", col, wide)), op("SUBTRACT", v, op("MULTIPLY", row, high))
        pick, at, tint = dice(row, col, 7.5)
        # One cut along the panel, then one across the upper half or both halves.
        s, t = op("MULTIPLY", op("ADD", op("MULTIPLY", at, 0.4), 0.3), wide), op("MULTIPLY", op("ADD", op("MULTIPLY", tint, 0.3), 0.35), high)
        along, upper = op("GREATER_THAN", pick, 0.30), op("GREATER_THAN", lv, t)
        across = op("MAXIMUM", op("GREATER_THAN", pick, 0.82), op("MULTIPLY", upper, op("GREATER_THAN", pick, 0.48)))
        far = lambda d, on: op("ADD", d, op("MULTIPLY", op("SUBTRACT", 1.0, on), 9.0))
        edge = op("MINIMUM", op("MINIMUM", lu, op("SUBTRACT", wide, lu)), op("MINIMUM", lv, op("SUBTRACT", high, lv)))
        edge = op("MINIMUM", edge, op("MINIMUM", far(op("ABSOLUTE", op("SUBTRACT", lv, t)), along), far(op("ABSOLUTE", op("SUBTRACT", lu, s)), across)))
        gap = op("SUBTRACT", 1.0, n.ramp(edge, 0.035, 0.085))
        inner = op("MULTIPLY", op("SUBTRACT", 1.0, n.ramp(op("ABSOLUTE", op("SUBTRACT", edge, 0.24)), 0.012, 0.045)), op("GREATER_THAN", tint, 0.62))
        side = op("ADD", op("MULTIPLY", op("MULTIPLY", upper, along), 2.0), op("MULTIPLY", op("GREATER_THAN", lu, s), across))
        tone = dice(op("ADD", row, op("MULTIPLY", side, 0.13)), col, 11.5)[1]
        streak = n.noise(1.0, 5, n.scaled((1.6, 0.35, 1.6)), 0.65)
        k = op("ADD", op("MULTIPLY", tone, 0.55), op("MULTIPLY", n.ramp(streak, 0.3, 0.7), 0.45))
        c = n.mix(k, rgb(0xA4AAAF), rgb(0xE2E5E7))
        lines = op("MAXIMUM", op("MULTIPLY", gap, 0.92), op("MULTIPLY", inner, 0.55))
        c = n.mix(lines, c, rgb(0x202327))
        r = op("ADD", r, op("MULTIPLY", op("SUBTRACT", tone, 0.5), 0.16))
        return c, r, (op("ADD", op("SUBTRACT", 1.0, lines), op("MULTIPLY", tone, 0.25)), 0.10)

    material(name, *STYLE["hull"], custom=custom, wear=(0xF2F2F0, 0.4), grime=(0x1C1C1E, 0.6), bevel=0.07, grime_size=1.6)


def build():
    finishes(R)
    chrome(TRIM, 0xDADDE2, 0.34, 0.6)
    plating(HULL)
    plating(RIM, True)
    m = Mesh("hull")
    # Broad lower hull with a thick rim, blunt at the nose.
    rows = []
    for k in range(29):
        # A superellipse in plan up to the widest station, then the stern.
        t = min(1, k / 19) * pi / 2
        f = 22 * cos(t) - 3 if k < 20 else lerp(-3, -17, (k - 19) / 9)
        w = max(0.0, 12.1 * sin(t) ** 0.6) if k < 20 else curve([(-a, r) for a, r in STERN], -f)[0]
        low, rim, deck = curve([(-a, *r) for a, *r in DECK], -f)
        half = [(0, low), (w * 0.80, low), (w * 0.94, low + 0.20), (w * 0.995, low + 0.55), (w, rim - 0.22), (w * 0.99, rim - 0.04), (w * 0.965, rim), (w * 0.72, lerp(rim, deck, 0.45)), (w * 0.4, lerp(rim, deck, 0.85)), (0, deck)]
        rows.append(ring([(x, f, z) for x, z in half]))
    n = len(rows[0])
    solid(m, rows, lambda i, j: RIM if 2 <= min(j, n - 1 - j) <= 4 else HULL)

    # Passenger carapace: steep sides with one row of windows, domed roof.
    rows = []
    for k in range(27):
        f = 17.5 - 34.1 * (k / 26) ** 1.2
        w, z, t = curve([(-a, *r) for a, *r in BACK], -f)
        half = [(0, 1.0), (w * 1.12, 1.0), (w * 1.10, 2.30), (w * 1.05, lerp(2.3, z, 0.55)), (w, z), (w * 0.93, lerp(z, t, 0.26)), (w * 0.78, lerp(z, t, 0.54)), (w * 0.55, lerp(z, t, 0.80)), (w * 0.28, lerp(z, t, 0.95)), (0, t)]
        # The nose bows forward between the shoulders.
        bow = 0.8 * smoothstep(9, 17.5, f)
        rows.append(ring([(x, f + bow * (1 - (x / (w * 1.12)) ** 2) - 0.12 * bow * h, h) for x, h in half]))
    solid(m, rows, HULL)
    for s in (-1, 1):
        for k in range(17):
            f = 14.6 - k * 0.92
            w, z, _ = curve([(-a, *r) for a, *r in BACK], -f)
            h = lerp(2.3, z, 0.55)
            m.prism([(-f - 0.24, h - 0.17), (-f + 0.24, h - 0.17), (-f + 0.24, h + 0.17), (-f - 0.24, h + 0.17)], s * w * 1.045 - 0.10, s * w * 1.045 + 0.10, DARK, bevel=0)
    for k in range(5):
        m.box(((k - 2) * 0.88 - 0.30, -18.12 + 0.13 * (k - 2) ** 2, 2.16), ((k - 2) * 0.88 + 0.30, -17.3, 2.44), DARK, 0.03)

    # Bridge: slanted windscreen under a flat roof.
    def bridge(f, w, z, t, over):
        return ring([(0, 5.4), (w * 1.16, 5.4), (w * 1.10, z), (w, lerp(z, t, 0.72)), (w * 0.94, t), (w * 0.6, t + 0.10), (0, t + 0.14)]), f, over

    rows = []
    for f, w, z, t, lean in [(5.2, 2.7, 6.45, 7.60, 0.95), (4.7, 3.1, 6.5, 7.80, 0.6), (3.0, 3.5, 6.6, 7.90, 0.1), (0.0, 3.8, 6.8, 7.95, 0), (-3.3, 3.9, 6.9, 8.0, 0)]:
        points, f, lean = bridge(f, w, z, t, lean)
        rows.append([(x, f + lean * 0.5 * max(0, 7.55 - h) * (h > 5.5), h) for x, h in points])
    solid(m, rows, HULL)
    for x, w in ((-1.74, 0.70), (0.0, 0.92), (1.74, 0.70)):
        m.xf = Matrix.Translation((x, -5.50 + 0.10 * (x != 0), 6.93)) @ Matrix.Rotation(math.radians(-25), 4, "X") @ Matrix.Rotation(math.copysign(0.22, x) * (x != 0), 4, "Z")
        m.box((-w, -0.12, -0.48), (w, 0.30, 0.48), VISOR, 0.05)
        m.xf = Matrix()

    # Raised engine housing behind the bridge.
    rows = []
    for f, w, t in [(-4.5, 4.1, 7.95), (-4.4, 4.5, 8.25), (-5.2, 4.7, 8.40), (-9.5, 4.5, 8.35), (-11.4, 4.0, 8.0), (-12.6, 3.2, 7.6)]:
        rows.append(ring([(x, f, z) for x, z in spline([(0, 5.0), (w, 5.0), (w * 1.02, 6.4), (w * 0.86, lerp(6.4, t, 0.72)), (w * 0.5, lerp(6.4, t, 0.96)), (0, t)], 2)]))
    solid(m, rows, lambda i, j: DARK if i == 0 else HULL)

    def fan(at, r, front, back, mat=TRIM, deep=1.2, sides=24):
        """Open cowl with a fan and spinner in the mouth."""
        x, z = at
        m.lathe([(-front + deep, 0.0, DARK), (-front + deep, r * 0.80, DARK), (-front + 0.10, r * 0.86), (-front, r * 0.93), (-front + 0.12, r), (-front + 0.9, r * 1.03), (-back - 0.02, r * 1.0)], mat, at=(x, 0, z), sides=sides, flow=1, caps=False)
        m.lathe([(-front + deep - 0.08, r * 0.78), (-front + deep - 0.10, r * 0.30), (-front + 0.45, 0.0)], DARK, at=(x, 0, z), sides=16, flow=-1)
        for k in range(8):
            m.xf = Matrix.Translation((x, -front + deep - 0.25, z)) @ Matrix.Rotation(k * TAU / 8, 4, "Y") @ Matrix.Rotation(0.5, 4, "Z")
            m.box((-0.13, -0.03, r * 0.18), (0.13, 0.03, r * 0.80), mat, 0.01)
            m.xf = Matrix()

    def nozzle(at, r, f, end, bore=0.86, floor=0.7):
        """Stepped tail pipe, hollow at the end."""
        x, z = at
        m.lathe(hard([(-f, r), (-f + 0.8, r * 1.02), (-f + 0.82, r * 0.90), (-end - 0.9, r * 0.90), (-end - 0.88, r), (-end, r * 0.96), (-end, r * bore), (-end - floor, r * bore * 0.8), (-end - floor, 0.0)]), TRIM, at=(x, 0, z), sides=24, flow=1, caps=False)

    # Central tail engine: a ring duct over an open pipe for the fitted engine.
    c = (0, 6.35)
    m.lathe([(10.6, 1.55), (13.0, 1.75)] + hard([(16.4, 1.62), (16.45, 1.48), (17.0, 1.48), (17.05, 1.60), (19.0, 1.52), (19.0, 1.28), (15.6, 1.22), (15.6, 0.0)]), TRIM, at=(0, 0, c[1]), sides=28, caps=False)
    m.lathe([(13.6, 2.32), (13.45, 2.48), (13.6, 2.62), (15.8, 2.52), (15.95, 2.42), (15.8, 2.34), (13.6, 2.32)], HULL, at=(0, 0, c[1]), sides=32, caps=False, flow=1)
    for k in range(6):
        m.xf = Matrix.Translation((0, 14.6, c[1])) @ Matrix.Rotation((k + 0.5) * TAU / 6, 4, "Y")
        m.box((-0.12, -0.7, 1.5), (0.12, 0.7, 2.44), DARK, 0.04)
        m.xf = Matrix()

    for s in (-1, 1):
        # Main engine: deep fan, fairing below and hollow nozzle.
        e = (s * 8.7, 3.55)
        fan(e, 1.80, -6.2, -13.4)
        m.lathe([(13.38, 1.80), (13.4, 1.80), (15.6, 1.62)], HULL, at=(e[0], 0, e[1]), sides=24)
        nozzle(e, 1.55, -15.5, -18.6)
        rows = [oval(e[0], f, z, a, b, 18) for f, a, b, z in [(-1.8, 0.05, 0.05, 2.35), (-2.4, 0.50, 0.42, 2.30), (-4.0, 1.05, 0.80, 2.20), (-6.4, 1.45, 1.05, 2.05), (-10.0, 1.50, 1.05, 2.0), (-14.0, 1.0, 0.8, 2.0), (-16.0, 0.4, 0.4, 2.1)]]
        solid(m, rows, HULL)
        # The side engines belong to the hull, so their jets do too.
        m.lathe([(17.96, 1.05), (18.05, 0.7), (18.08, 0.0)], JET, at=(e[0], 0, e[1]), sides=20, caps=False, flow=1)
        # Ribbed booster between the housing and the main engine.
        b = (s * 6.15, 5.35)
        fan(b, 1.0, -0.3, -4.4, deep=0.7, sides=18)
        prof = [(4.4, 0.74)]
        for k in range(8):
            y = 4.5 + k * 1.15
            prof += [(y, 0.74), (y + 0.05, 0.96), (y + 0.55, 0.96), (y + 0.60, 0.74)]
        m.lathe(hard(prof + [(14.2, 0.74), (15.2, 0.60)]), TRIM, at=(b[0], 0, b[1]), sides=16)
        # Stub wing: broad root, square tip.
        plate(m, [(-7.2, 0.0), (-8.0, 3.6), (-9.4, 6.9), (-14.2, 6.9), (-15.4, 3.4), (-15.6, 0.0)], 0.85, HULL, (s * 10.6, 0, 1.55), s * 92, 0.25)
        # Upright blade and aerial seen beside the bridge.
        plate(m, [(-6.2, 0.0), (-6.9, 2.3), (-7.5, 2.7), (-8.0, 2.4), (-8.2, 0.0)], 0.22, TRIM, (s * 5.7, 0, 5.8), s * 14)
        m.tube([(s * 7.2, 12.2, 5.6), (s * 8.0, 11.4, 7.9)], lambda t: 0.10 - 0.07 * t, DARK, 6)

    ob = m.object()
    bake([ob], 1024, occlusion=3)
    # The 4 x 4 engine bay is centred at the tail.
    socket("slot_00", (0, 16.2, c[1]), ob, aim=(0, -1, 0))
    socket("exhaust", (0, 19.0, c[1]), ob, aim=(0, 1, 0))


MODELS = {R: (build, {
    "kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_SPACE_LINER"], "slots": {"slot_00": "engine"},
    "inferred": ["underside", "tail panel under the central engine"]})}
