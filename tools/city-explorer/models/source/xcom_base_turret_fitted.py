"""X-COM's base turret as the maps show it on its stand (37F232, 37F234).

A light version of xcom-base-turret for a map that holds several. Its layout
and materials come from the library model's own script. The head follows the map
sprites, which show four separate round barrels: long and gray, with red lugs
only at the muzzle, a yellow clamp towards the back and a pale ring behind."""

from importlib.util import module_from_spec, spec_from_file_location

from kit import *

R = "xcom-base-turret-fitted"


def library_turret():
    """A private copy, so that the turret itself stays as it is."""
    spec = spec_from_file_location("fitted_turret", Path(__file__).with_name("base_turret.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def turned(m, bands, at, sides=10):
    """Bands of (material, from, to) from back to front, each (forward, radius).
    Every band has its own corners, so the edges between them stay sharp. Two
    materials take turns round the band."""
    x, _, z = at
    for mat, *ends in bands:
        rows = [[m.v((x + r * cos((i + 0.5) * TAU / sides), -f, z + r * sin((i + 0.5) * TAU / sides))) for i in range(sides)] for f, r in ends]
        for i in range(sides):
            j = (i + 1) % sides
            m.f((rows[0][i], rows[0][j], rows[1][j], rows[1][i]), mat if isinstance(mat, str) else mat[i % 2], True)


def quad(m, points, mat):
    """A flat face, seen from the side where its corners run counterclockwise."""
    m.f([m.v(p) for p in points], mat, False)


def strap(m, a, b, wide, thick, mat, out):
    """The three sides of a flat strap from a to b that show from `out`."""
    a, b, out = Vector(a), Vector(b), Vector(out)
    side = (b - a).normalized().cross(out) * wide / 2
    m.grid([[m.v(p + side * q + out * h) for q, h in ((-1, 0), (-0.9, thick), (0.9, thick), (1, 0))] for p in (a, b)], mat, smooth=False)


def barrel(m, M, x, z, nose, tail):
    lugs = M["red"], M["steel"]
    turned(m, [
        # The pale ring at the back stands round a dark plate.
        (M["body"], (0.6 - tail, 0.0), (0.4 - tail, 1.3)), (M["black"], (0.4 - tail, 1.3), (-tail, 1.4)),
        (M["frame"], (-tail, 1.4), (-tail, 2.0)), (M["frame"], (-tail, 2.0), (0.9 - tail, 2.0)),
        (M["strap"], (0.9 - tail, 1.85), (-1.5, 1.85)),
        (M["yellow"], (-1.5, 1.85), (-1.5, 2.2)), (M["yellow"], (-1.5, 2.2), (-0.2, 2.2)), (M["yellow"], (-0.2, 2.2), (-0.2, 1.7)),
        (M["body"], (-0.2, 1.7), (nose - 1.5, 1.3)),
        # The muzzle flares, and every other side of it is a red lug.
        (lugs, (nose - 1.5, 1.3), (nose - 0.7, 2.0)), (lugs, (nose - 0.7, 2.0), (nose, 2.0)), (lugs, (nose, 2.0), (nose, 1.3)),
        (M["black"], (nose, 1.3), (nose - 0.9, 0.0))], (x, 0, z))


def pair(m, M, s, t):
    """Two barrels, one above the other, on the web that joins them."""
    x, (low, high) = t.SIDE * s, t.LEVELS
    for z in t.LEVELS:
        barrel(m, M, x, z, t.NOSE, -t.TAIL)
    m.prism([(-0.6, low), (-2.4, high), (3.2, high), (3.2, low)], x - 0.7, x + 0.7, M["body"], bevel=0)
    a, b = sorted((s * 1.7, s * 3.3))
    m.prism([(-1.0, 10.6), (-1.0, 12.8), (2.0, 12.8), (2.0, 10.6)], a, b, M["black"], bevel=0)


def build():
    t = library_turret()
    M = t.surfaces(R)
    m = Mesh(R)
    # The column: two rings of armour plate with the brown core between them. It
    # is wider than the library's, to go on from the post of its stand.
    m.lathe([(0.0, 2.95, M["steel"]), (3.72, 2.95), (3.72, 2.95, M["rust"]), (3.95, 3.2), (3.95, 3.2, M["body"]), (6.30, 3.2),
             (6.30, 3.2, M["steel"]), (7.40, 3.0), (7.40, 3.0, M["steel"]), (7.40, 0.0)], M["steel"], axis="z", sides=12, caps=False)
    for i in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        for r, lo, hi in ((2.95, 0, 3.72), (3.2, 3.95, 6.3)):
            r = r * cos(pi / 12) + 0.03
            quad(m, [(r * c - w * s, r * s + w * c, z) for w, z in ((-0.36, lo), (0.36, lo), (0.36, hi), (-0.36, hi))], M["stripe"])
    # A slim neck between the pairs, lower than the upper barrels.
    m.prism([(-2.1, 7.35), (-2.1, 11.8), (-1.2, 13.8), (1.5, 13.8), (2.3, 12.8), (2.3, 7.35)], -1.8, 1.8, M["body"], bevel=0)
    for y, out in ((-2.08, -1), (2.28, 1)):
        strap(m, (0, y, 7.8), (0, y, 11.8), 1.5, 0.34, M["steel"], (0, out, 0))
    for s in (-1, 1):
        pair(m, M, s, t)
    bake([m.object()], 512, occlusion=2.0)


MODELS = {R: (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": ["37F232", "37F234"],
                      "inferred": ["everything that xcom-base-turret infers"]})}
USES = ["base_turret.py"]
