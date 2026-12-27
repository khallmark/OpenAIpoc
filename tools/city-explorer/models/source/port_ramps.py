"""The pedestrian ramp of the Port, sector 03: two tiles wide and two long, up one storey.

Sprites 08F74, 08F76, 08F84 and 08F86 climb toward -y. 08F78, 08F77, 08F88 and 08F87 are
the same ramp a quarter turn on, climbing toward +x. The deck rises from the floor at
the foot to the top of its storey, ten steps over the lower tile and eight over the
upper one, as the ground viewer's slopes do, so units stand where they did.

A golden runner comes up the middle and parts into two arms, one to the panel, one over
the open side and down to the floor. Against the wall stands a panel, up to the top of
the storey, with a brass handrail along it. The handrail stops at the top of the storey,
as in the sprites; the one on the open side is a wall of the maps (ramp-rail).

The two ramps differ in the nose of the panel: the turned one starts it further up.
The dark streaks in the sprites are the shadows of the rails and are not painted. But
every wall that looks along x is dark brown in this sector, and so is that side of a ramp:
the open side of the first one and the head of the turned one.

A ramp is built about the middle of its four tiles: `a` runs across from the wall
(0) to the open side (48), `r` up the ramp from the foot (0) to the head (48), and z
from the top of the floor in steps."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

PANEL = 3.3     # Depth of the panel from the wall
TOP = 17.99     # A prop ends below the next storey, which starts 18 steps above the floor
GRIP = 1.1      # Radius of the handrail


def deck(r):
    """Height of the deck: ten steps over the lower tile, eight over the upper."""
    return 10 * r / 24 if r <= 24 else 10 + (TOP - 10) * (r - 24) / 24


def plan(p):
    a, r, z = p
    return (a - 24, 24 - r, z)


def _sub(p, q):
    return [x - y for x, y in zip(p, q)]


def _cross(u, v):
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


def _dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def split(poly, axis, at):
    """Cut a convex polygon at a plane across one axis, into the parts on either side."""
    parts = []
    for keep in (1, -1):
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            u, v = (p[axis] - at) * keep, (q[axis] - at) * keep
            if u >= 0:
                out.append(p)
            if u * v < 0:
                out.append(tuple(x + (y - x) * u / (u - v) for x, y in zip(p, q)))
        if len(out) > 2:
            parts.append(out)
    return parts


def clean(points):
    """Drop a corner that repeats the one before it."""
    out = [p for i, p in enumerate(points) if max(abs(a - b) for a, b in zip(p, points[i - 1])) > 1e-9]
    return out if len(out) > 2 else []


def join(faces):
    """Put every corner that lies on another face's edge into that edge, so that no
    corner of one face sits in the middle of another's edge and leaves a crack."""
    faces = [(clean(points), outward, ink) for points, outward, ink in faces if clean(points)]
    corners = {tuple(round(c, 6) for c in p) for points, _, _ in faces for p in points}
    out = []
    for points, outward, ink in faces:
        full = []
        for p, q in zip(points, points[1:] + points[:1]):
            full.append(p)
            d = _sub(q, p)
            length = _dot(d, d)
            between = []
            for c in corners:
                w = _sub(c, p)
                t = _dot(w, d) / length
                if 1e-6 < t < 1 - 1e-6 and _dot(_cross(w, d), _cross(w, d)) < 1e-9 * length:
                    between.append((t, c))
            full += [c for _, c in sorted(between)]
        out.append((clean(full), outward, ink))
    return out


def triangles(points, outward):
    """Ear clipping. Corners in a straight line are kept but never made an ear."""
    keep = max(range(3), key=lambda i: abs(outward[i]))
    flat = [tuple(p[i] for i in range(3) if i != keep) for p in points]
    turn = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    area = sum(turn(flat[0], a, b) for a, b in zip(flat[1:], flat[2:]))
    order = list(range(len(points)))
    if area < 0:
        order.reverse()
    out = []
    while len(order) > 3:
        for n in range(len(order)):
            i, j, k = order[n - 1], order[n], order[(n + 1) % len(order)]
            if turn(flat[i], flat[j], flat[k]) <= 1e-7:
                continue
            others = [flat[m] for m in order if m not in (i, j, k)]
            if any(turn(flat[i], flat[j], o) >= -1e-9 and turn(flat[j], flat[k], o) >= -1e-9
                   and turn(flat[k], flat[i], o) >= -1e-9 for o in others):
                continue
            out.append([points[i], points[j], points[k]])
            order.pop(n)
            break
        else:
            raise ValueError("no ear in a face of the ramp")
    out.append([points[m] for m in order])
    return out


