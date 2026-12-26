"""The carpet and lamp plants of the Alien Dimension, map tiles 573 to 579.

    blender -b --factory-startup -P alien/source/flora.py

flora.json holds where each plant stands and how much room it has. Craft stop
at every drawn face, so all parts stay inside those volumes. Points are in the
units of the pack: 32 to a tile, y up. The paint is made here, not taken from
the game's art; only its colors were matched by eye and by average."""

import json
import math
import random
import struct
import tempfile
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
LAYOUT = json.loads((HERE / "flora.json").read_text())
OUT = HERE.parent / "models/flora-plants.glb"
RISE = math.sqrt(3 / 2)  # one unit of map height, see alien/models.mjs
TAU = 2 * math.pi
WIDE, HIGH, CARPET, CELL = 1024, 512, 240, 256
SIDES, ROUND = 5, 14

# ---------------------------------------------------------------- paint
sheet = np.zeros((HIGH, WIDE, 3))


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def noise(w, h, cells, rng, wrap=True):
    """Smooth noise from 0 to 1 that repeats across w."""
    cx, cy = cells
    grid = rng.random((cy + 1, cx))
    x, y = np.arange(w) * cx / w, np.arange(h) * cy / h
    i, j = x.astype(int), y.astype(int)
    f, g = (x - i) ** 2 * (3 - 2 * (x - i)), ((y - j) ** 2 * (3 - 2 * (y - j)))[:, None]
    row = lambda r: grid[r][:, i % cx] * (1 - f) + grid[r][:, (i + 1) % cx] * f
    return row(j) * (1 - g) + row(np.minimum(j + 1, cy)) * g


# Rusty and purple growth, in patches. The ragged tiles around a field are painted
# from the game's sprites by terrain.mjs, so the mat has to look like them.
RUST = [((176, 92, 62), 30), ((150, 62, 48), 24), ((196, 120, 92), 20), ((206, 160, 74), 11), ((170, 84, 100), 10), ((62, 58, 66), 5)]
PLUM = [((148, 66, 142), 34), ((108, 44, 108), 28), ((176, 98, 150), 14), ((168, 84, 96), 14), ((62, 62, 84), 10)]


def strand(rnd):
    """A curling runner: its stamps as (x, y, radius, height), and its color."""
    x, y, a = rnd.random() * CARPET, rnd.random() * CARPET, rnd.random() * TAU
    bend, size, length = rnd.uniform(-0.16, 0.16), rnd.uniform(4.2, 7.0), rnd.randint(10, 24)
    # Waves that fit the tile exactly decide which growth stands here.
    u, w = TAU * x / CARPET, TAU * y / CARPET
    patch = math.sin(3 * u + 2 * w + 1) + math.sin(2 * u - 4 * w + 2.5) + math.sin(5 * u + 3 * w + 4) + rnd.gauss(0, 1.1)
    kinds = RUST if patch > -0.15 else PLUM
    lift, stamps = rnd.random(), []
    for i in range(length):
        t = i / length
        stamps.append((x, y, size * (1 - 0.65 * t), lift + 0.55 * math.sin(math.pi * min(1, t * 1.15))))
        x, y, a = x + math.cos(a), y + math.sin(a), a + bend
    color = rnd.choices([c for c, _ in kinds], [n for _, n in kinds])[0]
    return stamps, np.array(color, float) * rnd.uniform(0.86, 1.14)


