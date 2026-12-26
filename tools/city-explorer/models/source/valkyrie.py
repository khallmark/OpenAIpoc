"""Valkyrie Interceptor. Plan, front and side follow the 22STARFR blueprints
and the VSTRFIRE equipment screen; one unit is one city map unit."""

from kit import *

R = "valkyrie-interceptor"


def paints(prefix, damaged=False):
    def panels(n, c, r, flat=False):
        x = n.new("SeparateXYZ", {0: n.pos})
        # Courses run around the hull and out along the wings.
        turn = n.math("MULTIPLY", x.outputs[0], 0.8) if flat else n.math("MULTIPLY", n.math("ARCTAN2", x.outputs[0], x.outputs[2]), 2.6)
        v = n.new("CombineXYZ", {0: x.outputs[1], 1: turn}).outputs[0]
        brick = n.new("TexBrick", {"Vector": v, "Scale": 1.0, "Mortar Size": 0.022, "Mortar Smooth": 0.3, "Bias": 0.0,
                                   "Brick Width": 1.55, "Row Height": 0.78, "Color1": (0, 0, 0), "Color2": (1, 1, 1), "Mortar": (0.5, 0.5, 0.5)})
        tone = n.new("SeparateColor", {"Color": brick.outputs[0]}).outputs[0]
        streak = n.noise(1.0, 4, n.new("VectorMath", {0: v, 1: (0.6, 9, 1)}, operation="MULTIPLY").outputs[0], 0.65)
        k = n.math("ADD", n.math("MULTIPLY", tone, 0.55), n.math("MULTIPLY", n.ramp(streak, 0.3, 0.7), 0.4))
        c = n.mix(k, rgb(0x6E0205), rgb(0xCC0D13))
        c = n.mix(n.math("MULTIPLY", brick.outputs["Fac"], 0.8), c, rgb(0x3A0103))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", streak, 0.5), 0.16))
        h = n.math("SUBTRACT", 1.0, brick.outputs["Fac"])
        if damaged:
            c, r = scorch(n, c, r)
        return c, r, (h, 0.03)

    def scorch(n, c, r):
        k = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.1, 6), 0.5), 0.9)), 0.25, 0.75)
        c = n.mix(k, c, n.mix(n.ramp(n.noise(4, 4), 0.45, 0.6), rgb(0x0A0908), rgb(0x3B3230)))
        return c, n.math("ADD", r, n.math("MULTIPLY", k, 0.55))

    def bare(n, c, r):
        s = n.noise(1.0, 4, n.scaled((7, 0.8, 7)), 0.7)
        c = n.mix(n.ramp(s, 0.3, 0.75), c, rgb(0xAFB3BA))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.25))
        if damaged:
            c, r = scorch(n, c, r)
        return c, r, (s, 0.004)

    material(f"{prefix}.paint", 0xA8080E, 0.27, 0.35, custom=panels, wear=(0xB9B4B2, 0.55), grime=(0x240203, 0.55), bevel=0.06, grime_size=1.0)
    material(f"{prefix}.wing.paint", 0xA8080E, 0.27, 0.35, custom=lambda n, c, r: panels(n, c, r, True), wear=(0xB9B4B2, 0.55), grime=(0x240203, 0.55), bevel=0.06, grime_size=1.0)
    material(f"{prefix}.trim", 0xDADCE0, 0.24, 1.0, custom=bare, grime=(0x3A3A40, 0.6), bevel=0.06, grime_size=1.0)
    white = lambda n, c, r: (*(scorch(n, c, r) if damaged else (c, r)), None)
    material(f"{prefix}.edge.paint", 0xE4E5E8, 0.3, 0.1, custom=white, wear=(0x9A9CA2, 0.3), grime=(0x5A5552, 0.4), bevel=0.05, grime_size=0.8)
    material(f"{prefix}.dark", 0x1B1D21, 0.55, 0.7, vary=(0x2D3036, 2, 0.8), wear=(0x757A82, 0.6), bevel=0.04)


def wing(m, root, tip, thick, mat_top, strip=0.75, rows=7, edge=f"{R}.edge.paint"):
    """root and tip are ((x, y, z) leading, (x, y, z) trailing) pairs."""
    (rl, rt), (tl, tt) = [[Vector(p) for p in pair] for pair in (root, tip)]
    side = 1 if tl.x > rl.x else -1
    up = (tl - rl).cross(rt - rl).normalized() * -side
    if up.z < 0:
        up = -up
    grids = []
    for k in range(rows):
        s = k / (rows - 1)
        a, b = rl.lerp(tl, s), rt.lerp(tt, s)
        chord = (b - a).length
        t = lerp(thick, thick * 0.42, s)
        e = min(0.45, strip / chord)
        prof = [(0, 0), (e * 0.35, 0.55), (e, 0.8), (e, 0.8), (0.4, 1), (0.75, 0.62), (1, 0.12)]
        top = [m.v(a.lerp(b, c) + up * t * h) for c, h in prof]
        low = [m.v(a.lerp(b, c) - up * t * h) for c, h in prof]
        grids.append((top, low))
    for i in range(6):
        mat = edge if i < 2 else mat_top
        if i == 2:
            continue
        m.grid([g[0][i:i + 2] for g in grids], mat, flip=side > 0)
        m.grid([g[1][i:i + 2] for g in grids], mat, flip=side < 0)
    m.grid([[g[0][-1], g[1][-1]] for g in grids], mat_top, flip=side > 0)
    # Square tip in the colour of the edge.
    top, low = grids[-1]
    dup = lambda ids: [m.v(m.verts[i]) for i in ids]
    m.grid([dup(top), dup(low)], edge, smooth=False, flip=side > 0)


