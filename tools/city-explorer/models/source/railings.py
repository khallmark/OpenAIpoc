"""Railings of decks, walkways and stairs: a handrail over a lattice of flat bars.

Sprites 02L8 to 02L14 and 02R7 to 02R13. The maps hold 16,278 of them, up to a
thousand in one sector, so the bars have few faces and none where two of them meet.

A railing runs along x and stands on the middle of its tile's edge. Its line lies one
unit inside the tile, so it runs from one unit past the near corner to one unit past
the far one. There it meets the line of any railing that goes on or turns off, and
the round ends of both handrails close the corner. Two halves of a post meet there too.

A railing on stairs climbs ten units in a tile. Where it goes through a floor, the maps
use one part below and one above, which are cut from the same railing here.

The Port also has a single brass rail beside a ramp, sprites 08L45 to 08L47."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
# Radius of the handrail, and half the depth of the frame and of a bar.
GRIP, DEEP, FLAT = 0.8, 0.42, 0.17
# The lattice inside the frame, up from the foot. Its openings are 4.8 wide and 4 high,
# so that five of them fill a tile and the bars go on in the next.
LOW, TOP, WIDE, HIGH, BAR = 0.45, 8.55, 4.8, 4, 1.15


def trim(poly, axis, limit, keep):
    """The part of a polygon below (keep=1) or above (keep=-1) a limit."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = (p[axis] - limit) * keep, (q[axis] - limit) * keep
        if a <= 0:
            out.append(p)
        if a * b < 0:
            out.append(tuple(u + (v - u) * a / (a - b) for u, v in zip(p, q)))
    return out


def solid(k, faces, ink, floor, ceiling):
    """A convex body, cut at a floor and a ceiling and closed there. A face is a
    list of points, and whether it can be seen."""
    for limit, keep in ((ceiling, 1), (floor, -1)):
        if limit is None:
            continue
        kept = [(trim(points, 2, limit, keep), seen) for points, seen in faces]
        rim = {tuple(round(c, 5) for c in p) for points, _ in kept for p in points if abs(p[2] - limit) < 1e-6}
        crossed = any((p[2] - limit) * keep > 1e-6 for points, _ in faces for p in points)
        faces = [(points, seen) for points, seen in kept if len(points) > 2]
        if crossed and len(rim) > 2:
            x, y, _ = _mean(rim)
            faces.append((sorted(rim, key=lambda p: math.atan2(p[1] - y, p[0] - x)), True))
    corners = [p for points, _ in faces for p in points]
    if not corners:
        return
    middle = _mean(corners)
    with k.part():
        for points, seen in faces:
            if seen:
                k.face(points, middle, ink)


