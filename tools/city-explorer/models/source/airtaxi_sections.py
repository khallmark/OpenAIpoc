"""Half-built Airtaxis of the flyer factory (25FLYER, map sprites 189 to 220).

The hull before its canopy and doors are fitted, cut where the assembly line
splits it. Body lines and fittings follow the finished craft in airtaxi.py;
the open cockpit, the seats and the frames and machinery of the cut faces
follow the map sprites. Every piece is closed, so a cut shows a wall and not
the inside of a shell.

The Battlescape draws the taxi at 10.9 map units per unit, so one map tile is
TILE units. A piece stops GAP short of the tile edge where it is cut, which
leaves room for what stands out of the wall."""

from city_vehicle_parts import *
from airtaxi import BODY, SEAMS

USES = ["city_vehicle_parts.py", "airtaxi.py"]
TILE = 24 / 10.9
GAP = 0.28
SIDE = 1.08
COCKPIT = (-3.55, 1.75)  # where the canopy will stand
FLOOR = 0.62
WIDE = 1.42  # half width of the cockpit


def names(p):
    return {n: f"{p}.{slot}" for n, slot in (
        ("paint", "paint"), ("trim", "trim"), ("dark", "dark"), ("lamp", "lamp.trim"), ("red", "red.glow"),
        ("seat", "seat.suit"), ("frame", "frame.plate"), ("cut", "cut.dark"), ("copper", "copper.trim"))}


def finish(p):
    finishes(p, "taxi", SEAMS)
    material(f"{p}.seat.suit", 0x6E3B22, 0.58, 0.0, vary=(0x452314, 3, 0.6), wear=(0xA0704C, 0.4), bevel=0.05)
    material(f"{p}.frame.plate", 0x666A70, 0.48, 0.65, vary=(0x3E4147, 2, 0.7), wear=(0xA4AAB2, 0.5), grime=(STYLE["grime"], 0.5), bevel=0.03)
    material(f"{p}.cut.dark", 0x222327, 0.72, 0.3, vary=(0x34363E, 3, 0.6), bevel=0)
    material(f"{p}.copper.trim", 0x8C4C28, 0.36, 0.8, vary=(0x5C3018, 4, 0.6), wear=(0xC88A5A, 0.4), bevel=0.03)
    return names(p)


def tub(f):
    """Half width of the cockpit at f, and how far it has opened there."""
    a, b = COCKPIT
    if not a < f < b:
        return 0.0, 0.0
    mid, reach = (a + b) / 2, (b - a) / 2
    return WIDE * (1 - abs((f - mid) / reach) ** 2.6) ** (1 / 2.6), min(1.0, (f - a) / 0.1, (b - f) / 0.1)


# The body of the finished craft has 22 points to the hood edge. Then come
# the deck, the rim of the cockpit, the foot of its wall and its floor.
HALF = 26


def section(f, shrink=1.0, push=0.0):
    w, low, fx, fz, hx, hz, c = curve(BODY, f)
    half = spline([(0, low), (w * 0.62, low), (w * 0.90, low + 0.10), (w * 0.985, lerp(low, fz, 0.28)), (w, lerp(low, fz, 0.62)),
                   (fx + 0.36, fz - 0.22), (fx, fz), (fx - 0.32, lerp(hz, fz, 0.66))], 3)
    wide, k = tub(f)
    rim, floor = lerp(hx * 0.5, wide, k), lerp(c, FLOOR, k)
    half += [(lerp(hx, max(hx, wide + 0.16), k), hz), (rim, lerp(c, hz, k)), (rim - 0.05 * k, floor), (0, floor)]
    return ring([(x * shrink, f + push, 0.9 + (z - 0.9) * shrink) for x, z in half])


def reach(f, x):
    """Lowest and highest point of the body at f, x units from the middle."""
    r = section(f)
    hits = [lerp(z0, z1, (x - x0) / (x1 - x0)) for (x0, _, z0), (x1, _, z1) in zip(r, r[1:] + r[:1]) if min(x0, x1) <= x <= max(x0, x1) and abs(x1 - x0) > 1e-9]
    return (min(hits), max(hits)) if hits else (0.0, 0.0)


