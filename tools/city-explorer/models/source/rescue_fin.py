"""Lone lengths of the Rescue Transport's long side fin, from the sprites 05F191
and 05F205, which the maps join into one piece. The city craft has short fins, so its model has nothing to show there.

The fin leans outward from its foot to a sharp top edge and rises towards the tail."""

from ground_vehicle_parts import *
from city_vehicle_parts import STYLE

USES = ["ground_vehicle_parts.py", "city_vehicle_parts.py"]

# Share of the height, and how far out the fin stands there, measured from the tile's middle.
PROFILE = [(0.0, -2.75), (0.20, -2.95), (0.40, -3.35), (0.61, -4.25), (0.79, -5.25), (0.92, -6.35), (1.0, -7.75)]
INNER = -8.6


def outer(y, top):
    return [(x, y, z * top) for z, x in PROFILE]


def paints(p):
    _, rough, metal = STYLE["paint"]

    def coat(n, c, r):
        # The craft's orange turns brown where the fin leans under, as in the sprites.
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        return n.mix(n.math("MULTIPLY", n.ramp(z, 11.0, 1.0), 0.6), c, rgb(0x6A3212)), r, None

    material(f"{p}.paint", STYLE["rescue"], rough, metal, custom=coat, bevel=0.1)
    material(f"{p}.inside.dark", 0x565A60, 0.6, 0.3, bevel=0.05)
    material(f"{p}.pipe.trim", 0xB9BEC6, 0.25, 0.9, bevel=0.05)
    material(f"{p}.works.plate", 0x7D8084, 0.45, 0.6, bevel=0.08)
    material(f"{p}.panel.plate", 0xD2CDAE, 0.4, 0.15, bevel=0.08)

    def hazard(n, c, r):
        z = n.new("SeparateXYZ", {0: n.pos}).outputs[2]
        band = n.math("FLOORED_MODULO", z, 5.0)
        return n.mix(n.math("GREATER_THAN", band, 2.5), rgb(0x17130C), rgb(0xD9A21C)), r, None

    material(f"{p}.stripe.plate", 0xD9A21C, 0.35, 0.1, custom=hazard, bevel=0)


def fin(m, p, stations):
    """The closed wedge between its two cuts. stations are (y, height) from front to back."""
    paint, dark = f"{p}.paint", f"{p}.inside.dark"
    ribs = [outer(y, h) for y, h in stations]
    skin(m, ribs, paint, inside=(-8.5, 0, 0))
    middle = (-6, 0, 5)
    # A narrow lip turns the top edge over to the flat side that met the hull.
    crest = [r[-1] for r in ribs]
    lip = [(INNER, y, h - 0.4) for y, h in stations]
    for a, b, c, d in zip(crest, crest[1:], lip[1:], lip):
        face(m, (a, b, c, d), paint, middle)
    face(m, [(INNER, stations[0][0], 0), (INNER, stations[-1][0], 0), *lip[::-1]], dark, middle)
    front, back = stations[0][0], stations[-1][0]
    count = round((back - front) / 9)
    for k in range(count + 1):
        y = lerp(front + 1.2, back - 1.2, k / count)
        m.box((INNER - 0.7, y - 0.7, 0), (INNER + 0.1, y + 0.7, curve(stations, y)[0] - 1.2), f"{p}.works.plate", 0)
    for rib, edge, mat in ((ribs[0], lip[0], f"{p}.stripe.plate"), (ribs[-1], lip[-1], dark)):
        face(m, [*rib, edge, (INNER, rib[0][1], 0)], mat, middle)


def short(p):
    def build():
        paints(p)
        m = Mesh("fin")
        fin(m, p, [(-11.25, 12.2), (-1.5, 14.3), (8.25, 16.4)])
        bake([m.object()], 512, occlusion=3, margin=16)
    return build


def long(p):
    """Both tiles in one piece, with a pale panel over a chrome pipe set into the foot."""
    def build():
        paints(p)
        m = Mesh("fin")
        back = 20.25
        fin(m, p, [(-23.25, 12.2), (-13.5, 14.3), (-3.75, 16.4), (8.0, 18.3), (back, 20.2)])
        m.prism([(7.0, 1.1), (back - 0.1, 1.1), (back - 0.1, 5.0), (7.0, 3.6)], -3.6, -2.45, f"{p}.panel.plate", bevel=0.12)
        m.tube([(-2.5, 7.0, 0.62), (-2.5, back - 0.1, 0.62)], 0.6, f"{p}.pipe.trim", 8)
        bake([m.object()], 512, occlusion=3, margin=16)
    return build


def about(*tags):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": list(tags), "inferred": ["flat side towards the hull", "rear cut"]}


MODELS = {
    "rescue-fin": (short("rescue-fin"), about("05F191")),
    "rescue-fin-long": (long("rescue-fin-long"), about("05F191", "05F205")),
}
