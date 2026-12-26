"""Break a finished alien ship. The Alien Assault Ship and the Alien Battleship
use this for their damaged hulls.

The whole ship's own build() runs first, so both hulls share their geometry and
paint, and a change to the ship reaches its damaged hull. It stops before it is
baked, and the hits go into its mesh. The hits are here and not in the ship's own
script, because a GLB is tied to the text of its sources: an edit there would
make the unchanged whole hull stale.

A hit is a dict:
  at        (degrees, v) on the hull
  size      radii of the hole (round the ship, along it, how deep), or None
  turn      degrees the hole is turned about the outward axis
  burn      radius of the scorch mark round it
  dent      (radius, depth) of the hollow that the blow pushed in
  bend      (radius, depth) of a part that the blow bent down
"""

import bmesh
from mathutils.bvhtree import BVHTree

import kit
from saucer_parts import *


def assemble(ship, sides):
    """The mesh and the hull surface of a whole ship, neither centred nor baked.
    sides replaces the steps round the skin: the holes need the triangles."""
    mesh, hulls = [], []

    def coarse(m, surface, parts, **rest):
        hulls.append(surface)
        skin(m, surface, parts, **{**rest, "sides": sides})

    own = ship.skin, ship.finish
    ship.skin, ship.finish = coarse, mesh.append
    try:
        ship.build()
    finally:
        ship.skin, ship.finish = own
    return mesh[0], hulls[0]


# ------------------------------------------------------------------- paint


def torn(name, tones, dark):
    """Ripped wall of a hole. The mask is 1 at the skin and 0 at the bottom."""
    pale, meat, deep = map(rgb, tones)

    def custom(n, c, r):
        k = n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.7, 5, rough=0.7), 0.5), 0.5))
        c = n.mix(n.ramp(k, 0.0, 0.45), deep, meat)
        c = n.mix(n.ramp(k, 0.62, 0.92), c, pale)
        return c, r, (n.noise(1.1, 5, rough=0.7), 0.5)

    material(name, dark, 0.3, 0.0, custom=custom, bevel=0)


def inside(cavity, bone):
    """The unlit space behind the shell, and the clean bone of its frame."""
    material(cavity, 0x0C0506, 0.95, 0.0, vary=(0x1E0A0B, 0.6, 0.7), bevel=0)
    material(bone, PALE, 0.55, 0.0, vary=(0xA08C70, 1.1, 0.8), grime=(0x2A1410, 0.6), bevel=0)


def char(names, scale=1.0, crack=0x120204):
    """Burn finished materials where the attribute "burn" says so: soot in the
    middle, ash flecks in it, and cracks that run out of it over the shell."""
    for name in names:
        p, n = PAINT[name], kit.Existing(bpy.data.materials[name])
        if p["glow"]:
            continue
        burn = n.attr("burn")
        ragged = n.math("ADD", burn, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.45 / scale, 6, rough=0.65), 0.5), 0.8))
        edge = n.cells(0.3 / scale, "DISTANCE_TO_EDGE", spread(n, n.pos, 1.6 * scale, 0.5 / scale))
        line = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(edge, 0.03, 0.11)), n.ramp(ragged, 0.04, 0.2))
        soot = n.ramp(ragged, 0.34, 0.72)
        ash = n.mix(n.ramp(n.noise(1.5 / scale, 5, rough=0.7), 0.5, 0.68), rgb(0x080605), rgb(0x47403C))
        c = n.mix(n.math("MULTIPLY", n.ramp(ragged, 0.1, 0.45), 0.5), p["color"], n.mix(1.0, p["color"], (0.4, 0.3, 0.28), "MULTIPLY"))
        c = n.mix(n.math("MULTIPLY", soot, 0.93), c, ash)
        p["color"] = n.mix(n.math("MULTIPLY", line, 0.95), c, rgb(crack))
        p["rough"] = n.math("ADD", p["rough"], n.math("MULTIPLY", soot, 0.5))


def fade(name, amount, tone=0x15100E):
    """A dead gem or a drained vein: mix its colour towards a dull one."""
    p, n = PAINT[name], kit.Existing(bpy.data.materials[name])
    p["color"] = n.mix(amount, p["color"], rgb(tone))
    p["rough"] = n.math("ADD", p["rough"], 0.25)


# ------------------------------------------------------------------- shape


def pieces(m):
    """Face numbers of every separate part, in the order they were built. The
    cap of a tube has corners of its own in the same places, and belongs to it."""
    first = {}
    up = [first.setdefault(tuple(round(c, 4) for c in p), i) for i, p in enumerate(m.verts)]

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for f in m.faces:
        for i in f[1:]:
            up[root(i)] = root(f[0])
    out = {}
    for k, f in enumerate(m.faces):
        out.setdefault(root(f[0]), []).append(k)
    return list(out.values())


