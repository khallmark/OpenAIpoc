"""Steel wall panels with an X of girders between two riveted beams.

Sprites 21L5, 21R5 and their like: the Appliances Factory and the Construction Site
have them in bare steel, the Police Station, Robot Factory and Large Flyer Factory in
blue. The maps hold 3,014, so a panel has few faces.

A panel runs along x over the whole tile, from the tile's edge at y=0 to its front at
y=3, as thick as the plain walls beside it. No sprite shows the back. It has the same
beams and X in a lower relief, so that a building looks alike from outside. All of it
runs on into the next tile. In the storey on the ground the sill rises over the floor,
further up it is lower."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
# Faces of the plate, the X and the beams, on the back and on the front.
BACK, FRONT = (0.25, 0.08, 0), (2, 2.72, 3)
# A hair inside the storey, so that the next one can stand on it.
FOOT, UP = 0.005, 19.985
BEAMS = ((5.35, 7.3), (15.3, 17.75))
# The X, cut from one plate: its arms widen where they meet the beams.
LOW, HIGH = BEAMS[0][1], BEAMS[1][0]
CROSS = [(3.9, HIGH), (7.9, 12.6), (9.7, 10.9), (8.1, 8.9), (4.6, LOW), (10.2, LOW), (12.2, 9.5), (14.2, LOW),
         (20.6, LOW), (16.6, 9), (15, 10.9), (16.7, 12.6), (20.6, HIGH), (15.3, HIGH), (12.4, 12.9), (9.7, HIGH)]
RIVETS = ((6.1, 0.42), (16.5, 0.42))


def worn(spots=(), light=None):
    """Mottling that goes on over the edge of the tile, rivets each six units, and
    edges rubbed bright, but not where the next tile goes on."""
    def make(n, c, r):
        at = n.new("SeparateXYZ", {0: n.pos}).outputs
        turn = n.math("MULTIPLY", at[0], TAU / (2 * HALF))
        reach = n.math("ADD", at[1], 2 * HALF / TAU + 4)
        ring = n.new("CombineXYZ", {0: n.math("MULTIPLY", n.math("COSINE", turn), reach),
                                    1: n.math("MULTIPLY", n.math("SINE", turn), reach), 2: at[2]}).outputs[0]
        stain = n.ramp(n.noise(0.35, 4, ring), 0.35, 0.7)
        c = n.mix(n.math("MULTIPLY", stain, 0.3), c, n.mix(1.0, c, (0.55, 0.55, 0.52), "MULTIPLY"))
        r = n.math("ADD", r, n.math("MULTIPLY", stain, 0.12))
        if light:
            inner = n.math("LESS_THAN", n.math("ABSOLUTE", at[0]), HALF - 0.5)
            c = n.mix(n.math("MULTIPLY", n.edges(n.math("MULTIPLY", inner, 0.36)), 0.8), c, rgb(light))
        dome = None
        for z, size in spots:
            across = n.math("SUBTRACT", n.math("FLOORED_MODULO", n.math("ADD", at[0], HALF - 1.5), 6), 3)
            far = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("ABSOLUTE", across), 2), n.math("POWER", n.math("ABSOLUTE", n.math("SUBTRACT", at[2], z * TALL)), 2)))
            one = n.math("SUBTRACT", 1.0, n.ramp(far, size * 0.7, size * 1.25))
            dome = one if dome is None else n.math("MAXIMUM", dome, one)
        if dome is None:
            return c, r, None
        return n.mix(n.math("MULTIPLY", dome, 0.6), c, (0.6, 0.63, 0.6)), r, (dome, 0.25)
    return make


def panel(name, sill, plate, beam, light):
    def build():
        k, f = Plan("panel"), Finish(name, bevel=0)
        sheet = f.steel("sheet", plate, 0.55, 0.35, custom=worn(), grime=(0x1E2422, 0.45), grime_size=2.2)
        girder = f.steel("girder", beam, 0.45, 0.4, custom=worn(RIVETS, light), grime=(0x2A302E, 0.3))

        def relief(plane, _, proud):
            steps = [(proud, FOOT), (proud, sill), (plane, sill)]
            for z, Z in BEAMS:
                steps += [(plane, z), (proud, z), (proud, Z), (plane, Z)]
            return [*steps, (plane, UP)]

        outline = relief(*FRONT) + relief(*BACK)[::-1]
        with k.part():
            for (y, z), (Y, Z) in zip(outline, outline[1:] + outline[:1]):
                # Counterclockwise with z up, so the body is on the left.
                inside = (0, (y + Y) / 2 - (Z - z), (z + Z) / 2 + (Y - y))
                k.face([(-HALF, y, z), (HALF, y, z), (HALF, Y, Z), (-HALF, Y, Z)], inside, sheet if y == Y in (BACK[0], FRONT[0]) else girder)
        # The ends lie a hair inside, so that the back of a wall round the corner covers them.
        for x in (-HALF + 0.02, HALF - 0.02):
            k.face([(x, y, z) for y, z in outline], (0, 1, 10), sheet)
        for plane, proud, _ in (BACK, FRONT):
            with k.part():
                k.face([(x - HALF, proud, z) for x, z in CROSS], (0, 1, 10), girder)
                for (x, z), (X, Z) in zip(CROSS, CROSS[1:] + CROSS[:1]):
                    if z != Z:
                        inside = ((x + X) / 2 - HALF - (Z - z), plane, (z + Z) / 2 + (X - x))
                        k.face([(x - HALF, plane, z), (X - HALF, plane, Z), (X - HALF, proud, Z), (x - HALF, proud, z)], inside, girder)
        k.done(512, occlusion=2.5, margin=8)
    return build


STEEL, BLUE = (0x555C56, 0x6F8577, 0xA9B8AC), (0x1F3F8E, 0x507294, 0x9DB6CC)
ON_FLOOR, ON_WALL = 3.2, 1.7
MODELS = {name: entry(panel(name, sill, *inks), tags, "back", "ends") for name, sill, inks, tags in (
    ("braced-panel-steel", ON_FLOOR, STEEL, "21L5 27L4 21R5"),
    ("braced-panel-steel-upper", ON_WALL, STEEL, "21L3 27L9 21R1 21R37 27R11"),
    ("braced-panel-blue", ON_FLOOR, BLUE, "02L6 02R5"),
    ("braced-panel-blue-upper", ON_WALL, BLUE, "02L68 02R51"),
)}
