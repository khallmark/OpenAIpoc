"""The bodies in the Recyclotorium's waste channels.

Each is a person from this library, in a pose fitted to its sprite. The map holds
dozens at once, so a body is one closed skin of some 600 triangles drawn over the
finished person, and the person's own colour, roughness and relief are baked onto it.
A skin keeps hands and soles attached where thinning the layers of clothing would
tear them off."""

import json
import struct
import sys
import tempfile
from collections import defaultdict

import numpy as np

from kit import *
from kit import _emit

sys.path.append(str(ROOT))
import levels

TRIANGLES, SIZE, VOXEL, HOLLOW = 600, 512, 0.09, 0.5

# The turn of each bone and the place of the hips, as a glTF node stores them.
POSES = {
    "body-white-crouched": {
        "move": (2.448, 5.492, 0.513),
        "hips": (0.585, -0.1284, -0.1141, 0.7926), "spine": (0.1636, 0.06838, 0.1022, 0.9788), "chest": (0.2691, 0.06375, -0.01679, 0.9609),
        "clavicle_l": (0.03899, -0.02482, 0.7242, -0.6881), "upperarm_l": (0.3011, -0.05172, -0.6342, 0.7103),
        "forearm_l": (0.7922, 0.0409, -0.06068, 0.6059), "hand_l": (0.00012, 0.04032, -0.07958, 0.996),
        "clavicle_r": (-0.08726, -0.00696, 0.6941, 0.7145), "upperarm_r": (0.1429, 0.4646, 0.1989, 0.8509),
        "forearm_r": (0.7964, 0.07197, -0.03809, 0.5993), "hand_r": (0.1092, 0.00385, 0.1593, 0.9812), "neck": (0.01706, -0.1012, -0.2137, 0.9715),
        "head": (-0.2386, -0.05281, -0.1847, 0.9519), "thigh_l": (0.3616, 0.249, 0.8919, -0.1082), "shin_l": (-0.6395, -0.00428, -0.02898, 0.7682),
        "foot_l": (0.2951, 0.05554, -0.1025, 0.9483), "thigh_r": (0.01753, 0.4909, 0.8601, 0.1374), "shin_r": (0.7157, 0.00662, 0.02081, -0.698),
        "foot_r": (0.2473, -0.01228, -0.1575, 0.956),
    },
    "body-blue-crouched": {
        "move": (2.068, 5.495, 0.509),
        "hips": (0.585, -0.1284, -0.1141, 0.7926), "spine": (0.1636, 0.06838, 0.1022, 0.9788), "chest": (0.2691, 0.06375, -0.01679, 0.9609),
        "clavicle_l": (0.03899, -0.02482, 0.7242, -0.6881), "upperarm_l": (0.3011, -0.05172, -0.6342, 0.7103),
        "forearm_l": (0.7922, 0.0409, -0.06068, 0.6059), "hand_l": (0.00012, 0.04032, -0.07958, 0.996),
        "clavicle_r": (-0.08726, -0.00696, 0.6941, 0.7145), "upperarm_r": (0.1429, 0.4646, 0.1989, 0.8509),
        "forearm_r": (0.7964, 0.07197, -0.03809, 0.5993), "hand_r": (0.1092, 0.00385, 0.1593, 0.9812), "neck": (0.01706, -0.1012, -0.2137, 0.9715),
        "head": (-0.2386, -0.05281, -0.1847, 0.9519), "thigh_l": (0.3616, 0.249, 0.8919, -0.1082), "shin_l": (-0.6395, -0.00428, -0.02898, 0.7682),
        "foot_l": (0.2951, 0.05554, -0.1025, 0.9483), "thigh_r": (0.01753, 0.4909, 0.8601, 0.1374), "shin_r": (0.7157, 0.00662, 0.02081, -0.698),
        "foot_r": (0.2473, -0.01228, -0.1575, 0.956),
    },
    "body-teal-crouched": {
        "move": (2.342, 5.636, 0.317),
        "hips": (0.585, -0.1284, -0.1141, 0.7926), "spine": (0.1636, 0.06838, 0.1022, 0.9788), "chest": (0.2691, 0.06375, -0.01679, 0.9609),
        "clavicle_l": (0.03899, -0.02482, 0.7242, -0.6881), "upperarm_l": (0.3011, -0.05172, -0.6342, 0.7103),
        "forearm_l": (0.7922, 0.0409, -0.06068, 0.6059), "hand_l": (0.00012, 0.04032, -0.07958, 0.996),
        "clavicle_r": (-0.08726, -0.00696, 0.6941, 0.7145), "upperarm_r": (0.1429, 0.4646, 0.1989, 0.8509),
        "forearm_r": (0.7964, 0.07197, -0.03809, 0.5993), "hand_r": (0.1092, 0.00385, 0.1593, 0.9812), "neck": (0.01706, -0.1012, -0.2137, 0.9715),
        "head": (-0.2386, -0.05281, -0.1847, 0.9519), "thigh_l": (0.3616, 0.249, 0.8919, -0.1082), "shin_l": (-0.6395, -0.00428, -0.02898, 0.7682),
        "foot_l": (0.2951, 0.05554, -0.1025, 0.9483), "thigh_r": (0.01753, 0.4909, 0.8601, 0.1374), "shin_r": (0.7157, 0.00662, 0.02081, -0.698),
        "foot_r": (0.2473, -0.01228, -0.1575, 0.956),
    },
    "body-white-knee-up": {
        "move": (-1.166, 2.802, 2.692),
        "hips": (0.4164, 0.5581, 0.6793, -0.2319), "spine": (0.05877, -0.07446, -0.08897, 0.9915), "chest": (0.06218, 0.03095, 0.1604, 0.9846),
        "clavicle_l": (0.09816, -0.00551, 0.7265, -0.6801), "upperarm_l": (0.6446, -0.4968, -0.2846, 0.5067),
        "forearm_l": (0.9385, -0.04394, -0.07507, 0.3341), "hand_l": (0.06748, -0.02743, -0.05147, 0.996),
        "clavicle_r": (0.00792, 0.01652, 0.7019, 0.712), "upperarm_r": (-0.1205, 0.1825, 0.43, 0.876),
        "forearm_r": (0.8683, 0.2029, -0.00889, 0.4525), "hand_r": (0.3045, 0.00123, 0.1573, 0.9394), "neck": (0.2057, -0.204, 0.209, 0.934),
        "head": (0.1224, -0.2885, 0.2134, 0.9253), "thigh_l": (0.3478, -0.1035, 0.929, 0.07315), "shin_l": (-0.2769, -0.03113, -0.01495, 0.9603),
        "foot_l": (0.6624, 0.07494, 0.281, 0.6904), "thigh_r": (-0.2995, 0.1036, 0.8899, 0.328), "shin_r": (-0.4172, -0.01257, -0.00318, 0.9087),
        "foot_r": (0.6305, 0.1564, -0.03481, 0.7594),
    },
    "body-officer-knee-up": {
        "move": (-0.629, 2.925, 2.349),
        "hips": (0.4164, 0.5581, 0.6793, -0.2319), "spine": (0.05877, -0.07446, -0.08897, 0.9915), "chest": (0.06218, 0.03095, 0.1604, 0.9846),
        "clavicle_l": (0.09816, -0.00551, 0.7265, -0.6801), "upperarm_l": (0.6446, -0.4968, -0.2846, 0.5067),
        "forearm_l": (0.9385, -0.04394, -0.07507, 0.3341), "hand_l": (0.06748, -0.02743, -0.05147, 0.996),
        "clavicle_r": (0.00792, 0.01652, 0.7019, 0.712), "upperarm_r": (-0.1205, 0.1825, 0.43, 0.876),
        "forearm_r": (0.8683, 0.2029, -0.00889, 0.4525), "hand_r": (0.3045, 0.00123, 0.1573, 0.9394), "neck": (0.2057, -0.204, 0.209, 0.934),
        "head": (0.1224, -0.2885, 0.2134, 0.9253), "thigh_l": (0.3478, -0.1035, 0.929, 0.07315), "shin_l": (-0.2769, -0.03113, -0.01495, 0.9603),
        "foot_l": (0.6624, 0.07494, 0.281, 0.6904), "thigh_r": (-0.2995, 0.1036, 0.8899, 0.328), "shin_r": (-0.4172, -0.01257, -0.00318, 0.9087),
        "foot_r": (0.6305, 0.1564, -0.03481, 0.7594),
    },
    "body-officer-arms-up": {
        "move": (-0.724, 3.101, 0.365),
        "hips": (0.7848, -0.5856, -0.04143, -0.1985), "spine": (0.01876, -0.08437, 0.048, 0.9951), "chest": (0.2946, -0.08005, 0.0654, 0.95),
        "clavicle_l": (0.09591, -0.1936, -0.6741, 0.7063), "upperarm_l": (0.08719, -0.4689, -0.1095, 0.8721),
        "forearm_l": (0.4313, 0.01877, 0.04138, 0.9011), "hand_l": (0.1625, -0.00813, -0.07666, 0.9837),
        "clavicle_r": (0.01469, -0.02883, 0.7523, 0.658), "upperarm_r": (-0.1809, -0.1568, 0.6124, 0.7534),
        "forearm_r": (0.2052, -0.00049, 0.08705, 0.9748), "hand_r": (0.05957, 0.03588, 0.05087, 0.9963), "neck": (0.2599, 0.22, -0.1767, 0.9235),
        "head": (0.1257, 0.3605, -0.1834, 0.9059), "thigh_l": (0.1791, -0.00198, 0.9738, -0.1403), "shin_l": (-0.5261, 0.03247, 0.00901, 0.8498),
        "foot_l": (0.7064, 0.06919, -0.01369, 0.7043), "thigh_r": (-0.09515, -0.1405, 0.9824, -0.07795),
        "shin_r": (-0.4722, -0.00437, 0.02168, 0.8812), "foot_r": (0.7011, -0.2487, -0.05181, 0.6662),
    },
    "body-cultist-arms-up": {
        "move": (-0.552, 2.86, 0.406),
        "hips": (0.7848, -0.5856, -0.04143, -0.1985), "spine": (0.01876, -0.08437, 0.048, 0.9951), "chest": (0.2946, -0.08005, 0.0654, 0.95),
        "clavicle_l": (0.09591, -0.1936, -0.6741, 0.7063), "upperarm_l": (0.08719, -0.4689, -0.1095, 0.8721),
        "forearm_l": (0.4313, 0.01877, 0.04138, 0.9011), "hand_l": (0.1625, -0.00813, -0.07666, 0.9837),
        "clavicle_r": (0.01469, -0.02883, 0.7523, 0.658), "upperarm_r": (-0.1809, -0.1568, 0.6124, 0.7534),
        "forearm_r": (0.2052, -0.00049, 0.08705, 0.9748), "hand_r": (0.05957, 0.03588, 0.05087, 0.9963), "neck": (0.2599, 0.22, -0.1767, 0.9235),
        "head": (0.1257, 0.3605, -0.1834, 0.9059), "thigh_l": (0.1791, -0.00198, 0.9738, -0.1403), "shin_l": (-0.5261, 0.03247, 0.00901, 0.8498),
        "foot_l": (0.7064, 0.06919, -0.01369, 0.7043), "thigh_r": (-0.09515, -0.1405, 0.9824, -0.07795),
        "shin_r": (-0.4722, -0.00437, 0.02168, 0.8812), "foot_r": (0.7011, -0.2487, -0.05181, 0.6662),
    },
    "body-gangster-arms-out": {
        "move": (0.998, 2.986, 0.725),
        "hips": (0.3957, 0.4794, 0.5396, 0.5678), "spine": (-0.06502, 0.2082, 0.1597, 0.9628), "chest": (-0.07873, 0.2033, -0.1511, 0.9642),
        "clavicle_l": (-0.00365, 0.07848, -0.6622, 0.7452), "upperarm_l": (-0.4597, 0.04238, -0.01703, 0.8869),
        "forearm_l": (0.06488, 0.01864, 0.04327, 0.9968), "hand_l": (-0.304, 0.04989, 0.04137, 0.9505), "clavicle_r": (0.1965, 0.187, 0.6983, 0.6624),
        "upperarm_r": (-0.04985, -0.104, 0.5722, 0.812), "forearm_r": (0.1399, 0.03285, 0.02557, 0.9893),
        "hand_r": (0.0595, 0.02239, 0.02758, 0.9976), "neck": (-0.05933, 0.04769, -0.1223, 0.9896), "head": (0.04811, 0.1832, -0.06356, 0.9798),
        "thigh_l": (0.2384, 0.5293, 0.8112, 0.07048), "shin_l": (-0.5384, -0.03675, -0.03345, 0.8412), "foot_l": (0.6949, -0.05195, -0.2198, 0.6827),
        "thigh_r": (-0.0256, 0.4527, 0.8906, -0.03533), "shin_r": (-0.6455, -0.02499, 0.00515, 0.7633), "foot_r": (0.724, -0.02504, 0.02033, 0.6891),
    },
}


