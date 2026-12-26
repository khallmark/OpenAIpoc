"""Space Liner after hard hits. It builds the whole liner of space_liner.py and
then strikes it, so both hulls share their geometry. This is a script of its
own because a change to space_liner.py would make the whole hull stale.

Hits: the cabin's left side is blown open over three rows of frames, the rim is
bitten at the right of the nose, the right stub wing is torn off beyond its
spars, the left booster is snapped behind its fourth rib, the right main engine
is dead, and the roof of the engine housing is holed and caved in."""

from unittest.mock import patch

import space_liner as whole
from city_vehicle_parts import *

USES = ["city_vehicle_parts.py", "space_liner.py"]
R = whole.R
HULL, RIM, TRIM, DARK, VISOR, JET = whole.HULL, whole.RIM, whole.TRIM, whole.DARK, whole.VISOR, whole.JET

# (x, f, z), radius of the burn, push: how far the middle of the hit gives way
HITS = [
    ((6.6, 7.0, 4.6), 4.6, (-0.75, 0, -0.35)),
    ((-7.8, 14.2, 1.5), 3.6, (0.45, 0.35, 0.08)),
    ((-13.6, -11.5, 1.5), 4.0, (0, 0, 0)),
    ((6.4, -11.2, 5.6), 3.3, (-0.25, 0, -0.55)),
    ((-8.7, -16.6, 3.55), 3.0, (0, 0, 0)),
    ((-2.4, -7.9, 8.1), 3.9, (0.20, 0, -0.65)),
    ((-3.0, 4.6, 7.4), 2.3, (0.35, -0.25, -0.25)),
]


def shard(at, out, along, long, wide, up, down, seed, n=13, taper=0.72):
    """Jagged plug that a hit punches out: an uneven outline, long by wide,
    from up above the point at to down below it, against the direction out."""
    dice = random.Random(seed)
    at, out, along = Vector((at[0], -at[1], at[2])), Vector((out[0], -out[1], out[2])).normalized(), Vector((along[0], -along[1], along[2]))
    along = (along - out * along.dot(out)).normalized()
    side = out.cross(along)
    rim = []
    for k in range(n):
        a = (k + 0.5 * dice.random()) * TAU / n
        r = (1.0 if k % 2 else 0.70) * dice.uniform(0.86, 1.08)
        rim.append(along * cos(a) * long * r + side * sin(a) * wide * r)
    top, low = [at + p + out * up for p in rim], [at + p * taper - out * down for p in rim]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces += [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    return top + low, faces


def parts(m):
    """The faces of each part. Corners that meet belong together, so a part
    with crisp material borders stays one."""
    spot = {}
    ids = [spot.setdefault(tuple(round(c, 4) for c in v), k) for k, v in enumerate(m.verts)]
    root = list(range(len(ids)))

    def find(k):
        while root[k] != k:
            root[k] = k = root[root[k]]
        return k

    for f in m.faces:
        for k in f[1:]:
            root[find(ids[k])] = find(ids[f[0]])
    out = {}
    for i, f in enumerate(m.faces):
        out.setdefault(find(ids[f[0]]), []).append(i)
    return list(out.values())


def part(m, x, f, z):
    """The part whose box has its middle nearest to a point."""
    def middle(faces):
        ps = [m.verts[k] for i in faces for k in m.faces[i]]
        return Vector([(min(p[a] for p in ps) + max(p[a] for p in ps)) / 2 for a in range(3)])

    return min(parts(m), key=lambda faces: (middle(faces) - Vector((x, -f, z))).length)


def drop(m, faces):
    gone = set(faces)
    for name in ("faces", "mats", "smooth"):
        setattr(m, name, [v for i, v in enumerate(getattr(m, name)) if i not in gone])


def cut(m, faces, cutters, mat=DARK):
    """Take the cutters out of one closed part. The walls and floor of a cut get
    mat, so a tear is never open."""
    slot = m.slot(mat)

    def solid_of(verts, polygons, mats):
        me = bpy.data.meshes.new("cut")
        me.from_pydata([tuple(v) for v in verts], [], polygons)
        for s in m.slots:
            me.materials.append(bpy.data.materials[s])
        me.polygons.foreach_set("material_index", mats)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        if any(not e.is_manifold for e in bm.edges):
            raise ValueError("only a closed part can be cut")
        if bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("cut", me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    flat = not m.smooth[faces[0]]
    body = solid_of(m.verts, [m.faces[i] for i in faces], [m.mats[i] for i in faces])
    tools = [solid_of(v, f, [slot] * len(f)) for v, f in cutters]
    for tool in tools:
        mod = body.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", tool
    done = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(done)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    # Borders of a finish and hard corners get their own vertices again.
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and (e.link_faces[0].material_index != e.link_faces[1].material_index or e.calc_face_angle(0) > 0.95)])
    bm.verts.index_update()
    drop(m, faces)
    ids = [m.v(v.co) for v in bm.verts]
    for f in bm.faces:
        m.f([ids[v.index] for v in f.verts], m.slots[f.material_index], not flat and f.material_index != slot)
    bm.free()
    for ob in (body, *tools):
        bpy.data.objects.remove(ob)


