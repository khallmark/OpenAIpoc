"""Autotrans parked in the weapons store (22ARMS), with an empty cargo box.

autotrans.py runs the cab roof, the hood and the side blisters on through the
closed cargo box. On the battle map the storey above can be cut away, and those
pieces then stood on the load bed, which the sprites show clear. This builds the
same craft under its own name, so the two cannot drift apart, and removes what
lies inside the box. The closed hull looks the same."""

import bmesh

from city_vehicle_parts import *
import autotrans as full

USES = ["city_vehicle_parts.py", "autotrans.py"]
R = "autotrans-store"
NAMES = ("paint", "trim", "dark", "visor", "lamp.trim", "red.glow")
SKIN = 0.05  # stay this far inside the walls of the box

# The inside of the box as planes (normal, reach): a point is in while normal . p < reach.
# Blender's y runs aft. The numbers are those of the box in autotrans.py.
INSIDE = [((0, 0, -1), -0.10), ((0, 0, 1), 3.90),
          *(((s, 0, 0), 2.97 - SKIN) for s in (-1, 1)), *(((s, 0, 0.099), 2.96 + 0.099 * 1.8 - SKIN) for s in (-1, 1)),
          ((0, -1, 0), 3.55 - SKIN), ((0, -1, 0.70), 3.55 + 0.70 * 1.3 - SKIN),
          ((0, 1, 0), 6.38 - SKIN), ((0, 1, 0.27), 6.38 + 0.27 * 1.2 - SKIN)]


def islands(bm):
    left = set(bm.faces)
    while left:
        found, todo = set(), [left.pop()]
        while todo:
            face = todo.pop()
            found.add(face)
            near = {g for v in face.verts for g in v.link_faces} & left
            left -= near
            todo += near
        yield found


def empty(ob):
    """Cut every piece but the box itself at the inside of the box."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    size = lambda faces: max(v.co.z for f in faces for v in f.verts)
    parts = sorted(islands(bm), key=size)
    box, others = parts[-1], [f for part in parts[:-1] for f in part]
    assert abs(size(box) - 4) < 1e-4, "the cargo box is the tallest piece"
    for normal, reach in INSIDE:
        normal = Vector(normal)
        geom = {*others, *(e for f in others for e in f.edges), *(v for f in others for v in f.verts)}
        cut = bmesh.ops.bisect_plane(bm, geom=list(geom), dist=1e-5, plane_co=normal * reach / normal.length_squared, plane_no=normal)
        others = [f for f in cut["geom"] if isinstance(f, bmesh.types.BMFace) and normal.dot(f.calc_center_median()) < reach]
    assert others, "nothing stood in the box"
    bmesh.ops.delete(bm, geom=others, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def build():
    # autotrans.py reads these names when it runs, so it can build under ours.
    theirs = {k: getattr(full, k) for k in ("R", "PAINT_", "TRIM", "DARK", "VISOR", "LAMP", "RED", "bake", "socket")}
    made = []
    try:
        full.R = R
        full.PAINT_, full.TRIM, full.DARK, full.VISOR, full.LAMP, full.RED = (f"{R}.{n}" for n in NAMES)
        full.bake = lambda objects, *rest, **more: made.extend(objects)
        full.socket = lambda *rest, **more: None
        full.build()
    finally:
        for k, v in theirs.items():
            setattr(full, k, v)
    for ob in made:
        empty(ob)
    bake(made, 1024, occlusion=2)


MODELS = {R: (build, {
    "kind": "prop", "space": "city", "status": "pilot", "covers": [f"22F{k}" for k in range(187, 230)],
    "inferred": ["underside", "rear doors and bumper"]})}
