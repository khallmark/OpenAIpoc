"""Put finished suits on the bodies and render or check the fit.

blender --background --factory-startup --python-exit-code 1 --python fitting.py -- DATA OUT.png [option=value] person:suit ...

A suit is `megapol`, `marsec` or `xcom-disruptor`, or five of them joined by
"/" for body, legs, helmet, left arm and right arm. `today:suit` shows the
unfitted model, and `undersuit` shows only the cloth under the armour. Options: work=folder with the pictures from people.py, zoom=1, middle=height,
clip=name, time=0..1, turn=degrees, size=WxH of one
person, samples=N, bare=1 leaves the helmet off, view=game uses the original's
angle and scale, frames=N also saves N steps of one loop of the clip, check=1
paints the body a warning colour and counts how much shows from eight sides."""

import math
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "source"), str(HERE.parent)]
sys.dont_write_bytecode = True

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

import humanoid_clips as clips
import levels
import make
import refit
from fit import UNIT, fitted
from kit import rig
from moves import Moves
from people import PEOPLE
from shape import BODY, Base

ZOOM = 1.0
PIXELS = 2**0.5 * 1.39 * 26.1 / 17.6  # Sprite pixels to a decimetre, as in studio.py.
WORK = "/tmp/work"  # Relief pictures from people.py.
PARTS = ("body", "legs", "helmet", "left_arm", "right_arm")


def load(name):
    """The objects of one finished model, without its clips: a suit may turn
    the shared body's arms its own way, which would be wrong on another body."""
    before, clips_before = set(bpy.data.objects), set(bpy.data.actions)
    with tempfile.TemporaryDirectory() as folder:
        full = Path(folder, f"{name}.glb")  # Blender would also bring in the simpler levels.
        full.write_bytes(levels.without((HERE.parent / "glb" / full.name).read_bytes()))
        bpy.ops.import_scene.gltf(filepath=str(full))
    for a in set(bpy.data.actions) - clips_before:
        bpy.data.actions.remove(a)
    return {o.name.split(".")[0]: o for o in set(bpy.data.objects) - before}


def flatten(o):
    """Bake an object's own transform into its mesh."""
    m = o.matrix_world.copy()
    o.parent = None
    o.data.transform(m)
    o.matrix_world = Matrix()


def bind(o, arm):
    for m in list(o.modifiers):
        o.modifiers.remove(m)
    o.parent = arm
    o.modifiers.new("rig", "ARMATURE").object = arm


def dress(name, suits, fit, bare=False):
    """Build one person's armour. Returns the armature and the suit parts."""
    arm = rig(f"{name} rig", {k: (p, tuple(h), tuple(t)) for k, (p, h, t) in fit.bones.items()}) if fit else clips.skeleton()
    cut = refit.Refit(fit) if fit else None
    worn, colors = [], {}
    if suits[0] == "undersuit":
        return arm, worn, dict.fromkeys(PARTS, (0.42, 0.44, 0.5))
    for part, suit in zip(PARTS, suits):
        found = load(suit)
        o = found[part]
        flatten(o)
        if fit:
            d = o.data
            p = np.empty(3 * len(d.vertices), "f4")
            d.vertices.foreach_get("co", p)
            names = {g.index: g.name for g in o.vertex_groups}
            w = {n: np.zeros(len(d.vertices)) for n in names.values()}
            for v in d.vertices:
                for g in v.groups:
                    w[names[g.group]][v.index] = g.weight
            t = np.empty(3 * len(d.polygons), "i4")
            d.polygons.foreach_get("vertices", t)
            n = np.empty(3 * len(d.loops), "f4")
            d.corner_normals.foreach_get("vector", n)
            normals = np.zeros((len(d.vertices), 3))
            normals[t] = n.reshape(-1, 3)
            loose = np.linalg.norm(normals, axis=1) < 0.5
            normals[loose] = (0, 0, 1)
            cut.helmet = refit.HELMET.get(suit, (1.0, 0.0))
            cut.free = refit.CREASE.get(suit, 0.0)
            cut.pods = refit.PODS.get(suit, 0.0) if fit.person["sex"] == "female" else 0.0
            q, normals = cut.cut(p.reshape(-1, 3).astype(float), w, t.reshape(-1, 3), normals, refit.HELMET_DEPTH[suit] if part == "helmet" else refit.DEPTH)
            d.vertices.foreach_set("co", q.astype("f4").ravel())
            d.update()
            d.normals_split_custom_set_from_vertices(normals.tolist())
            follow(o, fit, w, refit.middle(p.reshape(-1, 3), w, t.reshape(-1, 3)))
            colors[part] = strip(o, suit, w)
        bind(o, arm)
        for k, other in found.items():
            if other is not o:
                bpy.data.objects.remove(other)
        if bare and part == "helmet":
            bpy.data.objects.remove(o)
        else:
            o.name = f"{name} {part}"
            worn.append(o)
    return arm, worn, colors


