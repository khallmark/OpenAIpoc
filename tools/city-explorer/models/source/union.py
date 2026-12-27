# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""uv run tools/city-explorer/models/source/union.py [path to DejaVuSerif.ttf]

Front Street headhouse, centred at (1625, 3275) in bake_toronto coordinates.
The tracks and the Bush shed beyond the concourse belong to the transport bake.
Dimensions and bays: Toronto's G2-HIA-Union-Station-65-71-Front, pp. 21-23
and heritage statement. Elevations: https://www.trha.ca/history/stations/toronto-union-station-1927/
"""

import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile

import numpy as np

STONE, ASH, CUT, TRIM, FLOOR, RUST, COPPER, GLASS, VOID, FRAME, SIGN, CORE = range(12)


def atlas(path):
    from PIL import Image, ImageDraw, ImageFont

    rng = np.random.default_rng(1927)
    sheet = Image.new("RGB", (2048, 1536))
    y, x = np.mgrid[:512, :512]

    def noise(w, h):
        return np.asarray(Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((512, 512), 3))

    for i, base in enumerate(
        [
            "b7a68a",
            "887860",
            "c2b49c",
            "d2c6ab",
            "625a51",
            "754834",
            "52726d",
            "3f5356",
            "241e1a",
            "413930",
            "cab99a",
            "8c7562",
        ]
    ):
        wear = noise(8, 8) * 8 + noise(40, 40) * 6 + noise(512, 512) * 7
        stain = noise(84, 4) + noise(18, 3) + noise(200, 12) * 0.35
        wear -= np.maximum(stain, 0) * (20 - y / 34)
        if i in (STONE, ASH, FLOOR, CORE):
            h = 32 if i == CORE else 64
            u = (x + y // h * h) % (2 * h)
            wear += rng.normal(0, 7, (512 // h, 512 // h))[y // h, (x + y // h % 2 * h) // (2 * h)]
            wear -= ((u < 2) | (y % h < 2)) * 34
            wear += ((u == 3) | (y % h == 3)) * 21
        if i == COPPER:
            wear += noise(12, 2) * 9 - (x % 32 < 3) * 31 + (x % 32 == 3) * 30
            wear -= (y % 128 < 2) * 27
        if i == GLASS:
            wear = 12 - y / 14 + rng.normal(0, 10, (4, 3))[y // 128, x * 3 // 512]
            wear[(x % 171 < 14) | (y % 128 < 10) | (x > 500) | (y > 505)] = -42
        if i == CORE:
            wear += noise(90, 80) * 19
        rgb = np.array(list(bytes.fromhex(base))) + wear[..., None]
        patch = Image.fromarray((rgb.clip(8, 255).astype("uint8") // 4) * 4)
        if i == SIGN:
            label = Image.new("L", (2100, 180))
            draw = ImageDraw.Draw(label)
            font = sys.argv[1] if len(sys.argv) > 1 else "DejaVuSerif.ttf"
            draw.text(
                (1050, 88),
                "U N I O N   S T A T I O N",
                font=ImageFont.truetype(font, 124),
                fill=245,
                anchor="mm",
            )
            patch.paste("#392f27", (0, 0, 512, 512), label.resize((512, 512)))
        sheet.paste(patch, (i % 4 * 512, i // 4 * 512))
    sheet.save(path)


if "bpy" not in sys.modules:
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "union.png"
        atlas(png)
        subprocess.run(
            ["blender", "-b", "--factory-startup", "--python-exit-code", "1", "-P", __file__, "--", png],
            check=True,
        )
    sys.exit()

import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
material = bpy.data.materials.new("Weathered Bedford limestone and verdigris")
material.use_nodes = True
tree = material.node_tree
texture = tree.nodes.new("ShaderNodeTexImage")
texture.image = bpy.data.images.load(sys.argv[-1])
tree.links.new(texture.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"])
rng = random.Random(1927)
rand = rng.uniform
sections = {}


def section(name, *supports):
    global vertices, faces, uv
    assert name not in sections
    vertices, faces, uv = [], [], []
    sections[name] = vertices, faces, uv, supports
    return name


def face(points, paint):
    points = list(map(Vector, points))
    start = len(vertices)
    vertices.extend(points)
    faces.append(range(start, start + len(points)))
    u = (points[1] - points[0]).normalized()
    n = u.cross(points[-1] - points[0]).normalized()
    v = n.cross(u)
    if paint == STONE and (n.z < -0.1 or n.x > 0.6 or n.y > 0.6):
        paint = ASH
    if paint == TRIM and n.z < -0.1:
        paint = ASH
    coords = np.array([(p.dot(u), p.dot(v)) for p in points])
    size = np.ptp(coords, axis=0)
    scale = np.ones(2) if paint in (GLASS, SIGN) else np.clip(size / 19, 0.08, 1)
    coords = (coords - coords.min(axis=0)) / size * scale + (1 - scale) * [rng.random(), rng.random()]
    uv.extend((coords * 0.976 + 0.012 + [paint % 4, 2 - paint // 4]) / [4, 3])


def solid(bottom, top, paint, cap=None):
    face(bottom[::-1], paint)
    face(top, paint if cap is None else cap)
    for i in range(len(top)):
        face([bottom[i - 1], bottom[i], top[i], top[i - 1]], paint)


def box(x, y, z, w, d, h, paint=STONE, cap=None):
    def ring(level):
        return [(x + a * w / 2, y + b * d / 2, level) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    solid(ring(z), ring(z + h), paint, cap)


def beam(a, b, w, paint=RUST):
    axis = (Vector(b) - Vector(a)).normalized()
    u = axis.orthogonal().normalized() * (w / 2)
    v = axis.cross(u)
    offsets = [-u - v, u - v, u + v, -u + v]
    solid([Vector(a) + p for p in offsets], [Vector(b) + p for p in offsets], paint)


def shards(x, y, z, width, depth, height, count):
    # Interlocking scree apron underneath angular pieces of facing and brick core.
    for j in range(count):
        a, b = (0, 0) if not j else (rand(-0.76, 0.76), rand(-0.76, 0.76))
        r = 1 if not j else rand(0.09, 0.31)
        h = height * (1 - 0.6 * max(abs(a), abs(b)))
        angles = [i * math.pi / 3 + rand(-0.23, 0.23) for i in range(6)]

        def layer(k):
            return [
                (
                    x + width * (a + k * r * math.cos(t)),
                    y + depth * (b + k * r * math.sin(t)),
                    z if k == 1 else z + h * rand(0.6, 1.3),
                )
                for t in angles
            ]

        solid(layer(1), layer(0.46), CORE if not j else rng.choice([CORE, ASH, CUT, FLOOR]))


def cornice(x, y, z, w, d):
    for dz, extra, height, paint in [
        (0, 0.4, 0.6, ASH),
        (0.6, 1, 0.5, CUT),
        (1.1, 1.7, 0.6, TRIM),
        (1.7, 0, 2.5, STONE),
        (4.2, 0.8, 0.55, TRIM),
    ]:
        box(x, y, z + dz, w, d + extra, height, paint)


def pillar(x, y, h, radius):
    box(x, y, 2, radius * 2.45, radius * 2.45, 2.7, ASH)

    def ring(z, r, chipped=False):
        points = []
        for i in range(16):
            t = math.pi * i / 8
            size = r * radius * (rand(0.56, 0.88) if chipped and 9 <= i <= 13 else 1)
            points.append((x + size * math.cos(t), y + size * math.sin(t), z))
        return points

    last = ring(4.7, 1.12)
    for z, r in [
        (5.4, 1.12),
        (5.85, 1),
        (10, 0.97),
        (15, 0.93),
        (21, 0.87),
        (21.35, 0.98),
        (21.7, 1.14),
        (22.3, 1.14),
    ]:
        end = ring(min(z, h), r, z in (10, 15) and rng.random() < 0.38)
        if z >= h and h < 22:
            end = [(a, b, c + rand(-0.8, 0.6)) for a, b, c in end]
        solid(last, end, CUT, CORE)
        last = end
        if z >= h:
            return
    box(x, y, 22.3, radius * 2.45, radius * 2.45, 0.7, TRIM)


def portal(x, y, r, spring):
    box(x, y, 2, 2 * r, 0.45, spring - 2, VOID)
    for k in range(3):
        box(x + (k - 1) * r * 0.63, y - 0.28, 2, r * 0.55, 0.24, 6, GLASS)
    box(x, y - 0.36, 8, 2 * r, 0.8, 0.65, CUT)
    for i in range(13):
        a, b = i * math.pi / 13, (i + 1) * math.pi / 13

        def arc(t, size, offset):
            return (x + size * math.cos(t), y - offset, spring + size * math.sin(t))

        face([(x, y, spring), arc(a, r, 0), arc(b, r, 0)], VOID)

        def stone(offset):
            outer = r + (1.8 if i == 6 else 0.85)
            return [arc(a, r, offset), arc(a, outer, offset), arc(b, outer, offset), arc(b, r, offset)]

        solid(stone(-0.45), stone(0.95 if i == 6 else 0.6), CUT if i % 3 else ASH)
        if i % 2:
            beam((x, y - 0.1, spring), arc(a, r, 0.1), 0.2, FRAME)
    for side in (-1, 1):
        box(x + side * (r + 0.42), y, 2, 0.85, 1.2, spring - 2, CUT)


# The porch lintels span pairs of columns. Damaged shafts don't support a lintel.
for j in range(11):
    x = (j - 5) * 12
    base = section(f"front_steps_{j:02}")
    for k in range(5):
        box(x, -39 + k, k * 0.4, 12, 29 - 2 * k, 0.4, CUT)
    columns = []
    for i in (2 * j, 2 * j + 1):
        h = {4: 8, 5: 12, 6: 16, 17: 9}.get(i, 23)
        name = section(f"front_column_{i:02}", base)
        pillar((i - 10.5) * 6, -34, h, 1.57)
        if h == 23:
            columns.append(name)
    if j in (2, 3, 8):
        section(f"front_spall_{j}", base)
        shards(x, -38, 2, 5.6, 5.8, 3.5, 22)
        beam((x - 4, -41, 3), (x + 4, -39, 4.6), 2.2, CUT)
    if columns:
        section(f"front_frieze_{j:02}", *columns)
        box(x, -30, 23, 12, 13, 2, ASH)
        cornice(x, -30, 25, 12, 13)
        for k in range(8):
            box(x - 5.25 + 1.5 * k, -36.75, 24.4, 0.73, 0.78, 0.75, CUT)
        if 3 <= j <= 7:
            box(x, -35, 29.75, 12, 2.7, 3.9, CUT)
            box(x, -35, 33.65, 12, 3.2, 0.55, TRIM)
            u = (j - 3) / 5
            face(
                [
                    (x - 6, -36.37, 29.8),
                    (x + 6, -36.37, 29.8),
                    (x + 6, -36.37, 33.6),
                    (x - 6, -36.37, 33.6),
                ],
                SIGN,
            )
            uv[-4:] = [
                ((2.012 + 0.976 * t) / 4, (0.012 + 0.976 * v) / 3)
                for t, v in [(u, 0), (u + 0.2, 0), (u + 0.2, 1), (u, 1)]
            ]


def hip(x, y, z, w, d, rise, inset):
    def rim(a, b, level):
        return [(x + i * a, y + j * b, level) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    solid(rim(w / 2, d / 2, z), rim(w / 2 - inset, 1, z + rise), COPPER)


# Open office shells: real cross walls, joists, floor edges and window reveals.
for side, street in [(-1, "york"), (1, "bay")]:
    for j in range(7):
        x = side * (73 + 14 * j)
        name = f"{street}_offices_{j}"
        base = section(name)
        box(x, -5, 0, 14, 54, 2, ASH, FLOOR)
        ruined = (side, j) in [(-1, 4), (1, 1), (1, 2)]
        if ruined:
            shards(x, -30, 0, 6.7, 10, 6, 35)
            shards(x, -8, 2, 6.6, 15, 8, 24)
            for dx in [-5, 4]:
                beam((x + dx, -30, 2), (x + dx + rand(-1, 1), -28, rand(12, 23)), 0.7)
                beam((x + dx, -30, 4), (x - dx, -5, 10), 1.1)
            box(x, 19, 2, 14, 6, rand(10, 19), CORE)
            # Remnants of the jamb and jagged, sagging floor plates. Each
            # remaining slab runs into its own masonry, not the next bay.
            edge = -1 if j == 1 else 1
            for k in range(9):
                width = rand(2, 4) if k > 5 else rand(4, 6)
                box(x + edge * (7 - width / 2), -31, 2 + k * 2.1, width, 2.3, 2.1, STONE, CORE)
            for k in range(6):
                box(x + edge * 6, -26 + k * 8, 2, 2, 8, rand(18, 23), CORE)
            for z in (11, 19):
                for k in range(6):
                    y = -30 + k * 7.5

                    def lip(t):
                        return (x + edge * 6, y + t, z)

                    def fracture(t):
                        return (x - edge * rand(-2, 6), y + t, z - rand(1, 7))

                    top = [lip(0), lip(7.5), fracture(7.5), fracture(0)][::edge]
                    solid([(a, b, c - 0.68) for a, b, c in top], top, CORE, FLOOR)
            continue
        for dx in (-6.45, 6.45):
            box(x + dx, -5, 2, 1.1, 54, 23, CORE)
        box(x, 21, 2, 14, 2, 23, ASH)
        for level, (z, h) in enumerate([(2, 7), (11, 5.8), (19, 4.4)]):
            box(x, -5, z, 14, 54, 0.72, ASH, FLOOR)
            for dx in (-3.5, 3.5):
                for sign in (-1, 1):
                    box(x + dx + sign * 2.54, -31, z, 1.92, 2, h + 1, STONE)
                box(x + dx, -32, z, 3.3, 1.1, 1, CUT)
                if rng.random() > 0.23:
                    box(x + dx, -30.7, z + 1, 3.2, 0.32, h, GLASS)
                else:
                    beam((x + dx, -31, z + 1), (x + dx, -31, z + h + 1), 0.15, FRAME)
            box(x, -31, z + h + 1, 14, 2, 1 if level == 0 else 1.2, STONE)
        section(name + "_roof", base)
        box(x, -5, 25, 14, 54, 1, ASH, FLOOR)
        cornice(x, -31, 25, 14, 2.5)
        for k in range(3):
            box(x, -22 + k * 16, 26, 12.8, 15.8, 0.34, FLOOR)
        if j % 3 == 0:
            box(x, 6, 26, 6, 11, 1.5, ASH)
            hip(x, 6, 27.5, 6, 11, 1.7, 1.2)
        if (side, j) in [(-1, 3), (-1, 5), (1, 0), (1, 3)]:
            shards(x + rand(-2, 2), rand(-18, -8), 26.2, 5, rand(5, 10), rand(1, 3), 16)
    x = side * 178
    base = section(street + "_pavilion")
    box(x, -6, 0, 28, 58, 2, ASH)
    box(x, -33, 2, 28, 3, 25)
    box(x, 21, 2, 28, 3, 25, ASH)
    for sign in (-1, 1):
        box(x + 13 * sign, -6, 2, 2, 54, 25)
        pillar(x + 10.5 * sign, -35, 23, 1.16)
        box(x + 10.5 * sign, -34, 23, 3.3, 4, 4, CUT)
    for k in range(8):
        for z in [3, 12, 20]:
            box(x + side * 14, -29 + k * 6.6, z, 0.42, 3.3, 6 if z == 3 else 4.7, GLASS)
    portal(x, -34.85, 5.2, 11.8)
    for k in range(5):
        box(x + (k - 2) * 3.6, -34.6, 19, 2.6, 0.48, 4, GLASS)
    section(street + "_pavilion_roof", base)
    box(x, -6, 27, 28, 58, 1.2, ASH)
    cornice(x, -34, 27, 28, 3)
    hip(x, -6, 28.2, 27.5, 56, 4.6, 8)
    section(street + "_moat")
    for k in range(7):
        box(side * (73 + 14 * k), -40, 0, 14, 16, 0.3, FLOOR)
    box(side * 115, -48, 0, 98, 1.8, 2.4, ASH)
    box(side * 115, -48, 2.4, 98, 2.2, 0.5, TRIM)
    for dx in (66, 164):
        box(side * dx, -40, 0, 1.8, 17, 2.5, STONE)


# Hipped Great Hall, divided across its ridge. The east breach exposes the
# steel web behind the copper and the warm inner masonry of the attic.
for j in range(11):
    x = (j - 5) * 12
    base = section(f"hall_lobby_{j:02}")
    box(x, -1, 0, 12, 48, 2, ASH, FLOOR)
    box(x, 21, 2, 12, 4, 24, ASH)
    box(x, -23, 2, 12, 4, 24, ASH)
    portal(x, -25.35, 4.1, 14.5)
    if j in (3, 7, 8):
        shards(x, 1, 2, 5, 14, 5, 18)
    if j in (0, 10):
        box(x * 1.075, -1, 2, 3, 44, 24, STONE)
    for dx in (-5.5, 5.5):
        box(x + dx, 18, 2, 1, 2, 24, CUT)
    attic = section(f"hall_attic_{j:02}", base)

    def vault(i):
        t = math.pi * i / 12
        return (x, -1 + 20 * math.cos(t), 26 + 16 * math.sin(t))

    for i in range(12):
        beam(vault(i), vault(i + 1), 1.25, ASH)
    if j in (0, 10):
        box(x * 1.075, -1, 26, 3, 44, 18, STONE)
    for y in (-23, 21):
        box(x, y, 26, 12, 4, 9, STONE)
        box(x, y, 35, 12, 4.5, 0.65, TRIM)
        box(x, y, 35.65, 12, 4, 5.35, STONE)
        box(x, y, 41, 12, 4.8, 0.85, CUT)
        box(x, y, 41.85, 12, 4, 1.5, ASH)
        box(x, y, 43.35, 12, 4.6, 0.65, TRIM)
        for dx in (-3.6, 0, 3.6):
            box(x + dx, y + (2 if y > 0 else -2), 36, 3, 0.3, 4, GLASS)
    section(f"hall_truss_{j:02}", attic)
    rise = min(8, (66 - abs(x)) / 2)
    beam((x, -24, 44), (x, 22, 44), 0.64, FRAME)
    for sign in (-1, 1):
        beam((x, -1 + sign * 23, 44), (x, -1, 44 + rise), 0.69)
        for k in range(4):
            beam(
                (x, -1 + sign * k * 5.75, 44 + rise * (1 - k / 4)),
                (x, -1 + sign * (k + 1) * 5.75, 44),
                0.38,
            )
        beam(
            (x - 6, -1 + sign * 11, 44 + rise * 0.5),
            (x + 6, -1 + sign * 11, 44 + rise * 0.5),
            0.42,
            FRAME,
        )
    if j in (0, 10):
        s = 1 if x > 0 else -1

        def end(z):
            return [(s * 66, -25, z), (s * 66, 23, z), (s * 54, -1, z + 8)][::s]

        solid(end(43.6), end(44.25), COPPER)
    for sign in (-1, 1):
        if (j, sign) in [(7, -1), (8, -1), (8, 1), (3, 1)]:
            # Torn standing seams still fastened at the eaves.
            for k in range(6):
                a = x - 6 + k * 2

                def sheet_edge(dx, length):
                    return (a + dx, -1 + sign * (24 - length), 44 + length / 3)

                top = [
                    sheet_edge(0, 0),
                    sheet_edge(2, 0),
                    sheet_edge(2, rand(1, 10)),
                    sheet_edge(0, rand(1, 8)),
                ][::-sign]
                solid([(u, v, w - 0.35) for u, v, w in top], top, COPPER)
            continue

        def slope(z):
            a, b = x - 6, x + 6
            return [
                (a, -1 + sign * 24, z),
                (b, -1 + sign * 24, z),
                (min(54, b), -1, z + 8),
                (max(-54, a), -1, z + 8),
            ][::-sign]

        if j in (0, 10):
            solid(
                slope(43.65)[:3] if sign < 0 else slope(43.65)[1:],
                slope(44.25)[:3] if sign < 0 else slope(44.25)[1:],
                COPPER,
            )
        else:
            solid(slope(43.65), slope(44.25), COPPER)
    if j not in (0, 8, 10):
        beam((x - 6, -1, 52.2), (x + 6, -1, 52.2), 0.74, FRAME)


# Sawtooth approach roofs end short of the first rail. Keep the steel
# skeleton in the open spans rather than hanging sheets over missing walls.
for j in range(16):
    x = (j - 7.5) * 24
    base = section(f"concourse_frame_{j:02}")
    box(x, 33, 0, 24, 22, 1, FLOOR)
    for dx in (-11, 11):
        for y in (24, 42):
            box(x + dx, y, 1, 1.1, 1.1, 14, FRAME)
        beam((x + dx, 24, 15), (x + dx, 42, 15), 0.8)
    for y in (24, 42):
        beam((x - 12, y, 15), (x + 12, y, 15), 0.85)
        for k in range(6):
            beam((x - 12 + 4 * k, y, 15 + 2 * (k % 2)), (x - 8 + 4 * k, y, 17 - 2 * (k % 2)), 0.38)
        beam((x - 12, y, 17), (x + 12, y, 17), 0.55, FRAME)
    if j in (2, 3, 9, 13):
        shards(x, 33, 1, 10, 8, 4, 24)
    else:
        section(f"concourse_roof_{j:02}", base)
        hip(x, 33, 17, 24, 21, 2.6, 1)
        box(x, 33, 19.6, 22, 2, 0.65, GLASS)

for name, (verts, polys, texcoords, supports) in sections.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], polys)
    mesh.uv_layers.new().data.foreach_set("uv", np.asarray(texcoords, dtype="f").ravel())
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj["supports"] = list(supports)

out = Path(__file__).resolve().parents[1] / "toronto/union.glb"
bpy.ops.export_scene.gltf(
    filepath=str(out), export_yup=False, export_extras=True, export_animations=False
)
