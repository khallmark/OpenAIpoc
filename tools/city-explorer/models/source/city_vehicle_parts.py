"""Finishes and shapes shared by the civil city vehicles.

STYLE holds every colour and roughness of the family: change it here and
rebuild. Points are (x, f, z): x to the subject's left, f forward, z up. One
unit is one city map unit."""

from kit import *

STYLE = {
    # Body colours, from the UFOpaedia plates and the city sprites.
    "civilian": 0x0FA52B, "police": 0x0A40D6, "taxi": 0xE8D608, "autotaxi": 0xDAD808,
    "autotrans": 0x1F9A26, "airtrans": 0x18A018, "works": 0xE08E1A, "rescue": 0xEE9414,
    # Slot: colour, roughness, metal.
    "paint": (None, 0.24, 0.30), "plate": (0xDEDEDA, 0.30, 0.15), "hull": (0xD6D8D6, 0.36, 0.45), "trim": (0xDCE0EE, 0.20, 0.88),
    "lamp": (0xC4CCE2, 0.12, 0.55), "visor": (0x0B0D1C, 0.07, 0.35), "dark": (0x15171B, 0.55, 0.5), "sign": (0xE9E0A2, 0.35, 0.0),
    "grime": 0x14130F, "chip": 0xB9B4B2,
    # Lights: colour, strength.
    "red": (0xC80F0C, 0.22), "blue": (0x1024D8, 0.25), "amber": (0xB08430, 0.12), "jet": (0x2E9BFF, 2.6),
}


