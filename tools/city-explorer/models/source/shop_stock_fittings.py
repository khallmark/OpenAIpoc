"""Fittings of the clothes shop: a carousel of garments (12F126-130), arched
shelves (12F131-134) and a curved cash desk (12F135)."""

from shop_parts import *

USES = ["shop_parts.py"]


def carousel(wear, trim, long=(0, 0, 0, 0)):
    """Four fins on a round base, with a garment on a rail in each bay. The
    first garment hangs towards the viewer, the rest follow to the right."""
    def build(m):
        web, lip = ink(105, "lacquer"), ink(231, "steel")
        with stood(m, -0.3, -0.3):
            turned(m, [(11, 0), (11.1, 0.4), (10.5, 0.8), (0, 0.8)], lambda i: ink(98) if i == 1 else ink(102, "lacquer"), 22)
            turned(m, [(1, 0.8), (1, 17), (1.4, 17.3), (0, 17.85)], web, 7)
            arch = [(9.6, 0.8 * T), (9.6, 12.8 * T), (8.4, 14.8 * T), (5, 16.4 * T), (1, 17 * T)]
            for turn in (0, 90, 180, 270):
                with stood(m, 0, 0, turn=turn), framed(m, wall((1, 0), (0, 1))):
                    fin = [(0.9, 0.8 * T), *arch]
                    m.f([m.v((u, v, 0.35)) for u, v in fin], web, False)
                    m.f([m.v((u, v, -0.35)) for u, v in fin[::-1]], web, False)
                    stroke(m, arch, 0.9, -0.75, 0.75, lip, back=True)
            for i in range(4):
                with stood(m, 0, 0, turn=45 - 90 * i):
                    cloth, lining, hem = ink(wear[i], "cloth"), ink(trim[i], "cloth"), 1.8 if long[i] else 4.9
                    bar(m, [(1, 0, 14.6), (7.6, 0, 14.6)], 0.2, lip, 3, caps=False)
                    rows = []
                    for k, (z, d, w) in enumerate(((14.4, 0.6, 1.2), (13.4, 1.6, 3.8), (11.8, 2, 4.4), (8.2, 1.8, 3.8), (hem, 2.7, 4.8))):
                        fold = lambda j: 0.84 if k > 3 and j % 2 else 1
                        rows.append([(7.6 + d * fold(j) * cos(j * TAU / 12), w * fold(j) * sin(j * TAU / 12), z) for j in range(12)])
                    skin(m, rows[::-1], cloth, caps=(True, True))
                    for s in (-1, 1) if not long[i] else ():
                        bar(m, [(7.6, s * 3.4, 13), (8.2, s * 5, 10), (9.3, s * 4.4, 6.2)], [1.3, 1.2, 1], cloth, 6)
                    # An open front with a lining, and a collar.
                    front = [(13.4, 9.25, 0.6), (11.8, 9.7, 0.8), (8.2, 9.5, 0.6), (hem + 0.2, 10.35, 1.1)]
                    m.grid([[m.v((x, -w, z)), m.v((x, w, z))] for z, x, w in front[::-1]], lining, smooth=False)
                    for s in (-1, 1):
                        leaf(m, [(8.3, s * 0.5, 14.3), (9.9, s, 12.4), (9.6, s * 2.3, 13.1), (8.1, s * 2, 14.1)], lining)
    return build


