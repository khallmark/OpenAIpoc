"""What the fittings inside the alien ships share: their frame, bone, dark hide,
hull skin and steel.

Fittings are written the way the maps hold them: x and y run along the map's
axes, z is a true height, and the origin is on the floor in the middle of the
footprint. The front is toward +x. The map's +y is Blender's -Y, so ground()
mirrors what it is given."""

from flesh_parts import *

LEVEL = 32.66  # the height of one storey
T = LEVEL / 20  # one step of the maps' height
SHARED = ["ufo_fitting_parts.py", "flesh_parts.py", "creature_parts.py"]


def ground(name):
    m = Mesh(name)
    m.xf = Matrix.Diagonal((1, -1, 1, 1))
    m.mirror = True
    return m


def prop(tags, **more):
    """Facts for the file. tags are the map sprites that the model replaces."""
    return {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags.split(), **more}


def patch(m, points, out, mat, smooth=False):
    """A flat face that looks toward out."""
    p = [Vector(q) for q in points]
    n = sum((a.cross(b) for a, b in zip(p, p[1:] + p[:1])), Vector())
    m.f([m.v(q) for q in (p if n.dot(Vector(out)) > 0 else p[::-1])], mat, smooth)


def sheet(m, points, out, mat, smooth=True):
    """A curved face through rows of points that looks toward out."""
    a, b, c = Vector(points[0][0]), Vector(points[0][-1]), Vector(points[-1][0])
    rows = [[m.v(q) for q in row] for row in points]
    m.grid(rows, mat, smooth=smooth, flip=(b - a).cross(c - a).dot(Vector(out)) < 0)


def rod(m, a, b, r, mat, sides=10):
    m.tube([a, b], r, mat, sides=sides)


# ---------------------------------------------------------------- materials


def bone(p, name="claw", stain=None):
    """Old, knobbly bone. stain is (colour, from height, to height)."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.10, 0.40, 0.66), 0xA9A898, 0.7)
        s.over(s.blot(0.13, 0.52, 0.76), 0x5F5F54, 0.6)
        if stain:
            s.over(s.mul(s.ramp(s.z, stain[2], stain[1]), s.blot(0.22, 0.42, 0.56)), stain[0], 0.65)
        swell = n.noise(0.35, 3)
        s.aged(swell, 0x33332A, 0xC8C5B2, low=0.6, high=0.25)
        s.raise_(swell, 1.0)
        s.raise_(n.noise(1.4, 3), 0.18)
        return s.done(0.9)
    material(f"{p}.{name}", 0x87877A, 0.6, custom=paint, grime=(0x23231B, 0.75), bevel=0, grime_size=3.0)
    return f"{p}.{name}"


def sinew(p):
    def paint(n, c, r):
        s = Skin(n, c, r)
        fibre = n.noise(1.0, 4, n.scaled((1.6, 1.6, 0.25)))
        s.over(s.ramp(fibre, 0.4, 0.65), 0x5B5B4E, 0.7)
        s.raise_(fibre, 1.0)
        return s.done(0.4)
    material(f"{p}.sinew.hide", 0x34342B, 0.6, custom=paint, grime=(0x101009, 0.7), bevel=0, grime_size=2.0)
    return f"{p}.sinew.hide"


def dark_hide(p, lights=()):
    """Wet, near-black hide with a green bloom. lights are (points, [(colour,
    radius), ...]), painted from the outermost ring inward."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(0.13, 0.42, 0.68), 0x4A4440, 0.7)
        s.over(s.blot(0.12, 0.58, 0.72), 0x465222, 0.6)
        swell = n.noise(0.4, 3)
        s.aged(swell, 0x0E0B0B, 0x6E665E, low=0.6, high=0.25)
        for points, rings in lights:
            for tone, reach in rings:
                s.over(s.near(points, reach * 0.55, reach), tone, 0.95)
        s.raise_(swell, 1.0)
        s.raise_(n.noise(1.2, 3), 0.2)
        return s.done(0.7)
    material(f"{p}.hide", 0x352F2D, 0.42, custom=paint, grime=(0x090606, 0.7), bevel=0, grime_size=2.5)
    return f"{p}.hide"


def glow(p, name, tone, power):
    full = f"{p}.{name}.glow" if name else f"{p}.glow"
    material(full, tone, bevel=0)
    PAINT[full]["glow"] = power
    return full


def hull(p, size=0.85, red=0.62):
    """The mosaic of green, ochre and brick scales that covers the ships. A
    lower `red` turns more of them brick."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        drift = n.new("VectorMath", {0: n.new("TexNoise", {"Vector": n.pos, "Scale": 0.7, "Detail": 2}).outputs[1], 1: (0.9,) * 3}, operation="MULTIPLY").outputs[0]
        at = n.new("VectorMath", {0: n.pos, 1: drift}, operation="ADD").outputs[0]
        pick = n.new("SeparateColor", {"Color": n.cells(size, vector=at, out="Color")}).outputs
        for channel, low, tone in ((0, 0.45, 0x7A5A1C), (1, red, 0x6E2C17), (2, 0.66, 0x7F8A3C), (0, 0.90, 0xB8953A)):
            s.over(n.math("GREATER_THAN", pick[channel], low), tone, 0.85)
        s.over(s.blot(0.10, 0.42, 0.66), 0x2B2A10, 0.4)
        edge = n.cells(size, "DISTANCE_TO_EDGE", at)
        s.over(s.ramp(edge, 0.16, 0.03), 0x171408, 0.8)
        s.raise_(s.ramp(edge, 0.0, 0.3), 1.0)
        s.raise_(n.noise(1.8, 3), 0.25)
        return s.done(0.35)
    material(f"{p}.hide", 0x4E5A26, 0.48, custom=paint, grime=(0x0D0B04, 0.6), bevel=0, grime_size=2.0)
    return f"{p}.hide"


def steel(p, name="plate", tone=0x8B8D90, rough=0.42, metal=0.8, light=0xB4B6B8):
    slot = f"{p}.{name}"
    material(slot, tone, rough, metal, vary=(light, 0.12, 0.2), wear=(0xD6D8DA, 0.3), grime=(0x1C1C1E, 0.4), bevel=0.12, grime_size=2.5)
    return slot


def finish(m, size=512, occlusion=5.0, organic=False, tiles=(1, 1)):
    """Press the model flat where it would leave its tiles or the floor, then
    bake."""
    x, y = (12 * n - 0.02 for n in tiles)
    m.verts = [Vector((max(-x, min(x, p.x)), max(-y, min(y, p.y)), max(0.0, p.z))) for p in m.verts]
    ob = m.object()
    if organic:
        bake_hide(ob, size, occlusion)
    else:
        bake([ob], size, occlusion=occlusion, margin=4)
    # Fire and lamps shine by themselves and should not mirror the room.
    for slot in ob.material_slots:
        if slot.material.name.endswith("glow"):
            b = next(n for n in slot.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = (*[0.3 * v for v in b.inputs["Base Color"].default_value[:3]], 1)
            b.inputs["Roughness"].default_value = 1.0
