"""The wooden stairs of the Corporate HQ, sprites 07F4 to 07F22.

A flight climbs a storey over two tiles in eight steps. The maps turn it four ways, lay
flights side by side, and stand one on top of another. So a tile fills its square, its
steps go on in the next one, and all its sides are closed, for when a neighbour breaks.

The outer flights carry a handrail along the middle. It rises past the ceiling: the lower
tile shows it up to its own edge, and a third part holds what is above the upper tile.

A flight climbs along x. Heights start at the bottom of the storey, not on its floor."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 11.999
# A step, and the lip of its tread: how far it stands out, how deep and how high it is.
RUN, RISE = 6, 2.5
OUT, DEEP, LIP = 0.4, 0.8, 0.65
# The last height below the next storey, where the maps cut every object.
UP = 19.98
# Posts along the flight, from its foot. Each stands on one step.
POSTS, POST = (4, 13.7, 22.2, 31.7, 40.3), 1.7


def rail_at(d):
    """Middle of the handrail. It rises a storey in a flight, so that it runs on in the next."""
    return 11.7 + d * 20 / 48


def steps(k, f, tile):
    """The four steps of a tile, over closed walls."""
    # The sprites light each side in its own way. The model has one color for all of them.
    wood = f.wood("tread", 0xC29C66, "y", 0.45, 0.5, vary=(0x9A8468, 0.3, 0.45), grime=(0x4A3420, 0.4))
    riser = f.wood("riser", 0xAE8856, "y", 0.45, 0.55, vary=(0x8A6A48, 0.3, 0.4), grime=(0x3C2A1A, 0.5))
    lip = f.paint("lip", 0x86241C, 0.45, vary=(0x5E1A14, 0.6, 0.4))
    wall = f.paint("wall", 0xBAA28A, 0.8, vary=(0xA68F78, 0.12, 0.4))
    low = tile * 4 * RISE
    foot = low or 0.25
    # The outline of the flight, from its foot up, and the ink of each strip.
    line, inks = [(0, 0), (0, foot), (OUT, foot)], [wall if tile else riser, wood if tile else riser]
    side = [(0, 0), (0, foot), (OUT, foot)]
    ends = []
    for n in range(4):
        x, z = n * RUN, min(UP, low + (n + 1) * RISE)
        under = z - LIP
        line += [(x + OUT, under), (x, under), (x, z), (x + DEEP, z), (x + RUN + (OUT if n < 3 else 0), z)]
        inks += [riser, lip, lip, lip, wood]
        side += [(x + OUT, under), (x + DEEP, under), (x + DEEP, z), (x + RUN + (OUT if n < 3 else 0), z)]
        ends.append([(x, under), (x + OUT, under), (x + DEEP, under), (x + DEEP, z), (x, z)])
    line += [(24, 0), (0, 0)]
    inks += [wall, wall]
    side.append((24, 0))
    at = lambda p, y: (p[0] - 12, y, p[1])
    with k.part():
        for i, ink in enumerate(inks):
            p, q = line[i], line[i + 1]
            # Up the flight, the body lies to the right.
            dx, dz = q[0] - p[0], q[1] - p[1]
            size = math.hypot(dx, dz)
            inside = ((p[0] + q[0]) / 2 + dz / size * 0.05 - 12, 0, (p[1] + q[1]) / 2 - dx / size * 0.05)
            k.face([at(p, -HALF), at(q, -HALF), at(q, HALF), at(p, HALF)], inside, ink)
        for y in (-HALF, HALF):
            k.face([at(p, y) for p in side], (0, 0, 1), wall)
            for end in ends:
                k.face([at(p, y) for p in end], (at(end[1], 0)), lip)


def rail(k, f, tile, floor=0, ceiling=None):
    """What a tile holds of the handrail and its posts, between a floor and a ceiling."""
    grip = f.wood("handrail", 0xB8AC68, "x", 0.4, 0.42, vary=(0x8E8651, 0.35, 0.4))
    post = f.wood("post", 0x857C4C, "z", 0.5, 0.5, vary=(0x5A5430, 0.4, 0.5), grime=(0x33301C, 0.4))
    for d in POSTS:
        if d // 24 != tile:
            continue
        foot = (d // RUN + 1) * RISE - floor
        ring = lambda h: [(d - tile * 24 - 12 + POST * cos(a), POST * sin(a), h(d + POST * cos(a))) for a in ((i + 0.5) * TAU / 8 for i in range(8))]
        cut = ceiling is not None
        top = (lambda _: ceiling) if cut else (lambda u: rail_at(u) - floor)
        rings = [ring(lambda _: max(0, foot)), ring(top)]
        k.loft(rings, post, caps=False)
        # Only a cut post can be seen from its end.
        if cut:
            k.face(rings[1], (rings[1][0][0], 0, ceiling - 1), post)
        if foot < 0:
            k.face(rings[0], (rings[0][0][0], 0, 1), post)
    if ceiling is None:
        form = [(-2.1, -0.6), (2.1, -0.6), (2.1, 0.2), (1.45, 0.6), (-1.45, 0.6), (-2.1, 0.2)]
        k.loft([[(x, y, rail_at(tile * 24 + 12 + x) - floor + z) for y, z in form] for x in (-12, 12)], grip)


def model(name, tile, railed=False, above=False):
    def build():
        k, f = Plan("stairs"), Finish(name, bevel=0)
        if above:
            rail(k, f, 1, 20)
            k.done(256, occlusion=2.0, margin=4)
            return
        steps(k, f, tile)
        if railed:
            rail(k, f, tile, 0, UP if tile else None)
        # The step of the next tile shades the lower half, but is no part of it.
        ghost = Plan("ghost")
        if not tile:
            ghost.block((12 + OUT, -HALF, 4 * RISE), (16, HALF, 5 * RISE), f.paint("wall", 0xBAA28A))
        shade = ghost.mesh.object()
        k.done(512, occlusion=2.5, margin=4)
        bpy.data.objects.remove(shade)
    return build


MODELS = {name: entry(model(name, *what), tags, "far sides") for name, what, tags in (
    ("hq-stairs-lower", (0,), "07F4 07F10"),
    ("hq-stairs-upper", (1,), "07F6 07F9"),
    ("hq-stairs-lower-railed", (0, True), "07F11 07F14 07F19 07F22"),
    ("hq-stairs-upper-railed", (1, True), "07F13 07F16 07F18 07F21"),
    ("hq-stairs-rail-above", (1, True, True), "07F12 07F15 07F17 07F20"),
)}
