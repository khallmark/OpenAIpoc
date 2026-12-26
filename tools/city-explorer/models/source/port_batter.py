"""The battered hull of the Space Port: a wall that leans back over two storeys.

Sprites 08F101 to 08F108, its corners 08F113 to 08F120 and 08F247 to 08F254, and the
solid core 08F121 between two such walls. The maps hold some 5,000 of them.

The face runs on from the foot of the lower storey to the top of the upper one.
On it lies a gold band. In every tile it climbs over the head of a studded strip in the
lower storey and dips under the strip's end in the upper one. A corner is the same face
cut along its crease, so every piece meets the next one without a step.

A piece leans towards +y, and a corner towards +x as well."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

T = 24
# How far out the face is at the floor, between the storeys and at the top, and how far the
# trim stands out. The original comes to a thin edge, but its tiles also hold a wall three deep
# at the top (such as 08L40) and a slab twelve deep and two high over doorways (08G130 to
# 08G132). The face covers both.
FOOT, WAIST, HEAD = 23.3, 13.05, 3.05
GOLD, STUD = 0.4, 0.65
# A tile ends below 20, where the next one begins.
UP = 19.99
# Backs and ends lie this far inside the tile. A wall of the same tile has its face on the edge.
IN = 0.1
# Wide borders in the picture: with narrow ones every tile showed a dark outline from afar.
MARGIN = 12


def both(polys):
    """The left half of a pattern and its mirror image."""
    return [*polys, *([(T - a, z) for a, z in reversed(p)] for p in polys)]


# Outlines on the face: along the wall, and up. Edges that two outlines share have no side.
BAND = both([
    [(0, 8.3), (5, 8.4), (5, 10.8), (0, 10.5)],
    [(5, 8.4), (9.6, 10), (6.9, 12.4), (5, 10.8)],
    [(9.6, 10), (9.6, 16), (7, 16.4), (6.9, 12.4)],
    [(7, 16.4), (9.6, 16), (10.4, 17), (8.4, 18)],
    [(7, 0), (9.6, 0), (9.6, 3.6), (7, 3.8)],
    [(7, 3.8), (9.6, 3.6), (10.6, 5), (8.3, 5)],
]) + [[(8.4, 18), (10.4, 17), (13.6, 17), (15.6, 18)]]
STRIP = [
    [(9.6, 0), (14.4, 0), (14.4, 3.6), (9.6, 3.6)],
    [(9.6, 3.6), (14.4, 3.6), (13.4, 5), (10.6, 5)],
    [(10.6, 5), (13.4, 5), (13.4, 9), (10.6, 9)],
    [(10.6, 9), (13.4, 9), (14.4, 10), (9.6, 10)],
    [(9.6, 10), (14.4, 10), (14.4, 16), (9.6, 16)],
    [(9.6, 16), (14.4, 16), (13.6, 17), (10.4, 17)],
]
# In an inner corner of the lower storey the band turns up along the crease instead.
NOOK = [
    [(24, 8.3), (24, 10.5), (19, 10.8), (19, 8.4)],
    [(19, 8.4), (19, 10.8), (17.1, 12.4), (8, 12.4), (8, 8.4)],
    [(17.1, 12.4), (16.9, 16), (8, 16), (8, 12.4)],
    [(16.9, 16), (15.6, 18), (8, 18), (8, 16)],
]


def cut(poly, side):
    """The part of an outline where side(a, z) is not positive."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = side(*p), side(*q)
        if a <= 1e-9:
            out.append(p)
        if a * b < -1e-12:
            out.append(tuple(u + (v - u) * a / (a - b) for u, v in zip(p, q)))
    return out