def _apply(ob, kind, **settings):
    m = ob.modifiers.new("level", kind)
    for k, v in settings.items():
        setattr(m, k, v)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_to_index(modifier="level", index=0)
    bpy.ops.object.modifier_apply(modifier="level")


def _edit(me, change):
    b = bmesh.new()
    b.from_mesh(me)
    b.faces.ensure_lookup_table()
    change(b)
    b.to_mesh(me)
    b.free()


def _drop(me, faces):
    _edit(me, lambda b: bmesh.ops.delete(b, geom=[b.faces[f] for f in faces], context="FACES"))


def _pieces(me):
    """The faces of each loose piece, joined where corners share a place."""
    first, up = {}, list(range(len(me.vertices)))

    def root(v):
        while up[v] != v:
            up[v] = v = up[up[v]]
        return v

    at = [first.setdefault(tuple(round(c, 3) for c in v.co), v.index) for v in me.vertices]
    for p in me.polygons:
        for v in p.vertices[1:]:
            up[root(at[v])] = root(at[p.vertices[0]])
    out = defaultdict(list)
    for p in me.polygons:
        out[root(at[p.vertices[0]])].append(p.index)
    return list(out.values())


def _fan(b):
    """Close the openings that holes_fill() leaves. A part that stays open has
    no inside, and the voxel remesh would drop most of it."""
    left = {e: None for e in b.edges if e.is_boundary}  # in order, so that every build is the same
    while left:
        todo, ring = [left.popitem()[0]], []
        while todo:
            e = todo.pop()
            ring.append(e)
            for v in e.verts:
                for other in v.link_edges:
                    if other in left:
                        del left[other]
                        todo.append(other)
        corners = {v: None for e in ring for v in e.verts}
        middle = b.verts.new(sum((v.co for v in corners), Vector()) / len(corners))
        for e in ring:
            loop = e.link_loops[0]
            b.faces.new((loop.link_loop_next.vert, loop.vert, middle))


