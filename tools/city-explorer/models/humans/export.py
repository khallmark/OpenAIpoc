"""Write people in fitted armour as game models, and the shared clips solved
for their skeletons, into `glb/`.

blender --background --factory-startup --python-exit-code 1 --python export.py -- DATA WORK [person.suit or person.clips ...]

Each person gets `<person>.<suit>.glb` for every suit and `<person>.clips.glb`.
The parts of a person's three suits can be swapped: their undersuits are cut
from one mesh."""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "source")]
sys.dont_write_bytecode = True

import bpy
import numpy as np

import fitting
import floor_parts
import humanoid_clips as clips
import kit
import refit
from fit import fitted
from level_parts import levels
from moves import Moves
from people import PEOPLE
from shape import Base

SUITS = ("megapol", "marsec", "xcom-disruptor")
# The parts of any mix of suits take up to 16,157 of a person's 20,000 triangles.
CLOTH, SIZE = 3800, 512
PARTS = ("body", "legs", "left_arm", "right_arm")
ARMS = [[f"{b}_{s}" for b in ("upperarm", "forearm", "hand")] for s in "lr"]


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def active(*objects):
    for o in bpy.context.scene.objects:
        o.select_set(o in objects)
    bpy.context.view_layer.objects.active = objects[0]


def thin(o):
    """Fewer triangles, but none lost along the seams between parts, where the
    sections of two suits meet."""
    d = o.data
    part = [set() for _ in d.vertices]
    for f in d.polygons:
        for v in f.vertices:
            part[v].add(f.material_index)
    seam = {v for v, p in enumerate(part) if len(p) > 1}
    seam |= {v for e in d.edges if seam & set(e.vertices) for v in e.vertices}
    count = {}
    for f in d.polygons:
        for e in f.edge_keys:
            count[e] = count.get(e, 0) + 1
    seam |= {v for e, n in count.items() if n == 1 for v in e}
    free = o.vertex_groups.new(name="free")
    free.add([v for v in range(len(d.vertices)) if v not in seam], 1.0, "REPLACE")
    active(o)
    for _ in range(4):
        have = triangles(o)
        if have <= CLOTH:
            break
        m = o.modifiers.new("thin", "DECIMATE")
        m.ratio, m.vertex_group, m.use_collapse_triangulate = CLOTH / have, "free", True
        bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0)
        bpy.ops.object.modifier_apply(modifier=m.name)
    o.vertex_groups.remove(o.vertex_groups["free"])


def bake(o, name, around):
    """Turn the undersuit's fabric into one set of textures."""
    d = o.data
    active(o)
    d.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, area_weight=0.2)
    bpy.ops.object.mode_set(mode="OBJECT")
    scene = bpy.context.scene
    scene.cycles.samples, scene.cycles.use_denoising = 16, False
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.world.light_settings.distance = 1.2
    images, pixels = {}, {}
    used = list(d.materials)
    for key, kind in (("color", "DIFFUSE"), ("rough", "ROUGHNESS"), ("ao", "AO"), ("normal", "NORMAL")):
        im = images[key] = bpy.data.images.new(f"{name}-cloth-{key}", SIZE, SIZE, alpha=False)
        im.colorspace_settings.name = "sRGB" if key == "color" else "Non-Color"
        for m in used:
            n = m.node_tree.nodes.new("ShaderNodeTexImage")
            n.image, n.name = im, "target"
            m.node_tree.nodes.active = n
        for other in around:
            other.hide_render = key != "ao"
        bpy.ops.object.bake(type=kind, margin=6, use_clear=True, **({"pass_filter": {"COLOR"}} if key == "color" else {}))
        for m in used:
            m.node_tree.nodes.remove(m.node_tree.nodes["target"])
        pixels[key] = np.array(im.pixels[:]).reshape(-1, 4)
    orm = images["orm"] = bpy.data.images.new(f"{name}-cloth-orm", SIZE, SIZE, alpha=False)
    orm.colorspace_settings.name = "Non-Color"
    # Plates slide over the cloth, so their shade is kept light.
    both = np.stack([0.45 + 0.55 * pixels["ao"][:, 0], pixels["rough"][:, 0], 0 * pixels["ao"][:, 0], 1 + 0 * pixels["ao"][:, 0]], 1)
    orm.pixels = both.astype("f4").ravel()
    for im in images.values():
        im.pack()
    mat = bpy.data.materials.new(f"{name}.cloth.suit")
    mat.use_nodes = True
    kit.publish(mat, {"glow": 0, "alpha": 1}, images)
    slots = np.empty(len(d.polygons), "i4")
    d.polygons.foreach_get("material_index", slots)
    d.materials.clear()
    d.materials.append(mat)
    d.polygons.foreach_set("material_index", np.zeros(len(slots), "i4"))
    for other in around:
        other.hide_render = False
    return slots


