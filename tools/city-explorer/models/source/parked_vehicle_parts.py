"""What the parked copies of the city vehicles add to the finished craft: an
inside. The Battlescape cuts a storey off, so a parked car is seen from above
without its roof. The city never shows that.

Points are (x, f, z), as in city_vehicle_parts.py. Back faces are not drawn, so
whatever can be seen from inside needs a surface of its own."""

from city_vehicle_parts import *

SEAT, CUSHION, LINING = 0xA23A28, 0xD6C2A6, 0xA2A5A3


def upholstery(p):
    """The red shells, pale cushions and grey walls of the map sprites."""
    material(f"{p}.seat.suit", SEAT, 0.55, 0.0, vary=(0x5A1C14, 3, 0.6), wear=(0xB8705C, 0.4), bevel=0.05)
    material(f"{p}.cushion.suit", CUSHION, 0.7, 0.0, vary=(0xA88F74, 3, 0.6), grime=(STYLE["grime"], 0.3), bevel=0.05)
    material(f"{p}.lining.suit", LINING, 0.75, 0.0, vary=(0x7E8180, 3, 0.6), bevel=0)


def rebuild(craft, name, **ours):
    """Run the build of a finished craft under another model's name and return
    its objects, not baked. ours replaces functions of craft while it runs."""
    old, made = craft.R, []
    names = {k: name + v[len(old):] for k, v in vars(craft).items() if k[0] != "_" and isinstance(v, str) and (v == old or v.startswith(old + "."))}
    ours = {**names, "bake": lambda objects, *rest, **more: made.extend(objects), "socket": lambda *rest, **more: None, **ours}
    theirs = {k: getattr(craft, k) for k in ours}
    try:
        vars(craft).update(ours)
        craft.build()
    finally:
        vars(craft).update(theirs)
    return made


def slim(objects, height=0.45):
    """Free the triangles that the inside of a car needs: drop the faces that
    look straight down at the floor it stands on, and join flat neighbours."""
    for ob in objects:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        low = [f for f in bm.faces if f.normal.z < -0.97 and max(v.co.z for v in f.verts) < height]
        bmesh.ops.delete(bm, geom=low, context="FACES")
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY")
        bm.to_mesh(ob.data)
        bm.free()


def tub(back, front, wide, power=2.4):
    """Plan of a cockpit: half its width at f, and how far it has opened."""
    mid, reach = (back + front) / 2, (front - back) / 2

    def at(f):
        if not back < f < front:
            return 0.0, 0.0
        return wide * (1 - abs((f - mid) / reach) ** power) ** (1 / power), min(1.0, (f - back) / 0.1, (front - f) / 0.1)

    at.stops = (back, back + 0.1, back + 0.3, front - 0.3, front - 0.1, front)
    return at


class Ring(list):
    """Section of a hull that remembers where it was cut."""


