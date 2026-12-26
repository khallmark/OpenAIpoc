"""Miniature tower blocks for the model city. Where a sprite shows a rough brown
face, the building goes on in the next tile, so it ends flush with the edge and
carries on there. The table under it reaches the next floor, so it stands at height
0 of its tile. The far faces repeat the near ones. Windows are painted: a
building is a plain box and a roof, because a city holds dozens of them."""

from film_parts import *

USES = ["film_parts.py"]

# Buildings as (x, y, X, Y, height, facade, cut corners). "ribs" have upright fins,
# "grid" rows of windows, "bands" pale balconies between blank ends, "lobby" a pale
# panel beside a dark front and "plain" nothing.
TILES = {
    180: [(7.5, 0, 20, 6.5, 13, "ribs")],
    181: [(7.5, 8.5, 20, 24, 13, "ribs"), (7.5, 1, 13.5, 8.5, 11, "grid"), (14, 1, 21.5, 8.5, 6.5, "grid")],
    182: [(1, 10.5, 11, 20.5, 20, "grid"), (1, 10.5, 11, 20.5, 9.5, "lobby"), (14, 3, 23.5, 14, 13.8, "grid"), (17, 0.3, 23.5, 3, 8, "plain")],
    183: [(1, 10.5, 11, 20.5, 4, "grid")],
    185: [(6, 12, 16, 22, 12.5, "ribs")],
    186: [(0, 1, 5, 17, 4.3, "plain"), (0, 1, 2.5, 13, 11.8, "grid")],
    187: [(0, 12.5, 3.4, 22, 10, "grid")],
    188: [(3, 6, 12.5, 16, 8.6, "ribs"), (3, 7.5, 9, 15.2, 12.8, "plain"), (15, 1, 24, 17, 4.3, "grid"), (17, 1, 24, 13, 11.8, "grid")],
    189: [(0, 10, 9, 21.5, 8.5, "bands"), (18.5, 12.5, 24, 22, 10, "grid")],
    190: [(0, 10, 9, 21.5, 8.5, "bands"), (18.5, 12.5, 24, 22, 10, "grid"), (7, 4.5, 18.7, 7.8, 14.8, "ribs")],
    192: [(1, 10.5, 11, 20.5, 20, "grid"), (13, 13, 22.5, 22, 18.5, "grid", 2)],
    193: [(1, 10.5, 11, 20.5, 4, "grid")],
}
CEILING = 19.9
WALL = {"lobby": 0x241C1C, "bands": 0x46484A, "plain": 0x342C2C, "ribs": 0x363234, "grid": 0x3E3C3E}


