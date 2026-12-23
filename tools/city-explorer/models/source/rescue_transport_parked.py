"""The Rescue Transport as section 05 of the battle maps parks it.

The original art disagrees about the roof beacons. The UFOpaedia plate, which the
city craft follows, has red on the craft's right. The map sprites have blue there.
Everything else is the city craft."""

import bpy

import rescue_transport as city

USES = ["rescue_transport.py", "city_vehicle_parts.py"]
P = f"{city.R}-parked"


def build():
    city.build()
    body = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    slot = {s.material.name: i for i, s in enumerate(body.material_slots)}
    other = {slot[city.RED]: slot[city.BLUE], slot[city.BLUE]: slot[city.RED]}
    for face in body.data.polygons:
        # The tail lamps, behind the middle, are red on both sides.
        if face.center.y < 0:
            face.material_index = other.get(face.material_index, face.material_index)
    for s in body.material_slots:
        s.material.name = P + s.material.name.removeprefix(city.R)


def tags(*runs):
    return [f"05F{n}" for a, b in runs for n in range(a, b + 1)]


MODELS = {P: (build, {
    "kind": "prop", "space": "city", "status": "pilot",
    "covers": tags((174, 205), (207, 223), (226, 231), (234, 237), (239, 239), (242, 245), (249, 251)),
    "inferred": city.MODELS[city.R][1]["inferred"][:3]})}
