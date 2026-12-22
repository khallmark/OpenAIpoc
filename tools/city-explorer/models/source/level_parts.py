"""Levels of detail for finished, baked and skinned parts.

`levels(parts)` thins the parts for the closest view and adds body_lod1,
body_lod2 and so on for smaller sizes. All levels keep the skeleton, the
materials and the textures of the full part.

Thinning alone tears small plates apart below some 6,000 triangles a suit. The
simpler levels are therefore one closed skin over the plates and the cloth."""

import math
from collections import defaultdict

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from mathutils.interpolate import poly_3d_calc

COUNTS = (10000, 4000, 2000)  # triangles of a whole suit
VOXEL = (None, 0.08, 0.1)
HINGES = ("forearm", "shin")  # these bend so far that a skin across the joint would show as a web


def _apply(ob, kind, **settings):
    m = ob.modifiers.new("level", kind)
    for k, v in settings.items():
        setattr(m, k, v)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_to_index(modifier="level", index=0)
    bpy.ops.object.modifier_apply(modifier="level")


def _tree(me, faces=None):
    faces = range(len(me.polygons)) if faces is None else faces
    return BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(me.polygons[f].vertices) for f in faces])


def _edit(me, change):
    b = bmesh.new()
    b.from_mesh(me)
    b.faces.ensure_lookup_table()
    change(b)
    b.to_mesh(me)
    b.free()


def _drop(me, faces):
    _edit(me, lambda b: bmesh.ops.delete(b, geom=[b.faces[f] for f in faces], context="FACES"))


def _hidden(me, reach, shut, corners=False):
    """Faces from which at most a share `shut` of the directions is open."""
    tree, sky, out = _tree(me), [], []
    for k in range(20):
        z, turn = 0.15 + 0.85 * (k + 0.5) / 20, k * 2.399963
        r = math.sqrt(1 - z * z)
        sky.append(Vector((r * math.cos(turn), r * math.sin(turn), z)))
    for p in me.polygons:
        n = p.normal
        if n.length < 0.5:
            out.append(p.index)
            continue
        turn = n.to_track_quat("Z", "Y").to_matrix()
        spots = [p.center] + ([p.center.lerp(me.vertices[v].co, 0.85) for v in p.vertices] if corners else [])
        free = sum(tree.ray_cast(q + n * 0.004, turn @ d, reach)[0] is None for q in spots for d in sky)
        if free <= shut * len(spots) * len(sky):
            out.append(p.index)
    return out


def _pieces(me):
    """The faces of each loose piece, joined where corners share a place."""
    first, up = {}, list(range(len(me.vertices)))

    def root(v):
        while up[v] != v:
            up[v] = v = up[up[v]]
        return v

    at = [first.setdefault(tuple(round(c, 3) for c in v.co), v.index) for v in me.vertices]
    for p in me.polygons:
        for v in p.vertices[1:]:
            up[root(at[v])] = root(at[p.vertices[0]])
    out = defaultdict(list)
    for p in me.polygons:
        out[root(at[p.vertices[0]])].append(p.index)
    return list(out.values())


def _fan(b):
    """Close the openings that holes_fill() leaves. A part that stays open has
    no inside, and the voxel remesh would drop most of it."""
    left = {e for e in b.edges if e.is_boundary}
    while left:
        todo, ring = [left.pop()], []
        while todo:
            e = todo.pop()
            ring.append(e)
            for v in e.verts:
                for other in v.link_edges:
                    if other in left:
                        left.remove(other)
                        todo.append(other)
        corners = {v for e in ring for v in e.verts}
        middle = b.verts.new(sum((v.co for v in corners), Vector()) / len(corners))
        for e in ring:
            loop = e.link_loops[0]
            b.faces.new((loop.link_loop_next.vert, loop.vert, middle))


