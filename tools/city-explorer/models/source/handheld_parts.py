"""Colours, surfaces and parts shared by all handheld weapons.

PALETTE is the one place to change the look of the whole family. A weapon
asks for its surfaces by name with paint().
"""

from kit import *

# ---------------------------------------------------------------- surfaces


def _relief(pattern, dark, lo, hi, depth, dull=0.18):
    """Colour and bump from one pattern: dark where it is low."""

    def custom(n, c, r):
        k = n.ramp(pattern(n), lo, hi)
        return n.mix(k, rgb(dark), c), n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, k), dull)), (k, depth)

    return custom


def _plates(scale, stretch=(1, 1, 1)):
    return lambda n: n.cells(scale, "DISTANCE_TO_EDGE", n.scaled(stretch))


def _spots(scale, stretch=(1, 1, 1)):
    return lambda n: n.cells(scale, "F1", n.scaled(stretch))


def _grain(scale, stretch=(1, 1, 1), detail=3, distort=0.0):
    return lambda n: n.noise(scale, detail, n.scaled(stretch), 0.55, distort)


def _ripples(scale, middle, flat):
    """Ripples that run along the Y axis all the way round a flattened body.
    middle is the height of its centre and flat its height over its width."""

    def pattern(n):
        x = n.new("SeparateXYZ", {0: n.pos})
        u, w = n.math("MULTIPLY", x.outputs[0], flat), n.math("SUBTRACT", x.outputs[2], middle)
        q = n.math("MAXIMUM", 0.05, n.math("SQRT", n.math("ADD", n.math("MULTIPLY", u, u), n.math("MULTIPLY", w, w))))
        v = n.new("CombineXYZ", {0: n.math("DIVIDE", u, q), 1: n.math("MULTIPLY", x.outputs[1], 0.24), 2: n.math("DIVIDE", w, q)})
        return n.noise(scale, 4, v.outputs[0], 0.55, 0.5)

    return pattern


def _creases(n):
    """Folds that run out from the middle of a mouth on the Y axis."""
    x = n.new("SeparateXYZ", {0: n.pos})
    turn = n.math("ARCTAN2", x.outputs[2], x.outputs[0])
    v = n.new("CombineXYZ", {0: n.math("MULTIPLY", turn, 5.0), 1: n.math("MULTIPLY", x.outputs[1], 1.3), 2: 0.0})
    return n.noise(1.6, 4, v.outputs[0], 0.6)


def _knurl(n, c, r):
    x = n.new("SeparateXYZ", {0: n.scaled((1, 1, 1))})
    a = n.math("ADD", n.math("MULTIPLY", x.outputs[0], 7.0), n.math("MULTIPLY", x.outputs[1], 7.0))
    d = n.math("SUBTRACT", n.math("MULTIPLY", x.outputs[0], 7.0), n.math("MULTIPLY", x.outputs[1], 7.0))
    z = n.math("MULTIPLY", x.outputs[2], 7.0)
    ridge = lambda v: n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", v), 0.5))
    h = n.math("MULTIPLY", ridge(n.math("ADD", a, z)), ridge(n.math("SUBTRACT", d, z)))
    return n.mix(n.ramp(h, 0.0, 0.2), rgb(0x0B0B0D), c), r, (h, 0.12)


