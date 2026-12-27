"""Ramps of the car park in the flyer factory, tileset 25.

A ramp is two tiles wide and four long, and climbs a storey. Three stand side by side,
and the ramp of the next storey goes on where this one ends, so nothing sticks out and
the ends have no edge of their own. One flight has an orange arrow, sprites 25F229 to
25F236. The other faces away from the original camera and is painted darker, with a red
arrow: 25F225 to 25F228 are its lower half and 25F221 to 25F224 its upper half.

x runs across the ramp and y down it, from the head at -48 to the foot at 48. Heights
count from the bottom of the storey. The surface is the plane of the sprites, which is
also the middle of the steps in the collision masks: 21 at the head and 1 at the foot,
where the floor covers the last of it.

Each tile is a closed body, so that a ramp with a broken tile is not hollow. Its faces
towards the next tile lie a hair inside, because a face on the border belongs to both, and
end a hair under the surface, where their edges would show as thin lines."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HEAD, THICK = 21, 2
# The long edges are taken off, which leaves the dark lines between two ramps.
EDGE, DEEP = 0.6, 0.45
# The arrow, down from the head: tip, wings, end of the shaft. Half widths of the last two.
TIP, WING, TAIL, WIDE, SHAFT = 2, 22.5, 43.5, 22, 14
# The pale joint across the middle, and where the underside reaches the floor.
JOINT, GROUND = 46.8, (HEAD - THICK) * 96 / 20
HAIR, SINK = 0.01, 0.06


def ramp(name, concrete, arrow, joint, seam):
    top = lambda y: HEAD - 20 * y / 96
    low = lambda y: max(0, top(y) - THICK)

    def build():
        k, f = Plan("ramp"), Finish(name, bevel=0)
        base, light, dark = concrete
        plain = f.paint("concrete", base, 0.85, vary=(light, 0.55, 0.95), grime=(dark, 0.3), scratch=0.6)
        paint = f.paint("arrow", arrow[0], 0.8, vary=(arrow[1], 0.6, 0.5), scratch=0.2)
        strip = f.paint("joint", joint, 0.85, vary=(light, 0.8, 0.5))
        groove = f.paint("seam", seam, 0.9)
        rows = [0, TIP, WING, 24, TAIL, JOINT, 48, 72, GROUND, 96]
        # In one part the surface has no seams in its paint.
        with k.part():
            for side in (-1, 1):
                at = lambda half, y, z: (side * half, y - 48, z)
                for a, b in ((0, 24), (24, 48), (48, 72), (72, 96)):
                    inside = at(12, (a + b) / 2, (top((a + b) / 2) + low((a + b) / 2)) / 2)
                    lines = [y for y in rows if a <= y <= b]
                    for y, Y in zip(lines, lines[1:]):
                        def flat(points, ink):
                            k.face([at(x, v, top(v)) for x, v in points], inside, ink)
                        rim = 24 - EDGE
                        if Y == WING:
                            flat([(0, y), (WIDE, Y), (SHAFT, Y), (0, Y)], paint)
                            flat([(0, y), (rim, y), (rim, Y), (WIDE, Y)], plain)
                        elif y == WING:
                            flat([(0, y), (SHAFT, y), (SHAFT, Y), (0, Y)], paint)
                            flat([(SHAFT, y), (WIDE, y), (rim, y), (rim, Y), (SHAFT, Y)], plain)
                        elif Y == TAIL:
                            flat([(0, y), (SHAFT, y), (SHAFT, Y), (0, Y)], paint)
                            flat([(SHAFT, y), (rim, y), (rim, Y), (SHAFT, Y)], plain)
                        elif y == TAIL:
                            flat([(0, y), (SHAFT, y), (rim, y), (rim, Y), (0, Y)], plain)
                        else:
                            flat([(0, y), (rim, y), (rim, Y), (0, Y)], strip if y == JOINT else plain)
                        k.face([at(rim, y, top(y)), at(24, y, top(y) - DEEP), at(24, Y, top(Y) - DEEP), at(rim, Y, top(Y))], inside, groove)
                        k.face([at(24, y, top(y) - DEEP), at(24, y, low(y)), at(24, Y, low(Y)), at(24, Y, top(Y) - DEEP)], inside, plain)
                        k.face([at(HAIR, y, top(y) - SINK), at(HAIR, y, low(y)), at(HAIR, Y, low(Y)), at(HAIR, Y, top(Y) - SINK)], inside, plain)
                        k.face([at(0, y, low(y)), at(24, y, low(y)), at(24, Y, low(Y)), at(0, Y, low(Y))], inside, plain)
                    for y in (a + HAIR, b - HAIR):
                        sink = SINK if 0 < round(y) < 96 else 0
                        k.face([at(0, y, top(y) - sink), at(24 - EDGE, y, top(y) - sink), at(24, y, top(y) - DEEP - sink), at(24, y, low(y)), at(0, y, low(y))], inside, plain)
        k.done(512, occlusion=0.5, margin=4)
    return build


MODELS = {
    "car-park-ramp": entry(ramp("car-park-ramp", (0x565A60, 0x6F7069, 0x404341), (0x876149, 0x754E38), 0x74756F, 0x303434),
                           "25F229-236", "far side and underside"),
    "car-park-ramp-dark": entry(ramp("car-park-ramp-dark", (0x515654, 0x666B65, 0x383C3B), (0x96402F, 0x7A3A26), 0x808481, 0x282A2A),
                                "25F225-228", "far side and underside"),
}
