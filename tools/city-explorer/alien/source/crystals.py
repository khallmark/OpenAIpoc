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
    "teal": ["286959", "388e71", "4d9e82", "61b292", "71dbaa", "92e7b2", "aeebdf", "cffffb"],
    "green": ["308600", "49b60c", "59c310", "79c714", "9acf18", "bed71c", "dfdf24", "f4f27c"],
    "violet": ["693061", "8a4182", "9a4596", "aa4daa", "ba55ba", "cb69cb", "db8adb", "f6c8f6"],
}
# The original teal is the palest of the three.
LIFT = {"teal": 0.95, "green": 0.1, "violet": -0.4}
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
        (1.5, 10.77, 1.15, 1.5, 13.93, 3), (-4.4, 11.24, 0.84, 2.07, 9.15, 3.68), (2.97, -3.49, 0.41, 5.57, 18.87, 3.81), (4.34, 10.53, 1.09, 0.68, 11.97, 2.65),
        (-9.99, -0.6, 0.64, 3.02, 9.4, 3.75), (6.12, 0.05, 0.86, -0.34, 11.84, 3.43), (-7.92, 7.52, 1.15, 2.27, 13.67, 2.07), (0.78, 11.75, 1.15, 2.01, 13.5, 2.48),
        (-1.09, -10.62, 0.88, 3.54, 13.65, 3.06), (2.71, 2.29, 0.37, 0.55, 16.59, 3.52), (-0.21, 4.64, 1.13, 1.51, 20.91, 2.19), (4.9, 4.94, 1.15, 0.92, 14.71, 2.98),
        (-0.08, -4.05, 0.12, 4.88, 19.31, 3.48), (7.03, -5.85, 0.87, 5.76, 9.17, 3.1), (-2.97, 2.01, 0.5, 2.42, 14.35, 3.69), (-9.17, 5.37, 1.1, 2.67, 12.73, 2.56),
        (-9.56, -4.94, 0.29, 3.79, 9.96, 3.39), (4.4, 9.85, 0.7, 1.42, 10.72, 3.88), (2.99, -0.56, 0.54, 5.72, 20.34, 3.41), (0.28, -0.53, 0.03, 5.83, 21.88, 3.9),
        (9.69, 5.91, 0.95, 0.47, 9.6, 2.52), (0.39, 0.56, 0.7, 1, 16.72, 3.47),
    ],
    ("full", 1): [
        (2.28, 8.94, 0.67, 1.34, 9.19, 3.78), (-0.43, -11.9, 0.82, 4.65, 10, 3.17), (4.99, -7.49, 1.01, 5.62, 12.4, 3.22), (3.71, -11.07, 0.77, 5.39, 9.11, 3.83),
        (-3.64, -7.24, 0.62, 3.83, 9.29, 3.61), (3.5, -1.19, 0.3, 5.35, 15.87, 3.9), (7.66, 0.55, 0.9, -0.07, 9.78, 2.91), (-0.46, 0.47, 0.39, 2.28, 19.88, 3.73),
        (10.74, 6.6, 0.91, 0.03, 9.42, 2.01), (4.67, 1.72, 0.4, 1.21, 19.08, 2.38), (-4.02, 10.84, 0.73, 1.98, 9.27, 3.18), (4.24, 5.74, 0.59, 0.82, 12.98, 3.68),
        (-2.76, 1.31, 0.52, 2.71, 16.25, 3.77), (-0.76, 1.99, 0.14, 1.69, 20.88, 3.79), (-7.84, 2.18, 0.63, 2.84, 11.22, 3.48), (8.44, -7.62, 0.58, 5.07, 10.83, 3.71),
        (0.54, -4.93, 0.43, 5.1, 13.77, 2.81), (0.03, 0.48, 0.55, 1.98, 20.15, 3.5), (6.15, 3.01, 1.06, 0.38, 12.92, 2.89), (3.89, 6.87, 1.1, 0.99, 12.23, 2.94),
        (-0, 1.98, 0.37, 1.25, 19.72, 3.82), (3.17, -3.06, 0.36, 5.9, 16.05, 3.22),
    ],
    ("full", 2): [
        (-4.4, 11.24, 0.84, 2.07, 9.15, 3.68), (-2.88, -7.99, 0.73, 5.23, 11.35, 3.53), (6.13, -1.11, 0.98, 6.08, 10.45, 2.41), (3.56, 3.53, 0.96, 1.14, 9.65, 3.28),
        (3.71, -11.07, 0.77, 5.39, 9.11, 3.83), (-7.1, -9.52, 1.07, 3.57, 11.96, 2.6), (0.09, 3.1, 0.03, 1.34, 20.33, 3.57), (10.58, 4.61, 0.63, 0.67, 9.35, 3.35),
        (2.7, -0.29, 0.66, 5.15, 16.84, 3.57), (8.13, -5.98, 0.79, 5.55, 10.57, 3.45), (-0.33, 6.9, 0.75, 2, 14.77, 3.76), (-1.88, 1.26, 0.38, 2.37, 17.99, 3.42),
        (5.53, 9.68, 0.8, 0.33, 12.08, 2.4), (0.36, 0.28, 0.03, 0.53, 20.75, 3.49), (-5.04, -5.27, 0.83, 3.66, 14.91, 3.47), (-4.93, -7.22, 0.52, 4.43, 13.97, 3.16),
        (-2.33, 3.99, 0.39, 2.35, 16.86, 3.69), (0.77, 3.26, 0.74, 0.99, 10.76, 3.67), (1.79, -9.13, 0.95, 4.77, 10.1, 3.18), (7.48, -3.23, 0.87, 5.61, 10.4, 3.52),
        (0.41, -0.05, 0.73, 5.64, 16.15, 3.38), (-0.26, -4.01, 0.38, 5.12, 15.18, 3.64),
    ],
    ("full", 3): [
        (1.71, 9.48, 1.08, 1.93, 12.06, 3.11), (11.17, -5.07, 0.77, 6.19, 9.02, 3.83), (-0.17, -10.86, 0.84, 4.37, 9.12, 2.38), (9.69, 5.91, 0.95, 0.47, 9.6, 2.52),
        (3.95, 10.41, 0.86, 1.46, 9.49, 3.01), (1.24, 0.14, 0.55, 0.1, 15.66, 3.65), (-4.02, 10.84, 0.73, 1.98, 9.27, 3.18), (-3.46, -11.55, 0.78, 4.51, 9.12, 2.24),
        (0.82, -4.93, 1.15, 4.64, 13.97, 2.46), (8.78, -2.66, 1.15, 6.33, 13.66, 1.94), (-1.69, 12, 0.86, 1.71, 9.54, 3.41), (-3.93, 1.61, 0.53, 2.5, 19.12, 2.95),
        (2.17, 5.22, 0.63, 0.71, 11.03, 3.67), (-9.53, -6.75, 0.61, 3.64, 9.09, 3.75), (8.22, 2.29, 0.74, -0.21, 14.39, 3.62), (3.69, 11.35, 0.97, 1.7, 11.16, 1.9),
        (-1.15, 2.64, 0.13, 1.83, 21.9, 3.49), (0.53, 0.27, 0.46, 0.36, 16.25, 3.89), (-2.15, 8.17, 1.15, 1.73, 14.25, 2.67), (1.78, -0.96, 0.33, 5.88, 14.65, 3.85),
        (-5.02, -9.09, 0.78, 3.56, 10.31, 3.63), (-8.55, -7.83, 1.02, 3.85, 10.93, 2.47),
    ],
    ("edge", 0): [
        (-4.29, 11.76, 1.15, 0.98, 19.3, 2.66), (9.84, -4.26, 0.93, 6.39, 9.66, 2.9), (-8.69, -5.12, 1.15, 3.66, 14.07, 2.04), (8.55, 8, 0.97, 0.38, 10.67, 1.98),
        (-7.92, 4.07, 1.15, 2.77, 14.62, 2.49), (2.2, 12.48, 1.15, 1.39, 15.67, 2.68), (-4.58, -9.61, 1.11, 4.6, 12.6, 1.93), (7.03, -5.85, 0.87, 5.76, 9.17, 3.1),
        (-7.92, 7.52, 1.15, 2.27, 13.67, 2.07), (2.97, -3.49, 0.41, 5.57, 18.87, 3.81), (4.15, 9.14, 1.06, 1.65, 12.31, 2.61), (-10.16, 5.12, 1.15, 2.5, 13.73, 2.29),
        (-2.97, 2.01, 0.5, 2.42, 14.35, 3.69), (-1.14, -3.87, 0.23, 3.79, 16.4, 3.48),
    ],
    ("edge", 1): [
        (11.17, -5.07, 0.77, 6.19, 9.02, 3.83), (3.95, 10.41, 0.86, 1.46, 9.49, 3.01), (-9.11, -1.54, 1.11, 3.65, 13.21, 2.65), (0.78, -7.87, 0.85, 5.14, 9.22, 3.36),
        (-4.02, 10.84, 0.73, 1.98, 9.27, 3.18), (-1.72, -10.57, 0.82, 4.52, 10.85, 2.65), (6.32, -8.79, 0.9, 5.9, 9.58, 3.17), (8.87, 1.9, 1.15, 0.23, 13.53, 1.98),
        (-8.39, 3.44, 0.94, 2.6, 10.58, 2.95), (-4.14, -5.11, 0.77, 3.79, 10.15, 3.47), (3.5, -1.19, 0.3, 5.35, 15.87, 3.9), (-0.46, 0.47, 0.39, 2.28, 19.88, 3.73),
        (0.89, 10.69, 0.72, 1.51, 9.93, 3.27), (5.25, 7.47, 0.25, 1.42, 11.86, 3.62),
    ],
    ("edge", 2): [
        (12.3, -3.26, 0.98, 5.9, 10.33, 3.3), (4.6, 8.98, 1.07, 1.52, 13.62, 2.95), (-5.85, 10.7, 1.15, 2.26, 13.48, 2.4), (8.6, 7.38, 0.95, 0.45, 10.89, 3.1),
        (-1.69, 12, 0.86, 1.71, 9.54, 3.41), (-3.22, -10.25, 0.99, 4.44, 11.55, 2.41), (-10.65, 1.3, 0.68, 2.74, 10.65, 3.05), (6.32, -8.79, 0.9, 5.9, 9.58, 3.17),
        (12.66, 0.81, 0.86, 0.16, 10.07, 3.3), (-4.3, 10.78, 0.7, 1.97, 15.04, 3.5), (-7.17, -5.19, 1.15, 3.79, 13.56, 2.84), (-1.55, -7.31, 0.68, 4.91, 9.56, 3.88),
        (-0.6, 12.01, 0.63, 1.62, 13.29, 3.15), (0.09, 3.1, 0.03, 1.34, 20.33, 3.57),
    ],
    ("edge", 3): [
        (12.3, -3.26, 0.98, 5.9, 10.33, 3.3), (-0.17, -10.86, 0.84, 4.37, 9.12, 2.38), (-1.2, 8.88, 0.76, 1.55, 11.78, 3.86), (9.42, -6.56, 0.87, 5.91, 10.76, 3.2),
        (-4.02, 10.84, 0.73, 1.98, 9.27, 3.18), (-8.39, -6.8, 0.87, 4.37, 9.16, 3.52), (1.24, 0.14, 0.55, 0.1, 15.66, 3.65), (10.84, 2.16, 0.65, 0.16, 10.08, 3.27),
        (2.46, 6.82, 0.03, 1.56, 10.27, 3.39), (-7.69, 6.38, 0.76, 2.05, 10.56, 3.89), (0.22, -4.11, 0.2, 4.62, 9.55, 3.69), (-3.93, 1.61, 0.53, 2.5, 19.12, 2.95),
        (8.3, -6.54, 1.03, 5.71, 11.35, 2.43), (1.02, 9.76, 0.6, 1.94, 12.99, 3.28),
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
                t = LIFT[color] + 4.3 * h**0.75 + lift * (0.45 + 0.55 * h)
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
                t = 5.3 + 0.5 * LIFT[color] + 0.75 * lift + 1.5 * (1 - v / TIP) + 0.8 * np.exp(-u / 1.1) + rng.normal(0, 0.3, v.shape)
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