GRIME, SHINE = (0x26262C, 0.7), (0xF0F2F6, 0.6)
# name: (slot, colour, roughness, metal, more settings of kit.material)
PALETTE = {
    # Metals and polymers
    "black": ("dark", 0x1B1C21, 0.36, 0.6, dict(vary=(0x24262C, 1.8, 0.7), wear=(0x71757D, 0.75))),
    "steel": ("trim", 0xB4B8C2, 0.27, 1.0, dict(vary=(0x8E95A4, 1.5, 0.6), grime=GRIME, wear=SHINE, scratch=0.35, grime_size=0.5)),
    "brass": ("plate", 0x9A845A, 0.32, 1.0, dict(grime=(0x1A140A, 0.8), grime_size=0.3)),
    "shells": ("plate", 0xE0B93A, 0.26, 1.0, dict(vary=(0xB98A20, 2.0, 0.5), grime=(0x33240A, 0.85), grime_size=0.25, bevel=0.03)),
    "blued": ("plate", 0x2C2C3C, 0.32, 0.70, dict(vary=(0x1D1D28, 1.6, 0.7), wear=(0x8C90A8, 0.7), scratch=0.2)),
    "bronze": ("plate", 0xA8987A, 0.34, 0.85, dict(vary=(0x857353, 1.1, 0.7), grime=(0x2A2114, 0.7), wear=(0xE6DCC2, 0.5), scratch=0.2)),
    "sight": ("trim", 0x9A9DA6, 0.55, 0.6, dict(vary=(0x82858E, 2.0, 0.5), wear=(0xD8DAE0, 0.5))),
    # Handles
    "knurl": ("grip", 0x26272B, 0.72, 0.0, dict(custom=_knurl, bevel=0.04)),
    "rubber": ("grip", 0x2C2C2F, 0.36, 0.25, dict(vary=(0x17171A, 2.4, 0.6), wear=(0x8E8E92, 0.55), grime=(0x060607, 0.7), grime_size=0.35)),
    "ribbed": ("grip", 0xAA9D86, 0.48, 0.0, dict(vary=(0x82765F, 1.7, 0.6), grime=(0x1E1812, 1.0), grime_size=0.28, wear=(0xEDE4D2, 0.6), bevel=0.03)),
    # Paint, glass and light
    "sand": ("paint", 0xD6CBAE, 0.52, 0.1, dict(custom=_relief(_grain(2.2, detail=8), 0x9A8A68, 0.30, 0.60, 0.0, 0.05), wear=(0xF2EAD2, 0.6), grime=(0x4A3B24, 0.5), grime_size=0.4)),
    "red": ("paint", 0xB3170F, 0.33, 0.1, dict(vary=(0x7E0C08, 1.3, 0.6), wear=(0xE98A78, 0.45), grime=(0x240504, 0.6), grime_size=0.4)),
    "crimson": ("paint", 0x7E0F0C, 0.26, 0.35, dict(vary=(0x4E0706, 1.1, 0.6), wear=(0xC9594C, 0.5), grime=(0x140202, 0.7), grime_size=0.4)),
    "oxblood": ("paint", 0x55201F, 0.34, 0.15, dict(vary=(0x34100F, 1.2, 0.6), wear=(0xA9625C, 0.5), grime=(0x100303, 0.6), grime_size=0.4)),
    "green": ("paint", 0x2E5F0A, 0.34, 0.15, dict(vary=(0x1F4507, 1.2, 0.6), wear=(0xA9C88A, 0.5), grime=(0x0E1A05, 0.6), grime_size=0.4)),
    "yellow": ("paint", 0xE9C516, 0.34, 0.15, dict(vary=(0xB9900E, 1.4, 0.5), wear=(0xFFF3A8, 0.5), grime=(0x3E2C05, 0.7), grime_size=0.3)),
    "lens": ("visor", 0x0B0C12, 0.07, 0.35, dict(vary=(0x1C1D22, 0.8, 0.5), bevel=0.0)),
    # Grown surfaces
    "flesh": ("hide", 0x9C2D20, 0.42, 0.0, dict(custom=_relief(_grain(3.0, (1, 0.6, 1), 5, 0.6), 0x2B0705, 0.32, 0.58, 0.10), vary=(0x6E170F, 0.9, 0.6))),
    "lip": ("gill", 0xE7B3A4, 0.38, 0.0, dict(custom=_relief(_creases, 0x6B1B14, 0.30, 0.55, 0.16))),
    "fur": ("hide", 0x9A8C90, 0.62, 0.0, dict(custom=_relief(_ripples(7.0, 1.33, 0.56), 0x3B3038, 0.36, 0.56, 0.10), vary=(0x6F6168, 0.8, 0.6))),
    "bone": ("claw", 0xE6D3C3, 0.42, 0.0, dict(vary=(0xB79C8A, 1.1, 0.7), grime=(0x4A2C22, 0.8), grime_size=0.5)),
    "ivory": ("claw", 0xDCCFB8, 0.38, 0.0, dict(custom=_relief(_plates(1.1), 0xA08C72, 0.0, 0.05, 0.05), grime=(0x3A2A1C, 0.6), grime_size=0.7)),
    "hair": ("dark", 0x0F0E0E, 0.60, 0.0, dict(vary=(0x211E1D, 2.0, 0.6))),
    "meat": ("gill", 0x9A1B26, 0.26, 0.0, dict(custom=_relief(_grain(5.5, (1, 0.7, 1), 5, 1.2), 0x260306, 0.38, 0.60, 0.12), vary=(0xC4505C, 3.2, 0.35))),
    "scales": ("hide", 0x8A7C9A, 0.34, 0.15, dict(custom=_relief(_plates(5.2, (0.8, 1.7, 0.8)), 0x3A2F4C, 0.0, 0.20, 0.05), vary=(0xB8AEC2, 0.7, 0.6))),
    "shell": ("plate", 0xB2B4BC, 0.24, 0.35, dict(custom=_relief(_plates(1.05, (1, 0.8, 1)), 0x17171C, 0.0, 0.08, 0.10), vary=(0x6C6E78, 0.55, 0.8))),
    "leather": ("hide", 0x37343C, 0.44, 0.0, dict(custom=_relief(_plates(4.6, (1, 1.2, 1)), 0x0E0D11, 0.0, 0.18, 0.06), vary=(0x57525E, 0.6, 0.6))),
    "spotted": ("hide", 0x94502A, 0.44, 0.0, dict(custom=_relief(_spots(2.3, (1, 0.6, 1)), 0x1C0B05, 0.24, 0.50, 0.07), vary=(0xC2441A, 0.9, 0.6))),
    "comb": ("skin", 0xA84E58, 0.30, 0.0, dict(custom=_relief(_plates(4.8, (1, 0.9, 1)), 0x1E060A, 0.24, 0.05, 0.12), vary=(0xD08A8A, 1.0, 0.4))),
    "pink": ("skin", 0x96505F, 0.36, 0.0, dict(custom=_relief(_grain(9.0, detail=4), 0x34101C, 0.34, 0.58, 0.05), vary=(0xC08490, 1.4, 0.4))),
    "vein": ("vein", 0xC41414, 0.30, 0.0, dict(bevel=0.0)),
    "jade": ("hide", 0x4C8467, 0.40, 0.2, dict(custom=_relief(_plates(4.2, (1, 1.4, 1)), 0x1C3A2B, 0.0, 0.14, 0.04), vary=(0x2C5A44, 0.7, 0.7), wear=(0xA7D0B8, 0.4))),
    "pebbled": ("grip", 0x6A7656, 0.42, 0.0, dict(custom=_relief(_plates(8.5), 0x10140C, 0.0, 0.24, 0.08))),
}


