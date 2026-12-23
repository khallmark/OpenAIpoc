"""Shapes and finishes shared by the small room props of the Ground maps:
televisions, screens, tubs, stands and tables.

Sizes come from the outlines of the original sprites. One unit is one ground
voxel, the origin is on the floor at the middle of the object, and the front
faces -Y. `covers` names the map sprites a model stands in for.
"""

from item_parts import *

USES = ["item_parts.py", "small_room_parts.py"]

TALL = 1.633


def grain(dark, along, scale=1.0):
    """Clean wood: long, low-contrast streaks along one axis."""
    stretch = [2.2 * scale] * 3
    stretch[along] = 0.12 * scale

    def make(n, c, r):
        s = n.noise(1.0, 4, n.scaled(tuple(stretch)), 0.55, 0.6)
        t = n.ramp(s, 0.36, 0.66)
        return n.mix(n.math("MULTIPLY", t, 0.75), c, rgb(dark)), n.math("ADD", r, n.math("MULTIPLY", t, 0.08)), (s, 0.03)
    return make


def lacquer(look, name, color, rough=0.32, **more):
    """A plain, clean finish; props carry no dirt that the sprites do not show."""
    return look.new(name, color, rough, **{"bevel": 0, **more})


def stack(m, mat, rings, bevel):
    """A solid through rings of four corners, with its hard edges rounded."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sharp = [e for e in bm.edges if e.calc_face_angle(0) > 0.35]
    bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=2, affect="EDGES", profile=0.5, clamp_overlap=True)
    m.bm(bm, mat, smooth=False)


def surround(m, mat, outer, inner, height, lip=0.12):
    """A raised frame between two outlines (x, y), lying on z = 0."""
    n = len(outer)
    mix = lambda t: [(lerp(a, c, t), lerp(b, d, t)) for (a, b), (c, d) in zip(outer, inner)]
    loops = [(outer, 0), (outer, height - lip), (mix(0.25), height), (mix(0.75), height), (inner, height - lip), (inner, 0), (outer, 0)]
    for (a, h), (b, k) in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.f([m.v((*a[i], h)), m.v((*a[j], h)), m.v((*b[j], k)), m.v((*b[i], k))], mat, False)


def oval(path, sides):
    """Rings about a path in the x-z plane from (x, z, half width, half depth)."""
    pts = [Vector((x, 0, z)) for x, z, *_ in path]
    rings = []
    for k, (p, (*_, wide, deep)) in enumerate(zip(pts, path)):
        d = (pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        up = Vector((-d.z, 0, d.x))
        rings.append([p + Vector((0, wide * cos(a), 0)) + up * deep * sin(a) for a in [i * TAU / sides for i in range(sides)]])
    return rings


def finish(m):
    # Few samples leave blotches on large plain surfaces.
    bpy.context.scene.cycles.samples = 64
    bake([m.object()], 512, occlusion=3.0, margin=14)


def tall(profile):
    """Heights on the maps' grid of 20 per floor, in units."""
    return [(z * TALL, r) for r, z in profile]


def entry(build, covers, *inferred):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}
