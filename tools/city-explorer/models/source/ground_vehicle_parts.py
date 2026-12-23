"""Shapes shared by the vehicles that stand on the tactical maps.

Points are Blender's own: +X to the subject's left, -Y ahead, z up. One unit is
one ground voxel, 24 to a tile and 32.66 to a floor."""

from kit import *


def skin(m, rows, mat, wrap=False, smooth=True, inside=None):
    """An open surface through rows of points, turned away from inside, or from
    the middle of each row. mat is a name or f(row, column)."""
    pick = mat if callable(mat) else lambda i, j: mat
    rows = [[Vector(p) for p in r] for r in rows]
    n = len(rows[0])
    quads, facing = [], 0
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        middle = Vector(inside) if inside else sum(a + b, Vector()) / (2 * n)
        for j in range(n if wrap else n - 1):
            k = (j + 1) % n
            q = (a[j], a[k], b[k], b[j])
            facing += (q[2] - q[0]).cross(q[3] - q[1]).dot(sum(q, Vector()) / 4 - middle)
            quads.append((i, j, k))
    ids = {}

    def vertex(i, j, name):
        # Each finish has its own corners, so its border stays crisp.
        if (i, j, name) not in ids:
            ids[i, j, name] = m.v(rows[i][j])
        return ids[i, j, name]

    for i, j, k in quads:
        name = pick(i, j)
        q = (vertex(i, j, name), vertex(i, k, name), vertex(i + 1, k, name), vertex(i + 1, j, name))
        m.f(q if facing > 0 else q[::-1], name, smooth)


def face(m, points, mat, away):
    """One flat polygon that looks away from a point."""
    points = [Vector(p) for p in points]
    middle = sum(points, Vector()) / len(points)
    normal = sum((a.cross(b) for a, b in zip(points, points[1:] + points[:1])), Vector())
    ids = [m.v(p) for p in points]
    m.f(ids if normal.dot(middle - Vector(away)) > 0 else ids[::-1], mat, False)


def sheet(m, rows, thick, outer, inner, inside):
    """Sheet metal: a closed skin of even thickness. Its outer face looks away
    from inside. outer is a name or f(row, column)."""
    rows = [[Vector(p) for p in r] for r in rows]
    h, w = len(rows), len(rows[0])
    pick = outer if callable(outer) else lambda i, j: outer
    normals = []
    for i in range(h):
        for j in range(w):
            u = rows[min(h - 1, i + 1)][j] - rows[max(0, i - 1)][j]
            v = rows[i][min(w - 1, j + 1)] - rows[i][max(0, j - 1)]
            normals.append(u.cross(v).normalized())
    facing = sum(n.dot(rows[k // w][k % w] - Vector(inside)) for k, n in enumerate(normals))
    turn = 1 if facing > 0 else -1
    back = [[rows[i][j] - normals[i * w + j] * turn * thick for j in range(w)] for i in range(h)]
    ids = {}

    def vertex(side, i, j, name):
        if (side, i, j, name) not in ids:
            ids[side, i, j, name] = m.v((rows if side else back)[i][j])
        return ids[side, i, j, name]

    def quad(corners, name, flip, smooth=True):
        q = [vertex(*c, name) for c in corners]
        m.f(q[::-1] if flip else q, name, smooth)

    for i in range(h - 1):
        for j in range(w - 1):
            at = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            quad([(1, *p) for p in at], pick(i, j), turn < 0)
            quad([(0, *p) for p in at], inner, turn > 0)
    rim = [(i, 0) for i in range(h)] + [(h - 1, j) for j in range(1, w)] + [(i, w - 1) for i in range(h - 2, -1, -1)] + [(0, j) for j in range(w - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        q = [m.v((rows if s else back)[i][j]) for s, (i, j) in ((1, a), (0, a), (0, b), (1, b))]
        m.f(q[::-1] if turn < 0 else q, pick(min(a[0], b[0]), min(a[1], b[1])), False)
