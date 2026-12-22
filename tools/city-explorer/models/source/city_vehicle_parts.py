"""Shapes shared by the civil city vehicles: lofted bodies, chrome, lamps.

Points are (x, f, z): x to the subject's left, f forward, z up. One unit is
one city map unit. Blockouts use one clay per future slot, so the paint split
can already be judged."""

from kit import *

CLAY = {"paint": 0x8E9C8E, "plate": 0xA9A9A4, "trim": 0xC9CACB, "dark": 0x4A4B4E, "visor": 0x33363B}


def clays(p, *names):
    for n in names:
        material(f"{p}.{n}.clay", CLAY[n], 0.55, 0.1, bevel=0.03)


def spline(points, steps):
    """Catmull-Rom through points, with steps segments between neighbours."""
    n, out = len(points), []
    for i in range(n - 1):
        a, b, c, d = (Vector(points[min(n - 1, max(0, k))]) for k in (i - 1, i, i + 1, i + 2))
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)))
    return out + [tuple(points[-1])]


def ring(half):
    """Mirror a half section that runs from the bottom centre to the top centre."""
    return half + [(-x, *rest) for x, *rest in reversed(half[1:-1])]


def solid(m, rows, mat, smooth=True, crisp=True):
    """Closed loft through rings of (x, f, z). mat is a name or f(row, column).

    Faces are turned outwards whatever the direction of the rings. Material
    borders get their own vertices, so they stay crisp."""
    pick = mat if callable(mat) else lambda i, j: mat
    pts = [[Vector((x, -f, z)) for x, f, z in r] for r in rows]
    n = len(pts[0])
    quads = [(i, j, (pts[i][j], pts[i][(j + 1) % n], pts[i + 1][(j + 1) % n], pts[i + 1][j])) for i in range(len(pts) - 1) for j in range(n)]
    c0, c1 = (sum(r, Vector()) / n for r in (pts[0], pts[-1]))
    volume = sum(a.dot(b.cross(c)) + a.dot(c.cross(d)) for _, _, (a, b, c, d) in quads)
    volume += sum(c0.dot(pts[0][(j + 1) % n].cross(pts[0][j])) + c1.dot(pts[-1][j].cross(pts[-1][(j + 1) % n])) for j in range(n))
    flip, ids = volume < 0, {}

    def vertex(i, j, name):
        key = (i, j % n, name if crisp else "")
        if key not in ids:
            ids[key] = m.v(pts[i][j % n])
        return ids[key]

    for i, j, _ in quads:
        name = pick(i, j)
        q = [vertex(i, j, name), vertex(i, j + 1, name), vertex(i + 1, j + 1, name), vertex(i + 1, j, name)]
        m.f(q[::-1] if flip else q, name, smooth)
    for i, turned, name in ((0, not flip, pick(0, 0)), (len(pts) - 1, flip, pick(len(pts) - 2, 0))):
        if max((p - pts[i][0]).length for p in pts[i]) > 1e-4:
            row = [m.v(p) for p in pts[i]]
            m.f(row[::-1] if turned else row, name, False)


def oval(x, f, z, a, b, sides=20, tilt=0.0, power=1.0):
    """Upright ellipse ring; tilt turns it about the forward axis."""
    out = []
    for i in range(sides):
        t = i * TAU / sides
        u, w = cos(t), sin(t)
        u, w = a * math.copysign(abs(u) ** power, u), b * math.copysign(abs(w) ** power, w)
        out.append((x + u * cos(tilt) - w * sin(tilt), f, z + u * sin(tilt) + w * cos(tilt)))
    return out


def egg(m, at, r, mat, sides=16, rings=10, yaw=0.0):
    """Ellipsoid with radii (across, along, up), turned by yaw degrees."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    m.ball((0, 0, 0), r, mat, sides, rings)
    m.xf = keep


def hard(profile):
    """Lathe profile with a crisp edge at every station."""
    return [p for q in profile for p in (q, q)]


def rail(m, path, a, b, mat, sides=10):
    """Bumper or moulding: an ellipse, a across and b up, swept along path."""
    pts = [Vector((x, -f, z)) for x, f, z in path]
    rows = []
    for k, p in enumerate(pts):
        d = pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]
        side = Vector((d.y, -d.x, 0)).normalized()
        e = 0.35 if k in (0, len(pts) - 1) else 1
        rows.append([tuple(p + side * a * e * cos(i * TAU / sides) + Vector((0, 0, b * e * sin(i * TAU / sides)))) for i in range(sides)])
    solid(m, [[(x, -y, z) for x, y, z in r] for r in rows], mat)


def lamp(m, at, r, rim, lens, back=0.3, yaw=0.0):
    """Round headlamp: a rim with a domed lens, facing forward."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    m.lathe([(back, r), (-0.02, r), (-0.05, r * 0.94), (-0.02, r * 0.84), (0.02, r * 0.82)], rim, sides=16)
    m.lathe([(0.03, r * 0.82), (-0.03, r * 0.6), (-0.06, 0.0)], lens, sides=16, flow=-1)
    m.xf = keep


def plate(m, outline, thick, mat, at=(0, 0, 0), lean=0.0, bevel=0.04):
    """Fin or wing from an outline of (f, h), standing on at. lean tips the top
    towards +X: 0 is upright and 90 lies flat."""
    keep = m.xf
    m.xf = keep @ Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(lean), 4, "Y")
    m.prism([(-f, h) for f, h in outline], -thick / 2, thick / 2, mat, bevel=bevel)
    m.xf = keep
