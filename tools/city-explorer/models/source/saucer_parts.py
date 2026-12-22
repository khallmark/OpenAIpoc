"""Shapes, colours and materials the alien ships share, generalised from the
Alien Scout. Change the look of the whole family here.

A hull is a function surface(degrees, v, out) that returns a point. Degrees run
round the ship: 0 is the face on the UFOpaedia plate, positive to the viewer's
right. On a limpet v runs from the summit (0) to the rim (1). Veins, eyes and
slits take any such function, so they fit every hull. Dimensions are city units.
"""

from kit import *

# Every colour of the family, per ship and part. Hides are (shade, main,
# blotch, fleck, line); the line colour fills cracks and the gaps of scales.
COLOURS = {
    "alien-scout": {"hide": (0x4A3604, 0x865A06, 0x1E1502, 0xBC8416), "gold": (0xD89A20, 0xFFE9B0), "gill": (0x080103, 0x640810, 0x9E1216, 0x8C5550),
                    "lip": (0x5E0A12, 0xB0383A), "sac": (0x3A0212, 0xA60A30), "vein": (0x9A4418, 0xBC8030), "crack": (0x160204, 0x4E0A12)},
    "alien-probe": {"hide": (0x2E0E06, 0xCC461C, 0x9C200F, 0xEC7E38, 0x120403), "net": (0x4458A4, 0x7C78B2, 0x24031E), "crease": (0x1E0806, 0x5A1610)},
    "alien-destroyer": {"hide": (0x3C2416, 0x72492F, 0x4C2E1C, 0x946A48, 0x140A05), "rim": (0x1C0F08, 0xD8BC98), "crease": (0x1E0E08, 0x4A2412), "vent": (0xB89878, 0xF0E0CC)},
    "alien-mothership": {"hide": (0x4A4210, 0x8A8030, 0x584C16, 0xBEB455, 0x0C0803), "vein": (0x7A0C12, 0xC4262C), "pod": (0xC44A58, 0xE08C90, 0x24060C)},
    "alien-transporter": {"hide": (0x561A40, 0x8E3468, 0x6C2050, 0xBE669E, 0x2A0A20), "vein": (0x7A1420, 0xC84838), "bubble": (0x220A1E, 0x541E48, 0x6C3468)},
    "alien-fast-attack-ship": {"hide": (0x342606, 0x6E520E, 0x463308, 0xA08028, 0x120D03), "vein": (0x34101F, 0x6A2C42), "gill": (0x14040A, 0x6A0A14, 0xB4141C, 0x5A2A34),
                               "rock": (0x5C444A, 0xD4B8B8), "shell": (0x4A383E, 0xA88E92)},
    "alien-bomber": {"hide": (0x26321A, 0x4E5C36, 0x34442A, 0x707E50, 0x141C0C), "vein": (0x3E1A30, 0x7E4460), "bubble": (0x08201E, 0x12484A, 0x183654, 0x2C6236, 0x7E6A28), "yolk": (0x2E3206, 0x7A7E14, 0xA8A028),
                     "keel": (0x3A220E, 0x7A5428, 0x4E3416, 0xA87C48, 0x1C1006)},
    "alien-escort": {"hide": (0x5C2C56, 0x90507E, 0x74406A, 0xBC82AC, 0x3C1838), "vein": (0x4A0A10, 0x98201E), "sac": (0x4A040A, 0xB81C1C)},
    "alien-battleship": {"hide": (0x3C1018, 0x74303A, 0x501C26, 0x96505A, 0x100205), "vein": (0x5A0A0C, 0xB01C18), "petal": (0x0C0206, 0x4E0E3A, 0xB01E10, 0xE85A30), "gem": (0x0A4A14, 0x1E9A2C, 0x58C040)},
    "alien-assault-ship": {"hide": (0x342A36, 0x665A6A, 0x483C4C, 0x948896), "vein": (0x4A1838, 0x8A3C64), "neck": (0x1C0C24, 0x5A2C72, 0x341444, 0x8456A0), "sac": (0x5A0410, 0xC41C34),
                           "collar": (0x3A3038, 0xA898A0), "window": 0xAEB81E, "frame": (0x2A0E34, 0x5E3470)},
}
PALE, HOLE = 0xEDE6DA, 0x0E0506


# --------------------------------------------------------------- materials