def chassis(n, fins=(-1, 1), sill=False):
    """The whole craft as it stands on the line, before any cut. fins lists the
    sides that have their tail fin, and sill adds the one under the left pod."""
    m = Mesh("whole")
    paint, trim, dark, frame, seat = n["paint"], n["trim"], n["dark"], n["frame"], n["seat"]
    a, b = COCKPIT
    stops = sorted({round(lerp(-7.20, 6.20, k / 20), 4) for k in range(21)} | {a, a + 0.1, a + 0.3, b - 0.3, b - 0.1, b})
    rows = [section(-7.20, 0.80, -0.14), section(-7.20, 0.93, -0.10), *(section(f) for f in stops), section(6.20, 0.93, 0.10), section(6.20, 0.80, 0.14)]
    count, at = len(rows[0]), [-7.20, -7.20, *stops, 6.20, 6.20]

    def skin(i, j):
        # The last two strips of a half are the deck, or the wall and the floor of the cockpit.
        return dark if min(j, count - 1 - j) >= HALF - 3 and (tub(at[i])[1] or tub(at[i + 1])[1]) else paint

    solid(m, rows, skin)

    # Coaming round the open cockpit, and the bare frame of the windscreen.
    edge = [(tub(f)[0] + 0.03, f, curve(BODY, f)[5] + 0.03) for f in (lerp(a + 0.02, b - 0.02, k / 16) for k in range(17))]
    loop = edge + [(-x, f, z) for x, f, z in reversed(edge)]
    m.tube([(x, -f, z) for x, f, z in loop + loop[:1]], 0.06, trim, 5)
    for s in (-1, 1):
        m.tube([(s * 1.20, -1.30, 1.98), (s * 1.02, -1.08, 2.50)], 0.045, frame, 6)
    m.tube([(-1.02, -1.08, 2.50), (-0.5, -0.98, 2.56), (0.5, -0.98, 2.56), (1.02, -1.08, 2.50)], 0.045, frame, 6)

    # Two seats in front, a bench behind, the dash and its wheel.
    for x in (-0.66, 0.66):
        m.box((x - 0.50, -0.55, FLOOR - 0.05), (x + 0.50, 0.55, FLOOR + 0.42), seat, 0.10)
        m.box((x - 0.50, 0.45, FLOOR + 0.30), (x + 0.50, 0.78, 2.40), seat, 0.10, taper=lambda p: (p.x, p.y + 0.16 * (p.z - 1.0), p.z))
        m.box((x - 0.30, 0.60, 2.30), (x + 0.30, 0.86, 2.58), seat, 0.08, taper=lambda p: (p.x, p.y + 0.16 * (p.z - 1.0), p.z))
    m.box((-1.00, 2.55, FLOOR - 0.05), (1.00, 3.10, FLOOR + 0.40), seat, 0.10)
    m.box((-0.85, 2.95, FLOOR + 0.28), (0.85, 3.20, 2.06), seat, 0.10)
    m.box((-1.18, -1.62, FLOOR - 0.05), (1.18, -1.22, 1.84), frame, 0.08)
    m.box((-0.16, -1.30, FLOOR - 0.05), (0.16, 0.60, FLOOR + 0.30), frame, 0.05)
    m.tube([(0.66, -1.24, 1.50), (0.66, -0.92, 1.66)], 0.05, dark, 6)
    m.lathe([(-0.94, 0.30), (-0.88, 0.30)], dark, at=(0.66, 0, 1.68), sides=14)
    for k in range(3):
        m.lathe([(-1.24, 0.09), (-1.16, 0.09)], n["copper"], at=(-0.95 + 0.34 * k, 0, 1.58), sides=10)

    # Hood ridge that swells into the round jet intake.
    rows = [oval(0, f, z, u, v, 20) for f, u, v, z in [(1.9, 0.20, 0.10, 1.80), (3.2, 0.42, 0.34, 1.62), (4.6, 0.62, 0.58, 1.42), (5.7, 0.76, 0.74, 1.28), (6.2, 0.80, 0.78, 1.24)]]
    solid(m, rows, paint)
    fan(m, (0, 6.98, 1.22), 0.82, trim, dark, deep=0.8, blades=8, rim=0.14)
    solid(m, [oval(0, f, 0.78, u, v, 20, power=0.7) for f, u, v in ((5.5, 1.75, 0.34), (6.42, 1.62, 0.32), (6.44, 1.55, 0.26))], dark)
    half = spline([(0.72, 6.74, 0.72), (1.6, 6.78, 0.66), (2.25, 6.55, 0.62), (2.68, 5.95, 0.64), (2.80, 5.1, 0.66)], 3)
    for s in (-1, 1):
        rail(m, [(s * x, f, h) for x, f, h in half], 0.07, 0.07, trim, 6)
    half = spline([(0, 7.06, 0.30), (1.0, 7.02, 0.30), (2.0, 6.80, 0.30), (2.70, 6.25, 0.30), (2.96, 5.5, 0.31), (2.84, 4.7, 0.32)], 3)
    rail(m, [(-x, f, h) for x, f, h in reversed(half[1:])] + half, 0.50, 0.27, trim, 12)
    solid(m, [oval(0, f, 0.34, u, v, 24, power=0.6) for f, u, v in ((4.6, 2.55, 0.20), (6.2, 2.45, 0.24), (6.75, 2.0, 0.22))], trim)

    for s in (-1, 1):
        solid(m, [oval(s * x, f, z, r, r, 20) for f, x, z, r in ((4.6, 2.04, 1.52, 0.38), (5.8, 2.00, 1.42, 0.54), (6.55, 1.98, 1.32, 0.55), (6.80, 1.98, 1.30, 0.53))], paint)
        lamp(m, (s * 1.98, 6.86, 1.30), 0.51, trim, n["lamp"], 0.12)
        for k in range(4):
            f = 4.55 + 0.24 * k
            m.box((s * 1.05 - 0.26, -f - 0.05, 1.42 - 0.10 * k), (s * 1.05 + 0.26, -f + 0.05, 1.64 - 0.10 * k), dark, 0.02)
        # The door is not hung yet: its opening shows the frame and two pipes.
        low = [(-3.35, 0.72), (-3.0, 0.46), (-2.3, 0.30), (4.7, 0.26), (5.05, 0.44)]
        high = [(-3.35, 1.02), (-3.0, 1.34), (-2.2, 1.56), (1.5, 1.72), (4.0, 1.62), (4.7, 1.46), (5.05, 1.20)]
        door(m, section, low, high, n["cut"], frame, s)
        for f in (-2.6, -1.15, 0.3, 1.75, 3.2, 4.3):
            r = section(f)
            m.tube([(s * (flank(r, z) + 0.05), -f, z) for z in (0.42, 0.92, 1.42)], 0.055, frame, 4)
        for z, mat in ((0.62, n["copper"]), (1.22, frame)):
            m.tube([(s * (flank(section(f), z) + 0.07), -f, z) for f in (lerp(-2.7, 4.6, k / 8) for k in range(9))], 0.045, mat, 4)
        for f, z, r in ((3.9, 1.12, 0.62), (3.9, 0.20, 0.80)):
            plate(m, [(f + 0.45, 0.0), (f + 0.15, r), (f - 0.35, r), (f - 0.65, 0.0)], 0.10, paint, (s * 2.55, 0, z), s * 90, 0.03)
            m.lathe([(-f - 0.55, 0.06), (-f + 0.75, 0.06)], trim, at=(s * (2.57 + r), 0, z), sides=8)
        # Rear pod: painted body and chrome nozzle.
        rows = [oval(s * x, f, z, u, v, 16) for f, x, z, u, v in [(-2.6, 2.60, 0.62, 0.06, 0.08), (-3.2, 2.66, 0.70, 0.30, 0.36), (-4.2, 2.70, 0.84, 0.48, 0.58), (-5.2, 2.70, 0.94, 0.54, 0.64), (-6.4, 2.66, 1.00, 0.46, 0.54), (-7.15, 2.62, 1.02, 0.38, 0.44),
                (-7.20, 2.62, 1.02, 0.42, 0.48), (-7.60, 2.62, 1.02, 0.40, 0.46), (-7.62, 2.62, 1.02, 0.32, 0.37), (-7.25, 2.62, 1.02, 0.28, 0.33)]]
        solid(m, rows, lambda i, j: paint if i < 5 else trim if i < 8 else dark)
        # Tail fin on the fender, kept under the storey above.
        if s in fins:
            plate(m, [(-3.4, -0.25), (-4.6, 0.10), (-5.6, 0.40), (-6.3, 0.54), (-6.75, 0.34), (-7.05, -0.15), (-7.10, -0.5), (-4.0, -0.5)], 0.22, paint, (s * 1.86, 0, 2.05), s * 8, 0.07)
        m.lathe([(7.2, 0.15), (7.42, 0.14)], trim, at=(s * 1.45, 0, 1.25), sides=12)
        m.lathe([(7.40, 0.12), (7.52, 0.0)], n["red"], at=(s * 1.45, 0, 1.25), sides=12, caps=False)
    m.box((-1.7, 7.15, 0.40), (1.7, 7.50, 0.72), trim, 0.12)
    if sill:
        rows = [oval(x, f, z, u, v, 12, power=0.6) for f, x, z, u, v in ((-1.5, 2.62, 0.17, 0.44, 0.17), (-6.6, 2.62, 0.17, 0.44, 0.17), (-7.0, 2.55, 0.17, 0.32, 0.13))]
        solid(m, rows, paint)
    return m


