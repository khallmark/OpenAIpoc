"""Impact finishes and broken side pods for civil vehicles."""

from types import FunctionType

from city_vehicle_parts import *


def damaged(base, hits, mesh=Mesh, **parts):
    # The whole hull hashes its builder. Substitute parts only for this call,
    # without changing the original source or the module's globals.
    class Hull(mesh):
        def object(self):
            impacts(self, hits)
            return super().object()

    def bake_damage(objects, size, occlusion):
        bake(objects, 512, occlusion=occlusion)

    FunctionType(base.build.__code__, dict(vars(base), Mesh=Hull, finishes=paints,
                                           bake=bake_damage, **parts))()


def paints(prefix, body, seams):
    finishes(prefix, body, seams)
    for slot in ("paint", "trim", "visor", "lamp.trim"):
        name = f"{prefix}.{slot}"
        n = Existing(bpy.data.materials[name])
        p = PAINT[name]
        flecks = n.math("SUBTRACT", n.noise(1.8, 5), 0.5)
        burn = n.ramp(n.math("ADD", n.attr(), n.math("MULTIPLY", flecks, 1.2)), 0.22, 0.74)
        ash = n.mix(n.ramp(n.noise(5, 4), 0.40, 0.62), rgb(0x100E0D), rgb(0x493C35))
        p["color"] = n.mix(burn, p["color"], ash)
        p["rough"] = n.math("ADD", p["rough"], n.math("MULTIPLY", burn, 0.62), clamp=True)
    material(f"{prefix}.rib.trim", 0xAD9C86, 0.44, 0.78, wear=(0xEEE5D8, 0.7))


def impacts(m, hits):
    # Centres and displacements in (across, forward, up), like the lofts.
    for (x, f, z), radius, (dx, df, dz) in hits:
        centre, push = Vector((x, -f, z)), Vector((dx, -df, dz))
        for i, p in enumerate(m.verts):
            d = (p - centre).length / radius
            if d < 1.6:
                m.masks[i] = max(m.masks[i], 1 - smoothstep(0.45, 1.6, d))
                if d < 1:
                    p += push * (1 - d * d) ** 2 * (0.9 + 0.28 * noise.noise(p * 1.8))


def broken_pod(m, rows, prefix):
    """Shear the final ring, fold it inwards and cap the recessed bulkhead."""
    end = rows.pop()
    x0, f0, z0 = sum(map(Vector, end), Vector()) / len(end)
    for scale, depth in ((1, 0), (0.84, 0), (0.74, 0.52)):
        row = []
        for i, (x, f, z) in enumerate(end):
            cut = 0.28 * (z - z0) + (0.18, -0.16, 0.05, -0.09, 0.24)[i % 5]
            row.append((lerp(x0, x, scale), f0 + (depth or cut), lerp(z0, z, scale)))
        rows.append(row)
    solid(m, rows, lambda i, j: prefix + (".dark" if i == len(rows) - 2 else
                                         ".rib.trim" if i == len(rows) - 3 else ".paint"))
    for dx in (-0.32, 0.04, 0.38):
        m.tube([(x0 + dx, -f0 - 0.56, z0), (x0 + dx * 1.2, -f0 + dx, z0 + 0.12)],
               0.085, f"{prefix}.rib.trim", 8)
