"""The crystal clusters of the Alien Dimension: violet, teal and green.

blender --background --factory-startup --python-exit-code 1 --python alien/source/crystals.py

Each cluster fans out from the middle of its tile. The big crystals stand where
the first version had them, with blunt, bevelled tips cut inside its points.
The FILL crystals close the dark gaps between them. They were fitted to spots
that the smallest craft, a hull of radius 5, could not reach before, so flight
does not change. Check that again after moving anything here. The paint is
procedural. Only the ramps' colors follow the original's palette."""

import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

OUT = Path(__file__).resolve().parents[1] / "models" / "crystals.glb"
RISE = math.sqrt(3 / 2)  # models.mjs stretches heights by this
SIDES = 5

# Dark foot to pale tip.
RAMPS = {
    "teal": ["286959", "388e71", "4d9e82", "61b292", "79c7a2", "92e7b2", "aeebdf", "cffffb"],
    "green": ["308600", "49b60c", "59c310", "79c714", "9acf18", "bed71c", "dfdf24", "f4f27c"],
    "violet": ["693061", "8a4182", "9a4596", "aa4daa", "ba55ba", "cb69cb", "db8adb", "f6c8f6"],
}
# Tiles at the edge of bare rock hold a smaller cluster, moved away from it.
TILES = {
    "teal": {584: None, 581: (-3, -3), 583: (-3, -3), 585: (-3, -3), 586: (-3, 3), 587: (3, -3)},
    "green": {614: None, 616: None, 618: None, 615: (-3, -3), 617: (-3, -3), 619: (-3, -3), 620: (-3, 3), 621: (3, -3)},
    "violet": {626: None, 625: (-3, -3), 628: (-3, 3), 629: (3, -3)},
}
# The 40 pairs of tile and variant that the map uses.
USED = {
    581: [0], 583: [1, 2, 3], 584: [0, 1, 2, 3], 585: [1], 586: [1, 2], 587: [0, 1, 2],
    614: [1, 3], 615: [0, 1, 3], 616: [1, 2], 617: [0, 1, 3], 618: [0, 1, 2, 3], 619: [1], 620: [3], 621: [3],
    625: [1], 626: [0, 1, 2, 3], 628: [2, 3], 629: [0, 3],
}
# x, y, lean, turn, length, radius
FILL = {
    ("full", 0): [
        (9.43, -5.77, 1.35, 6.11, 13.96, 2.37), (4.93, 10.97, 1.35, 0.89, 12.61, 2.59), (-8.68, 7.89, 1.34, 2.33, 13.96, 2.73), (0.64, 12.96, 1.35, 1.7, 11.14, 2.8),
        (9.75, 6.78, 1.35, 0.69, 11.74, 2.65), (-5.43, 11.73, 1.35, 1.48, 12.86, 2.56), (-8.67, 7.8, 1.35, 2.64, 16.22, 2.04), (-0.19, 9.98, 1.35, 1.14, 16.6, 2.15),
        (12.12, -3.59, 1.35, 6.25, 10.55, 2.35), (8.62, -7.45, 1.35, 5.26, 9.07, 2.3), (-6.89, 8.27, 1.35, 2.09, 11.71, 2.77), (8.86, 5.27, 1.35, 0.45, 13.42, 2.35),
        (2.97, -3.49, 0.41, 5.57, 18.87, 3.81), (-9.99, -0.6, 0.64, 3.02, 9.4, 3.75), (12.21, -1.14, 1.26, 6.64, 10.11, 2.84), (6.74, 9.93, 1.35, 0.81, 11.99, 2.13),
        (-7.4, -5.65, 1.35, 3.77, 9.09, 2.45), (10.45, -6.15, 1.3, 6.26, 14.06, 2.04), (-0.21, 4.64, 1.13, 1.51, 20.91, 2.19), (-1.09, -10.62, 0.88, 3.54, 13.65, 3.06),
        (-4.59, 11.98, 1.35, 1.92, 10.03, 2.61), (-11.03, 6.17, 1.35, 2.61, 13.07, 2.02),
    ],
    ("full", 1): [
        (2.58, 11.98, 1.35, 1.16, 10.47, 2.52), (9.43, -5.77, 1.35, 6.11, 13.96, 2.37), (-4.59, 11.98, 1.35, 1.92, 10.03, 2.61), (7.39, -10.26, 1.35, 5.24, 9.06, 2.79),
        (-8.59, -9.7, 1.35, 4, 9.17, 2.55), (0.66, -11.88, 1.35, 4.9, 12.94, 2.69), (6.74, 9.93, 1.35, 0.81, 11.99, 2.13), (-8.49, 7.21, 1.35, 2.02, 12.92, 2.09),
        (7.37, 6.89, 1.32, 0.45, 11.31, 2.18), (-1.81, -12.52, 1.35, 4.08, 9.99, 2.65), (9.82, -8.18, 1.35, 5.29, 10.96, 2.24), (10.35, 3.29, 1.35, -0.62, 11.4, 2.52),
        (4.17, -11.11, 1.35, 5.07, 12.66, 2.17), (0.41, 9.75, 1.35, 2.2, 14.32, 2.6), (0.56, -11.58, 1.32, 4.34, 12.89, 2.02), (5.39, 11.59, 1.35, 0.86, 10.6, 2.41),
        (3.5, -1.19, 0.3, 5.35, 15.87, 3.9), (-0.46, 0.47, 0.39, 2.28, 19.88, 3.73), (-8.01, 9.32, 1.35, 2.43, 10.64, 1.93), (-6.19, -11.31, 1.27, 4.39, 9.54, 2.52),
        (4.11, 6.89, 0.03, 0.79, 17, 3.68), (5.56, 0.14, 0.79, -0.63, 11.47, 3.83),
    ],
    ("full", 2): [
        (1.82, 10.25, 1.35, 1.93, 14.67, 2.66), (6.74, 9.93, 1.35, 0.81, 11.99, 2.13), (-0.78, -9.78, 1.35, 4.2, 14.77, 2.77), (-6.89, 8.27, 1.35, 2.09, 11.71, 2.77),
        (-9.27, -6.86, 1.35, 3.17, 13.82, 2.36), (7.39, -10.26, 1.35, 5.24, 9.06, 2.79), (-12.09, 3.77, 1.35, 2.53, 10.02, 2.3), (-10.05, -8.13, 1.35, 4.15, 12.66, 2.31),
        (-0.94, -12.19, 1.31, 5.3, 14.23, 2.26), (2.96, 11.64, 1.35, 1.69, 9.3, 2.66), (-11.92, 1.69, 1.33, 3.15, 10.01, 2.81), (-4.59, 11.98, 1.35, 1.92, 10.03, 2.61),
        (5.18, 0.97, 1.08, -0.41, 11.29, 2.91), (-7.42, 8.34, 1.35, 2.63, 12.09, 2.34), (-9.66, -5.55, 1.35, 3.76, 14.55, 2.14), (-1.36, -12.44, 1.35, 4.53, 9.75, 2.57),
        (6.94, 6.06, 1.33, 0.87, 13.97, 2.45), (0.64, 12.96, 1.35, 1.7, 11.14, 2.8), (0.09, 3.1, 0.03, 1.34, 20.33, 3.57), (6.65, -7.41, 1.09, 6.01, 9.39, 3.03),
        (5.43, 7.88, 1.35, 1.03, 9.97, 2.31), (0.77, 3.26, 0.74, 0.99, 10.76, 3.67),
    ],
    ("full", 3): [
        (-0.78, -9.78, 1.35, 4.2, 14.77, 2.77), (10.97, -2.68, 1.35, 5.95, 11.98, 2.75), (2.58, 11.98, 1.35, 1.16, 10.47, 2.52), (-5.43, 11.73, 1.35, 1.48, 12.86, 2.56),
        (11.74, 5.55, 1.35, 0.97, 11.44, 2.23), (-8.01, 9.32, 1.35, 2.43, 10.64, 1.93), (9.82, -8.18, 1.35, 5.29, 10.96, 2.24), (4.93, -11.1, 1.35, 4.42, 11.32, 2.74),
        (-5.29, -8.86, 1.35, 3.71, 12.9, 2.63), (0.37, 12.93, 1.29, 1.37, 9.08, 2.82), (5.39, 11.59, 1.35, 0.86, 10.6, 2.41), (12.82, -1.07, 1.22, 6.17, 9.54, 2.9),
        (9.83, -7.59, 1.35, 6.2, 10.75, 2.53), (1.24, 0.14, 0.55, 0.1, 15.66, 3.65), (-5.56, 8.94, 1.35, 2.15, 10.66, 2.42), (-1.36, -12.44, 1.35, 4.53, 9.75, 2.57),
        (9.55, 4.47, 0.78, 0.26, 11.31, 3.41), (3.78, -7.93, 1.35, 5.07, 11.75, 2.21), (6.74, 9.93, 1.35, 0.81, 11.99, 2.13), (2.57, 5.96, 0.99, 1.3, 12.51, 2.79),
        (0.19, -6.87, 0.76, 4.01, 13.24, 3.69), (-7.06, -8.75, 1.34, 4.46, 13, 2.14),
    ],
    ("edge", 0): [
        (5.74, 11.43, 1.35, 1.43, 15.31, 2.58), (9.83, -7.59, 1.35, 6.2, 10.75, 2.53), (9.23, 6.2, 1.35, 0.73, 15.65, 1.93), (-11.6, 0.07, 1.35, 2.27, 14.47, 2.81),
        (2.54, 11.83, 1.35, 1.76, 15.45, 2.7), (-5.31, -6.51, 1.35, 3.6, 17.81, 2.58), (-4.75, 9.73, 1.33, 2.44, 13.85, 2.35), (1.85, -11.86, 1.35, 4.34, 9.38, 2.41),
        (5.72, -9.1, 1.32, 5.4, 9.06, 2.49), (5.84, 10.88, 1.35, 1.15, 15.96, 2.27), (-0.66, -9.8, 1.35, 4.02, 14.91, 2.09), (8.86, 5.27, 1.35, 0.45, 13.42, 2.35),
        (10.09, -4.06, 1.35, 6, 12.6, 2.16), (-8.68, 7.89, 1.34, 2.33, 13.96, 2.73),
    ],
    ("edge", 1): [
        (10.97, -2.68, 1.35, 5.95, 11.98, 2.75), (-11.92, 1.69, 1.33, 3.15, 10.01, 2.81), (7.39, -10.26, 1.35, 5.24, 9.06, 2.79), (3.95, 10.41, 0.86, 1.46, 9.49, 3.01),
        (0.61, -8.52, 1.35, 4.73, 12.36, 2.7), (-8.49, 7.21, 1.35, 2.02, 12.92, 2.09), (-11.9, -1.88, 1.31, 3.83, 12.53, 2.16), (-5.87, -10.71, 1.35, 4.33, 9.36, 2.58),
        (12.65, 2.88, 1.35, 0.41, 9.61, 1.98), (9.82, -8.18, 1.35, 5.29, 10.96, 2.24), (-1.7, 9.21, 1.35, 1.98, 9.09, 2.6), (-7.96, -8.61, 1.35, 4.03, 10.62, 1.95),
        (9.84, 1.54, 1.35, -0.16, 12.56, 2.58), (-7.85, 1.24, 1.35, 2.82, 14.9, 1.96),
    ],
    ("edge", 2): [
        (8.86, -9.37, 1.35, 6.03, 14.06, 2.38), (7.84, 8.03, 1.35, 0.71, 13.57, 2.57), (0.41, 9.75, 1.35, 2.2, 14.32, 2.6), (10.97, -2.68, 1.35, 5.95, 11.98, 2.75),
        (-10.22, 5.8, 1.35, 1.91, 16.42, 2.48), (4.93, 10.97, 1.35, 0.89, 12.61, 2.59), (-1.36, -12.44, 1.35, 4.53, 9.75, 2.57), (5.75, -11.17, 1.35, 5.22, 12.38, 2.07),
        (-6.4, -9.88, 1.35, 4.01, 13.59, 1.97), (-8.61, -0.62, 1.35, 3.75, 11.53, 2.58), (0.37, 12.93, 1.29, 1.37, 9.08, 2.82), (-12.79, 0.42, 1.35, 2.13, 9.58, 2.15),
        (9.84, 1.54, 1.35, -0.16, 12.56, 2.58), (4.93, -11.1, 1.35, 4.42, 11.32, 2.74),
    ],
    ("edge", 3): [
        (7.41, -8.07, 1.35, 5.56, 15.23, 2.53), (0.61, -8.52, 1.35, 4.73, 12.36, 2.7), (10.97, -2.68, 1.35, 5.95, 11.98, 2.75), (-8.59, -9.7, 1.35, 4, 9.17, 2.55),
        (-5.56, 8.94, 1.35, 2.15, 10.66, 2.42), (12.65, 2.88, 1.35, 0.41, 9.61, 1.98), (3.87, -9.49, 1.35, 5.34, 11.12, 2.24), (-1.2, 8.88, 0.76, 1.55, 11.78, 3.86),
        (-4.28, -11.5, 1.35, 4.5, 9.75, 2.47), (7.94, -5.48, 1.35, 5.69, 14.43, 2.2), (8.9, 4.03, 1.35, 0.16, 9.2, 2.7), (-5.85, -7.2, 1.35, 3.62, 14.46, 2.14),
        (1.24, 0.14, 0.55, 0.1, 15.66, 3.65), (12.21, -1.14, 1.26, 6.64, 10.11, 2.84),
    ],
}