def section(o, slots, k):
    """One part's share of the undersuit, with the whole one's normals, so the
    seam between two parts does not show."""
    d = o.data
    normal = np.empty(3 * len(d.loops), "f4")
    d.corner_normals.foreach_get("vector", normal)
    at = np.zeros((len(d.vertices), 3))
    index = np.empty(len(d.loops), "i4")
    d.loops.foreach_get("vertex_index", index)
    at[index] = normal.reshape(-1, 3)
    copy = o.copy()
    copy.data = d.copy()
    bpy.context.scene.collection.objects.link(copy)
    copy.data.normals_split_custom_set_from_vertices(at.tolist())
    copy.data.polygons.foreach_set("select", slots != k)
    copy.data.vertices.foreach_set("select", np.zeros(len(d.vertices), bool))
    copy.data.edges.foreach_set("select", np.zeros(len(d.edges), bool))
    active(copy)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.object.mode_set(mode="OBJECT")
    copy.data.polygons.foreach_set("select", slots != k)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="FACE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return copy


def seam(o):
    """Mark where the undersuit was cut into parts, so that the closest level of
    detail leaves those corners where the next part expects them."""
    d = o.data
    cloth = {k for k, m in enumerate(d.materials) if m.name.endswith(".cloth.suit")}
    count = {}
    for f in d.polygons:
        if f.material_index in cloth:
            for e in f.edge_keys:
                count[e] = count.get(e, 0) + 1
    o.vertex_groups.new(name="seam").add(list({v for e, n in count.items() if n == 1 for v in e}), 1.0, "REPLACE")


def one_material(objects, suit, name):
    """Every part was loaded with its own copy of the suit's materials. Keep
    one, without its pictures: a viewer lends them from the suit's own file."""
    first = {}
    for o in objects:
        for slot in o.material_slots:
            key = slot.material.name
            if key.startswith(f"{suit}."):
                stem = key[len(suit) + 1 :]
                stem = stem[:-4] if stem[-4:-3] == "." and stem[-3:].isdigit() else stem
                slot.material = first.setdefault(stem, slot.material)
    for stem, m in first.items():
        m.name = f"{name}.{stem}"
        for n in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]:
            m.node_tree.nodes.remove(n)


def sockets(arm, fit):
    cut = refit.Refit(fit)
    for s, x in (("r", -1), ("l", 1)):
        at = cut.on_hand(np.array([[x * 3.98, -0.28, 11.5]]), s)[0]
        kit.socket(f"grip_{s}", at, arm, aim=(0, 0, -1), up=(0, -1, 0), bone=f"hand_{s}")
    kit.socket("back", cut.on_trunk(np.array([[0, 1.95, 18.6]]))[0], arm, aim=(0, -1, 0), bone="chest")
    kit.socket("overhead", (0, 0, fit.crown + 2.4), arm, aim=(0, -1, 0), bone="root")


def lift(arm, fit):
    """The Disruptor's long elbow fin would go deep into the floor when its
    wearer lies down, so both elbows rest higher. Only these turns are stored,
    in the suit's own file, and replace those of the wearer's clips."""
    moves = Moves(arm, fit)
    with moves.shoes():
        keep = {k: getattr(floor_parts, k) for k in ("Body", "CLIPS", "DEEP")}
        floor_parts.Body, floor_parts.DEEP = lambda _: moves.body, 0.3
        floor_parts.CLIPS = {n: (seconds, lambda t, n=n, at=at: moves.adapt(n, at(t))) for n, (seconds, at) in clips.CLIPS.items()}
        try:
            floor_parts.settle(arm, *((limb[:2], limb, floor_parts.padded) for limb in ARMS))
        finally:
            vars(floor_parts).update(keep)


