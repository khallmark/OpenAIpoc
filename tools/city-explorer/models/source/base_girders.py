"""The pierced girders under the ceilings of an X-COM base, and the haunched
brackets that end them against a wall. The maps lay them tile by tile, one
above the other too, so every piece ends flat at the edge of its tile and has
the same section there: a box web on a wider flange with a groove round it."""

from mathutils.geometry import tessellate_polygon

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

END = 11.999  # a hair short of the edge, so that no turn pushes an end out of its tile
WEB, FLANGE = 4, 6  # half widths
FOOT, SEAT, TOP = 12.2, 14.4, 19.96  # underside of the flange, its top, top of the web
# The flange in three layers: from and to, as shares of its depth, and its half width.
LAYERS = ((0, 0.36, FLANGE), (0.36, 0.6, FLANGE - 0.6), (0.6, 1, FLANGE))


def flange(k, path):
    """path holds the outer and the inner edge of the flange, as pairs of (x, z)."""
    for a, b, w in LAYERS:
        def ring(outer, inner):
            (x, z), (X, Z) = ((lerp(outer[0], inner[0], t), lerp(outer[1], inner[1], t)) for t in (a, b))
            return [(x, -w, z), (x, w, z), (X, w, Z), (X, -w, Z)]
        k.loft([ring(*edge) for edge in path], "groove" if w < FLANGE else "flange")


def web(k, outline, holes):
    """Both sides of a box web, with round pockets sunk into them. The outline is
    (x, z) round the side; its top and its two ends are drawn as well."""
    for s in (-1, 1):
        def ring(x, z, r, y, n):
            return [(x + r * cos(i * TAU / n), s * y, z + r * sin(i * TAU / n) / TALL) for i in range(n)]
        rims = [ring(x, z, r, WEB, n) for x, z, r, n in holes]
        loops = [[(x, s * WEB, z) for x, z in outline], *rims]
        points = [p for loop in loops for p in loop]
        with k.joined():
            for tri in tessellate_polygon([[Vector((x, z * TALL, 0)) for x, _, z in loop] for loop in loops]):
                corners = [points[i] for i in tri]
                k.face(corners, (corners[0][0], 0, corners[0][2]), "web")
        for (x, z, r, n), rim in zip(holes, rims):
            # A worn lip, the wall of the pocket and its floor.
            rows = [rim, ring(x, z, r - 0.45, WEB - 0.4, n), ring(x, z, r - 0.45, 0.6, n)]
            for ink, a, b in (("lip", *rows[:2]), ("pocket", *rows[1:])):
                with k.joined():
                    for i in range(n):
                        j = (i + 1) % n
                        mid = mean([a[i], a[j], b[i], b[j]])
                        out = (mid[0] * 2 - x, mid[1] - s, mid[2] * 2 - z)
                        k.face([a[i], a[j], b[j], b[i]], out, ink)
            k.face(rows[2], (x, 0, z), "deep")
    left, right = min(x for x, _ in outline), max(x for x, _ in outline)
    for x, inside in ((left, 0), (right, 0)):
        low, high = (f(z for X, z in outline if X == x) for f in (min, max))
        k.face([(x, -WEB, low), (x, WEB, low), (x, WEB, high), (x, -WEB, high)], (inside, 0, (low + high) / 2), "web")
    k.face([(left, -WEB, TOP), (right, -WEB, TOP), (right, WEB, TOP), (left, WEB, TOP)], (0, 0, 0), "lid")


def girder(k):
    with k.at(12, 12):
        flange(k, [((x, FOOT), (x, SEAT)) for x in (-END, END)])
        web(k, [(-END, SEAT), (END, SEAT), (END, TOP), (-END, TOP)], [(x, 17.15, 4.1, 14) for x in (-6, 6)])


def bracket(k):
    """The flange sweeps down in a quarter circle to a foot at the wall."""
    deep = (SEAT - FOOT) * TALL
    radius, x, z = 8, -10, FOOT - 8 / TALL
    at = lambda r, i: (x + r * sin(i * pi / 12), z + r * cos(i * pi / 12) / TALL)
    outer, inner = ([at(r, i) for i in range(7)] for r in (radius, radius + deep))
    low = 3.7
    path = [((-END, FOOT), (-END, SEAT)), *zip(outer, inner), ((x + radius, low), (x + radius + deep, low + SEAT - FOOT)), ((END, low), (END, low + SEAT - FOOT))]
    with k.at(12, 12):
        flange(k, path)
        web(k, [b for _, b in path] + [(END, TOP), (-END, TOP)], [(-6, 17.15, 4.1, 14), (5.4, 15.9, 5.7, 18), (6.9, 9.05, 4.1, 14)])


LOOK = {
    "web": ("plate", 0x363C3B, "paint"), "lid": ("dark", 0x161C1C, "rubber"), "flange": ("plate", 0x495050, "steel"), "groove": ("dark", 0x101415, "paint"),
    "lip": ("trim", 0x2A2826, "paint"), "pocket": ("dark", 0x1A1C1C, "paint"), "deep": ("dark", 0x080808, "rubber"),
}
MODELS = library(
    base_girder=prop((11, 12), girder, LOOK, size=256, guesses=["the floors of the round pockets"]),
    base_girder_bracket=prop((13, 14, 15, 16), bracket, LOOK, size=256, guesses=["the floors of the round pockets"]),
)
