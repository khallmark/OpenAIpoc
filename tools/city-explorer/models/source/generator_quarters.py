"""Lower left quarter of the big generator: a front piece and a middle that
repeats. The other quarters are drawn by generator() in ground/scenery.js, so
the hull keeps that shape's radii, ribs and twelve flat facets."""

from desk_plinth_parts import *

USES = ["desk_plinth_parts.py"]

FACETS = 12
# Color, roughness and metal of the hull, for all twelve tiles. The sprites draw
# dull gunmetal between bright rings, with near black grooves.
COWL = 0x5E646F, 0.4, 0.35
HULL = 0x38383D, 0.9, 0.1
LOWER = 0x2E2E32, 0.9, 0.1
PANEL = 0x45464D, 0.9, 0.1
SLOT = 0x0C0C0D, 0.95
FRONT = [(0, 22), (1, 24), (3, 24), (4, 23), (14, 23), (15, 24), (17, 24), (18, 22), (19, 23), (21, 23), (23, 22), (24, 20), (24, 16), (23.7, 16), (23.7, 0)]
MIDDLE = [(0, 22), (1, 24), (3, 24), (4, 23), (6, 23), (7, 22), (8, 22), (9, 23), (14, 23), (15, 22), (16, 22), (17, 23), (22, 23), (23, 22), (24, 22)]


def hull(r, y, i):
    a = i * pi / 2 / FACETS
    return 24 - r * cos(a), y, z(min(19.97, 20 - 0.65 * r * sin(a)))


def grille(n, c, r):
    """The sprite's checks, two pixels wide and one high, as they fall on the
    front. The tiles beside it carry them from the sprite itself."""
    x, _, h = n.new("SeparateXYZ", {0: n.pos}).outputs[:3]
    wave = lambda v: n.math("SINE", n.math("MULTIPLY", v, pi))
    column = n.math("DIVIDE", n.math("ADD", x, 12), 2)
    row = n.math("SUBTRACT", column, n.math("MULTIPLY", h, 2 / RISE))
    check = n.ramp(n.math("MULTIPLY", wave(column), wave(row)), -0.35, 0.35)
    return n.mix(check, c, rgb(0xC7CBC7)), r, None