def chance(*values):
    """hash() of ../shapes.mjs."""
    h, full = 0x9E3779B1, 0xFFFFFFFF
    for v in values:
        h = (h ^ v) * 0x85EBCA6B & full
        h ^= h >> 13
        h = h * 0xC2B2AE35 & full
        h ^= h >> 16
    return h / 2**32


def stand(variant, count):
    """Four tall crystals in the middle, thick ones that lean out, short ones round the foot."""
    seed = variant + 1
    for i in range(count):
        ring = 0 if i < 4 else 1 if i < 12 else 2
        turn = i * 2.399 + 0.5 * chance(seed, i, 1)
        lean = (0.16, 0.62, 0.95)[ring] + 0.22 * (chance(seed, i, 2) - 0.5)
        out = (2.6, 6.5, 11)[ring]
        long = (31, 25, 13)[ring] * (0.8 + 0.34 * chance(seed, i, 3))
        yield out * math.cos(turn), out * math.sin(turn), lean, turn, long, (3.5, 3.5, 2.6)[ring] * (0.82 + 0.4 * chance(seed, i, 4))


# ---------------------------------------------------------------- paint

# The baker stores every rectangle of texels in use once, 4 texels wider and
# higher, in rows of 8, 16, 32 or 64. So the crystals share a few that fit.
STRIP, HIGH, TIP, CAP, GAP, LOOKS = 12, 60, 12, 4, 2, 4  # texels, and looks per tone
TONES = {"pale": 1.5, "light": 0.5, "mid": -0.7, "deep": -2.1}  # steps along the ramp
# Neighboring sides differ, so that every edge shows from any direction.
SIDE = (0.95, -0.35, 0.35, -0.95, 0.0)