def groove(n, seams):
    """Panel gaps. ("f", at, low, high) runs round the body at f between two
    heights; ("x", at, back, front, low) runs along it, on both sides."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    total = 0.0
    gate = lambda v, lo, hi: n.math("MULTIPLY", n.math("GREATER_THAN", v, lo), n.math("LESS_THAN", v, hi))
    for axis, at, lo, hi, *low in seams:
        d = n.math("ABSOLUTE", n.math("ADD", y, at)) if axis == "f" else n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ABSOLUTE", x), at))
        k = n.math("SUBTRACT", 1.0, n.ramp(d, 0.022, 0.055))
        k = n.math("MULTIPLY", k, gate(z, lo, hi) if axis == "f" else gate(y, -hi, -lo))
        if low:
            k = n.math("MULTIPLY", k, n.math("GREATER_THAN", z, low[0]))
        total = n.math("MAXIMUM", total, k)
    return total


def dim(h, k):
    """Darken an sRGB hex."""
    return sum(int(((h >> s) & 255) * k) << s for s in (16, 8, 0))


def lacquer(name, color, rough, metal, seams=()):
    """Car paint: uneven coat, fine streaks along the body, panel gaps."""
    def custom(n, c, r):
        streak = n.noise(1.0, 4, n.scaled((5, 0.5, 5)), 0.65)
        c = n.mix(n.ramp(n.noise(0.45, 4), 0.32, 0.68), rgb(dim(color, 0.78)), rgb(color))
        c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.45, 0.8), 0.35), c, rgb(dim(color, 0.62)))
        r = n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", streak, 0.5), 0.18))
        gap = groove(n, seams)
        return n.mix(n.math("MULTIPLY", gap, 0.85), c, rgb(dim(color, 0.12))), r, (n.math("SUBTRACT", 1.0, gap), 0.03)

    material(name, color, rough, metal, custom=custom, wear=(STYLE["chip"], 0.45), grime=(STYLE["grime"], 0.55), bevel=0.05, grime_size=0.8)


def chrome(name, color, rough, metal):
    def custom(n, c, r):
        s = n.noise(1.0, 4, n.scaled((6, 1.2, 6)), 0.7)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.4, 0.75), 0.4), c, rgb(0x8F97AE))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.4), 0.22)), (s, 0.002)

    material(name, color, rough, metal, custom=custom, grime=(0x23242C, 0.65), bevel=0.04, grime_size=0.7)


def finishes(p, body=None, seams=(), white=()):
    """Every finish of the family for model p. Unused ones are not exported.
    body names a STYLE colour; seams and white are the gaps in the coloured
    and in the white panels."""
    _, r, k = STYLE["paint"]
    if body:
        lacquer(f"{p}.paint", STYLE[body], r, k, seams)
    lacquer(f"{p}.plate", *STYLE["plate"], white)
    chrome(f"{p}.trim", *STYLE["trim"])
    material(f"{p}.dark", *STYLE["dark"], vary=(0x2B2E34, 2, 0.8), wear=(0x70757E, 0.5), bevel=0.03)

    def tint(n, c, r):
        # The plates show faint brown and blue reflections in every window.
        k = n.ramp(n.noise(0.55, 5, rough=0.6, distort=1.2), 0.42, 0.75)
        return n.mix(n.math("MULTIPLY", k, 0.7), c, rgb(0x2C2A2E)), n.math("ADD", r, n.math("MULTIPLY", k, 0.10)), None

    material(f"{p}.visor", *STYLE["visor"], custom=tint, bevel=0)

    def ribs(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs[0]
        w = n.math("ADD", n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", x, 48.0)), 0.5), 0.5)
        return n.mix(w, rgb(0x6C748C), c), r, (w, 0.02)

    material(f"{p}.lamp.trim", *STYLE["lamp"], custom=ribs, bevel=0)

    def check(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        cell = lambda v, size: n.math("FLOOR", n.math("DIVIDE", v, size))
        odd = n.math("FLOORED_MODULO", n.math("ADD", cell(y, 0.44), cell(z, 0.30)), 2.0)
        return n.mix(odd, rgb(0x0C0C0D), rgb(0xE4E4E0)), r, None

    material(f"{p}.check.plate", 0xE4E4E0, 0.3, 0.1, custom=check, grime=(STYLE["grime"], 0.4), bevel=0)
    material(f"{p}.sign.plate", *STYLE["sign"], bevel=0.02)
    for name in ("red", "blue", "amber", "jet"):
        material(f"{p}.{name}.glow", STYLE[name][0], glow=STYLE[name][1])


def spline(points, steps):
    """Catmull-Rom through points, with steps segments between neighbours."""
    n, out = len(points), []
    for i in range(n - 1):
        a, b, c, d = (Vector(points[min(n - 1, max(0, k))]) for k in (i - 1, i, i + 1, i + 2))
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)))
    return out + [tuple(points[-1])]


def ring(half):
    """Mirror a half section that runs from the bottom centre to the top centre."""
    return half + [(-x, *rest) for x, *rest in reversed(half[1:-1])]


def solid(m, rows, mat, smooth=True, crisp=True):
    """Closed loft through rings of (x, f, z). mat is a name or f(row, column).

    Faces are turned outwards whatever the direction of the rings. Material
    borders get their own vertices, so they stay crisp."""
    pick = mat if callable(mat) else lambda i, j: mat
    pts = [[Vector((x, -f, z)) for x, f, z in r] for r in rows]
    n = len(pts[0])
    quads = [(i, j, (pts[i][j], pts[i][(j + 1) % n], pts[i + 1][(j + 1) % n], pts[i + 1][j])) for i in range(len(pts) - 1) for j in range(n)]
    c0, c1 = (sum(r, Vector()) / n for r in (pts[0], pts[-1]))
    volume = sum(a.dot(b.cross(c)) + a.dot(c.cross(d)) for _, _, (a, b, c, d) in quads)
    volume += sum(c0.dot(pts[0][(j + 1) % n].cross(pts[0][j])) + c1.dot(pts[-1][j].cross(pts[-1][(j + 1) % n])) for j in range(n))
    flip, ids = volume < 0, {}

    def vertex(i, j, name):
        key = (*(round(c, 5) for c in pts[i][j % n]), name if crisp else "")
        if key not in ids:
            ids[key] = m.v(pts[i][j % n])
        return ids[key]

    for i, j, _ in quads:
        name = pick(i, j)
        q = [vertex(i, j, name), vertex(i, j + 1, name), vertex(i + 1, j + 1, name), vertex(i + 1, j, name)]
        m.f(q[::-1] if flip else q, name, smooth)
    for i, turned, name in ((0, not flip, pick(0, 0)), (len(pts) - 1, flip, pick(len(pts) - 2, 0))):
        if sum(((p - pts[i][0]).cross(q - pts[i][0]) for p, q in zip(pts[i], pts[i][1:])), Vector()).length > 1e-3:
            row = [m.v(p) for p in pts[i]]
            m.f(row[::-1] if turned else row, name, False)


def oval(x, f, z, a, b, sides=20, tilt=0.0, power=1.0):
    """Upright ellipse ring; tilt turns it about the forward axis."""
    out = []
    for i in range(sides):
        t = i * TAU / sides
        u, w = cos(t), sin(t)
        u, w = a * math.copysign(abs(u) ** power, u), b * math.copysign(abs(w) ** power, w)
        out.append((x + u * cos(tilt) - w * sin(tilt), f, z + u * sin(tilt) + w * cos(tilt)))
    return out


def egg(m, at, r, mat, sides=16, rings=10, yaw=0.0):
    """Ellipsoid with radii (across, along, up), turned by yaw degrees."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    m.ball((0, 0, 0), r, mat, sides, rings)
    m.xf = keep


