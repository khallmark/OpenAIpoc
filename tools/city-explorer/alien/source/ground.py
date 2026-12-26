# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24"]
# ///
"""The rock ground of the Alien Dimension and the lava in it, as one GLB.

    uv run alien/extract.py /path/to/cd.iso
    uv run alien/source/ground.py

Reads the original map from build/alien/map.bin and writes alien/models/ground.glb,
one mesh for each different tile of rock.

There is no picture in the file. The ground wears the original sprites, which stay
out of Git, so paint.mjs takes them from the player's own map. The UVs count pixels
on a sheet of 128 by 64 cells, 32 to a row: cell 7 is the sprite of tile 7, from its
top left corner. Cells 960 and 961 are upright stone and 962 is plain dark.

Nor does the file say where a shape stands. Its names are digests of the rock around
a tile, and terrain.mjs works out the same digest for every tile to find its shape.
A shape has several names when different surroundings leave it the same.

The ground follows the original heights exactly, so nothing here is freehand. This
writes the GLB itself instead of through Blender: the packed scene keeps the order
of the faces, and Blender would sort them by material. Rounding follows JavaScript,
which built the ground before.
"""

import argparse
import hashlib
import json
import math
import struct
from functools import cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RISE = math.sqrt(3 / 2)  # models.mjs stretches heights by this
STEP = 128  # the packed scene keeps this many steps a unit
N, SIZE = 6, 32 / 6  # stone columns along a tile, and their width
CELL_W, CELL_H = 65, 49  # one original sprite
MATERIALS = {"rock": (0.1, 0.12, 0.15), "lava": (0.8, 0.2, 0.02), "flora": (0.1, 0.25, 0.1)}  # colors only for a preview
ROCK, LAVA, FLORA = range(3)


def ids(*parts):
    return frozenset(i for part in parts for i in (range(part[0], part[1] + 1) if isinstance(part, tuple) else [part]))


# ALIENMAP tile families, as in terrain.mjs.
IS_LAVA = ids((495, 505), (557, 572), (588, 596))
IS_MOSS = ids((602, 613))
IS_ROCK = ids((1, 46), (537, 549), (552, 556), 601, 630, 631) | IS_LAVA | IS_MOSS
IS_POOL = ids((495, 505), 560, 566)
PIT, CONES = 537, ids((35, 46))
# How far the stone columns of a tile stand out, in map units.
ROUGH = {
    **dict.fromkeys(ids((31, 46), 630, 631), 2.4),
    **dict.fromkeys(ids((495, 505)), 2.6),
    **dict.fromkeys(ids(1, (6, 30), (547, 549), 538), 7),
    2: 5, 3: 1.8, 4: 0.35,
}  # fmt: skip


def js_round(v):
    return math.floor(v + 0.5)


def clamp(v, a, b):
    return min(b, max(a, v))


def noise(*values):
    """hash() of shapes.mjs."""
    h = 0x9E3779B1
    for v in values:
        h = ((h ^ (v & 0xFFFFFFFF)) * 0x85EBCA6B) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * 0xC2B2AE35) & 0xFFFFFFFF
        h ^= h >> 16
    return h / 4294967296


def inset(v):
    """Keep off the last pixels of a tile's top, which show its dark front sides."""
    return 0.5 + v * 30.3 / 32


# --------------------------------------------------------------------- the map


class Map:
    def __init__(self, data):
        self.layout = np.frombuffer(data, "<u2", 100000).copy()
        self.colors = np.frombuffer(data, np.uint8, 768, 200000).reshape(256, 3)
        count, rest = divmod(len(data) - 200768, 1024 + CELL_W * CELL_H)
        if rest:
            raise SystemExit("Incomplete alien map")
        self.tops = np.frombuffer(data, np.uint8, count * 1024, 200768).reshape(count, 32, 32)
        self.art = np.frombuffer(data, np.uint8, offset=200768 + count * 1024).reshape(count, CELL_H, CELL_W)
        # OpenApoc drops the two rock tiles that hang in the air here.
        for z in (6, 7):
            self.layout[z * 10000 + 18 * 100 + 57] = 0
        self.layout = self.layout.tolist()

    def at(self, x, y, z):
        return 0 if not (0 <= x < 100 and 0 <= y < 100 and 0 <= z < 10) else self.layout[z * 10000 + 100 * y + x]

    def pixel(self, tile, u, v):
        """The color a tile shows at a sprite position, or nothing."""
        ink = self.art[tile, math.floor(v), math.floor(u)] if 0 <= u < CELL_W and 0 <= v < CELL_H else 0
        return self.colors[ink] if ink else None