def paint(model, *names):
    """Create the named surfaces for one model. The first use of a slot is
    called <model>.<slot>; another one also carries its palette name."""
    out, used = [], {n.split(".")[-1] for n in PAINT}
    for name in names:
        slot, color, rough, metal, more = PALETTE[name]
        full = f"{model}.{name}.{slot}" if slot in used else f"{model}.{slot}"
        material(full, color, rough, metal, **{"bevel": 0.05, **more})
        used.add(slot)
        out.append(full)
    return out[0] if len(out) == 1 else out


# --------------------------------------------------------------- blueprints


class Plan:
    """Maps a side-view blueprint to model axes. The grip is the origin."""

    def __init__(self, scale, grip):
        self.scale, self.grip = scale, grip

    def y(self, px):
        return (px - self.grip[0]) / self.scale

    def z(self, py):
        return (self.grip[1] - py) / self.scale

    def r(self, px):
        return px / self.scale

    def at(self, px, py, x=0.0):
        """x is in blueprint pixels too, positive to the holder's left."""
        return (x / self.scale, self.y(px), self.z(py))

    def outline(self, points):
        return [(self.y(a), self.z(b)) for a, b in points]


# ---------------------------------------------------------------- geometry


def loft(m, rows, mat, ends=(True, True), smooth=True):
    """Skin rings of points. The winding is chosen so faces point outwards.

    mat is a name or a function of (row, column); a ring may fold back into
    the shape to make a bore."""
    pts = [[Vector(p) for p in row] for row in rows]
    n, total = len(pts[0]), 0.0
    for a, b in zip(pts, pts[1:]):
        for i in range(n):
            j = (i + 1) % n
            total += a[i].dot(a[j].cross(b[j])) + a[i].dot(b[j].cross(b[i]))
    for row, way in ((pts[0], -1), (pts[-1], 1)):
        c = sum(row, Vector()) / n
        total += way * sum(c.dot(row[i].cross(row[(i + 1) % n])) for i in range(n))
    flip = total < 0
    ids = [[m.v(p) for p in row] for row in pts]
    pick = mat if callable(mat) else lambda k, i: mat
    for k, (a, b) in enumerate(zip(ids, ids[1:])):
        for i in range(n):
            j = (i + 1) % n
            q = (a[i], a[j], b[j], b[i])
            m.f(q[::-1] if flip else q, pick(k, i), smooth)
    if ends[0]:
        m.cap(ids[0], pick(0, 0), flip=not flip)
    if ends[1]:
        m.cap(ids[-1], pick(len(ids) - 2, 0), flip=flip)
    return pts


