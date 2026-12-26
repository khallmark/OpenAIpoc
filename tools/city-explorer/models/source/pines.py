"""The young conifers of the Hydro-Farm: a round cone of pale green sprays on a
short flared trunk.

Sprites 18F230 to 18F233. They grow like the bushes in garden_bushes.py: a leafy
core that shows between clumps of leaves, which hang over one another like
shingles. Each stands on the middle of its file, and ground/props/plants.js moves
it to where its sprite stands."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
H, R = 17.9, 11.2
# The outline from the ground up as (height, radius) shares of the whole tree.
LINE = [(.1, .52), (.2, 1), (.4, .88), (.6, .7), (.78, .5), (.92, .31), (1, .12)]
TURN = pi * (3 - math.sqrt(5))


def pine(name, seed, shades, flecks, bark):
    def build():
        rnd = random.Random(seed * 7919 + 17)
        mix = lambda a, b: lerp(a, b, rnd.random())
        core, leaf, wood = f"{name}.core.skin", f"{name}.leaf.skin", f"{name}.trunk.grip"
        dark, mid, light = shades
        material(core, dark, 0.9, bevel=0, custom=leafy((dark, dark, mid), flecks, 1.3))
        material(leaf, mid, 0.8, bevel=0, custom=leafy(shades, flecks, 1.5))
        material(wood, bark, 0.85, bevel=0, vary=(0x2A1210, 1.6, 0.6))
        m = Garden(name)
        deep = lambda z: H * lerp(.02, 1, z)

        def wide(z):
            i = max(1, next((i for i, (v, _) in enumerate(LINE) if v >= z), len(LINE) - 1))
            (y, q), (v, w) = LINE[i - 1], LINE[i]
            return R * lerp(q, w, max(0, min(1, (z - y) / (v - y))))

        # The core shows between the sprays and carries leaves of its own.
        sides, fill = 9, .8
        m.mask = 1.0
        rings = [[(cos(a) * d, sin(a) * d, deep(z)) for a, d in
                  [((j + i * .5) * TAU / sides, R * w * fill * mix(.88, 1)) for j in range(sides)]] for i, (z, w) in enumerate(LINE)]
        for i in range(1, len(rings)):
            inside = (0, 0, deep((LINE[i][0] + LINE[i - 1][0]) / 2))
            for j in range(sides):
                n = (j + 1) % sides
                m.face([rings[i - 1][j], rings[i - 1][n], rings[i][n], rings[i][j]], inside, core, True)
        m.face(rings[-1], (0, 0, 0), core)
        m.face(rings[0], (0, 0, H), core)

        floor = deep(LINE[0][0]) * .7 / H

        def hold(p):
            """Points stay inside the outline, under the tip and clear of the trunk."""
            s, far = max(floor, min(1, p[2] / H)), max(1e-6, math.hypot(p[0], p[1]))
            pull = min(1, R * .99 / far, (wide(s) * 1.08 + .35) / far)
            return (p[0] * pull, p[1] * pull, s * H)

        # Equal areas get equal numbers of sprays.
        bands = [(q + w) * R * math.hypot((z - y) * H * T, (w - q) * R) for (y, q), (z, w) in zip(LINE, LINE[1:])]
        whole, count = sum(bands), 84
        size = math.sqrt(whole / count) * 1.5
        for k in range(count):
            s, i = (k + .5) / count * whole, 0
            while s > bands[i]:
                s -= bands[i]
                i += 1
            (y, q), (z, w) = LINE[i], LINE[i + 1]
            t, a = s / bands[i], k * TURN + rnd.random() * .7
            c, e = cos(a), sin(a)
            rise, run = (z - y) * H * T, (w - q) * R
            slope = math.hypot(rise, run)
            normal = Vector((c * rise / slope, e * rise / slope, -run / slope))
            out, high = lerp(q, w, t) * R * fill * .97, deep(lerp(y, z, t)) * T
            middle, across = Vector((c * out, e * out, high)), Vector((-e, c, 0))
            down = -normal.cross(across)
            reach, lift = size * mix(.95, 1.25), (1 - fill) * R * lerp(q, w, t) + .8

            def spot(along, side, off):
                p = middle + (down * along + across * side) * reach + normal * off
                return hold((p.x, p.y, p.z / T))

            sway = mix(-.35, .35)
            for j in (-1, 0, 1):
                b, g, half = sway + j * mix(.75, 1.05), mix(.85, 1.1), mix(.24, .33)
                u, v, up = cos(b), sin(b), lift * mix(.7, 1.15)
                root, tip = spot(-.3, j * .1, -.8), spot(u * g - .3, v * g, up)
                left = spot(u * .5 * g - v * half - .3, v * .5 * g + u * half, up * .45)
                right = spot(u * .5 * g + v * half - .3, v * .5 * g - u * half, up * .45)
                m.leaf(root, left, tip, right, spot(u * .4, v * .4, -9), leaf)
        # The leader: a tuft of upright sprays around the tip.
        for j in range(5):
            a, b = j * TAU / 5 + .3, (j + .5) * TAU / 5 + .3
            ring = lambda t, r, z: (cos(t) * r, sin(t) * r, z)
            m.leaf(ring(a, 1.5, H - 2.6), ring(a - .5, 1.9, H - 1.9), (0, 0, H), ring(a + .5, 1.9, H - 1.9), (0, 0, H - 4), leaf)
        m.mask = 0.0
        m.turned([(3, 0), (2.85, .35), (2.1, .7), (1.55, 1.1), (1.35, 2), (1.2, deep(LINE[0][0]) + .6)], wood, sides=9)
        finish(m, 512, 1.6)
    return build


CREAM, FROST = (0xD2D0AE, 0.9), (0xD8DACD, 0.84)
MODELS = {name: prop(pine(name, *look), [sprite], inferred=["far side"]) for name, sprite, *look in (
    ("pine-olive", "18F230", 3, (0x5C7A2A, 0xA6CC40, 0xD0DC88), CREAM, 0x651818),
    ("pine-moss", "18F231", 5, (0x5E7E2C, 0xA4D046, 0xD2DE8C), CREAM, 0x651818),
    ("pine-amber", "18F232", 8, (0x5A7A2C, 0xA2CC4C, 0xD4E092), CREAM, 0x8A5D20),
    ("pine-frost", "18F233", 13, (0x54703A, 0x8AAC4A, 0xC6CAA6), FROST, 0x651818),
)}
