"""A picnic table over 2 by 2 tiles: a wooden top and two benches on cast stone
ends, under an open checked parasol or a furled one. The parasols are lower than
their sprites, which reach past the next floor."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
# One stone end as (x, underside, top): arms carry the benches, a post the top.
PROFILE = [(17.2, 2.1, 3.0), (16.6, 1.75, 3.05), (14.4, 1.2, 3.05), (12, .75, 3.05), (11, .4, 2.5), (9.8, 0, 2.05), (8.4, 0, 1.95), (7.2, 0, 2.4), (6.6, 0, 3.4), (6.3, 0, 4.4)]
DOME = [(.7, 17.1, 0), (4.2, 16.75, .1), (8, 15.95, .25), (11.9, 14.6, .5), (15.9, 12.6, .8), (18.2, 10.8, 1.5), (19.4, 9.3, 3.1)]
# 0 in the middle of a panel, 1 on a rib; the hem is rounder.
RIB, HEM = [1, .32, 0, .32], [1, .16, 0, .16]


def table(m, name):
    stone, wood, bench = f"{name}.stone.plate", f"{name}.top.grip", f"{name}.bench.grip"
    material(stone, 0xCFBAA6, 0.8, bevel=0.2, custom=weathered(0xD2C2AE, 0xC4B09C, 0.6), grime=(0x6A6054, 0.3), grime_size=1.4)
    material(wood, 0xAE8C72, 0.6, bevel=0.1, custom=planked(0x8C6A4C, 0, 1 / 3.5))
    material(bench, 0xAE8C72, 0.6, bevel=0.1, custom=planked(0x8C6A4C, 0, 1 / 2.4))
    c = .35
    for y in (-17, 17):
        rows = [(-x, a, b) for x, a, b in PROFILE] + [(-5.4, 0, 5.1), (5.4, 0, 5.1)] + PROFILE[::-1]
        m.loft([[(x, y + v, z) for v, z in [(-1.9, a + c), (-1.9 + c, a), (1.9 - c, a), (1.9, a + c), (1.9, b - c), (1.9 - c, b), (-1.9 + c, b), (-1.9, b - c)]]
                for x, a, b in rows], stone)
    m.block((-10.5, -20, 5.1), (10.5, 20, 6), wood)
    for x in (-14.6, 14.6):
        m.block((x - 2.4, -18.4, 3.05), (x + 2.4, 18.4, 3.7), bench)


def pole(m, name, foot, top):
    wood = f"{name}.pole.grip"
    material(wood, 0xA68A71, 0.55, bevel=0, vary=(0x8C6A4C, 0.9, 0.5))
    m.rod([(0, 0, foot), (0, 0, top)], .55, wood, 10)
    m.turned([(.3, 16.75), (.8, 16.9), (.85, 17.1), (.5, 17.35), (.6, 17.55), (.45, 17.75), (.12, 17.88)], wood, sides=10)
    return wood


def cloth(name, part, color, vary):
    mat = f"{name}.{part}.suit"
    material(mat, color, 0.88, bevel=0, vary=(vary, 0.8, 0.5))
    return mat


def parasol():
    """Eight panels billow between their ribs, each four checks wide, and hang in
    a rounded lobe below them."""
    name = "picnic-table-parasol"
    m = Garden(name)
    table(m, name)
    wood = pole(m, name, 5.8, 17)
    pale, check, lining = cloth(name, "pale", 0xDBC7B6, 0xCDB8A6), cloth(name, "check", 0x8A9AA2, 0x7C8C96), cloth(name, "lining", 0x717986, 0x636C78)
    sides = 32

    def ring(r, z, tuck, drop=0):
        out = []
        for j in range(sides):
            a, rib = j * TAU / sides, (HEM if r > 19 else RIB)[j % 4]
            d = r * (1 - .07 * rib)
            out.append((d * cos(a), d * sin(a), z + tuck * rib - drop))
        return out

    for drop, side in ((0, 1), (.12, -1)):
        rows = [[m.g(p) for p in ring(*row, drop)] for row in DOME]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j in range(sides):
                n = (j + 1) % sides
                q = (a[j], a[n], b[n], b[j])
                # y is turned over, so this order faces up.
                m.f(q if side > 0 else q[::-1], lining if side < 0 else pale if (i + j) % 2 else check)
    # The hem closes the gap between cloth and lining.
    hem = [ring(*DOME[-1], d) for d in (0, .12)]
    for j in range(sides):
        n = (j + 1) % sides
        m.face([hem[0][j], hem[0][n], hem[1][n], hem[1][j]], (0, 0, hem[0][j][2]), pale)
    for j in range(8):
        a = j * TAU / 8
        x, y = cos(a), sin(a)
        m.rod([(.4 * x, .4 * y, 11.6), (9.2 * x, 9.2 * y, 15)], .14, wood, 4)
        m.rod([(r * .93 * x, r * .93 * y, z + tuck - .2) for r, z, tuck in DOME], .13, wood, 3)
    m.turned([(.6, 11.2), (.95, 11.3), (.95, 11.9), (.6, 12)], wood, sides=10)
    finish(m, 1024)


def furled():
    """The same cloth gathered round its pole in soft folds and tied once."""
    name = "picnic-table-furled"
    m = Garden(name)
    table(m, name)
    wood = pole(m, name, 5.8, 17)
    white, pale, check = cloth(name, "white", 0xC7CBC7, 0xB6B2AE), cloth(name, "pale", 0xDBC7B6, 0xCDB8A6), cloth(name, "check", 0x8A9AA2, 0x7C8C96)
    folds = [(3.2, 6.05), (3.9, 6.5), (3.75, 7.6), (3.3, 9), (2.7, 10.4), (1.9, 11.7), (1.75, 12.1), (1.95, 12.6), (1.65, 13.8), (1.3, 15), (.85, 16.7)]
    sides, rings = 32, []
    for i, (r, z) in enumerate(folds):
        tie = .5 if 5 <= i <= 6 else 1
        rings.append([(r * (1 - .3 * tie * (.5 - .5 * cos(j * TAU / 4))) * cos(j * TAU / sides + i * .07),
                       r * (1 - .3 * tie * (.5 - .5 * cos(j * TAU / 4))) * sin(j * TAU / sides + i * .07), z) for j in range(sides)])
    m.loft(rings, lambda i, j: [white, check, pale, white][(j // 4) % 4], smooth=True, caps=(True, True))
    m.lathe([(11.75 * T, 1.7), (11.75 * T, 1.95), (12.05 * T, 1.95), (12.05 * T, 1.7)], check, axis="z", sides=16, caps=False, flow=1)
    finish(m, 1024)


MODELS = {
    "picnic-table-parasol": prop(parasol, [f"11F{n}" for n in range(168, 172)], inferred=["far side", "underside of the parasol"]),
    "picnic-table-furled": prop(furled, [f"11F{n}" for n in range(172, 176)], inferred=["far side"]),
}
