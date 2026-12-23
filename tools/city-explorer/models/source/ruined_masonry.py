"""What is left of brick and concrete buildings, in the Slums and around crashed
UFOs. The plates show the side toward the camera; the backs carry on plainly."""

from functools import partial

from wreck_parts import *

USES = ["wreck_parts.py"]
#          plaster           wall core         broken edge       rubble            pale stone
LOOKS = {
    "slum": ((0xDCC8B5, 0xD6BC9C), (0x6E6459, 0x5F5652), (0x705B42, 0x64554A), (0x6B6967, 0x5C5553), (0xB9B5AE, 0x9A9894)),
    "crash": ((0xE6E0B6, 0xDEC9A0), (0x6B6159, 0x5E5654), (0x735F47, 0x675A50), (0x77716E, 0x625C5B), (0xC2BEB8, 0x9C9997)),
}


def finishes(p, look):
    names = ("plaster.paint", "wall.plate", "edge.trim", "rubble.plate", "pale.claw")
    for name, (base, patch) in zip(names, LOOKS[look]):
        smooth = name == "plaster.paint"
        stone(f"{p}.{name}", base, patch, 0.3 if smooth else 0.6, grain=0.02 if smooth else 0.12)
    return [f"{p}.{n}" for n in names]


def rocks(m, boxes, mat, seed):
    for i, b in enumerate(boxes):
        rock(m, b, mat, seed + i * 1.7)


def slab(m, plaster, core, edge, rubble, pale):
    """A plastered slab still standing in its own rubble."""
    top = [(5.6, 17.6), (3.4, 18.4), (0.6, 18.0), (-2.4, 18.9), (-5.6, 18.5), (-8.4, 19.2), (-11.7, 18.9)]
    rear = [(5.2, 18.6), (3.0, 19.2), (0.2, 19.0), (-2.6, 19.7), (-5.2, 19.3), (-8.2, 19.9), (-11.0, 19.8)]
    foot = lambda ring, a, b: [(a, 0), (b, 0), *ring]
    wall(m, foot(top, -11.7, 5.7), foot(rear, -11.0, 5.5), (-4.5, -7.6), "x", plaster, core)
    # A hole knocked into the face, down to the brick.
    hull(m, [(-1.6 + r * cos(a), 4.38, 8.6 * UP + r * sin(a) * 1.2) for a, r in ((i * TAU / 7, 0.95 + 0.4 * rand(5, i)) for i in range(7))]
         + [(-1.6, 4.9, 8.6 * UP)], edge)
    rocks(m, [[6, 37, 16, 47.5], [36, 37, 44, 48], [28, 45, 36, 53.5]], rubble, 3)
    rocks(m, [[11, 42, 17.5, 48.5], [20.5, 47, 26, 54], [33, 46, 40, 51]], core, 13)
    rocks(m, [[17, 42.3, 21, 48.4], [25.6, 47.5, 29, 53.8]], pale, 23)


def stump(m, plaster, core, edge, rubble, pale):
    """One wall, broken in steps down to the right."""
    front = [(-11.8, 0), (9.4, 0), (8.8, 5.6), (6.0, 8.6), (3.2, 10.2), (0.0, 11.6), (-3.4, 13.0), (-6.6, 13.6), (-9.0, 13.5), (-11.8, 12.6)]
    back = [(-11.6, 0), (10.0, 0), (9.8, 5.4), (6.8, 8.0), (3.8, 9.8), (0.8, 11.0), (-2.8, 12.2), (-6.0, 12.9), (-8.8, 12.6), (-11.4, 11.8)]
    wall(m, front, back, (-0.4, -3.6), "x", core, edge)
    rocks(m, [[9.5, 40, 16, 47.5], [33.5, 38.5, 41, 51], [15, 46, 22, 53]], rubble, 11)
    rocks(m, [[21, 46, 28, 53.5], [29, 43, 36, 53]], core, 17)
    rocks(m, [[16.5, 42, 20, 48.6], [25.5, 48.5, 29.2, 54.6]], pale, 27)


