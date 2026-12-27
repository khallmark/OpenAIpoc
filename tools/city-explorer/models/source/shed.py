# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""uv run tools/city-explorer/models/source/shed.py [DejaVuSans-Bold.ttf]

Union Station rail deck. Origin (1640,3400) in bake_toronto, +Y south.
Track and platform alignments measured from the Toronto bake (OpenStreetMap
contributors, ODbL). Roof references: waltersgroupinc.com/project/union-station
and OSPE's 2016 visit to the Union Station Train Shed Project.
"""

from pathlib import Path
import random
import subprocess
import sys
import tempfile

import numpy as np

BED, PLATFORM, ROOF, RUST, GIRDER, CONCRETE, GLASS, MOSS, BRIGHT, SOOT, GRILLE, COPING = range(12)


def paint_atlas(path):
    from PIL import Image, ImageDraw, ImageFont

    rng = np.random.default_rng(1929)
    sheet = Image.new("RGB", (2048, 2048))
    y, x = np.mgrid[:512, :512]

    def noise(w, h):
        return np.asarray(Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((512, 512), 3))

    colors = [
        "625649",
        "988e77",
        "6b6860",
        "834a31",
        "403d35",
        "79736b",
        "65838a",
        "585635",
        "a59d88",
        "302c27",
        "504e46",
        "a09983",
    ]
    for i, color in enumerate(colors):
        cloud = noise(9, 9) * 10 + noise(55, 52) * 7
        grain = noise(512, 512)
        rgb = np.array(list(bytes.fromhex(color))) + (cloud + grain * 8)[..., None]
        if i == BED:
            # A 15 m length of crushed rock. Jagged stone facets, weathered
            # sleepers and tie plates are baked underneath two raised rails.
            grit = noise(220, 80)
            rgb += (grit * 19 + grain * 12 - (grit < -0.65) * 21)[..., None]
            for j in range(24):
                u = (x - (j + 0.5) * 512 / 24) + rand(-1.6, 1.6) + (y - 256) * rand(-0.012, 0.012)
                v = y - 256 + rand(-9, 9)
                limit = rand(132, 166)
                rgb[(abs(u) < 6) & (abs(v) < limit + 5)] *= 0.55
                tie = (abs(u) < 4.6) & (abs(v) < limit + grain * 2)
                wood = noise(500, 10) * 9 + cloud * 0.5 + grain * 6 + rand(-15, 15)
                rgb[tie] = [75, 51, 36] + wood[tie, None]
                rgb[tie & (u < -3)] += 32
                for offset in (-77, 77):
                    rgb[(abs(y - 256 - offset) < 19) & (abs(u) < 4.3)] *= 0.52
                    rgb[(abs(abs(y - 256 - offset) - 12) < 3) & (abs(u) < 2)] = [142, 100, 64]
            rgb[abs(abs(y - 256) - 77) < 10] *= 0.48
            rgb *= (1 - 0.45 * (abs(y - 256) / 256) ** 3)[..., None]
        elif i == PLATFORM:
            rgb[(x % 64 < 2) | (abs(y - 256) < 2)] *= 0.62
            edge = np.minimum(y, 511 - y)
            stripe = (edge > 9) & (edge < 55) & (cloud + grain * 8 > -23)
            rgb[stripe] = [208, 151, 47] + (cloud + grain * 11)[stripe, None]
            rgb[stripe & (x % 5 < 2) & (y % 10 < 4)] *= 0.72
            rgb[edge < 9] *= 1.38
        elif i in (ROOF, MOSS):
            rgb += (noise(110, 12) * 10 - 35 * (x % 32 < 2) + 19 * (x % 32 == 3))[..., None]
            rgb[(y % 128 < 3) | (x % 128 < 2)] *= 0.6
            rgb *= (0.55 + 0.45 * np.sin(y * np.pi / 512))[..., None]
            rot = noise(22, 14) + cloud / 18 + grain * 0.3
            rgb[rot > 1.25] *= [0.87, 0.93, 0.56]
            rgb[rot < -1.35] *= [1.05, 0.67, 0.45]
        elif i == GLASS:
            rgb = [107, 141, 150] + (rng.normal(0, 16, (4, 4))[y // 128, x // 128] - y / 18)[..., None]
            rgb[(x % 128 < 6) | (y % 128 < 6)] = [39, 46, 46]
            rgb[(x % 128 == 6) | (y % 128 == 6)] = [155, 163, 156]
        elif i == GRILLE:
            rgb[y % 32 < 19] *= 0.35
            rgb[y % 32 > 27] += 42
            rgb[x % 128 < 6] *= 0.55
        elif i in (GIRDER, RUST, COPING):
            rgb[cloud + grain * 3 > 10] *= [1.18, 0.79, 0.56]
            rgb[:35] *= 0.55
            rgb[-30:] *= 1.3
        sheet.paste(
            Image.fromarray((rgb.clip(5, 250).astype("uint8") // 4) * 4), (512 * (i % 4), 512 * (i // 4))
        )
    font = ImageFont.truetype(sys.argv[1] if len(sys.argv) > 1 else "DejaVuSans-Bold.ttf", 80)
    draw = ImageDraw.Draw(sheet)
    for i in range(12):
        a, b = 512 * (i % 4), 1536 + 128 * (i // 4)
        draw.rectangle((a, b, a + 511, b + 127), "#23332f")
        draw.rectangle((a + 6, b + 6, a + 505, b + 121), outline="#c6c1a6", width=3)
        draw.text((a + 256, b + 62), f"UNION  {i * 2 + 1:02}", font=font, anchor="mm", fill="#d6d3b9")
    sheet.save(path)


rand = random.Random(1929).uniform
if "bpy" not in sys.modules:
    with tempfile.TemporaryDirectory() as tmp:
        atlas = Path(tmp) / "shed.png"
        paint_atlas(atlas)
        subprocess.run(
            [
                "blender",
                "-b",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "-P",
                __file__,
                "--",
                atlas,
            ],
            check=True,
        )
    sys.exit()

import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new("Union rail deck")
mat.use_nodes = True
nodes = mat.node_tree.nodes
image = nodes.new("ShaderNodeTexImage")
image.image = bpy.data.images.load(sys.argv[-1])
mat.node_tree.links.new(image.outputs[0], nodes.get("Principled BSDF").inputs["Base Color"])
parts = {}


def section(name, *supports):
    global verts, faces, uv
    assert name not in parts
    verts, faces, uv = [], [], []
    parts[name] = verts, faces, uv, supports
    return name


def quad(a, b, c, d, paint):
    faces.append(range(len(verts), len(verts) + 4))
    verts.extend((a, b, c, d))
    w = 512
    h = 512 if paint < 12 else 128
    left = paint % 4 * w
    top = paint // 4 * h if paint < 12 else 1536 + (paint - 12) // 4 * h
    for u, v in ((4, h - 4), (w - 4, h - 4), (w - 4, 4), (4, 4)):
        uv.append(((left + u) / 2048, 1 - (top + v) / 2048))


def slab(corners, height, paint, top=None):
    lid = [(x, y, z + height) for x, y, z in corners]
    quad(*corners[::-1], GLASS if top == GLASS else SOOT)
    quad(*lid, paint if top is None else top)
    for i in range(4):
        quad(corners[i - 1], corners[i], lid[i], lid[i - 1], paint)


def strip(a, b, y, z, width, height, paint, top=None):
    slab(
        [
            (x, y(x) + dy, z)
            for x, dy in [(a, -width / 2), (b, -width / 2), (b, width / 2), (a, width / 2)]
        ],
        height,
        paint,
        top,
    )


def beam(a, b, w, paint=GIRDER):
    axis = (Vector(b) - Vector(a)).normalized()
    u = axis.orthogonal().normalized() * (w / 2)
    v = axis.cross(u)
    start, end = [[Vector(p) + d for d in (-u - v, u - v, u + v, -u + v)] for p in (a, b)]
    quad(*start[::-1], paint)
    quad(*end, paint)
    for i in range(4):
        quad(start[i - 1], start[i], end[i], end[i - 1], paint)


# Horizontal cuts follow the original quarter-unit rail joins, including
# the switch on the north side. Inside the shed use the undamaged car axes.
tracks = [
    (-316.375, -66.875, -62.9, 250.375, -58.625),
    (-315.5, -60.625, -56.3, 282, -50.625),
    (-315.625, -47.375, -42.8, 279.5, -38.875),
    (-315.625, -35.25, -30.1, 254.25, -25.875),
    (-315.625, -22.625, -17.5, 252.875, -12.875),
    (-315.75, -8.5, -3.4, 254.875, 0.75),
    (-315.75, 3.125, 9.5, 254.25, 13.875),
    (-315.875, 17.375, 22.9, 253.25, 26.875),
    (-315.875, 29.375, 34.5, 253.125, 39.375),
    (-315.875, 43.875, 49.2, 252.875, 53.125),
    (-341.125, 57.625, 63.3, 251.75, 67.375),
]
platforms = [-70.2, -50.4, -36.7, -24.1, -10.5, 3, 16.1, 28.6, 41.8, 56.2, 77.9]
cuts = [-316, -254, -192, -130, -68, -20, 28, 84, 140, 196, 252]
for row, (west, y0, mid, east, y1) in enumerate(tracks):

    def line(x):
        if x < -254:
            return y0 + (x - west) * ((mid - 254 * 0.016) - y0) / (-254 - west)
        if x > 196:
            return mid + 196 * 0.016 + (x - 196) * (y1 - mid - 196 * 0.016) / (east - 196)
        return mid + x * 0.016

    ends = [west, *cuts[1:-1], east]
    for j, (a, b) in enumerate(zip(ends, ends[1:])):
        section(f"roadbed_{row:02}_{j:02}")
        # A worn crown over a rusted web. The top is at the wheels' z=0.5.
        width = 5.7 if row < 2 else 8
        divisions = np.linspace(a, b, 4 if b - a > 70 else 3)
        for u, v in zip(divisions, divisions[1:]):
            strip(u, v, line, 0, width, 0.26, CONCRETE, BED)
            if row < 2:
                # Crop the gravel shoulders, keeping tie plates under both rails.
                uv[-20:-16] = [(s, 0.875 + (t - 0.875) * width / 8) for s, t in uv[-20:-16]]
        for side in (-1, 1):
            strip(a, b, lambda x: line(x) + side * 1.2, 0.26, 0.22, 0.24, RUST, BRIGHT)


def platform(row, x):
    return platforms[row] + x * (0.019 if row == 0 else 0.016)


def canopy(a, b, row, j):
    # Bush roof bands leave the smoke slots open. Damaged bays retain their
    # cantilever arms and a torn edge or folded deck on the platform below.
    y = lambda x: platform(row, x)
    damaged = (row, j) in {
        (1, 1),
        (2, 1),
        (3, 2),
        (4, 2),
        (5, 2),
        (7, 7),
        (8, 7),
        (9, 8),
        (6, 6),
        (2, 9),
        (8, 0),
        (3, 1),
        (4, 1),
        (6, 2),
        (7, 2),
        (8, 3),
        (5, 7),
        (6, 7),
        (8, 8),
        (3, 9),
        (0, 3),
        (1, 3),
    }
    for side in (-1, 1):
        beam((a, y(a) + side * 3.6, 12.3), (b, y(b) + side * 3.6, 12.3), 0.42, RUST)
    for i in range(4):
        x = a + i * (b - a) / 4
        end = x + (b - a) / 4
        if damaged and (i in (1, 2) or (i + row + j) % 3 == 0):
            beam((x, y(x) - 3.6, 12.3), (x, y(x) + 3.6, 12.3), 0.43, GIRDER)
            for side in (-1, 1):
                beam((x, y(x), 12.3), (x + rand(4, 10), y(x) + side * 4, rand(10.8, 12.4)), 0.38, RUST)
            continue
        tilt = rand(-1.8, -1) if damaged and i == 0 else 0
        slab(
            [
                (x, y(x) - 4.8, 12.5),
                (end, y(end) - 4.8, 12.5 + tilt),
                (end, y(end) + 4.8, 12.5),
                (x, y(x) + 4.8, 12.5),
            ],
            0.52,
            SOOT,
            MOSS if rand(0, 1) < 0.22 else ROOF,
        )
    if not damaged and (row + j) % 3:
        for x in (a, (a + b) / 2):
            end = x + (b - a) / 2
            strip(x + 2, end - 2, y, 13.02, 1.85, 0.67, GRILLE, GLASS)
            strip(x + 2, end - 2, y, 13.69, 2.2, 0.16, COPING if (j + row) % 2 else GIRDER)
            for k in range(3):
                u = x + 2 + (end - x - 4) * k / 3
                strip(u, u + 0.27, y, 13.85, 2.2, 0.11, RUST)


for row in range(len(platforms)):
    for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if row == 10 and j >= 7:
            continue  # south edge steps back at the arena
        y = lambda x: platform(row, x)
        base = section(f"platform_{row:02}_{j:02}")
        for u, v in [(a, (a + b) / 2), ((a + b) / 2, b)]:
            strip(u, v, y, 0, 4.8, 1.7, CONCRETE, PLATFORM)
        if j in (3, 6):
            # Glazed enclosures over the former freight lift shafts. Keep
            # their sides inside the yellow strips and the train clearances.
            u = (a + b) / 2
            strip(u - 5, u + 5, y, 1.7, 2.65, 1.2, CONCRETE)
            strip(u - 5, u + 5, y, 2.9, 2.58, 4.1, GLASS)
            strip(u - 5.2, u + 5.2, y, 7, 2.9, 0.42, GIRDER, COPING)
            for dx in (-5, 0, 5):
                for s in (-1, 1):
                    v = y(u + dx) + 1.29 * s
                    beam((u + dx, v, 2.8), (u + dx, v, 7), 0.21, RUST)
            for s in (-1, 1):
                strip(u + s * 4.9 - 0.2, u + s * 4.9 + 0.2, y, 1.7, 1.9, 4.4, GRILLE)
        if j in (4, 5) and row % 2:
            u = (a + b) / 2
            for s in (-1, 1):
                strip(u + 3 * s - 0.2, u + 3 * s + 0.2, y, 1.7, 1, 0.68, GIRDER)
            strip(u - 4, u + 4, y, 2.38, 1.3, 0.21, RUST)
            strip(u - 4, u + 4, y, 2.59, 0.19, 1.06, GIRDER)
        if (row, j) in {(2, 1), (4, 2), (7, 7), (9, 8)}:
            u, v = a + (b - a) * 0.31, a + (b - a) * 0.68
            strip(v - 2, v, y, 1.7, 3, 1.7, CONCRETE)
            slab(
                [(u, y(u) - 1.8, 1.7), (v, y(v) - 1.8, 3.4), (v, y(v) + 1.8, 3.4), (u, y(u) + 1.8, 1.7)],
                0.38,
                RUST,
                ROOF,
            )
        if j in (4, 5):
            continue
        frame = section(f"bush_bents_{row:02}_{j:02}", base)
        for x in (a + (b - a) * 0.25, a + (b - a) * 0.75):
            strip(x - 0.65, x + 0.65, y, 1.7, 1.3, 1.1, CONCRETE)
            beam((x, y(x), 2.8), (x, y(x), 12.4), 0.77, GIRDER)
            beam((x, y(x) - 4.6, 12.1), (x, y(x) + 4.6, 12.1), 0.55, GIRDER)
            for side in (-1, 1):
                beam((x, y(x), 8.3), (x, y(x) + side * 3.8, 12.1), 0.39, RUST)
            if row < 9 and x < (a + b) / 2:
                beam((x, y(x), 11.7), (x, platform(row + 1, x), 11.7), 0.55, RUST)
        if j in (0, 3, 6, 9):
            x = a + (b - a) * 0.25
            strip(x - 0.59, x + 0.59, y, 8.9, 4.2, 1.35, GIRDER)
            for s in (-1, 1):

                def sign(t, z):
                    return x + s * 0.61, y(x) + s * t, z

                quad(sign(-2, 9), sign(2, 9), sign(2, 10.2), sign(-2, 10.2), 12 + row)
        section(f"bush_roof_{row:02}_{j:02}", frame)
        canopy(a, b, row, j)


# The 5,000 m² glass hall interrupts both banks of low heritage decking.
# Sloping legs fork along the platforms, not into the rolling stock envelope.
for row in range(0, 11, 2):
    for j in (4, 5):
        a, b = cuts[j : j + 2]
        x = (a + b) / 2
        y = platform(row, x)
        leg = section(f"atrium_fork_{row:02}_{j}", f"platform_{row:02}_{j:02}")
        strip(x - 2, x + 2, lambda u: platform(row, u), 1.7, 2.3, 1.4, CONCRETE)
        for s in (-1, 1):
            beam((x + s, y, 3), (x + 11 * s, y, 32), 1.18, GIRDER)
            beam((x + 11 * s, y, 32), (x + 20 * s, y, 36), 0.71, COPING)
        beam((a, y, 32), (b, y, 32), 0.85, GIRDER)
        beam((a, y, 36), (b, y, 36), 0.85, COPING)
        for k in range(8):
            beam((a + k * 6, y, 32 + 4 * (k % 2)), (a + k * 6 + 6, y, 36 - 4 * (k % 2)), 0.42, RUST)
        if row in (0, 10):
            for k in range(6):
                u = a + 8 * k
                beam((u, y, 17), (u, y, 36), 0.46, GIRDER)
                if (k + j + row) % 4:
                    slab(
                        [
                            (u, y - 0.12, 18),
                            (u + 8, y - 0.12, 18),
                            (u + 8, y + 0.12, 18),
                            (u, y + 0.12, 18),
                        ],
                        14,
                        GLASS,
                    )
            beam((a, y, 17), (b, y, 17), 0.65, RUST)
        if row == 10:
            continue
        section(f"atrium_lights_{row:02}_{j}", leg, f"atrium_fork_{row + 2:02}_{j}")
        far = platform(row + 2, x)
        for k in range(7):
            u = a + 8 * k
            beam((u, y, 36), (u, far, 36), 0.52, COPING)
            if k % 3 == 0:
                beam((u, y, 32), (u, far, 32), 0.6, GIRDER)
                for i in range(6):
                    beam(
                        (u, y + i * (far - y) / 6, 32 + 4 * (i % 2)),
                        (u, y + (i + 1) * (far - y) / 6, 36 - 4 * (i % 2)),
                        0.36,
                        RUST,
                    )
            if not k:
                continue
            for r in range(3):
                v = y + (far - y) * r / 3
                end = y + (far - y) * (r + 1) / 3
                beam((u - 8, v, 36), (u, v, 36), 0.28, GIRDER)
                if (row, j) in ((4, 4), (6, 5)) and k in (2, 3, 4) or rand(0, 1) < 0.21:
                    if rand(0, 1) < 0.65:
                        slab(
                            [
                                (u - 8, v, 36),
                                (u, v, 36),
                                (u, v + rand(0.5, 4), 35.8),
                                (u - 8, v + rand(1, 6), 35.4),
                            ],
                            0.16,
                            GIRDER,
                            GLASS,
                        )
                    continue
                slab([(u - 8, v, 36), (u, v, 36), (u, end, 36), (u - 8, end, 36)], 0.18, GIRDER, GLASS)
        edge = a if j == 4 else b
        for k in range(5):
            v = y + (far - y) * k / 5
            beam((edge, v, 16), (edge, v, 36), 0.48, GIRDER)
            if rand(0, 1) > 0.32:
                strip(
                    edge - 0.12, edge + 0.12, lambda _: v + (far - y) / 10, 17, (far - y) / 5, 15, GLASS
                )
        beam((edge, y, 16), (edge, far, 16), 0.67, RUST)

for name, (points, polys, coords, supports) in parts.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], polys)
    mesh.uv_layers.new().data.foreach_set("uv", np.asarray(coords, dtype="f").ravel())
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj["supports"] = list(supports)

out = Path(__file__).resolve().parents[1] / "toronto/shed.glb"
bpy.ops.export_scene.gltf(
    filepath=str(out), export_yup=False, export_extras=True, export_animations=False
)
