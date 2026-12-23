"""The hollow golden tubes of the alien incubator, as nine one-tile pieces.

The 39F sprites give the outline, the lumpy gold skin and the magenta inside.
Every piece ends on the same twelve-point ring, in the middle of a tile edge or
at the floor between storeys, so any two openings that face each other meet.
The alien plants join their own openings to these rings: do not resize them.
"""

from kit import *

SIDES, HALF, WALL = 12, 12.0, 0.9
TALL = math.sqrt(8 / 3)  # true height of one step of the 20-step map level
MIDDLE = 14.2 * TALL
# (reach from the middle of the tubes, outer radius). A riser ends below the next
# floor, where its rim hides the join.
LEVEL, UP, DOWN = (HALF, 8.0), ((19.999 - 14.2) * TALL, 8.8), (MIDDLE, 8.8)
# Bends start and finish with a short step, so their light matches a straight neighbour.
TURNS, THIRDS = (0, 0.06, 0.28, 0.5, 0.72, 0.94, 1), (0, 1 / 3, 2 / 3, 1)
CALM = 0.75  # swells of a straight run end this far along it


# Tubes meet in one flat plane: (a, b) lies in it and c is the distance from it.
# The map's +y is Blender's -Y.
def plan(a, b, c):
    return Vector((a, -b, MIDDLE + c))


def side(a, b, c):
    return Vector((a, -c, MIDDLE + b))


class Tubes(Mesh):
    """A mesh whose skins share corners, so light runs on over them."""

    def __init__(self, name):
        super().__init__(name)
        self.shared, self.rims = {}, {}

    def corner(self, p, mat, smooth=True):
        key = (mat, smooth, *(round(c, 5) for c in p))
        if key not in self.shared:
            self.shared[key] = self.v(p)
        return self.shared[key]

    def face(self, points, away, mat, smooth=True):
        """Add a face that looks along `away`, dropping corners that coincide."""
        ids = list(dict.fromkeys(self.corner(p, mat, smooth) for p in points))
        if len(ids) < 3:
            return
        q = [self.verts[i] for i in ids]
        normal = sum((a.cross(b) for a, b in zip(q, q[1:] + q[:1])), Vector())
        self.f(ids if normal.dot(away) > 0 else ids[::-1], mat, smooth)


