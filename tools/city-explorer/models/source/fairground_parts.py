"""Shared by the Port, Astrodrome and Park props.

Shapes are written in map directions: x and y along the tile's sides and
heights in map units of 20 to a floor. `at` turns that into the library's
axes, where the map's +y is -Y and a floor is 32.66 units high."""

from kit import *

TALL = 1.633
# Pieces that go on through a floor stop a hair short, so they stay in it.
TOP = 19.99


def at(x, y, h):
    """Rounded, so a corner on a tile edge lies exactly there. The map viewer cuts
    objects at those edges, and a hair's width over would leave a sliver."""
    return (round(x, 6), -round(y, 6), h * TALL)


def skin(m, rows, mat, inside, wrap=False, smooth=True, close=False):
    """A surface through rows of points. It faces away from `inside`, one point
    for each row, judged on the first band that has any area."""
    ids = [[m.v(p) for p in row] for row in rows]
    score = 0
    for a, b, c in zip(rows, rows[1:], inside):
        for i in range(len(a) if wrap else len(a) - 1):
            j = (i + 1) % len(a)
            p, q, r, s = (Vector(v) for v in (a[i], a[j], b[j], b[i]))
            score += (r - p).cross(s - q).dot((p + q + r + s) / 4 - Vector(c))
        if abs(score) > 1e-4:
            break
    if close:
        ids.append(ids[0])
    m.grid(ids, mat, wrap=wrap, smooth=smooth, flip=score < 0)
    return ids


def plate(m, points, mat, toward):
    """One flat face that looks along `toward`."""
    p = [Vector(v) for v in points]
    normal = sum(((p[i] - p[0]).cross(p[i + 1] - p[0]) for i in range(1, len(p) - 1)), Vector())
    ids = [m.v(v) for v in p]
    m.f(ids if normal.dot(Vector(toward)) > 0 else ids[::-1], mat, False)


def turned(m, profile, mats, sides, start=0.0, sweep=TAU, centre=(0, 0)):
    """Turn [(height, radius), ...] about an upright axis, or through a part of
    a circle. Trace the outline up the outside and in over the top. Each band
    has its own material and hard edges."""
    whole = abs(sweep - TAU) < 1e-6
    turns = [start + sweep * i / sides for i in range(sides if whole else sides + 1)]
    for k, band in enumerate(zip(profile, profile[1:])):
        rows = [[m.v(at(centre[0] + r * cos(a), centre[1] + r * sin(a), h)) for a in turns] for h, r in band]
        m.grid(rows, mats[k], wrap=whole, flip=True)


def leaning(centre, degrees):
    """The frame of a box that leans about its width: x across, y up its front
    and z out of it, which is the map's +y."""
    return Matrix.Translation(at(*centre)) @ Matrix.Rotation(math.radians(degrees), 4, "X") @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def rod(m, p, q, r, mat, sides=8, caps=False):
    m.tube([at(*p), at(*q)], r, mat, sides=sides, caps=caps)


def bare(m, lo, hi, mat):
    """A small box with sharp edges, in plain coordinates."""
    (x, y, z), (X, Y, Z) = lo, hi
    m.prism([(x, y), (X, y), (X, Y), (x, Y)], z, Z, mat, axis="z", bevel=0)


def paint(name, *args, **settings):
    """A material, by the name a Mesh wants."""
    return material(name, *args, **settings).name