def spread(n, vector, amount, scale):
    """Shift a texture vector by noise, for ragged edges."""
    wobble = n.new("TexNoise", {"Vector": vector, "Scale": scale, "Detail": 4}).outputs[1]
    wobble = n.new("VectorMath", {0: wobble, 1: (0.5, 0.5, 0.5)}, operation="SUBTRACT").outputs[0]
    wobble = n.new("VectorMath", {0: wobble, "Scale": amount}, operation="SCALE").outputs[0]
    return n.new("VectorMath", {0: vector, 1: wobble}, operation="ADD").outputs[0]


def streaks(n, count, along=0.12, detail=4):
    """Noise drawn out from the axis of the ship, count strands to a turn."""
    xyz = n.new("SeparateXYZ", {0: n.pos})
    turn = n.math("ARCTAN2", xyz.outputs[0], xyz.outputs[1])
    ring = [n.math("MULTIPLY", n.math(op, turn), count / TAU) for op in ("SINE", "COSINE")]
    reach = n.math("MULTIPLY", n.new("VectorMath", {0: n.pos}, operation="LENGTH").outputs["Value"], along)
    return n.noise(1.0, detail, n.new("CombineXYZ", {0: ring[0], 1: ring[1], 2: reach}).outputs[0], 0.6)


# Reliefs return (line, height): line is 1 in a crack or gap.


def pebbles(n, scale=1.5):
    h = n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.cells(scale)), 0.6), n.math("MULTIPLY", n.noise(0.6 * scale, 6, rough=0.65), 0.8))
    return None, h


def scales(n, scale, gap=0.09):
    """Plates with dark gaps and pits."""
    edge = n.cells(scale, "DISTANCE_TO_EDGE", spread(n, n.pos, 0.25 / scale, 1.2 * scale), jitter=0.75)
    pits = n.math("SUBTRACT", 1.0, n.ramp(n.math("ADD", n.cells(3.1 * scale), n.math("MULTIPLY", n.noise(1.5 * scale), 0.5)), 0.26, 0.44))
    line = n.math("MAXIMUM", n.math("SUBTRACT", 1.0, n.ramp(edge, 0.2 * gap, gap)), n.math("MULTIPLY", pits, 0.8))
    return line, n.math("SUBTRACT", n.ramp(edge, 0.0, 3 * gap), n.math("MULTIPLY", pits, 0.35))


def dimples(n, scale):
    """Close rows of small bumps."""
    h = n.math("SUBTRACT", 1.0, n.cells(scale, jitter=0.35))
    return n.math("SUBTRACT", 1.0, n.ramp(h, 0.18, 0.62)), n.math("ADD", h, n.math("MULTIPLY", n.noise(0.5 * scale, 4), 0.4))


def crackle(n, scale, width=0.05, cover=0.5):
    """Leathery skin with broken, ragged cracks."""
    edge = n.cells(scale, "DISTANCE_TO_EDGE", spread(n, n.pos, 1.1 / scale, 1.7 * scale))
    broken = n.ramp(n.noise(0.7 * scale, 3), 0.62 - 0.3 * cover, 0.72 - 0.3 * cover)
    line = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(edge, 0.25 * width, width)), broken)
    return line, n.math("SUBTRACT", n.math("MULTIPLY", n.noise(2.4 * scale, 6, rough=0.7), 0.5), line)


def hide(name, tones, relief=pebbles, depth=0.34, rough=0.5, size=1.0, shade=None, after=None, grime=0.85):
    """Mottled hull skin. size enlarges the mottling, shade(n) picks between the
    first two tones and after(n, colour, rough) adds what only one ship has."""
    dark, main, blotch, fleck, *line = tones

    def custom(n, c, r):
        gap, h = relief(n)
        c = n.mix(shade(n) if shade else n.ramp(n.noise(0.5 / size, 3), 0.25, 0.55), rgb(dark), rgb(main))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.33 / size, 6, rough=0.62, distort=0.8), 0.36, 0.66), 0.9), c, rgb(blotch))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.6 / size, 5, rough=0.7), 0.42, 0.66), 0.6), c, rgb(fleck))
        if after:
            c, r = after(n, c, r)
        if gap is not None:
            c = n.mix(n.math("MULTIPLY", gap, 0.92), c, rgb(line[0]))
            r = n.math("ADD", r, n.math("MULTIPLY", gap, 0.2))
        return c, r, (h, depth)

    material(name, main, rough, 0.0, custom=custom, grime=(0x140D03, grime), bevel=0, grime_size=1.6)


