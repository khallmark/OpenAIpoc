"""Grow hair as overlapping tapered locks combed over the head.

Roots are chosen on the unshaped scalp, so a hairline fits every head. Each
lock then runs over the finished head and shoulders and never enters them.
`count` and `width` trade fine locks for fewer triangles."""

import math

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import make


def smooth(a, b, v):
    t = min(1, max(0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def scalp(r, recede=0.0):
    """How far a rest point lies inside the hairline; positive has hair.

    `recede` lifts the front edge, most at the temples."""
    x, y, z = abs(r[0]), r[1], r[2]
    if x > 0.655 and 6.80 < y < 7.52 and -0.05 < z < 0.62:
        return -1  # The ear.
    # Front edge from the middle of the forehead round to the sideburn.
    front = np.interp(x, [0, 0.20, 0.38, 0.50, 0.60, 0.66, 0.72], [7.93, 7.92, 7.87, 7.76, 7.52, 7.32, 7.20])
    if recede and y > 7.55:
        front += recede * (0.30 + 0.55 * smooth(0.10, 0.38, x)) + 0.5 * recede * max(0, 1.25 - z)
    if z > 0.55:
        return y - front if x < 0.60 else min(y - front, 0.95 - z + 0.4 * (y - 7.4))
    if z > 0.0:
        return y - 7.18
    # Nape, lowest behind the ears.
    return y - np.interp(x, [0, 0.35, 0.6, 0.9], [6.42, 6.38, 6.62, 6.95]) - 0.25 * max(0, z + 0.35)


def jaw(r):
    """The same for a beard and moustache."""
    x, y, z = abs(r[0]), r[1], r[2]
    if z < 0.42 or y < 6.12 or y > 7.2:
        return -1
    cheek = np.interp(x, [0, 0.10, 0.24, 0.33, 0.48, 0.60, 0.70], [6.80, 6.83, 6.80, 6.72, 6.76, 6.95, 7.15]) - y
    mouth = math.hypot(x / 0.285, (y - 6.605) / 0.118) - 1
    return min(cheek, 0.25 * mouth)


def buzz(r, u, q):
    """Clipped to a few millimetres."""
    return {"way": (0.3 * r[0], -0.5, 0.35 if r[2] > 0.6 else -0.4), "up": 0.35, "length": 0.07 + 0.03 * u[1], "lift": 0.010, "fall": 0.05, "ends": 0.7}


def crop(r, u, q):
    """A man's short cut: clipped sides, longer top pushed up and across."""
    x, y, z = r
    top, front = smooth(7.72, 8.12, y), smooth(0.5, 1.15, z)
    side = parted(x, z, 0.26, u[0])
    way = (side * 0.75 * top + 0.15 * x, -0.75 * (1 - top), 0.45 * front * top - 0.55 * (1 - front))
    return {"way": way, "up": 0.30 + 0.25 * top * front, "length": 0.13 + 0.50 * top + 0.12 * u[1], "lift": 0.03 + 0.17 * top * (0.7 + 0.3 * u[2]), "fall": 0.10, "wave": 0.012, "ends": 0.7, "free": 5.5}


def combed(r, u, q):
    """Thin hair combed straight back."""
    x, y, z = r
    top = smooth(7.6, 8.1, y)
    return {"way": (0.10 * x, -0.65 * (1 - top), -1.0), "length": 0.30 + 0.45 * top + 0.12 * u[1], "lift": 0.025 + 0.05 * top * (0.6 + 0.4 * u[2]), "fall": 0.06, "wave": 0.010, "ends": 0.6, "free": 5.5}


def coils(r, u, q):
    """Short tight curls that stand away from the head."""
    top = smooth(7.0, 8.1, r[1])
    return {"way": (0.2 * (u[0] - 0.5), 0.2 * (u[1] - 0.5), 0.2 * (u[2] - 0.5)), "up": 0.95, "length": (0.16 + 0.30 * top) * (0.75 + 0.35 * u[1]), "lift": 0.02, "fall": 0.0, "wave": 0.030, "curl": 0.16, "step": 0.022, "ends": 0.3, "loose": True}


def beard(r, u, q):
    """A full, trimmed beard."""
    x, y, z = r
    lip = y > 6.70 and abs(x) < 0.30
    way = (0.9 * (1 if x > 0 else -1), -0.35, 0.1) if lip else (-0.25 * x, -1.0, 0.25)
    return {"fringe": True, "way": way, "up": 0.25, "length": 0.10 + 0.04 * u[1] if lip else 0.12 + 0.07 * u[1] + 0.09 * smooth(0.40, 0, abs(x)), "lift": 0.015 + 0.03 * u[2], "fall": 0.12, "wave": 0.018, "ends": 0.7, "loose": True}


def parted(x, z, at, u):
    """-1 or 1 beside a parting that fades out behind the crown."""
    front = (1 if x > at + 0.10 * (u - 0.5) else -1)
    behind = max(-1, min(1, 2.6 * x))
    return front + (behind - front) * smooth(0.35, -0.05, z)


def pixie(r, u, q):
    """Cropped, parted on her right, swept over the forehead."""
    x, y, z = r
    side = parted(x, z, -0.28, u[0])
    top = smooth(7.55, 8.05, y)
    front = smooth(0.55, 1.15, z)
    back = smooth(0.25, -0.45, z)
    way = (side * (0.95 * top + 0.05), -0.30 - 0.45 * (1 - top), 0.75 * front * top - 0.55 * back - 0.95 * (1 - top) * (1 - back))
    size = 0.20 + 0.42 * top * (1 - 0.30 * back) + 0.30 * front * top + 0.18 * u[1]
    if y < 7.2:
        size *= 0.7
    return {"way": way, "length": size, "lift": 0.030 + 0.03 * u[2] + 0.13 * top * (0.7 + 0.3 * u[2]), "fall": 0.10, "wave": 0.012, "ends": 0.75, "free": 5.5}


def long(r, u, q):
    """Tall at the crown, soft fringe, falling behind the shoulders."""
    x, y, z = r
    if z > 0.80 and y > 7.80 + 0.10 * abs(x) and abs(x) < 0.52 and z + 0.55 * (y - 8.0) > 1.05 - 0.50 * u[0]:
        return {"fringe": True, "way": (0.42 * x + 0.05, -0.55, 1.0), "to": 7.49 - 0.30 * abs(x) + 0.05 * u[1] - 0.55 * max(0, abs(x) - 0.36), "length": 1.25, "lift": 0.05 + 0.03 * u[2], "fall": 0.30, "wave": 0.006, "ends": 0.5}
    top = smooth(7.6, 8.3, y)
    front = smooth(0.35, 1.0, z)
    return {"way": (0.75 * max(-1, min(1, 2.4 * x)), -0.55 - 0.4 * (1 - top), -0.85 + 0.35 * front), "to": 4.55 + 0.45 * u[1] + 0.25 * abs(x), "length": 5.5, "lift": (0.06 + 0.17 * top) * (0.62 + 0.38 * u[2]), "fall": 0.16, "wave": 0.014, "free": 7.0, "within": 1.25, "back": 1.1, "ends": 0.45}


def waves(r, u, q):
    """Parted on her left, loose waves to the collar."""
    x, y, z = r
    side = parted(x, z, 0.24, u[0])
    top = smooth(7.55, 8.2, y)
    front = smooth(0.35, 1.05, z)
    way = (side * (0.55 + 0.60 * top), -0.30 + 0.42 * front * top - 0.6 * (1 - top), 0.30 * front * top - 0.62 * (1 - front))
    return {"way": way, "to": 5.95 + 0.34 * u[1] - 0.10 * front, "length": 3.6, "lift": (0.12 + 0.17 * top) * (0.6 + 0.4 * u[2]), "free": 7.0, "clear": 0.57, "fall": 0.17 - 0.07 * front * top, "wave": 0.085, "turns": 1.5, "back": 0.16, "ends": 0.6}


def hold(y, s):
    """How closely hair follows the surface: tight on the skull, free below the jaw."""
    return 0.75 * smooth(s.get("free", 6.6), s.get("free", 6.6) + 0.7, y)


STYLES = {"pixie": pixie, "long": long, "waves": waves, "buzz": buzz, "crop": crop, "combed": combed, "coils": coils, "beard": beard}


def material(name, dark, light):
    n = make.Nodes(f"{name} hair")
    across, along, lock = n.split(n.attr("lock"))
    at = n.new("CombineXYZ", {0: n.math("MULTIPLY", across, 7.0), 1: n.math("MULTIPLY", along, 1.1), 2: n.math("MULTIPLY", lock, 90.0)}).outputs[0]
    strand = n.noise(at, 1.6, 3)
    tint = n.math("ADD", n.math("MULTIPLY", n.ramp(strand, 0.30, 0.70), 0.62), n.math("MULTIPLY", lock, 0.38))
    c = n.mix(tint, make.srgb(dark), make.srgb(light))
    c = n.mix(n.ramp(along, 0.0, 0.32, 0.50, 0.0), c, tuple(0.55 * v for v in make.srgb(dark)[:3]) + (1,))
    bump = n.new("Bump", {"Strength": 0.55, "Distance": 0.012, "Height": strand}).outputs[0]
    return n.surface(base_color=c, roughness=0.40, anisotropic=0.75, normal=bump, tangent=n.new("Tangent", direction_type="UV_MAP", uv_map="uv").outputs[0], specular_ior_level=0.55, sheen_weight=0.12)


def surface(base, points, tri, over_ears):
    """What hair rests on: head without ears, or a hull that spans the ears."""
    rest, solid = base.rest, points.copy()
    ear = (np.abs(rest[:, 0]) > 0.60) & (rest[:, 1] > 6.75) & (rest[:, 1] < 7.60) & (rest[:, 2] > -0.25) & (rest[:, 2] < 0.70)
    near = [t for t in tri if rest[t[0], 1] > 2.5 and abs(rest[t[0], 0]) < 2.6]
    edges = np.array(near)[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    edges = np.concatenate([edges, edges[:, ::-1]])
    edges = edges[ear[edges[:, 0]]]
    n = np.maximum(1, np.bincount(edges[:, 0], minlength=len(solid)))
    for _ in range(150):
        mean = np.stack([np.bincount(edges[:, 0], solid[edges[:, 1], k], len(solid)) for k in range(3)], 1) / n[:, None]
        solid[ear] = mean[ear]
    verts, faces = [Vector(p) for p in solid], [tuple(map(int, t)) for t in near]
    if over_ears:
        ids = np.unique(np.array(tri))
        ids = ids[(rest[ids, 1] > 6.85) & (rest[ids, 2] < 0.72)]
        hull = bmesh.new()
        for i in ids:
            hull.verts.new(points[i])
        bmesh.ops.convex_hull(hull, input=hull.verts)
        bmesh.ops.triangulate(hull, faces=hull.faces)
        hull.normal_update()
        hull.verts.index_update()
        first = len(verts)
        verts += [v.co.copy() for v in hull.verts]
        faces += [tuple(first + v.index for v in f.verts) for f in hull.faces]
        hull.free()
    return BVHTree.FromPolygons(verts, faces)


def grow(base, points, spec, name):
    rng = np.random.default_rng(spec.get("seed", 5))
    style = STYLES[spec["style"]]
    region = jaw if spec["style"] == "beard" else lambda r: scalp(r, spec.get("recede", 0))
    low = 6.1 if spec["style"] == "beard" else 6.2
    body = base.faces_of("body")
    tri = [t for k in body for f in [base.faces[k]] for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]
    skull = surface(base, points, tri, spec.get("over_ears", False))
    # Roots spread evenly over the scalp.
    head = np.array([t for t in tri if base.rest[list(t), 1].min() > low and region(base.rest[list(t)].mean(0)) > -0.05])
    a, b, c = (points[head[:, k]] for k in range(3))
    normal = np.cross(b - a, c - a)
    area = np.linalg.norm(normal, axis=1)
    count = spec["count"]
    pick = rng.choice(len(head), count * 3, p=area / area.sum())
    w = rng.dirichlet((1, 1, 1), count * 3)
    P, R = (np.einsum("ij,ijk->ik", w, s[head[pick]]) for s in (points, base.rest))
    shift = points[base.groups["joint-head"], 1].mean() - base.rest[base.groups["joint-head"], 1].mean()
    neck = points[base.groups["joint-neck"]].mean(0)
    high = points[base.groups["body"], 1].max()
    eyes = points[base.groups["helper-l-eye"]].max(0)
    verts, faces, info, uvs = [], [], [], []
    done = 0
    for p, r, nrm in zip(P, R, normal[pick] / area[pick][:, None]):
        if done == count:
            break
        inside = region(r)
        if inside < 0.012 * rng.random():
            continue
        done += 1
        u = rng.random(4)
        s = style(r, u, inside)
        way = Vector(s["way"]).normalized()
        nrm = Vector(nrm)
        way = (way - nrm * way.dot(nrm)).normalized() * (1 - s.get("up", 0.2)) + nrm * s.get("up", 0.2)
        size, end = s["length"], s.get("to")
        end = None if end is None else end + shift
        steps = max(4 if size < 0.1 else 8, min(44, int(size / s.get("step", 0.09))))
        step = size / steps
        # A thin edge of short, fine hair softens the hairline.
        edge = smooth(0, 0.10, inside)
        lift = s["lift"] * (0.25 + 0.75 * smooth(0, 0.42, inside))
        q, d, path, out = Vector(p) - nrm * 0.01, way.normalized(), [], []
        turn = rng.uniform(-0.3, 0.3) + 2.1 * r[2] + 1.3 * abs(r[0])
        run = 0.0
        for k in range(steps + 1):
            hit, n, _, far = skull.find_nearest(q)
            n = n if far < 0.5 else Vector((q.x - neck[0], 0, q.z - neck[2])).normalized()
            gap = (q - hit).dot(n) if far < 0.5 else 1
            want = lift * smooth(0, 0.16, run)
            if gap < want:
                q = q + n * (want - gap)
            elif far < 0.6 and run > 0.1 and not s.get("loose"):
                # Hair clings: it follows the head round instead of flying off.
                q = q - n * (gap - want) * hold(q.y - shift, s)
            path.append(q.copy())
            out.append(n)
            if end is not None and q.y < end:
                break
            pull = Vector((0, -1, 0))
            if s.get("back") and q.y < 7.35 + shift:
                pull += Vector((0, 0, -s["back"] * smooth(-0.55, 0.45, q.z)))
            d = (d.lerp(pull.normalized(), s["fall"] * (0.35 + 0.65 * smooth(0, 0.5, run)))).normalized()
            if gap < want + 0.03 and d.dot(n) < 0:
                d = (d - n * d.dot(n)).normalized()
            q = q + d * step
            run += step
        m = len(path)
        if m < 3 or not s.get("fringe") and any(abs(v.x) < s.get("clear", 0.66) and v.y < 7.50 + shift and v.z > eyes[2] - 0.42 for v in path):
            continue  # Too short, or across the face.
        if not s.get("loose") and max(v.y for v in path) > high + 1.1 * s["lift"] or any(abs(v.x) > s.get("within", 9) for v in path):
            continue  # Standing up, or spilling over the shoulder.
        for _ in range(2):
            path = [path[0]] + [path[i] * 0.5 + (path[i - 1] + path[i + 1]) * 0.25 for i in range(1, m - 1)] + [path[-1]]
        first = len(verts)
        wide = spec["width"] * rng.uniform(0.7, 1.25) * (0.45 + 0.55 * edge)
        whole = sum((b - a).length for a, b in zip(path, path[1:]))
        for i, (q, n) in enumerate(zip(path, out)):
            t = i / (m - 1)
            go = (path[min(m - 1, i + 1)] - path[max(0, i - 1)]).normalized()
            across = go.cross(n).normalized()
            if s.get("wave") and not s.get("curl"):
                at = turn + s.get("turns", 1.0) * 2 * math.pi * t * whole / 1.6
                q = q + across * s["wave"] * smooth(0.12, 0.5, t) * math.sin(at) + n * 0.7 * s["wave"] * smooth(0.12, 0.5, t) * (1 + math.cos(at))
            if s.get("curl"):
                at = 2 * math.pi * t * whole / s["curl"] + 6.28 * u[0]
                q = q + (across * math.cos(at) + n.cross(across).normalized() * math.sin(at)) * s["wave"] * smooth(0, 0.2, t)
            e = s.get("ends", 0.4)
            half = 0.5 * wide * (0.55 + 0.45 * smooth(0, 0.2, t)) * (1 - smooth(1 - e, 1.0, t) * 0.94)
            for side, up in ((-1, 0), (0, spec.get("arch", 0.16)), (1, 0)):
                verts.append(q + across * half * side + n * half * up)
                info.append((side, t * whole, u[3]))
                uvs.append(((side + 1) / 2, t))
            if i:
                b = first + 3 * i
                faces += [(b - 3, b - 2, b + 1, b), (b - 2, b - 1, b + 2, b + 1)]
    corner = np.array(uvs)[np.array(faces).ravel()]
    o = make.add(f"{name} hair", np.array(verts), faces, material(name, *spec["color"]), {"lock": info}, smooth=0, uv=corner)
    print(f"HAIR {name}: {done} locks, {2 * len(faces)} triangles")
    return o
