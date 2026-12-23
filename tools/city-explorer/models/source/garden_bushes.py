"""The bushes of the Senso-Vista and the alien maps. The game repaints its park
shrubs for them, so these follow the outlines of the park shrubs. They stand
hundreds of times on a map, so each keeps to a few hundred triangles."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
# Outlines from the ground up as (height, radius) shares of the whole plant.
FORMS = {
    "small": dict(h=9.6, r=7.6, line=[(0, .55), (.2, .92), (.5, 1), (.8, .85), (1, .32)]),
    "mound": dict(h=9.8, r=11, line=[(0, .8), (.18, 1), (.5, .9), (.8, .6), (1, .15)]),
    "crown": dict(h=19.9, r=11.7, trunk=True, line=[(.13, .5), (.27, 1), (.55, .86), (.74, .74), (.92, .8), (1, .3)]),
    # These stack into taller plants, so they run from storey to storey.
    "hedge": dict(h=19.9, r=11.7, wall=True, line=[(0, .9), (.2, 1), (.55, .94), (.94, .97), (1, .3)]),
    "spire": dict(h=19.9, r=9.6, line=[(0, .8), (.12, 1), (.4, .66), (.7, .38), (1, .06)]),
}
TURN = pi * (3 - math.sqrt(5))


def bush(name, form, seed, at, shades, flecks=None):
    def build():
        plan = FORMS[form]
        h, r, line, trunk, wall = plan["h"], plan["r"], plan["line"], plan.get("trunk"), plan.get("wall")
        rnd = random.Random(seed * 7919 + 17)
        mix = lambda a, b: lerp(a, b, rnd.random())
        core, leaf, wood = f"{name}.core.skin", f"{name}.leaf.skin", f"{name}.branch.grip"
        dark, mid, light = shades
        material(core, dark, 0.9, bevel=0, custom=leafy((dark, dark, mid), flecks, 0.9))
        material(leaf, mid, 0.8, bevel=0, custom=leafy(shades, flecks, 0.6))
        ox, oy = at[0] - 12, at[1] - 12
        m = Garden(name)
        put = lambda p: (p[0] + ox, p[1] + oy, p[2])
        deep = lambda z: h * lerp(.02, .95, z)

        def wide(z):
            i = max(1, next((i for i, (v, _) in enumerate(line) if v >= z), len(line) - 1))
            (y, q), (v, w) = line[i - 1], line[i]
            return r * lerp(q, w, max(0, min(1, (z - y) / (v - y))))

        # The core shows between the leaves and carries leaves of its own.
        sides, fill = 9, .86 if wall else .78
        m.mask = 1.0
        rings = []
        for i, (z, w) in enumerate(line):
            rings.append([(cos(a) * d, sin(a) * d, deep(z)) for a, d in
                          [((j + i * .5) * TAU / sides, r * w * fill * mix(.85, 1)) for j in range(sides)]])
        for i in range(1, len(rings)):
            inside = put((0, 0, deep((line[i][0] + line[i - 1][0]) / 2)))
            for j in range(sides):
                n = (j + 1) % sides
                m.face([put(p) for p in (rings[i - 1][j], rings[i - 1][n], rings[i][n], rings[i][j])], inside, core, True)
        m.face([put(p) for p in rings[-1]], put((0, 0, 0)), core)
        if trunk:
            m.face([put(p) for p in rings[0]], put((0, 0, h)), core)

        # Points stay inside the outline, the height and clear of a bare trunk.
        floor = deep(line[0][0]) * .8 / h if trunk else 0

        def hold(p):
            s, far = max(floor, min(1, p[2] / h)), max(1e-6, math.hypot(p[0], p[1]))
            pull = min(1, r * .99 / far, (wide(s) * 1.1 + .4) / far)
            return put((p[0] * pull, p[1] * pull, s * h))

        # Equal areas get equal numbers of leaf clumps.
        bands = [(q + w) * r * math.hypot((z - y) * h * T, (w - q) * r) for (y, q), (z, w) in zip(line, line[1:])]
        whole = sum(bands)
        count = {"small": 46, "mound": 52}.get(form, 62)
        size = math.sqrt(whole / count) * 1.75
        for k in range(count):
            s, i = (k + .5) / count * whole, 0
            while s > bands[i]:
                s -= bands[i]
                i += 1
            (y, q), (z, w) = line[i], line[i + 1]
            t, a = s / bands[i], k * TURN + rnd.random() * .7
            c, e = cos(a), sin(a)
            rise, run = (z - y) * h * T, (w - q) * r
            slope = math.hypot(rise, run)
            normal = Vector((c * rise / slope, e * rise / slope, -run / slope))
            # Each clump grows out of the core and hangs over the one below it.
            out, high = lerp(q, w, t) * r * fill * .97, deep(lerp(y, z, t)) * T
            middle, across = Vector((c * out, e * out, high)), Vector((-e, c, 0))
            down = -normal.cross(across)
            flat = abs(normal.z) > .8
            reach = size * mix(.95, 1.25) * (.8 if flat else 1)
            lift = (1 - fill) * r + 1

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
        if wall or trunk:
            # A rosette covers the middle of the flat top.
            for j in range(7):
                a, g, top = j * TAU / 7 + mix(-.2, .2), r * mix(.5, .72), h * .955
                c, e, half = cos(a), sin(a), mix(.26, .34)
                spot = lambda d, side, up: hold((g * (c * d - e * side), g * (e * d + c * side), top + up))
                m.leaf(spot(-.12, 0, .5), spot(.45, -half, .5), spot(1, 0, -.1), spot(.45, half, .5), put((0, 0, 0)), leaf)
        if trunk:
            material(wood, 0x413838, 0.85, bevel=0, vary=(0x4D4138, 1.2, 0.6))
            m.mask = 0.0
            m.rod([put(p) for p in [(0, 0, 0), (0, 0, h * .1), (.4, .2, h * .3)]], [1.3, 1, .8], wood, 5)
        finish(m, 512, 3.0)
    return build


SEA = (0x0C3430, 0x184C4E, 0x20614D)
ROT = (0x1C1810, 0x30351C, 0x464C28)
DARK = (0x14110C, 0x242217, 0x3A3E20)
ORANGE, GREEN = (0x79551C, 0.93), (0x206D08, 0.9)
PLOTS = [("mound", "mound", 12, (11, 13), "51F78", "57F61", DARK), ("small", "small", 10, (13, 13), "51F79", "57F62", DARK),
         ("crown", "crown", 13, (11.95, 12.05), "51F74", "57F57", ROT), ("spire", "spire", 3, (12.5, 13.5), "51F75", "57F58", ROT),
         ("hedge", "hedge", 14, (11.94, 12.08), "51F76", "57F59", ROT), ("dark-hedge", "hedge", 16, (12.12, 11.95), "51F77", "57F60", DARK)]
MODELS = {
    "senso-bush-mound": prop(bush("senso-bush-mound", "mound", 12, (11, 13), SEA, GREEN), ["50F89"], inferred=["far side"]),
    "senso-bush-small": prop(bush("senso-bush-small", "small", 10, (12.5, 13.5), SEA, GREEN), ["50F90"], inferred=["far side"]),
}
for kind, column, flecks in (("infested", 4, None), ("blighted", 5, ORANGE)):
    for plot in PLOTS:
        name = f"{kind}-bush-{plot[0]}"
        # The low pair barely changes colour between the two maps.
        MODELS[name] = prop(bush(name, *plot[1:4], plot[6], flecks if plot[1] not in ("mound", "small") else None), [plot[column]], inferred=["far side"])
