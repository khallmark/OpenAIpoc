"""The round walls of the People Tubes: orange mottled panels that stand in a ring.

Sprites 35F52 to 35F65 are the half of the ring on the side of low x, and 35F66 to 35F79
the other half. The ring has a radius of five tiles, so it crosses the borders of the
tiles at whole ones: 1, 3 and 4 tiles from its middle. That leaves four lengths of arc.
Every tile shows one of them, turned about the middle of the ring.

A panel curves about a point 120 units back along x. Its origin is the middle of its foot.
Both ends lie on a radius, so that two panels touch over the whole of their ends, and the
panel of the next storey stands on its top. The mottles run on over all of these joints."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The inner side also covers the post 35L27, which the maps put behind it.
RADIUS, INNER, OUTER, STOREY = 120, 117.5, 121, 20
# A tile ends below 20, where the next one begins.
UP = 19.99


def turned(tiles):
    """Angle in the ring where it crosses the border this many tiles from its middle."""
    return math.asin(tiles * 24 / RADIUS)


def mottled(half):
    """Yellow, tan and brown spots. Both ways round, the pattern lies on a circle in the
    noise, so that it ends as it began. All panels share the point where theirs ends."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        x = n.math("ADD", x, RADIUS)
        far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
        along = n.math("MULTIPLY", n.math("ARCTAN2", y, x), pi / half)
        up = n.math("MULTIPLY", z, TAU / (STOREY * TALL))
        wide, high = 2 * half * RADIUS / TAU, STOREY * TALL / TAU
        circle = lambda op, angle, size: n.math("MULTIPLY", n.math(op, angle), size)
        # The two sides and the ends lie apart, so each has spots of its own.
        spot = n.new("CombineXYZ", {
            0: n.math("ADD", n.math("ADD", circle("COSINE", along, wide), wide), far),
            1: circle("SINE", along, wide), 2: circle("COSINE", up, high)}).outputs[0]
        speck = lambda scale, shift, detail=2: n.new(
            "TexNoise", {"Vector": spot, "W": n.math("ADD", circle("SINE", up, high), shift), "Scale": scale, "Detail": detail, "Roughness": 0.6},
            noise_dimensions="4D").outputs[0]
        pale, tan, brown = speck(0.42, 0), speck(0.6, 40), speck(0.75, 80)
        c = n.mix(n.math("MULTIPLY", n.ramp(tan, 0.5, 0.58), 0.85), c, rgb(0xE09A42))
        c = n.mix(n.math("MULTIPLY", n.ramp(pale, 0.55, 0.61), 0.95), c, rgb(0xFFE058))
        c = n.mix(n.math("MULTIPLY", n.ramp(brown, 0.61, 0.66), 0.85), c, rgb(0xB08450))
        return c, r, (n.math("SUBTRACT", pale, brown), 0.25)
    return make


def panel(name, start, end):
    half = (turned(end) - turned(start)) / 2

    def build():
        k, f = Plan("panel"), Finish(name, bevel=0)
        ink = f.paint("panel", 0xFFBC55, 0.62, custom=mottled(half))
        steps = 3 if half < 0.13 else 4
        # From one end to the other, the four corners of the cut through the panel.
        cut = lambda a: [(r * cos(a) - RADIUS, r * sin(a), z) for r, z in ((INNER, 0), (OUTER, 0), (OUTER, UP), (INNER, UP))]
        k.loft([cut(half * (2 * i / steps - 1)) for i in range(steps + 1)], ink)
        ob = k.mesh.object()
        # The sides shade as a true round, also where the next panel goes on.
        me, normals = ob.data, []
        for face in me.polygons:
            for i in face.vertices:
                x, y, _ = me.vertices[i].co
                out = Vector((x + RADIUS, y, 0)).normalized()
                side = out.dot(face.normal)
                normals.append(out * math.copysign(1, side) if abs(side) > 0.9 else face.normal.copy())
        me.normals_split_custom_set(normals)
        bake([ob], 512, occlusion=2.0, margin=8)
    return build


MODELS = {name: entry(panel(name, *size), tags, *hidden) for name, size, tags, *hidden in (
    ("tube-wall-side", (0, 1), "35F52 35F58 35F59 35F65", "far side"),
    ("tube-wall-bend", (1, 2), "35F53 35F57 35F60 35F64", "far side"),
    ("tube-wall-turn", (2, 3), "35F54 35F56 35F61 35F63", "far side"),
    ("tube-wall-corner", (3, 4), "35F55 35F62", "far side"),
)}
