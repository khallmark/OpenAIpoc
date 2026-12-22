"""Parts the alien ships share, generalised from the Alien Scout.

A hull is a function surface(degrees, v, out) that returns a point. Degrees run
round the ship: 0 is the face on the UFOpaedia plate, positive to the viewer's
right. On a limpet v runs from the summit (0) to the rim (1). Veins, eyes and
slits take any such function, so they fit every hull. Dimensions are city units.
"""

from kit import *


def limpet(rim, profile, mounds=(), ripple=0.12, sag=(0, 0, 0, 0)):
    """Surface of a disc ship.

    rim: radii at equal steps round the ship, starting at the front.
    profile: [(v, height), ...] from the summit to the rim.
    mounds: (degrees, v, radius, height); a negative height makes a crater.
    sag: how the rim leaves its plane, as cos, sin, cos 2 and sin 2 of the turn.
    """
    n = len(rim)

    def radius(a):
        x = (a / TAU * n) % n
        i, t = int(x), x % 1
        p, q, r, s = (rim[(i + k) % n] for k in (-1, 0, 1, 2))
        return q + 0.5 * t * (r - p + t * (2 * p - 5 * q + 4 * r - s + t * (3 * (q - r) + s - p)))

    def flat(a, v):
        return Vector((sin(a), -cos(a), 0)) * radius(a) * v

    raised = [(flat(math.radians(d), v), size, high) for d, v, size, high in mounds]

    def surface(degrees, v, out=0.0):
        a = math.radians(degrees)
        p = flat(a, v)
        z = curve(profile, v)[0] + v * v * (sag[0] * cos(a) + sag[1] * sin(a) + sag[2] * cos(2 * a) + sag[3] * sin(2 * a))
        for at, size, high in raised:
            z += high * (1 - smoothstep(0, 1, (p - at).length / size))
        p.z = z + ripple * noise.noise(p * 0.45) * smoothstep(1, 0.9, v)
        if out:
            p += normal(degrees, v) * out
        return p

    def normal(degrees, v):
        """Upward normal by differences along two fixed horizontal steps."""
        v = max(0.02, min(0.98, v))
        e = 0.02
        side = surface(degrees + math.degrees(e / v), v) - surface(degrees - math.degrees(e / v), v)
        down = surface(degrees, v + e) - surface(degrees, v - e)
        return down.cross(side).normalized()

    return surface


def shell(m, surface, mat, band, belly, edge=None, sides=112, rings=26):
    """Closed hull: dome, rounded rim and shallow belly.

    edge is the material of the rim, when it differs. band is the thickness of the rim, belly [(v, height), ...] towards the axis."""
    turns = [360 * i / sides for i in range(sides)]
    rows = [[m.v(surface(0, 0))] * sides]
    for k in range(1, rings + 1):
        rows.append([m.v(surface(d, (k / rings) ** 0.85)) for d in turns])
    rim = [surface(d, 1) for d in turns]
    top = len(rows) - 1
    for v, z in [(1.008, -0.3 * band), (1.008, -0.7 * band), (0.985, -band), *belly]:
        rows.append([m.v((p.x * v, p.y * v, p.z * v * v + z)) for p in rim] if v else [m.v((0, 0, z))] * sides)
    for part, slot in ((rows[: top + 1], mat), (rows[top : top + 4], edge or mat), (rows[top + 3 :], mat)):
        m.grid(part, slot, wrap=True, flip=True)


def frame(surface, degrees, v, turn=0.0):
    """Matrix at a point of the hull: Z is outwards, X runs round the ship."""
    p = surface(degrees, v)
    z = (surface(degrees, v, 1.0) - p).normalized()
    x = surface(degrees + 0.5, v) - surface(degrees - 0.5, v)
    x = (x - z * x.dot(z)).normalized()
    return Matrix.Translation(p) @ Matrix((x, z.cross(x), z)).transposed().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, "Z")


def vein(m, surface, path, size, mat, tip=0.35, sides=6):
    """Raised vein along [(degrees, v), ...]; it thins from size to size * tip."""
    pts = [tuple(lerp(p[c], q[c], k / 5) for c in (0, 1)) for p, q in zip(path, path[1:]) for k in range(5)] + [path[-1]]
    for _ in range(2):
        pts = [pts[0]] + [tuple((a[c] + 2 * b[c] + d[c]) / 4 for c in (0, 1)) for a, b, d in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
    last = len(pts) - 1
    line = [surface(d, v, size * 0.25) for d, v in pts]
    m.tube(line, lambda t: size * lerp(1, tip, t) * (1 + 0.14 * sin(t * last * 1.7)), mat, sides=sides)


def eye(m, surface, degrees, v, size, mat, turn=0.0):
    """Pale oval nodule."""
    m.xf = frame(surface, degrees, v, turn)
    m.ball((0, 0, 0), (size, size * 0.62, size * 0.4), mat, sides=10, rings=6)
    m.xf = Matrix()


def slits(m, surface, degrees, v, size, mat, count=3, turn=0.0):
    """Row of narrow parallel openings."""
    m.xf = frame(surface, degrees, v, turn)
    for k in range(count):
        x = (k - (count - 1) / 2) * size * 0.62
        m.box((x - size * 0.17, -size * 0.6, -0.4), (x + size * 0.17, size * 0.6, 0.12), mat, bevel=0.05)
    m.xf = Matrix()


def finish(m):
    """Put the origin at mid height, then bake."""
    z = [p.z for p in m.verts]
    mid = Vector((0, 0, (min(z) + max(z)) / 2))
    m.verts = [p - mid for p in m.verts]
    bake([m.object()], 1024, occlusion=4)
