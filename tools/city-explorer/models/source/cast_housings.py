"""Cast metal housings of the flyer and construction halls, built up from tiles.

Sprites 25F161 to 25F174 and 27F33, 27F34 and 27F37. The maps lay them out like a
frame of nine pieces, from one tile to ten across, over one, two or three storeys.
Plain cubes fill the middle. So each piece is closed by itself, fills its tile up to
the edge and rounds only what lies outside: one upper edge, or two and the corner.

The rounding has one radius everywhere, so an edge, a corner and the post below it
end in the same outline. No shade is painted in: the dark side of the sprites is the
light of the original."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF, ROUND, STEPS = 12, 6, 4
# A tile ends below 20, where the next one begins.
UP = 19.999


def cast(f, color):
    """Dull painted metal. Keep the pigment continuous across turned and stacked tiles."""
    def clouds(n, c, r):
        geometry = n.new("NewGeometry").outputs
        pos = geometry["Position"]
        at = n.new("SeparateXYZ", {"Vector": pos}).outputs
        normal = n.new("SeparateXYZ", {"Vector": geometry["Normal"]}).outputs
        offsets = []
        fade = interior = 1
        for axis, middle, half in ((0, 0, HALF), (1, 0, HALF), (2, UP * TALL / 2, UP * TALL / 2)):
            off = n.math("ABSOLUTE", n.math("SUBTRACT", at[axis], middle))
            offsets.append(off)
            distance = n.ramp(n.math("SUBTRACT", half, off), 0, 4)
            # Keep the original roughness. For pigment, follow the roll smoothly:
            # only a surface running across a tile boundary has a joint there.
            side = n.math("GREATER_THAN", off, half - 0.01)
            fade = n.math("MULTIPLY", fade, n.math("MAXIMUM", side, distance))
            facing = n.ramp(n.math("ABSOLUTE", normal[axis]), 0.15, 0.65)
            interior = n.math("MULTIPLY", interior, n.math("MAXIMUM", facing, distance))
        cloud = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(0.3, 5, distort=1.2), 0.5), fade)

        # At a joint the two tiles can disagree on the signs and order of x and y.
        # Fold just the border into a common frame, leaving the interior asymmetric.
        x, y, z = offsets
        border = n.new("CombineXYZ", {0: n.math("MINIMUM", x, y), 1: n.math("MAXIMUM", x, y), 2: z}).outputs[0]

        def patches(point):
            return n.new("TexNoise", {"Vector": point, "Scale": 0.19, "Detail": 3,
                                      "Distortion": 0.3}).outputs["Color"]

        pattern = n.mix(interior, patches(border), patches(pos))
        violet, blue, earth = n.new("SeparateColor", {"Color": pattern}).outputs[:3]
        c = n.mix(n.ramp(violet, 0.49, 0.59), rgb(0x86938C), rgb(0x807D8F))
        c = n.mix(n.ramp(blue, 0.56, 0.67), c, rgb(0x8192A4))
        c = n.mix(n.ramp(earth, 0.61, 0.71), c, rgb(0x847B6C))
        return c, n.math("ADD", r, n.math("MULTIPLY", cloud, 0.3)), None
    return f.paint("cast", color, 0.68, custom=clouds)


def finish(k, across, ahead, above, size):
    """Round shading for the outside alone. The flat sides keep their own direction,
    so that they look the same as the cube beside them."""
    ob = k.mesh.object()
    me, normals = ob.data, []
    low, high = -HALF, HALF
    for poly in me.polygons:
        flat = poly.normal
        for i in poly.vertices:
            x, y, z = me.vertices[i].co
            y = -y
            core = Vector((min(x, high - ROUND) if across else x, min(y, high - ROUND) if ahead else y,
                           min(z, UP * TALL - ROUND) if above else z))
            out = Vector((x, y, z)) - core
            way = Vector((out.x, -out.y, out.z)).normalized() if out.length > 1e-3 else flat
            # The joints cut straight across the rounding.
            normals.append(way if way.dot(flat) > 0.9 else flat)
    me.normals_split_custom_set(normals)
    bake([ob], size, occlusion=2.0, margin=16)


def housing(name, across=False, ahead=False, above=False):
    """across, ahead: round the side at +x, at +y. above: round the top there."""
    def build():
        k, f = Plan("housing"), Finish(name, bevel=0)
        ink = cast(f, 0x838B8C)
        turn = [i * pi / 2 / STEPS for i in range(STEPS + 1)]

        def outline(inset, z):
            """The plan at a height. Points stay in step from one ring to the next."""
            X, Y = HALF - (inset if across else 0), HALF - (inset if ahead else 0)
            if across and ahead:
                r = ROUND - inset
                bend = [(X - r + r * cos(a), Y - r + r * sin(a), z) for a in turn]
            else:
                bend = [(X, Y, z)]
            return [(-HALF, -HALF, z), (X, -HALF, z), *bend, (-HALF, Y, z)]

        rings = [outline(0, 0)]
        if above:
            for a in turn:
                rings.append(outline(ROUND * (1 - cos(a)), UP - ROUND * (1 - sin(a)) / TALL))
        else:
            rings.append(outline(0, UP))
        k.loft(rings, ink)
        finish(k, across, ahead, above, 512 if name != "cast-housing-block" else 256)
    return build


SIDES = ("the sides away from the camera", "underside")
MODELS = {
    "cast-housing-corner": entry(housing("cast-housing-corner", True, True, True), "25F161 25F163 27F33", *SIDES),
    "cast-housing-edge": entry(housing("cast-housing-edge", True, False, True), "25F162 25F164 25F165 25F167 25F169 27F34 27F37", *SIDES),
    "cast-housing-post": entry(housing("cast-housing-post", True, True), "25F172 25F174", *SIDES),
    "cast-housing-block": entry(housing("cast-housing-block"), "25F170", *SIDES),
}
