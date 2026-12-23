"""The vehicle engines that lie and stand in the warehouse: the library's Metro
Powergrav and SD Turbo as light props, and one engine that the library lacks.

The proportions are those of engines.py. The sprites show dull gunmetal, nearly
black, with bright rims, so the metals here are darker and rougher than the
engines that hang under a craft. What a map never shows
is left out: the flame, the mount, the turning fan and the ends on the floor.
An engine is built and painted at the library's size with its nose to -Y, and
only then turned and enlarged to stand on the map."""

from functools import partial

from engines import crisp, machinery, sooty
from equipment_parts import COATS, axes, coat, rivets, seam, worked
from machine_prop_parts import *

USES = ["engines.py", "equipment_parts.py", "machine_prop_parts.py"]
SIDES = 12
SURFACES["gunmetal"] = ("plate", 0.88, 0.12)
SURFACES["rim"] = ("trim", 0.45, 0.5)


def blades(q):
    """The fan of the library engines, painted on a disc."""
    def paint(n, c, r):
        x = axes(n)
        far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x[0], x[0]), n.math("MULTIPLY", x[2], x[2])))
        turn = n.math("ADD", n.math("MULTIPLY", n.math("ARCTAN2", x[2], x[0]), 18 / TAU), n.math("MULTIPLY", far, 1.2 / q))
        lit = n.math("MULTIPLY", n.math("FRACT", turn), n.ramp(far, 0.18 * q, 0.62 * q))
        return n.mix(lit, c, rgb(0x46484C)), r, None
    return paint


def metals(p, q, k, metro):
    """The surfaces that engine() in engines.py gives a real engine."""
    M = coat(p, "black")
    dirt = lambda edge: dict(grime=(0x0E0D0C, 0.6), grime_size=0.5, wear=(edge, 0.45), bevel=0.03)
    COATS["cast steel"] = ("plate", 0x3C3C3F, 0.86, 0.12, dict(custom=sooty(0x55555A, 0x141416), **dirt(0x7C7E86)))
    M.casing = worked(p, "steel.casing", "cast steel", seam(-1.72 * k, 0.014), rivets(-1.66 * k, 32, 0.90 * q, 0.020), seam(0.98 * k, 0.014), rivets(1.05 * k, 28, 0.82 * q, 0.020), deep=0.004)
    for name, slot, hue, rough, metal, light, soot, edge in (
        ("chrome", "worn.trim", 0x7A808C, 0.45, 0.45, 0x949CAC, 0x26262A, 0xA8B0C0),
        ("rib", "iron.plate", 0x434449, 0.8, 0.2, 0x60636C, 0x121214, 0x8C92A0) if metro else ("rib", "rust.trim", 0x38322E, 0.8, 0.2, 0x5A4C42, 0x14110F, 0x8C92A0),
    ):
        material(f"{p}.{slot}", hue, rough, metal, custom=sooty(light, soot), **dirt(edge))
        setattr(M, name, f"{p}.{slot}")
    material(f"{p}.works.dark", 0x1C1D20, 0.85, 0.1, custom=machinery(0x5C5E66), bevel=0)
    material(f"{p}.fan.dark", 0x121315, 0.8, 0.1, custom=blades(q), bevel=0)
    M.works, M.fan = f"{p}.works.dark", f"{p}.fan.dark"
    return M


def casing(m, M, q, k, fore=True, aft=True, cut=0.0, tail=False):
    """The turbine of engines.py on fewer stations. fore and aft choose the parts
    before and behind the cut; tail closes the nozzle."""
    turn = lambda pts, mat, sides=SIDES, flow=1: m.lathe(crisp([(a * k, b * q, *c) for a, b, *c in pts]), mat, sides=sides, caps=False, flow=flow)
    if fore:
        turn([(-1.95, 0.70), (-2.30, 0.715, M.chrome), (-2.47, 0.80, M.chrome), (-2.28, 0.89), (-0.99, 0.90), (-0.69, 0.55)], M.casing)
        turn([(-1.95, 0.71), (-1.95, 0.0)], M.fan, flow=-1)
        turn([(-1.94, 0.23), (-2.36, 0.0)], M.black, 8, flow=-1)
    lo, hi = -0.78 if fore else cut, 0.52 if aft else cut
    turn([(lo, 0.63), (hi, 0.63)], M.works, 8)
    for i in range(8):
        # Ridges stand in for the round ribs.
        a = (i + 0.5) * TAU / 8
        m.grid([[m.v((r * q * cos(a + w), y * k, r * q * sin(a + w))) for w, r in ((-0.11, 0.57), (0, 0.80), (0.11, 0.57))] for y in (lo - 0.14 * fore, hi)], M.rib, flip=True)
    if aft:
        y = -0.22 if fore else cut
        turn([(y, 0.60), (y, 0.82), (y + 0.12, 0.82), (y + 0.14, 0.60)], M.rib, 8)
        if not fore:
            turn([(y, 0.61), (y, 0.0)], M.works, 8, flow=-1)
        turn([(0.46, 0.55), (0.50, 0.845), (2.79, 0.545)], M.casing)
        if tail:
            turn([(2.79, 0.545), (2.35, 0.0)], M.black)