def carpets():
    """Four mats that share their outer pixels, so any two of them join."""
    band = 5

    def reaches(stamps):
        return any(min(p % CARPET, CARPET - p % CARPET) < r + band for x, y, r, _ in stamps for p in (x, y))

    rnd, count = random.Random(573), 1500
    rim = [s for s in (strand(rnd) for _ in range(count)) if reaches(s[0])]
    for v in range(4):
        rnd = random.Random(1000 + v)
        inner = [s for s in (strand(rnd) for _ in range(count)) if not reaches(s[0])]
        depth = np.full((CARPET, CARPET), -9.0)
        image = np.tile(np.array([44.0, 30, 42]), (CARPET, CARPET, 1))
        for stamps, color in rim + inner:
            for x, y, r, h in stamps:
                k = math.ceil(r)
                gx, gy = np.meshgrid(np.arange(math.floor(x) - k, math.floor(x) + k + 1), np.arange(math.floor(y) - k, math.floor(y) + k + 1))
                dx, dy = (gx + 0.5 - x) / r, (gy + 0.5 - y) / r
                q = dx * dx + dy * dy
                on = q < 1
                px, py = gx[on] % CARPET, gy[on] % CARPET
                z = h + 0.5 * np.sqrt(1 - q[on])
                top = z > depth[py, px]
                # Round strands, lit from the far corner of the map, dark where they sink.
                light = (0.62 + 0.42 * np.sqrt(1 - q[on]) - 0.20 * (dx + dy)[on]) * (0.62 + 0.40 * min(1.4, h))
                depth[py[top], px[top]] = z[top]
                image[py[top], px[top]] = color * light[top][:, None]
        if v == 0:  # one factor for all, or the rims would differ
            tone = np.array([129, 76, 88]) / image.mean((0, 1))
        image *= tone
        cell = np.arange(CELL) - (CELL - CARPET) // 2
        sheet[:CELL, v * CELL:(v + 1) * CELL] = image[np.ix_(cell % CARPET, cell % CARPET)]


# The baker stores the paint under every quad, 4 texels wider and higher, in rows
# of 16, 32, 64 and so on. So all quads are 12, 28 or 60 texels high, and equal
# parts of all plants share their paint.
CAP = (0, 264, 252, 84)       # 14 columns of 18: button, fringe and rim
CAP_ROWS = (84, 56, 28, 0)
GILL = (0, 356, 252, 12)
STEM = (264, 264, 100, 168)   # 5 columns of 20, 6 rows
ARM = (440, 264, 60, 56)      # 3 columns of 20, 2 rows, three tints
BLADE = (640, 264, 48, 28)    # 3 columns of 16, four tints


def put(box, image):
    x, y, w, h = box
    # Carry the border on, for the filtering of a distant view.
    pad = np.pad(image, ((3, 3), (3, 3), (0, 0)), mode="edge")
    sheet[y - 3:y + h + 3, max(0, x - 3):x + w + 3] = pad[:, 3 - min(3, x):]


