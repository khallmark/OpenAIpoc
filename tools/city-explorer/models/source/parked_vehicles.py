"""The police vehicles and the Airtaxi as they stand on the maps, with an
inside: 02POLICE 07 and 11, and 25FLYER. Without the storey above, the map
sprites show an open cockpit with red seats.

The outside is the finished craft. Its own script builds it here under this
model's name, so the two stay alike. The canopy becomes a shell, the deck gets
a hole under it, and the seats stand in that hole."""

from functools import partial

from parked_vehicle_parts import *
import airtaxi
import police_car
import police_hovercar


def parked(craft, name, hole, floor, furnish, covers, **ours):
    def build():
        upholstery(name)
        section = opened(craft.section, hole, floor)
        loft, body = sunk(section, hole, f"{name}.lining.suit")
        made = rebuild(craft, name, section=section, solid=loft, hull=body, **{k: v(name) for k, v in ours.items()})
        m = Mesh("inside")
        furnish(m, name, floor)
        whole = [*made, m.object()]
        slim(whole)
        bake(whole, 1024, occlusion=1.0)

    return build, {"kind": "prop", "space": "city", "status": "pilot", "covers": covers,
                   "inferred": ["tail panel", "dash and cockpit floor"]}


def car(m, p, floor):
    for x in (-0.68, 0.68):
        seat(m, p, x, -0.55, floor, 2.72)
    bench(m, p, 1.25, -2.35, floor, 2.35)
    dash(m, p, 1.25, 1.05, floor, 1.72, 0.68)


def hovercar(m, p, floor):
    for x in (-0.58, 0.58):
        seat(m, p, x, -1.15, floor, 2.60, 0.42)
    bench(m, p, 0.95, -2.65, floor, 2.20)
    dash(m, p, 0.95, 0.55, floor, 1.80, 0.58)


def taxi(m, p, floor):
    for x in (-0.66, 0.66):
        seat(m, p, x, -0.45, floor, 2.62)
    bench(m, p, 1.10, -2.45, floor, 2.40)
    dash(m, p, 1.15, 1.25, floor, 1.95, 0.66)


def canopy(name):
    """The hovercar's bubble is one ball. All else is built as before."""
    class Canopy(Mesh):
        def ball(self, at, r, mat, *rest, **more):
            if mat == f"{name}.visor":
                return dome(self, (at[0], -at[1], at[2]), r, 1.50, mat, f"{name}.lining.suit")
            return super().ball(at, r, mat, *rest, **more)
    return Canopy


def livery(name):
    """The sprites of the maps have a deeper blue, a clearer yellow and plain white, all
    matt: under the lamps of a garage a metallic coat turns pale."""
    def ours(*rest):
        keep = dict(STYLE)
        STYLE.update(police=0x0419C4, taxi=0xF0DA10, paint=(None, 0.42, 0.0), plate=(0xF4F5F8, 0.42, 0.0))
        try:
            finishes(*rest)
        finally:
            STYLE.update(keep)
    return ours


tags = lambda a, b, n: [f"{a}F{k}" for k in range(b, n + 1)]
hollow = lambda name: partial(hollow_cabin, inside=f"{name}.lining.suit")
MODELS = {
    "police-car-parked": parked(police_car, "police-car-parked", tub(-3.45, 1.45, 1.62, 3.2), 0.50, car, tags("02", 176, 204), cabin=hollow, finishes=livery),
    "police-hovercar-parked": parked(police_hovercar, "police-hovercar-parked", tub(-3.75, 1.20, 1.42, 2.1), 0.55, hovercar, tags("02", 136, 139) + tags("02", 142, 175), Mesh=canopy, finishes=livery),
    "airtaxi-parked": parked(airtaxi, "airtaxi-parked", tub(-3.55, 1.65, 1.52, 2.3), 0.55, taxi, tags("25", 183, 220), cabin=hollow, finishes=livery),
}
USES = ["city_vehicle_parts.py", "parked_vehicle_parts.py", "airtaxi.py", "police_car.py", "police_hovercar.py"]
