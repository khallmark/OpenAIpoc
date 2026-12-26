"""The walkway tubes of the Alien Dimension: ribbed green hide with yellow hoops.

    blender -b --python-exit-code 1 -P alien/source/tubes.py

writes alien/models/tubes.glb. A tube fills one 32-unit map tile, with its axis
11 above the floor. Every open end is the same ring, in the crease between two
ribs, and wears the same hide, so any two ends that face each other meet.
Nothing may reach further out than the 16-sided tube of radius 7.4 that craft
were first cleared to fly around.
"""

from pathlib import Path

import bpy
import numpy as np

SIDES, AXIS, RISE = 20, 11.0, 1.5**0.5  # bake.mjs stretches heights by RISE
CREASE = 6.7
# Texels of one tube's hide. A quad is 12 high, which fills a row of the baked
# sheet with the 4 that the bake adds. One more would cost twice the room.
WIDE, HIGH, GAP = 136, 12 * SIDES, 8
SHEET = 1024, 512  # powers of two, so that corners stay on whole texels
OUT = Path(__file__).resolve().parents[1] / "models/tubes.glb"


def hoop(ring, middle, lean, top, least=0.0):
    """A yellow hoop on one ring of the mesh. It leans along the tube by `lean`,
    furthest at the angle `top`, but never comes closer than `least` to the start."""

    def place(angle):
        at = middle + lean * np.cos(angle - np.radians(top))
        return np.logaddexp(at * 2, least * 2) / 2 if least else at

    return ring, place


# Hoops as measured on the sides that the sprites show. Angles run from the
# side that faces down the map (0) over the top (90).
RUN_X = [hoop(1, 2.6, 0.8, 60), hoop(7, 16.5, 3.0, 90)]
RUN_Y = [hoop(3, 1.7, 5.8, -10, 3.2), hoop(7, 14.3, 6.7, -20)]
# name: (tile sides it joins, hoops, place in the file)
TUBES = {
    "tube/50": ("-x+x", RUN_X, 136),
    "tube/51": ("-x+x", [hoop(3, 4.4, 4.9, 95, 3.2)], 96),
    "tube/53": ("-y+y", RUN_Y, 256),
    "tube/54": ("-y+y", [hoop(5, 8.0, 10.0, -5, 4.2)], 360),
    "tube/52": ("-y-x", [hoop(5, 8.1, 5.4, 10, 3.0), hoop(13, 25.3, 2.0, -10)], 216),
    "tube/55": ("+y-x", [], 176),
    "tube/56": ("+y+x", [], 16),
}
# These share the hide of another tube: over a pillar the original draws the same
# one, and 57 is 55 with the map's two directions swapped. (tube, swapped, place)
SAME = {"tube/58": ("tube/50", False, 56), "tube/61": ("tube/53", False, 400), "tube/57": ("tube/55", True, 296)}
END = 328


def noise(p, seed):
    """Smooth noise at points in space, 0 to 1."""
    cell = np.floor(p).astype(np.int64)
    f = p - cell
    f = f * f * (3 - 2 * f)
    total = 0
    for corner in np.ndindex(2, 2, 2):
        weight = np.prod(np.where(corner, f, 1 - f), axis=-1)
        total = total + weight * scatter(cell + corner, seed)
    return total


def scatter(cell, seed):
    """A repeatable random number, 0 to 1, for each whole-numbered cell."""
    h = (cell[..., 0] * 374761393 + cell[..., 1] * 668265263 + cell[..., 2] * 2147483647 + seed * 974711) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return (h ^ (h >> 15)) / 0xFFFFFFFF


def scales(p, seed):
    """Pebbled hide: distance to the nearest gap between scales, and a tone per scale."""
    cell = np.floor(p).astype(np.int64)
    first = np.full(p.shape[:-1], 9.0)
    second, tone = first.copy(), first * 0
    for step in np.ndindex(3, 3, 3):
        c = cell + step - 1
        spot = c + np.stack([scatter(c, seed + k) for k in range(3)], -1)
        d = np.linalg.norm(p - spot, axis=-1)
        near = d < first
        second = np.where(near, first, np.minimum(second, d))
        tone = np.where(near, scatter(c, seed + 3), tone)
        first = np.where(near, d, first)
    return second - first, tone


