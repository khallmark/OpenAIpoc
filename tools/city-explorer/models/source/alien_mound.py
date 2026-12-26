"""The low mound of the alien nest: a flat, speckled top over four rolled ribs, held by spines.

Sprites 40G160 to 40G184 show it on six by eight Ground tiles. Tiles in its straight
sides repeat, so the model has each of them once and stands on five by five. The maps
also lay its front edge, 40G170, in a row as a bank. Every tile is therefore closed down
to the storey's zero on all four sides, and its cut edges meet any other straight tile's.

Heights follow the game's own collision steps, so that units stand on the surface."""

from alien_growth_parts import Skin
from tabletop_parts import *

USES = ["alien_growth_parts.py", "creature_parts.py", "flesh_parts.py", "pod_parts.py", "tabletop_parts.py"]

R = "alien-mound"
# Half the model, half its straight middle, the reach of a corner from there, and how round
# a corner is: 2 would be a circle.
HALF, STRAIGHT, REACH, ROUND = 60, 12, 41.5, 1.5
LINES = (-60, -36, -12, 12, 36, 60)
FLOOR = 2
# Height by the distance inward from the rim, and the grooves between the ribs.
SLOPE = [(0, 2), (3.5, 3.2), (7, 4.7), (10.5, 6.1), (14, 7.4), (17.5, 8.5), (21, 9.8), (24.5, 11.2), (28.5, 12.7)]
GROOVES = (0, 6.3, 12.2, 18, 23.8)
STEPS = 8  # faces round a corner
INSET, DROP = 1.7, 1.0  # of the cut sides


def height(d):
    for (a, z), (b, Z) in zip(SLOPE, SLOPE[1:]):
        if d <= b:
            return z + (Z - z) * max(0, d - a) / (b - a)
    return SLOPE[-1][1]


def rows():
    """(distance from the rim, height) from the rim to the top."""
    out = [(0, FLOOR)]
    for a, b in zip(GROOVES, GROOVES[1:]):
        w = b - a
        out += [(a + w * t, height(a + w * t) + up) for t, up in ((0.22, 0.45), (0.55, 0.7), (0.85, 0.3), (1, -0.35))]
    return out + [(25.2, height(25.2) + 0.35), (28.5, height(28.5))]


def outline(reach):
    """A closed line round the mound, that far from the ends of its straight middle."""
    out = []
    for quarter in range(4):
        cx, cy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[quarter]
        for i in range(STEPS + 1):
            a = (quarter + i / STEPS) * pi / 2
            x, y = cos(a), sin(a)
            far = reach(x, y) if callable(reach) else reach / (abs(x) ** ROUND + abs(y) ** ROUND) ** (1 / ROUND)
            out.append((cx * STRAIGHT + x * far, cy * STRAIGHT + y * far))
    return out


