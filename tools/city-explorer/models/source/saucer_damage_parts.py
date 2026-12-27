"""Impacts on the soft discs. Keep the skin's pattern mask under the burns."""

from types import FunctionType

from kit import Vector, bake, noise, rgb, smoothstep
from saucer_parts import hide, shell


def damaged_recipe(base, mesh, finish):
    """Run the intact recipe with local tools, leaving its module untouched."""
    def burnt_hide(*args, after, **kwargs):
        hide(*args, after=scorched(after), **kwargs)

    def keep_surface(m, hull, *args, **kwargs):
        m.hull = hull
        shell(m, hull, *args, **kwargs)

    # The original recipes bake immediately. Intercept that step before the
    # mesh is centred, while details can still follow the parametric surface.
    tools = dict(vars(base), Mesh=mesh, hide=burnt_hide, shell=keep_surface, finish=finish)
    build, info = base.MODELS[base.R]
    return {base.R + ".damaged": (FunctionType(build.__code__, tools), {**info, "variantOf": base.R})}


def scorched(after):
    def paint(n, col, rough):
        col, rough = after(n, col, rough)
        char = n.math("ADD", n.attr("burn"), n.math("SUBTRACT", n.noise(0.94, 6, distort=0.7), 0.5))
        col = n.mix(n.ramp(char, 0.12, 0.46), col, rgb(0x81282A))
        ash = n.mix(n.ramp(n.noise(2.8, 5), 0.36, 0.64), rgb(0x0C060A), rgb(0x38252A))
        return n.mix(n.ramp(char, 0.38, 0.68), col, ash), n.math("ADD", rough, n.math("MULTIPLY", n.ramp(char, 0.2, 0.8), 0.45))

    return paint


def damaged_shell(m, hits, summit=None):
    # Centre on the unbroken hull. Move the veins and nodules with the hide.
    mid = (min(p.z for p in m.verts) + (summit or max(p.z for p in m.verts))) / 2
    ob = m.object()
    mask = ob.data.attributes.new("burn", "FLOAT", "POINT")
    for vertex, burn in zip(ob.data.vertices, mask.data):
        p = vertex.co
        for center, radius, depth in hits:
            d = (p - center).length / radius
            if d < 1.4:
                burn.value = max(burn.value, 1 - smoothstep(0.35, 1.4, d))
                p.z -= depth * (1 - smoothstep(0, 1, d)) * (1 + 0.22 * noise.noise(p))
        p -= Vector((0, 0, mid))
    ob.data.update()
    bake([ob], 512, occlusion=4)