def junction(m, arms, point, skin, lining):
    """Join tubes. `arms` holds the openings to +a, +b, -a and -b, or None."""
    lines, count = ((1, 0), (0, 1), (-1, 0), (0, -1)), sum(map(bool, arms))

    def spot(i, along, across, c):
        (x, y), (u, v) = lines[i], lines[(i + 1) % 4]
        return point(x * along + u * across, y * along + v * across, c)

    heart = spot(0, 0, 0, 0)

    def swell(p, core, t):
        x, y, z = p.x, -p.y, p.z - MIDDLE
        grow = 1 + 0.045 * max(0, 1 - abs(t) / CALM) * (sin(0.5 * x + 0.6 * z + 1) + sin(0.45 * y - 0.65 * z + 2.3))
        return core + (p - core) * grow

    def ring(lo, hi, make):
        return [make(cos(j * TAU / SIDES), sin(j * TAU / SIDES)) for j in range(lo, hi + 1)]

    def shell(inset, steps, mat):
        def quad(points, core):
            out = sum(points, Vector()) / len(points) - core
            m.face(points, -out if inset else out, mat)

        def sweep(rings, cores):
            for a, b, p, q in zip(rings, rings[1:], cores, cores[1:]):
                for j in range(1, len(a)):
                    quad([a[j - 1], a[j], b[j], b[j - 1]], (p + q) / 2)

        edges, quarter = [], SIDES // 4
        for i, arm in enumerate(arms):
            if not arm:
                continue
            reach, flat = arm[0], arm[1] - inset
            other, over = arms[(i + 1) % 4], arms[(i + 2) % 4]
            if other:
                # A corner bends over at most half a tile. A longer arm goes on straight.
                A, B, far = min(reach, HALF), min(other[0], HALF), other[1] - inset

                def at(t, c, s):
                    u, r = t * pi / 2, lerp(flat, far, t * t * (3 - 2 * t))
                    return spot(i, A - (A - r * c) * sin(u), B - (B - r * c) * cos(u), r * s)

                # Two arms alone make a whole bend. Otherwise only the inner half is
                # skin, and the outer half opens into the other arms.
                lo, hi = (0, SIDES) if count == 2 else (-quarter, quarter)
                sweep([ring(lo, hi, lambda c, s: at(t, c, s)) for t in steps], [at(t, 0, 0) for t in steps])
                if count > 2:
                    edges += [(s, [at(t, 0, s) for t in steps]) for s in (1, -1)]
            straight = over and i < 2
            if straight:
                # The closed side of a straight run, or all of it when nothing joins.
                marks = (-1, 1) if count > 2 or inset else (-1, -CALM, 0, CALM, 1)
                stops = [t * (over if t < 0 else arm)[0] for t in marks]
                cores = [spot(i, a, 0, 0) for a in stops]
                for s in (1, -1):
                    if count > 2 and arms[(i + (1 if s > 0 else 3)) % 4]:
                        continue
                    rows = [ring(-quarter, quarter, lambda c, v: spot(i, a, s * flat * c, flat * v)) for a in stops]
                    if not inset and count == 2:
                        rows = [[swell(p, core, t) for p in row] for row, core, t in zip(rows, cores, marks)]
                    sweep(rows, cores)
            if (count > 2 or not over) and reach - HALF > 0.01:
                stops = (HALF, reach)
                sweep([ring(0, SIDES, lambda c, s: spot(i, a, flat * c, flat * s)) for a in stops], [spot(i, a, 0, 0) for a in stops])
        # Light leaves the web straight, so no line shows where a tube runs into it.
        for s, path in edges:
            for p in path:
                m.rims[m.corner(p, mat)] = (spot(0, 0, 0, s) - heart) * (-1 if inset else 1)
        # The web between the arms. On a tee it runs in strips across the branch,
        # because a fan from one point leaves a groove down a branch that widens.
        if count == 3:
            for s in (1, -1):
                a, b = (path for sign, path in edges if sign == s)
                b = b[::-1]
                for k in range(len(a) - 1):
                    quad([a[k], a[k + 1], b[k + 1], b[k]], heart)
            return
        for s, path in edges:
            for a, b in zip(path, path[1:]):
                quad([spot(0, 0, 0, s * (LEVEL[1] - inset)), a, b], heart)

    shell(0, TURNS, skin)
    shell(WALL, THIRDS, lining)
    for i, arm in enumerate(arms):
        if not arm:
            continue
        reach, r = arm
        core, ahead = spot(i, reach, 0, 0), spot(i, 1, 0, 0) - heart
        outer, inner = ([spot(i, reach, q * cos(j * TAU / SIDES), q * sin(j * TAU / SIDES)) for j in range(SIDES)] for q in (r, r - WALL))
        for j in range(SIDES):
            n = (j + 1) % SIDES
            m.face([outer[j], outer[n], inner[n], inner[j]], ahead, skin, smooth=False)
        for row, mat, sign in ((outer, skin, 1), (inner, lining, -1)):
            for p in row:
                m.rims[m.corner(p, mat)] = (p - core).normalized() * sign


def steady(ob, m):
    """Point the light at each opening straight out from the tube, on both sides
    of a joint alike."""
    me = ob.data
    rims = {tuple(round(c, 4) for c in m.verts[i]): n for i, n in m.rims.items()}
    normals = [Vector(n.vector) for n in me.corner_normals]
    for f in me.polygons:
        if f.use_smooth:
            for k in f.loop_indices:
                key = tuple(round(c, 4) for c in me.vertices[me.loops[k].vertex_index].co)
                normals[k] = rims.get(key, normals[k])
    me.normals_split_custom_set(normals)