def follow(o, fit, weights, middle, size=1.7):
    """Make trunk and thigh armour move with the patch of body under it, so
    plates and undersuit bend together. Loose pieces shorter than `size` stay
    rigid, and the groin plate, a mask in `middle`, stays on the hips when a
    leg lifts. Everything else keeps the bones it was built on."""
    d, order = o.data, list(fit.bones)
    p = np.array([v.co for v in d.vertices])
    own = np.stack([weights.get(b, np.zeros(len(p))) for b in order], 1)
    own /= np.maximum(1e-9, own.sum(1))[:, None]
    ends = [k for k, b in enumerate(order) if b.split("_")[0] in ("head", "clavicle", "upperarm", "forearm", "hand", "shin", "foot")]
    tree = KDTree(len(fit.body))
    for i in fit.body:
        tree.insert(fit.points[i], int(i))
    tree.balance()
    side = own[:, [k for k, b in enumerate(order) if b.endswith("_l")]].sum(1) - own[:, [k for k, b in enumerate(order) if b.endswith("_r")]].sum(1)
    other = fit.weights[:, [k for k, b in enumerate(order) if b.split("_")[0] in ("head", "upperarm", "forearm", "hand")]].sum(1) > 0.5
    new = np.zeros_like(own)
    for i, q in enumerate(p):
        # Never the arm hanging beside a hip, nor the other leg.
        near = [(j, r) for _, j, r in tree.find_n(q, 40) if not other[j] and (abs(side[i]) < 0.5 or fit.points[j][0] * side[i] > -0.05)][:12]
        if not near:
            new[i] = own[i]
            continue
        w = np.array([1 / (r + 0.15) for _, r in near])
        new[i] = (fit.weights[[j for j, _ in near]] * w[:, None]).sum(0) / w.sum()
    # Collars and shoulder yokes above the bust stay stiff.
    bust = fit.marks["bust"]
    keep = np.maximum(np.clip(own[:, ends].sum(1) * 2, 0, 1), refit.smooth(bust + 0.4, bust + 1.4, p[:, 2]))[:, None]
    for i in middle:
        if p[i, 1].mean() < fit.bones["hips"][1][1]:
            keep[i] = 1
    new = own * keep + new * (1 - keep)
    t = np.empty(3 * len(d.polygons), "i4")
    d.polygons.foreach_get("vertices", t)
    piece = refit.pieces(p, t.reshape(-1, 3))
    for k in np.unique(piece):
        i = piece == k
        if np.ptp(p[i], 0).max() <= size:
            new[i] = new[i].mean(0)
    new /= np.maximum(1e-9, new.sum(1))[:, None]
    o.vertex_groups.clear()
    for k, b in enumerate(order):
        g = o.vertex_groups.new(name=b)
        for i in np.nonzero(new[:, k] > 0.01)[0]:
            g.add([int(i)], float(new[i, k]), "REPLACE")


def strip(o, suit, weights):
    """Take the modelled undersuit off a part, keeping gloves and boots. Returns its
    colour; `undersuit` puts a closer one on."""
    d = o.data
    names = [m.name.split(".")[1] for m in d.materials]
    cloth = names.index("suit" if "suit" in names else "dark")
    faces = [f for f in d.polygons if f.material_index == cloth]
    tex = next(n.image for n in d.materials[cloth].node_tree.nodes if n.type == "TEX_IMAGE" and "color" in n.image.name)
    w, h = tex.size
    px = np.array(tex.pixels[:]).reshape(h, w, 4)
    uv = np.array([d.uv_layers[0].data[i].uv for f in faces for i in f.loop_indices])
    seen = px[(uv[:, 1] % 1 * h).astype(int) % h, (uv[:, 0] % 1 * w).astype(int) % w, :3]
    if names[cloth] == "suit":
        ends = sum((weights[b] for b in ("hand_l", "hand_r", "foot_l", "foot_r") if b in weights), np.zeros(len(d.vertices)))
        gone = {f.index for f in faces if ends[list(f.vertices)].max() < 0.5}
        bm = bmesh.new()
        bm.from_mesh(d)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES_ONLY")
        bm.to_mesh(d)
        bm.free()
    return tuple(np.median(seen, 0))