def refine(m, longest=2.1):
    """Split long edges near a hit, so that dents and burns have corners to
    move and colour. Edges in the same place split alike, so nothing gaps."""
    spots = [(Vector((x, -f, z)), r) for (x, f, z), r, _ in HITS]
    for _ in range(2):
        bm = bmesh.new()
        verts = [bm.verts.new(v) for v in m.verts]
        slot, soft = bm.faces.layers.int.new("slot"), bm.faces.layers.int.new("soft")
        for f, mat, smooth in zip(m.faces, m.mats, m.smooth):
            new = bm.faces.new([verts[k] for k in f])
            new[slot], new[soft] = mat, smooth
        small = m.slot(TRIM)  # Pipes and fans have corners enough.
        near = lambda e: any(f[slot] != small for f in e.link_faces) and any(((e.verts[0].co + e.verts[1].co) / 2 - c).length < r * 1.1 for c, r in spots)
        edges = [e for e in bm.edges if e.calc_length() > longest and near(e)]
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.verts.index_update()
        rows = [([v.index for v in f.verts], f[slot], bool(f[soft])) for f in bm.faces]
        m.verts = [v.co.copy() for v in bm.verts]
        m.faces, m.mats, m.smooth = [list(c) for c in zip(*rows)]
        m.weights, m.masks = [None] * len(m.verts), [0.0] * len(m.verts)
        bm.free()