def corners(m, part):
    return sorted({i for k in part for i in m.faces[k]})


def middle(m, part):
    ids = corners(m, part)
    return sum((m.verts[i] for i in ids), Vector()) / len(ids)


def paint(m, part, mat):
    slot = m.slot(mat)
    for k in part:
        m.mats[k] = slot


def drop(m, parts):
    gone = {k for part in parts for k in part}
    keep = [k for k in range(len(m.faces)) if k not in gone]
    for name in ("faces", "mats", "smooth"):
        setattr(m, name, [getattr(m, name)[k] for k in keep])


def dent(m, hull, hits):
    """Push the hull and all that sits on it in where the blows fell."""
    for h in hits:
        for key in ("dent", "bend"):
            if key not in h:
                continue
            reach, deep = h[key]
            place = frame(hull, h["at"][0], h["at"][1])
            at, inwards = place.translation, -place.col[2].to_3d() if key == "dent" else Vector((0, 0, -1))
            for p in m.verts:
                d = (p - at).length / reach
                if d < 1:
                    p += inwards * deep * (1 - d * d) ** 2 * (0.8 + 0.5 * noise.noise(p * 0.5))


def burnt(hull, hits):
    """How far a point is burnt, 0 to 1."""
    marks = [(hull(*h["at"]), h["burn"]) for h in hits if h.get("burn")]
    return lambda p: max((1 - smoothstep(0.25, 1.0, (p - at).length / r) for at, r in marks), default=0)


def blob(place, size, grow, deep, seed, jag):
    """Ragged ball that cuts a hole; its outline has the teeth of a tear."""
    m, n, rings = Mesh("blob"), 24, 8
    rows = []
    for j in range(rings + 1):
        t = pi * j / rings
        row = []
        for i in range(n if 0 < j < rings else 1):
            a = i * TAU / n
            r = 1 + jag * (1.5 * noise.noise(Vector((1.5 * cos(a), 1.5 * sin(a), seed))) + 0.9 * noise.noise(Vector((4 * cos(a), 4 * sin(a), seed + 9))) + 0.35 * (-1) ** i)
            q = Vector((size[0] * sin(t) * cos(a) * r, size[1] * sin(t) * sin(a) * r, 0)) * grow
            q.z = cos(t) * (size[2] * deep if t > pi / 2 else max(size))
            row.append(m.v(place @ q))
        rows.append(row * (1 if 0 < j < rings else n))
    m.grid(rows, "x", wrap=True, flip=True)
    return m.verts, m.faces


def solid(name, verts, faces, mat):
    """Closed Blender object: double corners are welded, and the open ends of a
    ring or the back of a pane are filled, so that a cut finds an inside."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(dict.fromkeys(f)) for f in faces])
    if isinstance(mat, str):
        me.materials.append(bpy.data.materials[mat])
    else:
        names, slots = mat
        for s in names:
            me.materials.append(bpy.data.materials[s])
        me.polygons.foreach_set("material_index", slots)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def cut(ob, tool, operation="DIFFERENCE"):
    mod = ob.modifiers.new("cut", "BOOLEAN")
    mod.operation, mod.solver, mod.object, mod.material_mode = operation, "EXACT", tool, "TRANSFER"
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = me


def tidy(me):
    """Weld the slivers that a cut leaves, and drop crumbs, folded faces and
    hollows that no hole opens. Returns the volume."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.04)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.01)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    left, found = set(range(len(bm.faces))), []
    for first in range(len(bm.faces)):
        if first not in left:
            continue
        left.discard(first)
        part, todo = [], [first]
        while todo:
            f = bm.faces[todo.pop()]
            part.append(f)
            for e in f.edges:
                if len(e.link_faces) == 2:
                    for g in e.link_faces:
                        if g.index in left:
                            left.discard(g.index)
                            todo.append(g.index)
        found.append((sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in part) / 6, part))
    least = 0.1 * max((size for size, _ in found), default=0)
    volume = sum(size for size, _ in found if size > least)
    bmesh.ops.delete(bm, geom=[f for size, part in found if size <= least for f in part], context="FACES")
    bm.to_mesh(me)
    bm.free()
    return volume