def ribbed(name, color, person):
    """Knitted undersuit cloth. `color` is as stored in the suit's picture."""
    n = make.Nodes(name)
    wave = n.math("SINE", n.math("MULTIPLY", n.split(n.attr("along"))[0], 2 * math.pi / 0.42))
    base = tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in color)
    shade = lambda k: tuple(min(1, v * k) for v in base) + (1,)
    tint = n.mix(n.ramp(wave, -0.9, 0.5), shade(0.75), shade(1.9))
    x, y, _ = n.split(n.attr("rest"))
    where = n.new("CombineXYZ", {0: n.math("DIVIDE", n.math("SUBTRACT", x, BODY[0]), BODY[1] - BODY[0]), 1: n.math("DIVIDE", n.math("SUBTRACT", y, BODY[2]), BODY[3] - BODY[2])}).outputs[0]
    facing, height = n.split(n.attr("facing"))[2], 0.5
    for side, lo, hi in (("front", 0.05, 0.45), ("back", -0.05, -0.45)):
        im = bpy.data.images.load(f"{WORK}/relief-{side}.png", check_existing=True)
        im.colorspace_settings.name = "Non-Color"
        height = n.math("ADD", height, n.math("MULTIPLY", n.math("SUBTRACT", n.new("TexImage", {0: where}, image=im, interpolation="Cubic").outputs[0], 0.5), n.ramp(facing, lo, hi)))
    muscle = n.new("Bump", {"Strength": 1.0, "Distance": 0.55 * UNIT * person.get("cut", 0.5), "Height": height}).outputs[0]
    return n.surface(base_color=tint, roughness=0.62, normal=n.new("Bump", {"Strength": 0.35, "Distance": 0.05, "Height": wave, "Normal": muscle}).outputs[0])


def undersuit(name, base, fit, arm, colors, warn=None):
    """A second skin over the body, in five sections that meet on the same
    rings of the shared mesh on every person."""
    rest, order, p = base.rest, list(fit.bones), fit.points.copy()
    share = lambda *b: fit.weights[:, [order.index(k) for k in b]].sum(1)
    faces = [f for f in fit.faces]
    ids = np.unique(np.concatenate(faces))
    edges = np.array([(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])])
    edges = np.concatenate([edges, edges[:, ::-1]])
    count = np.maximum(1, np.bincount(edges[:, 0], minlength=len(p)))

    def normals(q):
        out = np.zeros_like(q)
        f = np.array([g if len(g) == 4 else g + g[-1:] for g in faces])
        c = np.cross(q[f[:, 2]] - q[f[:, 0]], q[f[:, 3]] - q[f[:, 1]])
        for k in range(4):
            np.add.at(out, f[:, k], c)
        return out / np.maximum(1e-9, np.linalg.norm(out, axis=1))[:, None]

    # Cloth spans the hollow between breasts, buttocks and thighs.
    near = lambda v, at, size: np.exp(-(((v - at) / size) ** 2))
    x, y, z = rest.T
    span = np.maximum(near(y, 3.75, 0.75) * near(x, 0, 1.5) * (z > 0), near(y, 0.1, 0.9) * near(x, 0, 0.75))
    span *= 1 - share("upperarm_l", "forearm_l", "hand_l", "upperarm_r", "forearm_r", "hand_r")
    for _ in range(40):
        mean = np.stack([np.bincount(edges[:, 0], p[edges[:, 1], k], len(p)) for k in range(3)], 1) / count[:, None]
        nor = normals(p)
        move = ((mean - p) * nor).sum(1)
        p += nor * (np.where(move > 0, move, 0.3 * move) * span * 0.6)[:, None]
    # Smoothing may lift cloth off the skin but never push it in.
    out = normals(fit.points)
    p = fit.points + out * np.maximum(0, ((p - fit.points) * out).sum(1))[:, None]
    up = normals(p)
    front = np.maximum(0, -up[:, 1])
    groin = refit.ROOM["groin"][fit.person["sex"]] * 0.7 * front * near(p[:, 2], fit.marks["crotch"] + 0.7, 0.8) * near(p[:, 0], 0, 0.75)
    p += up * 0.04 + np.c_[np.zeros(len(p)), -groin, np.zeros(len(p))]
    arms = {s: share(f"upperarm_{s}", f"forearm_{s}", f"hand_{s}") for s in "lr"}
    legs = np.maximum(share("thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r"), (y < 1.15) * 1.0)
    hand, foot, head = share("hand_l", "hand_r"), share("foot_l", "foot_r"), share("head")
    ankle = fit.bones["foot_l"][1][2]
    keep, slot = [], []
    for f in faces:
        # Gloves, boots and helmet take over here.
        if hand[f].min() > 0.55 or (head[f].min() > 0.9 and y[f].min() > 6.5) or foot[f].mean() > 0.75 or p[f, 2].max() < ankle - 0.35:
            continue
        keep.append(f)
        slot.append(2 if arms["l"][f].mean() > 0.5 else 3 if arms["r"][f].mean() > 0.5 else 1 if legs[f].mean() > 0.5 else 0)
    used = np.unique(np.concatenate(keep))
    at = np.full(len(p), -1)
    at[used] = np.arange(len(used))
    d = bpy.data.meshes.new(name)
    d.from_pydata(p[used].tolist(), [], [at[f].tolist() for f in keep])
    for key, v in (("rest", rest), ("facing", base.normals), ("along", np.c_[p[:, 2], p[:, :2]])):
        d.attributes.new(key, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(v[used], "f4").ravel())
    for part in ("body", "legs", "left_arm", "right_arm"):
        d.materials.append(warn or ribbed(f"{name} {part} cloth", colors[part], fit.person))
    d.polygons.foreach_set("material_index", slot)
    d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    return weigh(name, d, used, fit, arm)