def save(name, extras, sources):
    """kit.export() for a file that lives here. `sources` are paths from the
    model library's folder, and validate.mjs hashes them the same way."""
    sources = sorted(sources)
    h = hashlib.sha256("\n".join([str(kit.SPEC["format"]), *sorted(kit.SPEC["slots"]), *(b for r in sorted(kit.SPEC["rigs"]) for b in kit.SPEC["rigs"][r])]).encode())
    for f in sources:
        data = (HERE.parent / f).read_bytes()
        h.update(f.encode() + b"\0" + (data if f.endswith(".glb") else data.replace(b"\r\n", b"\n")) + b"\0")
    lifted = "wears" in extras and bool(bpy.data.actions)
    if lifted:
        extras = {**extras, "turns": sum(ARMS, [])}
    root, kit.ROOT = kit.ROOT, HERE
    try:
        kit.export(name, {**extras, "sources": sources, "digest": h.hexdigest()}, [])
    finally:
        kit.ROOT = root
    if lifted:
        floor_parts.keep(sum(ARMS, []))(HERE / "glb" / f"{name}.glb")
    slim(HERE / "glb" / f"{name}.glb")


def slim(path):
    """Store turns, skin weights and texture coordinates as whole numbers,
    which glTF allows without an extension, and leave out the bones that a clip
    does not move. A file of clips shrinks by more than half."""
    data = path.read_bytes()
    size = int.from_bytes(data[12:16], "little")
    doc, body = json.loads(data[20 : 20 + size]), data[28 + size :]
    want, still = {}, {"translation": (0, 0, 0), "rotation": (0, 0, 0, 1), "scale": (1, 1, 1)}

    def moves(a, c):
        """False for a channel that only repeats the bone's rest pose."""
        path, k = c["target"]["path"], doc["accessors"][a["samplers"][c["sampler"]]["output"]]
        start = doc["bufferViews"][k["bufferView"]].get("byteOffset", 0) + k.get("byteOffset", 0)
        rest = doc["nodes"][c["target"]["node"]].get(path, still[path])
        v = np.frombuffer(body, "<f4", k["count"] * len(rest), start).reshape(-1, len(rest))
        return np.abs(v - rest).max() > 1e-4

    for a in doc.get("animations", []):
        a["channels"] = [c for c in a["channels"] if moves(a, c)]
        used = sorted({c["sampler"] for c in a["channels"]})
        for c in a["channels"]:
            c["sampler"] = used.index(c["sampler"])
        a["samplers"] = [a["samplers"][k] for k in used]
    refs = [(s, end) for a in doc.get("animations", []) for s in a["samplers"] for end in ("input", "output")]
    refs += [(s, "inverseBindMatrices") for s in doc.get("skins", [])]
    refs += [(p["attributes"], k) for m in doc.get("meshes", []) for p in m["primitives"] for k in p["attributes"]]
    refs += [(p, "indices") for m in doc.get("meshes", []) for p in m["primitives"]]
    keep = sorted({d[k] for d, k in refs})
    for d, k in refs:
        d[k] = keep.index(d[k])
    doc["accessors"] = [doc["accessors"][k] for k in keep]
    shown = [*doc["accessors"], *(i for i in doc.get("images", []) if "bufferView" in i)]
    keep = sorted({d["bufferView"] for d in shown})
    for d in shown:
        d["bufferView"] = keep.index(d["bufferView"])
    doc["bufferViews"] = [doc["bufferViews"][k] for k in keep]
    for a in doc.get("animations", []):
        for c in a["channels"]:
            if c["target"]["path"] == "rotation":
                want[a["samplers"][c["sampler"]]["output"]] = (5122, "<i2", 32767)
    for m in doc.get("meshes", []):
        for p in m["primitives"]:
            want[p["attributes"]["WEIGHTS_0"]] = (5121, "u1", 255)
            want[p["attributes"]["TEXCOORD_0"]] = (5123, "<u2", 65535)
    out, views = bytearray(), {}
    for k, a in enumerate(doc["accessors"]):
        view = doc["bufferViews"][a["bufferView"]]
        chunk = body[view.get("byteOffset", 0) : view.get("byteOffset", 0) + view["byteLength"]]
        if k in want and a["componentType"] == 5126:
            kind, dtype, top = want[k]
            v = np.frombuffer(chunk, "<f4").reshape(a["count"], -1)
            q = np.rint(v * top)
            if kind == 5121:  # Four rounded weights must still add up to one.
                q[np.arange(len(q)), v.argmax(1)] += top - q.sum(1)
            chunk = q.clip(-top if kind == 5122 else 0, top).astype(dtype).tobytes()
            a.update(componentType=kind, normalized=True)
            a.pop("min", None), a.pop("max", None)
        views[a["bufferView"]] = chunk
    for k, view in enumerate(doc["bufferViews"]):
        chunk = views.get(k) or body[view.get("byteOffset", 0) : view.get("byteOffset", 0) + view["byteLength"]]
        view.update(byteOffset=len(out), byteLength=len(chunk))
        out += chunk + bytes(-len(chunk) % 4)
    doc["buffers"][0]["byteLength"] = len(out)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    whole = 28 + len(text) + len(out)
    path.write_bytes(b"glTF" + b"".join(n.to_bytes(4, "little") for n in (2, whole, len(text))) + b"JSON" + text + len(out).to_bytes(4, "little") + b"BIN\0" + bytes(out))