def strike(m):
    """Cuts first, then dents and burns, then what shows inside the tears."""
    # The cabin wall is blown open. The windows in the way go with it.
    breach = shard((6.9, 7.0, 4.3), (1, 0, 0.62), (0, 1, 0), 4.4, 2.6, 3.0, 2.2, 5, 15)
    cabin = part(m, 0, 0.6, 4.2)
    cut(m, cabin, [breach])
    for k in range(17):
        f = 14.6 - k * 0.92
        if 3.2 < f < 10.8:
            w, z, _ = curve([(-a, *r) for a, *r in whole.BACK], -f)
            drop(m, part(m, w * 1.045, f, lerp(2.3, z, 0.55)))
    # A bite out of the rim, right of the nose.
    cut(m, part(m, 0, 1, 1.5), [shard((-9.4, 14.6, 1.1), (-0.70, 0.72, 0.12), (0.72, 0.70, 0), 3.0, 1.9, 2.4, 1.9, 11, 11, 0.8)])
    # A hole in the roof behind the bridge.
    cut(m, part(m, 0, -8.5, 6.7), [shard((-2.5, -7.9, 8.1), (-0.42, 0, 1), (0.35, 1, 0), 2.5, 1.35, 2.0, 1.3, 23, 11)])
    # The stub wing breaks off in steps; a pocket behind the edge shows its spars.
    wing = part(m, -14.0, -11.4, 1.5)
    edge = [(-5.0, -14.9), (-8.3, -14.7), (-8.9, -13.5), (-10.4, -13.9), (-10.9, -12.6), (-11.9, -12.9), (-12.4, -13.8), (-13.7, -12.3), (-14.4, -12.5), (-16.6, -11.9), (-16.6, -19.0), (-5.0, -19.0)]
    pocket = [(-8.9, -11.9), (-14.6, -11.6), (-14.6, -19.0), (-8.9, -19.0)]
    slab = lambda line, lo, hi: ([Vector((x, -f, z)) for z in (lo, hi) for f, x in line],
                                 [tuple(range(len(line))), tuple(reversed(range(len(line), 2 * len(line))))] + [(k, k + len(line), (k + 1) % len(line) + len(line), (k + 1) % len(line)) for k in range(len(line))])
    cut(m, wing, [slab(edge, -1, 4), slab(pocket, 1.42, 1.86)])
    # The booster is snapped. Its pipe is hollow at the break.
    end = random.Random(3)
    ring_ = [(6.15 + 1.5 * cos(k * TAU / 14), 5.35 + 1.5 * sin(k * TAU / 14), 9.15 + (0.55 if k % 2 else -0.25) + end.uniform(-0.2, 0.2)) for k in range(14)]
    n = len(ring_)
    snap = ([Vector((x, y, z)) for x, z, y in ring_] + [Vector((x, 17, z)) for x, z, _ in ring_] + [Vector((6.15, 9.3, 5.35)), Vector((6.15, 17, 5.35))],
            [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [((k + 1) % n, k, 2 * n) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n + 1) for k in range(n)])
    bore = ([Vector((6.15 + 0.56 * cos(k * TAU / 12), y, 5.35 + 0.56 * sin(k * TAU / 12))) for y in (7.6, 17) for k in range(12)],
            [tuple(range(12)), tuple(reversed(range(12, 24)))] + [(k, k + 12, (k + 1) % 12 + 12, (k + 1) % 12) for k in range(12)])
    cut(m, part(m, 6.15, -9.8, 5.35), [snap, bore])
    # The right main engine is out, the right pane of the windscreen is gone
    # and the aerial and blade on the left are sheared off.
    dead, dark = m.slot(JET), m.slot(DARK)
    for i, f in enumerate(m.faces):
        if m.mats[i] == dead and m.verts[f[0]].x < 0:
            m.mats[i] = dark
    pane = part(m, -1.74, 5.5, 6.93)
    for i in pane:
        m.mats[i] = dark
    drop(m, part(m, 7.6, -11.8, 6.75))

    refine(m)
    for i, p in enumerate(m.verts):
        burn, shift = 0.0, Vector()
        for (x, f, z), r, push in HITS:
            d = (p - Vector((x, -f, z))).length / r
            burn = max(burn, 1 - smoothstep(0.25, 1.35, d))
            if d < 0.9:
                shift += Vector((push[0], -push[1], push[2])) * (1 - (d / 0.9) ** 2) * (0.55 + 0.9 * noise.noise(p * 0.9 + Vector((3.1, 0, 0))))
        m.masks[i] = burn
        p += shift

    # Frames, deck edges and spars stand in the tears, sooty, their ends in the
    # hull. The frames follow the cabin wall from inside.
    m.mask = 0.62
    for f in (5.4, 7.1, 8.8):
        w, z, t = curve([(-a, *r) for a, *r in whole.BACK], -f)
        path = [(w * 0.99, -f, 2.0), (w * 0.93, -f, 3.4), (w * 0.84, -f, z - 0.3), (w * 0.70, -f, lerp(z, t, 0.36) - 0.4), (w * 0.52, -f, lerp(z, t, 0.60) - 0.7)]
        m.tube(path, 0.17, TRIM, 5)
    m.box((3.6, -10.9, 3.0), (5.7, -3.2, 3.2), TRIM, 0.03)
    m.tube([(-4.0, 6.4, 6.7), (-2.6, 7.8, 7.3), (-0.8, 9.4, 7.4)], 0.17, TRIM, 5)
    for x, f, a in ((-8.9, 14.3, 0.80), (-8.0, 15.2, 0.70)):
        m.tube([(x + 1.6 * a, -f + 1.6 * a, 1.0), (x - 0.35, -f - 0.35, 1.0)], 0.16, TRIM, 5)
    for f, x in ((-9.6, -15.4), (-11.4, -13.7), (-13.3, -14.3)):
        m.box((x, -f - 0.13, 1.47), (-11.5, -f + 0.13, 1.81), TRIM, 0.03)


class Struck(Mesh):
    def object(self):
        strike(self)
        return super().object()


def burn(objects, size, **options):
    """Lay soot over every finish where the mask says so, then bake."""
    for name, p in PAINT.items():
        if p["glow"]:
            continue
        n = Existing(bpy.data.materials[name])
        # The wind draws the soot out along the hull.
        streak = n.noise(1.0, 6, n.scaled((1.5, 0.42, 1.5)), 0.62)
        k = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", streak, 0.5), 1.5)), 0.12, 0.88)
        soot = n.mix(n.ramp(n.noise(2.2, 4), 0.42, 0.62), rgb(0x0B0A09), rgb(0x3A322D))
        # Bare metal shows through where the coat has flaked off.
        flake = n.math("MULTIPLY", n.ramp(n.noise(1.9, 5, rough=0.7), 0.60, 0.66), k)
        p["color"] = n.mix(n.math("MULTIPLY", flake, 0.7), n.mix(n.math("MULTIPLY", k, 0.94), p["color"], soot), rgb(0x8C8F94))
        p["rough"] = n.math("ADD", p["rough"], n.math("MULTIPLY", k, 0.42), clamp=True)
    bake(objects, 512, margin=3, **options)


def build():
    with patch.multiple(whole, Mesh=Struck, bake=burn):
        whole.build()


MODELS = {R + ".damaged": (build, {**whole.MODELS[R][1], "variantOf": R})}