def fan(m, plaster, core, edge, rubble, pale):
    """Slabs fallen outward around a post that still stands."""
    m.box((-1.45, -1.45, 0), (1.45, 1.45, 10.1 * UP), plaster, 0.12)
    # Behind the post, then three slabs to each side, each lying on the next.
    chunk(m, [(15, 31.5), (17, 29.3), (22, 29.4), (27, 29.4), (32, 29.3), (34, 31.5), (34, 44), (15, 44)], core, 7, s=-10, seed=4, rough=1)
    for side in (1, -1):
        for k, (ring, s, mat) in enumerate((
            ([(16, 30.6), (20.6, 29.2), (22.6, 32), (22.6, 50.5), (19.4, 50.5)], -4, core),
            ([(9.8, 35), (14.2, 30.4), (17.2, 31.6), (20.4, 51), (15, 51.6)], -1.5, edge),
            ([(6.6, 40), (8, 36.4), (11.2, 35.4), (16.4, 52), (9, 48.5)], -4, core))):
            chunk(m, [(24.5 + side * (u - 24.5), v) for u, v in ring], mat, 6.5, s=s, seed=5 + k + side)
    rocks(m, [[2, 44, 9, 49.6], [38, 40, 44, 50], [10, 47, 17, 53], [31, 47, 39, 53]], rubble, 21)
    rocks(m, [[16.5, 50, 22.5, 57], [27, 50, 32, 57], [22, 52, 27.5, 58]], rubble, 31)
    rocks(m, [[2.4, 42, 6, 48.4], [17, 52.4, 20.5, 57]], pale, 41)


def corner(m, plaster, core, edge, rubble, pale):
    """Two walls meet at the back of the tile, highest where they join."""
    a, b = -11.8, -9.4
    front = [(b, 0), (11.4, 0), (11.2, 1.6), (8.6, 4.4), (5.0, 6.6), (1.8, 8.4), (-1.6, 9.6), (-4.6, 10.9), (-7.4, 11.4), (b, 11.8)]
    back = [(a, 0), (11.7, 0), (11.6, 1.2), (9.0, 3.8), (5.4, 6.0), (2.2, 7.8), (-1.2, 9.2), (-4.4, 10.3), (-8.0, 11.0), (a, 11.6)]
    for axis in "xy":
        wall(m, front, back, (b, a), axis, core, edge)
    m.box((-11.6, 9.2, 11.0 * UP), (-9.2, 11.6, 12.9 * UP), plaster, 0.1)
    # The fallen part lies against both walls and spills to the front.
    chunk(m, [(9, 48), (15, 41), (22.5, 34.5), (26.5, 34.5), (34, 41), (40, 48), (33, 52), (24.5, 54), (16, 52)], core, 9, s=-6, seed=33, crown=0.4, rough=1.5)
    rocks(m, [[18, 41, 24.5, 51.6], [24, 39, 31, 50.6]], rubble, 34)
    rocks(m, [[2, 45.5, 8, 50], [40, 45.5, 47, 50], [36, 42, 41, 50], [16, 47, 22, 54], [19, 50, 27, 57.4]], rubble, 44)
    rocks(m, [[7, 45, 11, 51], [28, 45.5, 31.2, 51]], pale, 54)


def shard(m, plaster, core, edge, rubble, pale):
    """A wall end that rises to the right."""
    front = [(-11.8, 0), (8.2, 0), (8.2, 11.2), (6.0, 11.6), (2.6, 12.0), (-0.6, 11.7), (-3.2, 9.8), (-6.0, 8.7), (-9.0, 7.6), (-11.8, 6.0)]
    back = [(-11.6, 0), (8.6, 0), (8.6, 10.4), (6.2, 11.0), (2.8, 11.2), (-0.8, 10.8), (-3.6, 9.2), (-6.2, 8.0), (-9.2, 6.8), (-11.4, 5.4)]
    wall(m, front, back, (-4.2, -7.4), "x", core, edge)
    chunk(m, [(13, 41), (18, 37), (25, 37.5), (30, 42), (29, 49.5), (20, 49.5), (13, 46)], core, 5, seed=45)
    rocks(m, [[10.5, 40, 17, 48.5], [36, 39.5, 42.5, 51], [27.5, 47, 36, 54]], rubble, 41)
    rocks(m, [[16, 44, 23, 52], [22, 46, 28, 51.5]], rubble, 51)
    rocks(m, [[12, 42.6, 16.4, 46], [24, 46, 27.6, 50.4]], pale, 61)