def hard(profile):
    """Lathe profile with a crisp edge at every station."""
    return [p for q in profile for p in (q, q)]


def rail(m, path, a, b, mat, sides=10):
    """Bumper or moulding: an ellipse, a across and b up, swept along path."""
    pts = [Vector((x, -f, z)) for x, f, z in path]
    rows = []
    for k, p in enumerate(pts):
        d = pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]
        side = Vector((d.y, -d.x, 0)).normalized()
        e = 0.35 if k in (0, len(pts) - 1) else 1
        rows.append([tuple(p + side * a * e * cos(i * TAU / sides) + Vector((0, 0, b * e * sin(i * TAU / sides)))) for i in range(sides)])
    solid(m, [[(x, -y, z) for x, y, z in r] for r in rows], mat)


def lamp(m, at, r, rim, lens, back=0.3, yaw=0.0):
    """Round headlamp: a rim with a domed lens, facing forward."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    m.lathe([(back, r), (-0.02, r), (-0.05, r * 0.94), (-0.02, r * 0.84), (0.02, r * 0.82)], rim, sides=16)
    m.lathe([(0.03, r * 0.82), (-0.03, r * 0.6), (-0.06, 0.0)], lens, sides=16, flow=-1)
    m.xf = keep


def plate(m, outline, thick, mat, at=(0, 0, 0), lean=0.0, bevel=0.04):
    """Fin or wing from an outline of (f, h), standing on at. lean tips the top
    towards +X: 0 is upright and 90 lies flat."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(lean), 4, "Y")
    m.prism([(-f, h) for f, h in outline], -thick / 2, thick / 2, mat, bevel=bevel)
    m.xf = keep


def hull(m, section, back, front, steps, mat, lip=(0.93, 0.80), push=0.10):
    """Loft section(f, shrink, push) from tail to nose with a rounded lip at
    each end. section returns a ring."""
    a, b = lip
    rows = [section(back, b, -push * 1.4), section(back, a, -push)]
    rows += [section(lerp(back, front, k / steps)) for k in range(steps + 1)]
    rows += [section(front, a, push), section(front, b, push * 1.4)]
    solid(m, rows, mat)