def parts():
    rng = np.random.default_rng(7)
    # Heads: a yellow-green button with orange freckles, in a fringe of tentacles.
    x, y, w, h = CAP
    v = np.arange(h)[:, None] * np.ones(w)
    across = np.arange(w) + 1.6 * np.sin(v / 9)
    arm = 0.5 + 0.5 * np.cos(TAU * across / 9)
    image = mix((255, 248, 132), (228, 206, 58), np.clip(v / 30, 0, 1))
    fringe = mix((140, 44, 34), (246, 122, 44), arm ** 0.8)
    fringe = mix(fringe, (255, 226, 170), np.clip(1 - np.abs(v - 40) / 9, 0, 1) * (np.floor(across / 9) % 3 == 0) * arm)
    image = mix(image, fringe, np.clip((v - 25 - 5 * arm) / 4, 0, 1))
    image = mix(image, (112, 46, 40), np.clip((v - 66) / 18, 0, 1) * 0.7)
    image *= (0.90 + 0.20 * noise(w, h, (42, 14), rng))[..., None]
    for n in range(22):
        fx, fy, r = rng.random() * w, 9 + 16 * rng.random(), 1.6 + 1.4 * rng.random()
        d = np.hypot((np.arange(w) - fx + w / 2) % w - w / 2, (np.arange(h) - fy)[:, None])
        image = mix(image, (232, 112, 34), np.clip(1.3 - d / r, 0, 1) * 0.85)
    put(CAP, image)
    x, y, w, h = GILL
    line = 0.5 + 0.5 * np.cos(TAU * np.arange(w) / 6)
    put(GILL, mix((98, 40, 40), (198, 140, 62), line * np.linspace(1, 0.4, h)[:, None]))
    # Stems: pale under the head, pink and then purple where they leave the mat.
    x, y, w, h = STEM
    v = (np.arange(h) / h)[:, None] * np.ones(w)
    image = mix((214, 168, 60), (255, 226, 122), np.clip(v * 3.2, 0, 1))
    image = mix(image, (236, 168, 96), np.clip((v - 0.55) / 0.3, 0, 1))
    image = mix(image, (150, 74, 84), np.clip((v - 0.86) / 0.14, 0, 1))
    rib = 0.5 + 0.5 * np.cos(TAU * np.arange(w) / 10 + 1.5 * np.sin(v * 9))
    ring = np.clip(np.cos(TAU * v * 12) * 3 - 2, 0, 1)
    image *= (0.84 + 0.22 * rib)[..., None] * (0.84 + 0.32 * noise(w, h, (25, 34), rng))[..., None] * (1 - 0.22 * ring)[..., None]
    put(STEM, image)
    # Tentacles: dark red at the root, then orange, with a cream or pink tip.
    for k, (warm, tip) in enumerate((((244, 112, 40), (255, 240, 206)), ((220, 76, 40), (255, 206, 176)), ((250, 142, 52), (255, 232, 150)))):
        x, y, w, h = ARM
        v = (np.arange(h) / h)[:, None] * np.ones(w)
        image = mix(tip, warm, np.clip((v - 0.16) / 0.2, 0, 1))
        image = mix(image, (166, 52, 36), np.clip((v - 0.62) / 0.38, 0, 1))
        side = np.array([1.0, 0.9, 0.72])[np.arange(w) // 20]
        ring = 0.93 + 0.07 * np.cos(TAU * v * 7)
        image *= (ring * side)[..., None] * (0.90 + 0.20 * noise(w, h, (15, 9), rng))[..., None]
        put((x + k * 66, y, w, h), image)
    # Shoots of the mat, in its own colors.
    for k, (root, tip) in enumerate((((132, 56, 84), (206, 118, 122)), ((146, 62, 48), (222, 146, 88)),
                                     ((112, 46, 108), (176, 92, 168)), ((150, 84, 52), (222, 180, 84)))):
        x, y, w, h = BLADE
        v = (np.arange(h) / h)[:, None] * np.ones(w)
        side = np.array([1.06, 0.88, 0.70])[np.arange(w) // 16]
        put((x + k * 56, y, w, h), mix(tip, root, np.clip(v * 1.15, 0, 1)) * side[..., None] * (0.88 + 0.24 * noise(w, h, (12, 6), rng))[..., None])


def save(path):
    # The scene keeps 4 bits per channel. Rounding here shows the final colors.
    rows = (np.clip(np.round(sheet / 17), 0, 15) * 17).astype(np.uint8)
    raw = b"".join(b"\0" + r.tobytes() for r in rows)
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDE, HIGH, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- shapes
def petal(i):
    """The four corners of an old petal, the farthest from the middle last."""
    a = (i + 0.5) * TAU / 7
    x, z = 1.193 * math.cos(a), 1.193 * math.sin(a)
    corners = [(x - 0.25, 0.422, z), (x, 0.422, z - 0.25), (x + 0.25, 0.628, z), (x, 0.628, z + 0.25)]
    return sorted(corners, key=lambda p: math.hypot(p[0], p[2]))


def room():
    """The planes around a head of size 1: the old cap and its ring of petals."""
    points = [(0, 0.87, 0)]
    for y, r in ((0.743, 0.626), (0.405, 1), (0, 0.965)):
        points += [(r * math.cos(i * TAU / 7), y, r * math.sin(i * TAU / 7)) for i in range(7)]
    for i in range(7):
        points += petal(i)
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bm.normal_update()
    middle = np.mean(points, 0)
    planes = []
    for f in bm.faces:
        n, d = np.array(f.normal), float(f.normal.dot(f.verts[0].co))
        planes.append((n, d) if n @ middle <= d else (-n, -d))
    bm.free()
    return planes


ROOM = room()


def held(p):
    """Pull a point of a head back into its room, toward the middle."""
    p, c = np.array(p, float), np.array([0, 0.40, 0])
    t = min([1.0] + [(d - 0.003 - n @ c) / (n @ (p - c)) for n, d in ROOM if n @ (p - c) > 1e-9])
    return tuple(c + (p - c) * t)


class Shape:
    def __init__(self):
        self.points, self.faces, self.uvs = [], [], []

    def face(self, points, uvs):
        start = len(self.points)
        self.points += points
        self.faces.append(tuple(range(start, start + len(points))))
        self.uvs += uvs

    def quad(self, a, b, c, d, box, u0, u1, v0, v1):
        """a and b on the lower edge, c and d above them, box in pixels."""
        x, y, w, h = box
        l, r, t, e = x + u0 * w, x + u1 * w, y + v0 * h, y + v1 * h
        self.face([a, b, c, d], [(l, e), (r, e), (r, t), (l, t)])

    def tip(self, a, b, c, box, u0, u1, v0, v1):
        x, y, w, h = box
        l, r, t, e = x + u0 * w, x + u1 * w, y + v0 * h, y + v1 * h
        self.face([a, b, c], [(l, e), (r, e), ((l + r) / 2, t)])


def ground(m, variant, y):
    x, inset = variant * CELL, (CELL - CARPET) // 2
    l, r = x + inset, x + inset + CARPET
    corner = [(-16, y, -16), (-16, y, 16), (16, y, 16), (16, y, -16)]
    for i in range(4):
        a, b, t, e = 8 * i - 16, 8 * i - 8, inset + 60 * i, inset + 60 * i + 60
        m.face([(-16, y, a), (-16, y, b), (16, y, b), (16, y, a)], [(l, t), (l, e), (r, e), (r, t)])
    if y:
        for i in range(4):
            a, b = corner[i], corner[(i + 1) % 4]
            m.face([(a[0], 0, a[2]), (b[0], 0, b[2]), b, a], [(STEM[0], STEM[1] + 168), (STEM[0] + 20, STEM[1] + 168), (STEM[0] + 20, STEM[1] + 140), (STEM[0], STEM[1] + 140)])


def tuft(m, spec, y, rnd):
    """A sprout with four fins: the corners and the tip of the old cone."""
    x, z, half, high = spec
    box = (BLADE[0] + rnd.randrange(4) * 56, *BLADE[1:])
    ring = []
    for i in range(8):
        a, q = -(i + 0.5) * TAU / 8 - TAU / 16, 0.985 * math.sqrt(2) if i % 2 == 0 else 0.62
        ring.append((x + half * q * math.cos(a), y, z + half * q * math.sin(a)))
    for i in range(8):
        m.tip(ring[i], ring[(i + 1) % 8], (x, y + high * 0.99, z), box, i % 2 * 2 / 3, i % 2 * 2 / 3 + 1 / 3, 0, 1)


def stem(m, rings, y):
    """Six slightly knobbed joints on the old five-sided stem."""
    rows, n = [], 6
    for i in range(n + 1):
        t = i / n * 4
        k = min(3, int(t))
        x, h, z, r = (a + (b - a) * (t - k) for a, b in zip(rings[k], rings[k + 1]))
        r *= 0.99 if i % 2 == 0 else 0.95
        # The old feet lean under the mat, so start level just above them.
        h = max(h, -0.28)
        rows.append([(x + r * math.sin(-j * TAU / SIDES), h + y, z + r * math.cos(-j * TAU / SIDES)) for j in range(SIDES)])
    for i in range(n):
        for j in range(SIDES):
            k = (j + 1) % SIDES
            m.quad(rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k], STEM, j / SIDES, (j + 1) / SIDES, 1 - (i + 1) / n, 1 - i / n)


def head(m, spec, y, rnd):
    """The old cap as a closed head, under tentacles that reach the old petals."""
    cx, cz, base, size = spec
    at = lambda p: (cx + size * p[0], base + y + size * p[1], cz + size * p[2])
    way = lambda a: (np.array([math.cos(a), 0, math.sin(a)]), np.array([math.sin(a), 0, -math.cos(a)]))
    n, up = ROUND, np.array([0, 1, 0])
    # Every other corner is one of the old seven; those between lie on its edges.
    flat = [0.995 * (1 if j % 2 == 0 else math.cos(TAU / 14)) for j in range(n)]
    rows = [[at(way(-j * TAU / n)[0] * r * flat[j] + up * h) for j in range(n)] for h, r in ((0.004, 0.965), (0.405, 1), (0.743, 0.626))]
    levels = [v / CAP[3] for v in CAP_ROWS]
    for j in range(n):
        k = (j + 1) % n
        for i in range(2):
            m.quad(rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j], CAP, j / n, (j + 1) / n, levels[i + 1], levels[i])
        m.tip(rows[2][j], rows[2][k], at((0, 0.867, 0)), CAP, j / n, (j + 1) / n, 0, levels[2])
        m.tip(rows[0][k], rows[0][j], at((0, 0.20, 0)), GILL, j / n, (j + 1) / n, 0, 1)
    for i in range(n):
        out, side = way(-i * TAU / n)
        box, bend = (ARM[0] + rnd.randrange(3) * 66, *ARM[1:]), rnd.uniform(-0.10, 0.10)
        # Odd ones end in the old petals, and even ones stand up between them.
        root, middle, end = ((0.84, 0.30, 0.17), None, None) if i % 2 else ((0.80, 0.50, 0.14), (1.00, 0.64, 0.12), (1.12, 0.80))
        ring = []
        for r, h, w in filter(None, (root, middle)):
            c = out * r + up * h
            ring.append([at(held(p)) for p in (c - side * w, c + side * w, c + up * w)])
        if middle:
            point = at(held(out * end[0] + up * end[1] + side * bend))
        else:
            _, *edge, far = (np.array(c) for c in petal(6 - i // 2))
            edge.sort(key=lambda c: c @ side)
            ring.append([at(held(c)) for c in (*edge, sum(edge) / 2 + up * 0.10)])
            point = at(held(far))
        for s in range(3):
            e = (s + 1) % 3
            m.quad(ring[0][s], ring[0][e], ring[1][e], ring[1][s], box, s / 3, (s + 1) / 3, 0.5, 1)
            m.tip(ring[1][s], ring[1][e], point, box, s / 3, (s + 1) / 3, 0, 0.5)


def build(name, material):
    _, tile, variant, height = name.split("/")
    y, rnd, m = float(height) / RISE, random.Random(f"{tile}/{variant}"), Shape()
    ground(m, int(variant), y)
    for spec in LAYOUT["tufts"][int(variant)]:
        tuft(m, spec, y, rnd)
    for plant in LAYOUT["plants"].get(f"flora/{tile}/{variant}", ()):
        stem(m, plant["stem"], y)
        head(m, plant["head"], y, rnd)
    # Blender's z points up, and the pack's z is its -y.
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, -z, h) for x, h, z in m.points], [], m.faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for loop, (u, v) in zip(layer.data, m.uvs):
        loop.uv = (u / WIDE, 1 - v / HIGH)
    mesh.materials.append(material)
    thing = bpy.data.objects.new(name, mesh)
    x, h, z = LAYOUT["at"][name]
    thing.location = (x, -z, h)
    bpy.context.collection.objects.link(thing)
    return sum(len(f) - 2 for f in m.faces)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    carpets()
    parts()
    picture = Path(tempfile.mkdtemp()) / "paint.png"
    save(picture)
    material = bpy.data.materials.new("flora")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Metallic"].default_value, shader.inputs["Roughness"].default_value = 0, 0.95
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(picture))
    image.interpolation = "Closest"
    links.new(image.outputs["Color"], shader.inputs["Base Color"])
    material.use_backface_culling = False
    total = 0
    for name in LAYOUT["at"]:
        total += build(name, material)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_normals=False,
                              export_image_format="AUTO", export_animations=False, export_extras=False)
    print(f"{OUT.name}: {len(LAYOUT['at'])} models, {total} triangles, {OUT.stat().st_size} bytes")


main()
