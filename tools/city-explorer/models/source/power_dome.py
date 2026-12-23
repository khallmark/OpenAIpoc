"""A Power Station reactor: a quarter of an egg. From its flat side a nest of
hoops slides outward around a lit core, each a little further than the one
around it. It stands on three by two Ground tiles. The sprites that show it from
behind have one tile of depth, which cuts its back off flat, so they have a
shallow version. Its hoops face a wall and repeat the ones that can be seen."""

from vat_parts import *

USES = ["vat_parts.py"]
LOW, SIDES = 2, 16
HOOPS = [(0.87, 0.835, 1), (0.71, 0.675, 2), (0.54, 0.505, 3), (0.40, 0.355, 4)]  # outside, inside, steps out
WALL = 3.5  # the dark wall between the hoops, steps behind the face
TURN = [0, 0.14, 0.31, 0.49, 0.67, 0.83, 0.94, 1]


def satin(n, c, r):
    return n.mix(n.ramp(n.noise(0.06, 2), 0.35, 0.65), c, rgb(0xB2ADA9)), r, None


def dome(p, shallow):
    # Middle, face, half width, depth and height in map steps; the shallow one
    # turns its back to the front of the map and is cut at the edge of its tile.
    x, face, wide, deep, tall, way = (34, 13.5, 26, 28, 32, 1) if shallow else (39, 37, 24, 30, 33, -1)
    m = Plan("dome", (3, 1 if shallow else 2))
    look = lambda slot, *a, **k: coat(f"{p}.{slot}", *a, **k)
    shell = look("paint", 0xBDB8B3, 0.26, 0.2, bevel=0.5, pattern=satin)
    recess = look("recess.dark", 0x2A2624, 0.6, 0.1)

    def arc(f, back):
        """An arch at a share of the full size, that far behind the face."""
        return [(x + wide * f * cos(a), face + way * back, max(LOW, (0 if shallow else LOW) + tall * f * sin(a))) for a in (pi * i / SIDES for i in range(SIDES + 1))]

    inside = (x, face + way * 5, LOW + 2)
    turns = [t * pi / 2 for t in TURN]
    if shallow:
        end = math.asin((23.95 - face) / deep)
        turns = [end * t for t in (0, 0.35, 0.7, 1)]
        m.face(arc(cos(end), deep * sin(end)), inside, shell)
    m.sheet([arc(max(0.004, cos(v)), deep * sin(v)) for v in turns], inside, shell, test=(1, SIDES // 2))
    behind, above = (x, face + way * 20, LOW), (x, face, LOW + 60)
    m.sheet([arc(1, 0), arc(0.945, 0)], behind, shell)
    m.sheet([arc(0.945, 0), arc(0.945, WALL)], above, recess, test=(0, SIDES // 2))
    m.face(arc(0.95, WALL), behind, recess)
    for out, lip, reach in HOOPS:
        m.sheet([arc(out, WALL), arc(out, -reach)], (x, face, LOW), shell, test=(0, SIDES // 2))
        m.sheet([arc(out, -reach), arc(lip, -reach)], behind, shell)
        m.sheet([arc(lip, -reach), arc(lip, WALL)], above, recess, test=(0, SIDES // 2))
    # The core is a round-fronted window with two light bars across it.
    visor = look("core.visor", 0x4F88B4, 0.15, 0.1, bevel=0)
    light = f"{p}.glow"
    material(light, 0xE4F2FA, glow=1.6)
    m.sheet([arc(0.30, WALL), arc(0.30, 0), arc(0.22, -2), arc(0.004, -2.6)], behind, visor, test=(2, SIDES // 2))
    y = face - way * 2.75
    for z in (3.0, 7.0):
        m.face([(x - 3.6, y, z), (x + 3.6, y, z), (x + 3.6, y, z + 1.6), (x - 3.6, y, z + 1.6)], behind, light)
    if not shallow:
        # One map leaves out the upper floor, so a lid closes the lower one. A whole
        # dome hides it.
        top, lid = 19.95, []
        for y in (WALL + 1, 8, 13, 18, 22):
            lid.append((wide * 0.93 * math.sqrt(max(0, 1 - (y / deep) ** 2 - ((top - LOW) / tall) ** 2)), face + way * y, top))
        m.face([(x + w, *p) for w, *p in lid] + [(x - w, *p) for w, *p in reversed(lid)], (x, face + way * 10, LOW), shell)
        # The maps also place each half alone, so the cut between them is closed.
        for s in (-1, 1):
            m.face(arc(0.875, 13 + s * 0.05), (x, 24 + s, LOW), shell)
    bake([m.object()], 1024, occlusion=5, margin=16)


MODELS = {
    "power-dome": (lambda: dome("power-dome", False), prop(["32F150-173"], "back")),
    "power-dome-shallow": (lambda: dome("power-dome-shallow", True), prop(["32F141-143", "32F147-149", "32F175", "32F177", "32F179", "32F181", "32F183", "32F185"], "arches")),
}