def person(model, pose):
    """The finished model with its bones turned, as one mesh with its own materials."""
    raw = levels.without((ROOT / "glb" / f"{model}.glb").read_bytes())
    size = struct.unpack("<I", raw[12:16])[0]
    doc = json.loads(raw[20:20 + size])
    doc.pop("animations", None)
    for node in doc["nodes"]:
        if node.get("name") in pose:
            node["rotation"] = pose[node["name"]]
        if node.get("name") == "hips":
            node["translation"] = pose["move"]
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    rest = raw[20 + size:]
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "person.glb"
        path.write_bytes(struct.pack("<III", 0x46546C67, 2, 20 + len(text) + len(rest)) + struct.pack("<II", len(text), 0x4E4F534A) + text + rest)
        bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    parts = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.find_armature()]
    graph = bpy.context.evaluated_depsgraph_get()
    still = []
    for o in parts:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)
        me.transform(o.matrix_world)
        ob = bpy.data.objects.new(o.name + "-posed", me)
        bpy.context.scene.collection.objects.link(ob)
        still.append(ob)
    for o in [o for o in bpy.context.scene.objects if o not in still]:
        bpy.data.objects.remove(o)
    for o in still:
        o.select_set(True)
    bpy.context.view_layer.objects.active = still[0]
    bpy.ops.object.join()
    return still[0]