def cut(poly, axis, limit, keep):
    """The part of a polygon below (keep=1) or above (keep=-1) a limit."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = (p[axis] - limit) * keep, (q[axis] - limit) * keep
        if a <= 1e-9:
            out.append(p)
        if min(a, b) < -1e-9 and max(a, b) > 1e-9:
            # Neighbours must find the same point on the edge they share.
            u, v = sorted((p, q))
            t = (limit - u[axis]) / (v[axis] - u[axis])
            out.append(tuple(limit if i == axis else m + (n - m) * t for i, (m, n) in enumerate(zip(u, v))))
    return out


def tiles(poly):
    for i, (x, X) in enumerate(zip(LINES, LINES[1:])):
        for j, (y, Y) in enumerate(zip(LINES, LINES[1:])):
            part = poly
            for axis, limit, keep in ((0, x, -1), (0, X, 1), (1, y, -1), (1, Y, 1)):
                part = cut(part, axis, limit, keep) if part else part
            if len(part) > 2:
                yield i, j, part


def body(k, top, soil):
    ring = lambda d, z: [(x, y, z) for x, y in outline(REACH - d)]
    line = rows()
    edge = [(x, y, FLOOR) for x, y in outline(lambda x, y: (HALF - STRAIGHT) / max(abs(x), abs(y)))]
    # The strip beside the rim keeps its shade from spreading over the whole tile.
    rings = [edge, ring(-3, FLOOR), *(ring(d, z) for d, z in line)]
    bands = [([a[j], a[(j + 1) % len(a)], b[(j + 1) % len(a)], b[j]], soil if n < 2 else top)
             for n, (a, b) in enumerate(zip(rings, rings[1:])) for j in range(len(a))]
    bands.append((rings[-1], top))
    pieces = [(i, j, part, ink) for poly, ink in bands for i, j, part in tiles(poly)]
    with k.part():
        for _, _, part, ink in pieces:
            x, y, z = part[0]
            k.face(part, (*[sum(p[n] for p in part) / len(part) for n in (0, 1)], -20), ink)
    # The sides of each tile. Closer under the top they would shine through it from afar, as
    # a line along every seam. Set back that far, they still close the view under its lip.
    sides = {}
    for i, j, part, _ in pieces:
        for axis, n in ((0, i), (1, j)):
            for limit, way in ((LINES[n], 1), (LINES[n + 1], -1)):
                on = [p for p in part if abs(p[axis] - limit) < 1e-6]
                sides.setdefault((i, j, axis, limit, way), {}).update({round(p[1 - axis], 4): p[2] for p in on})
    for (_, _, axis, limit, way), line in sides.items():
        spot = lambda along, z: (limit + way * INSET, along, z) if axis == 0 else (along, limit + way * INSET, z)
        along = sorted(line)
        # Points in the middle of a straight run add nothing.
        along = [a for n, a in enumerate(along) if n in (0, len(along) - 1)
                 or abs(line[a] - line[along[n - 1]] - (line[along[n + 1]] - line[along[n - 1]]) * (a - along[n - 1]) / (along[n + 1] - along[n - 1])) > 1e-4]
        face = [spot(a, line[a] - DROP) for a in along] + [spot(along[-1], 0), spot(along[0], 0)]
        inside = [sum(p[n] for p in face) / len(face) for n in range(3)]
        inside[axis] += way
        with k.part():
            k.face(face, inside, soil)


def spine(k, ink, foot, way, ends, lane, spots):
    """A bar up the side, from one distance from the rim to another. `foot` is where the
    straight middle ends and `way` leads outward from there. Its underside is left out.
    `spots` gets the place of every corner in one of the lanes of the picture."""
    far = (abs(way[0]) ** ROUND + abs(way[1]) ** ROUND) ** (1 / ROUND)
    side = (-way[1], way[0])
    first, last = -5.6, 28
    start, end = ends
    path = [start, *[d for d in (-4.6, 0, 6, 13, 20, 25.5) if start + 0.3 < d < end - 0.3], end]
    rings = []
    for d in path:
        reach = (REACH - d) / far
        x, y = foot[0] + way[0] * reach, foot[1] + way[1] * reach
        z = height(d) if d > 0 else FLOOR
        thin = 0.3 if d in (first, last) else 0.85 if d < 0 else 1
        rings.append([(x + side[0] * w * thin, y + side[1] * w * thin, z + up * thin)
                      for w, up in ((-1.75, -0.5), (-1.15, 1.05), (0, 1.5), (1.15, 1.05), (1.75, -0.5))])
        for n, p in enumerate(rings[-1]):
            spots[key(k.real(p))] = ((d - first) / (last - first), (lane + 0.1 + n * 0.2) / LANES)
    middle = lambda *rows: [sum(p[n] for row in rows for p in row) / sum(map(len, rows)) for n in range(3)]
    with k.part():
        for a, b in zip(rings, rings[1:]):
            for n in range(4):
                k.face([a[n], a[n + 1], b[n + 1], b[n]], middle(a, b), ink)
        for ring, near in ((rings[0], rings[1]), (rings[-1], rings[-2])):
            k.face(ring, middle(near), ink)


LANES = 8
key = lambda p: tuple(round(c, 3) for c in p)


def unwrap(ob, spots):
    """One view from above for the whole top, so that no line shows between tiles. The
    spines lie in lanes beside it, and all sides share a strip above it."""
    me = ob.data
    uv = me.uv_layers.new(name="UVMap").data
    for f in me.polygons:
        slot = me.materials[f.material_index].name.split(".")[1]
        for i in f.loop_indices:
            p = me.vertices[me.loops[i].vertex_index].co
            if slot == "spine":
                u, v = spots[key(p)]
                uv[i].uv = 0.89 + 0.10 * u, 0.01 + 0.86 * v
            elif f.normal.z > 0.1:
                uv[i].uv = [0.01 + 0.86 * (c / (2 * HALF) + 0.5) for c in (p.x, p.y)]
            else:
                along = p.x if abs(f.normal.y) > 0.5 else p.y
                uv[i].uv = 0.01 + 0.86 * (along / (2 * HALF) + 0.5), 0.89 + 0.10 * p.z / (15 * TALL)


def paint_mound(n, c, r):
    s = Skin(n, c, r)
    across = lambda v: n.math("MAXIMUM", n.math("SUBTRACT", n.math("ABSOLUTE", v), float(STRAIGHT)), 0.0001)
    power = lambda v, e: n.math("POWER", v, e)
    d = n.math("SUBTRACT", REACH, power(s.add(power(across(s.x), ROUND), power(across(s.y), ROUND)), 1 / ROUND))
    # Fine speckles without broad patches, which would show where a tile repeats.
    grain, fleck, moss = n.noise(0.5, 2), n.noise(0.62, 2, distort=0.8), n.noise(0.3, 3, distort=0.8)
    s.over(s.ramp(grain, 0.49, 0.53), 0xFFFFC0, 0.9)
    s.over(s.ramp(fleck, 0.59, 0.62), 0xD0A25C, 0.75)
    side = s.ramp(d, 27.5, 23.5)
    s.over(side, 0xC2A750, 0.85)
    s.over(s.mul(side, s.ramp(grain, 0.46, 0.52)), 0xE3D67C, 0.85)
    s.over(s.mul(side, s.ramp(moss, 0.50, 0.55)), 0x7D8A22, 0.8)
    s.over(s.mul(side, s.ramp(fleck, 0.57, 0.61)), 0xA0703A, 0.65)
    for groove in GROOVES[1:]:
        near = n.math("ABSOLUTE", n.math("SUBTRACT", d, groove))
        s.over(s.ramp(near, 1.5, 0.4), 0x3C411C, 0.85)
    s.over(s.ramp(d, 1.6, 0.2), 0x4C4628, 0.8)
    s.raise_(grain, 0.6)
    s.raise_(fleck, 0.4)
    return s.done(0.16)


def paint_soil(n, c, r):
    s = Skin(n, c, r)
    s.over(s.ramp(n.noise(0.42, 2, distort=0.5), 0.49, 0.53), 0x875E37, 0.95)
    return s.done(0.03)


def paint_spine(n, c, r):
    s = Skin(n, c, r)
    s.over(s.ramp(n.noise(0.7, 3), 0.45, 0.62), 0xFFF9B8, 0.7)
    s.over(s.ramp(n.noise(0.5, 3), 0.58, 0.68), 0xC79A5C, 0.6)
    return s.done(0.08)


def build():
    k, f, spots = Plan("mound"), Finish(R, bevel=0), {}
    top = f.new("body.hide", 0xDDD078, 0.62, custom=paint_mound)
    soil = f.new("soil.hide", 0x7C5338, 0.85, custom=paint_soil)
    bone = f.new("spine.claw", 0xF4E394, 0.5, custom=paint_spine)
    body(k, top, soil)
    # One on the middle of every straight tile. It is cut at the edge between two tiles and
    # closed there, because the bank along the magma has only its lower part.
    line = REACH - (36 - STRAIGHT)
    for lane, (x, y) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        for ends in ((-5.6, line - 0.01), (line + 0.01, 28)):
            spine(k, bone, (x * STRAIGHT, y * STRAIGHT), (x, y), ends, lane, spots)
    for lane, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)), 4):
        spine(k, bone, (x * STRAIGHT, y * STRAIGHT), (x * 0.7071068, y * 0.7071068), (-5.6, 28), lane, spots)
    ob = k.mesh.object()
    ob.data.set_sharp_from_angle(angle=math.radians(50))
    unwrap(ob, spots)
    # The kit unwraps only what is in view, so this layout is hidden from it.
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.hide(unselected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bake([ob], 1024, occlusion=3.0, margin=6)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.reveal()
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.data.uv_layers.remove(ob.data.uv_layers[1])  # the kit's empty layer


MODELS = {R: entry(build, "40G160-184", "the sides away from the map's camera", "the cut sides of a tile")}