def side(a, r0, r1, ink):
    """The open side of the deck, from the floor up, between two places up the ramp."""
    return ([(a, r0, 0), (a, r1, 0), (a, r1, deck(r1)), (a, r0, deck(r0))], (1, 0, 0), ink)


def ramp(name, nose, rail, turned=False):
    """nose: the front edge of the panel, from the foot to the top, as (r, z).
    rail: where the handrail starts up the ramp, and its height there."""

    def build():
        k, f = Plan("ramp"), Finish(name, bevel=0.1)
        floor = f.paint("deck", 0x9E9D99, 0.55, vary=(0x8B8A86, 0.7, 0.3), grime=(0x625F5A, 0.3))
        seam = f.paint("seam", 0x75746F, 0.6)
        carpet = f.felt("carpet", 0xC8962A, vary=(0xB07E1E, 1.6, 0.35))
        dim = f.paint("flank", 0x494141, 0.6, vary=(0x3C3535, 0.7, 0.4))
        flank, stripe = (floor, carpet) if turned else (dim, f.felt("carpet-dim", 0x7D4419))
        nosing = f.steel("nosing", 0x9A6F78, rough=0.38, metal=0.55)
        panel = f.steel("panel", 0xA0A09D, rough=0.45, metal=0.3, vary=(0x87877F, 0.9, 0.35), grime=(0x55554F, 0.35))
        brass = f.steel("rail", 0x7C6E34, 0.4, 0.3, vary=(0x4E4724, 0.3, 0.7))

        # The deck, on the plan, as (a, r) outlines and their finish. The runner is
        # wide up to the fork, and its arms part around a notch that opens uphill.
        fork, end = 14.25, 21.25
        top = [
            ([(PANEL, 0), (48, 0), (48, 2.25), (PANEL, 2.25)], floor),
            ([(PANEL, 2.25), (12.5, 2.25), (12.5, fork), (PANEL, fork)], floor),
            ([(12.5, 2.25), (34, 2.25), (34, fork), (12.5, fork)], carpet),
            ([(34, 2.25), (48, 2.25), (48, fork), (34, fork)], floor),
            ([(PANEL, fork), (20.5, fork), (16.75, end), (PANEL, end)], carpet),
            ([(20.5, fork), (26, fork), (29.75, end), (16.75, end)], floor),
            ([(26, fork), (48, fork), (48, end), (29.75, end)], carpet),
            ([(PANEL, end), (48, end), (48, 24), (PANEL, 24)], floor),
        ]
        # The upper tile is plain, with two joints across and a bronze nosing at the head.
        bands = [(24, 25.75, floor), (25.75, 26.25, seam), (26.25, 38.25, floor), (38.25, 38.75, seam),
                 (38.75, 45.6, floor), (45.6, 48, nosing)]
        top += [([(PANEL, lo), (48, lo), (48, hi), (PANEL, hi)], ink) for lo, hi, ink in bands]

        faces = []
        for outline, ink in top:
            points = [(a, r, deck(r)) for a, r in outline]
            normal = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
            faces.append((points, normal if normal[2] > 0 else [-c for c in normal], ink))
        # The open side, where the far arm of the runner comes down to the floor.
        faces += [side(48, *span) for span in ((0, fork, flank), (fork, end, stripe), (end, 24, flank), (24, 48, flank))]
        faces.append(([(0, 48, 0), (48, 48, 0), (48, 48, TOP), (0, 48, TOP)], (0, 1, 0), dim if turned else floor))
        faces.append(([(0, 0, 0), (48, 0, 0), (48, 48, 0), (0, 48, 0)], (0, 0, -1), floor))

        # The panel: its outline up the ramp, pushed from the wall to its face.
        reach = nose[-1][0]
        outline = [(0, 0), (24, 0), (24, TOP), (reach, TOP), *reversed(nose[:-1])]
        faces.append(([(0, r, z) for r, z in outline], (-1, 0, 0), panel))
        faces.append(([(0, r, z) for r, z in ((24, 0), (48, 0), (48, TOP), (24, TOP))], (-1, 0, 0), panel))
        # Its face above the deck, then its top and the edges of its nose.
        faces.append(([(PANEL, r, z) for r, z in ((0, 0), (24, deck(24)), (24, TOP), (reach, TOP), *reversed(nose[1:-1]))],
                      (1, 0, 0), panel))
        faces.append(([(PANEL, 24, deck(24)), (PANEL, 48, TOP), (PANEL, 24, TOP)], (1, 0, 0), panel))
        faces.append(([(0, reach, TOP), (0, 48, TOP), (PANEL, 48, TOP), (PANEL, reach, TOP)], (0, 0, 1), panel))
        for (r0, z0), (r1, z1) in zip(nose, nose[1:]):
            faces.append(([(0, r0, z0), (PANEL, r0, z0), (PANEL, r1, z1), (0, r1, z1)], (0, z0 - z1, r1 - r0), panel))

        # Cut everything at the edges of the tiles, so each tile's part is whole.
        cut = []
        for points, outward, ink in faces:
            parts = [points]
            for axis in (0, 1):
                parts = [p for part in parts for p in split(part, axis, 24)]
            cut += [(p, outward, ink) for p in parts]
        # Faces share corners only within a plane, or the bend of the deck would look round.
        planes = {}
        for points, outward, ink in join(cut):
            length = math.sqrt(_dot(outward, outward))
            planes.setdefault(tuple(round(c / length, 3) for c in outward), []).append((points, outward, ink))
        for flat in planes.values():
            with k.part():
                for points, outward, ink in flat:
                    for tri in triangles(points, outward):
                        mid = [sum(p[i] for p in tri) / 3 for i in range(3)]
                        k.face([plan(p) for p in tri], plan([m - o * 0.01 for m, o in zip(mid, outward)]), ink)

        # The handrail, round in true lengths, with a smaller ring at each end. It climbs
        # as steeply as the deck and stops below the next storey.
        start, height = rail
        run = Vector((0, 24, 10 * TALL)).normalized()
        across, up = Vector((1, 0, 0)), Vector((0, -run.z, run.y))
        line = lambda r: Vector((PANEL + GRIP, r, (height + 10 * (r - start) / 24) * TALL))
        ring = lambda r, past, size: [line(r) + run * past + (across * cos(t) + up * sin(t)) * size
                                      for t in ((j + 0.5) * TAU / 10 for j in range(10))]
        cap = lambda r, way: [ring(r, 0.4 * way, 0.65 * GRIP), ring(r, 0, GRIP)][::-way]
        # No ring may reach back past the foot of the ramp, or up into the next storey.
        foot = start + max(GRIP * run.z, 0.4 * run.y + 0.65 * GRIP * run.z) + 0.01
        head = 24.0
        while max(p.z for ring_ in cap(head, 1) for p in ring_) >= (TOP - 0.01) * TALL:
            head -= 0.05
        rings = cap(foot, -1) + cap(head, 1)
        k.loft([[plan((p.x, p.y, p.z / TALL)) for p in ring_] for ring_ in rings], brass)
        k.done(512, occlusion=2.0, margin=4)
    return build


MODELS = {
    # The panel's nose rises steeply over the first ten units, the handrail starts at the foot.
    "port-ramp": entry(ramp("port-ramp", [(0, 0), (3.1, 10.3), (9.2, TOP)], (0, 7)),
                       "08F74 08F76 08F84 08F86", "underside", "far side against the wall", "head against the landing"),
    # Turned toward +x: the nose starts further up and the handrail two units up the ramp.
    "port-ramp-short-panel": entry(ramp("port-ramp-short-panel", [(0, 0), (2, 1), (12.2, 11.3), (14, TOP)], (2, 6.83), turned=True),
                                   "08F77 08F78 08F87 08F88", "underside", "far side against the wall", "head against the landing"),
}