def _outer(me):
    parts = sorted(_pieces(me), key=len)
    _drop(me, [f for fs in parts[:-1] for f in fs])


def skin(full, name):
    """One closed skin over the person, with fewer triangles where the floor hides them."""
    me = full.data.copy()

    def close(b):
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0)
        _fan(b)

    _edit(me, close)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    _apply(ob, "REMESH", mode="VOXEL", voxel_size=VOXEL)
    # Hollows between the layers of clothing are skins of their own, inside the outer one.
    _outer(ob.data)
    # Swelling and shrinking shuts a hollow, such as a hood, whose inner wall would show through the thin skin.
    _apply(ob, "DISPLACE", strength=HOLLOW, mid_level=0)
    _apply(ob, "REMESH", mode="VOXEL", voxel_size=VOXEL)
    _outer(ob.data)
    _apply(ob, "DISPLACE", strength=-HOLLOW, mid_level=0)
    _apply(ob, "DECIMATE", ratio=min(1, 6000 / (2 * len(ob.data.polygons))), use_collapse_triangulate=True)
    under = ob.vertex_groups.new(name="under")
    for v in ob.data.vertices:
        under.add([v.index], 1.0 if v.normal.z < -0.35 else 0.5 if v.normal.z < 0 else 0.25, "REPLACE")
    _apply(ob, "DECIMATE", ratio=TRIANGLES / len(ob.data.polygons), use_collapse_triangulate=True, vertex_group="under", vertex_group_factor=1.0)
    ob.vertex_groups.clear()
    ob.data.name = name
    ob.data.set_sharp_from_angle(angle=math.radians(65))
    ob.data.materials.clear()
    ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


