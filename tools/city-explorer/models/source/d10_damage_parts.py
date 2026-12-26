"""Impact pass for the civil taxis and Airtrans, before the UV unwrap."""

from types import FunctionType

from city_vehicle_parts import *


def strike(m, hits):
    """Centre (x, forward, height), burn radius and inward displacement."""
    for (x, f, z), radius, push in hits:
        centre = Vector((x, -f, z))
        for i, p in enumerate(m.verts):
            d = (p - centre).length / radius
            if d < 1.55:
                m.masks[i] = max(m.masks[i], 1 - smoothstep(0.45, 1.55, d))
                if d < 1:
                    p += Vector(push) * ((1 - d*d)**2 * (1 + 0.24 * noise.noise(p * 2)))


def damaged(base, hits, mesh=Mesh, **parts):
    # The whole GLB hashes the complete base script. Give the same builder
    # local part substitutions without changing that script or its globals.
    class Hull(mesh):
        def lathe(self, profile, mat, **kwargs):
            # Only one of the two taxi tail lamps still works.
            if mat == base.RED and kwargs["at"][0] < 0:
                mat = base.DARK
            return super().lathe(profile, mat, **kwargs)

        def object(self):
            strike(self, hits)
            return super().object()

    def bake_damage(objects, size, occlusion):
        for slot in objects[0].material_slots:
            paint = PAINT[slot.name]
            if paint["glow"] or slot.name.endswith((".dark", ".rib.trim")):
                continue
            n = Existing(slot.material)
            soot = n.math("ADD", n.attr(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(2, 5), 0.5), 1.15))
            ash = n.mix(n.ramp(n.noise(6), 0.38, 0.68), rgb(0x080709), rgb(0x494041))
            burnt = n.ramp(soot, 0.34, 0.68)
            paint["color"] = n.mix(burnt, n.mix(n.ramp(soot, 0.19, 0.48), paint["color"], rgb(0x713B18)), ash)
            paint["rough"] = n.math("ADD", paint["rough"], n.math("MULTIPLY", burnt, 0.62))
        bake(objects, 512, occlusion=occlusion, margin=3)

    material(base.R + ".rib.trim", 0xB4AA98, 0.42, 0.78, wear=(0xEBE6D8, 0.6))
    FunctionType(base.build.__code__, dict(vars(base), Mesh=Hull, bake=bake_damage, **parts))()