class Heights:
    """The rock is one height field. Six by six stone columns share a tile."""

    def __init__(self, world):
        base, owner, level = [0.0] * 360000, [0] * 360000, [0] * 360000
        for y in range(100):
            for x in range(100):
                for z in range(10):
                    tile = world.at(x, y, z)
                    if tile not in IS_ROCK:
                        continue
                    for j in range(N):
                        for i in range(N):
                            h = int(world.tops[tile, int((j + 0.5) * SIZE), int((i + 0.5) * SIZE)])
                            p = (6 * y + j) * 600 + 6 * x + i
                            if (h or not z) and (z == 0 or 16 * z + h > base[p]):
                                base[p], owner[p], level[p] = float(16 * z + h), tile, z
        craters = {}
        for y in range(100):
            for x in range(100):
                for z in range(1, 10):
                    tile = world.at(x, y, z)
                    # Four sprites make one wide crater; the others hold one of their own.
                    if tile in (35, 43):
                        craters[x, y] = (32 * x, 32 * y, 17 if tile == 35 else 25, 16 * z, 7)
                    if tile in (39, 40, 45, 46):
                        craters[x, y] = (32 * x + 16, 32 * y + 16, 10, 16 * z, 5)
        # The rock closes over tiles 630 and 631, which only carry a cliff.
        for q in range(360000):
            if base[q] < 16 and (owner[q] in (630, 631) or world.at(q % 600 // 6, q // 3600, 0) == PIT):
                base[q], level[q] = 16.0, 0

        shown = np.array(base, np.float32)
        for q in range(360000):
            i, j, tile, h = q % 600, q // 600, owner[q], base[q]
            if h <= 0:
                shown[q] = 0.5
                continue
            # Lava lies level between the stones.
            if tile in IS_LAVA:
                x, y = (i % 6 + 0.5) * SIZE, (j % 6 + 0.5) * SIZE
                c = world.pixel(tile, 32 + x - y, 16 + (x + y) / 2 - h + 16 * level[q])
                if c is not None and c[0] > 110 and int(c[0]) - int(c[2]) > 50:
                    continue
            n = noise(i % 24, j % 24, 3)
            shown[q] = h + ROUGH.get(tile, 0) * n * n * 1.25
            # Broken columns on the brink of a cliff.
            edge = min(base[q - 1] if i else 0, base[q + 1] if i < 599 else 0, base[q - 600] if j else 0, base[q + 600] if j < 599 else 0)
            if h - edge > 24 and n < 0.42 and tile not in IS_LAVA:
                shown[q] = h - 2 - 26 * n
        for x, y, r, z, lip in craters.values():
            for j in range(math.floor((y - r - 9) / SIZE), math.floor((y + r + 9) / SIZE) + 1):
                for i in range(math.floor((x - r - 9) / SIZE), math.floor((x + r + 9) / SIZE) + 1):
                    if not (0 <= i < 600 and 0 <= j < 600) or abs(base[600 * j + i] - z) > 4:
                        continue
                    d = math.hypot((i + 0.5) * SIZE - x, (j + 0.5) * SIZE - y)
                    if d < r - 1:
                        shown[600 * j + i] = z + 0.4
                    elif d < r + 8:
                        shown[600 * j + i] = z + lip * (1 - (d - r) / 9) + 2.4 * noise(i, j, 5)
        self.world, self.craters = world, craters.values()
        self.base, self.owner, self.level, self.shown = base, owner, level, shown.tolist()

    def name(self, x, y):
        """The name of a tile's rock, a digest of all that shapes it. terrain.mjs finds the shape by the same digest."""
        around = [x & 3, y & 3]
        around += [tile if tile in IS_LAVA else 0 for tile in (self.world.at(x, y, z) for z in range(10))]
        for j in range(6 * y - 2, 6 * y + 8):
            for i in range(6 * x - 2, 6 * x + 8):
                q = 600 * j + i
                around += [int(self.base[q]), self.owner[q], self.level[q]] if 0 <= i < 600 and 0 <= j < 600 else [-1, -1, -1]
        for cx, cy, r, z, _ in self.craters:
            dx, dy = cx - 32 * x - 16, cy - 32 * y - 16
            if max(abs(dx), abs(dy)) < 64:
                around += [dx, dy, r, z]
        return "ground/" + hashlib.md5(struct.pack(f"<{len(around)}h", *around)).hexdigest()[:12]


# --------------------------------------------------------------------- the paint


def spot(cell, u, v, w=65, h=49):
    """A place in a picture, as one on the sheet of cells that paint.mjs lays out."""
    return cell % 32 * 128 + clamp(u, 0.5, w - 0.5), cell // 32 * 64 + clamp(v, 0.5, h - 0.5)


def sprite(tile):
    """A tile's sprite, painted onto points given in the tile's own cell."""
    return lambda x, y, z: spot(tile, 32 + x - y, 16 + (x + y) / 2 - z)


def stone(side, u, v):
    return spot(960 + side, u, v, 32, 16)


def dark(*_):
    return spot(962, 2, 2, 4, 4)


# --------------------------------------------------------------------- the tiles


def smooth_lava_ramp(faces):
    """Let a stream run straight down its slope.

    The collision map samples a one-level ramp as six horizontal treads. In the
    sprite the stream runs straight down it. Move both sides of each short riser
    onto that plane, keeping the outside banks and any actual cliff at the head.
    """
    tops = [c[0][2] for kind, c in faces if kind == LAVA and c[0][2] == c[2][2]]
    if len(tops) != N * N:
        return
    low = tops[-1] - 2
    for axis in (0, 1):
        steps = [i % N if axis == 0 else i // N for i in range(N * N)]
        if low % 16 or not all(h >= low + 16 if s == 0 else h == low + (16, 12, 10, 8, 4, 2)[s] for s, h in zip(steps, tops)):
            continue
        for _, corners in faces:
            for c in corners:
                z = low + (16 - c[axis]) / 2
                if abs(c[1 - axis]) <= 15.99 and abs(c[2] - z) <= 3:
                    c[2] = z
        return


class Ground:
    def __init__(self, world):
        self.world, self.rock = world, Heights(world)

    def lava_at(self, i, j, di, dj, z):
        """Lava that runs down a cliff belongs to the thin wall tile in front of it."""
        k = clamp(math.floor(z / 16), 0, 9)
        tile = self.world.at(i // 6, j // 6, k)
        if tile in IS_POOL and (di > 0 or dj > 0):
            return tile, k, 32
        # 567 to 569 face down the map's y axis, 570 to 572 down its x axis.
        if dj > 0 and 567 <= tile <= 569 or di > 0 and 570 <= tile <= 572:
            return tile, k, 4
        return None

    def tile(self, x, y):
        """One tile of rock with the sides that its neighbors leave open.

        A list of faces: a material and four corners of x, y, z, u, v."""
        base, owner, level, shown = self.rock.base, self.rock.owner, self.rock.level, self.rock.shown
        kind_of = lambda tile: LAVA if tile in IS_LAVA else FLORA if tile in IS_MOSS else ROCK

        def h(i, j):
            a, b = 6 * x + i, 6 * y + j
            return shown[600 * b + a] if 0 <= a < 600 and 0 <= b < 600 else 0

        faces = []

        def face(kind, points, uvs):
            faces.append((kind, [[*p, *uv] for p, uv in zip(points, uvs)]))

        def lid(l, r, t, b, z, paint, rest, kind):
            points = [(l - 16, t - 16, z), (r - 16, t - 16, z), (r - 16, b - 16, z), (l - 16, b - 16, z)]
            face(kind, points, [paint(inset(p[0] + 16), inset(p[1] + 16), rest) for p in points])

        cells = [600 * (6 * y + j) + 6 * x + i for j in range(N) for i in range(N)]
        first = cells[0]
        flat = all((shown[p], owner[p], level[p]) == (shown[first], owner[first], level[first]) for p in cells)
        # Level ground is one surface; only a lower neighbor adds sides.
        if flat and all(v >= shown[first] for i in range(N) for v in (h(i, -1), h(i, N), h(-1, i), h(N, i))):
            lid(0, 32, 0, 32, shown[first], sprite(owner[first]), shown[first] - 16 * level[first], kind_of(owner[first]))
            return faces
        for j in range(N):
            for i in range(N):
                p = cells[j * N + i]
                tile, z, cone = owner[p], shown[p], owner[p] in CONES
                l, t = i * SIZE, j * SIZE
                r, b = l + SIZE, t + SIZE
                if base[p] <= 0 or z < 0.6:
                    lid(l, r, t, b, z, dark, 0, ROCK)
                else:
                    lid(l, r, t, b, z, sprite(2 if cone else tile), 16 if cone else base[p] - 16 * level[p], kind_of(tile))
                for di, dj, a, c in ((1, 0, (r, t), (r, b)), (-1, 0, (l, t), (l, b)), (0, 1, (l, b), (r, b)), (0, -1, (l, t), (r, t))):
                    low = h(i + di, j + dj)
                    if z - low < 0.05:
                        continue
                    side = (6 * x + i + dj + 6 * y + j) & 1
                    u0 = (t + 32 * (y & 1) if di else l + 32 * (x & 1)) % 32 % 27
                    A, B = (a[0] - 16, a[1] - 16), (c[0] - 16, c[1] - 16)
                    high = z
                    while high > low + 0.01:
                        # Sample whole courses so that tall cliffs keep their grain.
                        course = math.ceil(high / 16)
                        end = max(low, (course - 1) * 16)
                        corners = [(*A, high), (*B, high), (*B, end), (*A, end)]
                        lava = self.lava_at(6 * x + i, 6 * y + j, di, dj, (high + end) / 2)
                        if lava:
                            flow, (_, k, brink) = sprite(lava[0]), lava
                            uvs = [flow(brink, q + 16, s - 16 * k) if di else flow(p + 16, brink, s - 16 * k) for p, q, s in corners]
                        else:
                            uvs = [stone(side, u0 + s * SIZE, 16 * course - v) for s, v in ((0, high), (1, high), (1, end), (0, end))]
                        face(LAVA if lava else ROCK, corners, uvs)
                        high = end
        smooth_lava_ramp(faces)
        return faces


# --------------------------------------------------------------------- the file


@cache
def stored_uv(texel):
    """The nearest 32-bit number that starts, ends and rounds at the same pixels."""
    marks = lambda v: (math.floor(v), math.ceil(v), js_round(v))
    texel = js_round(texel * 2**24) / 2**24  # drop the noise of the sums before it
    near = np.float32(texel)
    for value in (near, *(np.nextafter(near, np.float32(way)) for way in (-1, 9999))):
        if marks(float(value)) == marks(texel):
            return float(value)
    raise SystemExit(f"No 32-bit number for pixel {texel}")


@cache
def stored_height(z):
    """On the steps of the packed scene, for equal axes."""
    step = js_round(z * STEP)
    height = float(np.float32(step / STEP / RISE))
    if js_round(height * RISE * STEP) != step:
        raise SystemExit("A height loses its step")
    return height


def stored_edge(x):
    """Keep the last column just short of 16, as its sum of thirds is. models.mjs restores the edges."""
    value = np.float32(x)
    return float(np.nextafter(value, np.float32(0)) if x < 16 == value else value)


def stored(corner):
    x, y, z, u, v = corner
    return stored_edge(x), stored_height(z), stored_edge(y), stored_uv(u), stored_uv(v)


class Glb:
    def __init__(self):
        self.data, self.json = bytearray(), {"asset": {"version": "2.0", "generator": "OpenApoc alien/source/ground.py"}}

    def view(self, data, **more):
        self.data += bytes(-len(self.data) % 4)
        views = self.json.setdefault("bufferViews", [])
        views.append({"buffer": 0, "byteOffset": len(self.data), "byteLength": len(data), **more})
        self.data += data
        return len(views) - 1

    def accessor(self, **fields):
        accessors = self.json.setdefault("accessors", [])
        accessors.append(fields)
        return len(accessors) - 1

    def bytes(self):
        self.data += bytes(-len(self.data) % 4)
        self.json["buffers"] = [{"byteLength": len(self.data)}]
        text = json.dumps(self.json, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        head = struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(self.data)) + struct.pack("<II", len(text), 0x4E4F534A)
        return head + text + struct.pack("<II", len(self.data), 0x004E4942) + bytes(self.data)


def write(shapes):
    """Shapes are lists of names, the part of the four-tile pattern they stand in, and faces."""
    glb = Glb()
    # Shapes at the same place in the pattern share the most corners. They share
    # tables of them, so that 16 bits can number the corners of each.
    tables, table, lots = [], {}, []
    for shape in sorted(range(len(shapes)), key=lambda s: (shapes[s][1], s)):
        faces = [(kind, [stored(c) for c in corners]) for kind, corners in shapes[shape][2]]
        fresh = {c for _, corners in faces for c in corners if c not in table}
        if not tables or len(table) + len(fresh) > 65535:
            table = {}
            tables.append(table)
        runs = []
        for kind, corners in faces:
            # The packed scene keeps the order of the faces, so each run is a part of its own.
            if not runs or runs[-1][0] != kind:
                runs.append((kind, []))
            a, b, c, d = (table.setdefault(c, len(table)) for c in corners)
            runs[-1][1].extend((a, b, c, a, c, d))
        lots.append((shape, len(tables) - 1, runs))
    attributes = []
    for table in tables:
        corners = np.array(list(table), "<f4")
        points, uvs = corners[:, :3], corners[:, 3:]
        attributes.append({
            "POSITION": glb.accessor(bufferView=glb.view(points.tobytes(), target=34962), componentType=5126, count=len(points), type="VEC3",
                                     min=points.min(0).tolist(), max=points.max(0).tolist()),
            "TEXCOORD_0": glb.accessor(bufferView=glb.view(uvs.tobytes(), target=34962), componentType=5126, count=len(uvs), type="VEC2"),
        })  # fmt: skip
    indices = np.array([i for _, _, runs in lots for _, run in runs for i in run], "<u2")
    view, offset = glb.view(indices.tobytes(), target=34963), 0
    meshes = [None] * len(shapes)
    for shape, table, runs in lots:
        parts = []
        for kind, run in runs:
            index = glb.accessor(bufferView=view, byteOffset=offset, componentType=5123, count=len(run), type="SCALAR")
            parts.append({"attributes": attributes[table], "indices": index, "material": kind})
            offset += 2 * len(run)
        meshes[shape] = {"name": shapes[shape][0][0], "primitives": parts}
    # Apart only so that Blender shows each of them, in the order of their names. This is not the map.
    nodes = [{"name": name, "mesh": shape, "translation": [40 * (shape % 64), 0, 40 * (shape // 64)]} for shape, (names, *_) in enumerate(shapes) for name in names]
    glb.json |= {
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        # The game draws the faces from both sides, and their corners run either way round.
        "materials": [
            {"name": name, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [*color, 1], "metallicFactor": 0, "roughnessFactor": 0.95}}
            for name, color in MATERIALS.items()
        ],
    }
    return glb.bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("map", type=Path, nargs="?", default=HERE.parents[1] / "build/alien/map.bin")
    parser.add_argument("--output", type=Path, default=HERE.parent / "models/ground.glb")
    args = parser.parse_args()
    world = Map(args.map.read_bytes())
    ground, shapes, known = Ground(world), {}, {}
    for y in range(100):
        for x in range(100):
            if world.at(x, y, 0) == PIT:
                continue
            faces, name = ground.tile(x, y), ground.rock.name(x, y)
            key = np.array([[kind, *c] for kind, corners in faces for c in corners], np.float32).tobytes()
            if known.setdefault(name, key) != key:
                raise SystemExit(f"{name} names two shapes")
            names, parts, _ = shapes.setdefault(key, (set(), set(), faces))
            names.add(name)
            parts.add((x % 4, y % 4))
    # Sorted by name, so that the file does not tell where a shape stands.
    data = write(sorted((sorted(names), min(parts), faces) for names, parts, faces in shapes.values()))
    args.output.write_bytes(data)
    print(f"{args.output.name}: {len(shapes)} shapes, {len(known)} names, {sum(len(s[2]) for s in shapes.values())} faces, {len(data)} bytes")


if __name__ == "__main__":
    main()