def _mean(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


# A tile ends below 20, where the next one begins.
UP = 19.99


def railing(name, foot=0, climb=0, floor=None, ceiling=None):
    """foot: height of the lower edge in the middle of the tile. climb: rise over the tile."""
    slant = climb / (2 * HALF)
    level = lambda x: foot + slant * x

    def beam(k, x, X, z, Z, ink, ends=False):
        """A bar of the frame. Its ends lie in a post or against the next tile."""
        a, b = [[(u, y, level(u) + w) for y, w in ((-DEEP, z), (DEEP, z), (DEEP, Z), (-DEEP, Z))] for u in (x, X)]
        sides = [([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], ends is False or i % 2 == 1) for i in range(4)]
        solid(k, [*sides, (a, ends), (b, ends)], ink, floor, ceiling)

    def handrail(k, ink):
        # Its top is ten units over the foot. The ends round off in two steps.
        run = Vector((1, 0, slant * TALL)).normalized()
        up = Vector((-run.z, 0, run.x))
        middle = 10 - GRIP / run.x / TALL
        rings = []
        for x, past, r in ((-HALF, -.707, .707), (-HALF, 0, 1), (HALF, 0, 1), (HALF, .707, .707)):
            at = Vector((x, 0, (level(x) + middle) * TALL)) + run * past * GRIP
            ring = [at + (Vector((0, 1, 0)) * cos(a) + up * sin(a)) * r * GRIP for a in ((j + .5) * TAU / 10 for j in range(10))]
            rings.append([(p.x, p.y, p.z / TALL) for p in ring])
        sides = [([a[j], a[(j + 1) % 10], b[(j + 1) % 10], b[j]], True) for a, b in zip(rings, rings[1:]) for j in range(10)]
        solid(k, [*sides, (rings[0], True), (rings[-1], True)], ink, floor, ceiling)

    def bars(k, ink):
        """Bars that rise lie on the near side and bars that fall on the far side. Seen
        from behind it is the same, so that one file serves both ways."""
        edge = HALF - .3
        for way, near, far in ((1, -FLAT * 2, 0), (-1, 0, FLAT * 2)):
            pitch = way * HIGH / WIDE
            half = BAR / 2 * math.hypot(1, (pitch + slant) * TALL) / TALL
            for n in range(-4, 6):
                mid = .5 + HIGH * n
                far_off = 2 * HALF
                strip = [(u, pitch * u + mid + s * half) for u, s in ((-far_off, -1), (far_off, -1), (far_off, 1), (-far_off, 1))]
                for axis, limit, keep in ((0, edge, 1), (0, -edge, -1), (1, TOP, 1), (1, LOW, -1)):
                    strip = trim(strip, axis, limit, keep)
                if len(strip) < 3:
                    continue
                at = lambda p, y: (p[0], y, level(p[0]) + p[1])
                # What lies along the frame is inside it.
                hidden = lambda p, q: any(abs(p[i] - v) < 1e-6 and abs(q[i] - v) < 1e-6 for i, v in ((0, edge), (0, -edge), (1, TOP), (1, LOW)))
                sides = [([at(p, near), at(q, near), at(q, far), at(p, far)], not hidden(p, q)) for p, q in zip(strip, strip[1:] + strip[:1])]
                solid(k, [([at(p, near) for p in strip], True), ([at(p, far) for p in strip], True), *sides], ink, floor, ceiling)

    def build():
        k, f = Plan("railing"), Finish(name, bevel=0)
        worn = dict(vary=(0xBA9669, 0.35, 0.35), grime=(0x4A3A18, 0.35))
        dusty = dict(vary=(0x6C7CA0, 0.45, 0.45), grime=(0x28345C, 0.5))
        handrail(k, f.paint("handrail", 0xCFA92B, 0.34, **worn))
        frame = f.paint("frame", 0x5F78AE, 0.42, **dusty)
        beam(k, -HALF + .25, HALF - .25, TOP - .3, 9.1, frame)
        beam(k, -HALF + .25, HALF - .25, 0, .8, frame)
        for x in (-HALF, HALF - .5):
            beam(k, x, x + .5, 0, 9.2, frame, ends=True)
        bars(k, f.paint("lattice", 0x4F6CAE, 0.45, **dusty))
        k.done(512, occlusion=2.0, margin=4)
    return build


def ramp_rail():
    """The loose rail beside the Port's ramp. It climbs a storey over two tiles, along x.
    Its ends lean, so it stops short of the edge of the tiles, which would cut them."""
    k, f = Plan("rail"), Finish("ramp-rail", bevel=0)
    run = Vector((48, 0, 20 * TALL)).normalized()
    up = Vector((-run.z, 0, run.x))
    rings = []
    for end, inward, size in ((-1, .75, .95), (-1, 1.05, 1.25), (1, 1.05, 1.25), (1, .75, .95)):
        at = Vector((end * (24 - inward), 0, end * (24 - inward) * 20 * TALL / 48))
        ring = [at + (Vector((0, 1, 0)) * cos(a) + up * sin(a)) * size for a in ((j + .5) * TAU / 12 for j in range(12))]
        rings.append([(q.x, q.y, q.z / TALL) for q in ring])
    k.loft(rings, f.steel("rail", 0x7C6E34, 0.4, 0.3, vary=(0x4E4724, 0.3, 0.7)))
    k.done(256, occlusion=2.0, margin=4)


MODELS = {name: entry(railing(name, *size), tags, "far side", "how the bars cross") for name, size, tags in (
    ("deck-railing", (0,), "02L8 02R7"),
    ("deck-railing-stairs", (5, 10, 0, UP), "02L12 02L13 02R11 02R13"),
    # The same railing a storey further up, below the floor and above it.
    ("deck-railing-stairs-below", (15, 10, 0, UP), "02L11 02L14 02R10 02R12"),
    ("deck-railing-stairs-above", (-5, 10, 0, UP), "02L9 02L10 02R8 02R9"),
)}
MODELS["ramp-rail"] = entry(ramp_rail, "08L45-47", "far side and underside")
