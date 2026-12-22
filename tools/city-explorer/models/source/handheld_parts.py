"""Parts the original artists repeat across the handheld weapons."""

from kit import *


class Plan:
    """Maps a side-view blueprint to model axes. The grip is the origin."""

    def __init__(self, scale, grip):
        self.scale, self.grip = scale, grip

    def y(self, px):
        return (px - self.grip[0]) / self.scale

    def z(self, py):
        return (self.grip[1] - py) / self.scale

    def r(self, px):
        return px / self.scale

    def at(self, px, py, x=0.0):
        """x is in blueprint pixels too, positive to the holder's left."""
        return (x / self.scale, self.y(px), self.z(py))

    def outline(self, points):
        return [(self.y(a), self.z(b)) for a, b in points]


def loft(m, rows, mat, ends=(True, True)):
    """Skin rings of points that run from the muzzle to the rear, each ring
    counter-clockwise when seen from the rear."""
    ids = [[m.v(p) for p in row] for row in rows]
    m.grid(ids, mat, wrap=True, flip=True)
    if ends[0]:
        m.cap(ids[0], mat, flip=False)
    if ends[1]:
        m.cap(ids[-1], mat, flip=True)
    return ids


def carve(m, profile, cutters, mat, at=(0, 0, 0), sides=40, arc=None, squash=(1, 1)):
    """Revolve a closed [(along Y, radius)] section and cut windows out of it.

    A cutter is (centre, half size, turn about Y in degrees): an elongated
    hole with round ends that points outwards. arc limits the section to that
    many degrees either side of the top."""
    bm = bmesh.new()
    turns = [i * TAU / sides for i in range(sides)] if arc is None else [math.radians(lerp(-arc, arc, i / sides)) for i in range(sides + 1)]
    rings = [[bm.verts.new((at[0] + r * sin(a) * squash[0], at[1] + h, at[2] + r * cos(a) * squash[1])) for h, r in profile] for a in turns]
    n = len(profile)
    for i in range(sides):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if arc is not None:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def temporary(b, name):
        me = bpy.data.meshes.new(name)
        b.to_mesh(me)
        b.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    body, tools = temporary(bm, "carve"), []
    for (cx, cy, cz), (width, length, depth), turn in cutters:
        b = bmesh.new()
        edge = min(width, length)
        points = []
        for i in range(12):
            a = (i + 0.5) * TAU / 12
            u, w = edge * cos(a), edge * sin(a)
            points.append((u + math.copysign(width - edge, u), w + math.copysign(length - edge, w)))
        low, high = ([b.verts.new((u, w, d)) for u, w in points] for d in (-depth, depth))
        b.faces.new(low[::-1])
        b.faces.new(high)
        for i in range(12):
            j = (i + 1) % 12
            b.faces.new((low[i], low[j], high[j], high[i]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.transform(Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(turn), 4, "Y"))
        tools.append(temporary(b, "cutter"))
        mod = body.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", tools[-1]
    done = bmesh.new()
    done.from_object(body, bpy.context.evaluated_depsgraph_get())
    for ob in (body, *tools):
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(done, verts=done.verts, dist=1e-4)
    # Separate the hard edges, so the round faces can be shaded smooth.
    bmesh.ops.split_edges(done, edges=[e for e in done.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.6])
    m.bm(done, mat)


def pistol_grip(m, top, bottom, r, mat, lobes=4.5, base=None):
    """Upright grip with finger grooves, as on the M4000 and the launchers."""
    a, b = Vector(top), Vector(bottom)
    m.tube([a.lerp(b, i / 16) for i in range(17)], lambda t: r * (0.94 + 0.11 * sin(t * TAU * lobes) + 0.10 * t), mat, sides=12,
           shape=lambda t, w: 0.74 + 0.30 * abs(sin(w)))
    if base:
        d = (b - a).normalized()
        m.tube([b - d * 0.04, b + d * 0.10], r * 1.12, base, sides=12, shape=lambda t, w: 0.80 + 0.30 * abs(sin(w)))


def fore_handle(m, top, bottom, r, mat, trim):
    """Straight front handle between two metal collars."""
    a, b = Vector(top), Vector(bottom)
    down = lambda t: a.lerp(b, t)
    m.tube([down(0), down(0.05), down(0.93), down(0.97)], r, mat, sides=14)
    m.tube([down(-0.03), down(0.06)], r * 1.14, trim, sides=14)
    m.tube([down(0.91), down(0.94), down(1.0), down(1.04)], lambda t: r * [1.06, 1.24, 1.24, 1.0][round(t * 3)], trim, sides=14)


def trigger(m, guard, blade, mat, trim, r=0.055):
    m.tube(guard, r, mat, sides=6)
    m.tube(blade, r * 0.9, trim, sides=6)


def finish(m, size, support, muzzle, palm=((0, -1, 0), (0, 0, 1)), occlusion=1.2):
    """Bake and add the three attachment points. The grip is the origin.

    grip and support are where a fist closes. Their forward is the way the
    knuckles point and their up is the thumb side, like grip_r and grip_l on
    an agent, so a left hand can take the support point's place directly."""
    ob = m.object()
    bake([ob], size, occlusion=occlusion)
    socket("grip", (0, 0, 0), ob, aim=(0, -1, 0))
    socket("support", support, ob, aim=palm[0], up=palm[1])
    socket("muzzle", muzzle, ob, aim=(0, -1, 0))


# A left hand under a fore-end: palm up, knuckles to the right, thumb forward.
CRADLE = ((-0.62, 0.0, 0.78), (0, -1, 0))