def build(damaged=False):
    paints(R, damaged)
    m = Mesh("hull")
    y = lambda forward: -forward

    # Fuselage: bare conical nose, painted tapering body and an oval tail that
    # ends in the craft's own nozzle.
    keys = [(-14.6, 1.80, 1.18, 0.15), (-12, 1.92, 1.5, 0.12), (-8, 2.10, 2.0, 0.08), (-3, 2.42, 2.42, 0), (2, 2.56, 2.52, 0), (5.2, 2.38, 2.34, 0), (6.9, 2.08, 2.06, 0), (7.1, 2.03, 2.0, 0)]
    sides, body = 40, []
    for k in range(27):
        f = lerp(-14.6, 7.1, k / 26)
        rx, rz, lift = curve(keys, f)
        body.append([m.v((rx * cos(i * TAU / sides), y(f), lift + rz * sin(i * TAU / sides))) for i in range(sides)])
    m.grid(body, f"{R}.paint", wrap=True, flip=False)
    nose = []
    for f, r in [(7.1, 2.03), (7.12, 2.10), (7.3, 2.10), (9.5, 1.49), (12, 0.80), (14.3, 0.17), (14.9, 0.05), (15.05, 0.0)]:
        nose.append([m.v((r * cos(i * TAU / sides), y(f), r * sin(i * TAU / sides))) for i in range(sides)])
    m.grid(nose, f"{R}.trim", wrap=True, flip=False)
    # Tail: a lip, a short dark well and a bare nozzle in it. The engine bay is
    # 4 x 4 cells, and the game also lets it take an SD Elite and an SD Special,
    # which are wider than this tail. So the bay is closed and the engine stays
    # inside the hull, as in the city sprites, which show one flame whatever is fitted.
    duct = []
    for f, rx, rz, mat in [(-14.6, 1.80, 1.18, "trim"), (-14.95, 1.81, 1.20, "trim"), (-15.0, 1.71, 1.09, "trim"), (-14.9, 1.65, 1.02, "dark"), (-13.3, 1.66, 1.04, "dark"), (-13.3, 0.0, 0.0, "dark")]:
        duct.append(([m.v((rx * cos(i * TAU / 28), y(f), 0.15 + rz * sin(i * TAU / 28))) for i in range(28)], mat))
    for (a, mat), (b, _) in zip(duct, duct[1:]):
        m.grid([a, b], f"{R}.{mat}", wrap=True, flip=True)
    # The nozzle tapers to a thin rim; a throat and a round cone close it.
    rim, throat = (y(-14.84), 0.75), (y(-13.8), 0.62)
    m.lathe([(y(-13.28), 0.95), (y(-13.42), 0.97), (y(-13.9), 0.95), (y(-14.4), 0.87), (y(-14.80), 0.78), rim, rim, (y(-14.78), 0.71), (y(-14.0), 0.63), throat, throat, (y(-13.8), 0.0)], f"{R}.trim", at=(0, 0, 0.15), sides=32, caps=False, flow=1)
    m.lathe([(y(-13.85), 0.62), (y(-13.84), 0.0)], f"{R}.dark", at=(0, 0, 0.15), sides=16, caps=False, flow=1)
    m.lathe([(y(-13.84) + 0.50 * sin(t), 0.25 * cos(t)) for t in (pi / 2 * i / 4 for i in range(5))], f"{R}.trim", at=(0, 0, 0.15), sides=12, caps=False, flow=1)
    for i in range(12):
        # Dark slots, laid on the taper.
        t, w = (i + 0.5) * TAU / 12, 0.024
        rows = [[m.v((b * cos(t + side * w / b), y(f), 0.15 + b * sin(t + side * w / b))) for side in (-1, 1)] for f, b in ((-13.95, 0.948), (-14.4, 0.876), (-14.72, 0.802))]
        m.grid(rows, f"{R}.dark", flip=True)

    # Belly nacelle with a bare scoop and a flanged intake.
    belly = [(-11.5, 0.35, 0.25, -1.45), (-9, 0.95, 0.75, -1.7), (-4, 1.38, 1.25, -2.1), (1, 1.52, 1.42, -2.25), (4.6, 1.42, 1.30, -2.20)]
    rows = []
    for k in range(17):
        f = lerp(-11.5, 4.6, k / 16)
        rx, rz, z = curve(belly, f)
        rows.append([m.v((rx * cos(i * TAU / 28), y(f), z + rz * sin(i * TAU / 28))) for i in range(28)])
    m.cap(rows[0], f"{R}.paint", flip=True)
    m.grid(rows, f"{R}.paint", wrap=True)
    rows = []
    for f, rx, rz, z in [(4.6, 1.42, 1.36, -2.20), (4.62, 1.46, 1.40, -2.20), (5.8, 1.26, 1.14, -2.24), (6.9, 0.92, 0.88, -2.35)]:
        # The scoop is cut back along the slanted seam on the plate.
        rows.append([m.v((rx * cos(i * TAU / 28), y(f - 0.5 * max(0, sin(i * TAU / 28)) * (f < 5)), z + rz * sin(i * TAU / 28))) for i in range(28)])
    m.grid(rows, f"{R}.trim", wrap=True)
    m.lathe([(y(6.8), 0.90), (y(6.95), 1.02), (y(7.9), 1.02), (y(8.0), 0.95), (y(8.0), 0.86), (y(7.9), 0.82), (y(6.7), 0.62), (y(6.7), 0.0)], f"{R}.trim", at=(0, 0, -2.38), sides=28, caps=False)
    m.lathe([(y(6.72), 0.66), (y(6.72), 0.0)], f"{R}.dark", at=(0, 0, -2.38), sides=20, caps=False, flow=-1)
    for i in range(9):
        a = i * TAU / 9
        m.xf = Matrix.Translation((0, y(6.95), -2.38)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(0.6, 4, "Z")
        m.box((-0.10, -0.02, 0.12), (0.10, 0.02, 0.80), f"{R}.trim", 0.01)
        m.xf = Matrix()
    m.lathe([(y(6.8), 0.17), (y(7.2), 0.15), (y(7.5), 0.0)], f"{R}.trim", at=(0, 0, -2.38), sides=14, caps=False)

    for s in (-1, 1):
        # Lower delta, middle foils and the V tail, each measured in plan.
        torn = damaged and s == -1
        tip = ((s * 7.25, y(-3.5), -1.60), (s * 7.25, y(-9.6), -1.60))
        if torn:
            tip = ((s * 5.6, y(-1.9), -1.36), (s * 4.7, y(-9.3), -1.20))
        wing(m, ((s * 1.6, y(5.6), -0.70), (s * 1.3, y(-9.6), -0.70)), tip, 0.40, f"{R}.wing.paint")
        wing(m, ((s * 1.7, y(3.0), 0.45), (s * 1.3, y(-9.0), 0.45)), ((s * 7.05, y(-5.0), 1.60), (s * 7.05, y(-9.3), 1.60)), 0.28, f"{R}.wing.paint", strip=0.55)
        fin = ((s * 6.0, y(-12.0), 5.55), (s * 5.6, y(-15.4), 5.15))
        if damaged and s == 1:
            fin = ((s * 3.6, y(-10.2), 3.0), (s * 3.0, y(-14.2), 2.4))
        wing(m, ((s * 0.9, y(-7.2), 1.05), (s * 0.7, y(-13.4), 1.0)), fin, 0.28, f"{R}.wing.paint", strip=0.45, edge=f"{R}.wing.paint")
        # Weapon pylons under the delta.
        m.prism([(y(-1.2), -1.15), (y(-6.2), -1.15), (y(-5.6), -1.70), (y(-2.0), -1.70)], s * 5.1 - 0.17, s * 5.1 + 0.17, f"{R}.dark", bevel=0.05)
    if damaged:
        hits = [((-2.0, y(2.4), 1.4), 1.9, 0.75), ((1.9, y(-6), -0.4), 2.3, 0.6), ((-5.4, y(-7), -1.7), 2.2, 0.0), ((3.2, y(-13), 2.2), 1.8, 0.0), ((0.4, y(9.5), 0.9), 1.4, 0.35)]
        for i, p in enumerate(m.verts):
            for c, r, dent in hits:
                d = (p - Vector(c)).length / r
                if d < 1.6:
                    m.masks[i] = max(m.masks[i], 1 - smoothstep(0.5, 1.6, d))
                    if dent and d < 1:
                        jag = 0.65 + 0.7 * noise.noise(p * 1.9)
                        p -= Vector((p.x, 0, p.z)).normalized() * dent * (1 - d * d) * jag

    ob = m.object()
    bake([ob], 1024, occlusion=3)
    for i, s in ((0, 1), (1, -1)):
        socket(f"slot_{i:02d}", (s * 5.1, y(-3.6), -1.66), ob, aim=(0, -1, 0))
    socket("slot_02", (0, y(-12.2), 0.15), ob, aim=(0, -1, 0))
    socket("exhaust", (0, y(-15.0), 0.15), ob, aim=(0, 1, 0))


# The equipment layout stores two 1 x 4 weapon bays and one 4 x 4 engine bay.
# General modules (slots 3 to 14) sit inside the hull and have no mount. So does
# the engine: none of the six that fit the bay may show through the tail.
info = {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_VALKYRIE_INTERCEPTOR"], "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "engine"}, "hidden": ["slot_02"]}
MODELS = {
    R: (build, info),
    R + ".damaged": (lambda: build(True), {**info, "variantOf": R}),
}