def flank(ring_, z):
    """Outermost x of a ring at height z, on the left side."""
    best = 0
    for (x0, _, z0), (x1, _, z1) in zip(ring_, ring_[1:]):
        if min(z0, z1) <= z <= max(z0, z1) and abs(z1 - z0) > 1e-6:
            best = max(best, lerp(x0, x1, (z - z0) / (z1 - z0)))
    return best


def door(m, section, low, high, mat, trim, s, out=0.03, cols=22):
    """Panel laid on the side of a body and framed by a chrome bead. low and
    high are [(f, z), ...] from back to front, with the same ends."""
    fs = [lerp(low[0][0], low[-1][0], k / cols) for k in range(cols + 1)]
    edge = lambda line, f: next(lerp(a[1], b[1], (f - a[0]) / (b[0] - a[0])) for a, b in zip(line, line[1:]) if f <= b[0] + 1e-9)
    rows = []
    for f in fs:
        r = section(f)
        rows.append([(s * (flank(r, z) + out), f, z) for z in (lerp(edge(low, f), edge(high, f), k / 6) for k in range(7))])
    ids = [[m.v((x, -f, z)) for x, f, z in r] for r in rows]
    m.grid(ids, mat, flip=s < 0)
    loop = [r[-1] for r in rows] + [rows[-1][k] for k in range(5, 0, -1)] + [r[0] for r in reversed(rows)] + [rows[0][k] for k in range(1, 6)]
    loop = [Vector((x, -f, z)) for x, f, z in loop]
    loop.append(loop[0])
    m.tube(loop, 0.05, trim, 5)


def cabin(m, top, stops, half, base, waist, pick, power=2.8, round_=1.0):
    """Greenhouse: a superellipse in plan under the roof line top, [(f, z)].
    pick(f, k) names the finish of a facet; k is 0 at the floor, 2 at the
    window sill, 3 to 5 on the windows and 6 and up on the roof."""
    mid, reach = (stops[0] + stops[-1]) / 2, (stops[-1] - stops[0]) / 2
    rows = []
    for f in stops:
        z, = curve(top, f)
        w = half * max(0.02, 1 - abs((f - mid) / reach) ** power) ** (1 / power)
        sill = min(waist, z - 0.02)
        h = z - sill
        prof = [(1.0, 0.0), (0.965, 0.05), (0.90, 0.45), (0.80, 0.76), (0.76, 0.82), (0.58, 0.95), (0.30, 0.99)]
        prof = [(lerp(a, math.sqrt(max(0, 1 - b * b)), 1 - round_), b) for a, b in prof]
        rows.append(ring([(x, f, y) for x, y in [(0, base), (w, base)] + [(w * a, sill + h * b) for a, b in prof] + [(0, z)]]))
    n = len(rows[0])
    solid(m, rows, lambda i, j: pick((stops[i] + stops[i + 1]) / 2, min(j, n - 1 - j)))


def bead(m, at, reach, power, mat, r=0.07, sides=40):
    """Chrome ring round a canopy: a superellipse with half axes reach."""
    pts = []
    for k in range(sides):
        a = k * TAU / sides
        u, w = (math.copysign(abs(v) ** (2 / power), v) for v in (cos(a), sin(a)))
        pts.append(Vector((at[0] + reach[0] * u, -(at[1] + reach[1] * w), at[2])))
    rows = []
    for p in pts:
        d = Vector((p.x - at[0], p.y + at[1], 0)).normalized()
        rows.append([m.v(p + d * r * cos(i * TAU / 6) + Vector((0, 0, r * sin(i * TAU / 6)))) for i in range(6)])
    m.grid(rows + rows[:1], mat, wrap=True)