def powergrav(p, part=None):
    """Lying whole, or on end as one of the halves that two map levels show."""
    q, k = 0.82 / 0.90, 1.08
    size = 7.8 if part is None else 9.1
    cut = (27.6 - 29.3) / size  # along the engine, in library units
    fore, aft = part != "lower", part != "upper"
    M = metals(p, q, k, True)
    m = Mesh(p)
    casing(m, M, q, k, fore, aft, cut / k, tail=part is None)
    y0, y1 = -0.70 if fore else cut, 1.20 if aft else cut
    for s in (-1, 1):
        # A gravity drive on each flank, and the brass pipes that feed it.
        x = s * 1.12
        block(m, (x - 0.29, y0, -0.30), (x + 0.29, y1, 0.20), M.black, under=part is not None)
        if aft:
            sheet = [m.v((x + a, y, 0.215)) for a, y in ((-0.24, 0.44), (0.24, 0.44), (0.24, 1.09), (-0.24, 1.09))]
            m.f(sheet, M.casing, smooth=False)
            m.tube([(x, 1.12, 0.0), (s * 1.10, 1.42, 0.05), (s * 0.60, 1.54, 0.0)], 0.11, M.rib, sides=3, caps=False)
        if fore:
            m.f([m.v((x + 0.22 * cos(i * TAU / 8), -0.44 + 0.22 * sin(i * TAU / 8), 0.225)) for i in range(8)], M.chrome, smooth=False)
            m.tube([(x, -0.62, 0.05), (s * 1.20, -1.02, 0.12), (s * 0.74, -1.38, 0.0)], 0.11, M.rib, sides=3, caps=False)
    bake([m.object()], ATLAS, occlusion=0.45, margin=4)
    if part is None:
        stand(size, Matrix.Translation((0, -1, 7.35)))
    else:
        stand(size, Matrix.Translation((0, 0, 27.6 if part == "lower" else 27.6 - 29.3)) @ UPRIGHT)


def turbo(p):
    """On its nozzle. The sprite is squatter than the vehicle's engine and has no
    boxes on its flanks."""
    size, q, k = 5.16, 1.28 * 1.12 / 0.90, 1.06
    M = metals(p, q, k, False)
    m = Mesh(p)
    casing(m, M, q, k)
    bake([m.object()], ATLAS, occlusion=0.8, margin=4)
    stand(size, Matrix.Translation((0, 0, 15.35)) @ UPRIGHT)


UPRIGHT = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # the nose turns up


def stand(size, pose):
    """Enlarge and turn the painted engine; the pictures stay as they are."""
    for ob in bpy.context.scene.objects:
        ob.data.transform(pose @ Matrix.Scale(size, 4))


def booster_engine():
    """A broad engine with a slim booster above and below. No library engine has
    this layout. It lies across two tiles, its bell to the front."""
    p = "warehouse-booster-engine"
    M = surfaces(p, drum=("gunmetal", 0x3A3B3E), works=("black", 0x17181A), band=("gunmetal", 0x4C4E55), bell=("rim", 0x5E6676), throat=("black", 0x1E2022), pod=("gunmetal", 0x36383A))
    z = 11.8
    m = Mesh(p)
    turn = lambda pts, mat, sides, h=z: m.lathe(crisp(pts), mat, axis="y", at=(0, 0, h), sides=sides, caps=False, flow=-1)
    turn([(21, 0), (21, 7.4), (19, 9.2), (9.4, 9.4), (7.6, 6.8)], M.drum, 12)
    turn([(8, 7), (-6.4, 7), (-6.4, 0)], M.works, 8)
    for y in (4.6, -0.8):
        turn([(y, 6.9), (y - 0.7, 8.3), (y - 2, 6.9)], M.band, 8)
    turn([(-6.2, 6.6), (-19.2, 8), (-19.6, 7.4), (-9.2, 2.6, M.throat), (-9, 0)], M.bell, 12)
    for i in range(4):
        a = i * pi / 2 + pi / 4
        x, h = 7.4 * cos(a), z + 7.4 * sin(a)
        block(m, (x - 1.2, -6, h - 1.1), (x + 1.2, 7.7, h + 1.1), M.band, True)
    for s in (-1, 1):
        h = z + s * 9
        turn([(23, 0), (23, 1.4), (18, 2.3), (-2.6, 1.8), (-2.6, 0)], M.pod, 6, h)
        turn([(11.4, 2.1), (10.8, 2.8), (9.4, 2.1)], M.band, 6, h)
    done(m)


ENGINE = "far side"
MODELS = {
    "metro-powergrav-fitted": (partial(powergrav, "metro-powergrav-fitted"), prop(["30F102", "30F104"], ENGINE)),
    "metro-powergrav-fitted-lower": (partial(powergrav, "metro-powergrav-fitted-lower", "lower"), prop(["30F106"], ENGINE)),
    "metro-powergrav-fitted-upper": (partial(powergrav, "metro-powergrav-fitted-upper", "upper"), prop(["30F107"], ENGINE)),
    "sd-turbo-fitted": (partial(turbo, "sd-turbo-fitted"), prop(["30F100"], ENGINE)),
    "warehouse-booster-engine": (booster_engine, prop(["30F103", "30F105"], "far side and rear")),
}
