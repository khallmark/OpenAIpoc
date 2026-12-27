"""The red car of the shops, 12SHOPS 156 to 183: the Stormdog's body over seven tiles
instead of the five that the city's own fills, in plain matt red."""

import stormdog
from parked_vehicle_parts import rebuild
from xcom_craft_parts import bake, paints

USES = ["parked_vehicle_parts.py", "city_vehicle_parts.py", "stormdog.py", "xcom_craft_parts.py"]
R = "red-car"
LONG, HIGH = 1.36, 1.08


def red(p, **look):
    paints(p, (0x9E1206, 0xCC1C0A, 0xD6240E), **{**look, "rough": 0.42, "metal": 0.0, "wear": 0.1})


def build():
    made = rebuild(stormdog, R, paints=red, mounts=lambda *rest: None)
    for ob in made:
        for v in ob.data.vertices:
            v.co.y *= LONG
            v.co.z = (v.co.z + 1.1) * HIGH
        ob.data.update()
    bake(made, 1024, occlusion=2)


MODELS = {R: (build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [f"12F{k}" for k in range(156, 184)],
                      "inferred": ["underside", "tail panel", "centre of the front grille"]})}