def facade(kind, x, y, X, Y, top):
    """Paint the windows. u runs along whichever wall faces us, z up from the floor."""
    def make(n, c, r):
        px, py, pz = xyz(n)[:3]
        ax, _, up_ = facing(n)
        side = n.math("GREATER_THAN", ax, 0.6)
        mx, my = n.math("SUBTRACT", px, x - 12.0), n.math("SUBTRACT", n.math("SUBTRACT", 12.0, py), y)
        u = n.math("ADD", n.math("MULTIPLY", side, my), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, side), mx))
        wide = n.math("ADD", n.math("MULTIPLY", side, Y - y), n.math("MULTIPLY", n.math("SUBTRACT", 1.0, side), X - x))
        wall = n.math("LESS_THAN", up_, 0.5)
        z0, z1 = up_true(0.6), up_true(top - 0.7)
        body = inside(n, pz, z0, z1)
        count = lambda pitch: n.math("MAXIMUM", 2.0, n.math("ROUND", n.math("DIVIDE", wide, pitch)))
        cell = lambda k: n.math("FRACT", n.math("MULTIPLY", n.math("DIVIDE", u, wide), k))
        if kind == "grid":
            rows = max(2, round((top - 1.3) / 2.4))
            v = n.math("FRACT", n.math("MULTIPLY", n.math("SUBTRACT", pz, z0), rows / (z1 - z0)))
            pane = n.math("MULTIPLY", inside(n, cell(count(2.3)), 0.2, 0.8), inside(n, v, 0.22, 0.8))
            pier = n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", cell(count(2.3)), 0.5)), 0.42)
            c = n.mix(n.math("MULTIPLY", body, n.math("SUBTRACT", 1.0, pier)), c, rgb(0x504E50))
        elif kind == "bands":
            v = n.math("FRACT", n.math("MULTIPLY", n.math("SUBTRACT", pz, z0), 3 / (z1 - z0)))
            pane = inside(n, v, 0.08, 0.6)
            c = n.mix(n.math("MULTIPLY", body, n.math("GREATER_THAN", v, 0.62)), c, rgb(0x9A9A96))
            c = n.mix(n.math("MULTIPLY", wall, n.math("SUBTRACT", 1.0, side)), c, rgb(0x8E8E8E))
            pane = n.math("MULTIPLY", pane, side)
        elif kind == "lobby":
            share, end = n.math("DIVIDE", u, wide), n.math("SUBTRACT", 1.0, side)
            c = n.mix(n.math("MULTIPLY", end, n.math("LESS_THAN", share, 0.66)), c, rgb(0x8C8888))
            c = n.mix(n.math("MULTIPLY", end, inside(n, share, 0.66, 0.73)), c, rgb(0x4D4D4D))
            c = n.mix(n.math("GREATER_THAN", pz, up_true(top - 0.8)), c, rgb(0x494141))
            pane = 0.0
        else:
            pane = inside(n, cell(count(2.8)), 0.24, 0.76)
        glass = n.math("MULTIPLY", n.math("MULTIPLY", pane, body), wall)
        shine = n.noise(0.35, 1)
        c = n.mix(glass, c, n.mix(n.ramp(shine, 0.4, 0.62), rgb(0x0C0A0C), rgb(0x20242C)))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", glass, 0.45)), (n.math("SUBTRACT", 1.0, glass), 0.12)
    return make


def up_true(z):
    return z * TALL


def block(tag):
    def build():
        model = f"film-city-block-{tag}"
        s, pen = Stuff(model), Pen(model, floor=0)
        roof = s.new("roof", "plate", 0x443C3C, 0.85, bevel=0)
        for i, (x, y, X, Y, h, kind, *cut) in enumerate(TILES[tag]):
            c, top = cut[0] if cut else 0, min(h, CEILING)
            wall = s.new(f"block-{i}", "paint", WALL[kind], 0.7, custom=facade(kind, x, y, X, Y, top) if kind != "plain" else None, bevel=0)
            plan = lambda e: ([(x + c + e, y + e), (X - c - e, y + e), (X - e, y + c + e), (X - e, Y - c - e), (X - c - e, Y - e), (x + c + e, Y - e), (x + e, Y - c - e), (x + e, y + c + e)] if c
                              else [(x + e, y + e), (X - e, y + e), (X - e, Y - e), (x + e, Y - e)])
            ring = lambda z, e=0: [(*p, z) for p in plan(e)]
            # A tower on a podium starts at its roof, so no two walls share a plane.
            low = max([0, *(H - 0.02 for a, b, A, B, H, *_ in TILES[tag] if H < h and a <= x and b <= y and A >= X and B >= Y)])
            # The walls end in a low parapet round a sunken roof.
            pen.loft([ring(low), ring(top)], wall, caps=False)
            outer, inner, heart = ring(top), ring(top, 0.45), ((x + X) / 2, (y + Y) / 2, 0)
            for j in range(len(outer)):
                k = (j + 1) % len(outer)
                pen.face([outer[j], outer[k], inner[k], inner[j]], heart, wall)
            pen.part()
            pen.face(ring(top - 0.02, 0.45), ((x + X) / 2, (y + Y) / 2, 0), roof)
            if h > 7 and top < CEILING - 1.2 and not any(H > h and a < X and A > x and b < Y and B > y for a, b, A, B, H, *_ in TILES[tag]):
                pen.box((x + (X - x) * 0.32, y + (Y - y) * 0.3, top - 0.02), (x + (X - x) * 0.62, y + (Y - y) * 0.62, top + 0.9), s.iron)
        finish(pen)
    return build


MODELS = {f"film-city-block-{tag}": prop(block(tag), tag, inferred=["far faces"]) for tag in TILES}
