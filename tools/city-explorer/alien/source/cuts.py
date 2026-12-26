"""What the Alien Dimension is made of inside, for the cuts that damage opens.

    blender --background --factory-startup --python-exit-code 1 --python alien/source/cuts.py

Writes alien/models/cuts.glb: one flat sample for each kind of inside. No map places them. The bake
puts their paint into the scene, and the live game paints the hit shapes with it, see
alienVertex in tools/bake_viewer_shaders.mjs. All paint is made here; no original art is read.

A point of the map finds its paint as in the original's view from above: across by x - y, down by
(x + y) / 2 - z. All directions share this one picture, so it runs on across cells and round corners.
It repeats every 128 units across and 64 down. A cell starts at one of four places in each direction
and covers 64 by 48 units from there. Each sample runs on that far, so that no cell has to wrap, and
has a margin for the smaller sizes of the picture.
"""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent.parent / "models/cuts.glb"
DENSITY = 2  # texels per map unit
W, H = 128 * DENSITY, 64 * DENSITY  # one repeat
MARGIN = 4 * DENSITY
WIDE, TALL = (96 + 64) * DENSITY + 2 * MARGIN, (48 + 48) * DENSITY + 2 * MARGIN  # one sample
rng = np.random.default_rng(45)
Y, X = np.mgrid[0:H, 0:W].astype(float)


def noise(size, stretch=1.0):
    """Smooth noise that repeats, with features of about `size` texels, 0 on average and 1 strong."""
    fx, fy = np.fft.fftfreq(W) * size * stretch, np.fft.fftfreq(H) * size
    keep = np.exp(-2 * (fx[None] ** 2 + fy[:, None] ** 2))
    out = np.fft.ifft2(np.fft.fft2(rng.normal(size=(H, W))) * keep).real
    return (out - out.mean()) / out.std()


def cells(count, stretch=1.0, bend=0.0):
    """Cells round scattered points: which one each texel is in, how near its edge, and where in it."""
    points = np.zeros((0, 2))
    for _ in range(count):  # each point is the loneliest of some random ones
        found = rng.random((24, 2)) * (W, H)
        away = np.abs(found[:, None] - points[None])
        away = np.hypot(np.minimum(away[..., 0], W - away[..., 0]) / stretch, np.minimum(away[..., 1], H - away[..., 1]))
        points = np.vstack([points, found[away.min(axis=1, initial=1e9).argmax()]])
    x, y = X + bend * noise(24), Y + bend * noise(24)
    dx = (x[..., None] - points[:, 0] + W / 2) % W - W / 2
    dy = (y[..., None] - points[:, 1] + H / 2) % H - H / 2
    far = np.hypot(dx / stretch, dy)
    order = np.argsort(far, axis=-1)[..., :2]
    first, second = (np.take_along_axis(far, order[..., i : i + 1], -1)[..., 0] for i in (0, 1))
    own = order[..., 0]
    at = [np.take_along_axis(d, own[..., None], -1)[..., 0] for d in (dx, dy)]
    return own, second - first, at


def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def tissue(dark, body, pale, vein, count, stretch):
    """Bundles of wet fibre between pale skins, with a few open vessels."""
    own, edge, (dx, dy) = cells(count, stretch, 3.5)
    fibre = noise(3, 5)
    tone = 0.5 + 0.22 * fibre + rng.normal(0, 0.16, count)[own] - 0.035 * dy
    paint = mix(dark, body, tone)
    paint = mix(paint, dark, 0.75 * np.exp(-(((edge - 4) / 2.2) ** 2)))
    paint = mix(paint, pale, np.exp(-((edge / 1.9) ** 2)) * (0.72 + 0.2 * noise(10)))
    paint = mix(paint, pale, 0.5 * (noise(4, 2) > 2.1))  # wet spots
    for x, y in rng.random((9, 2)) * (W, H):
        r = np.hypot((X - x + W / 2) % W - W / 2, 1.3 * ((Y - y + H / 2) % H - H / 2)) + 0.6 * noise(8)
        size = rng.uniform(2.5, 5)
        paint = mix(paint, vein, 1.6 * np.exp(-(((r - size - 1) / 1.5) ** 2)))
        paint = mix(paint, np.multiply(dark, 0.4), size - r)
    return paint


