"""Steel legs, trestles and crossheads under raised roads and homes, original parts 947-951."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_parts import Part, export  # noqa: E402

# Every part that can stand on another starts and ends with this section, so stacked
# shafts meet. Distances run outwards from the middle of the tile.
IN, OUT = 6, 10
RIB_IN, RIB_OUT, RIB = 7.3, 8.7, .9

# Ink on the bright sides (+y, -x) and on the dark sides (+x, -y). The dark ones are
# a shade lighter than the sprite, because the light of the face darkens them again.
STEEL, RIDGE, EDGE, RECESS = (80, 83), (78, 85), (80, 84), (82, 85)


class Steel(Part):
    def __init__(self, tile, turned=False):
        super().__init__(f"scenery-{tile}")
        self.turned = turned

    def face(self, points, out, paint=STEEL):
        """Add a face that looks towards out. A turned part swaps x and y."""
        if self.turned:
            points, out = [(y, x, z) for x, y, z in points], (out[1], out[0], out[2])
        a, b, c = points[:3]
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if sum(n * o for n, o in zip(normal, out)) < 0:
            points = points[::-1]
        if len(points) == 3:
            points = [*points, points[2]]
        x, y, z = out
        if z:
            ink, light = (77, 1) if z > 0 else (86, .87)
        else:
            ink = paint[0 if y > 0 or x < 0 else 1]
            light = .87 if x > 0 else .97 if x < 0 else 1 if y > 0 else .86
        self.quad(*points, ink, light)


def corners():
    return [(i, j) for i in (-1, 1) for j in (-1, 1)]


def outer(part, i, j, axis, low, high):
    """One outward side of a leg with its rib. An end is (z, wall, rib): how far out both are."""
    def at(end, across, far):
        z = end[0]
        return (i * far, j * across, z) if axis == 0 else (i * across, j * far, z)

    front = (i, 0, 0) if axis == 0 else (0, j, 0)
    a, b = low, high
    if a[1] == a[2] and b[1] == b[2]:
        part.face([at(a, IN, a[1]), at(a, OUT, a[1]), at(b, OUT, b[1]), at(b, IN, b[1])], front)
        return
    for s, t in ((IN, RIB_IN), (RIB_OUT, OUT)):
        part.face([at(a, s, a[1]), at(a, t, a[1]), at(b, t, b[1]), at(b, s, b[1])], front)
    part.face([at(a, RIB_IN, a[2]), at(a, RIB_OUT, a[2]), at(b, RIB_OUT, b[2]), at(b, RIB_IN, b[2])], front, RIDGE)
    for s, sign in ((RIB_IN, -1), (RIB_OUT, 1)):
        side = (0, j * sign, 0) if axis == 0 else (i * sign, 0, 0)
        points = [at(a, s, a[1]), at(a, s, a[2]), at(b, s, b[2]), at(b, s, b[1])]
        part.face(points[:3] if b[1] == b[2] else points, side, EDGE)


def cap(part, i, j):
    def flat(x, X, y, Y):
        part.face([(i * x, j * y, 16), (i * X, j * y, 16), (i * X, j * Y, 16), (i * x, j * Y, 16)], (0, 0, 1))
    flat(IN, OUT, IN, OUT)
    flat(OUT, OUT + RIB, RIB_IN, RIB_OUT)
    flat(RIB_IN, RIB_OUT, OUT, OUT + RIB)


def shaft():
    part = Steel(951)
    for i, j in corners():
        ends = [(z, OUT, OUT + RIB) for z in (0, 16)]
        for axis in (0, 1):
            outer(part, i, j, axis, *ends)
        part.face([(i * IN, j * IN, 0), (i * IN, j * OUT, 0), (i * IN, j * OUT, 16), (i * IN, j * IN, 16)], (-i, 0, 0))
        part.face([(i * IN, j * IN, 0), (i * OUT, j * IN, 0), (i * OUT, j * IN, 16), (i * IN, j * IN, 16)], (0, -j, 0))
        cap(part, i, j)
    return part


def trestle(tile, turned):
    """Four legs that lean out to the edge of the tile, as painted. Their feet leave the
    voxels, which stand upright and still decide what is hit in the game."""
    part = Steel(tile, turned)
    splay = 6

    def lean(x, z):
        return x + splay * (16 - z) / 16

    def meets(x):
        """Where the inner edge of the leg, on its way out, crosses x."""
        return 16 - 16 * (x - IN) / splay

    foot, toe, high, low = lean(IN, 0), lean(OUT, 0), meets(RIB_IN), meets(RIB_OUT)
    for i, j in corners():
        # The outward rib fades towards the foot, which ends at the edge of the tile.
        outer(part, i, j, 0, (16, OUT, OUT + RIB), (0, toe, toe))
        part.face([(i * foot, j * IN, 0), (i * foot, j * OUT, 0), (i * IN, j * OUT, 16), (i * IN, j * IN, 16)], (-i, 0, 0))
        part.face([(i * foot, j * IN, 0), (i * toe, j * IN, 0), (i * OUT, j * IN, 16), (i * IN, j * IN, 16)], (0, -j, 0))

        # The other rib stays upright, so the leg leans out from behind it.
        def side(y, *points):
            part.face([(i * x, j * y, z) for x, z in points], (0, j, 0), STEEL if y == OUT else RIDGE)
        side(OUT, (IN, 16), (RIB_IN, 16), (RIB_IN, high))
        side(OUT, (RIB_OUT, 16), (OUT, 16), (lean(OUT, low), low), (RIB_OUT, low))
        side(OUT, (RIB_OUT, low), (lean(OUT, low), low), (toe, 0), (foot, 0))
        side(OUT + RIB, (RIB_IN, 16), (RIB_OUT, 16), (RIB_OUT, low), (RIB_IN, high))
        for (x, z), (X, Z), sign in (((RIB_IN, 16), (RIB_IN, high), -1), ((RIB_IN, high), (RIB_OUT, low), -1),
                                     ((RIB_OUT, 16), (RIB_OUT, low), 1)):
            part.face([(i * x, j * OUT, z), (i * X, j * OUT, Z), (i * X, j * (OUT + RIB), Z), (i * x, j * (OUT + RIB), z)],
                      (i * sign, 0, 0), EDGE)
        cap(part, i, j)
    return part


def crosshead(tile, turned):
    """A beam along x on four legs: a low vault between them and a haunch at each end."""
    part = Steel(tile, turned)
    side, web, lip = 10, 9.5, 12        # Beam face, the panel set back below it, and where they meet
    spring = 6.6                        # Height at which the vault leaves the legs
    vault = [(-IN, spring), (-4.6, 8.6), (-2.2, 10), (2.2, 10), (4.6, 8.6), (IN, spring)]
    haunch = [(OUT, 7.3), (13.6, 9.7), (15.2, lip), (16, 13.2)]
    fade, knee = 4, haunch[0][1]        # Where the ribs run out, and where the leg is flush with the beam

    def reach(z):
        return OUT + (side - OUT) * z / knee

    part.face([(-16, -side, 16), (16, -side, 16), (16, side, 16), (-16, side, 16)], (0, 0, 1))
    for (x, z), (X, Z) in zip(vault, vault[1:]):
        part.face([(x, -web, z), (X, -web, Z), (X, web, Z), (x, web, z)], (0, 0, -1))
        for j in (-1, 1):
            part.face([(x, j * web, z), (X, j * web, Z), (X, j * web, lip), (x, j * web, lip)], (0, j, 0), RECESS)
    for i in (-1, 1):
        part.face([(i * IN, -IN, spring), (i * OUT, -IN, knee), (i * OUT, IN, knee), (i * IN, IN, spring)], (0, 0, -1))
        for k, ((x, z), (X, Z)) in enumerate(zip(haunch, haunch[1:])):
            y = side if k == 2 else web
            part.face([(i * x, -y, z), (i * X, -y, Z), (i * X, y, Z), (i * x, y, z)], (0, 0, -1))
        part.face([(i * 16, -side, 13.2), (i * 16, side, 13.2), (i * 16, side, 16), (i * 16, -side, 16)], (i, 0, 0))
    for j in (-1, 1):
        part.face([(-15.2, j * side, lip), (15.2, j * side, lip), (15.2, j * side, 16), (-15.2, j * side, 16)], (0, j, 0))
        for x, X in ((-15.2, -OUT), (-IN, IN), (OUT, 15.2)):
            part.face([(x, j * web, lip), (X, j * web, lip), (X, j * side, lip), (x, j * side, lip)], (0, 0, -1))
    for i, j in corners():
        part.face([(i * 15.2, j * side, lip), (i * 16, j * side, 13.2), (i * 16, j * side, 16), (i * 15.2, j * side, 16)], (0, j, 0))
        (x, z), (X, Z), (e, _), _ = haunch
        part.face([(i * x, j * web, z), (i * X, j * web, Z), (i * X, j * web, lip), (i * x, j * web, lip)], (0, j, 0), RECESS)
        part.face([(i * X, j * web, Z), (i * e, j * web, lip), (i * X, j * web, lip)], (0, j, 0), RECESS)
        # The leg narrows to the width of the beam and carries on as a flat strip up to its lip.
        outer(part, i, j, 1, (0, OUT, OUT + RIB), (fade, reach(fade), reach(fade)))
        outer(part, i, j, 1, (fade, reach(fade), reach(fade)), (knee, side, side))
        outer(part, i, j, 1, (knee, side, side), (lip, side, side))
        part.face([(i * IN, j * IN, 0), (i * OUT, j * IN, 0), (i * OUT, j * IN, knee), (i * IN, j * IN, spring)], (0, -j, 0))
        part.face([(i * IN, j * IN, 0), (i * IN, j * OUT, 0), (i * IN, j * reach(spring), spring), (i * IN, j * IN, spring)], (-i, 0, 0))
        part.face([(i * IN, j * web, spring), (i * IN, j * reach(spring), spring), (i * IN, j * side, knee), (i * IN, j * web, knee)], (-i, 0, 0))
        for x, sign in ((IN, -1), (OUT, 1)):
            part.face([(i * x, j * web, knee), (i * x, j * side, knee), (i * x, j * side, lip), (i * x, j * web, lip)], (i * sign, 0, 0))

        # The outward side narrows with the leg, so its last strip is not a rectangle.
        def wall(y, Y, z, w, W, Z):
            part.face([(i * OUT, j * y, z), (i * OUT, j * Y, z), (i * OUT, j * W, Z), (i * OUT, j * w, Z)], (i, 0, 0))
        wall(IN, RIB_IN, 0, IN, RIB_IN, fade)
        wall(RIB_OUT, OUT, 0, RIB_OUT, reach(fade), fade)
        wall(IN, reach(fade), fade, IN, side, knee)
        rib = OUT + RIB
        part.face([(i * rib, j * RIB_IN, 0), (i * rib, j * RIB_OUT, 0), (i * OUT, j * RIB_OUT, fade), (i * OUT, j * RIB_IN, fade)],
                  (i, 0, 0), RIDGE)
        for y, sign in ((RIB_IN, -1), (RIB_OUT, 1)):
            part.face([(i * OUT, j * y, 0), (i * rib, j * y, 0), (i * OUT, j * y, fade)], (0, j * sign, 0), EDGE)
    return part


export("city-supports.glb", [trestle(947, True), trestle(948, False), crosshead(949, True),
                             crosshead(950, False), shaft()])
