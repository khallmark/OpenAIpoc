"""Render people for review.

blender --background --factory-startup --python-exit-code 1 --python studio.py -- DATA WORK OUT.png [option=value] id ...

DATA is mpfb2's src/mpfb/data. WORK holds the pictures from
`python people.py WORK`. Options: view=face|bust|body|game, turn=degrees, size=WxH of
one person, samples=N, hair=0."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.dont_write_bytecode = True

import bpy
import numpy as np
from mathutils import Vector

import hair
import make
from people import PEOPLE, SKIN
from shape import STAND, Base

data, work, out, *rest = sys.argv[sys.argv.index("--") + 1 :]
opts = dict(a.split("=") for a in rest if "=" in a)
ids = [a for a in rest if "=" not in a] or list(PEOPLE)
view, turn = opts.get("view", "face"), math.radians(float(opts.get("turn", 0)))
w, h = map(int, opts.get("size", "480x600").split("x"))
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
base = Base(data)
sc = bpy.context.scene
GAP = 30.0
PIXELS = 2**0.5 * 1.39 * 26.1 / 17.6  # Original sprite pixels to a decimetre; see ../compare.py.
heads = []
for k, name in enumerate(ids):
    before = set(bpy.data.objects)
    p = PEOPLE[name]
    points = base.shape(p["sex"], parts=p["parts"], **p["body"])
    if opts.get("pose", "1") == "1":
        points = base.pose(points, STAND)
    pieces = make.straps(base)[p["sex"]]
    hidden = make.covered(base, pieces)
    keep = [f for f in base.faces_of("body") if f not in hidden]
    used = np.unique(np.concatenate([base.faces[f] for f in keep]))
    at = np.full(len(points), -1)
    at[used] = np.arange(len(used))
    styled = opts.get("hair", "1") == "1" and "hair" in p
    under = np.array([(hair.smooth(0.0, 0.09, hair.scalp(r, p["hair"].get("recede", 0) if styled else 0)) if r[1] > 6.3 else 0, 0, 0) for r in base.rest[used]])
    make.add(name, points[used], [at[base.faces[f]] for f in keep], make.skin(name, SKIN[p["skin"]], f"{work}/{name}", f"{work}/relief", p.get("cut", 0.5), p["hair"]["color"][0] if styled else None), {"rest": base.rest[used], "scalp": under, "facing": base.normals[used]})
    for s in "lr":
        make.eye(base, points, s, make.eyeball(f"{name} eye", *p["iris"]))
    lash = make.Nodes("lash").surface(base_color=make.srgb(p["look"].get("ink", 0x1B1412)), roughness=0.5)
    make.lashes(base, points, lash, long=p.get("lash", 1.0))
    for i, fields in enumerate(pieces):
        make.garment(f"{name} base {i}", base, points, fields, make.cloth(f"{name} base", *p.get("base", (0x3B4450, 0x8C97A4))))
    if styled:
        hair.grow(base, points, p["hair"], name)
        if "beard" in p:
            hair.grow(base, points, p["beard"], name + " beard")
    root = bpy.data.objects.new(name + " root", None)
    sc.collection.objects.link(root)
    for o in set(bpy.data.objects) - before - {root}:
        o.parent = root
    root.rotation_euler.z = turn
    root.location.x = GAP * k
    eyes = points[np.r_[base.groups["helper-l-eye"], base.groups["helper-r-eye"]]].mean(0)
    heads.append((eyes, points[used, 1].max()))
    print(f"PERSON {name}: {points[used, 1].max() * 10:.0f} cm, {len(keep)} faces before smoothing")


def light(at, aim, size, watts, color=(1, 1, 1)):
    l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    l.data.size, l.data.energy, l.data.color = size, watts, color
    l.location = at
    l.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(l)


wall = make.Nodes("backdrop").surface(base_color=make.srgb(0x7A828C), roughness=1.0)
sc.world = sc.world or bpy.data.worlds.new("w")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.40, 0.39, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
sc.render.engine = "CYCLES"
sc.cycles.samples = int(opts.get("samples", 40))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.use_persistent_data = True
cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_fit = "VERTICAL"
files = []
for k, (name, (eyes, top)) in enumerate(zip(ids, heads)):
    x = GAP * k
    for o in [o for o in bpy.data.objects if o.name.startswith(("light", "wall"))]:
        bpy.data.objects.remove(o)
    if view == "face":
        aim, far, lens, s = Vector((x, 0, eyes[1] - 0.18)), 14.0, 105, 1.0
    elif view == "bust":
        aim, far, lens, s = Vector((x, 0, top - 3.1)), 30.0, 96, 2.0
    else:
        aim, far, lens, s = Vector((x, 0, top * 0.5)), 75.0, 88, 5.0
    if view == "game":  # The original's angle and scale: 40 by 56 sprite pixels.
        aim, far, s = Vector((x, 0, 8.6)), 75.0, 5.0
        cam.data.type, cam.data.ortho_scale = "ORTHO", 56 / PIXELS
    cam.data.lens = lens
    cam.data.sensor_height = 24
    cam.location = aim + Vector((0, -far, {"face": 0.25, "bust": 0.6, "game": far * math.tan(math.radians(30))}.get(view, 5)))
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    light(aim + Vector((-3.2, -6.0, 3.4)) * s, aim, 2.6 * s, 300 * s * s, (1, 0.94, 0.87))
    light(aim + Vector((4.5, -5.0, 0.6)) * s, aim, 4.0 * s, 70 * s * s, (1, 0.95, 0.9))
    light(aim + Vector((2.6, 4.2, 3.2)) * s, aim, 2.0 * s, 260 * s * s, (0.86, 0.93, 1))
    bpy.ops.mesh.primitive_plane_add(size=GAP - 1, location=(x, 9, 9), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.name = "wall"
    bpy.context.object.data.materials.append(wall)
    if view in ("body", "game"):
        bpy.ops.mesh.primitive_plane_add(size=GAP - 1, location=(x, -5.4, 0))
        bpy.context.object.name = "wall floor"
        bpy.context.object.data.materials.append(wall)
    files.append(f"{out[:-4]}-{name}.png")
    sc.render.filepath = files[-1]
    bpy.ops.render.render(write_still=True)
sheet = []
for f in files:
    im = bpy.data.images.load(f)
    sheet.append(np.array(im.pixels[:]).reshape(h, w, 4))
sheet = np.concatenate(sheet, 1)
im = bpy.data.images.new("sheet", sheet.shape[1], h)
im.pixels = sheet.ravel()
im.filepath_raw, im.file_format = out, "PNG"
im.save()
