"""The low steel racks of the warehouse, sprites 30F166 and 30F167.

The sprites are 9.6 steps high from the bottom of the floor. The model stands on top
of the floor, 2 steps up, so it is 7.6 high.

build.py reads the scripts by name and the last entry of a name counts, so these
replace the ones in shelving.py. An edit there would make its other models stale."""

from cabinet_parts import *

USES = ["cabinet_parts.py"]


def rack(wide, high, shelves, side, board, trim=False):
    """Two uprights and open shelves without a back. `trim` gives the shelves front
    edges in the color of the sides."""
    def draw(p, M, name):
        M.own("side", "plate", side, 0.42, 0.6, wear=(0xD8DAD8, 0.2), bevel=0.1)
        M.own("board", "shelf.plate", board, 0.45, 0.55, wear=(0xB4B8BC, 0.2), bevel=0.1)
        edge = M.side if trim else M.board
        x, t, deep = wide / 2, 0.65, 8
        for a, b in ((-x, -x + t), (x - t, x)):
            p.board((a, 0, 0), (b, deep, high), M.side)
        for i in range(shelves):
            z = i * (high - 0.55) / (shelves - 1)
            p.board((-x + t, 0.12, z), (x - t, deep - 0.6, z + 0.55), M.board, "lrf")
            # A lip stiffens the front of each raised shelf.
            p.board((-x + t, deep - 0.6, z - 0.35 * (i > 0)), (x - t, deep - 0.12, z + 0.55), edge, "lr")
    return draw


MODELS = models({
    "warehouse-rack-low": prop(rack(19.4, 7.6, 3, 0x515555, 0x6C6E68), ["30F167"], []),
    "warehouse-rack-low-pale": prop(rack(19.4, 7.6, 3, 0xC2C6C2, 0x444646, trim=True), ["30F166"], []),
})
