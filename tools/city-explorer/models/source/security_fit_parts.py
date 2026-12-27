"""Clear the floor as the guard rolls from kneeling onto the other knee."""

import bpy


def apply():
    legs = bpy.data.objects["legs"].data
    pad = legs.materials.find("security.knee.paint")
    # The pale toe caps share the knee material. Keep them with their soles.
    for i in {i for face in legs.polygons if face.material_index == pad for i in face.vertices}:
        p = legs.vertices[i].co
        if p.z > 5 and p.y < -0.75:
            p.y = -0.75 + 0.69 * (p.y + 0.75)
    for v in legs.vertices:
        if v.co.z < 2 and v.co.y < -2:
            v.co.y = -2 + 0.94 * (v.co.y + 2)