def _repaint(full, thin, buried=()):
    """Give a thinned mesh the materials, texture coordinates and normals of
    the full one, without those of faces that a plate covers."""
    uv = [Vector(d.uv) for d in full.uv_layers.active.data]
    normal = [Vector(n.vector) for n in full.corner_normals]
    at = [v.co.copy() for v in full.vertices]
    faces = [(tuple(p.vertices), tuple(p.loop_indices)) for p in full.polygons]
    # A face takes all its corners from one island of the texture.
    up, seen, island = list(range(len(faces))), {}, defaultdict(list)

    def root(f):
        while up[f] != f:
            up[f] = f = up[up[f]]
        return f

    for f, (vs, ls) in enumerate(faces):
        ends = [(v, round(uv[l].x, 5), round(uv[l].y, 5)) for v, l in zip(vs, ls)]
        for a, b in zip(ends, ends[1:] + ends[:1]):
            up[root(f)] = root(seen.setdefault((min(a, b), max(a, b)), f))
    for f in range(len(faces)):
        island[root(f)].append(f)
    buried = set(buried)
    open_ = [f for f in range(len(faces)) if f not in buried]
    whole, trees = _tree(full, open_), {}
    source = []
    for p in thin.polygons:
        c, n = p.center, p.normal
        near = [h for h in whole.find_nearest_range(c, 0.5) if h[1].dot(n) > 0.3]
        source.append(open_[min(near, key=lambda h: h[3] + 0.4 * (1 - h[1].dot(n)))[2] if near else whole.find_nearest(c)[2]])
    # A small detail such as a visor keeps at least one face, and every level
    # all the materials of the full part.
    for m in {p.material_index for p in full.polygons} - {full.polygons[f].material_index for f in source}:
        big = max((p for p in full.polygons if p.material_index == m), key=lambda p: p.area)
        source[min(thin.polygons, key=lambda p: (p.center - big.center).length).index] = big.index
    to_uv, normals = thin.uv_layers.active.data, [None] * len(thin.loops)
    for p, best in zip(thin.polygons, source):
        n, r = p.normal, root(best)
        if r not in trees:
            trees[r] = _tree(full, island[r])
        p.material_index = full.polygons[best].material_index
        for v, l in zip(p.vertices, p.loop_indices):
            q, _, k, _ = trees[r].find_nearest(thin.vertices[v].co)
            vs, ls = faces[island[r][k]]
            corners = [at[i] for i in vs]
            to_uv[l].uv = barycentric_transform(q, *corners, *(uv[i].to_3d() for i in ls)).to_2d()
            m = barycentric_transform(q, *corners, *(normal[i] for i in ls))
            normals[l] = m.normalized() if m.length > 0.1 and m.dot(n) > 0.1 else n.copy()
    thin.normals_split_custom_set(normals)


def _unfold(me):
    """Drop slivers that thinning folded back over a neighbour."""
    while True:
        edges = defaultdict(list)
        for p in me.polygons:
            at = [tuple(round(c, 4) for c in me.vertices[v].co) for v in p.vertices]
            for a, b in zip(at, at[1:] + at[:1]):
                edges[min(a, b), max(a, b)].append((a < b, p.area, p.index))
        folded = {min(e, key=lambda f: f[1])[2] for e in edges.values() if len(e) == 2 and e[0][0] == e[1][0]}
        if not folded:
            return
        _drop(me, folded)


def _thin(ob, full, share, seam):
    """Drop faces that no view reaches and details too small to see, then thin."""
    small = [f for fs in _pieces(full) for f in fs if _middle(full, fs) < 0.12]
    # The undersuit of a fitted suit shows once the plates move, so it stays.
    cloth = {k for k, m in enumerate(full.materials) if m.name.endswith(".cloth.suit")}
    buried = {f for f in _hidden(full, 1.2, 0.05, corners=True) if full.polygons[f].material_index not in cloth}
    _drop(ob.data, buried.union(small))
    keep = {"vertex_group": seam, "invert_vertex_group": True} if seam else {}
    _apply(ob, "DECIMATE", ratio=min(1, share / len(ob.data.polygons)), use_collapse_triangulate=True, **keep)
    ob.data.validate()
    _unfold(ob.data)
    _repaint(full, ob.data)


