"""The shops' display tables (12F111-118 and 12F147-154): a panelled plinth,
black or blue, low or tall, with goods on top.

The sprites paint each good a few pixels wide, so what each one is remains a
guess from its outline and colours. Places are map voxels on the tile."""

from shop_parts import *

USES = ["shop_parts.py"]
LOW, TALL = 5.3, 10.5
FULL, HALF, CORNER, SMALL, SIDE = (0.1, 0.1, 23.9, 23.9), (0.1, 9, 23.9, 23.9), (0.1, 10.4, 13.6, 23.9), (0.1, 11, 13.4, 23.9), (9.6, 0.1, 23.9, 23.9)
BLACK = dict(body=70, frame=37, panel=135, edge=122, top=123, foot=244)
BLUE = dict(body=100, frame=30, panel=199, edge=110, top=199, foot=207)
COATS = dict(body="lacquer", frame="steel", panel="lacquer", edge="glaze", top="glaze", foot="stone")


def plinth(m, look, size, h):
    """Each side is a sunk panel in a moulded frame, under a thin polished top."""
    x, y, X, Y = (v - 12 for v in size)
    mat = {k: ink(v, COATS[k], "table") for k, v in look.items()}
    ring = lambda e, z: oblong(x + e, y + e, X - e, Y - e, z)
    skin(m, [ring(0.5, 0), ring(0.5, 0.6)], mat["foot"], smooth=False, caps=(False, False))
    for turn, wide, deep in ((0, X - x, Y - y), (90, Y - y, X - x), (180, X - x, Y - y), (270, Y - y, X - x)):
        with stood(m, (x + X) / 2, (y + Y) / 2, turn=turn):
            # Rectangles from the edge of the wall inwards: inset and depth.
            wall = lambda e, o: [(s * (wide / 2 - 0.25 - e), deep / 2 - 0.25 + o, z) for s, z in
                                 ((1, 0.6 + e / T), (-1, 0.6 + e / T), (-1, h - 0.5 - e / T), (1, h - 0.5 - e / T))]
            steps = [wall(0, 0), wall(1.4, 0), wall(1.7, 0.25), wall(2.15, 0.2), wall(2.5, -0.2)]
            skin(m, steps, lambda i: mat["frame" if i else "body"], smooth=False, caps=(False, False))
            m.f([m.v(p) for p in steps[-1]], mat["panel"], False)
    skin(m, [ring(0.45, h - 0.5), ring(0, h - 0.45), ring(0, h - 0.12), ring(0.25, h)], mat["edge"], smooth=False, caps=(False, False))
    m.f([m.v(p) for p in ring(0.25, h)], mat["top"], False)


def table(name, tag, look, size, h, *stock):
    def build():
        m = begin(name)
        plinth(m, look, size, h)
        for good, x, y, scale, turn, more in ((*s, *(1, 0, {})[len(s) - 3:]) for s in stock):
            with stood(m, x - 12, y - 12, h, turn, scale):
                good(m, **more)
        finished(m)

    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [tag],
                   "inferred": ["the two far sides", "what each good is", "backs of the goods"]}


JADE, ROSY, PLAIN = dict(dress=225), dict(dress=219, body=120), dict(dress=231)
POT, JUG, CUP, TULIP = (dict(part=p) for p in ("pot", "jug", "cup", "tulip"))

