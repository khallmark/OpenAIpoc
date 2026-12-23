"""Shared by the props that stand on map tiles: a mesh authored in map
coordinates. x and y run over the footprint in map units, 24 to a tile, and
z() turns the map's 20 steps a floor into real height."""

from kit import *

RISE = 32.66 / 20


def z(steps):
    return steps * RISE


def tiled(name, width=24, depth=24):
    """The map's +y is Blender's -Y, so positions and winding are mirrored."""
    m = Mesh(name)
    m.xf = Matrix.Diagonal((1, -1, 1, 1)) @ Matrix.Translation((-width / 2, -depth / 2, 0))
    m.mirror = True
    return m


def skin(m, rows, mats, smooth=False, back=False):
    """Join rows of points. Outward is step x along: down the rows, then on
    through each row; back turns it round. mats has one entry per gap."""
    points = [[m.v(p) for p in row] for row in rows] if smooth else None
    for k, mat in enumerate(mats):
        a, b = points[k:k + 2] if smooth else ([m.v(p) for p in row] for row in rows[k:k + 2])
        m.grid([a, b], mat, smooth=smooth, flip=not back)


def face(m, points, mat):
    m.f([m.v(p) for p in points], mat, False)


def prop(build, covers, inferred, **extra):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": inferred, **extra}
