"""The Senate's gallery rail: cream stone with gilt mouldings on top of smoked
glass. Nothing in it is a lamp. The map keeps drawing the glass, which is clear,
and the rail covers the painted one above it. The glass stands at x=0 and the
gallery lies toward +x; y=0 is the middle of the tile. The back reaches just past
the glass, and a slim channel under the rail covers the foot of the painted one.
Heights are map steps, and the top is that of the original part."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]
HALF = 12
TOP = 13.5

# Bands of the outline from the back edge over the top and down the front, then up
# the back. Each one shares its ends with its neighbours, where the edge is sharp.
# The top is flat, so that nothing stands out of it where two rails cross.
OUTLINE = [
    ("gilt", [(-0.12, 12.8), (-0.18, 13.1), (-0.12, 13.36), (0.1, TOP), (0.4, TOP)]),
    ("stone", [(0.4, TOP), (2.3, TOP)]),
    ("ivory", [(2.3, TOP), (2.62, TOP), (2.88, 13.32), (3.0, 12.98), (2.88, 12.64), (2.56, 12.46)]),
    ("stone", [(2.56, 12.46), (2.38, 11.6), (2.34, 10.2), (2.42, 9.0)]),
    ("gilt", [(2.42, 9.0), (2.68, 8.86), (2.78, 8.54), (2.66, 8.24), (2.36, 8.1)]),
    ("stone", [(2.36, 8.1), (1.7, 7.74), (0.6, 7.66)]),
    ("channel", [(0.6, 7.66), (0.5, 6.5)]),
    ("channel", [(0.5, 6.5), (-0.06, 6.5)]),
    ("channel", [(-0.06, 6.5), (-0.06, 7.7)]),
    ("gilt", [(-0.06, 7.7), (-0.16, 7.85), (-0.16, 8.2), (-0.06, 8.35)]),
    ("stone", [(-0.06, 8.35), (-0.06, 12.65)]),
    ("gilt", [(-0.06, 12.65), (-0.12, 12.8)]),
]
TURNED = 8  # The bands in front of the glass


def around(n, scale, detail=4):
    """Noise that repeats every tile, so that the stone runs on through a row."""
    split = n.new("SeparateXYZ", {0: n.pos})
    turn = n.math("MULTIPLY", split.outputs[1], TAU / 24)
    ring = [n.math("MULTIPLY", n.math(op, turn), 24 / TAU) for op in ("COSINE", "SINE")]
    across = n.math("ADD", split.outputs[2], n.math("MULTIPLY", split.outputs[0], 1.7))
    return n.noise(scale, detail, n.new("CombineXYZ", {0: ring[0], 1: ring[1], 2: across}).outputs[0], 0.6)


def veined(n, c, r):
    cloud = n.ramp(around(n, 0.55), 0.36, 0.7)
    thread = n.math("ABSOLUTE", n.math("SUBTRACT", around(n, 0.9, 6), 0.5))
    thread = n.math("SUBTRACT", 1.0, n.ramp(thread, 0.0, 0.05))
    c = n.mix(n.math("MULTIPLY", cloud, 0.6), c, rgb(0xE6DC9E))
    return n.mix(n.math("MULTIPLY", thread, 0.4), c, rgb(0xCDBF78)), n.math("ADD", r, n.math("MULTIPLY", cloud, 0.1)), None


def rubbed(n, c, r):
    worn = around(n, 1.6)
    return n.mix(n.math("MULTIPLY", n.ramp(worn, 0.4, 0.72), 0.45), c, rgb(0xD6C766)), n.math("ADD", r, n.math("MULTIPLY", worn, 0.12)), None


def rail(name):
    """The far end turns a quarter round the glass. It fills the notch where the rail of
    the next side ends at the same point, and lies inside any rail that goes on. The
    near end starts early by the depth of the back, which closes the corner behind."""
    def build():
        mats = {
            "stone": material(f"{name}.stone.paint", 0xF2E9B4, 0.36, bevel=0, custom=veined).name,
            "ivory": material(f"{name}.ivory.paint", 0xFFFBE6, 0.28, bevel=0).name,
            "gilt": material(f"{name}.gilt.paint", 0xEEE58A, 0.32, metal=0.1, bevel=0, custom=rubbed).name,
            "channel": material(f"{name}.channel.dark", 0x24231E, 0.5, metal=0.3, bevel=0).name,
        }
        m = Mesh("rail")
        for kind, band in OUTLINE:
            m.grid([[m.v((x, y, z(h))) for y in (-HALF, HALF + 0.06)] for x, h in band], mats[kind], smooth=len(band) > 2, flip=True)
        ring = [p for _, band in OUTLINE for p in band[:-1]]
        # The channel stays dark at its ends too. Its foot is the two lowest points.
        foot = next(i for i, p in enumerate(ring) if p[1] == 6.5)
        end = [m.v((x, HALF + 0.06, z(h))) for x, h in ring]
        m.f(end[:foot] + end[foot + 2:], mats["stone"], False)
        m.f(end[foot - 1:foot + 3], mats["channel"], False)
        # Slim gilt drops along the face, spaced to run on into the next tile.
        for k in range(8):
            m.ball((2.37, -10.5 + 3 * k, z(10.7)), (0.3, 0.52, z(1.45)), mats["gilt"], sides=8, rings=5)

        # The map's +y is Blender's -Y. The turn is a hair smaller, to stay inside the
        # next rail, so a narrow rim joins it to the end of this one.
        def turned(p, a):
            r = max(p[0] - 0.06, 0)
            return m.v((r * cos(a), -HALF - r * sin(a), z(min(max(p[1], 6.56), TOP - 0.06))))

        def rim(p):
            return m.v((p[0], -HALF, z(p[1])))

        front = [p for _, band in OUTLINE[:TURNED] for p in band[:-1]] + [OUTLINE[TURNED - 1][1][-1]]
        for kind, band in OUTLINE[:TURNED]:
            m.grid([[turned(p, i * pi / 8) for i in range(4, -1, -1)] for p in band], mats[kind], flip=True)
        for part, kind in ((front[:-2], "stone"), (front[-3:], "channel")):
            m.grid([[turned(p, 0), rim(p)] for p in part], mats[kind], smooth=False, flip=True)
        behind = ring[len(front) - 1:] + ring[:1]
        axis = turned((0, 7.66), 0)  # Where the channel ends, on the line both ends share
        m.f([rim(p) for p in reversed(behind[1:])] + [axis, turned(front[0], 0)], mats["stone"], False)
        m.f([rim(p) for p in reversed(behind[:2])] + [turned(front[-1], 0), axis], mats["channel"], False)
        m.f([axis] + [turned(p, pi / 2) for p in reversed(front[:-2])], mats["stone"], False)
        m.f([turned(p, pi / 2) for p in reversed(front[-3:])] + [axis], mats["channel"], False)
        bake([m.object()], 256, margin=4)
    return build


GUESSES = ["back: the sprites show only the gallery's side", "gilt drops: their shape is a few pixels in the sprites",
           "channel under the rail: the sprites show only its shadow"]
MODELS = {"wall-lit-sign-gallery-rail": prop(rail("wall-lit-sign-gallery-rail"), ["01L50", "01R35"], GUESSES)}