def stone():
    """Broken blocks of basalt: slabs split into flakes, each turned another way, with few open cracks."""
    tone = np.full((H, W), 0.42)
    for count, stretch, bend, spread, lean in ((34, 1.5, 0, 0.13, 0.011), (150, 0.8, 1.5, 0.1, 0.02), (620, 1.4, 1, 0.06, 0.03)):
        own, edge, (dx, dy) = cells(count, stretch, bend)
        tilt = rng.normal(0, lean, (2, count))
        tone += rng.normal(0, spread, count)[own] + tilt[0][own] * dx + tilt[1][own] * dy
        # The upper side of an edge catches the light, the lower one is in shade.
        lip = np.exp(-((edge / 1.4) ** 2)) * np.clip(-dy / 6, -1, 1)
        tone += (0.16 if count < 600 else 0.06) * lip
        if count == 34:
            crack = np.exp(-((edge / 1.2) ** 2)) * np.clip(noise(30) + 0.6, 0, 1)
    tone += 0.045 * noise(2) + 0.05 * noise(20)
    return mix(mix((32, 34, 40), (120, 128, 142), tone), (16, 17, 21), 0.85 * crack)


# Name, material of shapes.mjs and paint. cutOf() in terrain.mjs says which tile shows which.
KINDS = [
    ("stone", "rock", stone()),
    ("flesh", "tissue", tissue((84, 20, 24), (164, 56, 50), (214, 146, 122), (196, 108, 96), 80, 1.8)),
    ("pulp", "tissue", tissue((38, 50, 14), (104, 126, 42), (178, 190, 96), (156, 84, 62), 80, 1.8)),
    ("tube", "tissue", tissue((18, 52, 48), (62, 132, 108), (170, 204, 142), (190, 172, 84), 80, 1.8)),
]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pictures = [np.pad(paint, ((MARGIN, H), (MARGIN, W), (0, 0)), "wrap")[:TALL, :WIDE] for _, _, paint in KINDS]
    sheet = np.clip(np.vstack([np.hstack(pictures[:2]), np.hstack(pictures[2:])]), 0, 255)
    h, w = sheet.shape[:2]
    image = bpy.data.images.new("cuts", w, h)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.round(sheet[::-1]) / 255
    image.pixels.foreach_set(rgba.ravel())
    image.file_format = "PNG"
    image.pack()
    looks = {}
    for i, (name, kind, _) in enumerate(KINDS):
        if kind not in looks:
            m = looks[kind] = bpy.data.materials.new(kind)
            m.use_nodes = True
            look = m.node_tree.nodes["Principled BSDF"]
            look.inputs["Roughness"].default_value = 0.95 if kind == "rock" else 0.35
            look.inputs["Metallic"].default_value = 0
            picture = m.node_tree.nodes.new("ShaderNodeTexImage")
            picture.image = image
            m.node_tree.links.new(picture.outputs["Color"], look.inputs["Base Color"])
        wide, tall = WIDE / DENSITY, TALL / DENSITY
        mesh = bpy.data.meshes.new(f"cut/{name}")
        mesh.from_pydata([(0, 0, 0), (wide, 0, 0), (wide, tall, 0), (0, tall, 0)], [], [(0, 1, 2, 3)])
        left, low = i % 2 / 2, 0.5 - i // 2 / 2
        layer = mesh.uv_layers.new(name="UVMap")
        for loop, (u, v) in enumerate(((0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5))):
            layer.data[loop].uv = (left + u, low + v)
        mesh.materials.append(looks[kind])
        thing = bpy.data.objects.new(f"cut/{name}", mesh)
        thing.location = (i % 2 * (wide + 8), -(i // 2) * (tall + 8), 0)
        bpy.context.collection.objects.link(thing)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_normals=False, export_yup=True,
                              export_animations=False, export_image_format="AUTO", export_apply=False)


if __name__ == "__main__":
    main()