def hull(name, upper, corner=0):
    """corner: 0 for a straight piece, 1 where the wall turns round the outside of a
    block, -1 where it turns in the corner of a hall."""
    low, high = (WAIST, HEAD) if upper else (FOOT, WAIST)
    face = lambda z: low + (high - low) * z / UP
    # The upper storey has the lower one's pattern upside down.
    turned = lambda polys: [[(a, 20.6 - z) for a, z in p] for p in polys] if upper else polys

    def build():
        k, f, tops = Plan("hull"), Finish(name, bevel=0), []
        panel = f.paint("panel", 0xB2AFAA, 0.42, vary=(0xA9A9AB, 0.9, 0.45), grime=(0x77736F, 0.35))
        deck = f.paint("deck", 0xA3A09C, 0.6, vary=(0xB6B6B6, 2.2, 0.5))
        gold = f.paint("band", 0xC78A20, 0.34, vary=(0xCBAA2C, 0.7, 0.5), grime=(0x4A3010, 0.45))
        stud = f.new("strip.paint", 0x857C4A, 0.42, custom=studs, grime=(0x2C2A14, 0.4))

        z, Z = (9.3, 12.5) if upper else (7.2, 10.5)

        def let_in(swap):
            def make(n, c, r):
                x, y, up = n.new("SeparateXYZ", {0: n.pos}).outputs
                out = n.math("ADD", x, 12) if swap else n.math("SUBTRACT", 12, y)
                up = n.math("DIVIDE", up, TALL)
                front = n.math("ADD", low, n.math("MULTIPLY", up, (high - low) / UP))
                on = n.math("GREATER_THAN", out, n.math("SUBTRACT", front, 9.5))
                for test, limit in (("GREATER_THAN", z), ("LESS_THAN", Z)):
                    on = n.math("MULTIPLY", on, n.math(test, up, limit))
                return n.mix(on, c, rgb(0xC78A20)), r, None
            return make
        ends = [f.paint(f"end-{side}", 0xB2AFAA, 0.42, custom=let_in(swap)) for swap, side in enumerate("ab"[: 2 if corner else 1])]

        def leg(swap):
            """One leaning face, with a point given by its place along the wall, how far
            it stands out and its height. The second leg of a corner swaps x and y."""
            def at(a, out, z):
                return (out - 12, a - 12, z) if swap else (a - 12, out - 12, z)

            def show(polys, ink, lift, under=()):
                crease = lambda a, z: (a - face(z) - lift) * corner
                kept = []
                for p in turned(polys):
                    p = cut(cut(p, lambda a, z: z - UP), crease) if corner else cut(p, lambda a, z: z - UP)
                    if len(p) > 2:
                        kept.append(p)
                key = lambda p, q: frozenset((round(a, 3), round(z, 3)) for a, z in (p, q))
                edges = [key(p, q) for poly in kept for p, q in zip(poly, poly[1:] + poly[:1])]
                hidden = {key(p, q) for poly in turned(under) for p, q in zip(poly, poly[1:] + poly[:1])}
                with k.part():
                    for poly in kept:
                        k.face([at(a, face(z) + lift, z) for a, z in poly], at(12, -9, 0), ink)
                for poly in kept:
                    middle = [sum(c) / len(poly) for c in zip(*poly)]
                    for p, q in zip(poly, poly[1:] + poly[:1]):
                        e = key(p, q)
                        on_crease = corner and all(abs(crease(*c)) < 1e-6 for c in (p, q))
                        if len(e) < 2 or edges.count(e) > 1 or e in hidden or on_crease or p[1] == q[1] == 0:
                            continue
                        k.face([at(p[0], face(p[1]), p[1]), at(q[0], face(q[1]), q[1]), at(q[0], face(q[1]) + lift, q[1]),
                                at(p[0], face(p[1]) + lift, p[1])], at(middle[0], face(middle[1]) + lift / 2, middle[1]), ink)

            # The bare face runs to the crease or to the end of the tile.
            near = lambda z: face(z) if corner < 0 else 0
            far = lambda z: face(z) if corner > 0 else T
            k.face([at(near(0), low, 0), at(far(0), low, 0), at(far(UP), high, UP), at(near(UP), high, UP)], at(12, -9, 0), panel)
            if corner < 0 and not upper:
                show(NOOK, gold, GOLD)
            else:
                show(BAND, gold, GOLD, STRIP)
                show(STRIP, stud, STUD)

            def end(a):
                """A cut end. The band let into it is only painted, for ends show at doors alone."""
                a += IN if a == 0 else -IN
                k.face([at(a, 0, UP), at(a, 0, 0), at(a, low, 0), at(a, high, UP)], at(12, 1, 5), ends[swap])

            if corner <= 0:
                end(T)
            if corner >= 0:
                end(0)
            if corner <= 0:
                k.face([at(0, IN, 0), at(T, IN, 0), at(T, IN, UP), at(0, IN, UP)], at(12, 1, 5), panel)
            # Half of a corner's top each, as far as the line between the legs.
            top = [(0, 0), (T, 0), (T, high), (0, high)] if not corner else \
                [(0, 0), (T, 0), (T, high), (high, high)] if corner < 0 else [(0, 0), (high, high), (0, high)]
            tops.append([at(a, out, UP) for a, out in top])

        for swap in (False, True)[: 2 if corner else 1]:
            leg(swap)
        with k.part():
            for top in tops:
                k.face(top, (0, 0, 0), deck)
        k.done(512, occlusion=2.0, margin=MARGIN)
    return build