def text(m, word, at, height, mat, depth=0.05):
    """Block capitals facing forward, for the TAXI signs."""
    strokes = {"T": [((0, 1), (0.8, 1)), ((0.4, 0), (0.4, 1))], "A": [((0, 0), (0.4, 1)), ((0.8, 0), (0.4, 1)), ((0.2, 0.35), (0.6, 0.35))],
               "X": [((0, 0), (0.8, 1)), ((0.8, 0), (0, 1))], "I": [((0.15, 0), (0.15, 1))]}
    wide = {"T": 0.8, "A": 0.8, "X": 0.8, "I": 0.3}
    gap, total = 0.26, sum(wide[c] for c in word) + 0.26 * (len(word) - 1)
    x, f, z = at
    pen, keep = -total / 2, m.xf
    for c in word:
        for (a, b), (c_, d) in strokes[c]:
            # The reader faces the car, so the word runs towards the car's left.
            p, q = Vector(((pen + a) * height, 0, b * height)), Vector(((pen + c_) * height, 0, d * height))
            v = q - p
            m.xf = keep @ Matrix.Translation(Vector((x, -f, z)) + p) @ Matrix.Rotation(-math.atan2(v.z, v.x), 4, "Y")
            t = 0.09 * height
            m.box((-t, -depth, -t), (v.length + t, 0.02, t), mat, 0)
        pen += wide[c] + gap
    m.xf = keep


def lightbar(m, at, half, r, amber, trim, axis="x"):
    """Capsule warning lamp: amber lenses between chrome bands."""
    k = half
    prof = [(-k, 0.0, amber), (-k + 0.4 * r, 0.7 * r, amber), (-k + r, r, amber)]
    cuts = [-0.62, -0.42, -0.14, 0.14, 0.42, 0.62]
    for i, c in enumerate(cuts):
        prof += [(c * k, r, trim if i % 2 == 0 else amber)] * 2
    prof += [(k - r, r, amber), (k - 0.4 * r, 0.7 * r, amber), (k, 0.0, amber)]
    m.lathe(prof, amber, axis=axis, at=(at[0], -at[1], at[2]), sides=12, caps=False)


def spot(m, at, r, trim, lens, stem=0.35):
    """Bullet spotlight on a short stalk."""
    x, f, z = at
    m.tube([(x, -f, z - stem), (x, -f, z)], 0.05, trim, 6)
    m.lathe([(-f - 1.6 * r, r * 0.92), (-f - 1.5 * r, r * 1.05), (-f + 0.3 * r, r), (-f + 1.6 * r, r * 0.55), (-f + 2.0 * r, 0.0)], trim, at=(x, 0, z), sides=12)
    m.lathe([(-f - 1.62 * r, r * 0.85), (-f - 1.8 * r, 0.0)], lens, at=(x, 0, z), sides=12, caps=False, flow=-1)


def fan(m, at, r, trim, dark, deep=0.6, blades=6, squash=(1, 1), rim=0.16):
    """Chrome intake ring with a propeller and spinner; at is the mouth."""
    x, f, z = at
    y, c = -f, (x, 0, z)
    m.lathe([(y + deep, 0.0, dark), (y + deep, r * 0.86, trim), (y + 0.10, r * 0.90), (y, r * 0.97), (y + 0.02, r * (1 + rim * 0.5)), (y + 0.18, r * (1 + rim)), (y + deep, r * (1 + rim)), (y + deep + 0.3, r * 0.9)], trim, at=c, sides=28, squash=squash, flow=1)
    m.lathe([(y + deep * 0.75, r * 0.24), (y + deep * 0.4, r * 0.22), (y - 0.02, 0.0)], trim, at=c, sides=14, flow=-1)
    keep = m.xf
    for k in range(blades):
        m.xf = keep @ Matrix.Translation((x, y + deep * 0.62, z)) @ Matrix.Diagonal((squash[0], 1, squash[1], 1)) @ Matrix.Rotation(k * TAU / blades, 4, "Y") @ Matrix.Rotation(0.55, 4, "Z")
        m.box((-0.17 * r, -0.02, r * 0.15), (0.17 * r, 0.02, r * 0.86), trim, 0)
    m.xf = keep