TABLES = [
    ("shop-table-homeware", "12F111", BLACK, CORNER, LOW,
     (vase, 2.6, 17.1, 1.25, 0, dict(body=140, band=173, flare=0.9)), (gift_box, 5.6, 21.1, 0.75, 0, dict(body=234, lid=231)), (vase, 7.9, 15.3),
     (casket, 11.0, 20.8, 0.72, -90), (canister, 11.2, 14.4)),
    ("shop-table-figurines", "12F112", BLACK, HALF, LOW,
     (urn, 5, 16.2, 0.62, 0, dict(body=105, lip=98)), (bird, 8.6, 22.2, 0.95, -45), (bush, 12.4, 15.8, 0.95), (figure, 15.1, 22.4, 0.85, -45),
     (figure, 18.8, 22.3, 0.95, -45, ROSY), (china, 19.6, 16.6, 0.6, -45, CUP), (figure, 22, 17.6, 0.85, -45), (bottle, 22.8, 22.8, 0.8, 0, dict(body=225, cap=230))),
    ("shop-table-record-player", "12F113", BLACK, CORNER, TALL, (player, 8.5, 18.8, 0.68)),
    ("shop-table-perfume", "12F114", BLACK, HALF, TALL,
     (casket, 8, 18, 1.12), (bottle, 5.8, 22.6, 1.05), (bottle, 9.6, 22.6, 1.1, 0, dict(cap=231)), (bottle, 16.1, 22.6, 1.05, 0, dict(cap=234)),
     (gift_box, 18.4, 18, 1, 0, dict(w=5, d=3.2, h=2.5, body=176, lid=203)), (bottle, 18.6, 22.2, 1.15, 0, dict(body=199)), (bottle, 22.5, 22.5, 1.25, 0, dict(body=187, cap=230))),
    ("shop-table-curios", "12F115", BLACK, FULL, LOW,
     (totem, 4.1, 13.1), (candle, 7.5, 11, 0.85, 0, dict(h=6.5, wax=249, holder=169, r=0.7)), (beast, 10.8, 21.4, 1.05, 20),
     (canister, 10.6, 6.6, 0.8, 0, dict(h=6, body=230, metal=233)), (china, 4.6, 21.8, 0.95, -45, POT), (casket, 20.1, 18.9, 1.25, -90, dict(lining=165, gems=False)),
     (gift_box, 20.3, 11.6), (beast, 15.8, 5.4, 0.75, 0, dict(body=169)), (totem, 20.7, 3.7, 0.95, 0, dict(body=159, dark=243))),
    ("shop-table-gift-boxes", "12F116", BLACK, FULL, TALL,
     (vase, 3.9, 20.6, 1.45, 0, dict(body=199, band=172, h=4.6)), (vase, 8, 20.3, 1.35, 0, dict(body=14, band=118, h=4.4)), (gift_box, 7, 4.9, 1, 0, dict(h=4.6, body=94, lid=199)),
     (gift_box, 6.6, 10.7, 0.95, 0, dict(h=3.8, body=213, lid=98)), (gift_box, 12.9, 5.6, 0.95, 0, dict(h=5.6, body=171, lid=120)),
     (gift_box, 13.2, 11.1, 0.95, 0, dict(h=3.2, body=94, lid=102)), (figure, 10.7, 17.3, 1.05, -45, JADE), (bird, 18.2, 21.8, 1.15, -45),
     (conifer, 20.9, 15.9, 0.62, 0, dict(leaves=152, pot=230)), (gift_box, 19.8, 6.3, 1.15)),
    ("shop-table-menagerie", "12F117", BLACK, SIDE, LOW,
     (bush, 14.4, 20, 1.05), (rods, 20.8, 21.2, 0.6), (beast, 20.8, 16.4, 0.85, -30, dict(body=152)), (bird, 14.8, 10.4, 0.95, -45),
     (china, 21.5, 10.9, 0.95, -45, POT), (figure, 16.8, 6, 0.85, -45, JADE), (figure, 21.1, 3.6, 1.05, -45), (figure, 22.2, 5.3, 0.75, -45)),
    ("shop-table-candles", "12F118", BLACK, SIDE, TALL,
     (figure, 15.2, 4.8, 1.6, -45, dict(dress=199)), (candle, 22.2, 8.7, 0.91, 0, dict(holder=239)), (candle, 22.3, 3.7, 0.8, 0, dict(wax=231, holder=236, r=0.7)),
     (vase, 14.1, 19.1, 1.25, 0, dict(body=225, h=5)), (figure, 13.6, 13.2, 1.2, -45), (figure, 20.6, 14.6, 1.25, -45, dict(dress=98)), (rods, 21.9, 21.3, 1.05),
     (china, 22, 18, 0.8, -45, JUG), (figure, 18, 21.6, 0.8, -45, PLAIN)),
    ("shop-table-caskets", "12F147", BLUE, FULL, LOW,
     (china, 5, 20.6, 0.95, -45, POT), (casket, 10.4, 20.7, 1.05), (casket, 9.4, 11, 1.25, 0, dict(wood=84, lining=107, gems=False)),
     (gift_box, 20.1, 20.1, 1.05, 0, dict(h=4.6)), (canister, 21.7, 11.2, 0.92), (bottle, 22.3, 6.9, 1, 0, dict(body=243, cap=14))),
    ("shop-table-bust", "12F148", BLUE, SMALL, LOW, (bust, 7.4, 17.9, 0.53, -45)),
    ("shop-table-china", "12F149", BLUE, HALF, LOW + 0.2,
     (china, 4.8, 22.1, 0.8, -45, CUP), (china, 1.6, 19.2, 1, -45, TULIP), (china, 5.6, 18.4, 0.95, -45), (china, 10.8, 21.7, 1, -45, POT),
     (china, 10.7, 15.3, 0.8, -45, JUG), (china, 17.3, 21.5, 0.95, -45, POT), (china, 17.9, 12.1, 1.05, -45, TULIP), (china, 21.5, 20.6, 1.1, -45, CUP)),
    ("shop-table-treasure-chest", "12F150", BLUE, SMALL, TALL, (chest, 8.9, 20.2, 0.96), (figure, 3.6, 22.2, 1.05, -45, JADE)),
    ("shop-table-antiques", "12F151", BLUE, HALF, TALL, (drum, 7.7, 21, 0.92), (column, 15.7, 21.7), (skull, 21.3, 21.3, 1.05, -45), (trumpeter, 19, 13.6, 0.88, -75)),
    ("shop-table-urns", "12F152", BLUE, FULL, LOW,
     (urn, 8.8, 16.7, 1.25, 0, dict(h=8.4)), (urn, 5.7, 21.2, 0.62), (urn, 12.2, 21.8, 0.62), (urn, 6.4, 4, 1, 0, dict(h=7.6)),
     (urn, 20.7, 7.2, 1.02, 0, dict(body=99, lip=120, h=9.4)), (totem, 17, 21, 1.05, 0, dict(body=249)), (vase, 16, 16.2, 1.5, 0, dict(body=230, band=200)),
     (vase, 17.6, 11.8, 1.45, 0, dict(body=231, band=169)), (vase, 21.7, 21.2, 1.05, 0, dict(body=199, band=169)), (vase, 21.6, 16.1, 1.15, 0, dict(body=230, band=105)),
     (vase, 21.9, 13, 0.95, 0, dict(body=243, band=230))),
    ("shop-table-silver-skull", "12F153", BLUE, FULL, TALL,
     (candle, 6.8, 22.3, 0.81, 0, dict(h=9)), (candle, 12, 19.4, 0.69, 0, dict(h=10.6, r=1.45, wax=161, holder=239, ribs=True)), (figure, 9.9, 8.9, 1.72, -45, dict(dress=232)),
     (skull, 10.5, 21.9, 0.75, -45), (candle, 15.4, 17.9, 0.85, 0, dict(h=7)), (bottle, 16.3, 21.7, 1, 0, dict(body=224, cap=230)), (rods, 10.9, 2.3, 0.82),
     (figure, 21.4, 5.2, 1.25, -45, dict(dress=98)), (casket, 20.5, 13.1, 1.12, -90, dict(lining=89)), (bird, 21.8, 21.8, 1.25, -45, dict(back=14, front=249))),
    ("shop-table-conifers", "12F154", BLUE, SIDE, LOW,
     (conifer, 16.6, 21.5, 0.95), (conifer, 13.6, 11.6, 1.05, 0, dict(leaves=128)), (conifer, 15, 5, 1.02, 0, dict(h=9.4)), (conifer, 21.4, 8.4, 0.92, 0, dict(leaves=155, p=2)),
     (bush, 20.7, 20.2, 1.05), (bush, 20.5, 13.5, 1.1, 0, dict(shade=151))),
]

MODELS = {name: table(name, *rest) for name, *rest in TABLES}
