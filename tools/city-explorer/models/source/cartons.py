"""Cardboard cartons for the factories and warehouses, alone or stacked in twos.

The maps place over ten thousand, so a plain stack has only 26 triangles.
Undersides are left out, as a carton always stands on something. The printed
marks are painted into the texture, so they add no triangles.
"""

import math

import bpy

import kit

SIZE, HIGH = 20.4, 16.25
CARD, SHADED = "card.paint", "shaded.paint"
# Two sides are a shade darker, or the upright edges vanish in flat light.
COLORS = {CARD: 0x967159, SHADED: 0x735643, "lid.paint": 0x966949, "inside.dark": 0x614128, "tape.grip": 0x654934}
RING, LINING, STEM = 0xCFAA5D, 0xAA9A86, 0x412414


class Pile:
    """Flat faces in map axes: x and y along the tile, z up."""

    def __init__(self):
        self.points, self.faces, self.slots = [], [], []
        self.at, self.turn, self.base = (0, 0), 0, 0
        self.marks = {}  # material slot: (card color, placing of the mark)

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

    def side(self, turn, points, slot):
        """Points (x, z) on the side that faces y, turned about the middle."""
        h, s, k = self.half, *((0, 1), (1, 0), (0, -1), (-1, 0))[turn // 90]
        self.face([(k * x - s * h, s * x + k * h, z) for x, z in points], (-s, k, 0), slot)


def carton(p, last, at=(0, 0), turn=0.0, size=SIZE, marks=(), torn=False):
    h = p.half = size / 2
    p.at, p.turn = at, turn
    for side in (0, 90, 180, 270):
        if torn and side == 0:
            tear(p)
        else:
            slot = SHADED if side % 180 else CARD
            p.side(side, [(-h, 0), (h, 0), (h, HIGH), (-h, HIGH)], stamp(p, side, slot) if side in marks else slot)
    p.face([(-h, -h, HIGH), (h, -h, HIGH), (h, h, HIGH), (-h, h, HIGH)], (0, 0, 1), "lid.paint")
    if last:
        tape(p, marks)
    p.base += HIGH


def tape(p, marks):
    """One strip seals the lid flaps and laps over both ends, stopping short of a mark."""
    w, o, top = 0.75, p.half + 0.05, HIGH + 0.08
    p.face([(-o, -w, top), (o, -w, top), (o, w, top), (-o, w, top)], (0, 0, 1), "tape.grip")
    for e, side in ((-o, 90), (o, 270)):
        lap = HIGH - (0.7 if side in marks else 2.6)
        p.face([(e, -w, lap), (e, w, lap), (e, w, top), (e, -w, top)], (e, 0, 0), "tape.grip")


def stamp(p, side, card):
    """A material of its own for a printed side. The floor hides the lowest 3.3
    units of a carton, so a bottom one has its mark a little smaller and higher."""
    middle, scale = (7.5, 1) if p.base else (9.65, 0.9)
    a = math.radians(p.turn + side)
    along = (math.cos(a), -math.sin(a), 0)
    slot = f"mark{len(p.marks)}.paint"
    p.marks[slot] = COLORS[card], (along, p.at[0] * along[0] - p.at[1] * along[1], p.base + middle, scale)
    return slot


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
    "carton-single-marked": ("21F17 23F212 22F164", dict(ASKEW, marks=[270])),
    "carton-stack-base-marked-askew": ("21F1 23F196 26F216", dict(ASKEW, marks=[0, 270]), dict(at=(1.4, 0.25))),
    "carton-stack-top-marked": ("21F2 22F167", dict(at=(-0.2, 0.6)), dict(at=(0.75, 1.45), marks=[0])),
    "carton-stack-base-marked": ("21F4", dict(at=(-0.2, 1), marks=[0]), dict(at=(-0.3, 0.35))),
    "carton-stack-side-marked": ("21F10 22F157 23F205 26F225", dict(ASKEW, marks=[270]), dict(at=(-1, -0.6))),
    "carton-stack-top-left": ("21F3 23F198", dict(at=(-0.1, 0.95)), dict(at=(-1.65, 0.55))),
    "carton-stack-top-back": ("21F7 22F172", dict(at=(0.3, 1.65)), dict(at=(1.65, -0.2))),
    "carton-stack-top-back-left": ("21F8 22F168", dict(at=(0.5, 0.6)), dict(at=(-1.65, 0))),
    "carton-stack-base-right": ("21F9 22F156", dict(at=(1.65, 0.35)), dict(at=(0.4, 0.4))),
    "carton-stack-top-twisted": ("21F6 22F171", ASKEW, TWISTED),
    "carton-stack-top-torn": ("21F5", dict(ASKEW, marks=[270]), dict(TWISTED, torn=True)),
}