def gill(name, tones, strands=0, dark=(0.04, 0.42)):
    """Wet slit. The mask runs from 0 in the slit to 1 on the raised lip.
    strands draws that many streaks round the ship's axis. dark is where the
    black of the slit begins and ends."""
    deep, inner, outer, lip = map(rgb, tones)

    def custom(n, c, r):
        k = n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.5, 4), 0.5), 0.22))
        if strands:
            s = streaks(n, strands, 0.05)
            k = n.math("ADD", k, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 2.6))
        c = n.mix(n.ramp(k, *dark), deep, inner)
        c = n.mix(n.ramp(k, 0.45, 0.72), c, outer)
        c = n.mix(n.ramp(k, 0.80, 1.0), c, lip)
        return c, r, (s, 0.8) if strands else (n.noise(1.0, 4, n.scaled((2.4, 2.4, 0.7))), 0.12)

    material(name, tones[2], 0.2, 0.0, custom=custom, bevel=0)


def sac(name, tones):
    """Glossy bag of small cells."""

    def custom(n, c, r):
        h = n.math("SUBTRACT", 1.0, n.cells(3.0))
        return n.mix(n.ramp(h, 0.35, 0.9), rgb(tones[0]), rgb(tones[1])), r, (h, 0.22)

    material(name, tones[1], 0.24, 0.0, custom=custom, bevel=0)


def worm(name, tones, size=1.0):
    """Raised vein."""

    def custom(n, c, r):
        k = n.noise(1.3 / size, 4)
        return n.mix(n.ramp(k, 0.35, 0.65), rgb(tones[0]), rgb(tones[1])), r, (k, 0.14)

    material(name, tones[1], 0.32, 0.0, custom=custom, grime=(0x3A1406, 0.8), bevel=0, grime_size=0.8)


def web(name, tones, scale=None):
    """Net of cords over dark holes. The holes come from the mask, or from a
    cell pattern when a scale is given."""
    cord, sheen, hole = map(rgb, tones)

    def custom(n, c, r):
        if scale:
            open_ = n.ramp(n.cells(scale, "DISTANCE_TO_EDGE", spread(n, n.pos, 0.5 / scale, scale)), 0.10, 0.19)
        else:
            open_ = n.ramp(n.attr(), 0.30, 0.62)
        c = n.mix(n.ramp(n.noise(0.45, 4), 0.42, 0.66), cord, sheen)
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5.0, 3, rough=0.8), 0.45, 0.6), 0.35), c, n.mix(1.0, c, (0.35, 0.35, 0.45), "MULTIPLY"))
        c = n.mix(open_, c, n.mix(n.ramp(n.noise(0.9, 3), 0.35, 0.65), hole, n.mix(0.35, hole, sheen)))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", open_, 0.1)), (n.math("SUBTRACT", 1.0, open_), 0.3 if scale else 0.05)

    material(name, tones[0], 0.3, 0.0, custom=custom, grime=(tones[2], 0.7), bevel=0, grime_size=1.0)


def glaze(name, tones, bands=0.3):
    """Dark, polished bubble; its tones run into each other like oil on water."""

    def custom(n, c, r):
        k = n.noise(bands, 3, distort=1.4)
        c = rgb(tones[0])
        for i, tone in enumerate(tones[1:]):
            step = 0.36 + 0.24 * i / max(1, len(tones) - 2)
            c = n.mix(n.ramp(k, step, step + 0.1), c, rgb(tone))
        return c, r, (n.noise(0.8, 2), 0.05)

    material(name, tones[1], 0.1, 0.0, custom=custom, bevel=0)


def claw(name):
    material(name, PALE, 0.22, 0.0, vary=(0xB9A98C, 2, 0.5), bevel=0)


def hole(name):
    material(name, HOLE, 0.35, 0.0, vary=(0x2A1014, 2, 0.6), bevel=0)


# ------------------------------------------------------------------ shapes


