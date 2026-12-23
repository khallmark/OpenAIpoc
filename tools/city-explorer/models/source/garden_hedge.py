"""A clipped hedge that fills its tile, so a row of them reads as one wall."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
HIGH, HALF, N = 12.4, 12, 4


def hedge():
    name = "clipped-hedge"
    rnd = random.Random(5077)
    mix = lambda a, b: lerp(a, b, rnd.random())
    leaf, sprig = f"{name}.leaf.skin", f"{name}.sprig.skin"
    green = (0x1E4A10, 0x2F6E12, 0x5E7034)
    material(leaf, 0x2F6E12, 0.85, bevel=0, custom=leafy(green, scale=0.95))
    material(sprig, 0x3A7418, 0.8, bevel=0, custom=leafy((0x28600F, 0x3A7A16, 0x647A3A), scale=0.7))
    m = Garden(name)
    m.mask = 1.0
    # Heights repeat across the tile, so the tops of neighbors meet.
    lump = [HIGH - 1.1 * rnd.random() for _ in range(N * N)]
    top = lambda i, j: ((i / N * 2 - 1) * HALF, (j / N * 2 - 1) * HALF, lump[(i % N) * N + j % N])
    m.grid([[m.g(top(i, j)) for i in range(N + 1)] for j in range(N + 1)], leaf, flip=True)
    # Clipped sides swell a little between the corners.
    for side, at in enumerate([lambda i, d, z: (i, d, z), lambda i, d, z: (i, -d, z), lambda i, d, z: (d, i, z), lambda i, d, z: (-d, i, z)]):
        rows = []
        for k in range(3):
            row = []
            for i in range(N + 1):
                x, d = (i / N * 2 - 1) * HALF, HALF - (mix(*((.1, .4) if k == 0 else (.6, 1.3))) if i % N and k < 2 else 0)
                a, b = (i, N if side == 0 else 0) if side < 2 else (N if side == 2 else 0, i)
                row.append(m.g(at(x, d, top(a, b)[2] if k == 2 else k * HIGH * .45)))
            rows.append(row)
        m.grid(rows, leaf, flip=side in (1, 2))
    # Sprigs stand out of the clipped faces, inside the tile.
    hold = lambda v: max(-HALF, min(HALF, v))

    def tuft(middle, across, along, normal):
        turn, size = rnd.random() * 6, mix(2.2, 3.1)
        for j in range(3):
            a, tilt = turn + j * 2.1 + rnd.random() * .5, mix(.25, .6)
            u, v = cos(a), sin(a)

            def p(s, t, o):
                q = [middle[k] + (across[k] * s + along[k] * t + normal[k] * o) * size / (T if k == 2 else 1) for k in range(3)]
                return hold(q[0]), hold(q[1]), max(0, min(HIGH + .3, q[2]))

            root, tip = p(0, 0, 0), p(u, v, tilt)
            left, right = p(u * .5 - v * .42, v * .5 + u * .42, tilt * .35), p(u * .5 + v * .42, v * .5 - u * .42, tilt * .35)
            under = p(u * .5, v * .5, -2)
            m.leaf(root, left, tip, right, under, sprig)

    for i in range(5):
        for j in range(5):
            tuft(((i + mix(.2, .8)) * 4.8 - HALF, (j + mix(.2, .8)) * 4.8 - HALF, HIGH - .6), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for i in range(4):
        for j in range(2):
            for d in (-1, 1):
                along = lambda: (i + mix(.2, .8)) * 6 - HALF
                high = lambda: (j + mix(.25, .8)) * HIGH * .48
                tuft((along(), d * (HALF - 1.3), high()), (1, 0, 0), (0, 0, 1), (0, d, 0))
                tuft((d * (HALF - 1.3), along(), high()), (0, 1, 0), (0, 0, 1), (d, 0, 0))
    finish(m, 512, 3.0)


MODELS = {"clipped-hedge": prop(hedge, ["11F167"], inferred=["far sides"])}
