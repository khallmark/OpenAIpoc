"""X-COM's base turret as the maps show it on its stand (37F232, 37F234).

A light version of xcom-base-turret for a map that holds several. Sizes and
materials come from the library model's own script. Its barrels are turned in
one piece, and rivets, straps, rails and faces that nothing shows are left out."""

from importlib.util import module_from_spec, spec_from_file_location

from kit import *

R = "xcom-base-turret-fitted"


def library_turret():
    """A private copy, so that the turret itself stays as it is."""
    spec = spec_from_file_location("fitted_turret", Path(__file__).with_name("base_turret.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def turned(m, bands, at, sides, smooth):
    """Bands of (material, from, to) from back to front, each (forward, radius).
    Every band has its own corners, so the edges between them stay sharp."""
    x, _, z = at
    for mat, *ends in bands:
        rows = [[m.v((x + r * cos((i + 0.5) * TAU / sides), -f, z + r * sin((i + 0.5) * TAU / sides))) for i in range(sides)] for f, r in ends]
        m.grid(rows, mat, wrap=True, smooth=smooth)


def quad(m, points, mat):
    """A flat face, seen from the side where its corners run counterclockwise."""
    m.f([m.v(p) for p in points], mat, False)


def crate(m, lo, hi, mat, ends=True):
    """A box without its front, which always stands against something."""
    (x, y, z), (X, Y, Z) = lo, hi
    front, rear = ([m.v(p) for p in ((x, h, z), (X, h, z), (X, h, Z), (x, h, Z))] for h in (y, Y))
    m.f(rear[::-1], mat, False)
    for i in range(4):
        if ends or i in (0, 2):
            j = (i + 1) % 4
            m.f((front[i], rear[i], rear[j], front[j]), mat, False)


def strap(m, a, b, wide, thick, mat, out):
    """The three sides of a flat strap from a to b that show from `out`."""
    a, b, out = Vector(a), Vector(b), Vector(out)
    side = (b - a).normalized().cross(out) * wide / 2
    m.grid([[m.v(p + side * q + out * h) for q, h in ((-1, 0), (-0.9, thick), (0.9, thick), (1, 0))] for p in (a, b)], mat, smooth=False)


def barrel(m, M, x, z, nose):
    at = (x, 0, z)
    # The faceted housing and its clamp, then the insulator between red hoops.
    turned(m, [(M["steel"], (-4.6, 1.94), (1.5, 1.94)),
               (M["yellow"], (1.5, 2.12), (2.72, 2.12)), (M["yellow"], (2.72, 2.12), (2.72, 1.2))], at, 8, False)
    bands = []
    for f in (2.72, 3.74, 4.72):
        if f > 2.72:
            bands.append((M["red"], (f, 1.2), (f, 1.56)))
        bands += [(M["red"], (f, 1.56), (f + 0.3, 1.56)), (M["coil"], (f + 0.3, 1.56), (f + 0.98, 1.2))]
    bands += [(M["red"], (5.72, 1.2), (5.72, 1.66)), (M["red"], (5.72, 1.66), (nose, 1.66)), (M["red"], (nose, 1.66), (nose, 1.06))]
    turned(m, bands, at, 8, True)
    # The muzzle is a dark dish.
    turned(m, [(M["black"], (nose, 1.06), (5.6, 0.0))], at, 8, True)


def housing(m, M, s, t):
    x, back = t.SIDE * s, -t.TAIL
    low, high = t.LEVELS
    lo, hi, mid = low - 1.95, high + 1.95, (low + high) / 2
    for z in t.LEVELS:
        barrel(m, M, x, z, t.NOSE)
        crate(m, (x - 1.7, 4.5, z - 1.7), (x + 1.7, back - 0.55, z + 1.7), M["black"])
        # The straps that cross behind each barrel.
        for q in (-1, 1):
            y, dx, dz = back - 0.5 + 0.04 * q, 0.28, 0.28 * q
            a, b = (x - 1.6 * q, z - 1.6), (x + 1.6 * q, z + 1.6)
            row = [(a[0] + dx, y, a[1] - dz), (b[0] + dx, y, b[1] - dz), (b[0] - dx, y, b[1] + dz), (a[0] - dx, y, a[1] + dz)]
            quad(m, row[::-1], M["strap"])
    # Each pair of muzzles shares one red clamp.
    for q in (-1, 1):
        strap(m, (x + 0.62 * q, -5.78, low + 1.35), (x + 0.62 * q, -5.78, high - 1.35), 0.66, 0.52, M["red"], (0, -1, 0))
    # The spine that joins the two barrels, and the cheek towards the middle.
    m.prism([(-1.5, low), (-1.5, high), (4.3, high), (4.3, low)], x - 1.15, x + 1.15, M["black"], bevel=0)
    a, b = sorted((s * 2.0, s * 3.4))
    m.prism([(-1.6, 9.2), (-1.6, 16.4), (-1.0, 17.0), (2.0, 17.0), (2.4, 16.4), (2.4, 9.2)], a, b, M["body"], bevel=0)
    # A pale border closes the back.
    for q in (-1, 1):
        c = x + 1.78 * q
        crate(m, (c - 0.21, back - 0.57, lo), (c + 0.21, back, hi), M["frame"])
    for z in (lo + 0.19, mid, hi - 0.19):
        crate(m, (x - 1.57, back - 0.55, z - 0.21), (x + 1.57, back - 0.03, z + 0.21), M["frame"], ends=False)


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
    # The body between the housings leans back at the top.
    m.prism([(-2.35, 7.35), (-2.35, 13.2), (-1.5, 16.3), (-1.1, 16.6), (1.9, 16.6), (2.6, 15.9), (2.6, 7.35)], -2.2, 2.2, M["body"], bevel=0)
    for s in (-1, 1):
        strap(m, (s * 1.18, -2.33, 7.9), (s * 1.18, -2.33, 13.25), 1.35, 0.34, M["steel"], (0, -1, 0))
        housing(m, M, s, t)
    # The dark red stripe over the top and down the back.
    path = [(-2.40, 13.3), (-1.55, 16.34), (-1.1, 16.68), (1.93, 16.68), (2.68, 15.93), (2.68, 9.0)]
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        quad(m, [(-0.55, y0, z0), (0.55, y0, z0), (0.55, y1, z1), (-0.55, y1, z1)], M["stripe"])
    # The strap that ties the two housings together at the back.
    strap(m, (-2.75, 4.35, 14.2), (2.75, 4.35, 14.2), 1.05, 0.34, M["strap"], (0, 1, 0))
    bake([m.object()], 512, occlusion=2.0)


MODELS = {R: (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": ["37F232", "37F234"],
                      "inferred": ["everything that xcom-base-turret infers"]})}
USES = ["base_turret.py"]
