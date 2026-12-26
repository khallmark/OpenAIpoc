"""The two tunnels that stand on feet. These take the place of the ones in
tunnel_walls.py, whose feet leave gaps between neighbours and whose rusty weld
lies six steps under the joint of the two floors, because build.py builds the
later file last. That file stays as it is, so the other three models built from
it do too."""

from tunnel_walls import *

USES = ["tunnel_walls.py", "vat_parts.py"]

# Each floor of the S: tile, and how its wall runs.
SHAPES = [((0, 0), dict(x="through", by=1)), ((1, 0), dict(x="-", y="+", bx=-1, by=1)), ((1, 1), dict(y="through", bx=-1)),
          ((1, 2), dict(x="+", y="-", bx=-1, by=1)), ((2, 2), dict(x="through", by=1))]


def weld(m, rust, h, H, x=None, y=None, bx=1, by=1):
    """A band round both sides of the wall at its widest point, from h to H."""
    near, far = (outline(x, y, bx, by, out) for out in (17.4, 20.9))
    for j in range(len(near) - 1):
        corners = near[j][0], near[j + 1][0], far[j + 1][0], far[j][0]
        centre = (*(sum(c[i] for c in corners) / 4 for i in (0, 1)), (h + H) / 2)
        for a, b in (corners[:2], corners[2:]):
            m.face([(*a, h), (*b, h), (*b, H), (*a, H)], centre, rust)
        for k in (h, H):
            m.face([(*c, k) for c in corners], centre, rust)


def foot(m, plate, shell):
    """A plate and a web as long as the tile, so feet in a row make one plinth."""
    lo, hi = 0.04, 23.96
    m.slab((24 - 23.9, lo, 2), (24 - 7.7, hi, 2.9), plate, 0)
    web = [(24 - b, c) for b, c in ((8, 2.9), (18.5, 2.9), (16.3, 9.5), (11.8, 6.2))]
    near, far = ([(b, a, c) for b, c in web] for a in (lo, hi))
    mid = (8, 12, 4.5)
    m.face(near, mid, shell)
    m.face(far, mid, shell)
    for i in range(4):
        k = (i + 1) % 4
        m.face([near[i], near[k], far[k], far[i]], mid, shell)


def footed(p, rust):
    m = Tunnel("wall", (3, 3))
    mats = paints(p, rust, high(40))
    bare = {k: v for k, v in mats.items() if k != "rust"}
    for z, level in ((0, "low"), (1, "up")):
        for tile, run in SHAPES:
            wall(m, mats if z else bare, (*tile, z), level=level, **run)
            if rust:
                weld(m, mats["rust"], *((0.04, 1.8) if z else (17.2, 19.96)), **run)
            if not z and tile == (1, 1):
                foot(m, mats.get("rust", mats["shell"]), mats["shell"])
    bake([m.object()], 1024, occlusion=5, margin=16)


MODELS = {
    "water-tunnel": (lambda: footed("water-tunnel", False), prop(["20F138-165"])),
    "sewage-tunnel": (lambda: footed("sewage-tunnel", True), prop(["19F138-165"])),
}
