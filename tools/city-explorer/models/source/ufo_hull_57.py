"""The skin of the Alien Battleship: the blocks that step up its domed roof.

Sprites 57F2, F4, F5, F7, F9 and F10, and the ruddier F12, F14, F15, F17, F19 and F20.
The maps lay 2,392 of them side by side, in steps of two units. A block fills its tile
and is flat on top, where people stand, so blocks of one height join without a groove.
Only the light rounds off a step: its side faces out at the foot and half up at the top.

The paint folds over the edge onto all four sides and repeats from tile to tile. The
underside rests on the storey below and is left out."""

from kit import *

TALL = 32.66 / 20
# Half a tile, and the depth of the part of a side that catches light from above.
HALF, SOFT = 12.0, 2.0


def hide(name, height, seed, red, flecks):
    """Red blotches on brown. red: where they end, on top and on the sides."""
    def custom(n, c, r):
        # Unfold the sides, so that a blotch runs on over the edge.
        geometry = n.new("NewGeometry").outputs
        x, y, z = n.new("SeparateXYZ", {0: geometry["Position"]}).outputs
        across, along, up = n.new("SeparateXYZ", {0: geometry["True Normal"]}).outputs
        drop = n.math("SUBTRACT", height * TALL, z)
        ring = []
        for v, way in ((x, across), (y, along)):
            turn = n.math("MULTIPLY", n.math("ADD", v, n.math("MULTIPLY", way, drop)), TAU / 24)
            ring += [n.math("COSINE", turn), n.math("SINE", turn)]

        def blotch(size, offset, detail=2):
            """Noise on a closed ring each way, so that it comes back after one tile."""
            *at, w = (n.math("MULTIPLY_ADD", v, 24 / TAU / size, seed + offset + 7.3 * i) for i, v in enumerate(ring))
            place = n.new("CombineXYZ", dict(zip("XYZ", at))).outputs[0]
            return n.new("TexNoise", {"Vector": place, "W": w, "Scale": 1, "Detail": detail}, noise_dimensions="4D").outputs[0]

        # Red breaks up into brown, and brown is darkest in its heart. The sides hold less red.
        fine = blotch(2.6, 57, 1)
        edge = n.math("MULTIPLY_ADD", fine, 0.2, blotch(6, 0, 1))
        edge = n.math("SUBTRACT", edge, n.math("MULTIPLY_ADD", up, red[0] - red[1], red[1] + 0.1))
        deep = n.ramp(edge, -0.085, -0.105)
        c = n.mix(n.ramp(edge, -0.008, 0.008), c, rgb(0x8A3426))
        c = n.mix(n.math("MULTIPLY", n.ramp(edge, 0.12, 0.14), flecks), c, rgb(0xA0594A))
        c = n.mix(deep, c, rgb(0x43202A))
        r = n.math("MULTIPLY_ADD", n.math("SUBTRACT", fine, 0.5), 0.2, r)
        return c, r, (n.math("MULTIPLY", n.ramp(edge, -0.15, 0.1), 0.5), 1.0)

    ink = f"{name}.skin.hide"
    material(ink, 0x5A2F16, 0.85, bevel=0, custom=custom)
    return ink


def block(name, height, seed, red, flecks):
    def build():
        ink, m, top = hide(name, height, seed, red, flecks), Mesh(name), height * TALL
        plan = [(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]
        levels = [0, top] if height <= SOFT else [0, top - SOFT * TALL, top]
        m.f([m.v((*p, top)) for p in plan], ink)
        for p, q in zip(plan, plan[1:] + plan[:1]):
            m.grid([[m.v((*p, z)), m.v((*q, z))] for z in levels], ink)
        ob = m.object()
        me = ob.data
        bent = lambda f, p: f.normal + Vector((0, 0, 1.4 if f.normal.z < 0.5 and p.z > top - 0.01 else 0))
        me.normals_split_custom_set([bent(f, me.vertices[me.loops[k].vertex_index].co).normalized() for f in me.polygons for k in f.loop_indices])
        # Texels past an edge repeat its color, so that no joint shows from afar.
        bake([ob], 512, occlusion=0.1, margin=16)
    return build


HEIGHTS = 2, 4, 8, 12, 14, 18
# The first sprite's number less one, a seed for each height, how much of the top and of the
# sides stays brown, and how strong the flecks are. Of many seeds, these give all tops of a
# look one average color, so that no height shows as a ring from afar.
LOOKS = {
    "": (0, (56.5, 79.1, 169.5, 214.7, 237.3, 259.9), (0.5, 0.56), 0.0),
    "ruddy-": (10, (56.5, 169.5, 192.1, 22.6, 113.0, 226.0), (0.46, 0.51), 0.8),
}
MODELS = {
    f"battleship-hull-{word}{height}": (block(f"battleship-hull-{word}{height}", height, seed, *look), {
        "kind": "prop", "space": "ground", "status": "pilot", "covers": [f"57F{11 - height // 2 + add}"],
        "inferred": ["the two sides that face away in the sprite"],
    })
    for word, (add, seeds, *look) in LOOKS.items() for height, seed in zip(HEIGHTS, seeds)
}
