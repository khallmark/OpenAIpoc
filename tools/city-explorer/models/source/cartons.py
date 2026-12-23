"""Cardboard cartons for the factories and warehouses, alone or stacked in twos.

The maps place over ten thousand, so a plain stack has only 26 triangles.
Undersides are left out, as a carton always stands on something.
"""

import math

import bpy

import kit

SIZE, HIGH = 20.4, 16.25
CARD, SHADED = "card.paint", "shaded.paint"
# Two sides are a shade darker, or the upright edges vanish in flat light.
COLORS = {CARD: 0x967159, SHADED: 0x735643, "lid.paint": 0x966949, "ring.paint": 0xCFAA5D, "lining.paint": 0xAA9A86,
          "stem.paint": 0x412414, "inside.dark": 0x614128, "tape.grip": 0x654934}


class Pile:
    """Flat faces in map axes: x and y along the tile, z up."""

    def __init__(self):
        self.points, self.faces, self.slots = [], [], []
        self.at, self.turn, self.base = (0, 0), 0, 0

    def face(self, points, out, slot):
        """`out` is any direction the face looks towards, before turning."""
        a, b, c = points[:3]
        u, v = ([q - p for p, q in zip(a, w)] for w in (b, c))
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if sum(p * q for p, q in zip(n, out)) < 0:
            points = points[::-1]
        s, k = math.sin(math.radians(self.turn)), math.cos(math.radians(self.turn))
        first = len(self.points)
        for x, y, z in points:
            # Maps are mirrored: their y runs towards Blender's -Y, which is forward.
            self.points.append((self.at[0] + k * x - s * y, -(self.at[1] + s * x + k * y), self.base + z))
        for i in range(1, len(points) - 1):
            self.faces.append((first, first + i + 1, first + i))
            self.slots.append(slot)

    def side(self, turn, points, slot, layer=0.0):
        """Points (x, z) on the side that faces y, turned about the middle."""
        h, s, k = self.half + layer, *((0, 1), (1, 0), (0, -1), (-1, 0))[turn // 90]
        self.face([(k * x - s * h, s * x + k * h, z) for x, z in points], (-s, k, 0), slot)


def carton(p, last, at=(0, 0), turn=0.0, size=SIZE, mark=None, torn=False):
    h = p.half = size / 2
    p.at, p.turn = at, turn
    for side in (0, 90, 180, 270):
        if torn and side == 0:
            tear(p)
        else:
            p.side(side, [(-h, 0), (h, 0), (h, HIGH), (-h, HIGH)], SHADED if side % 180 else CARD)
    p.face([(-h, -h, HIGH), (h, -h, HIGH), (h, h, HIGH), (-h, h, HIGH)], (0, 0, 1), "lid.paint")
    if mark is not None:
        stamp(p, mark)
    if last:
        tape(p)
    p.base += HIGH


def tape(p):
    """One strip seals the lid flaps and laps over both ends."""
    w, o, top, lap = 0.75, p.half + 0.05, HIGH + 0.08, HIGH - 2.6
    p.face([(-o, -w, top), (o, -w, top), (o, w, top), (-o, w, top)], (0, 0, 1), "tape.grip")
    for e in (-o, o):
        p.face([(e, -w, lap), (e, w, lap), (e, w, top), (e, -w, top)], (e, 0, 0), "tape.grip")


def stamp(p, turn):
    """The printed mark: a ring lined in gray, broken at the foot by a notched wedge."""
    def disc(a, b):
        return [(a * math.cos(t), 7.5 + b * math.sin(t)) for t in (math.pi * (2 * i + 1) / 8 for i in range(8))]

    p.side(turn, disc(8, 6.5), "ring.paint", 0.05)
    p.side(turn, disc(5.7, 4.65), "lining.paint", 0.1)
    for e in (-1, 1):
        p.side(turn, [(e * 4.6, 10.6), (0, 8.15), (0, 0.6)], SHADED if turn % 180 else CARD, 0.15)
    p.side(turn, [(-0.9, 6.4), (0.9, 6.4), (0, 0.8)], "stem.paint", 0.2)


def tear(p):
    """The lower front is ripped out, with one flap left hanging. Two panels
    that meet inside stand for the dark interior."""
    h, s, z = p.half, 2 * p.half, HIGH
    a, b, left, A, B, C, D, right = [(x * s, y * z) for x, y in (
        (-0.5, 1), (0.5, 1), (-0.5, 0.35), (-0.31, 0.6), (-0.23, 0.81), (0.165, 0.8), (0.2, 0.49), (0.5, 0.2))]
    for piece in ((a, left, A), (a, A, B), (a, B, C), (a, C, b), (b, C, D), (b, D, right)):
        p.side(0, piece, CARD)
    for e in (-h, h):
        p.face([(e, h, 0), (0, h - 9, 0), (0, h - 9, z - 0.16), (e, h, z - 0.16)], (-e, h, 0), "inside.dark")
    p.face([(-0.12 * s, h, 0.81 * z), (*C[:1], h, C[1]), (0.1 * s, h + 0.5, 0.36 * z)], (0, 1, 0), "lid.paint")


# The art turns the upper box of the last two about 30 degrees. That would leave
# the tile, so it turns 20 and is a little smaller.
ASKEW, TWISTED = dict(turn=9.8), dict(at=(0.05, 0.05), turn=-20, size=18.6)
# id: (sprites, boxes from the floor up)
CARTONS = {
    "carton-single": ("21F16 22F163", dict(at=(0.6, 0.6))),
    "carton-single-marked": ("21F17 23F212 22F164", dict(ASKEW, mark=270)),
    "carton-stack-base-marked-askew": ("21F1 23F196 26F216", dict(ASKEW, mark=0), dict(at=(1.4, 0.25))),
    "carton-stack-top-marked": ("21F2 22F167", dict(at=(-0.2, 0.6)), dict(at=(0.75, 1.45), mark=0)),
    "carton-stack-base-marked": ("21F4", dict(at=(-0.2, 1), mark=0), dict(at=(-0.3, 0.35))),
    "carton-stack-side-marked": ("21F10 22F157 23F205 26F225", dict(ASKEW, mark=270), dict(at=(-1, -0.6))),
    "carton-stack-top-left": ("21F3 23F198", dict(at=(-0.1, 0.95)), dict(at=(-1.65, 0.55))),
    "carton-stack-top-back": ("21F7 22F172", dict(at=(0.3, 1.65)), dict(at=(1.65, -0.2))),
    "carton-stack-top-back-left": ("21F8 22F168", dict(at=(0.5, 0.6)), dict(at=(-1.65, 0))),
    "carton-stack-base-right": ("21F9 22F156", dict(at=(1.65, 0.35)), dict(at=(0.4, 0.4))),
    "carton-stack-top-twisted": ("21F6 22F171", ASKEW, TWISTED),
    "carton-stack-top-torn": ("21F5", ASKEW, dict(TWISTED, torn=True)),
}


def card(n, color, rough):
    """Plain board: a soft drift in tone and a fine grain that only the light shows."""
    tone = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.16, 3), 0.35, 0.68), 0.12), color, n.mix(1.0, color, (0.72, 0.72, 0.72), "MULTIPLY"))
    return tone, rough, (n.noise(2.6, 3), 0.05)


def model(name):
    sprites, *boxes = CARTONS[name]

    def build():
        p = Pile()
        for i, box in enumerate(boxes):
            carton(p, i == len(boxes) - 1, **box)
        used = [s for s in COLORS if s in p.slots]
        mesh = bpy.data.meshes.new("cartons")
        mesh.from_pydata(p.points, [], p.faces)
        for slot in used:
            board = slot in (CARD, SHADED, "lid.paint")
            # A bevel in the normal map softens the edges without triangles.
            mesh.materials.append(kit.material(f"{name}.{slot}", COLORS[slot], rough=0.42 if slot == "tape.grip" else 0.9,
                                               bevel=0.18 if board else 0, custom=card if board else None))
        mesh.polygons.foreach_set("material_index", [used.index(s) for s in p.slots])
        item = bpy.data.objects.new("cartons", mesh)
        bpy.context.scene.collection.objects.link(item)
        kit.bake([item], 512)

    inferred = ["far sides", "tape over the edges"] + (["interior"] if boxes[-1].get("torn") else [])
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": sprites.split(), "inferred": inferred}


MODELS = {name: model(name) for name in CARTONS}