def recolor(full, name, change):
    """Another colour for one material, with the light and dark of its picture kept."""
    for slot in full.material_slots:
        if slot.material.name.split(".", 1)[1] != name:
            continue
        n = Existing(slot.material)
        base = next(x for x in n.t.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]
        color, middle = change
        light = n.new("RGBToBW", {"Color": base.links[0].from_socket}).outputs[0]
        # Dark cloth has highlights several times its middle tone, which would blotch a light colour.
        shade = n.math("ADD", 1.0, n.math("MULTIPLY", n.math("SUBTRACT", n.math("DIVIDE", light, middle), 1.0), 0.2))
        shade = n.math("MINIMUM", shade, 1.15)
        n.set(base, n.mix(1.0, rgb(color), n.new("CombineColor", {0: shade, 1: shade, 2: shade}).outputs[0], "MULTIPLY"))


def transfer(full, ob):
    """Bake the person's pictures onto the skin."""
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.scene.objects:
        o.select_set(o == ob)
    ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.4, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=5 / SIZE)
    bpy.ops.object.mode_set(mode="OBJECT")
    material(f"{ob.name}.person.suit", 0x808080, bevel=0)
    mat = bpy.data.materials[f"{ob.name}.person.suit"]
    ob.data.materials.append(mat)
    full.select_set(True)
    images = {}
    for key in ("color", "orm", "normal"):
        image = images[key] = bpy.data.images.new(f"{ob.name}-{key}", SIZE, SIZE, alpha=False)
        image.colorspace_settings.name = "sRGB" if key == "color" else "Non-Color"
        spot = Existing(mat).new("TexImage", image=image)
        mat.node_tree.nodes.active = spot
        lit = []
        if key != "normal":
            for m in {s.material for s in full.material_slots}:
                n = Existing(m)
                b = next(x for x in n.t.nodes if x.type == "BSDF_PRINCIPLED")
                source = b.inputs["Base Color" if key == "color" else "Roughness"]
                source = source.links[0].from_socket if source.links else tuple(source.default_value)
                if key == "orm":
                    source = next(k.from_socket for k in source.node.inputs[0].links)
                lit.append((n, _emit(n, source)))
        bpy.ops.object.bake(type="NORMAL" if key == "normal" else "EMIT", use_selected_to_active=True, cage_extrusion=0.5,
                            margin=5, use_clear=True, normal_space="TANGENT")
        for n, out in lit:
            n.t.nodes.remove(out)
            next(x for x in n.t.nodes if x.type == "OUTPUT_MATERIAL").is_active_output = True
    publish(mat, PAINT[mat.name], images)
    bpy.data.objects.remove(full)