def card(n, color, rough):
    """Plain board: a soft drift in tone and a fine grain that only the light shows."""
    tone = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.16, 3), 0.35, 0.68), 0.12), color, n.mix(1.0, color, (0.72, 0.72, 0.72), "MULTIPLY"))
    return tone, rough, (n.noise(2.6, 3), 0.05)


def printed(along, center, middle, scale):
    """Card with the mark on it: a ring lined in gray, broken at the foot by a
    notched wedge. x runs both ways from the middle of the mark, y up."""
    def custom(n, color, rough):
        tone, rough, grain = card(n, color, rough)
        u = n.new("VectorMath", {0: n.pos, 1: along}, operation="DOT_PRODUCT").outputs["Value"]
        z = n.new("SeparateXYZ", {0: n.pos}).outputs["Z"]
        x = n.math("ABSOLUTE", n.math("DIVIDE", n.math("SUBTRACT", u, center), scale))
        y = n.math("DIVIDE", n.math("SUBTRACT", z, middle), scale)

        def disc(a, b):
            p, q = n.math("DIVIDE", x, a), n.math("DIVIDE", y, b)
            far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", p, p), n.math("MULTIPLY", q, q)))
            return n.math("SUBTRACT", 1, n.ramp(far, 1 - 0.1 / b, 1 + 0.1 / b))

        def above(start, slope):
            line = n.math("ADD", n.math("MULTIPLY", x, slope), start)
            return n.ramp(n.math("SUBTRACT", y, line), -0.1, 0.1)

        def between(low, high):
            return n.math("MULTIPLY", above(*low), n.math("SUBTRACT", 1, above(*high)))

        out = n.mix(disc(7.7, 6.3), tone, kit.rgb(RING))
        out = n.mix(disc(5.5, 4.5), out, kit.rgb(LINING))
        out = n.mix(between((-6.9, 2.17), (0.65, 0.53)), out, tone)
        out = n.mix(between((-6.7, 6.2), (-1.1, 0)), out, kit.rgb(STEM))
        return out, rough, grain
    return custom


def model(name):
    sprites, *boxes = CARTONS[name]

    def build():
        p = Pile()
        for i, box in enumerate(boxes):
            carton(p, i == len(boxes) - 1, **box)
        used = [s for s in [*COLORS, *p.marks] if s in p.slots]
        mesh = bpy.data.meshes.new("cartons")
        mesh.from_pydata(p.points, [], p.faces)
        for slot in used:
            color, paint = COLORS.get(slot), card if slot in (CARD, SHADED, "lid.paint") else None
            if slot in p.marks:
                color, place = p.marks[slot]
                paint = printed(*place)
            # A bevel in the normal map softens the edges without triangles.
            mesh.materials.append(kit.material(f"{name}.{slot}", color, rough=0.42 if slot == "tape.grip" else 0.9,
                                               bevel=0.18 if paint else 0, custom=paint))
        mesh.polygons.foreach_set("material_index", [used.index(s) for s in p.slots])
        item = bpy.data.objects.new("cartons", mesh)
        bpy.context.scene.collection.objects.link(item)
        kit.bake([item], 512)

    inferred = ["far sides", "tape over the edges"] + (["interior"] if boxes[-1].get("torn") else [])
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": sprites.split(), "inferred": inferred}


MODELS = {name: model(name) for name in CARTONS}