def _middle(me, faces):
    at = [me.vertices[v].co for f in faces for v in me.polygons[f].vertices]
    return sorted(max(v[k] for v in at) - min(v[k] for v in at) for k in range(3))[1]


def _loose(ob, full, weights, arm):
    """Plates of a forearm or shin that reach past the elbow or knee."""
    out = []
    for fs in _pieces(full):
        vs = {v for f in fs for v in full.polygons[f].vertices}
        name = max(weights[next(iter(vs))].items(), key=lambda w: w[1])[0]
        if not name.startswith(HINGES) or min(weights[v].get(name, 0) for v in vs) < 0.8:
            continue
        bone = arm.data.bones[name]
        along = (bone.tail_local - bone.head_local).normalized()
        if max((bone.head_local - full.vertices[v].co).dot(along) for v in vs) > 0.5:
            out += fs
    return set(out)


def _wrap(ob, full, share, voxel, weights, arm):
    """One closed skin over the part, thinned, then painted and weighted from it."""

    def close(b):
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0)
        _fan(b)

    apart, everything, skin = _loose(ob, full, weights, arm), set(range(len(full.polygons))), bmesh.new()
    for gone in (apart, everything - apart):
        if gone == everything:
            continue
        ob.data = full.copy()
        _drop(ob.data, gone)
        _edit(ob.data, close)
        _apply(ob, "REMESH", mode="VOXEL", voxel_size=voxel)
        part = share * (1 - len(gone) / len(everything))
        _apply(ob, "DECIMATE", ratio=min(1, 4 * part / (2 * len(ob.data.polygons))), use_collapse_triangulate=True)
        _drop(ob.data, _hidden(ob.data, 6, 0.1))  # the inner side of the skin
        skin.from_mesh(ob.data)
    ob.data = full.copy()
    skin.to_mesh(ob.data)
    skin.free()
    _apply(ob, "DECIMATE", ratio=min(1, share / len(ob.data.polygons)), use_collapse_triangulate=True)
    ob.data.validate()
    _unfold(ob.data)
    ob.data.materials.clear()
    for m in full.materials:
        ob.data.materials.append(m)
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    _repaint(full, ob.data, _hidden(full, 1.2, 0.06))
    tree, names = _tree(full), [g.name for g in ob.vertex_groups]
    ob.vertex_groups.clear()
    groups = {n: ob.vertex_groups.new(name=n) for n in names}
    for v in ob.data.vertices:
        q, _, f, _ = tree.find_nearest(v.co)
        vs, w = full.polygons[f].vertices, defaultdict(float)
        for c, x in zip(vs, poly_3d_calc([full.vertices[c].co for c in vs], q)):
            for n, y in weights[c].items():
                w[n] += x * y
        top = sorted(w.items(), key=lambda x: -x[1])[:4]
        for n, x in top:
            groups[n].add([v.index], x / sum(x for _, x in top), "REPLACE")


def levels(parts, counts=COUNTS, seam=None):
    """`parts` are the triangulated parts of one suit on one skeleton. `seam`
    names a vertex group whose corners the closest level must not move."""
    whole = sum(len(o.data.polygons) for o in parts)
    for part in parts:
        full = part.data.copy()
        arm = part.find_armature()
        names = [g.name for g in part.vertex_groups]
        weights = [{names[g.group]: g.weight for g in v.groups if names[g.group] != seam} for v in full.vertices]
        share = len(full.polygons) / whole
        for level, count in enumerate(counts[1:], 1):
            ob = part.copy()
            ob.data = full.copy()
            bpy.context.scene.collection.objects.link(ob)
            if seam:
                ob.vertex_groups.remove(ob.vertex_groups[seam])
            _wrap(ob, full, count * share, VOXEL[level], weights, arm)
            ob.name = ob.data.name = f"{part.name}_lod{level}"
        _thin(part, full, counts[0] * share, seam)
        if seam:
            part.vertex_groups.remove(part.vertex_groups[seam])
        bpy.data.meshes.remove(full)