class Tube:
    def __init__(self, joins, hoops):
        self.start, self.stop = joins[:2], joins[2:]
        self.hoops, self.bend = hoops, self.start[1] != self.stop[1]
        self.rings = 16 if self.bend else 14
        # The corner a bend turns round, and which way angle 0 faces there.
        self.corner = [32 * (s[0] == "+") for s in (self.stop, self.start)]

    def along(self, ring, angle):
        """How far along the tube (0 to 32) a ring lies. Rings lean with the hoops."""
        ring, angle = np.broadcast_arrays(ring, angle)
        marks = [(0, lambda a: 0 * a), *self.hoops, (self.rings, lambda a: 0 * a + 32)]
        out = np.zeros(ring.shape)
        for (a, low), (b, high) in zip(marks, marks[1:]):
            t = (ring - a) / (b - a)
            out = np.where((t >= 0) & (t <= 1), low(angle) * (1 - t) + high(angle) * t, out)
        return out

    def ring(self, along, angle):
        """The reverse of along()."""
        marks = [(0, 0 * angle), *((r, f(angle)) for r, f in self.hoops), (self.rings, 0 * angle + 32)]
        out = np.zeros(along.shape)
        for (a, low), (b, high) in zip(marks, marks[1:]):
            inside = (along >= low) & (along <= high)
            out = np.where(inside, a + (b - a) * (along - low) / (high - low), out)
        return out

    def radius(self, ring):
        if any(ring == r for r, _ in self.hoops):
            return 7.15 if self.bend else 7.25
        return CREASE if ring % 2 == 0 else 7.0

    def point(self, along, angle, r):
        """A place in the tile, 0 to 32 across."""
        out, up = r * np.cos(angle), AXIS + r * np.sin(angle)
        if not self.bend:
            level = 16 + out
            return np.stack([along, level, up] if self.start[1] == "x" else [level, along, up], -1)
        turn = along / 32 * np.pi / 2
        cx, cy = self.corner
        return np.stack([abs(cx - (16 + out) * np.cos(turn)), abs(cy - (16 + out) * np.sin(turn)), up], -1)


def hide(tube, seed):
    """Paint a tube, one row per angle and one column per step along it."""
    along, angle = np.meshgrid((np.arange(WIDE) + 0.5) * 32 / WIDE, (np.arange(HIGH) + 0.5) * 2 * np.pi / HIGH)
    ring, p = tube.ring(along, angle), tube.point(along, angle, 7.0)
    # The last rib at each end takes its hide from the joint, not from the tile.
    # Two tubes then share it, whatever they are. The change hides in a crease.
    seeds = np.full(ring.shape, seed * 10)
    for side, near in ((tube.start, ring < 2), (tube.stop, ring > tube.rings - 2)):
        k = "xy".index(side[1])
        joint = np.stack([p[..., k] - 32 * (side[0] == "+"), p[..., 1 - k], p[..., 2]], -1)
        p, seeds = np.where(near[..., None], joint, p), np.where(near, 0, seeds)
    gap, tone, broad, fine, fringe = (np.zeros(ring.shape) for _ in range(5))
    for s in (0, seed * 10):
        m = seeds == s
        gap[m], tone[m] = scales(p[m] * 0.75, s + 1)
        broad[m], fine[m] = noise(p[m] * 0.28, s + 5), noise(p[m] * 1.9, s + 6)
        fringe[m] = noise(p[m] * 1.1, s + 7)
    rib = 1 - abs(ring % 2 - 1)  # 0 in a crease, 1 on a rib
    light = 0.22 + 0.24 * np.clip(gap / 0.35, 0, 1) + 0.2 * (tone - 0.5) + 0.7 * (broad - 0.5) + 0.14 * (fine - 0.5)
    light += 0.38 * np.sin(np.clip(rib, 0, 1) * np.pi / 2) - 0.24 + 0.18 * np.sin(angle)
    stops = [0, 0.2, 0.36, 0.52, 0.7, 0.86, 1]
    greens = np.array([(4, 56, 44), (12, 81, 65), (28, 105, 89), (40, 121, 101), (56, 142, 113), (77, 158, 130), (110, 188, 153)])
    color = np.stack([np.interp(light, stops, greens[:, k]) for k in range(3)], -1)
    for r, place in tube.hoops:
        size = (2 * np.pi * 16 / 4 / 32) if tube.bend else 1
        off = abs(along - place(angle)) * size
        # Thorns of the hoop grip the hide on both sides.
        thorn = np.clip(fringe * 2.2 - 0.75, 0, 1) * 1.1
        edge = np.clip((1.45 + thorn - off) / 0.25, 0, 1)
        bright = np.clip(1 - off / 1.9, 0, 1) * 0.8 + 0.35 * (fine - 0.5) + 0.12 * np.sin(angle)
        gold = np.array([(100, 84, 52), (134, 117, 73), (170, 146, 65), (203, 182, 44), (226, 212, 84)])
        band = np.stack([np.interp(bright, [0, 0.2, 0.42, 0.65, 0.95], gold[:, k]) for k in range(3)], -1)
        shade = 1 - 0.4 * np.clip((2.3 + thorn - off) / 0.8, 0, 1)
        color = np.where((edge > 0)[..., None], color * (1 - edge[..., None]) + band * edge[..., None], color * shade[..., None])
    return color


