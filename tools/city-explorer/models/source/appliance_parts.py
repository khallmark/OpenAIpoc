"""Shapes and finishes shared by the Appliances Factory's goods.

The goods stand on many tiles at once, so they are cheap: small edges are
baked into the normal map instead of modelled. Here +Y is the front, as on the
maps, and h() turns a map height of 20 per floor into a true one. Many goods
also stand on conveyor belts, whose surface is BELT below the floor, so their
feet or plinths reach down that far."""

from item_parts import *

SHARED = ["appliance_parts.py", "item_parts.py"]
TALL = 32.66 / 20
BELT = -1.99 * TALL  # at exactly 2 the maps' tile cut can lose the underside


def h(z):
    return z * TALL


class Goods(Look):
    """Clean factory finishes: hardly any dirt, wear or grain."""

    def new(self, name, color, rough=0.4, metal=0.0, **more):
        return super().new(name, color, rough, metal, **{"bevel": 0.16, "grime_size": 1.0, **more})

    def paint(self, name, color, rough=0.34, **more):
        return self.new(f"{name}.paint", color, rough, 0.0, **more)

    def metal(self, name, color, rough=0.28, **more):
        return self.new(f"{name}.trim", color, rough, 0.5, **more)

    def matte(self, name, color, rough=0.75, **more):
        return self.new(f"{name}.dark", color, rough, 0.0, **more)

    def lens(self, name, color, rough=0.1, **more):
        return self.new(f"{name}.visor", color, rough, 0.0, **more)


def start(name):
    """A mesh drawn with +Y ahead, which is -Y in Blender."""
    m = Mesh(name)
    m.xf, m.mirror = Matrix.Diagonal((1, -1, 1, 1)), True
    return m


@contextmanager
def leaning(m, slope, at=0.0):
    """Shear everything back by slope for each unit of height above at."""
    base = m.xf.copy()
    m.xf = m.xf @ Matrix(((1, 0, 0, 0), (0, 1, -slope, slope * at), (0, 0, 1, 0), (0, 0, 0, 1)))
    yield m
    m.xf = base


def outline(w, d, r, n=1):
    """A rectangle of half sizes w and d with rounded corners, anticlockwise."""
    r = min(r, w, d)
    turn = [(sx, sy, k * pi / 2 + i * pi / 2 / n) for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for i in range(n + 1)]
    return [(sx * (w - r) + r * cos(a), sy * (d - r) + r * sin(a)) for sx, sy, a in turn]


def stack(m, mat, rings, at=(0, 0), n=1, caps=(True, True)):
    """Rounded rectangles above each other, from (height, half width, half depth, corner)."""
    return loft(m, mat, [[(at[0] + x, at[1] + y, z) for x, y in outline(w, d, r, n)] for z, w, d, r in rings], caps=caps)


def slab(m, lo, hi, mat, r=0.6, e=0.25, n=1):
    """A block with rounded corners and an eased top edge."""
    (x, y, z), (X, Y, Z) = lo, hi
    w, d = (X - x) / 2, (Y - y) / 2
    return stack(m, mat, [(z, w, d, r), (Z - e, w, d, r), (Z, w - e, d - e, max(0.05, r - e * 0.5))], ((x + X) / 2, (y + Y) / 2), n)


def block(m, lo, hi, mat, top=0.0):
    """Twelve triangles. top draws the upper face in on every side."""
    (x, y, z), (X, Y, Z) = lo, hi
    ring = lambda i, k: [(x + i, y + i, k), (X - i, y + i, k), (X - i, Y - i, k), (x + i, Y - i, k)]
    return loft(m, mat, [ring(0, z), ring(top, Z)])


def key(m, x, y, z, w, d, high, mat, top=0.12):
    """A key without the underside nobody sees."""
    ring = lambda i, k: [(x - w + i, y - d + i, k), (x + w - i, y - d + i, k), (x + w - i, y + d - i, k), (x - w + i, y + d - i, k)]
    return loft(m, mat, [ring(0, z), ring(top, z + high)], caps=(False, True))


def bend(points, steps):
    """A smooth path through a few points."""
    along = [0.0]
    for a, b in zip(points, points[1:]):
        along.append(along[-1] + (Vector(b) - Vector(a)).length)
    keys = [(t, *p) for t, p in zip(along, points)]
    return [curve(keys, along[-1] * i / steps) for i in range(steps + 1)]


def thick(*sizes):
    """A radius that runs evenly through sizes from one end to the other."""
    def at(t):
        i = min(len(sizes) - 2, int(t * (len(sizes) - 1)))
        return lerp(sizes[i], sizes[i + 1], t * (len(sizes) - 1) - i)
    return at


def crisp(ob, angle=38):
    """Shade flat faces flat and round ones round, whatever their triangles."""
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(angle))
    even = ob.modifiers.new("even", "WEIGHTED_NORMAL")
    even.keep_sharp = True
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=even.name)
    return ob


def center(parts):
    """Put the middle of the footprint at the origin."""
    bpy.context.view_layer.update()
    spots = [o.matrix_world @ v.co for o in parts for v in o.data.vertices]
    x, y = ((min(p[k] for p in spots) + max(p[k] for p in spots)) / 2 for k in (0, 1))
    parts[0].data.transform(Matrix.Translation((-x, -y, 0)))
    for o in parts[1:]:
        o.matrix_world = Matrix.Translation((-x, -y, 0)) @ o.matrix_world
    bpy.context.view_layer.update()


def finish(m, size=512, angle=38):
    parts = [crisp(o, angle) for o in ([m.object()] if isinstance(m, Mesh) else m)]
    center(parts)
    # The usual 12 samples leave faint smudges on plain white enamel.
    bpy.context.scene.cycles.samples = 96
    bake(parts, size, occlusion=1.6)


def prop(build, tags, *inferred, **more):
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags.split(), "inferred": list(inferred), **more}