def paint():
    """One sheet: a row of sides and a row of tips for each color and tone."""
    row = HIGH + TIP + 2 * GAP
    wide, high = 64, 1024  # powers of two keep the corners on whole texels
    sheet, spots = np.zeros((high, wide, 3)), {}
    for c, (color, ramp) in enumerate(RAMPS.items()):
        steps = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in ramp], float)

        def shade(t):
            t = np.clip(t, 0, len(steps) - 1)
            return np.stack([np.interp(t, range(len(steps)), steps[:, k]) for k in range(3)], -1)
        for k, (tone, lift) in enumerate(TONES.items()):
            for look in range(LOOKS):
                rng = np.random.default_rng([k, look])
                x, y = GAP + look * (STRIP + GAP), GAP + (len(TONES) * c + k) * row
                v, u = np.mgrid[0:HIGH, 0:STRIP]
                h = 1 - (v + 0.5) / HIGH  # foot to shoulder
                # Deep at the foot, pale towards the tip.
                t = 0.0 + 4.3 * h**0.75 + lift * (0.45 + 0.55 * h)
                # One edge catches the light, the other one falls away.
                t += 1.3 * np.exp(-u / 1.1) - 0.9 * np.exp(-(STRIP - 1 - u) / 1.2)
                # Growth lines along the crystal, and cloudy flaws across it.
                t += rng.normal(0, 0.35, STRIP)[None] * (u > 0)
                for _ in range(4):
                    at, slope, wide_ = rng.uniform(0.1, 0.95) * HIGH, rng.uniform(-1.6, 1.6), rng.uniform(1.2, 3.5)
                    t += rng.choice([0.9, -0.7]) * np.exp(-(((v - at - slope * (u - STRIP / 2)) / wide_) ** 2))
                t += rng.normal(0, 0.28, t.shape)
                sheet[y:y + HIGH, x:x + STRIP] = shade(t)
                v, u = np.mgrid[0:TIP, 0:STRIP]
                t = 5.3 + 0.75 * lift + 1.5 * (1 - v / TIP) + 0.8 * np.exp(-u / 1.1) + rng.normal(0, 0.3, v.shape)
                sheet[y + HIGH + GAP:y + HIGH + GAP + TIP, x:x + STRIP] = shade(t)
                spots[color, tone, look] = (x, y)
    # The scene keeps 16 levels per channel. Ordered dots hide the steps.
    dots = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
    sheet += np.tile(dots, (high // 4 + 1, wide // 4 + 1))[:high, :wide, None] * 17
    sheet = np.round(np.clip(sheet, 0, 255) / 17) * 17
    image = bpy.data.images.new("crystals", wide, high, alpha=False)
    flat = np.ones((high, wide, 4), np.float32)
    flat[..., :3] = sheet[::-1] / 255
    image.pixels.foreach_set(flat.ravel())
    image.file_format = "PNG"
    image.pack()
    return image, spots


# ---------------------------------------------------------------- shape


class Cluster:
    def __init__(self, color, spots, size):
        self.color, self.spots, self.size = color, spots, size
        self.verts, self.faces, self.uvs = [], [], []

    def face(self, points, texels):
        first = len(self.verts)
        # Blender's axes: the map's y runs the other way.
        self.verts += [(p.x, -p.y, p.z / RISE) for p in points]
        self.faces.append(list(range(first, first + len(points)))[::-1])
        self.uvs += [(u / self.size[0], 1 - v / self.size[1]) for u, v in texels][::-1]

    def crystal(self, x, y, lean, turn, long, r, seed, blunt):
        rnd = random.Random(seed)
        axis = Vector((math.sin(lean) * math.cos(turn), math.sin(lean) * math.sin(turn), math.cos(lean)))
        across = axis.cross(Vector((0, 0, 1)) if axis.z < 0.9 else Vector((1, 0, 0))).normalized()
        over, root = axis.cross(across), Vector((x, y, -1))

        def at(j, h, k):
            a = j * math.tau / SIDES
            return root + axis * h + (across * math.cos(a) + over * math.sin(a)) * k * r
        # The first version ran from .76 of the length to a point. A slanted cut bevels it, with one
        # corner still at the point, so that craft stop where they did. The crystals between them
        # have room for the original's blunt ends.
        peak, shoulder, middle, slant = rnd.randrange(SIDES), *((0.86, 0.95, 0.035) if blunt else (0.76, 0.97, 0.03))
        cuts = [middle + slant * math.cos((j - peak) * math.tau / SIDES) for j in range(SIDES)]
        spin = rnd.randrange(SIDES)
        low = [at(j, 0, 0.8) for j in range(SIDES)]
        high = [at(j, long * shoulder, 1) for j in range(SIDES)]
        top = [at(j, long * h, 0.62 if blunt else (1 - h) / 0.24) for j, h in enumerate(cuts)]
        down = HIGH if long > 17 else 44  # a short crystal shows less of the dark foot
        for j in range(SIDES):
            n = (j + 1) % SIDES
            out = (high[j] + high[n]) / 2 - (root + axis * long * shoulder)
            light = 0.8 * out.normalized().z + SIDE[(j + spin) % SIDES]
            tone = "pale" if light > 0.75 else "light" if light > 0.05 else "mid" if light > -0.7 else "deep"
            u, v = self.spots[self.color, tone, rnd.randrange(LOOKS)]
            ends = (u + STRIP, u) if j % 2 else (u, u + STRIP)
            self.face([low[j], low[n], high[n], high[j]], [(ends[0], v + down), (ends[1], v + down), (ends[1], v), (ends[0], v)])
            v += HIGH + GAP
            self.face([high[j], high[n], top[n], top[j]], [(ends[0], v + TIP), (ends[1], v + TIP), (ends[1], v), (ends[0], v)])
        u, v = self.spots[self.color, "pale", rnd.randrange(LOOKS)]
        v += HIGH + GAP
        self.face([top[0], top[1], top[2], top[3]], [(u, v), (u + STRIP, v), (u + STRIP, v + CAP), (u, v + CAP)])
        self.face([top[0], top[3], top[4]], [(u, v), (u + STRIP, v + CAP), (u, v + CAP)])


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    image, spots = paint()
    look = bpy.data.materials.new("crystal")
    look.use_nodes = True
    look.use_backface_culling = False
    bsdf = look.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.25
    sheet = look.node_tree.nodes.new("ShaderNodeTexImage")
    sheet.image = image
    look.node_tree.links.new(sheet.outputs["Color"], bsdf.inputs["Base Color"])
    place = 0
    for color, tiles in TILES.items():
        for tile, shift in tiles.items():
            for variant in USED[tile]:
                kind, count = ("full", 23) if shift is None else ("edge", 15)
                sx, sy = shift or (0, 0)
                shape = Cluster(color, spots, image.size)
                for i, (x, y, *rest) in enumerate([*stand(variant, count), *FILL[kind, variant]]):
                    shape.crystal(x + sx, y + sy, *rest, seed=100 * variant + i, blunt=i >= count)
                name = f"crystal/{tile}/{variant}"
                mesh = bpy.data.meshes.new(name)
                mesh.from_pydata(shape.verts, [], shape.faces)
                mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", [a for uv in shape.uvs for a in uv])
                mesh.materials.append(look)
                ob = bpy.data.objects.new(name, mesh)
                ob.location = (60 * (place % 8), 60 * (place // 8), 0)
                bpy.context.collection.objects.link(ob)
                place += 1
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_apply=True, export_animations=False, export_normals=False)
    print(f"{OUT.name}: {place} clusters, {OUT.stat().st_size} bytes")


main()
