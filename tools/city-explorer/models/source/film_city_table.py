"""The table a model city stands on, as 21 one-tile pieces that join edge to edge:
a wooden rim round a pale street plan with gray blocks, on columns and steel
trusses. The maps lay it in many sizes. The sprites show the trusses along the near
sides only; the far sides and their column repeat them.

About 290 pieces are on the maps, so the streets are painted, not modeled."""

from film_parts import *

USES = ["film_parts.py"]
TOP, UNDER = 19.6, 18.0

# Edges of the table a tile holds, its gray blocks as (x, y, X, Y), and which way its brace climbs.
TILES = {
    159: ("se", [(0, 0, 6.5, 7)]), 160: ("e", [(0, 0, 6.5, 24)], 1), 161: ("e", [(0, 0, 5.5, 18), (0, 22, 6.5, 24)]),
    162: ("e", [(0, 0, 5.5, 18), (0, 22, 6.5, 24)], 1), 163: ("e", [(0, 9, 5.5, 24)]), 164: ("ne", []),
    165: ("s", [(0, 0, 24, 7)]), 166: ("", [(0, 0, 24, 24)]), 167: ("", [(0, 0, 24, 18), (0, 22.5, 24, 24)]),
    168: ("", [(0, 9, 24, 24)]), 169: ("n", []), 170: ("s", [(0, 0, 21.5, 7)], 1), 171: ("", [(0, 0, 21.5, 24)]),
    172: ("n", [], 1), 173: ("s", [(15, 0, 24, 7)]), 174: ("", [(15, 0, 24, 24)]), 175: ("", [(15, 0, 24, 24)]),
    176: ("n", []), 177: ("sw", []), 178: ("w", []), 179: ("nw", []),
}


def streets(blocks):
    """Paint the gray blocks on the pale board, each with a narrow pale kerb."""
    def make(n, c, r):
        x, y, _ = xyz(n)[:3]
        x, y = n.math("ADD", x, 12.0), n.math("SUBTRACT", 12.0, y)
        solid = kerb = 0.0
        for x0, y0, x1, y1 in blocks:
            # A block goes on where it meets the edge of the tile.
            lo, hi = lambda v: v - 1 if v == 0 else v, lambda v: v + 1 if v == 24 else v
            for grow, which in ((0.0, "solid"), (0.35, "kerb")):
                b = n.math("MULTIPLY", inside(n, x, lo(x0) - grow, hi(x1) + grow), inside(n, y, lo(y0) - grow, hi(y1) + grow))
                if which == "solid":
                    solid = n.math("MAXIMUM", solid, b)
                else:
                    kerb = n.math("MAXIMUM", kerb, b)
        c = n.mix(kerb, c, rgb(0xE4E6E2))
        return n.mix(solid, c, rgb(0x8E8E8E)), r, (n.math("ADD", solid, kerb), 0.05)
    return make


def slab(pen, x, y, X, Y, z, Z, mat):
    """A raised slab. Neighbors carry it on, so it has no side on the edge of the tile."""
    pen.part()
    heart = ((x + X) / 2, (y + Y) / 2, z - 1)
    pen.face([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], heart, mat)
    for a, b in (((x, y), (X, y)), ((X, y), (X, Y)), ((X, Y), (x, Y)), ((x, Y), (x, y))):
        if not any(a[i] == b[i] and a[i] in (0, 24) for i in (0, 1)):
            pen.face([(*a, z), (*b, z), (*b, Z), (*a, Z)], heart, mat)


def table(tag):
    def build():
        edges, blocks, *climbs = TILES[tag]
        model = f"film-city-table-{tag}"
        s, pen = Stuff(model), Pen(model)
        plain = dict(bevel=0)
        along = s.new("rail-x", "paint", 0x8A5A38, 0.45, custom=grain(0x5E3820, 0), **plain) if set("ns") & set(edges) else None
        across = s.new("rail-y", "paint", 0x8A5A38, 0.45, custom=grain(0x5E3820, 1), **plain) if set("ew") & set(edges) else None
        street = s.new("street", "paint", 0xC7CBC7, 0.6, custom=streets(blocks) if blocks else None, **plain)
        has = edges.__contains__
        x, X = 10.5 if has("w") else 0, 23.7 if has("e") else 24
        y, Y = 8 if has("n") else 0, 23.7 if has("s") else 24
        # Where the street plan ends inside the rim.
        a, b, A, B = 15.5 if has("w") else 0, 13 if has("n") else 0, 13 if has("e") else 24, 13.5 if has("s") else 24
        pen.part()
        pen.face([(x, y, UNDER), (X, y, UNDER), (X, Y, UNDER), (x, Y, UNDER)], (12, 12, UNDER + 1), s.new("under", "dark", 0x3A2614, 0.8, **plain))
        if has("n"):
            slab(pen, x, y, X, b, UNDER, TOP, along)
        if has("s"):
            slab(pen, x, B, X, Y, UNDER, TOP, along)
        if has("w"):
            slab(pen, x, b, a, B, UNDER, TOP, across)
        if has("e"):
            slab(pen, A, b, X, B, UNDER, TOP, across)
        slab(pen, a, b, A, B, UNDER, TOP + 0.38, street)  # the blocks above stand on it

        # Trusses run along each edge between the columns.
        def truss(p, q, at, near):
            bar = lambda f, t, r, sides=4: pen.rod([at(*f), at(*t)], r, s.steel, sides, caps=False)
            bar((p, 5), (q, 5), 0.6)
            if near:
                bar((p, 11.3), (q, 11.3), 0.5, 3)
            if q - p < 20:
                return
            for u in (6, 18):
                bar((u, 5), (u, UNDER), 0.75, 3)
            bar((p + 0.6, 5 if climbs else UNDER), (q - 0.6, UNDER if climbs else 5), 0.5, 3)
        if edges:
            low, high = 15 if has("w") else 0, 20 if has("e") else 24
            top, end = 13 if has("n") else 0, 20 if has("s") else 24
            if has("s"):
                truss(low, high, lambda u, z: (u, 20, z), True)
            if has("n"):
                truss(low, high, lambda u, z: (u, 13, z), False)
            if has("e"):
                truss(top, end, lambda u, z: (20, u, z), True)
            if has("w"):
                truss(top, end, lambda u, z: (15, u, z), False)
        if len(edges) == 2:
            pen.turn([(3.9, 2), (3.9, 2.5), (2, 3.2), (1.9, UNDER)], s.white, at=(15 if has("w") else 20, 13 if has("n") else 20), sides=10)
        finish(pen, 256)
    return build


MODELS = {f"film-city-table-{tag}": prop(table(tag), tag, inferred=["underside", "far trusses"]) for tag in TILES}
