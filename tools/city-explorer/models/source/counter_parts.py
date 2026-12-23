"""Shapes and finishes shared by the counters, bars and desks.

Everything here is drawn on the map's own grid: x runs east, y runs south, both
from -12 to 12 across a tile, and z is 20 for a floor. Prop turns that into
Blender's axes. A run has its outer side to the north; a corner turns from north
to east. The map turns the finished pieces, so a run and a corner of one design
must end in the same outline, and nothing on a shared tile edge may be rounded.
"""

import numpy as np

from kit import *

TALL = SPEC["spaces"]["ground"]["unitsPerTile"][2] / 20
SIDES = {"w": (0, -12), "e": (0, 12), "n": (1, -12), "s": (1, 12)}


class Prop(Mesh):
    """Closed solids. joins lists the planes where the next piece carries on:
    sides of the tile by letter, or (axis, place) for a longer object."""

    def __init__(self, name, joins="", mirror=False):
        super().__init__(name)
        self.joins = [SIDES.get(s, s) for s in joins]
        self.east = -1 if mirror else 1

    def solid(self, faces, bevel=0.0, cut=None):
        """faces is [(points, material), ...] and must close. bevel cuts every
        sharp edge except those on the floor or against the next piece. cut is
        (x, side, material): only the part west (-1) or east (1) of x is kept."""
        bm, at = bmesh.new(), {}

        def vert(p):
            key = tuple(round(c, 4) for c in p)
            if key not in at:
                at[key] = bm.verts.new((p[0] * self.east, -p[1], p[2] * TALL))
            return at[key]

        for points, mat in faces:
            ring = list(dict.fromkeys(vert(p) for p in points))
            if len(ring) > 2:
                bm.faces.new(ring).material_index = self.slot(mat)
        if cut:
            x, side, mat = cut
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(x, 0, 0), plane_no=(-side, 0, 0), clear_outer=True)
            bm.faces.new([v for v in rim(bm)]).material_index = self.slot(mat)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if not all(e.is_manifold for e in bm.edges):
            raise ValueError(f"{self.name}: a solid is not closed")
        if bevel:
            place = lambda v: (v.co.x * self.east, -v.co.y, v.co.z)
            still = lambda e: any(all(abs(place(v)[k] - at) < 1e-3 for v in e.verts) for k, at in [*self.joins, (2, 0)])
            sharp = [e for e in bm.edges if e.calc_face_angle(0) > 0.6 and not still(e)]
            bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=1, affect="EDGES", profile=0.5, clamp_overlap=True, material=-1)
        self.withdraw(bm)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.verts.index_update()
        ids = [self.v(v.co) for v in bm.verts]
        for f in bm.faces:
            self.f([ids[v.index] for v in f.verts], self.slots[f.material_index])
        bm.free()

    def withdraw(self, bm):
        """Set the ends back behind the skin. An end that reaches the shared edge
        shows as a hairline wherever a pixel lands on the joint."""
        for k, at in self.joins:
            place = lambda v: v.co.x * self.east if k == 0 else -v.co.y
            ends = [f for f in bm.faces if all(abs(place(v) - at) < 1e-3 for v in f.verts)]
            if not ends:
                continue
            middle = sum((v.co for f in ends for v in f.verts), Vector()) / sum(len(f.verts) for f in ends)
            strips = bmesh.ops.inset_region(bm, faces=ends, thickness=0.02, depth=-0.06, use_even_offset=True, use_boundary=True)["faces"]
            # The sides of a recess in the end stay joined to it.
            edge = lambda f: next(e for e in f.edges if all(abs(place(v) - at) < 1e-3 for v in e.verts))
            outer = [f for f in strips if any(g.normal.dot((edge(f).verts[0].co + edge(f).verts[1].co) / 2 - middle) > 0
                                              for g in edge(f).link_faces if g is not f)]
            bmesh.ops.delete(bm, geom=outer, context="FACES_ONLY")

    def loft(self, rings, mat, ends=None, bevel=0.0, cut=None):
        """Skin rings of points and close both ends. mat is one material or
        mat(j, i) for side j between rings i and i + 1; ends is one or a pair."""
        pick = mat if callable(mat) else lambda j, i: mat
        ends = ends or pick(0, 0)
        first, last = ends if isinstance(ends, tuple) else (ends, ends)
        n = len(rings[0])
        faces = [([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], pick(j, i))
                 for i, (a, b) in enumerate(zip(rings, rings[1:])) for j in range(n)]
        self.solid([*faces, (rings[0], first), (rings[-1], last)], bevel, cut)

    def block(self, lo, hi, mat, bevel=0.0):
        self.plate(outline((lo[0], lo[1], hi[0], hi[1])), lo[2], hi[2], mat, bevel=bevel)

    def plate(self, points, lo, hi, mat, bevel=0.0, ends=None):
        self.loft([[(x, y, z) for x, y in points] for z in (lo, hi)], mat, ends, bevel)

    def extrude(self, points, axis, lo, hi, mat, bevel=0.0):
        """Points are (y, z) along x, or (x, z) along y."""
        self.loft([[(d, a, z) if axis == "x" else (a, d, z) for a, z in points] for d in (lo, hi)], mat, bevel=bevel)

    def rod(self, path, radius, mat, sides=8):
        """A round bar along [(point, sideways), ...]; sideways is level."""
        self.loft([[(p[0] + s[0] * radius * cos(a), p[1] + s[1] * radius * cos(a), p[2] + radius * sin(a) / TALL)
                    for a in [i * TAU / sides for i in range(sides)]] for p, s in path], mat)

    def turned(self, at, profile, mat, sides=8):
        """A turned shape from [(radius, z), ...], bottom first."""
        self.loft([[(at[0] + r * cos(a), at[1] + r * sin(a), z) for a in [(i + 0.5) * TAU / sides for i in range(sides)]]
                   for r, z in profile], mat)

    def finish(self, texture=512):
        ob = self.object()
        # Two colors on one flat side get their own patch of the picture, or its compression smears them together.
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        meets = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) < 0.01 and e.link_faces[0].material_index != e.link_faces[1].material_index]
        bmesh.ops.split_edges(bm, edges=meets)
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.set_sharp_from_angle(angle=math.radians(50))
        # Broad faces keep their own normal and the cut edges blend between them.
        m = ob.modifiers.new("normals", "WEIGHTED_NORMAL")
        m.keep_sharp = True
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=m.name)
        # A wide margin keeps the empty background out of thin parts seen from afar.
        for img in bake([ob], texture, occlusion=1.2, margin=16).values():
            spread(img)