SHAPE = [f"humans/{n}.py" for n in ("shape", "people", "fit")]
CLIPS = [*SHAPE, "humans/export.py", "humans/moves.py", "humans/refit.py", "source/bodysuit_parts.py", "source/suit_parts.py", "source/kit.py", "source/humanoid_clips.py", "source/humanoid_parts.py"]
SUIT = [*SHAPE, *(f"humans/{n}.py" for n in ("make", "relief", "refit", "fitting", "export")), "source/kit.py", "source/level_parts.py", "source/bodysuit_parts.py", "source/suit_parts.py", "source/humanoid_parts.py"]
LIFT = ["humans/moves.py", "source/floor_parts.py", "source/humanoid_clips.py"]


def dressed(base, person, suit):
    kit.reset()
    name = f"{person}.{suit}"
    fit = fitted(base, PEOPLE[person])
    arm, worn, colors = fitting.dress(person, [suit] * 5, fit)
    cloth = fitting.undersuit("cloth", base, fit, arm, colors)
    thin(cloth)
    slots = bake(cloth, name, worn)
    one_material(worn, suit, name)
    for o in worn:
        part = o.name.split()[-1].split(".")[0]
        if part in PARTS:
            piece = section(cloth, slots, PARTS.index(part))
            active(o, piece)
            bpy.ops.object.join()
        o.name = o.data.name = part
        active(o)
        bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
        for a in list(o.data.attributes):
            if a.name in ("rest", "facing", "along"):
                o.data.attributes.remove(a)
        m = o.modifiers.new("faces", "TRIANGULATE")
        bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0)
        bpy.ops.object.modifier_apply(modifier=m.name)
        seam(o)
    bpy.data.objects.remove(cloth)
    levels(worn, seam="seam")
    sockets(arm, fit)  # Before lift(), which leaves the arms in a pose.
    if suit == "xcom-disruptor":
        lift(arm, fit)
    arm.name = arm.data.name = "rig"
    save(name, {"kind": "agent", "space": "ground", "status": "pilot", "rig": "humanoid", "body": person, "wears": suit}, [*SUIT, *(LIFT if suit == "xcom-disruptor" else []), f"glb/{suit}.glb"])


def moving(base, person):
    kit.reset()
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    fit = fitted(base, PEOPLE[person])
    arm = kit.rig("rig", {k: (p, tuple(h), tuple(t)) for k, (p, h, t) in fit.bones.items()})
    moves = Moves(arm, fit)
    for name, (seconds, _) in clips.CLIPS.items():
        n = round(seconds / clips.STEP)
        kit.clip(arm, name, [((k - 1) * clips.STEP, moves.solve(name, k / n)) for k in range(n + 1)])
    save(f"{person}.clips", {"kind": "clips", "space": "ground", "status": "pilot", "rig": "humanoid", "body": person}, CLIPS)


def main():
    data, work, *wanted = sys.argv[sys.argv.index("--") + 1 :]
    fitting.WORK = work
    base = Base(data)
    names = [f"{person}.{kind}" for person in PEOPLE for kind in ("clips", *SUITS)]
    if missing := set(wanted) - set(names):
        raise SystemExit(f"Unknown models: {sorted(missing)}")
    for name in wanted or names:
        person, kind = name.split(".")
        moving(base, person) if kind == "clips" else dressed(base, person, kind)


if __name__ == "__main__":
    main()
