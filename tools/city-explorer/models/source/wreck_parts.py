"""Broken stone, plates and lumps shared by the wreckage.

Outlines are measured where the Ground camera sees them, as [across, down] in a
frame of 49 by 65 with the middle of the tile's floor at (24.5, 52.5). `s` is
how near a point stands: x + y of the map from the middle of the tile, so more
is closer to the camera. Everything is kept inside its tile."""

from kit import *

UP = 32.66 / 20  # map heights count 20 to a floor
EDGE = 11.9


def rand(seed, i):
    v = sin(seed * 127.1 + i * 311.7) * 43758.5453
    return v - math.floor(v)


def spot(u, v, s):
    """The point seen at (u, v) that stands s near, moved inside the tile."""
    a = u - 24.5
    s = min(2 * EDGE - abs(a), max(abs(a) - 2 * EDGE, s))
    z = (52.5 + s / 2 - v) / 2
    return Vector(((s + a) / 2, (a - s) / 2, min(19.9, max(0.0, z)) * UP))


def solid(m, bm, mat, smooth=False):
    """Add a closed bmesh with its faces turned outward. mat may be a list that
    the material index of each face picks from."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    ids = [m.v(v.co) for v in bm.verts]
    for f in bm.faces:
        m.f([ids[v.index] for v in f.verts], mat[f.material_index] if isinstance(mat, list) else mat, smooth)
    bm.free()


def hull(m, points, mat, rough=0.0, seed=1):
    """The convex body around the points. rough breaks its faces up."""
    bm = bmesh.new()
    mid = sum((Vector(p) for p in points), Vector()) / len(points)
    for i, p in enumerate(points):
        # Points pressed flat against the edge of the tile would fold the body.
        k = 0.02 + 0.05 * rand(seed + 3, i)
        bm.verts.new((lerp(p[0], mid.x, k), lerp(p[1], mid.y, k), p[2]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.3)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    if rough:
        bmesh.ops.dissolve_limit(bm, angle_limit=0.12, verts=bm.verts, edges=bm.edges)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        long = [e for e in bm.edges if e.calc_length() > min(6.5, 2.2 + 3 * rough) and max(v.co.z for v in e.verts) > 0.5]
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for v in bm.verts:
            if v.co.z > 0.4:
                push = noise.noise_vector(v.co * 0.31 + Vector((seed * 7.3, 0, 0))) * rough
                v.co = Vector((min(EDGE, max(-EDGE, v.co.x + push.x)), min(EDGE, max(-EDGE, v.co.y + push.y)), max(0, v.co.z + push.z)))
    solid(m, bm, mat)


def span(outline, u):
    """Where the outline starts and ends down the column at u."""
    hits = []
    for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1]):
        if (a <= u < c) or (c <= u < a):
            hits.append(b + (d - b) * (u - a) / (c - a))
    return (min(hits), max(hits)) if hits else None


def chunk(m, outline, mat, depth=6.0, s=None, seed=1, crown=0.5, rough=0.0, lifted=False):
    """A solid lump that fills a convex outline and stands on the floor.

    Its lower rim rests on the ground where the camera sees it. The front swells
    toward the camera and the back carries on plainly to the floor. A lifted
    lump lies on others and has no foot of its own."""
    low = max(v for _, v in outline)
    cu, cv = (sum(p[k] for p in outline) / len(outline) for k in (0, 1))
    room = max(0.0, 2 * EDGE - abs(cu - 24.5) - depth * 0.7)
    mid = min(room, max(-room, 2 * (low - 52.5) - depth * 0.6 if s is None else s))
    points = [spot(u, v, mid if lifted else max(mid, 2 * (v - 52.5))) for u, v in outline]
    for i, (u, v) in enumerate(outline):
        k = crown + 0.2 * (rand(seed, i) - 0.5)
        a, b = cu + (u - cu) * k, cv + (v - cv) * k
        points.append(spot(a, b, mid + depth * (0.45 + 0.4 * rand(seed, i + 20))))
        points.append(spot(a, b, mid - depth * (0.35 + 0.3 * rand(seed, i + 40))))
    if not lifted:
        left, right = min(p[0] for p in outline), max(p[0] for p in outline)
        for i in range(4):
            u = lerp(left, right, 0.14 + 0.72 * i / 3)
            top, _ = span(outline, u)
            back = max(mid - depth * (0.8 + 0.3 * rand(seed, i + 60)), 2 * (top + 0.8 - 52.5))
            points.append(spot(u, 52.5 + back / 2, back))
            points.append(spot(u, 52.5 + mid / 2, mid))
    hull(m, points, mat, rough, seed)


def block(m, u, v, s, size, mat, top=None, yaw=45.0, tilt=(0, 0)):
    """A squared slab whose top is seen around (u, v). At 45 degrees its long
    side faces the camera. The top may have a colour of its own."""
    w, d, h = size
    turn = Euler((math.radians(tilt[0]), math.radians(tilt[1]), 0)).to_matrix()
    turn = Matrix.Rotation(math.radians(yaw), 3, "Z") @ turn
    c = spot(u, v, s)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        f.material_index = 1 if f.calc_center_median().z > 0.4 else 0
    for p in bm.verts:
        x, y, z = p.co
        shrink = 0.94 if z > 0 else 1
        q = c + turn @ Vector((x * w * shrink, y * d * shrink, (z - 0.5) * h))
        p.co = Vector((min(EDGE, max(-EDGE, q.x)), min(EDGE, max(-EDGE, q.y)), max(0, q.z)))
    solid(m, bm, [mat, top or mat])


def rock(m, box, mat, seed=1, depth=None, square=0.72, **more):
    """A loose stone seen in the box [left, top, right, bottom]."""
    a, b, c, d = box
    w, h = c - a, d - b
    q = lambda i: (1 - square) * (0.5 + 0.9 * rand(seed, i))
    outline = [(a, b + h * q(0)), (a + w * q(1), b), (c - w * q(2), b + h * 0.06 * rand(seed, 9)), (c, b + h * q(3)),
               (c - w * 0.05, d - h * q(4)), (c - w * q(5), d), (a + w * q(6), d), (a, d - h * q(7))]
    chunk(m, outline, mat, depth or min(w, h) * 0.9, seed=seed, crown=0.62, **more)


def wall(m, front, back, plane, axis, face, edge):
    """A standing slab along the map's x or y. front and back are [along,
    height] outlines with the same number of points on the two planes; faces
    take `face`, broken edges `edge`."""
    near, far = plane
    at = (lambda a, h, c: (a, -c, h * UP)) if axis == "x" else (lambda a, h, c: (c, -a, h * UP))
    bm = bmesh.new()
    rings = [[bm.verts.new(at(a, h, c)) for a, h in outline] for outline, c in ((front, near), (back, far))]
    for r in rings:
        bm.faces.new(r)
    n = len(front)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i])).material_index = 1
    solid(m, bm, [face, edge])


def plate(m, outline, mat, s=0.0, thick=0.9, axis=None, edge=None):
    """A thin torn sheet that fills any outline. It faces the camera at `s`, or
    stands along the map's x or y through that depth."""
    def at(u, v, back):
        a = u - 24.5
        near = {None: s, "x": a + 2 * s, "y": 2 * s - a}[axis]
        p = spot(u, v, near)
        step = {None: (-0.7071, 0.7071, 0), "x": (0, 1, 0), "y": (-1, 0, 0)}[axis]
        p = p + Vector(step) * back
        return Vector((min(EDGE, max(-EDGE, p.x)), min(EDGE, max(-EDGE, p.y)), p.z))
    bm = bmesh.new()
    rings = [[bm.verts.new(at(u, v, back)) for u, v in outline] for back in (0, thick)]
    for r in rings:
        bm.faces.new(r)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i])).material_index = 1
    solid(m, bm, [mat, edge or mat])


def stone(name, base, patch, amount=0.5, size=0.35, rough=0.9, grain=0.12):
    """Matt broken stone: two close colours in soft patches and a fine grain."""
    def paint(n, c, r):
        k = n.ramp(n.noise(size, 3), 0.36, 0.66)
        g = n.noise(2.6, 3)
        return n.mix(n.math("MULTIPLY", k, amount), c, rgb(patch)), r, (g, grain)
    material(name, base, rough, 0.0, custom=paint, bevel=0.18)
    return name


def prop(*covers, inferred=("side away from the camera",)):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": list(covers), "inferred": list(inferred)}