def opened(section, hole, floor):
    """section() of a craft with the cockpit sunk into its deck. The half gets
    two more strips after its last one: the wall of the cockpit and its floor."""
    def cut(f, shrink=1.0, push=0.0):
        whole = section(f, shrink, push)
        half = whole[:len(whole) // 2 + 1]
        wide, k = hole(f)
        side = max(range(len(half)), key=lambda i: half[i][0])
        rim = next(lerp(a[2], b[2], (a[0] - wide) / max(1e-9, a[0] - b[0])) for a, b in zip(half[side:], half[side + 1:]) if b[0] <= wide + 1e-9)
        y = half[0][1]
        half = [p if i <= side or p[0] > wide else (wide, y, rim) for i, p in enumerate(half[:-1])]
        deep = lerp(rim, floor, k)
        out = Ring(ring(half + [(wide, y, rim), (max(0.0, wide - 0.04 * k), y, deep), (0.0, y, deep)]))
        out.f = f if shrink == 1 and push == 0 else None
        return out
    return cut


def sunk(section, hole, inside):
    """solid() and hull() for a craft whose section is opened(). They add the
    stations of the hole and give its wall and floor the finish inside."""
    def loft(m, rows, mat, **more):
        if not isinstance(rows[0], Ring):
            return solid(m, rows, mat, **more)
        pick = mat if callable(mat) else lambda i, j: mat
        line = []
        for i, r in enumerate(rows):
            line.append((r, i))
            if r.f is not None and i + 1 < len(rows) and rows[i + 1].f is not None:
                line += [(section(f), i) for f in hole.stops if r.f + 1e-6 < f < rows[i + 1].f - 1e-6]
        n = len(line[0][0])
        old = n // 2 - 2  # strips in half of the finished section

        def skin(i, j):
            h = min(j, n - 1 - j)
            open_ = any(r.f is not None and hole(r.f)[1] > 0 for r, _ in line[i:i + 2])
            return inside if h >= old and open_ else pick(line[i][1], min(h, old - 1))

        solid(m, [r for r, _ in line], skin, **more)

    def body(m, section_, back, front, steps, mat, lip=(0.93, 0.80), push=0.10):
        a, b = lip
        loft(m, [section_(back, b, -push * 1.4), section_(back, a, -push), *(section_(lerp(back, front, k / steps)) for k in range(steps + 1)),
                 section_(front, a, push), section_(front, b, push * 1.4)], mat)

    return loft, body


def hollow_cabin(m, top, stops, half, base, waist, pick, power=2.8, round_=1.0, thick=0.05, inside=None):
    """cabin() as a shell, open below, with a finish of its own inside."""
    mid, reach = (stops[0] + stops[-1]) / 2, (stops[-1] - stops[0]) / 2
    rows = []
    for f in stops:
        z, = curve(top, f)
        w = half * max(0.02, 1 - abs((f - mid) / reach) ** power) ** (1 / power)
        sill = min(waist, z - 0.02)
        h = z - sill
        prof = [(1.0, 0.0), (0.965, 0.05), (0.90, 0.45), (0.80, 0.76), (0.76, 0.82), (0.58, 0.95), (0.30, 0.99)]
        prof = [(lerp(a, math.sqrt(max(0, 1 - b * b)), 1 - round_), b) for a, b in prof]
        out = [(w, base)] + [(w * a, sill + h * b) for a, b in prof] + [(0, z)]
        inner = [(x * (1 - thick), base + (y - base) * (1 - thick)) for x, y in (out[k] for k in (8, 6, 4, 1, 0))]
        rows.append(ring([(x, f, y) for x, y in inner + out]))
    n = len(rows[0])
    turn = len(inner) - 1  # the strip under the edge of the shell

    def skin(i, j):
        k = min(j, n - 1 - j)
        return pick((stops[i] + stops[i + 1]) / 2, k - turn) if k > turn else inside

    solid(m, rows, skin)


def dome(m, at, r, base, mat, inside, thick=0.05, stations=20, sides=7):
    """The part of an ellipsoid above base as a shell, open below."""
    rows = []
    for i in range(stations + 1):
        f = at[1] - r[1] * cos(pi * i / stations)
        k = max(0.04, sin(pi * i / stations))
        foot = max(-1.0, (base - at[2]) / (r[2] * k))
        a = math.asin(foot) if foot < 1 else pi / 2
        out = [(r[0] * k * cos(t), at[2] + r[2] * k * sin(t)) for t in (lerp(a, pi / 2, j / sides) for j in range(sides + 1))]
        out[-1] = (0.0, out[-1][1])
        inner = [(x * (1 - thick), base + (z - base) * (1 - thick)) for x, z in reversed(out)]
        rows.append(ring([(x, f, z) for x, z in inner + out]))
    n = len(rows[0])
    solid(m, rows, lambda i, j: mat if min(j, n - 1 - j) > sides else inside)


def seat(m, p, x, f, floor, top, half=0.46):
    """A bucket seat with its back at f, facing forward."""
    y = -f
    lean = lambda q: (q.x, q.y + 0.14 * (q.z - floor), q.z)
    m.box((x - half, y - 1.05, floor - 0.02), (x + half, y + 0.05, floor + 0.42), f"{p}.seat.suit", 0.10)
    m.box((x - half * 0.72, y - 1.00, floor + 0.36), (x + half * 0.72, y - 0.06, floor + 0.52), f"{p}.cushion.suit", 0)
    m.box((x - half, y - 0.05, floor + 0.25), (x + half, y + 0.25, top - 0.30), f"{p}.seat.suit", 0.10, taper=lean)
    m.box((x - half * 0.70, y - 0.13, floor + 0.50), (x + half * 0.70, y + 0.02, top - 0.36), f"{p}.cushion.suit", 0, taper=lean)
    m.box((x - half * 0.6, y + 0.02, top - 0.36), (x + half * 0.6, y + 0.24, top), f"{p}.seat.suit", 0.08, taper=lean)
    for s in (-1, 1):
        m.box((x + s * half - 0.06, y - 0.80, floor + 0.40), (x + s * half + 0.06, y + 0.05, floor + 0.72), f"{p}.seat.suit", 0)


def bench(m, p, half, f, floor, top):
    """A rear seat across the car with its back at f."""
    y = -f
    lean = lambda q: (q.x, q.y + 0.14 * (q.z - floor), q.z)
    m.box((-half, y - 0.85, floor - 0.02), (half, y + 0.05, floor + 0.40), f"{p}.seat.suit", 0.10)
    m.box((-half, y - 0.05, floor + 0.25), (half, y + 0.22, top), f"{p}.seat.suit", 0.10, taper=lean)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.06, s * (half - 0.08)))
        m.box((x0, y - 0.80, floor + 0.34), (x1, y - 0.06, floor + 0.50), f"{p}.cushion.suit", 0)
        m.box((x0, y - 0.13, floor + 0.50), (x1, y + 0.02, top - 0.08), f"{p}.cushion.suit", 0, taper=lean)


def dash(m, p, half, f, floor, top, wheel):
    """Dashboard with its face at f, and the steering wheel at x = wheel."""
    y = -f
    m.box((-half, y - 0.45, floor - 0.02), (half, y, top), f"{p}.seat.suit", 0.10)
    m.tube([(wheel, y - 0.02, top - 0.20), (wheel, y + 0.30, top + 0.06)], 0.045, f"{p}.dark", 6)
    m.lathe([(y + 0.27, 0.27), (y + 0.33, 0.27)], f"{p}.trim", at=(wheel, 0, top + 0.10), sides=14)
