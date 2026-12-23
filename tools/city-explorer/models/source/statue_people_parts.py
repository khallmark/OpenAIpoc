"""People of the library posed for good as statues."""

from civilian_parts import *
from statue_parts import *


def posed(m, pose, size, at, triangles, turn=0, grounded=False, fused=False):
    """Pose a dressed person for good, thin it out and stand it at a map place.
    A grounded one rests on its lowest point. A
    fused one becomes a single skin without seams, in one material."""
    arm = bpy.data.objects["rig"]
    ob = m.object(arm)
    for bone, turns in pose.items():
        p = arm.pose.bones[bone]
        rest = p.bone.matrix_local.to_3x3()
        p.rotation_quaternion = (rest.inverted() @ Euler([math.radians(a) for a in turns]).to_matrix() @ rest).to_quaternion()
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="rig")
    ob.parent = None
    if fused:
        ob.modifiers.new("skin", "REMESH").voxel_size = 0.07
        soft = ob.modifiers.new("soft", "SMOOTH")
        soft.factor, soft.iterations = 0.5, 2
        for name in ("skin", "soft"):
            bpy.ops.object.modifier_apply(modifier=name)
        ob.data.materials.clear()
        ob.data.materials.append(bpy.data.materials[fused])
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    less = ob.modifiers.new("less", "DECIMATE")
    full = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print("THIN", len(ob.data.polygons), full, triangles)
    less.ratio = min(1, triangles / full)
    bpy.ops.object.modifier_apply(modifier="less")
    bpy.data.objects.remove(arm)
    ob.vertex_groups.clear()
    if grounded:
        at = (at[0], at[1], at[2] - size * min(v.co.z for v in ob.data.vertices))
    ob.data.transform(Matrix.Translation((at[0], -at[1], at[2])) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(size, 4))
    return ob


def plaster(name, color, shade, rough=0.5):
    """Old painted plaster: soft patches and darker hollows."""
    return coat(name, color, rough, vary=(shade, 0.5, 0.35), grime=(shade, 0.7), bevel=0.03, grime_size=1.0)