def pile(m, plaster, core, edge, rubble, pale):
    """A low pile of broken paving, the slabs lying on each other."""
    chunk(m, [(15.4, 43), (18.6, 35), (22, 32), (28.6, 32), (32.8, 36), (34, 45), (29, 51), (17, 51)], core, 11, s=-6, seed=52, rough=1.2)
    for u, v, s, w, d, h, yaw, tilt in ((25, 31.2, -6, 7.0, 5.6, 3.4, 38, (-6, 3)), (21.2, 35.6, -3.6, 6.4, 5.0, 3.0, 58, (8, -4)),
                                         (26.6, 40.4, 0.6, 7.4, 5.0, 3.2, 41, (10, 5)), (25.2, 47.2, 5.0, 6.2, 4.6, 2.6, 52, (6, -6))):
        block(m, u, v, s, (w, d, h), core, pale, yaw, tilt)
    rocks(m, [[11.6, 42, 20.4, 51.6], [30, 43, 36, 51]], rubble, 53)
    rocks(m, [[5.6, 43, 11, 47.6], [33.5, 39.5, 38, 47]], core, 63)


def heap(m, plaster, core, edge, rubble, pale):
    """The broad heap that covers most of the ground, with two blunt peaks."""
    chunk(m, [(8.6, 42), (11.6, 36.5), (15.4, 29.4), (19, 26.4), (24.5, 26.6), (30, 26.4), (33.2, 29.4), (36.6, 35.5), (40.4, 41), (37, 53), (24, 54), (11.6, 53)],
          core, 16, s=-5, seed=61, crown=0.55, rough=1.7)
    # Fallen slabs lie down both flanks and leave the peaks standing.
    for ring, s, mat in (([(15.6, 29), (18.4, 24.6), (21.4, 24.2), (23.4, 28.6), (20, 36), (15, 36)], -7, edge),
                         ([(33.4, 29), (30.6, 24.8), (27.4, 24.2), (25.4, 28.6), (29, 36), (34, 36)], -7, edge)):
        chunk(m, ring, mat, 3.4, s=s + 2.5, seed=ring[0][0], lifted=True)
    chunk(m, [(10, 44), (14, 37.4), (21, 40), (20, 53), (11.4, 53.4)], core, 5, s=1.5, seed=68)
    chunk(m, [(39, 44), (35, 37), (28, 40.6), (29, 53.4), (37.4, 53.4)], core, 5, s=1.5, seed=66)
    rocks(m, [[7.6, 40, 13, 46.6], [35.4, 41, 41, 47.6], [22, 50.6, 28.6, 57.6], [31, 50.5, 36, 54.6]], rubble, 64)
    rocks(m, [[8, 45.6, 11.8, 51.8], [17, 51, 21, 56.8], [38, 45.6, 42, 51.8], [42.4, 44.4, 46.8, 50]], pale, 84)


SHAPES = {"slab": slab, "stump": stump, "fan": fan, "corner": corner, "shard": shard, "pile": pile, "heap": heap}


def build(name, look, shape):
    parts = finishes(name, look)
    m = Mesh(name)
    SHAPES[shape](m, *parts)
    bake([m.object()], 512, occlusion=5)


def entry(look, shape, *covers):
    name = f"{look}-ruin-{shape}"
    return name, (partial(build, name, look, shape), prop(*covers))


MODELS = dict([
    entry("slum", "slab", "28F7"), entry("slum", "stump", "28F8"), entry("slum", "fan", "28F9"), entry("slum", "corner", "28F10"),
    entry("slum", "shard", "28F11"), entry("slum", "pile", "28F12"), entry("slum", "heap", "28F14"),
    entry("crash", "fan", "51F115"), entry("crash", "corner", "51F116", "52F116"), entry("crash", "pile", "51F118", "55F116"),
    entry("crash", "shard", "52F117"), entry("crash", "slab", "55F113"),
])
