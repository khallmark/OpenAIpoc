"""Tuck the centre of the nw2 hem between the knees as they fold."""

import bpy

from kit import smoothstep


def apply():
    legs = bpy.data.objects["legs"].data
    skirt = legs.materials.find("civilian-female-1.skirt.suit")
    for i in {i for face in legs.polygons if face.material_index == skirt for i in face.vertices}:
        p = legs.vertices[i].co
        if p.y < 0:
            p.y *= 1 - 0.5 * smoothstep(9, 7.5, p.z) * max(0, 1 - (p.x / 1.65) ** 2)