def limpet(rim, profile, mounds=(), ripple=0.12, sag=(0, 0, 0, 0), under=False):
    """Surface of a disc ship.

    rim: radii at equal steps round the ship, starting at the front.
    profile: [(v, height), ...] from the summit to the rim.
    mounds: (degrees, v, radius, height); a negative height makes a crater.
    sag: how the rim leaves its plane, as cos, sin, cos 2 and sin 2 of the turn.
    under: the surface hangs below the ship, so outwards is down.
    """
    n = len(rim)

    def radius(a):
        x = (a / TAU * n) % n
        i, t = int(x), x % 1
        p, q, r, s = (rim[(i + k) % n] for k in (-1, 0, 1, 2))
        return q + 0.5 * t * (r - p + t * (2 * p - 5 * q + 4 * r - s + t * (3 * (q - r) + s - p)))

    def flat(a, v):
        return Vector((sin(a), -cos(a), 0)) * radius(a) * v

    raised = [(flat(math.radians(d), v), size, high) for d, v, size, high in mounds]

    def surface(degrees, v, out=0.0):
        a = math.radians(degrees)
        p = flat(a, v)
        z = curve(profile, v)[0] + v * v * (sag[0] * cos(a) + sag[1] * sin(a) + sag[2] * cos(2 * a) + sag[3] * sin(2 * a))
        for at, size, high in raised:
            z += high * (1 - smoothstep(0, 1, (p - at).length / size))
        p.z = z + ripple * noise.noise(p * 0.45) * smoothstep(1, 0.9, v)
        if out:
            p += normal(degrees, v) * out
        return p

    def normal(degrees, v):
        """Upward normal by differences along two fixed horizontal steps."""
        v = max(0.02, min(0.98, v))
        e = 0.02
        side = surface(degrees + math.degrees(e / v), v) - surface(degrees - math.degrees(e / v), v)
        down = surface(degrees, v + e) - surface(degrees, v - e)
        return down.cross(side).normalized() * (-1 if under else 1)

    return surface


def turned(rings, lobes, fold=None):
    """Surface of a taller ship, from the summit (v = 0) to its foot (v = 1).

    rings: (radius, height) at equal steps of v. lobes: how the outline leaves
    a circle, as cos 2, sin 2, cos 3 and sin 3 of the turn. fold(degrees, v)
    scales the radius."""
    last = len(rings) - 1
    keys = [(k, r, z) for k, (r, z) in enumerate(rings)]

    def point(degrees, v):
        a = math.radians(degrees)
        r, z = curve(keys, min(1, max(0, v)) * last)
        r = max(0, r) * (1 + lobes[0] * cos(2 * a) + lobes[1] * sin(2 * a) + lobes[2] * cos(3 * a) + lobes[3] * sin(3 * a))
        if fold:
            r *= fold(degrees, v)
        return Vector((r * sin(a), -r * cos(a), z))

    def surface(degrees, v, out=0.0):
        p = point(degrees, v)
        if out:
            w, e = max(0.03, min(0.97, v)), 0.004
            p += (point(degrees, w + e) - point(degrees, w - e)).cross(point(degrees + 0.5, w) - point(degrees - 0.5, w)).normalized() * out
        return p

    return surface


def skin(m, surface, parts, sides=96, mask=None):
    """Cover a turned surface. parts: (material, from v, to v, rows), in order."""
    turns = [360 * i / sides for i in range(sides)]
    ring = lambda v: [m.v(surface(0, v))] * sides if v in (0, 1) else [m.v(surface(d, v), mask=mask(d, v) if mask else None) for d in turns]
    row = ring(parts[0][1])
    for mat, a, b, count in parts:
        rows = [row] + [ring(lerp(a, b, k / count)) for k in range(1, count + 1)]
        m.grid(rows, mat, wrap=True, flip=True)
        row = rows[-1]


def shell(m, surface, mat, band, belly, edge=None, mask=None, sides=112, rings=26):
    """Closed hull: dome, rounded rim and shallow belly.

    edge is the material of the rim, when it differs, and mask(degrees, v)
    paints the dome. band is the thickness of the rim, belly
    [(v, height), ...] towards the axis."""
    turns = [360 * i / sides for i in range(sides)]
    rows = [[m.v(surface(0, 0))] * sides]
    for k in range(1, rings + 1):
        v = (k / rings) ** 0.85
        rows.append([m.v(surface(d, v), mask=mask(d, v) if mask else None) for d in turns])
    rim = [surface(d, 1) for d in turns]
    top = len(rows) - 1
    for v, z in [(1.008, -0.3 * band), (1.008, -0.7 * band), (0.985, -band), *belly]:
        rows.append([m.v((p.x * v, p.y * v, p.z * v * v + z)) for p in rim] if v else [m.v((0, 0, z))] * sides)
    for part, slot in ((rows[: top + 1], mat), (rows[top : top + 4], edge or mat), (rows[top + 3 :], mat)):
        m.grid(part, slot, wrap=True, flip=True)


def bowl(m, surface, mat, sides=64, rings=12, mask=None):
    """Hanging part: a surface made with under=True, open where it meets the hull."""
    rows = [[m.v(surface(0, 0))] * sides]
    for k in range(1, rings + 1):
        rows.append([m.v(surface(360 * i / sides, k / rings), mask=mask(360 * i / sides, k / rings) if mask else None) for i in range(sides)])
    m.grid(rows, mat, wrap=True)