def turned(m, profile, mat, at=(0, 0, 0), sides=20, squash=(1, 1), power=1.0, axis="y", ends=(True, True)):
    """Revolve [(along, radius[, material])]. Unlike kit's lathe it may start
    or end anywhere, so a profile can run into a bore. Repeat a station for a
    hard edge."""
    rows, mats = [], []
    for h, q, *s in profile:
        row = []
        for i in range(sides):
            a = (i + 0.5) * TAU / sides
            u, w = cos(a), sin(a)
            if power != 1:
                k = (abs(u) ** (2 / power) + abs(w) ** (2 / power)) ** (-power / 2)
                u, w = u * k, w * k
            u, w = u * q * squash[0], w * q * squash[1]
            row.append(Vector(at) + Vector({"x": (h, u, w), "y": (u, h, w), "z": (u, w, h)}[axis]))
        rows.append(row)
        mats.append(s[0] if s else mat)
    return loft(m, rows, lambda k, i: mats[k], (ends[0] and profile[0][1] > 1e-3, ends[1] and profile[-1][1] > 1e-3))


def carve(m, profile, cutters, mat, at=(0, 0, 0), sides=40, arc=None, squash=(1, 1)):
    """Revolve a closed [(along Y, radius)] section and cut windows out of it.

    A cutter is (centre, half size, turn about Y in degrees): an elongated
    hole with round ends that points outwards. arc limits the section to that
    many degrees either side of the top."""
    bm = bmesh.new()
    turns = [i * TAU / sides for i in range(sides)] if arc is None else [math.radians(lerp(-arc, arc, i / sides)) for i in range(sides + 1)]
    rings = [[bm.verts.new((at[0] + r * sin(a) * squash[0], at[1] + h, at[2] + r * cos(a) * squash[1])) for h, r in profile] for a in turns]
    n = len(profile)
    for i in range(sides):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if arc is not None:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def temporary(b, name):
        me = bpy.data.meshes.new(name)
        b.to_mesh(me)
        b.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    body, tools = temporary(bm, "carve"), []
    for (cx, cy, cz), (width, length, depth), turn in cutters:
        b = bmesh.new()
        edge = min(width, length)
        points = []
        for i in range(12):
            a = (i + 0.5) * TAU / 12
            u, w = edge * cos(a), edge * sin(a)
            points.append((u + math.copysign(width - edge, u), w + math.copysign(length - edge, w)))
        low, high = ([b.verts.new((u, w, d)) for u, w in points] for d in (-depth, depth))
        b.faces.new(low[::-1])
        b.faces.new(high)
        for i in range(12):
            j = (i + 1) % 12
            b.faces.new((low[i], low[j], high[j], high[i]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.transform(Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(turn), 4, "Y"))
        tools.append(temporary(b, "cutter"))
        mod = body.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", tools[-1]
    done = bmesh.new()
    done.from_object(body, bpy.context.evaluated_depsgraph_get())
    for ob in (body, *tools):
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(done, verts=done.verts, dist=1e-4)
    # Separate the hard edges, so the round faces can be shaded smooth.
    bmesh.ops.split_edges(done, edges=[e for e in done.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.6])
    m.bm(done, mat)


def strip(m, path, wide, thick, mat):
    """Flat metal strap that follows points in the YZ plane, such as a
    trigger guard. wide is across the weapon."""
    pts, rows = [Vector(p) for p in path], []
    for k, p in enumerate(pts):
        a = (p - pts[k - 1]).normalized() if k else None
        b = (pts[k + 1] - p).normalized() if k + 1 < len(pts) else None
        d = ((a or b) + (b or a)).normalized()
        side = Vector((0, -d.z, d.y)) * thick / 2 / max(0.5, d.dot(a or b))
        x = Vector((wide / 2, 0, 0))
        rows.append([p - x - side, p + x - side, p + x + side, p - x + side])
    loft(m, rows, mat, smooth=False)


# ------------------------------------------------------------------ handles


def pistol_grip(m, top, bottom, r, mat, lobes=4.5, base=None):
    """Upright grip with finger grooves, as on the M4000."""
    a, b = Vector(top), Vector(bottom)
    m.tube([a.lerp(b, i / 16) for i in range(17)], lambda t: r * (0.94 + 0.11 * sin(t * TAU * lobes) + 0.10 * t), mat, sides=12,
           shape=lambda t, w: 0.74 + 0.30 * abs(sin(w)))
    if base:
        d = (b - a).normalized()
        m.tube([b - d * 0.04, b + d * 0.10], r * 1.12, base, sides=12, shape=lambda t, w: 0.80 + 0.30 * abs(sin(w)))


def ribbed_grip(m, plan, stations, back, front, ribs=12, sides=16):
    """Curved grip with fine ribs behind a dark front strap.

    stations: [(front x, front y, rear x, rear y, half width)] in blueprint
    pixels, from the top down."""
    keys = [(i / (len(stations) - 1), *s) for i, s in enumerate(stations)]
    rows, steps = [], ribs * 3
    for k in range(steps + 1):
        fx, fy, bx, by, wide = curve(keys, k / steps)
        f, b = Vector(plan.at(fx, fy)), Vector(plan.at(bx, by))
        swell = 1.0 if k % 3 else 0.90
        row = []
        for i in range(sides):
            a = i * TAU / sides
            q = swell if cos(a) < 0.5 else 1.0
            row.append((f + b) / 2 + (f - b) / 2 * cos(a) * (abs(cos(a)) ** -0.25 if abs(cos(a)) > 0.05 else 1) * q + Vector((plan.r(wide) * sin(a) * q, 0, 0)))
        rows.append(row)
    strap = {i for i in range(sides) if cos((i + 0.5) * TAU / sides) > 0.55}
    loft(m, rows, lambda k, i: front if i in strap else back)


# The studded grip the original artists put on six weapons, measured on plate
# W26: front x, front y, rear x, rear y, half width, from the neck.
STUDDED = [(-11, 0, 10, 0, 7), (-13, 9, 17, 10, 8), (-5, 21, 32, 19, 10.5), (5, 29, 40, 29, 12), (14, 37, 46, 37, 12.5), (14, 42, 49, 41, 12),
           (23, 45, 52, 44, 11), (23, 52, 59, 50, 12.5), (17, 60, 61, 54, 14.5), (15, 65, 59, 56, 13.5)]


def studded_grip(m, plan, neck, size, mat, turn=0.0):
    """neck is the middle of its top in blueprint pixels. Returns the point
    where a fist closes, in the same pixels."""
    c, s = cos(math.radians(turn)), sin(math.radians(turn))
    put = lambda x, y: (neck[0] + size * (x * c + y * s), neck[1] + size * (y * c - x * s))
    rows, keys = [], [(i / (len(STUDDED) - 1), *k) for i, k in enumerate(STUDDED)]
    for k in range(22):
        fx, fy, bx, by, wide = curve(keys, k / 21)
        f, b = Vector(plan.at(*put(fx, fy))), Vector(plan.at(*put(bx, by)))
        q = 1.0 + 0.075 * cos(k / 21 * TAU * 4 + 0.6)
        rows.append([(f + b) / 2 + ((f - b) / 2 * cos(a) + Vector((plan.r(wide * size) * sin(a), 0, 0))) * q for a in [i * TAU / 18 for i in range(18)]])
    loft(m, rows, mat)
    # Square studs in staggered rows.
    e = min(0.115, plan.r(2.5 * size))
    for k in range(2, 20, 2):
        mid = sum(rows[k], Vector()) / 18
        for i in range((k // 2) % 2, 18, 2):
            p = rows[k][i]
            u = (rows[k][(i + 1) % 18] - rows[k][i - 1]).normalized()
            v = (rows[k + 1][i] - rows[k - 1][i]).normalized()
            out = u.cross(v).normalized()
            if out.dot(p - mid) < 0:
                out = -out
            base = [p - out * e * 0.3 + (u * x + v * y) * e for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            top = [q.lerp(p, 0.45) + out * e * 0.62 for q in base]
            loft(m, [base, top], mat, smooth=False)
    return put(22, 31)


def fore_handle(m, top, bottom, r, mat, trim):
    """Straight front handle between two metal collars."""
    a, b = Vector(top), Vector(bottom)
    down = lambda t: a.lerp(b, t)
    m.tube([down(0), down(0.05), down(0.93), down(0.97)], r, mat, sides=14)
    m.tube([down(-0.03), down(0.06)], r * 1.14, trim, sides=14)
    m.tube([down(0.91), down(0.94), down(1.0), down(1.04)], lambda t: r * [1.06, 1.24, 1.24, 1.0][round(t * 3)], trim, sides=14)


def trigger(m, guard, blade, mat, trim, r=0.055):
    m.tube(guard, r, mat, sides=6)
    m.tube(blade, r * 0.9, trim, sides=6)


def bolts(m, places, r, mat, axis="x", sides=8):
    """Domed bolt heads. places: [(point, outward sign)]."""
    for p, s in places:
        h = {"x": p[0], "y": p[1], "z": p[2]}[axis]
        at = {"x": (0, p[1], p[2]), "y": (p[0], 0, p[2]), "z": (p[0], p[1], 0)}[axis]
        turned(m, [(h - s * r * 0.4, r), (h + s * r * 0.35, r), (h + s * r * 0.7, r * 0.6), (h + s * r * 0.7, 0)], mat, at=at, sides=sides, axis=axis)


# -------------------------------------------------------------------- output

# A left hand under a fore-end: palm up, knuckles to the right, thumb forward.
CRADLE = ((-0.62, 0.0, 0.78), (0, -1, 0))


def finish(m, support, muzzle, palm=((0, -1, 0), (0, 0, 1)), size=1024, occlusion=1.2):
    """Bake and add the three attachment points. The grip is the origin.

    grip and support are where a fist closes. Their forward is the way the
    knuckles point and their up is the thumb side, like grip_r and grip_l on
    an agent, so a left hand can take the support point's place directly."""
    ob = m.object()
    bake([ob], size, occlusion=occlusion)
    socket("grip", (0, 0, 0), ob, aim=(0, -1, 0))
    socket("support", support, ob, aim=palm[0], up=palm[1])
    socket("muzzle", muzzle, ob, aim=(0, -1, 0))
