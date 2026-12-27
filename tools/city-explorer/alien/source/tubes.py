"""The walkway tubes of the Alien Dimension: dark green hide under a net of pale
lines, with yellow hoops.

    blender -b --python-exit-code 1 -P alien/source/tubes.py

writes alien/models/tubes.glb. A tube fills one 32-unit map tile, with its axis
11 above the floor. Every open end is the same ring and wears the same hide, so
any two ends that face each other meet. The skin lies on the plain 16-sided
tubes that craft were first cleared to fly around. Nothing may reach further out.
"""

from pathlib import Path

import bpy
import numpy as np

SIDES, AXIS, RISE = 16, 11.0, 1.5**0.5  # bake.mjs stretches heights by RISE
# Those plain tubes were 7.4 wide from axis to corner, and swelled at some of their rings.
PLAIN, SWOLLEN = 7.4, 7.918
PATCH, SHARED = 2.5, 5.0  # size of the net's patches; how far a joint's own hide reaches
DARK = 0.11  # sets the average green
SPARE = 0.03  # the bake rounds corners to 1/128
# Texels of one tube's hide. A quad is 12 high, which fills a row of the baked
# sheet with the 4 that the bake adds. One more would cost twice the room.
WIDE, HIGH, GAP = 180, 12 * SIDES, 8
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
# name: (tile sides it joins, hoops, swollen rings of the plain tube, place in the file)
TUBES = {
    "tube/50": ("-x+x", RUN_X, {1, 4}, 136),
    "tube/51": ("-x+x", [hoop(3, 4.4, 4.9, 95, 3.2)], set(), 96),
    "tube/53": ("-y+y", RUN_Y, {1, 4}, 256),
    "tube/54": ("-y+y", [hoop(5, 8.0, 10.0, -5, 4.2)], set(), 360),
    "tube/52": ("-y-x", [hoop(5, 8.1, 5.4, 10, 3.0), hoop(13, 25.3, 2.0, -10)], {3, 6, 9}, 216),
    "tube/55": ("+y-x", [], set(), 176),
    "tube/56": ("+y+x", [], set(), 16),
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


def knots(tube, seed):
    """Random points round the skin. Each patch of hide surrounds one of them.
    Those near an open end belong to the joint, so both tubes there share them."""
    grid = np.stack(np.meshgrid(*[np.arange(-4, 20)] * 3, indexing="ij"), -1).reshape(-1, 3)

    def cloud(seed):
        return (grid + np.stack([scatter(grid, seed + k) for k in range(3)], -1)) * PATCH

    def ring(across, up):
        return abs(np.hypot(across - 16, up - AXIS) - 7) < 4

    own, shared = cloud(seed), []
    for side in (tube.start, tube.stop):
        k, far = "xy".index(side[1]), 32 * (side[0] == "+")
        own = own[abs(own[:, k] - 16) < 16]
        own = own[abs(own[:, k] - far) >= SHARED]
        joint = cloud(1)
        joint = joint[(abs(joint[:, 0]) < SHARED) & ring(joint[:, 1], joint[:, 2])]
        place = joint.copy()
        place[:, k], place[:, 1 - k] = joint[:, 0] + far, joint[:, 1]
        shared.append(place)
    return np.concatenate([own, *shared])


def net(p, spots):
    """Distance from points on the skin to the nearest border between patches."""
    out = np.empty(len(p))
    for i in range(0, len(p), 1000):
        q = p[i : i + 1000]
        d = np.linalg.norm(q[:, None] - spots, axis=2)
        first, second = np.argsort(d, axis=1)[:, :2].T
        row = np.arange(len(q))
        apart = np.linalg.norm(spots[first] - spots[second], axis=1)
        out[i : i + 1000] = (d[row, second] ** 2 - d[row, first] ** 2) / (2 * apart)
    return out


class Tube:
    def __init__(self, joins, hoops, swollen):
        self.start, self.stop = joins[:2], joins[2:]
        self.hoops, self.bend = hoops, self.start[1] != self.stop[1]
        self.rings = 16 if self.bend else 14
        self.plain = np.array([SWOLLEN if k in swollen else PLAIN for k in range(11 if self.bend else 7)])
        # The corner a bend turns round, and which way angle 0 faces there.
        self.corner = [32 * (s[0] == "+") for s in (self.stop, self.start)]

    def ring(self, along, angle):
        """Counts evenly from one hoop to the next, 0 to `rings`."""
        marks = [(0, 0 * angle), *((r, f(angle)) for r, f in self.hoops), (self.rings, 0 * angle + 32)]
        out = np.zeros(along.shape)
        for (a, low), (b, high) in zip(marks, marks[1:]):
            inside = (along >= low) & (along <= high)
            out = np.where(inside, a + (b - a) * (along - low) / (high - low), out)
        return out

    def skin(self, angles):
        """The corners, by row and edge."""
        steps = np.linspace(0, 32, len(self.plain))
        return np.stack([self.point(steps, angle, self.plain - SPARE) for angle in angles], 1)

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
    lines = net(p.reshape(-1, 3), knots(tube, seed * 10)).reshape(ring.shape)
    # Toward an open end, the shading comes from the joint too.
    joint, shades = p.copy(), {}
    for side, near in ((tube.start, along < 16), (tube.stop, along >= 16)):
        k = "xy".index(side[1])
        there = np.stack([p[..., k] - 32 * (side[0] == "+"), p[..., 1 - k], p[..., 2]], -1)
        joint = np.where(near[..., None], there, joint)
    own = np.clip(np.minimum(along, 32 - along) / SHARED, 0, 1)
    own = own * own * (3 - 2 * own)
    for key, size in (("broad", 0.28), ("fade", 0.45), ("grain", 1.9)):
        shades[key] = noise(joint * size, 5) * (1 - own) + noise(p * size, seed * 10 + 5) * own - 0.5
    # The hoops keep their own grain. It changes with the rings that they stand on.
    edge = (ring < 2) | (ring > tube.rings - 2)
    fine, fringe = (np.where(edge, noise(joint * size, k), noise(p * size, seed * 10 + k)) for size, k in ((1.9, 6), (1.1, 7)))
    # Pale lines of uneven width and strength over dark skin.
    line = np.clip((0.42 + 0.5 * shades["fade"] - lines) / 0.22, 0, 1)
    light = DARK + (0.44 + 0.5 * shades["fade"]) * line + 0.5 * shades["broad"] + 0.16 * shades["grain"] + 0.16 * np.sin(angle)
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
    for n, (name, (joins, hoops, swollen, x)) in enumerate(TUBES.items()):
        tube = Tube(joins, hoops, swollen)
        left, top = GAP + n % 4 * (WIDE + GAP), GAP + n // 4 * (HIGH + GAP)
        # The baker may read one texel past an edge, so carry the paint on.
        skin = np.pad(hide(tube, n + 1), ((2, 2), (0, 0), (0, 0)), "wrap")
        sheet[top - 2 : top + HIGH + 2, left - 2 : left + WIDE + 2] = np.pad(skin, ((0, 0), (2, 2), (0, 0)), "edge")
        corners = list(tube.skin(angles[:SIDES]).reshape(-1, 3) - [16, 16, 0])
        steps = len(tube.plain) - 1
        places = [[(left + i * WIDE // steps, top + j * HIGH // SIDES) for j in range(SIDES + 1)] for i in range(steps + 1)]
        faces, uvs = [], []
        # Going round the ring and then along turns the other way on half the tubes.
        a, b, c = (np.array(corners[i]) for i in (0, 1, SIDES))
        outward = np.dot(np.cross(b - a, c - a), a - np.mean(corners[:SIDES], 0)) < 0
        for i in range(steps):
            for j in range(SIDES):
                k = (j + 1) % SIDES
                face = [(i, j, j), (i, k, j + 1), (i + 1, k, j + 1), (i + 1, j, j)]
                face = face[1:] + face[:1]  # splits it into the plain tube's own triangles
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
    r, spin = PLAIN, angles[:SIDES]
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