def closed(edges):
    """The edges that lie on whole loops. The door is a sheet without a back,
    so a cut leaves it an open line, and one such line stops edgeloop_fill."""
    at = {}
    for e in edges:
        for v in e.verts:
            at.setdefault(v, []).append(e)
    loose = [v for v, near in at.items() if len(near) != 2]
    seen = set(loose)
    while loose:
        for e in at[loose.pop()]:
            for v in e.verts:
                if v not in seen:
                    seen.add(v)
                    loose.append(v)
    return [e for e in edges if e.verts[0] not in seen]


def carve(m, part, cut, f=(None, None), x=(None, None)):
    """Add to m what of part lies between two stations and two sides, and wall
    up every cut. None leaves an end as it is."""
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in part.verts]
    for ids, mat, smooth in zip(part.faces, part.mats, part.smooth):
        try:
            face = bm.faces.new([verts[i] for i in ids])
        except ValueError:
            continue
        face.material_index, face.smooth = mat, smooth
    # Material borders have their own vertices. Join them, or no cut closes.
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    slots = [*part.slots, cut]
    planes = [(Vector(co), Vector(no)) for at, co, no in (
        (f[0], (0, -(f[0] or 0), 0), (0, 1, 0)), (f[1], (0, -(f[1] or 0), 0), (0, -1, 0)),
        (x[0], (x[0] or 0, 0, 0), (-1, 0, 0)), (x[1], (x[1] or 0, 0, 0), (1, 0, 0))) if at is not None]
    for co, no in planes:
        found = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)
        edges = closed([e for e in found["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
        walls = bmesh.ops.edgeloop_fill(bm, edges=edges, mat_nr=len(slots) - 1, use_smooth=False)["faces"]
        for face in walls:
            face.normal_update()
            if face.normal.dot(no) < 0:
                face.normal_flip()
        assert sum(face.calc_area() for face in walls) > 1, "a cut has no wall"
        bmesh.ops.triangulate(bm, faces=walls)
    bm.verts.index_update()
    ids = [m.v(v.co) for v in bm.verts]
    for face in bm.faces:
        m.f([ids[v.index] for v in face.verts], slots[face.material_index], face.smooth)
    bm.free()


def across(m, n, f, d, x=(-9, 9)):
    """Frames and machinery on a wall across the body at f. It faces d along f.
    Each stands 0.03 in the wall and at most 0.22 out of it."""
    frame, copper = n["frame"], n["copper"]
    w = curve(BODY, f)[0]
    lo, hi = max(x[0], -w), min(x[1], w)
    depth = lambda deep: sorted((-f + d * 0.03, -f - d * deep))

    def room(*at):
        """The floor and the top of the body over all of these places."""
        return max(reach(f, k)[0] for k in at), min(reach(f, k)[1] for k in at)

    for x0 in (-2.05, -1.10, -0.07, 0.96, 1.91):
        z0, z1 = room(x0, x0 + 0.14)
        if lo + 0.05 <= x0 and x0 + 0.14 <= hi - 0.05 and z1 - z0 > 0.32:
            (y0, y1) = depth(0.15)
            m.box((x0, y0, z0 + 0.06), (x0 + 0.14, y1, z1 - 0.06), frame, 0.03)
    # A beam along the floor, and a tie where the body is deep enough.
    x0, x1 = max(lo + 0.06, -0.86 * w), min(hi - 0.06, 0.86 * w)
    if x1 - x0 > 0.4:
        z0, z1 = room(x0, x1, (x0 + x1) / 2)
        for foot, deep in ((0.14, 0.18), (0.50, 0.11)):
            if z1 - z0 > foot + 0.2:
                (y0, y1) = depth(deep)
                m.box((x0, y0, z0 + foot), (x1, y1, z0 + foot + 0.12), frame, 0.03)
    # Tanks between the frames, and the pipe that joins them.
    tanks = []
    for at, r, mat in ((-1.60, 0.30, copper), (-0.58, 0.24, frame), (0.52, 0.27, copper), (1.48, 0.30, frame)):
        z0, z1 = room(at - r, at, at + r)
        if lo + r + 0.04 <= at <= hi - r - 0.04 and z1 - z0 > 2 * r + 0.40:
            m.lathe([(-f + d * 0.03, r), (-f - d * 0.17, r), (-f - d * 0.22, r * 0.6)], mat, at=(at, 0, z0 + 0.32 + r), sides=12)
            tanks.append((at, z0 + 0.32 + 2 * r))
    if len(tanks) > 1:
        m.tube([(at, -f - d * 0.10, z + 0.02) for at, z in tanks], 0.045, copper, 6)


def along(m, n, x, d, f):
    """Frames and machinery on a wall along the body, x from the middle. It
    faces d across the body and runs between two stations."""
    frame, copper = n["frame"], n["copper"]
    a, b = f
    near, far = sorted((x - d * 0.03, x + d * 0.14))
    count = max(2, round((b - a) / 0.85))
    ribs = [lerp(a + 0.12, b - 0.12, k / count) for k in range(count + 1)]
    for at in ribs:
        z0, z1 = reach(at, x)
        if z1 - z0 > 0.3:
            m.box((near, -at - 0.07, z0 + 0.06), (far, -at + 0.07, z1 - 0.06), frame, 0.03)
    for foot, mat in ((0.20, frame), (0.62, copper)):
        path = [(x + d * 0.09, -at, reach(at, x)[0] + foot) for at in (lerp(a + 0.10, b - 0.10, k / 12) for k in range(13)) if reach(at, x)[1] - reach(at, x)[0] > foot + 0.2]
        if len(path) > 1:
            m.tube(path, 0.05, mat, 6)
    for k, (u, v) in enumerate(zip(ribs, ribs[1:])):
        mid = (u + v) / 2
        z0, z1 = max(reach(u, x)[0], reach(v, x)[0], reach(mid, x)[0]), min(reach(u, x)[1], reach(v, x)[1], reach(mid, x)[1])
        if z1 - z0 < 1.0 or v - u < 0.5:
            continue
        if k % 2:
            x0, x1 = sorted((x - d * 0.03, x + d * 0.20))
            m.box((x0, -mid - 0.22, z0 + 0.84), (x1, -mid + 0.22, min(z1 - 0.12, z0 + 1.34)), frame, 0.04)
        else:
            r = min(0.26, (z1 - z0 - 0.95) / 2)
            if r > 0.1:
                m.lathe([(x - d * 0.03, r), (x + d * 0.18, r), (x + d * 0.22, r * 0.6)], copper, axis="x", at=(0, -mid, z0 + 0.86 + r), sides=12)


def pieces(name, cuts, tags):
    """cuts lists each piece as its stations and its sides. A piece may add how
    far it stands out from its place in the car, and what chassis() leaves out
    or adds for it."""
    def build():
        n = finish(name)
        whole, m = chassis(n), Mesh("body")
        for f, x, *own in cuts:
            out, change = own or (0.0, None)
            m.xf = Matrix.Translation((out, 0, 0))
            carve(m, chassis(n, **change) if change else whole, n["cut"], f, x)
            for k, d in ((0, -1), (1, 1)):
                if f[k] is not None:
                    across(m, n, f[k], d, tuple(v if v is not None else s * 9 for v, s in zip(x, (-1, 1))))
                if x[k] is not None:
                    along(m, n, x[k], d, (f[0] if f[0] is not None else -7.2, f[1] if f[1] is not None else 6.2))
        m.xf = Matrix()
        ob = m.object()
        ob.data.set_sharp_from_angle(angle=math.radians(40))
        bpy.context.view_layer.update()
        bake([ob], 1024, occlusion=1.5)
    return build, {"kind": "prop", "space": "city", "status": "pilot", "covers": [f"25F{k}" for k in tags],
                   "inferred": ["underside", "cockpit floor and dash", "what the cut faces hold"]}


BACK, FRONT, ALL = (None, -TILE - GAP), (-TILE + GAP, None), (None, None)
MODELS = {
    # The two halves that stand in the bays.
    "airtaxi-halves": pieces("airtaxi-halves", [(BACK, ALL), (FRONT, ALL)], range(189, 221)),
    # On the belts the tail is split along its length as well, and the front behind its hood.
    # The last strip holds the whole side of the body: fender, fin, pod and sill. In the car
    # most of that lies in the tile before, so the strip stands out from its place by SIDE.
    "airtaxi-tail-pieces": pieces("airtaxi-tail-pieces", [
        (BACK, (None, -GAP)), (BACK, (GAP, TILE - GAP), 0.0, {"fins": (-1,)}),
        (BACK, (TILE + GAP - SIDE, None), SIDE, {"sill": True})], range(209, 221)),
    "airtaxi-front-pieces": pieces("airtaxi-front-pieces", [((-TILE + GAP, TILE - GAP), ALL), ((TILE + GAP, None), ALL)], range(189, 209)),
    # A nose alone, cut a tile further forward.
    "airtaxi-nose": pieces("airtaxi-nose", [((2 * TILE + GAP, None), ALL)], range(189, 197)),
}