def weigh(name, d, used, fit, arm):
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    for k, bone in enumerate(fit.bones):
        g = o.vertex_groups.new(name=bone)
        for i in np.nonzero(fit.weights[used, k] > 1e-3)[0]:
            g.add([int(i)], float(fit.weights[used[i], k]), "REPLACE")
    bind(o, arm)
    return o


def body(name, fit, arm, material):
    """The body itself, on the same bones, without the hands and feet that
    gloves and boots replace."""
    ends = fit.weights[:, [list(fit.bones).index(f"{b}_{s}") for b in ("hand", "foot") for s in "lr"]].sum(1)
    faces = [f for f in fit.faces if ends[f].min() < 0.6]
    used = np.unique(np.concatenate(faces))
    at = np.full(len(fit.points), -1)
    at[used] = np.arange(len(used))
    d = bpy.data.meshes.new(name)
    d.from_pydata(fit.points[used].tolist(), [], [at[f].tolist() for f in faces])
    d.materials.append(material)
    d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    return weigh(name, d, used, fit, arm)


def pose(arm, fit, clip, time):
    """Put one person in a shared pose, solved for this skeleton."""
    out = Moves(arm, fit).solve(clip, time) if fit else clips.Body(arm).solve(clips.CLIPS[clip][1](time))
    for p in arm.pose.bones:
        rest = p.bone.matrix_local.to_3x3()
        r = out.get(p.name, ((0, 0, 0),))
        p.rotation_quaternion = (rest.inverted() @ Matrix(r[0]) @ rest).to_quaternion() if len(r) == 1 and isinstance(r[0], Matrix) else (1, 0, 0, 0)
        if p.name == "hips":
            p.location = rest.inverted() @ Vector(out["move"])
    bpy.context.view_layer.update()


def scene(w, h, samples):
    sc = bpy.context.scene
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.42, 0.44, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = samples, True, 5
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.use_persistent_data = True
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.sensor_fit, cam.data.sensor_height, cam.data.lens = "VERTICAL", 24, 88 * ZOOM
    return sc, cam


def light(at, aim, size, watts, color=(1, 1, 1)):
    l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    l.data.size, l.data.energy, l.data.color = size, watts, color
    l.location = at
    l.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(l)


def sheet(files, w, h, out):
    rows = []
    for f in files:
        im = bpy.data.images.load(str(f))
        rows.append(np.array(im.pixels[:]).reshape(h, w, 4))
    row = np.concatenate(rows, 1)
    im = bpy.data.images.new("sheet", row.shape[1], h)
    im.pixels = row.ravel()
    im.filepath_raw, im.file_format = str(out), "PNG"
    im.save()


