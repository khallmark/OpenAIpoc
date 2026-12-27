"""Close the pleated upholstery before instancing the four passenger seats."""

import bmesh
from transport_modules import MODELS as family, module, passenger

USES = ["equipment_parts.py", "transport_modules.py"]
NAME = "passenger-module"


def cabin(p):
    parts, seats = passenger(p)
    seat = parts[1].data
    # Only the seat and back cushions have exposed boundaries. Extrude inward
    # so the folds stay flush with their bolsters and the headrest stays put.
    bm = bmesh.new()
    bm.from_mesh(seat)
    folds = set()
    todo = [f for e in bm.edges if e.is_boundary for f in e.link_faces]
    while todo:
        face = todo.pop()
        if face not in folds:
            folds.add(face)
            todo.extend(f for e in face.edges for f in e.link_faces)
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=sorted(folds, key=lambda f: f.index), thickness=-0.026)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(seat)
    bm.free()
    return parts, seats


MODELS = {NAME: (module(NAME, cabin), family[NAME][1])}
