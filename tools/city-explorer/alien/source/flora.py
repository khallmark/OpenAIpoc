"""The carpet and tentacled plants of the Alien Dimension, map tiles 573 to 579.

    blender -b --factory-startup -P alien/source/flora.py

flora.json holds the sprouts of the mat, and for each tile its plants as they
stand in the game's picture: across and down to the middle of the head, radius
of the head, down to the foot, and width of the stem, in pixels of its 65 by 49
cell. Points here are in the units of the pack: 32 to a tile, y up. The paint is
made here, not taken from the game's art; only its colors were matched."""

import json
import math
import random
import struct
import tempfile
import zlib
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
LAYOUT = json.loads((HERE / "flora.json").read_text())
OUT = HERE.parent / "models/flora-plants.glb"
RISE = math.sqrt(3 / 2)  # one unit of map height, see alien/models.mjs
TAU = 2 * math.pi
WIDE, HIGH, CARPET, CELL = 1024, 512, 240, 256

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
CORE = (0, 264, 180, 96)      # 10 columns of 18: button, crown, side and underside
CORE_ROWS = (0, 28, 56, 84, 96)
STEM = (264, 264, 140, 140)   # 7 columns of 20, 5 rows
STALK = (410, 264, 24, 28)    # the same for the smallest plants, 2 columns of 12
ARM = (440, 264, 60, 56)      # 3 columns of 20, 2 rows, three tints
BLADE = (640, 264, 48, 28)    # 3 columns of 16, four tints


def put(box, image):
    x, y, w, h = box
    # Carry the border on, for the filtering of a distant view.
    pad = np.pad(image, ((3, 3), (3, 3), (0, 0)), mode="edge")
    sheet[y - 3:y + h + 3, max(0, x - 3):x + w + 3] = pad[:, 3 - min(3, x):]


