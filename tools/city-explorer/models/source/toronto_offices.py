"""Blender 5 with Pillow: blender -b -t 2 --python-exit-code 1 -P toronto_offices.py

Local TOR2 coordinates, Z up. The survey supplies the steps in plan and height;
the street elevations follow Allied's 80-82 Spadina and 420 Wellington photos,
TSA's King Portland Centre plates 5/6 and HPA's 8 Spadina photographs.
The rear bays, mechanical equipment and loss of glazing are inferred.
"""

import json
import math
import random
import struct
import tempfile
from pathlib import Path

import bpy
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "toronto"
BRICK, STONE, STEEL, TAR, SASH, ARCH, LOFT, SHOP, GLASS, BLUE, VOID, VENT, DOOR, PANEL, SCAR, SOOT = range(16)


def atlas(path):
    rng = random.Random(420)
    noise = np.random.default_rng(80)
    sheet = Image.new("RGB", (1024, 1024))
    for i in range(16):
        tile = Image.new("RGB", (256, 256), (143, 78, 56))
        d = ImageDraw.Draw(tile)
        if i in (BRICK, SASH, ARCH, LOFT, DOOR, SCAR):
            d.rectangle((0, 0, 255, 255), (140, 106, 84))
            for y in range(0, 256, 8):
                for x in range(-12 if y % 16 else 0, 256, 24):
                    c = rng.randrange(-19, 19)
                    d.rectangle((x, y, x + 22, y + 6), (144 + c, 75 + c, 51 + c))
        else:
            base = {STONE: "#b5a48b", STEEL: "#43454a", TAR: "#625e55", VENT: "#373636", SOOT: "#2c2925"}
            d.rectangle((0, 0, 255, 255), base.get(i, "#20272c"))
        if i == VENT:
            for y in range(0, 256, 10):
                d.rectangle((0, y, 255, y + 3), "#898578")
        if i == TAR:
            for x in range(0, 256, 64):
                d.line((x, 0, x, 255), "#423c35", 2)
            d.line((0, 130, 255, 130), "#383632", 2)
        if i in (SASH, LOFT, ARCH, DOOR, SCAR):
            x = 26 if i in (SASH, SCAR) else 54
            d.rectangle((x - 6, 186, 262 - x, 195), "#c7ab8d")
            d.rectangle((x, 36, 256 - x, 185), "#241f1f")
            if i == ARCH:
                d.ellipse((x, 18, 256 - x, 85), "#201e1d")
                d.arc((x - 7, 10, 263 - x, 93), 180, 360, "#633325", 7)
            if i == DOOR:
                d.rectangle((x - 12, 26, 268 - x, 255), "#c6b296")
                d.rectangle((x, 36, 256 - x, 255), "#191b1a")
            cols = 6 if x == 26 else 3
            for j in range(cols):
                for k in range(4):
                    a = x + 5 + j * (246 - 2 * x) / cols
                    c = rng.randrange(32, 102) if rng.random() > (0.55 if i == SCAR else 0.15) else 14
                    d.rectangle((a, 41 + k * 36, a + (246 - 2 * x) / cols - 4, 73 + k * 36), (c, c + 6, c + 7))
            if i == SASH:
                d.line([(100, 222), (128, 206), (156, 222), (128, 238), (100, 222)], "#683a2c", 4)
        if i in (SHOP, GLASS, BLUE, VOID, PANEL):
            for j in range(4):
                c = rng.randint(85, 140) if i != SHOP else rng.randint(43, 90)
                if i == VOID and j != 2:
                    c = 12
                x = j * 64 + 2
                d.rectangle((x, 8, x + 59, 247), (c - 9, c + 8, c + 16))
                d.rectangle((x, 174, x + 59, 246), "#384453" if i != GLASS else "#596775")
                if i == PANEL:
                    d.rectangle((x, 122, x + 59, 246), "#343643")
                if i == VOID:
                    d.polygon([(x, 8), (x + 58, 8), (x + 51, 76), (x + 34, 29), (x + 21, 99)], "#778583")
            d.line((0, 173, 255, 173), "#1b2327", 4)
        if i in (VOID, SCAR):
            for x in (51, 184):
                d.line([(x, 5), (x + 26, 80), (x - 10, 114), (x + 2, 152), (x - 19, 223)], "#151718", 4)
        # Runoff collects below ledges. Leave undamaged glass smooth.
        if i not in (GLASS, BLUE, PANEL, SHOP):
            a = np.array(tile, dtype=float)
            for side, height, gain in ((16, 12, 14), (64, 3, 10), (256, 256, 6)):
                stains = Image.fromarray(noise.normal(0, gain, (height, side)).astype("f"))
                a += np.array(stains.resize(tile.size))[:, :, None]
            tile = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
        sheet.paste(tile, (i % 4 * 256, i // 4 * 256))
    sheet.resize((512, 512), Image.Resampling.LANCZOS).save(path)


def face(points, paint, coords=((0, 1), (1, 1), (1, 0), (0, 0))):
    first = len(vertices)
    vertices.extend(points)
    faces.append(range(first, first + len(points)))
    for u, v in coords:
        uv.append(((paint % 4 + 0.01 + 0.98 * u) / 4, 1 - (paint // 4 + 0.01 + 0.98 * v) / 4))


def prism(ring, z, top, paint, lid=None):
    low = [(x, y, z) for x, y in ring]
    high = [(x, y, top) for x, y in ring]
    for j in range(len(ring)):
        face([low[j - 1], low[j], high[j], high[j - 1]], paint)
    # Project each convex roof as a whole, including the rounded balcony corners.
    xs, ys = zip(*ring)
    plan = [((x - min(xs)) / (max(xs) - min(xs)), (y - min(ys)) / (max(ys) - min(ys))) for x, y in ring]
    face(low[::-1], SOOT, plan[::-1])
    face(high, paint if lid is None else lid, plan)


def box(x, y, X, Y, z, top, paint, lid=None):
    prism([(x, y), (X, y), (X, Y), (x, Y)], z, top, paint, lid)


def section(name, *below):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    layer = mesh.uv_layers.new()
    for loop in mesh.loops:
        layer.data[loop.index].uv = uv[loop.vertex_index]
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    supports[name] = list(below)
    vertices.clear()
    faces.clear()
    uv.clear()
    return name


def roof(x, y, w, h, z, parent):
    box(x, y, x + w, y + h, z, z + 4, VENT, TAR)
    for i in range(3):
        a = x + 1 + i * w / 3
        box(a, y + 1, a + w / 3 - 2, y + h - 1, z + 4, z + 4.6, STEEL, VENT)
    section(parent + " plant", parent)


def warehouse(spadina):
    # The long flank at Spadina faces south, the six-bay shopfront east.
    nx, ny, floors, w, h, pitch = (12, 6, 5, 98, 48, 8.4) if spadina else (5, 10, 3, 42, 84, 8.6)
    for i in range(2):
        for j in range(2):
            x, y = (i - 1) * w / 2, (j - 1) * h / 2
            X, Y = x + w / 2, y + h / 2
            below = []
            for f in range(floors):
                z, top = f * pitch, (f + 1) * pitch
                box(x, y, X, Y, z, z + 0.65, STONE if not spadina and f == 1 else BRICK, TAR)
                box(x + 1, y + 1, X - 1, Y - 1, z + 0.65, top, SOOT)
                for side, (a, b, c, d, n) in enumerate(
                    ((x, y, X, y, nx), (X, y, X, Y, ny), (X, Y, x, Y, nx), (x, Y, x, y, ny))
                ):
                    if (j, 1 - i, 1 - j, i)[side]:
                        continue
                    bays = n // 2 if n % 2 == 0 else 2 + i
                    dx, dy = (c - a) / bays, (d - b) / bays
                    for k in range(bays):
                        u, v = a + k * dx, b + k * dy
                        paint = SASH if spadina else LOFT
                        if spadina and side == 1 and j and k == 2 and f < 4:
                            paint = BRICK
                        elif not f and (side == 1 if spadina else side == 2):
                            paint = DOOR if (j and k == 1 if spadina else i and k == 0) else ARCH
                        elif rng.random() < 0.18:
                            paint = SCAR
                        face(
                            [(u, v, z + 0.65), (u + dx, v + dy, z + 0.65), (u + dx, v + dy, top), (u, v, top)],
                            paint,
                        )
                        r = 0.36 if spadina else 0.61
                        box(u - r, v - r, u + r, v + r, z, top, BRICK)
                below = [section(f"bay {i + 2 * j + 1} storey {f + 1}", *below)]
            box(x, y, X, Y, top, top + 1, STEEL, TAR)
            for a, b, c, d in [
                (x, y, X, y + 0.6) if not j else (x, Y - 0.6, X, Y),
                (x, y, x + 0.6, Y) if not i else (X - 0.6, y, X, Y),
            ]:
                box(a, b, c, d, top + 1, top + 2.2, BRICK, STONE)
            cap = section(below[0] + " coping", *below)
            if not i and not j:
                roof(x + 5, y + 4, 17, 10, top + 1, cap)
            if spadina and i and not j:
                box(7, -22, 10, -19, top + 1, top + 13, BRICK, SOOT)
                section("stack", cap)
    if not spadina:
        box(10, 42, 20, 43, 7, 9, STEEL)
        box(10, 42, 20, 44, 0, 0.6, STONE)
        section("entry", "bay 4 storey 1")


def curtain(bounds, z, top, paint, radius=0):
    x, y, X, Y = bounds
    ring = []
    for i, (a, b) in enumerate(
        ((X - radius, Y - radius), (x + radius, Y - radius), (x + radius, y + radius), (X - radius, y + radius))
    ):
        for k in range(5 if radius else 1):
            t = (i + k / 4) * math.pi / 2
            ring.append((a + radius * math.cos(t), b + radius * math.sin(t)))
    prism(ring, z, z + 0.6, STEEL, TAR)
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        count = max(1, round(math.hypot(a - c, b - d) / 10))
        for j in range(count):
            u, v = (c - a) / count, (d - b) / count
            p, q = a + j * u, b + j * v
            face(
                [(p, q, z + 0.6), (p + u, q + v, z + 0.6), (p + u, q + v, top), (p, q, top)],
                VOID if rng.random() < 0.12 else paint,
            )


def king():
    for label, bounds, levels in [("Portland", (-34, -55, 29, -1), 13), ("King", (-19, -1, 26, 63), 11)]:
        x, y, X, Y = bounds
        below = []
        for f in range(levels):
            z, top = f * 7.3, (f + 1) * 7.3
            if f < 2:
                plan = (x + 4, y + 2, X - 4, Y - 6)
            elif f < 5:
                plan = bounds
                for a in range(x, X + 1, 9):
                    for b in (y, Y):
                        box(a - 0.55, b - 0.5, a + 0.55, b + 0.5, z, top, BRICK)
                for b in range(y + 9, Y, 9):
                    for a in (x, X):
                        box(a - 0.55, b - 0.5, a + 0.55, b + 0.5, z, top, BRICK)
                if f == 2:
                    box(x - 0.5, y - 0.5, X + 0.5, Y + 0.5, z, z + 2, BRICK, STONE)
                if f == 4:
                    box(x - 0.5, y - 0.5, X + 0.5, Y + 0.5, top - 0.85, top, BRICK, TAR)
            else:
                plan = (x, y, X, Y) if label == "Portland" else (x + 1, y, X, Y - (12 if f < 10 else 25))
                if f == 9 and label == "King":
                    box(x + 2, Y - 26, X - 1, Y - 13, top - 0.5, top, STEEL, TAR)
            curtain(plan, z, top, SHOP if f < 2 else PANEL if f < 5 else GLASS, 4 if f >= 5 else 0)
            below = [section(f"{label} floor {f + 1}", *below)]
        prism_plan = [(x + 1, y + 1), (X - 1, y + 1), (X - 1, plan[3] - 1), (x + 1, plan[3] - 1)]
        prism(prism_plan, top, top + 1, STEEL, TAR)
        cap = section(label + " terrace", *below)
        roof(x + 18, y + 13, 25, 17, top + 1, cap)


def well():
    # Each front/rear pair carries the next floor. The ornamental crosses are
    # cladding, never a structural path between the three stepped wings.
    for label, x, X, y, Y, floors in [
        ("west", -44, -8, -39, 64, 36),
        ("middle", -8, 23, -49, 54, 26),
        ("east", 23, 44, -55, 39, 18),
    ]:
        below = []
        for f in range(floors):
            z, top = f * 7.8, (f + 1) * 7.8
            pair = []
            for end, a, b in [("north", y, 0), ("south", 0, Y)]:
                curtain((x, a, X, b), z, top, SHOP if f < 3 else BLUE)
                edge = a if a else b
                if f < 5:
                    for k in range(x + 1, X, 4):
                        box(k, edge - 0.4, k + 0.65, edge + 0.4, z, top, BRICK if f > 2 else STEEL)
                for u in (x, X - 1):
                    box(u, edge - 0.6, u + 1, edge + 0.6, z, top, STONE)
                if f >= 5:
                    # Divide each diagonal where it crosses a floor slab.
                    for l, r in ((x, X), (X, x)):
                        u = l + (r - l) * ((f - 5) % 5) / 5
                        v = u + (r - l) / 5
                        e = edge + math.copysign(0.8, edge)
                        face(
                            [(u - 0.85, e, z), (u + 0.85, e, z), (v + 0.85, e, top), (v - 0.85, e, top)], STONE
                        )
                pair.append(section(f"{label} {end} {f + 1}", *below))
            below = pair
        box(x, y, X, Y, top, top + 1, STEEL, TAR)
        for a, b, c, d in [(x, y, X, y + 1), (x, Y - 1, X, Y), (x, y, x + 1, Y), (X - 1, y, X, Y)]:
            box(a, b, c, d, top + 1, top + 4, BLUE, STEEL)
        cap = section(label + " crown", *below)
        roof(x + 2, y + 12, X - x - 4, 28, top + 1, cap)
    for f in range(36):
        ring = [
            (-18 + 6 * math.cos(i * math.pi / 10), -45 + 11 * math.sin(i * math.pi / 10)) for i in range(20)
        ]
        prism(ring, f * 7.8, f * 7.8 + 2, STEEL)
        prism(ring, f * 7.8 + 2, (f + 1) * 7.8, STONE)
        section(f"service drum {f + 1}", f"west north {f + 1}")


def export(name):
    path = OUT / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_yup=False, export_normals=False, export_animations=False
    )
    # Blender ID properties cannot round-trip empty arrays of strings.
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    for node in doc["nodes"]:
        node["extras"] = {"supports": supports[node["name"]]}
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    path.write_bytes(
        raw[:8]
        + struct.pack("<II", len(raw) + len(header) - size, len(header))
        + b"JSON"
        + header
        + raw[20 + size :]
    )


bpy.ops.wm.read_factory_settings(use_empty=True)
vertices, faces, uv = [], [], []
material = bpy.data.materials.new("Toronto weathering")
material.use_nodes = True
material.use_backface_culling = False
with tempfile.TemporaryDirectory() as folder:
    file = Path(folder) / "facades.png"
    atlas(file)
    tree = material.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(file))
    tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    for name, build in [
        ("spadina-80", lambda: warehouse(True)),
        ("wellington-420", lambda: warehouse(False)),
        ("king-portland", king),
        ("the-well", well),
    ]:
        rng = random.Random(name)
        supports = {}
        build()
        export(name)
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()