def paints(name, openings):
    SKIN, LINING = f"{name}.skin.hide", f"{name}.lining.gill"

    def inland(n):
        """0 at every opening and 1 a little way in, so two pieces meet in one plain color."""
        axes = n.new("SeparateXYZ", {0: n.pos}).outputs
        near = 99.0
        for axis, sign, reach in openings:
            near = n.math("MINIMUM", near, n.math("SUBTRACT", reach, n.math("MULTIPLY", axes[axis], sign)))
        return n.ramp(near, 0, 7)

    def gold(n, c, r):
        free = inland(n)
        # A few broad smooth bulges, bright on top and tan between.
        lump = n.ramp(n.noise(0.115, 0), 0.18, 0.82)
        c = n.mix(n.math("MULTIPLY", free, n.math("MULTIPLY", n.ramp(lump, 0.5, 1.0), 0.6)), c, rgb(0x988C46))
        c = n.mix(n.math("MULTIPLY", free, n.math("MULTIPLY", n.ramp(lump, 0.5, 0.0), 0.6)), c, rgb(0x7C6F34))
        # Soft yellow and tan patches, as on the sprites. They stop short of an
        # opening. The yellow turns lime where the alien maps' glow reaches it.
        clear, blob = n.ramp(free, 0, 0.45), n.noise(0.17, 1)
        for start, full, color in ((0.47, 0.36, 0x9C7A46), (0.49, 0.7, 0xF4DA4A)):
            c = n.mix(n.math("MULTIPLY", clear, n.math("MULTIPLY", n.ramp(blob, start, full), 0.9)), c, rgb(color))
        return c, r, (n.math("MULTIPLY", free, n.math("SUBTRACT", lump, 0.5)), 0.6)

    # Alien light turns tan pink, and makes brighter golds glow like lamps.
    material(SKIN, 0x8C8038, 0.5, metal=0.85, custom=gold, bevel=0)
    material(LINING, 0x8A2B58, 0.45, bevel=0)
    return SKIN, LINING


def tube(name, arms, point):
    # Where the openings lie, as (Blender axis, side, distance).
    openings = []
    for (a, b), arm in zip(((1, 0), (0, 1), (-1, 0), (0, -1)), arms):
        if arm:
            aim = point(a, b, 0) - point(0, 0, 0)
            axis = max(range(3), key=lambda k: abs(aim[k]))
            sign = 1 if aim[axis] > 0 else -1
            openings.append((axis, sign, arm[0] + (sign * MIDDLE if axis == 2 else 0)))
    skin, lining = paints(name, openings)
    m = Tubes(name)
    junction(m, arms, point, skin, lining)
    ob = m.object()
    steady(ob, m)
    # JPEG blocks are 16 texels wide. A narrower margin lets the black between the
    # islands into their edges, which draws a line along every joint.
    bake([ob], 512, occlusion=5, margin=16)


_ = None
PIECES = {
    "alien-tube": ((LEVEL, _, LEVEL, _), plan, (176, 177)),
    "alien-tube-bend": ((LEVEL, LEVEL, _, _), plan, (181, 178, 180, 179)),
    "alien-tube-tee": ((LEVEL, LEVEL, LEVEL, _), plan, (183, 185, 184, 182)),
    "alien-tube-cross": ((LEVEL, LEVEL, LEVEL, LEVEL), plan, (186,)),
    "alien-tube-riser": ((_, UP, _, DOWN), side, (187,)),
    "alien-tube-bend-up": ((LEVEL, UP, _, _), side, (174, 172, 175, 173)),
    "alien-tube-bend-down": ((LEVEL, _, _, DOWN), side, (189, 191, 188, 190)),
    "alien-tube-tee-up": ((LEVEL, UP, LEVEL, _), side, (206, 207)),
    "alien-tube-tee-down": ((LEVEL, _, LEVEL, DOWN), side, (205, 204)),
}
MODELS = {
    name: (lambda name=name, arms=arms, point=point: tube(name, arms, point), {
        "kind": "prop", "space": "ground", "status": "pilot", "covers": [f"39F{n}" for n in tags],
        "inferred": ["the sides that face away in the sprite", "the thickness of the wall"],
    })
    for name, (arms, point, tags) in PIECES.items()
}