def parts():
    rng = np.random.default_rng(7)
    # The middle of a head: yellow-green on top and khaki below.
    x, y, w, h = CORE
    v = np.arange(h)[:, None] * np.ones(w)
    image = mix((255, 252, 124), (246, 232, 74), np.clip(v / 40, 0, 1))
    image = mix(image, (252, 214, 62), np.clip((v - 44) / 24, 0, 1))
    image = mix(image, (214, 158, 60), np.clip((v - 72) / 24, 0, 1))
    image *= (0.92 + 0.16 * noise(w, h, (30, 16), rng))[..., None]
    put(CORE, image)
    # Stems: yellow with darker edges, then pink, and purple where they leave the mat.
    for box, ribs in ((STEM, 10), (STALK, 12)):
        x, y, w, h = box
        v = (np.arange(h) / h)[:, None] * np.ones(w)
        image = mix((255, 198, 74), (255, 206, 62), np.clip(v / 0.2, 0, 1))
        image = mix(image, (255, 164, 160), np.clip((v - 0.52) / 0.2, 0, 1))
        image = mix(image, (224, 104, 204), np.clip((v - 0.86) / 0.12, 0, 1))
        rib = 0.5 + 0.5 * np.cos(TAU * np.arange(w) / ribs + 0.8 * np.sin(v * 9))
        image *= (0.90 + 0.12 * rib)[..., None] * (0.94 + 0.12 * noise(w, h, (w // 4, h // 5), rng))[..., None]
        put(box, image)
    # Tentacles: dark red at the root, then orange, with a cream or pink tip.
    for k, (warm, tip) in enumerate((((255, 128, 62), (255, 246, 224)), ((250, 100, 58), (255, 236, 214)), ((255, 150, 74), (255, 250, 230)))):
        x, y, w, h = ARM
        v = (np.arange(h) / h)[:, None] * np.ones(w)
        image = mix(tip, warm, np.clip((v - 0.30) / 0.12, 0, 1))
        image = mix(image, (224, 82, 48), np.clip((v - 0.62) / 0.38, 0, 1))
        side = np.array([1.0, 0.96, 0.88])[np.arange(w) // 20]
        ring = 0.93 + 0.07 * np.cos(TAU * v * 7)
        image *= (ring * side)[..., None] * (0.94 + 0.12 * noise(w, h, (15, 9), rng))[..., None]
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


def tuft(m, spec, y, rnd, fins=True):
    """A sprout with four fins, or a plain cone."""
    x, z, half, high = spec
    box = (BLADE[0] + rnd.randrange(4) * 56, *BLADE[1:])
    ring = []
    for i in range(0, 8, 1 if fins else 2):
        a, q = -(i + 0.5) * TAU / 8 - TAU / 16, 0.985 * math.sqrt(2) if i % 2 == 0 else 0.62
        ring.append((x + half * q * math.cos(a), y, z + half * q * math.sin(a)))
    for i in range(len(ring)):
        m.tip(ring[i], ring[(i + 1) % len(ring)], (x, y + high * 0.99, z), box, i % 2 * 2 / 3, i % 2 * 2 / 3 + 1 / 3, 0, 1)


# How finely to build a plant: sides and rows of the stem, sides and heights (in
# degrees) of the button with the paint row above each, and tentacles.
SMALL = dict(stem=(3, (0,)), core=(5, (-50, 5), (2,)), arms=10)
MEDIUM = dict(stem=(5, (0, 1, 3, 4)), core=(8, (-60, -8, 42), (2, 1)), arms=18)
LARGE = dict(stem=(7, (0, 1, 2, 3, 4)), core=(10, (-65, -22, 14, 50), (3, 2, 1)), arms=28)
DETAIL = {"575": SMALL, "576": MEDIUM, "577": MEDIUM, "578": LARGE, "579": LARGE}


def plant(m, spec, y, rnd, detail, vary):
    """A stalk with a ball of tentacles around a yellow button."""
    u, v, ball, foot, wide = spec
    # A point (x, y, z) of the map shows at (32 + x - y, 16 + (x + y) / 2 - z).
    # So a ball of radius 1 shows 1.41 wide, and a foot reaches 0.71 lower.
    thick, ball = wide / 2 / math.sqrt(2), ball / math.sqrt(2) * (1 + vary * rnd.uniform(-0.05, 0.05))
    deep = foot - 0.71 * thick
    x, z = (deep - 16 + s * (u - 32) / 2 - 16 + vary * rnd.uniform(-0.6, 0.6) for s in (1, -1))
    high = (deep - v) / RISE * (1 + vary * rnd.uniform(-0.05, 0.05)) + y
    middle, turn = np.array([x, high, z]), rnd.random() * TAU
    up = np.array([0, 1.0, 0])
    around = lambda a: np.array([math.cos(a), 0, math.sin(a)])

    sides, steps = detail["stem"]
    top, rows, n = high - 0.36 * ball, [], len(steps)
    for i in range(n + 1):
        t = i / n
        swell = thick * (1.10 - 0.22 * math.sin(math.pi * min(1, t * 1.3)) + (0.05 if i % 2 else 0))
        c = np.array([x, y - 0.28 + (top - y + 0.28) * t, z])
        rows.append([tuple(c + swell * around(turn - j * TAU / sides)) for j in range(sides)])
    for i in range(n):
        for j in range(sides):
            k = (j + 1) % sides
            if n == 1:
                m.quad(rows[0][j], rows[0][k], rows[1][k], rows[1][j], STALK, j % 2 / 2, j % 2 / 2 + 0.5, 0, 1)
            else:
                row = steps[n - 1 - i]
                m.quad(rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j], STEM, j / 7, (j + 1) / 7, row / 5, (row + 1) / 5)

    sides, heights, paint = detail["core"]
    size, at = 0.52 * ball, [q / CORE[3] for q in CORE_ROWS]
    rows = [[tuple(middle + size * (math.cos(math.radians(h)) * around(turn - j * TAU / sides) + math.sin(math.radians(h)) * up)) for j in range(sides)] for h in heights]
    for j in range(sides):
        k = (j + 1) % sides
        for i, row in enumerate(paint):
            m.quad(rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j], CORE, j / 10, (j + 1) / 10, at[row], at[row + 1])
        m.tip(rows[-1][j], rows[-1][k], tuple(middle + size * up), CORE, j / 10, (j + 1) / 10, at[0], at[1])

    # Tentacles point every way but down, evenly over the ball.
    for i in range(detail["arms"]):
        rise = -0.42 + 1.36 * (i + 0.5) / detail["arms"]
        a = turn + i * math.pi * (3 - math.sqrt(5)) + rnd.uniform(-0.12, 0.12)
        out = math.sqrt(1 - rise * rise) * around(a) + rise * up
        side = np.cross(out, up)
        side /= np.linalg.norm(side)
        over, bend = np.cross(side, out), rnd.uniform(-0.10, 0.10)
        box = (ARM[0] + rnd.randrange(3) * 66, *ARM[1:])
        reach = ball * rnd.uniform(0.92, 1.0)
        if detail is SMALL:
            left, right = (tuple(middle + ball * (0.72 * out + s * 0.17 * side)) for s in (1, -1))
            bx, by, bw, bh = box
            m.face([tuple(middle + 0.40 * ball * out), left, tuple(middle + reach * out), right],
                   [(bx + 10, by + 28), (bx, by + 14), (bx + 10, by), (bx + 20, by + 14)])
            continue
        ring = []
        for far, w in ((0.44, 0.080), (0.74, 0.085)):
            c = middle + ball * (far * out + (far > 0.5) * 0.4 * bend * side)
            ring.append([tuple(c + ball * w * q) for q in (side - 0.5 * over, -side - 0.5 * over, over)])
        point = tuple(middle + reach * (out + bend * side - 0.05 * up))
        for s in range(3):
            e = (s + 1) % 3
            m.quad(ring[0][s], ring[0][e], ring[1][e], ring[1][s], box, s / 3, (s + 1) / 3, 0.5, 1)
            m.tip(ring[1][s], ring[1][e], point, box, s / 3, (s + 1) / 3, 0, 0.5)


def build(name, material):
    _, tile, variant, height = name.split("/")
    y, rnd, m = float(height) / RISE, random.Random(f"{tile}/{variant}"), Shape()
    ground(m, int(variant), y)
    for spec in LAYOUT["tufts"][int(variant)]:
        tuft(m, spec, y, rnd, tile != "575")
    for spec in LAYOUT["plants"].get(tile, ()):
        # The first of the four variants stands exactly as in the picture.
        plant(m, spec, y, rnd, DETAIL[tile], variant != "0")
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