def frame(surface, degrees, v, turn=0.0):
    """Matrix at a point of the hull: Z is outwards, X runs round the ship."""
    p = surface(degrees, v)
    z = (surface(degrees, v, 1.0) - p).normalized()
    x = surface(degrees + 0.5, v) - surface(degrees - 0.5, v)
    x = (x - z * x.dot(z)).normalized()
    return Matrix.Translation(p) @ Matrix((x, z.cross(x), z)).transposed().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, "Z")


def vein(m, surface, path, size, mat, tip=0.35, sides=6, jag=0.0):
    """Raised vein along [(degrees, v), ...]; it thins from size to size * tip.
    jag makes it as ragged as a crack."""
    pts = [tuple(lerp(p[c], q[c], k / 5) for c in (0, 1)) for p, q in zip(path, path[1:]) for k in range(5)] + [path[-1]]
    for _ in range(2):
        pts = [pts[0]] + [tuple((a[c] + 2 * b[c] + d[c]) / 4 for c in (0, 1)) for a, b, d in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
    # Even steps, longer than the vein is thick, so that no bend folds over.
    far = [0.0]
    for p, q in zip(pts, pts[1:]):
        far.append(far[-1] + (surface(*q) - surface(*p)).length)
    count = max(3, round(far[-1] / max(0.8, 1.8 * size)))
    step = far[-1] / count
    even = []
    for k in range(count + 1):
        i = max(1, next((i for i, x in enumerate(far) if x >= k * step - 1e-6), len(far) - 1))
        t = min(1, (k * step - far[i - 1]) / max(1e-6, far[i] - far[i - 1]))
        even.append(tuple(lerp(pts[i - 1][c], pts[i][c], t) for c in (0, 1)))
    line = []
    for k, (d, v) in enumerate(even):
        if jag:
            p = surface(d, v)
            shake = [jag * step * noise.noise(Vector((k * 0.83, path[0][0] * 0.37 + seed, path[0][1] * 5))) for seed in (0, 7)]
            d += shake[0] / max(0.02, (surface(d + 1, v) - p).length)
            v = min(0.99, v + shake[1] * 0.01 / max(0.002, (surface(d, v + 0.01) - surface(d, v)).length))
        line.append(surface(d, v, size * 0.25))
    m.tube(line, lambda t: size * lerp(1, tip, t) * (1 + 0.14 * sin(t * count * 1.7)), mat, sides=sides)


def eye(m, surface, degrees, v, size, mat, turn=0.0, ring=None):
    """Pale oval nodule, in a dark socket when ring names a material."""
    m.xf = frame(surface, degrees, v, turn)
    if ring:
        m.ball((0, 0, 0), (size * 1.35, size * 0.95, size * 0.28), ring, sides=12, rings=6)
    m.ball((0, 0, 0), (size, size * 0.62, size * 0.4), mat, sides=10, rings=6)
    m.xf = Matrix()


def bubble(m, surface, degrees, v, size, mat, collar, turn=0.0):
    """Dome of radii (along, across, high) in a raised collar. With turn 0 the
    long side runs from the ship's left to its right."""
    m.xf = frame(surface, degrees, v, turn - degrees)
    n = 20 if size[0] > 2.5 else 14
    m.ball((0, 0, 0), size, mat, sides=n, rings=n // 2 + 1)
    ring = [Vector((size[0] * 1.03 * cos(k * TAU / n), size[1] * 1.03 * sin(k * TAU / n), 0.05)) for k in range(n + 1)]
    m.tube(ring, 0.09 * (size[0] + size[1]) ** 0.7 + 0.08, collar, sides=5, caps=False)
    m.xf = Matrix()


def slits(m, surface, degrees, v, size, mat, count=3, turn=0.0):
    """Row of narrow parallel openings."""
    m.xf = frame(surface, degrees, v, turn)
    for k in range(count):
        x = (k - (count - 1) / 2) * size * 0.62
        m.box((x - size * 0.17, -size * 0.6, -0.4), (x + size * 0.17, size * 0.6, 0.12), mat, bevel=0.05)
    m.xf = Matrix()


def finish(m):
    """Put the origin at mid height, then bake."""
    z = [p.z for p in m.verts]
    mid = Vector((0, 0, (min(z) + max(z)) / 2))
    m.verts = [p - mid for p in m.verts]
    bake([m.object()], 1024, occlusion=4)