def spread(img):
    """Carry the baked colors on over the black background. The picture's
    compression would smear black into the corners of the patches."""
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    known = px[..., :3].any(2)
    while not known.all():
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            new = np.roll(known, step, axis) & ~known
            px[new] = np.roll(px, step, axis)[new]
            known |= new
    img.pixels.foreach_set(px.ravel())
    img.update()


def rim(bm):
    """The corners of the one open loop left by a cut, in order."""
    edges = [e for e in bm.edges if e.is_boundary]
    loop = [edges[0].verts[0], edges[0].verts[1]]
    while len(loop) < len(edges):
        loop.append(next(e.other_vert(loop[-1]) for e in edges if loop[-1] in e.verts and e.other_vert(loop[-1]) is not loop[-2]))
    return loop


# ------------------------------------------------------------------ outlines


def outline(box, free="nesw", round=None, r=0.0, steps=1, inset=0.0):
    """A box seen from above, clockwise from its north-west corner. Only the
    free sides move in by inset. One corner may be rounded."""
    x, y, X, Y = box
    d = lambda side: inset if side in free else 0
    out = []
    for name, u, v, cx, cy, quarter in (
        ("nw", x + d("w"), y + d("n"), x + r, y + r, 2), ("ne", X - d("e"), y + d("n"), X - r, y + r, 3),
        ("se", X - d("e"), Y - d("s"), X - r, Y - r, 0), ("sw", x + d("w"), Y - d("s"), x + r, Y - r, 1)):
        if name == round:
            out += [(cx + (r - inset) * cos(a), cy + (r - inset) * sin(a)) for a in [(quarter + i / steps) * pi / 2 for i in range(steps + 1)]]
        else:
            out.append((u, v))
    return out


