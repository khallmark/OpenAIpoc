"""Light versions of the craft equipment that stands in the alien ships. Each
one runs the library model's own script with fewer sides and without the parts
that the maps do not show, so the design and the colours stay shared."""

from importlib.util import module_from_spec, spec_from_file_location

from kit import *


def library(name):
    """A private copy of a script, so that its own models stay as they are."""
    spec = spec_from_file_location(f"fitted_{name}", Path(__file__).with_name(f"{name}.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Light(Mesh):
    """Draws the same shapes with fewer sides."""
    share, least, most, every = 0.45, 6, 8, 1

    def lathe(self, profile, mat, sides=16, **more):
        # Long, smooth curves keep every second station.
        if len(profile) > self.most:
            profile = [*profile[:-1:2], profile[-1]]
        return super().lathe(profile, mat, sides=max(self.least, round(sides * self.share)), **more)

    def grid(self, rows, mat, wrap=False, **more):
        super().grid([r[::self.every] for r in rows] if wrap and len(rows[0]) > 40 else rows, mat, wrap, **more)

    def tube(self, path, radius, mat, sides=10, **more):
        super().tube(path, radius, mat, sides=3, **more)

    def ball(self, at, r, mat, sides=14, rings=9, **more):
        super().ball(at, r, mat, sides=max(5, round(sides * 0.7)), rings=max(4, rings // 2), **more)

    def prism(self, outline, lo, hi, mat, axis="x", bevel=0):
        super().prism(outline, lo, hi, mat, axis, 0)


def fitted(name, script, make, size, middle, mesh=Mesh, texture=256, shape=None, **swaps):
    """Run a library script, but keep and bake only its first part, in ground
    units. middle goes to the middle of the tiles and the lowest point to the
    floor. The nose keeps pointing to the map's +y. shape(object) may cut it."""
    source, kept = library(script), []

    def done(objects, *_, **__):
        if shape:
            shape(objects[0])
        bake(objects[:1], texture, occlusion=0.8, margin=3)
        kept.append(objects[0])

    source.Mesh, source.finish, source.bake = mesh, done, done
    source.place = source.socket = lambda *_, **__: None
    for key, swap in swaps.items():
        setattr(source, key, swap(getattr(source, key)))
    getattr(source, make)()
    ob = kept[0]
    for other in [o for o in bpy.context.scene.objects if o != ob]:
        bpy.data.objects.remove(other)
    ob.matrix_world = Matrix()
    ob.name = ob.data.name = f"{name}-fitted"
    for slot in ob.material_slots:
        slot.material.name = slot.material.name.replace(name, ob.name, 1)
    ob.data.transform(Matrix.Diagonal((*size, 1)) @ Matrix.Translation([-v for v in middle]))
    axis = -min(v.co.z for v in ob.data.vertices)
    ob.data.transform(Matrix.Translation((0, 0, axis)))
    low, high = ([f(v.co[k] for v in ob.data.vertices) for k in range(3)] for f in (min, max))
    print("BUILT size", ob.name, [round(v, 1) for v in low], [round(v, 1) for v in high], "axis", round(axis, 2))


class Bomb(Light):
    """A Disruptor Bomb without the block and claws of its launcher."""
    share = 0.38

    def box(self, *args, **more):
        pass

    def tube(self, *args, **more):
        pass

    def lathe(self, profile, mat, **more):
        # The mouths of the scoops are shallow cups.
        super().lathe([profile[0], profile[1], profile[-1]] if mat.endswith("dark") else profile, mat, **more)


class Rocket(Light):
    """A Multi-Bomb. The net in its skin stands for the finest veins."""
    least, most = 4, 6

    def tube(self, path, radius, mat, **more):
        if not mat.endswith("vein"):
            super().tube(path, radius, mat, **more)


class Beam(Light):
    share, least = 0.6, 6


class Shield(Light):
    """Knurls keep their teeth, but fewer. Slats between the ports are left out."""
    share, every = 0.45, 3

    def box(self, lo, hi, mat, bevel=0):
        if not mat.endswith("frame.dark"):
            super().box(lo, hi, mat, 0.004)


def sparse(growth):
    return lambda *args, **more: growth(*args, **{**more, "sides": 8, "rings": 6, "strands": 24})


def footless(ob):
    """In the ships the Teleporter rests on its ring. The maps have no tile
    behind the column, so the ring stops there with two closed ends."""
    edge = 11.98 / 20.4
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    whole = lambda: [*bm.verts, *bm.edges, *bm.faces]
    bmesh.ops.bisect_plane(bm, geom=whole(), plane_co=(0, 0, 1.02), plane_no=(0, 0, 1), clear_inner=True)
    for at, way in (((-edge, 0, 0), (1, 0, 0)), ((0, edge, 0), (0, 1, 0))):
        bmesh.ops.bisect_plane(bm, geom=whole(), plane_co=at, plane_no=way)
    gone = [f for f in bm.faces if (c := f.calc_center_median()).x < -edge and c.y > edge]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    dark = next(i for i, s in enumerate(ob.material_slots) if s.material.name.endswith("dark"))
    for k, at, way in ((0, -edge, Vector((-1, 0, 0))), (1, edge, Vector((0, 1, 0)))):
        rim = [e for e in bm.edges if e.is_boundary and all(abs(v.co[k] - at) < 1e-5 for v in e.verts)]
        for f in (g for g in bmesh.ops.triangle_fill(bm, edges=rim, use_beauty=True)["geom"] if isinstance(g, bmesh.types.BMFace)):
            f.normal_update()
            if f.normal.dot(way) < 0:
                f.normal_flip()
            f.material_index, f.smooth = dark, False
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def prop(tags, **more):
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags.split(), **more}


def run(prefix, *spans):
    return " ".join(f"{prefix}{n}" for a, b in spans for n in range(a, b + 1))


def model(name, script, make, size, covers, middle=(0, 0, 0), inferred=(), **more):
    return f"{name}-fitted", (lambda: fitted(name, script, make, size, middle, **more), prop(covers, **({"inferred": list(inferred)} if inferred else {})))


MODELS = dict([
    model("disruptor-bomb-launcher", "alien_bombs", "disruptor", (4.6, 5.2, 4.6), run("53F", (208, 212)), (0, 0, -0.86), ["number of scoops"], mesh=Bomb),
    model("disruptor-multi-bomb-launcher", "alien_bombs", "multi", (12, 12.2, 12), run("55F", (194, 207)) + " 58F215 58F218", inferred=["tail"], mesh=Rocket),
    model("stasis-bomb-launcher", "alien_bombs", "stasis", (12, 12.1, 12), run("56F", (187, 189), (193, 194)), (0, 0.029, 0)),
    model("light-disruptor-beam", "disruptor_beams", "light", (13.6, 24, 13.6), run("51F", (192, 200)) + " 52F201 52F202", inferred=["end of the rear cage"], mesh=Beam, texture=512, growth=sparse),
    model("medium-disruptor-beam", "disruptor_beams", "medium", (12, 21.7, 12), run("54F", (193, 208)), inferred=["end of the rear cage"], mesh=Beam, texture=512, growth=sparse),
    model("heavy-disruptor-beam", "disruptor_beams", "heavy", (12.4, 16.3, 12.4), run("57F", (158, 161), (166, 169)) + " " + run("58F", (189, 192), (194, 200)), inferred=["end of the rear cage"], texture=512),
    model("large-disruption-shield", "field_devices", "large_shield", (11.6, 11.5, 11.4), " ".join((run("55F", (184, 189)), run("56F", (199, 204)), run("57F", (174, 179)), run("58F", (230, 235)))), mesh=Shield, texture=512),
    model("teleporter", "alien_modules", "teleporter", (20.4, 20.4, 15), run("53F", (213, 220)) + " " + run("57F", (203, 205)), texture=512, shape=footless),
])
USES = ["alien_bombs.py", "alien_modules.py", "alien_parts.py", "disruptor_beams.py", "equipment_parts.py", "field_devices.py"]
