"""The great altar of the Church of Sirius, sprites 36F112 to 36F117, on three by two tiles.

A dark veined slab with stepped corners. A silver rail held by copper clasps runs round
its top, and a mantle slopes from there to a copper bead and a short skirt. Below it stands
a narrower foot with copper panels and a buttress in the middle of each side.

The middle is at 0, 0 and the long side runs along x. Sizes were read from the outlines of
the six sprites put together. A plan is given as three corners (x, y) of its stepped quarter."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

FOOT = ((26.8, 8.8), (21.3, 13.6), (15.4, 17.8))
HEM = ((35.9, 14.9), (28.8, 19.2), (21.2, 23.9))
BEAD = ((35.1, 13.0), (28.1, 18.5), (20.6, 23.3))
RAIL = ((27.5, 9.3), (21.8, 14.6), (16.0, 18.8))
# Heights over the floor, in map steps.
UNDER, TRIM, TOP = 8.3, 11.4, 14.7


def plan(quarter, grow=0.0):
    """The whole outline, counterclockwise: long steps in all four corners."""
    (a, b), (c, d), (e, f) = [(x + grow, y + grow) for x, y in quarter]
    corner = [(a, b), (c, b), (c, d), (e, d), (e, f)]
    half = corner + [(-x, y) for x, y in corner[::-1]]
    return half + [(-x, -y) for x, y in half]


def skin(k, rings, inks):
    """Join (outline, height) rings from the foot up. Each band faces the side that its
    direction of travel puts outside, so a profile may also run outward or back down."""
    with k.part():
        for (a, z), (b, Z), ink in zip(rings, rings[1:], inks):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                band = [(*a[i], z), (*a[j], z), (*b[j], Z), (*b[i], Z)]
                along = Vector((a[j][0] - a[i][0], a[j][1] - a[i][1], 0))
                rise = Vector((b[i][0] + b[j][0] - a[i][0] - a[j][0], b[i][1] + b[j][1] - a[i][1] - a[j][1], (Z - z) * 2))
                k.face(band, Vector(_middle(band)) - along.cross(rise).normalized() * 0.05, ink)


def _middle(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


def veins(amount):
    """Maroon streaks that run along the slab, and faint blue clouds."""
    def make(n, c, r):
        cloud = n.ramp(n.noise(0.14, 4), 0.42, 0.68)
        streak = n.ramp(n.noise(1.0, 4, n.scaled((0.07, 0.55, 0.55)), 0.55, 0.5), 0.54, 0.66)
        c = n.mix(n.math("MULTIPLY", cloud, 0.45), c, rgb(0x34344D))
        c = n.mix(n.math("MULTIPLY", streak, amount), c, rgb(0x6A3050))
        return c, n.math("ADD", r, n.math("MULTIPLY", streak, 0.1)), None
    return make


def altar():
    k, f = Plan("altar"), Finish("temple-great-altar", bevel=0.1)
    slab = f.paint("slab", 0x37263D, 0.4, custom=veins(0.75))
    mantle = f.paint("mantle", 0x3F2D46, 0.46, custom=veins(0.4))
    dark = f.dark("shade", 0x1E161F, 0.7)
    copper = f.new("copper.trim", 0x9A3A20, 0.5, 0.2, vary=(0x82281C, 0.5, 0.6))
    panel = f.new("panel.plate", 0xA8482E, 0.5, 0.1, vary=(0x8A3C20, 0.3, 0.7), grime=(0x3A1410, 0.5))
    silver = f.steel("rail", 0x9EA69E, 0.32, 0.6, grime=(0x515555, 0.4))

    skin(k, [(plan(FOOT), 0), (plan(FOOT), UNDER), (plan(HEM), UNDER), (plan(BEAD), TRIM - 0.35),
             (plan(BEAD, 0.45), TRIM - 0.2), (plan(BEAD, 0.45), TRIM + 0.2), (plan(BEAD, -0.2), TRIM + 0.45),
             (plan(RAIL, 0.9), TOP - 0.9), (plan(RAIL, 0.7), TOP)],
         [dark, dark, mantle, dark, copper, copper, mantle, dark])
    k.face([(*p, TOP) for p in plan(RAIL, 0.7)], (0, 0, 0), slab)
    skin(k, [(plan(RAIL, out), TOP + up) for out, up in ((0.62, -0.02), (0.72, 0.45), (0.35, 0.8), (-0.35, 0.8), (-0.72, 0.45), (-0.62, -0.02))], [silver] * 5)

    # Three clasps grip the rail on every side.
    for turn, out, step in ((0, RAIL[2][1], 8), (180, RAIL[2][1], 8), (90, RAIL[0][0], 7.4), (270, RAIL[0][0], 7.4)):
        with k.at((0, 0, 0), turn):
            for x in (-step, 0, step):
                k.prism([(out - 1.15, TOP - 0.05), (out - 1.05, TOP + 1.1), (out + 0.75, TOP + 1.15), (out + 1.6, TOP + 0.2), (out + 1.7, TOP - 1.4), (out + 0.8, TOP - 1.4)], "x", x - 0.85, x + 0.85, copper)

    # Copper panels stand on the foot, with dark joints at its corners.
    outline = plan(FOOT)
    for p, q in zip(outline, outline[1:] + outline[:1]):
        run = math.dist(p, q)
        with k.at((*p, 0), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))):
            spans = [(0.55, run - 0.55)] if run < 10 else [(0.55, run / 2 - 3.4), (run / 2 + 3.4, run - 0.55)]
            for a, b in spans:
                k.block((a, -0.35, 0), (b, 0.1, UNDER - 0.5), panel)
            if run > 10:
                # A buttress widens toward the floor.
                ring = lambda z, half, out: [(run / 2 - half, 0.1, z), (run / 2 + half, 0.1, z), (run / 2 + half * 0.8, -out, z), (run / 2 - half * 0.8, -out, z)]
                k.loft([ring(0, 4.8, 3.2), ring(UNDER - 0.05, 2.9, 1.0)], mantle)
    k.done(1024, occlusion=5.0, margin=6)


MODELS = {"temple-great-altar": entry(altar, "36F112 36F113 36F114 36F115 36F116 36F117", "back", "underside of the skirt")}