def body(name, model, change):
    def build():
        full = person(model, POSES[name])
        for part, color in change.items():
            recolor(full, part, color)
        ob = skin(full, name)
        transfer(full, ob)
        ob.data.validate()
    return build


def entry(name, model, covers, change=None, guess=()):
    """validate.mjs hashes the library file too, so a changed person makes its bodies stale."""
    sources = sorted([f"glb/{model}.glb", *(f"source/{s}" for s in ("kit.py", "recycling_bodies.py"))])
    h = hashlib.sha256("\n".join([str(SPEC["format"]), *sorted(SPEC["slots"]), *(b for r in sorted(SPEC["rigs"]) for b in SPEC["rigs"][r])]).encode())
    for f in sources:
        data = (ROOT / f).read_bytes()
        h.update(f.encode() + b"\0" + (levels.identity(data).encode() if f.endswith(".glb") else data.replace(b"\r\n", b"\n")) + b"\0")
    return body(name, model, change or {}), {
        "kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "sources": sources, "digest": h.hexdigest(),
        "inferred": ["the underside", "the side away from the sprite", *guess],
    }


GLOVE = {"glove.grip": (0xBE8A68, 0.02)}  # The sprites show bare hands.
# 33F196 is light grey flecked with pink, in dark shoes.
PALE = {"coat.suit": (0xB9AEB8, 0.042), "silk.suit": (0xC58FBE, 0.023), "trousers.suit": (0xB4A9B2, 0.104), "hat.suit": (0x9A949A, 0.117),
        "shoe.grip": (0x2E2B2E, 0.41)}
MODELS = {name: entry(name, *rest) for name, *rest in (
    ("body-white-crouched", "civilian-male", ["33F198", "33F199"]),
    ("body-blue-crouched", "civilian-male-1", ["33F205", "33F206"]),
    ("body-teal-crouched", "civilian-male-2", ["33F207"], {"trousers.suit": (0xA3A4A2, 0.03)}),
    ("body-white-knee-up", "civilian-male", ["33F200"]),
    ("body-officer-knee-up", "police", ["33F201"], GLOVE),
    ("body-officer-arms-up", "police", ["33F204"], GLOVE),
    ("body-cultist-arms-up", "cultist", ["33F197"]),
    ("body-gangster-arms-out", "gangster-2", ["33F196"], PALE, ["who the person is"]),
)}