def shelves(left, right, shoe):
    """Open shelves between two arched sides, with helmets, gloves and shoes."""
    def build(m):
        side, lip, shelf, edge = ink(102, "lacquer"), ink(231, "steel"), ink(158, "lacquer"), ink(114, "wood")
        w = 11.4
        arch = [(-9, 0), (9, 0), (9, 12.6), (8, 14.4), (5.4, 16.2), (1.6, 17.2), (-2.4, 17), (-6, 16), (-9, 14.6)]
        with stood(m, 0, -2.4):
            for s in (-1, 1):
                with framed(m, wall((0, 1), (1, 0), (s * (w - 0.5), 0, 0))):
                    flat = [(y, z * T) for y, z in arch]
                    m.f([m.v((u, v, 0.5)) for u, v in flat], side, False)
                    m.f([m.v((u, v, -0.5)) for u, v in flat[::-1]], side, False)
                    stroke(m, [(u, max(0.36, v)) for u, v in (*flat[1:], flat[0])], 0.7, -0.8, 0.8, lip, back=True)
            block(m, 1 - w, -9, w - 1, -8.4, 0.4, 14.2, ink(105, "lacquer"))
            for z, y in ((0.8, 8.4), (6, 7), (11.2, 5.4)):
                block(m, 1 - w, -8.4, w - 1, y, z, z + 0.5, shelf, True)
                block(m, 1 - w, y, w - 1, y + 0.4, z - 0.15, z + 0.6, edge, True)
            for x, y, color, turn in ((-5, -0.6, left, 15), (5, 0.4, right, -10)):
                with stood(m, x, y, 11.75, turn):
                    turned(m, [(3.6, 0), (4.3, 1.4), (4, 3), (2.7, 4.4), (0, 5.2)], ink(color), 12)
                    # The visor wraps the front half of the shell.
                    arc = [math.radians(25 + 26 * j) for j in range(6)]
                    m.grid([[m.v((r * cos(a), r * sin(a), z)) for a in arc] for r, z in ((4.5, 0.9), (4.42, 2.7))], ink(207, "glaze"))
            for s in (-1, 1):
                with stood(m, s * 2.8 - 1.6, 1.6, 6.5, s * 12):
                    m.ball((0, 0, 1.1), (2.1, 2.9, 1.15), ink(140, "cloth"), sides=8, rings=4)
                    m.ball((s * 1.9, 0.6, 0.8), (0.8, 1.4, 0.75), ink(140, "cloth"), sides=6, rings=3)
                    turned(m, [(1.5, 0.15), (1.7, 0.7), (1.4, 1.9), (0, 1.7)], ink(158, "cloth"), 7, at=(0, -2.6))
            for x in (-5.4, 4.8):
                for s in (-1, 1):
                    with stood(m, x + s * 1.4, 1.6, 1.3, s * 4), framed(m, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                        rows = [[(r, 0, y), (r, h * 0.55, y), (r * 0.55, h, y), (-r * 0.55, h, y), (-r, h * 0.55, y), (-r, 0, y)] for y, r, h in ((-2.7, 0.8, 1.9), (-1.2, 1, 2.1), (0.8, 1.1, 1.2), (2.4, 1, 0.85), (3.1, 0.5, 0.5))]
                        skin(m, rows, ink(shoe, "lacquer"))
    return build


def desk(m):
    """A desk that sweeps out to one side. Its open end holds folded stock."""
    front = [(-11.6, -5.6), (-9.4, -2.4), (-6.4, 0.1), (-2.6, 2.2), (1.8, 3.8), (6.4, 4.8), (11.4, 5.2)]
    rear = [(11.4, -3.6), (4, -4.6), (-4, -5.4)]
    # The outline runs clockwise on the map, so each ring is turned round.
    ring = lambda z, e: [*((x + (0 if i else e), y - e * (1 if i else 0.4), z) for i, (x, y) in enumerate(front)), *((x, y + e * 0.5, z) for x, y in rear)][::-1]
    blue, sky, white, wood = ink(102, "lacquer"), ink(99, "lacquer"), ink(232, "glaze"), ink(118)
    with stood(m, 0, -4.4):
        skin(m, [ring(0, 1.5), ring(1, 1.1), ring(4, 0.5), ring(7.6, 0.15), ring(9.2, 0.3)], lambda i: (ink(105, "lacquer"), blue, sky, sky)[i], smooth=False, caps=(False, False))
        skin(m, [ring(9.2, 0.2), ring(9.35, -0.15), ring(9.9, -0.15), ring(10.1, 0.2)], white, smooth=False)
        with framed(m, wall((0, 1), (1, 0), (11.42, 0, 0))):
            plate(m, [(-3.1, 0.4 * T), (4, 0.4 * T), (4, 9 * T), (-3.1, 9 * T)], -0.1, 0.02, ink(135, "stone"), back=False)
            for u in (-3.35, 4.2):
                plate(m, [(u - 0.25, 0.2 * T), (u + 0.25, 0.2 * T), (u + 0.25, 9.2 * T), (u - 0.25, 9.2 * T)], -0.2, 0.3, wood, back=False)
            for z in (0.4, 3.4, 6.4):
                plate(m, [(-3.1, z * T), (4, z * T), (4, (z + 0.35) * T), (-3.1, (z + 0.35) * T)], 0, 0.3, wood, back=False)
            for u, z, color, n in ((-1.4, 0.8, 236, 4), (2.1, 0.8, 119, 3), (-1.3, 3.8, 119, 3), (2.1, 3.8, 236, 4), (-1.4, 6.8, 236, 3), (2, 6.8, 119, 4)):
                for i in range(n):
                    v = (z + i * 0.5) * T
                    plate(m, [(u - 1.35, v), (u + 1.35, v), (u + 1.35, v + 0.68), (u - 1.35, v + 0.68)], 0, 0.22, ink(color if i % 2 else 230, "cloth"), back=False)


def prop(build, name, covers, *inferred):
    def make():
        m = begin(name)
        build(m)
        finished(m)

    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": covers, "inferred": list(inferred)}


MODELS = {name: prop(build, name, covers, *inferred) for name, build, covers, *inferred in (
    ("clothes-carousel-navy", carousel((207,) * 4, (59, 216, 90, 59)), ["12F126"], "backs of the garments"),
    ("clothes-carousel-black", carousel((243,) * 4, (94, 118, 90, 94)), ["12F127"], "backs of the garments"),
    ("clothes-carousel-green", carousel((84,) * 4, (121, 152, 90, 121)), ["12F128"], "backs of the garments"),
    ("clothes-carousel-coats", carousel((70, 135, 207, 137), (204, 94, 59, 94), (1, 1, 0, 1)), ["12F129"], "backs of the garments"),
    ("clothes-carousel-gowns", carousel((94, 135, 207, 70), (158, 66, 59, 118), (1, 1, 0, 1)), ["12F130"], "backs of the garments"),
    ("sports-shelves-blue", shelves(199, 158, 186), ["12F132", "12F131"], "back", "what the small goods are"),
    ("sports-shelves-teal", shelves(224, 159, 216), ["12F133", "12F134"], "back", "what the small goods are"),
    ("curved-shop-desk", desk, ["12F135"], "back"),
)}