# A station is an outer point and an inner one, each with its outward direction.
# gap is how far the outer side stands in from the tile's edge.


def straight(depth, gap=0.0, xs=(-12, 12)):
    return [((x, gap - 12), (0, -1), (x, gap - 12 + depth), (0, 1)) for x in xs]


def corner(depth, gap=0.0, round=0.0, steps=1):
    e = 12 - gap
    q, i = (e - depth, depth - e), (-1, 1)
    bend = [((e, -e), (1, -1), q, i)]
    if round:
        bend = [((e - round + round * cos(a), round - e + round * sin(a)), (cos(a), sin(a)), q, i)
                for a in [(k / steps - 1) * pi / 2 for k in range(steps + 1)]]
    return [((-12, -e), (0, -1), (-12, q[1]), (0, 1)), *bend, ((e, 12), (1, 0), (q[0], 12), (-1, 0))]


def section(stations, profile):
    """A ring at each station from [(distance, z), ...], measured outward from
    the outer side, or from the inner side where a third value is set."""
    rings = []
    for p, o, q, i in stations:
        ring = []
        for d, z, *inner in profile:
            a, way = (q, i) if inner else (p, o)
            ring.append((a[0] + d * way[0], a[1] + d * way[1], z))
        rings.append(ring)
    return rings


# ------------------------------------------------------------------ finishes


def grain(dark, bend=None, even=False, pitch=1.0, amount=0.6, sway=5.0):
    """Long wood grain. Its lines cross a shared tile edge at the same places in
    every piece of a design. bend is the outer corner that they turn round. even
    makes them mirror across the run, for a design that joins either way round.
    sway is how far they wander."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
        across = y
        if bend:
            east, north = (n.math("MULTIPLY", v, s) for v, s in ((x, 1 if "e" in bend else -1), (y, 1 if "n" in bend else -1)))
            across = n.math("MAXIMUM", east, north)
        if even:
            across = n.math("ABSOLUTE", across)
        ax, ay = (n.math("ABSOLUTE", v) for v in (x, y))
        inside = n.math("SUBTRACT", 1.0, n.ramp(n.math("MAXIMUM", ax, ay), 5.0, 11.8))
        drift = n.math("MULTIPLY", n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.14, 1), 0.5), sway), inside)
        line = n.math("ADD", n.math("ADD", across, drift), n.math("MULTIPLY", z, 0.8))
        at = n.new("CombineXYZ", {0: n.math("MULTIPLY", line, pitch)}).outputs[0]
        h = n.new("TexNoise", {"Vector": at, "Scale": 1.0, "Detail": 3.0, "Roughness": 0.6}).outputs[0]
        t = n.math("MULTIPLY", n.ramp(h, 0.4, 0.66), amount)
        return n.mix(t, c, rgb(dark)), n.math("ADD", r, n.math("MULTIPLY", t, 0.12)), (n.math("MULTIPLY", t, -1.0), 0.015)
    return make


class Look:
    """The materials of one model."""

    def __init__(self, model):
        self.model = model

    def __call__(self, name, color, rough=0.45, metal=0.0, **more):
        full = f"{self.model}.{name}"
        # Edges are cut in the mesh; a baked bevel would crease every joint.
        material(full, color, rough, metal, bevel=0, **more)
        return full

    def wood(self, name, color, dark, rough=0.42, **more):
        return self(f"{name}.paint", color, rough, custom=grain(dark, **more))

    def chrome(self, name="rail", color=0xB6B6B6):
        return self(f"{name}.trim", color, 0.22, 1.0)


def entry(build, covers, *guesses):
    """covers lists the map sprites this piece stands for, in any turn."""
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers.split(),
                   **({"inferred": list(guesses)} if guesses else {})}