def tear(m, hull, hits, wall, dark, core, jag=0.3):
    """Cut every hole into the ship. The shell keeps its thickness at the edge,
    and the space behind it is hollow, dark and closed.

    core is (across, up, height): the scale of the hollow inside the shell, and
    the height it is scaled about."""
    holes = [(h, frame(hull, *h["at"], h.get("turn", 0)), k) for k, h in enumerate(hits) if h.get("size")]
    parts = pieces(m)
    body = max(parts, key=len)
    shrink = Matrix.Translation((0, 0, core[2])) @ Matrix.Diagonal((core[0], core[0], core[1], 1)) @ Matrix.Translation((0, 0, -core[2]))
    old_mask = BVHTree.FromPolygons([tuple(v) for v in m.verts], [m.faces[k] for k in body])
    mask_of = [m.masks[m.faces[k][0]] for k in body]
    names = list(m.slots)

    def lift(part):
        ids = corners(m, part)
        at = {i: k for k, i in enumerate(ids)}
        return [m.verts[i] for i in ids], [tuple(at[i] for i in m.faces[k]) for k in part], (names, [m.mats[k] for k in part])

    changed, gone = [], []
    tools = [(solid("hit", *blob(place, h["size"], 1, 1, 7.3 * k + 2, jag), wall), place.inverted(), h) for h, place, k in holes]

    def within(p, back, size):
        q = back @ p
        return q.z > -size[2] and (q.x / size[0]) ** 2 + (q.y / size[1]) ** 2 < 1.7

    # The shell: the hole, then the hollow behind it.
    verts, faces, slots = lift(body)
    shell_ = solid("shell", verts, faces, slots)
    for (hit, _, h), (_, place, k) in zip(tools, holes):
        hollow = solid("hollow", [shrink @ v for v in verts], faces, dark)
        mod = hollow.modifiers.new("fewer", "DECIMATE")
        mod.ratio = 0.3
        hollow.data = bpy.data.meshes.new_from_object(hollow.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        hollow.modifiers.clear()
        wide = solid("wide", *blob(place, h["size"], h.get("wide", 1.2), h.get("deep", 1.5), 7.3 * k + 2, 0.5 * jag), dark)
        cut(hollow, wide, "INTERSECT")
        cut(shell_, hit)
        cut(shell_, hollow)
    changed.append((shell_, 0))
    gone.append(body)
    # Whatever sits on the shell goes with it.
    for part in parts:
        if part is body:
            continue
        near = [t for t in tools if any(within(m.verts[i], t[1], t[2]["size"]) for i in corners(m, part))]
        if not near:
            continue
        ob = solid("part", *lift(part))
        before = tidy(ob.data)
        for hit, _, _ in near:
            cut(ob, hit)
        changed.append((ob, before))
        gone.append(part)
    drop(m, gone)
    for ob, before in changed:
        me = ob.data
        if tidy(me) < 0.4 * before:
            continue  # A crumb of a tooth would hang in the air.
        fresh = {}
        for f in me.polygons:
            mat = me.materials[f.material_index].name
            new = mat in (wall, dark)
            ids = []
            for i in f.vertices:
                if (i, new) not in fresh:
                    p = me.vertices[i].co
                    if new:
                        mask = 1.0 if mat == wall else 0.0
                    else:
                        mask = mask_of[old_mask.find_nearest(p)[2]]
                    fresh[i, new] = m.v(p, mask=mask)
                ids.append(fresh[i, new])
            m.f(ids, mat, True)
    # The wall darkens with its distance from the skin.
    skin_ = BVHTree.FromPolygons([tuple(v) for v in verts], faces)
    for k, f in enumerate(m.faces):
        if m.slots[m.mats[k]] == wall:
            for i in f:
                m.masks[i] = 1 - smoothstep(0.2, 0.22 * max(h["size"][2] for h, _, _ in holes) + 1, skin_.find_nearest(m.verts[i])[3])
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)


def rib(m, hull, path, size, mat, under=1.5, snapped=False):
    """Bone of the frame under the shell, along [(degrees, v), ...]. A snapped
    one ends in a splinter."""
    pts = []
    for (d0, v0), (d1, v1) in zip(path, path[1:]):
        pts += [hull(lerp(d0, d1, k / 4), lerp(v0, v1, k / 4), -under) for k in range(4)]
    pts.append(hull(*path[-1], -under))
    end = (lambda t: 1 - smoothstep(0.72, 1, t) * 0.9) if snapped else (lambda t: 1)
    m.tube(pts, lambda t: size * end(t) * (1 + 0.16 * sin(9 * t + path[0][0])), mat, sides=5)


def settle(m, low, high, hull, hits):
    """Centre the ship by the whole hull's own height, keep it inside the whole
    hull's bounds, and bake."""
    mid = Vector((0, 0, (low.z + high.z) / 2))
    m.verts = [Vector(max(a, min(b, c)) for a, b, c in zip(low, high, p)) for p in m.verts]
    burn = burnt(hull, hits)
    m.verts = [p - mid for p in m.verts]
    ob = m.object()
    attr = ob.data.attributes.new("burn", "FLOAT", "POINT")
    attr.data.foreach_set("value", [burn(v.co + mid) for v in ob.data.vertices])
    bake([ob], 512, occlusion=4, margin=2)


def bounds(m):
    return tuple(Vector(f(p[k] for p in m.verts) for k in range(3)) for f in (min, max))