def mouth(size):
    """The dark opening where a tube ends at an organism."""
    y, x = (np.mgrid[:size, :size] + 0.5) / size * 2 - 1
    far, p = np.hypot(x, y), np.stack([x * 7, y * 7, 0 * x], -1)
    grain = noise(p * 1.4, 91) - 0.5
    dark = np.interp(far, [0, 0.55, 0.8, 1], [12, 18, 34, 46])[..., None] * [1, 1, 1.06] * (1 + 0.7 * grain[..., None])
    lip = np.clip((far + 0.05 * grain - 0.86) / 0.04, 0, 1)[..., None]
    return dark * (1 - lip) + np.array([28, 100, 82]) * (1 + 0.4 * grain[..., None]) * lip


def build(name, corners, faces, uvs, x, material):
    """`corners` lie in map units round the model's own origin."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(a, -b, c / RISE) for a, b, c in corners], [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", [n for u, v in uvs for n in (u / SHEET[0], 1 - v / SHEET[1])])
    mesh.materials.append(material)
    mesh.shade_smooth()
    ob = bpy.data.objects.new(name, mesh)
    ob.location = (x, -8 if name == "tube/end" else -16, 0)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sheet = np.zeros((SHEET[1], SHEET[0], 3))
    material = bpy.data.materials.new("flesh")
    angles = np.arange(SIDES + 1) * 2 * np.pi / SIDES
    for n, (name, (joins, hoops, x)) in enumerate(TUBES.items()):
        tube = Tube(joins, hoops)
        left, top = GAP + n % 4 * (WIDE + GAP), GAP + n // 4 * (HIGH + GAP)
        # The baker may read one texel past an edge, so carry the paint on.
        skin = np.pad(hide(tube, n + 1), ((2, 2), (0, 0), (0, 0)), "wrap")
        sheet[top - 2 : top + HIGH + 2, left - 2 : left + WIDE + 2] = np.pad(skin, ((0, 0), (2, 2), (0, 0)), "edge")
        corners, places = [], []
        for ring in range(tube.rings + 1):
            along = tube.along(ring, angles)
            corners += list(tube.point(along, angles, tube.radius(ring))[:SIDES] - [16, 16, 0])
            places.append([(left + round(a * WIDE / 32), top + j * HIGH // SIDES) for j, a in enumerate(along)])
        faces, uvs = [], []
        # Going round the ring and then along turns the other way on half the tubes.
        a, b, c = (np.array(corners[i]) for i in (0, 1, SIDES))
        outward = np.dot(np.cross(b - a, c - a), a - np.mean(corners[:SIDES], 0)) < 0
        for i in range(tube.rings):
            for j in range(SIDES):
                k = (j + 1) % SIDES
                face = [(i, j, j), (i, k, j + 1), (i + 1, k, j + 1), (i + 1, j, j)]
                if not outward:
                    face = [face[0], *face[:0:-1]]
                faces.append([r * SIDES + q for r, q, _ in face])
                uvs += [places[r][q] for r, _, q in face]
        build(name, corners, faces, uvs, x, material)
        for copy, (of, swapped, at) in SAME.items():
            if of == name and swapped:
                turned = [uvs[i + k] for i in range(0, len(uvs), 4) for k in (0, 3, 2, 1)]
                build(copy, [(b, a, c) for a, b, c in corners], [(a, d, c, b) for a, b, c, d in faces], turned, at, material)
            elif of == name:
                build(copy, corners, faces, uvs, at, material)
    size, left, top = 48, GAP + 3 * (WIDE + GAP), GAP + HIGH + GAP
    sheet[top - 2 : top + size + 2, left - 2 : left + size + 2] = np.pad(mouth(size), ((2, 2), (2, 2), (0, 0)), "edge")
    # It stands 0.4 inside the last ring, against the skin.
    r, spin = 6.74, angles[:SIDES]
    corners = [(0, 0, AXIS), *((0, r * np.cos(a), AXIS + r * np.sin(a)) for a in spin)]
    flat = [(left + size / 2 + b / r * size / 2, top + size / 2 - (c - AXIS) / r * size / 2) for _, b, c in corners]
    faces = [(0, 1 + j, 2 + j, 1 + (j + 2) % SIDES) for j in range(0, SIDES, 2)]
    build("tube/end", corners, faces, [flat[i] for f in faces for i in f], END, material)

    image = bpy.data.images.new("paint", *SHEET, alpha=False)
    pixels = np.ones((SHEET[1], SHEET[0], 4), np.float32)
    pixels[..., :3] = np.clip(np.round(sheet[::-1]), 0, 255) / 255
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    material.use_nodes = True
    nodes = material.node_tree
    shader = next(n for n in nodes.nodes if n.type == "BSDF_PRINCIPLED")
    texture = nodes.nodes.new("ShaderNodeTexImage")
    texture.image, texture.interpolation = image, "Closest"
    nodes.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.6
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_image_format="AUTO", export_animations=False)
    print(f"{OUT.name}: {OUT.stat().st_size} bytes")


main()