def main():
    data, out, *rest = sys.argv[sys.argv.index("--") + 1 :]
    opts = dict(a.split("=") for a in rest if "=" in a)
    who = [a.split(":") for a in rest if "=" not in a]
    w, h = map(int, opts.get("size", "480x860").split("x"))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    global WORK, ZOOM
    WORK = opts.get("work", WORK)
    ZOOM, middle = float(opts.get("zoom", 1)), float(opts.get("middle", 13.6))
    base = Base(data)
    sc, cam = scene(w, h, int(opts.get("samples", 24)))
    check = opts.get("check") == "1"
    warn = bpy.data.materials.new("warning")
    warn.use_nodes = True
    nodes = warn.node_tree
    glow = nodes.nodes.new("ShaderNodeEmission")
    glow.inputs[0].default_value = (1, 0, 1, 1)
    nodes.links.new(glow.outputs[0], next(n for n in nodes.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    people = []
    for name, suit in who:
        suits = suit.split("/")
        suits = suits * 5 if len(suits) == 1 else suits
        fit = None if name == "today" else fitted(base, PEOPLE[name])
        arm, worn, colors = dress(name, suits, fit, opts.get("bare") == "1")
        if fit:
            print(f"FIT {name}: arms out {math.degrees(math.atan(0.18 + fit.spread)):.0f} degrees")
        if fit:
            worn.append(undersuit(f"{name} undersuit", base, fit, arm, colors))
            print(f"SIZE {name}: {sum(len(q.vertices) - 2 for o in worn for q in o.data.polygons)} triangles")
        if fit and check:
            worn.append(body(name, fit, arm, warn))
        if "clip" in opts:
            pose(arm, fit, opts["clip"], float(opts.get("time", 0)))
        people.append((name, arm, worn, fit))
    files = []
    if not check:
        wall = make.Nodes("backdrop").surface(base_color=make.srgb(0x7A828C), roughness=1.0)
        for at, turn in (((0, 14, 14), (math.pi / 2, 0, 0)), ((0, -6, 0), (0, 0, 0))):
            bpy.ops.mesh.primitive_plane_add(size=70, location=at, rotation=turn)
            bpy.context.object.data.materials.append(wall)
        aim = Vector((0, 0, 14))
        light((-24, -38, 40), aim, 22, 26000, (1, 0.96, 0.9))
        light((30, -30, 16), aim, 30, 8000)
        light((14, 12, 34), aim, 14, 14000, (0.86, 0.93, 1))
    for k, (name, arm, worn, fit) in enumerate(people):
        for _, other, theirs, _ in people:
            for o in theirs:
                o.hide_render = other is not arm
        if check:
            sc.cycles.samples, sc.cycles.use_denoising = 1, False
            shown = []
            for d in range(8):
                arm.rotation_euler.z = math.radians(45 * d)
                cam.location = (0, -110, 13.5 + 110 * math.tan(math.radians(12)))
                cam.rotation_euler = (Vector((0, 0, 13.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
                sc.render.film_transparent = True
                sc.render.filepath = f"{out[:-4]}-{k}-{d}.png"
                bpy.ops.render.render(write_still=True)
                im = np.array(bpy.data.images.load(sc.render.filepath).pixels[:]).reshape(h, w, 4)
                pink = (im[..., 0] > 0.9) & (im[..., 1] < 0.1) & (im[..., 2] > 0.9) & (im[..., 3] > 0.5)
                shown.append(100 * pink.sum() / (im[..., 3] > 0.5).sum())
                files.append(sc.render.filepath)
            print(f"SHOWS {name} {opts.get('clip', 'rest')}: " + " ".join(f"{v:.2f}" for v in shown) + " percent")
            continue
        arm.rotation_euler.z = math.radians(float(opts.get("turn", -24)))
        cam.location = (0, -108, middle + 7.4)
        cam.rotation_euler = (Vector((0, 0, middle)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        if opts.get("view") == "game":  # The original's angle and scale.
            aim = Vector((0, 0, 8.6 * UNIT))
            cam.data.type, cam.data.ortho_scale = "ORTHO", 56 / PIXELS * UNIT
            cam.location = aim + Vector((0, -108, 108 * math.tan(math.radians(30))))
            cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        for f in range(int(opts.get("frames", 0))):
            pose(arm, fit, opts["clip"], f / int(opts["frames"]))
            sc.render.filepath = f"{out[:-4]}-{k}-{f:02d}.png"
            bpy.ops.render.render(write_still=True)
        files.append(f"{out[:-4]}-{k}.png")
        sc.render.filepath = files[-1]
        bpy.ops.render.render(write_still=True)
    sheet(files, w, h, out)


if __name__ == "__main__":
    main()