def quarter(name, front):
    def build():
        def look(piece, *args, **options):
            return material(f"{name}.{piece}", *args, **options).name

        steel = dict(bevel=0.1)
        cowl = look("cowl.plate", *COWL, **steel)
        body = look("hull.plate", *LOWER, **steel)
        slot = look("slot.dark", *SLOT, bevel=0)
        rail = look("rail.plate", 0x595D5D, 0.95, bevel=0)
        tray = look("tray.dark", 0x0C0C0C, 0.85, bevel=0)
        hose = look("hose.grip", 0x65381C, 0.95, bevel=0)
        wire = look("wire.paint", 0x617138, 0.95, bevel=0)
        core = look("core.paint", 0xB61909, 0.95, bevel=0)
        edge = look("edge.paint", 0x82201C, 0.95, bevel=0)

        m = tiled("quarter")
        profile = FRONT if front else MIDDLE
        if front:
            rib = look("rib.plate", *LOWER, **steel)
            deep = look("deep.dark", *SLOT, bevel=0)
            white = look("grille.paint", 0xFFFFFF, 0.95, custom=grille, bevel=0)
        for (y, r), (y1, r1) in zip(profile, profile[1:]):
            for i in range(FACETS):
                if front and r == 23 and r1 == 23 and y < 18:
                    ink = rib if i % 2 else deep
                elif front and y >= 23.7 and r1 < 16:
                    ink = white
                elif r == 24 or (front and y > 18):
                    ink = cowl
                else:
                    ink = slot if r < 23 else body
                a, b, c, d = hull(r, y, i), hull(r, y, i + 1), hull(r1, y1, i + 1), hull(r1, y1, i)
                # The last facets of the grille meet in its middle.
                face(m, [d, c, b, a] if r1 else [hull(0, y1, 0), b, a], ink)

        # The rim is flat on top, from the hull in to the rail beside it. The
        # sprite draws its outer edge straight, so a lip crosses the grooves.
        rim = look("rim.plate", 0x7D7979, 0.95, bevel=0)
        side = 18 if front else 24
        face(m, [(0, side, z(19.6)), (0, 0, z(19.6)), (0, 0, z(19.97)), (0, side, z(19.97))], rim)
        face(m, [(0, 0, z(19.97)), (2, 0, z(19.97)), (2, side, z(19.97)), (0, side, z(19.97))], rim)
        if front:
            face(m, [(2, side, z(19.6)), (0, side, z(19.6)), (0, side, z(19.97)), (2, side, z(19.97))], rim)
        for (y, r), (y1, r1) in zip(profile, profile[1:]):
            inner = 3.9 if y >= 21 else 2
            if y >= side and y1 > y and max(24 - r, 24 - r1) < inner + 0.2:
                face(m, [(24 - r, y, z(19.97)), (inner, y, z(19.97)), (inner, y1, z(19.97)), (min(inner, 24 - r1), y1, z(19.97))], rim)

        # Seen when the floor above is hidden. The other quarters are painted
        # flat at the floor line, so every part here reaches it.
        end, top = (23.6 if front else 24), z(19.97)
        stop = 21.4 if front else 24
        run = lambda x, x1, low, ink, y=end: face_box(m, x, x1, y, z(low), top, ink)
        face(m, [(2, 0, z(19.6)), (24, 0, z(19.6)), (24, end, z(19.6)), (2, end, z(19.6))], tray)
        run(2, 3.1, 17, rail, 22.8 if front else 24)
        run(9, 10, 18.6, slot)
        run(10, 12, 18.6, rail)
        run(12, 13, 18.6, wire)
        run(13, 14, 18.6, edge)
        run(14, 22, 18.6, core)
        run(22, 24, 18.6, edge)
        for sides in range(6):
            a, b = sides * pi / 6, (sides + 1) * pi / 6
            p, q = [(5.5 - 1.5 * cos(t), z(19.6) + (top - z(19.6)) * sin(t)) for t in (a, b)]
            face(m, [(p[0], stop, p[1]), (p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], stop, q[1])], hose)
        for low, high, ink in ((14.6, 18.6, edge), (5.1, 14.6, body)):
            face(m, [(24, 0, z(low)), (24, end, z(low)), (24, end, z(high)), (24, 0, z(high))], ink)
        if front:
            m.box((3.9, stop, z(18.6)), (9, 23.4, top), rail, 0)
            foot = look("foot.dark", 0x33393A, 0.55, 0.2, bevel=0.15)
            lean = lambda p: (p.x - (10 - p.z / RISE) * 0.28, p.y, p.z)
            m.box((5, 2, z(1)), (13, 13, z(12)), foot, 0, taper=lean)
            m.box((3, 3, z(1.4)), (10, 12, z(2)), foot, 0)
            m.box((2, 2, 0), (11, 13, z(1.5)), foot, 0.2)
        bake([m.object()], 512, margin=4)
    return build


def face_box(m, x, x1, end, low, top, ink):
    """A bar along the tile without the sides that nothing shows."""
    face(m, [(x, 0, top), (x1, 0, top), (x1, end, top), (x, end, top)], ink)
    face(m, [(x, end, low), (x, 0, low), (x, 0, top), (x, end, top)], ink)
    face(m, [(x1, 0, low), (x1, end, low), (x1, end, top), (x1, 0, top)], ink)


MODELS = {
    name: prop(quarter(name, front), [tile], ["parts under the floor above, below their tops"])
    for name, front, tile in (("generator-lower-left-front", True, "03F29"), ("generator-lower-left-middle", False, "03F30"))
}
