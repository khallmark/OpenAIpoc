"""One tile of the big generator: the lower quarter at its exhaust end, which
the parks draw with a sprite of their own. The viewer draws the other eleven
tiles with generator() in ground/scenery.js, so the radii, the twelve facets
and the blocks here repeat the numbers there. Change both together."""

from fairground_parts import *

USES = ["fairground_parts.py"]

FACETS = 12
# Heights are measured down from the top of the tile and stay just inside it.
SQUASH, INSIDE = 0.65, 0.9995


def spot(x, y, down):
    """x runs out from the shaft and y along it, both from the tile's corner."""
    return Vector((x - 12, 12 - y, (20 - down) * TALL * INSIDE))


def end():
    p = "park-generator-end"
    M = {
        "shell": paint(f"{p}.shell.plate", 0x3B3C3D, rough=0.5, metal=0.55, vary=(0x2F3031, 0.25, 0.4), bevel=0.06),
        "rim": paint(f"{p}.rim.trim", 0x717979, rough=0.36, metal=0.8, vary=(0x5D6464, 0.3, 0.4), bevel=0.06),
        "vent": paint(f"{p}.vent.plate", 0x4B4C4D, rough=0.5, metal=0.55, bevel=0.06),
        "slot": paint(f"{p}.slot.dark", 0x29292C, rough=0.7, metal=0.3, bevel=0.0),
        "frame": paint(f"{p}.frame.dark", 0x303034, rough=0.6, metal=0.4, bevel=0.1),
        "hole": paint(f"{p}.exhaust.dark", 0x1C1C1C, rough=0.85, bevel=0.0),
        "hub": paint(f"{p}.hub.trim", 0x707070, rough=0.4, metal=0.8, bevel=0.05),
        "foot": paint(f"{p}.foot.dark", 0x2A3030, rough=0.7, metal=0.2, bevel=0.15),
        "cover": paint(f"{p}.cover.paint", 0xB82012, rough=0.45, vary=(0x9A1B12, 0.2, 0.35), bevel=0.12),
    }
    m = Mesh("end")

    def point(r, y, i):
        a = i * pi / 24
        return spot(r * cos(a), y, SQUASH * r * sin(a))

    def shell(profile, pick):
        """Bands of [along, radius], traced toward the bright grille over the outside."""
        for (y, r), (Y, S) in zip(profile, profile[1:]):
            for i in range(FACETS):
                ids = [m.v(q) for q in (point(r, y, i), point(S, Y, i), point(S, Y, i + 1), point(r, y, i + 1))]
                m.f(ids, M[pick(i, r, S)], False)

    shell([(6, 22), (7, 24), (9, 24), (10, 23), (20, 23), (21, 24), (23, 24), (24, 22)],
          lambda i, r, s: ("vent" if i % 2 else "slot") if r == s == 23 else "rim" if r == 24 else "shell")
    shell([(0, 16), (0, 22), (2, 23)], lambda *_: "rim")
    shell([(2, 23), (6, 22)], lambda *_: "shell")
    # A recessed exhaust with a hub and radial braces.
    shell([(2, 5.5), (2, 16), (0, 16)], lambda *_: "hole")
    shell([(0.3, 0), (0.3, 5), (2, 5.5)], lambda *_: "hub")
    for i in range(1, FACETS, 2):
        plate(m, [point(5, 0.6, i), point(16, 0.6, i), point(16, 0.6, i + 0.35), point(5, 0.6, i + 0.7)], M["shell"], (0, 1, 0))

    # Flat lids close the sides that meet the other tiles, just inside them.
    outline = [(0.3, 0), (0.3, 5), (2, 5.5), (2, 16), (0, 16), (0, 22), (2, 23), (6, 22), (7, 24), (9, 24), (10, 23), (20, 23), (21, 24), (23, 24), (24, 22), (24, 0)]
    lip = 0.15

    def cut(y, r, near, far, level):
        """Where the first strip in from an open side reaches `level`."""
        a, b = point(r, y, near), point(r, y, far)
        reach = SQUASH * r * sin(pi / 24) if near == 0 else r * sin(pi / 24)
        return a.lerp(b, level / reach)
    plate(m, [cut(y, r, 0, 1, lip) if r else spot(lip, y, lip) for y, r in outline], M["shell"], (0, 0, 1))
    plate(m, [cut(y, r, FACETS, FACETS - 1, lip) if r else spot(lip, y, lip) for y, r in outline], M["shell"], (-1, 0, 0))
    plate(m, [spot(lip, 23.97, lip), *(point(22, 23.97, i) for i in range(FACETS + 1))], M["shell"], (0, -1, 0))

    def block(lo, hi, mat, bevel):
        a, b = spot(*lo), spot(*hi)
        m.box([min(v) for v in zip(a, b)], [max(v) for v in zip(a, b)], M[mat], bevel=bevel)

    block((20, 5, 0), (22.5, 24, 3), "frame", 0.12)
    block((22.5, 5, 0.45), (23, 24, 1), "shell", 0.05)
    # The red service cover shows when the floor above is cut away.
    block((0, 5, 0), (20, 24, 1), "cover", 0.12)

    # A slanted foot on a wider plate.
    def ring(down):
        x = (down - 10) * 0.28 - 7
        return [spot(a + x, b, down) for a, b in ((11, 9), (19, 9), (19, 20), (11, 20))]
    top, bottom = ring(8), ring(18.8)
    skin(m, [top, bottom], M["foot"], [sum(r, Vector()) / 4 for r in (top, bottom)], wrap=True, smooth=False)
    plate(m, top, M["foot"], (0, 0, 1))
    block((6, 8.8, 18.5), (15, 20.2, 20), "frame", 0.15)
    bake([m.object()], 512, occlusion=2.5)


MODELS = {
    "park-generator-end": (end, {
        "kind": "prop", "space": "ground", "status": "pilot", "covers": ["11F10"],
        "inferred": ["the exhaust, hub and braces, which follow the viewer's other generator tiles"],
    }),
}
