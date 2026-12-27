"""The strut panels of the factories, the warehouses and the works: a steel wall with a
punched girder along one edge and two coloured recesses between its struts.

Sprites 19L17-19, 19R17-19 and their like in eight more tilesets, and those of the
Appliances Factory again on construction sites. A lower panel has the girder at the top
and may stand on feet. An upper panel is the same one upside down, so two girders meet
where one storey ends and the next begins.

One file holds every panel, as a board of samples with one tile for each: a column for
each colour, and a row each for the lower panel with feet at a right wall, the one at a
left wall, the lower panel without feet, and the upper one. They share one frame and one
picture of it. The maps draw a single tile.

A panel runs along x. Struts stand on the middle and on both ends, where the next panel
has the other half, so a run goes on without a seam. The recesses of the front lean: they
lie deepest at the girder and come forward to the open edge, where they meet the panel of
the next storey.

No sprite shows the back. The maps stand trusses in the same tile as a panel, whose bars
end in the plane of its outside. So the back is closed a hair beyond that plane, and its
struts and girder stand out from there by half a step.

The original puts each foot on one side of its strut. At a left wall that is the other
side, seen from the front."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# These panels meet the next tile's exactly.
E = 12
TOP = 19.998
# The face, counted from the tile's edge, the closed back, and the struts on the back.
FACE, SHEET, REAR = 3.0, -0.06, -0.55
# The girder's lower edge, and the sides of the recess right of the middle strut.
GIRDER, NEAR, FAR = 13.5, 1.5, 10.5
# The front recesses: how far their sides and head slope inward, and the depth at both
# ends. Those of the back are shallow and even. They are narrower too, for nothing there
# hides a part of the colour.
SLOPE, HEAD, SHALLOW, DEEP = 1.5, 0.8, 1.2, 2.4
NARROW = 1.4
# Panels stand this far apart on the board, so that a tile takes nothing from the next.
APART = 30
# The grey lies between the sprites of left and right walls. The two tilesets whose
# recesses shine have a colour for each side. Those are listed with their strength and
# take no picture.
COLOURS = (
    ("rust", 0x8A5538), ("blue", 0x4D69A6), ("grey", 0x454B46), ("red", 0x82201C), ("teal", 0x007969),
    ("green", 0x418A71), ("olive", 0x8E7928),
    ("navy", 0x0C1879, 0.35), ("cobalt", 0x3449CB, 0.5), ("amber", 0xCBAA2C, 0.75), ("yellow", 0xEBD718, 0.5),
)
# The rows of the board. The first two have feet, to the right and to the left of a strut.
ROWS = 4
PLAIN, UPPER = 2, 3


def recess(side, front=True):
    """The corners of a recess: its rim on the face, and the rim of its floor."""
    face, slope, head, low, high = (FACE, SLOPE, HEAD, FACE - SHALLOW, FACE - DEEP) if front else (REAR, 0.45, 0.3, SHEET, SHEET)
    near, far = (NEAR, FAR) if front else (NEAR + NARROW, FAR - NARROW)
    rim = [(near, face, 0), (far, face, 0), (far, face, GIRDER), (near, face, GIRDER)]
    floor = [(near + slope, low, 0), (far - slope, low, 0), (far - slope, high, GIRDER - head), (near + slope, high, GIRDER - head)]
    return [[(x * side, y, z) for x, y, z in ring] for ring in (rim, floor)]


def punched(n, c, r):
    """Two staggered rows of round holes in the girder, four units apart."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    flat = n.math("GREATER_THAN", n.math("ABSOLUTE", n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs[1]), 0.95)
    hole = rim = 0.0
    for height, shift in ((18.1, 0.0), (15.7, 2.0)):
        across = n.math("MULTIPLY", n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("DIVIDE", n.math("ADD", x, shift), 4), 100.5)), 0.5), 4)
        up = n.math("SUBTRACT", z, height * TALL)
        far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", across, across), n.math("MULTIPLY", up, up)))
        hole = n.math("MAXIMUM", hole, n.math("SUBTRACT", 1.0, n.ramp(far, 0.85, 1.1)))
        rim = n.math("MAXIMUM", rim, n.math("SUBTRACT", 1.0, n.ramp(far, 1.25, 1.55)))
    hole, rim = (n.math("MULTIPLY", v, flat) for v in (hole, rim))
    # Paint is worn off the edges of the recesses. Blender's y runs the other way.
    half = n.math("SUBTRACT", (FAR - NEAR) / 2, n.math("MULTIPLY", n.math("GREATER_THAN", y, 0), NARROW))
    aside = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("ABSOLUTE", x), 6))
    beside = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", aside, half)), 0.12, 0.4))
    beside = n.math("MULTIPLY", beside, n.math("LESS_THAN", z, GIRDER * TALL))
    over = n.math("SUBTRACT", 1.0, n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", z, GIRDER * TALL)), 0.12, 0.4))
    over = n.math("MULTIPLY", over, n.math("LESS_THAN", aside, half))
    worn = n.math("MULTIPLY", n.math("MAXIMUM", beside, over), n.ramp(n.noise(0.9, 3), 0.3, 0.6))
    c = n.mix(n.math("MULTIPLY", worn, 0.6), c, rgb(0xB4B4B2))
    # The front recesses darken with their depth.
    within = n.math("MULTIPLY", n.math("LESS_THAN", aside, half), n.math("LESS_THAN", z, GIRDER * TALL))
    c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", within, n.ramp(y, 0.3 - FACE, 1.8 - FACE)), 0.7), c, rgb(0x2C2A2C))
    c = n.mix(n.math("MULTIPLY", rim, 0.55), c, rgb(0x9EA69E))
    c = n.mix(hole, c, rgb(0x151517))
    # The rim is pressed in, and the hole goes on from there.
    return c, n.math("ADD", r, n.math("MULTIPLY", hole, 0.35)), (n.math("SUBTRACT", 1.0, n.math("MULTIPLY", n.math("ADD", rim, hole), 0.5)), 0.5)


def frame(steel):
    """All of a panel but the floors of its recesses."""
    k = Plan("frame")
    inside = (0, 1, 10)
    for face in (FACE, REAR):
        near, far = (recess(1, face == FACE)[0][i][0] for i in (0, 1))
        k.face([(x, face, GIRDER) for x in (-E, -far, -near, near, far, E)] + [(E, face, TOP), (-E, face, TOP)], inside, steel)
        for a, b in ((-E, -far), (-near, near), (far, E)):
            k.face([(a, face, 0), (b, face, 0), (b, face, GIRDER), (a, face, GIRDER)], inside, steel)
        for side in (-1, 1):
            rim, floor = recess(side, face == FACE)
            for i in (1, 2, 3):
                j = (i + 1) % 4
                band = [rim[i], rim[j], floor[j], floor[i]]
                # Every slope faces the open middle of its recess.
                at = [sum(p[a] for p in band) / 4 for a in range(3)]
                k.face(band, [2 * v - m for v, m in zip(at, (6 * side, face, 6))], steel)
    # The open edge follows the recesses of both sides.
    edge = lambda front: [(-E, front, 0)] + [p for side in (-1, 1) for p in notch(side, front == FACE)] + [(E, front, 0)]
    k.face(edge(FACE) + edge(REAR)[::-1], (0, 1, 1), steel)
    k.face([(-E, REAR, TOP), (E, REAR, TOP), (E, FACE, TOP), (-E, FACE, TOP)], inside, steel)
    for x in (-E, E):
        k.face([(x, REAR, 0), (x, FACE, 0), (x, FACE, GIRDER), (x, FACE, TOP), (x, REAR, TOP), (x, REAR, GIRDER)], inside, steel)
    return k


def notch(side, front):
    rim, floor = recess(side, front)
    return [rim[0], floor[0], floor[1], rim[1]][::side]


def floors(name, ink):
    k = Plan(name)
    for front in (True, False):
        for side in (-1, 1):
            k.face(recess(side, front)[1], (6 * side, 0.2, 6), ink)
    return k


def feet(steel, way):
    """Wedges on the floor, one on a side of every strut. A wall that meets this one in a
    corner hides the first."""
    k = Plan("foot_right" if way > 0 else "foot_left")
    for x in (-E, 0):
        ring = lambda u: [(u * way, y, z) for y, z in ((FACE, 1.2), (7.6, 1.2), (7.6, 2.7), (FACE, 4.5))]
        a, b = ring(x + 0.1), ring(x + 1.35)
        middle = ((x + 0.8) * way, 4, 2)
        with k.part():
            k.face(a, middle, steel)
            k.face(b, middle, steel)
            for i in (1, 2):
                k.face([a[i], a[i + 1], b[i + 1], b[i]], middle, steel)
    return k


def finish(k):
    ob = k.mesh.object()
    ob.data.set_sharp_from_angle(angle=math.radians(38))
    return ob


def panels():
    # Panels meet their neighbours, so a rounded edge would draw a groove at every tile.
    f = Finish("strut-panels", bevel=0)
    steel = f.steel("steel", 0x6E6B6C, 0.46, 0.35, custom=punched, vary=(0x5F5E61, 0.35, 0.5), grime=(0x4A4744, 0.45))
    shoe = f.steel("foot", 0x85837F, 0.46, 0.35, grime=(0x414141, 0.4))
    iron, shoes = finish(frame(steel)), [finish(feet(shoe, way)) for way in (1, -1)]
    plates, lamps = [], []
    for name, hexa, *shine in COLOURS:
        if shine:
            ink = material(f"strut-panels.{name}.glow", hexa, glow=shine[0]).name
            lamps.append(ink)
        else:
            ink = f.paint(name, hexa, 0.5, vary=(0x3A3A3A, 0.3, 0.16), grime=(0x202024, 0.5))
        plates.append(finish(floors(name, ink)))

    # For the bake every painted plate has a frame of its own, clear of all others, so
    # that no neighbour shades the ends. The shining ones stand aside too.
    painted = len(COLOURS) - len(lamps)
    for i, ob in enumerate(plates):
        ob.matrix_world = Matrix.Translation((48 * i, 0, 0))
        if 0 < i < painted:
            place(iron, f"rig_{i}", (48 * i, 0, 0))
    for i, ob in enumerate(shoes):
        ob.matrix_world = Matrix.Translation((0, 48 * (i + 1), 0))
    bpy.context.view_layer.update()
    bake([iron, *shoes, *plates[:painted]], 512, occlusion=3.0, margin=4)
    for ink in lamps:
        publish(bpy.data.materials[ink], PAINT[ink], {})
    for ob in [o for o in bpy.context.scene.objects if o.name.startswith("rig_")]:
        bpy.data.objects.remove(ob)

    used = {}

    def put(ob, i, row, up=0, turn=Matrix()):
        n = used[ob] = used.get(ob, -1) + 1
        spot = (APART * i, -APART * row, up * TALL)
        (place(ob, f"{ob.name}_{n:02}") if n else ob).matrix_world = Matrix.Translation(spot) @ turn

    for i, plate in enumerate(plates):
        for row in range(ROWS):
            for ob in (iron, plate):
                # Upside down, a panel turns about the line of sight.
                put(ob, i, row, *((TOP, Matrix.Rotation(pi, 4, "Y")) if row == UPPER else ()))
            if row < PLAIN:
                put(shoes[row], i, row)


COVERS = "19L17-19 19R17-19 20L17-19 20R17-19 21L32-34 21R32-34 22L31-33 22R32-34 23L33-34 23R32-34 25L29-31 25R30-32 26L29-31 26R31-33 30L33-35 30R33-35 33L28-30 33R27-29"
MODELS = {"strut-panels": entry(panels, COVERS, "far side", "underside")}