def studs(n, c, r):
    """Small worn studs of brass and olive."""
    d = n.cells(1.25)
    tone = n.new("SeparateColor", {"Color": n.cells(1.25, out="Color")}).outputs["Red"]
    c = n.mix(n.ramp(tone, 0.45, 0.6), c, rgb(0x757945))
    c = n.mix(n.math("MULTIPLY", n.ramp(tone, 0.7, 0.85), 0.8), c, rgb(0xBAA28A))
    c = n.mix(n.math("MULTIPLY", n.ramp(tone, 0.9, 0.95), 0.8), c, rgb(0xEBE08A))
    c = n.mix(n.ramp(d, 0.38, 0.6), c, rgb(0x4A4526))
    return c, r, (n.math("SUBTRACT", 1.0, d), 0.25)


def core():
    """What fills the space between two hulls. Only its deck and its bare sides show."""
    k, f = Plan("core"), Finish("port-batter-core", bevel=0)
    panel = f.paint("panel", 0xB2AFAA, 0.42, vary=(0xA9A9AB, 0.9, 0.45))
    deck = f.paint("deck", 0xA3A09C, 0.6, vary=(0xB6B6B6, 2.2, 0.5))
    ring = [(-12, -12), (12, -12), (12, 12), (-12, 12)]
    foot = [(x * (1 - IN / 12), y * (1 - IN / 12)) for x, y in ring]
    for (x, y), (X, Y) in zip(foot, foot[1:] + foot[:1]):
        k.face([(x, y, 0), (X, Y, 0), (X, Y, UP), (x, y, UP)], (0, 0, 10), panel)
    k.face([(x, y, UP) for x, y in ring], (0, 0, 10), deck)
    k.done(256, occlusion=2.0, margin=MARGIN)


SEEN = ("outer face of the sides that lean away", "back")
MODELS = {f"port-batter-{name}": entry(hull(f"port-batter-{name}", *shape), tags, *SEEN) for name, shape, tags in (
    ("foot", (False,), "08F102 08F104 08F106 08F108"),
    ("crown", (True,), "08F101 08F103 08F105 08F107"),
    ("foot-nook", (False, -1), "08F113 08F114 08F115 08F116"),
    ("foot-corner", (False, 1), "08F117 08F118 08F119 08F120"),
    ("crown-nook", (True, -1), "08F247 08F248 08F249 08F250"),
    ("crown-corner", (True, 1), "08F251 08F252 08F253 08F254"),
)}
MODELS["port-batter-core"] = entry(core, "08F121")
