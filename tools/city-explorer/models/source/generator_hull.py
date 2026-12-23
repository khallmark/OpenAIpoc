"""The big generator's other ten tiles. It is four quarters round a shaft that
runs along y, with a grille in front and an exhaust behind, and its middle
repeats. Hull, colors and grille come from generator_quarters.py, which has the
two lower left tiles these join."""

from generator_quarters import *

USES = ["generator_quarters.py", "desk_plinth_parts.py"]

BACK = [(0, 16), (0, 22), (2, 23), (6, 22), (7, 24), (9, 24), (10, 23), (20, 23), (21, 24), (23, 24), (24, 22)]
TOP = 19.97
# The sprites have short rusty brackets beside the grooves of the upper middle:
# where along the tile, and on which facets.
RUST = {"left": {6: (3, 8), 14: (5, 10), 22: (2, 7)}, "right": {6: (2, 6, 9), 14: (4, 8, 10), 22: (1, 5, 9)}}


def tile(name, upper, side, row):
    left = side == "left"

    def build():
        def look(piece, *args, **options):
            return material(f"{name}.{piece}", *args, **options).name

        cowl = look("cowl.plate", 0x717986, 0.4, 0.35, bevel=0.1)
        # The sprites draw gunmetal between bright rings, nearly black below.
        body = look("hull.plate", 0x44444A if upper else 0x2E2E32 if not left else 0x696971, 0.45, 0.35, bevel=0.1)
        slot = look("slot.dark", 0x1C1C1F if upper or not left else 0x303034, 0.6, 0.2, bevel=0)
        deep = look("deep.dark", 0x36363A if left and not upper else 0x222225, 0.6, 0.2, bevel=0)
        m = tiled(name)

        def across(u):
            """x for a distance from the shaft."""
            return 24 - u if left else u

        def point(r, y, i):
            a = i * pi / 2 / FACETS
            h = 0.71 * r * sin(a) if upper else min(TOP, 20 - 0.65 * r * sin(a))
            return Vector((across(r * cos(a)), y, z(h)))

        def show(points, ink, toward):
            """One flat face that looks along `toward`, in map directions."""
            p = [Vector(v) for v in points]
            normal = sum(((p[i] - p[0]).cross(p[i + 1] - p[0]) for i in range(1, len(p) - 1)), Vector())
            face(m, p if normal.dot(Vector(toward)) > 0 else p[::-1], ink)

        def band(start, end, ink, inward=False):
            """The facets between two rings of (distance along the tile, radius)."""
            (y, r), (y1, r1) = start, end
            for i in range(FACETS):
                a, b, c, d = point(r, y, i), point(r, y, i + 1), point(r1, y1, i + 1), point(r1, y1, i)
                middle = (i + 0.5) * pi / 2 / FACETS
                out = Vector((cos(middle) * (-1 if left else 1), 0, sin(middle) * (1 if upper else -1)))
                way = out * (y1 - y) + Vector((0, r - r1, 0))
                if inward:
                    way = -way
                paint = ink(i) if callable(ink) else ink
                points = [d, c, b, a] if r1 and r else [b, a, d] if r1 == 0 else [a, d, c]
                if isinstance(paint, tuple):
                    # A panel, and the narrow gap before the next one.
                    e, f = a.lerp(b, 0.76), d.lerp(c, 0.76)
                    show([a, e, f, d], paint[0], way)
                    show([e, b, c, f], paint[1], way)
                else:
                    show(points, paint, way)

        profile = {"front": FRONT, "middle": MIDDLE, "back": BACK}[row]
        if row != "middle":
            # The sprites light the upper panels and leave the lower ones dark.
            rib = look("rib.plate", 0x494951 if left and not upper else 0x2E2E32, 0.45, 0.3, bevel=0.1)
            vents = (lambda i: (body, slot)) if upper else (lambda i: rib if i % 2 else deep)
        if row == "front":
            white = look("grille.paint", 0xFFFFFF, 0.95, custom=grille, bevel=0)
        rust = look("rust.paint", 0x8A4A22, 0.85, bevel=0) if upper and row == "middle" else None
        for start, end in zip(profile, profile[1:]):
            (y, r), (y1, r1) = start, end
            if row != "middle" and r == r1 == 23 and y1 - y == 10:
                ink = vents
            elif row == "front" and y >= 23.7 and r1 < 16:
                # One face, so the checks bake sharp instead of in slivers.
                show([point(0, y1, 0), *(point(r, y, i) for i in range(FACETS + 1))], white, (0, 1, 0))
                continue
            elif r == 24 or (row == "front" and y > 18) or (row == "back" and y < 2):
                ink = cowl
            else:
                ink = slot if r < 23 else body
            marks = RUST[side].get(y, ()) if rust else ()
            band(start, end, (lambda i, ink=ink: rust if i in marks else ink) if marks else ink)

        if row == "back":
            # The original never shows this end: a recessed exhaust, a hub, braces.
            hole = look("exhaust.dark", 0x1C1C1C, 0.85, bevel=0)
            hub = look("hub.trim", 0x707070, 0.4, 0.8, bevel=0.05)
            for start, end, ink in (((2, 5.5), (2, 16), hole), ((2, 16), (0, 16), hole), ((0.3, 0), (0.3, 5), hub), ((0.3, 5), (2, 5.5), hub)):
                band(start, end, ink)
            for i in range(1, FACETS, 2):
                show([point(5, 0.6, i), point(16, 0.6, i), point(16, 0.6, i + 0.35), point(5, 0.6, i + 0.7)], body, (0, -1, 0))

        # Plain lids where a neighbor joins on, for when it is gone. They sit just
        # inside the hull, or their dark edges draw a line along every seam.
        inset = 0.1
        first = 2 if row == "back" else 0
        base = 0 if upper else TOP
        rings = [(0.3, 0), (0.3, 5), (2, 5.5), (2, 16), *BACK] if row == "back" else [(0, 0), *profile]
        spine = [point(r, y, FACETS) for y, r in rings]
        if row != "front":
            spine.append(Vector((across(0), 24, z(base))))
        if not (left and not upper):
            show([p + Vector((-inset if left else inset, 0, 0)) for p in spine], deep, (1 if left else -1, 0, 0))
        for y, toward in ((0, -1), (24, 1)):
            if (y, row) not in ((0, "back"), (24, "front")):
                y -= inset * toward
                show([(across(0), y, z(base)), *(point(22, y, i) for i in range(FACETS + 1))], deep, (0, toward, 0))
        if not upper:
            lower(m, look, show, across, point, profile, slot, body, cowl, first)
        bake([m.object()], 512, margin=8 if row == "front" else 4)

    def lower(m, look, show, across, point, profile, slot, body, cowl, first):
        """What shows when the floor above is hidden, and the feet."""
        rail = look("rail.plate", 0x595D5D, 0.95, bevel=0)
        wire = look("wire.paint", 0x617138, 0.95, bevel=0)
        core = look("core.paint", 0xB61909, 0.95, bevel=0)
        edge = look("edge.paint", 0x82201C, 0.95, bevel=0)
        rim = look("rim.plate", 0x7D7979, 0.95, bevel=0)
        top, last = z(TOP), 23.6 if row == "front" else 24

        def strip(u, u1, ink, y=first, end=last):
            show([(across(u), y, top), (across(u1), y, top), (across(u1), end, top), (across(u), end, top)], ink, (0, 0, 1))
        inner = 22 if left else 20.5
        # The sprites draw the rim's outer edge straight, so a lip crosses the
        # hull's grooves as far as the end cowl.
        begin, stop = 6 if row == "back" else 0, 18 if row == "front" else 24
        low = z(19.6)
        strip(inner, 24, rim, begin, stop)
        show([(across(24), begin, low), (across(24), stop, low), (across(24), stop, top), (across(24), begin, top)], rim, (-1 if left else 1, 0, 0))
        for y, joins, way in ((begin, row != "back", -1), (stop, row != "front", 1)):
            if not joins:
                show([(across(22), y, low), (across(24), y, low), (across(24), y, top), (across(22), y, top)], rim, (0, way, 0))
        for (y, r), (y1, r1) in zip(profile, profile[1:]):
            if y1 > y and max(r, r1) > inner and not begin <= y < stop:
                # Where the hull runs in past the strips, the rim stops there.
                if r1 < inner:
                    y1, r1 = y + (y1 - y) * (r - inner) / (r - r1), inner
                edge_line = [(r, y), (inner, y), (inner, y1), (r1, y1)]
                show([(across(u), v, top) for u, v in dict.fromkeys(edge_line)], rim, (0, 0, 1))
        if row == "front":
            show([(across(u), v, top) for u, v in ((16, last), (inner, last), (inner, 23.75), (20, 24), (16, 24))], rim, (0, 0, 1))
        if row == "back":
            # Its collar is hollow as far as the exhaust.
            show([(across(16), 0, top), (across(inner), 0, top), (across(inner), first, top), (across(16), first, top)], rim, (0, 0, 1))
            show([(across(u), v, top) for u, v in ((0, 0.3), (5, 0.3), (5.5, first), (0, first))], rim, (0, 0, 1))
        if left:
            tray = look("tray.dark", 0x0C0C0C, 0.85, bevel=0)
            hose = look("hose.grip", 0x65381C, 0.95, bevel=0)
            show([(2, first, z(19.6)), (9, first, z(19.6)), (9, last, z(19.6)), (2, last, z(19.6))], tray, (0, 0, 1))
            for x, x1, ink in ((2, 3.1, rail), (9, 10, slot), (10, 12, rail), (12, 13, wire), (13, 14, edge), (14, 22, core), (22, 24, edge)):
                strip(24 - x1, 24 - x, ink)
            show([(3.1, first, z(19.6)), (3.1, last, z(19.6)), (3.1, last, top), (3.1, first, top)], rail, (1, 0, 0))
            show([(9, first, z(19.6)), (9, last, z(19.6)), (9, last, top), (9, first, top)], slot, (-1, 0, 0))
            for way in (1, -1):
                show([(2, first, z(19.6)), (9, first, z(19.6)), (9, first, top), (2, first, top)], rim, (0, way, 0))
            for k in range(6):
                p, q = [(5.5 - 1.5 * cos(t), z(19.6) + (top - z(19.6)) * sin(t)) for t in (k * pi / 6, (k + 1) * pi / 6)]
                show([(p[0], last, p[1]), (p[0], first, p[1]), (q[0], first, q[1]), (q[0], last, q[1])], hose, (p[0] + q[0] - 11, 0, 1))
            for low, high, ink in ((14.6, TOP, edge), (5.1, 14.6, body)):
                show([(24, first, z(low)), (24, last, z(low)), (24, last, z(high)), (24, first, z(high))], ink, (1, 0, 0))
        else:
            for u, u1, ink in ((0, 11, core), (11, 12.5, edge), (12.5, 14, wire), (14, 18, rail), (18, inner, slot)):
                strip(u, u1, ink)

        # A slanted foot on a plate, under the hull.
        foot = look("foot.dark", 0x33393A, 0.55, 0.2, bevel=0.15)
        near = {"front": 2, "middle": 6.5, "back": 9}[row]
        lean = lambda p: ((p.x - (10 - p.z / RISE) * 0.28) if left else (p.x + (10 - p.z / RISE) * 0.28), p.y, p.z)
        a, b = sorted((across(11), across(19)))
        c, d = sorted((across(13), across(22)))
        m.box((a, near, z(1)), (b, near + 11, z(10)), foot, 0, taper=lean)
        m.box((c, near, 0), (d, near + 11, z(1.5)), foot, 0.2)
        if row == "front" and not left:
            # A pale wedge braces this foot.
            y, y1, h = near + 11, near + 16, z(9.5)
            show([(14, y1, 0), (20, y1, 0), (18.5, y, h), (13.5, y, h)], cowl, (0, 1, 1))
            for x, x1, way in ((14, 13.5, -1), (20, 18.5, 1)):
                show([(x, y, 0), (x, y1, 0), (x1, y, h)], cowl, (way, 0, 0))
    return build


GUESS = ["the lids where the next tile joins"]
MODELS = {}
for level, side, row, tags in (
        ("upper", "right", "front", ["01F1"]), ("upper", "right", "middle", ["01F2"]), ("upper", "right", "back", ["01F3"]),
        ("upper", "left", "front", ["01F4"]), ("upper", "left", "middle", ["01F5"]), ("upper", "left", "back", ["01F6"]),
        ("lower", "right", "front", ["01F7"]), ("lower", "right", "middle", ["01F8"]), ("lower", "right", "back", ["01F9", "11F10"]),
        ("lower", "left", "back", ["01F12"])):
    name = f"generator-{level}-{side}-{row}"
    MODELS[name] = prop(tile(name, level == "upper", side, row), tags, GUESS + ["the exhaust, hub and braces"] * (row == "back"))
