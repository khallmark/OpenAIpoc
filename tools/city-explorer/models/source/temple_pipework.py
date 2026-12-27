"""White tube rails along the walls of the Temple of Sirius, and the red piers they
bow around. The wall keeps its own paint, and these stand in front of it. A pier
covers its painted likeness, which the maps show flat on the wall's face at x=3.

The sprites run along y. Those of the other walls are the same with x and y traded.
Rails cross the tile from edge to edge and piers run from floor to floor, so that
tiles meet. A lower storey has two rails, the top one a single rail and a capital."""

from vat_parts import *

USES = ["vat_parts.py"]

FACE = 3
# Heights of the rails, in map steps.
LOWER, TOP = (5.1, 17.1), (11.4,)
# How far from the wall's tile edge a rail runs, on the wall and around a pier.
RAIL, BOW = 4.3, 8.7
# Where the standpipe stands along the wall. It is not in the middle.
STAND = 14.9
TUBE = 0.68
# A hair inside the tile, or rounding would cut off the ends.
LOW, HIGH = 0.01, 19.99


def rising(n, scale, detail=3):
    """Noise that repeats from floor to floor."""
    x = axes(n)
    turn = n.math("MULTIPLY", x[2], TAU / (20 * TALL))
    ring = [n.math("MULTIPLY", n.math(f, turn), 20 * TALL / TAU * scale) for f in ("COSINE", "SINE")]
    at = n.new("CombineXYZ", {0: n.math("MULTIPLY", x[0], scale), 1: n.math("MULTIPLY", x[1], scale), 2: ring[0]}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "W": ring[1], "Scale": 1.0, "Detail": detail}, noise_dimensions="4D").outputs[0]


def mottled(other, amount, depth=0.0):
    """Blotches of a second color."""
    def paint(n, c, r):
        s = rising(n, 0.55)
        c = n.mix(n.math("MULTIPLY", n.ramp(s, 0.42, 0.62), amount), c, rgb(other))
        return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", s, 0.5), 0.3)), (s, depth) if depth else None
    return paint


class Kit:
    """The parts, and the paints that a model uses."""

    def __init__(self, name):
        self.name, self.m = name, Plan("pipework", (1, 1))
        self.tube = self.paint("tube.trim", 0xDADCDF, 0.32, 0.15, custom=mottled(0xAEB6B8, 0.55))
        self.clamp = self.paint("clamp.dark", 0x541A15, 0.5, 0.2, custom=mottled(0x241210, 0.6))

    def paint(self, slot, *look, **more):
        return material(f"{self.name}.{slot}", *look, **{"bevel": 0, **more}).name

    def collar(self, x, y, z, half=0.55, radius=1.08):
        """A dark sleeve on a rail that runs along the wall."""
        a, b, c = self.m.spot((x, y, z))
        self.m.lathe([(-half, radius), (half, radius)], self.clamp, at=(a, b, c), sides=8)

    def clip(self, y, z):
        """A sleeve with its stem in the wall."""
        self.collar(RAIL, y, z)
        self.m.slab((FACE - 0.2, y - 0.4, z - 0.3), (RAIL - 0.5, y + 0.4, z + 0.3), self.clamp, 0)

    def rail(self, z, bowed=False):
        path = [(RAIL, 24), (RAIL, 0)]
        if bowed:
            # Each corner of the bow is cut once, which shades as a bend.
            path = [(RAIL, 24), (RAIL, 22.8), (RAIL + 0.6, 21.7), (BOW - 0.6, 18.5), (BOW, 17.4)]
            path += [(x, 24 - y) for x, y in path[::-1]]
        self.m.pipe([(x, y, z) for x, y in path], TUBE, self.tube, sides=8)

    def done(self, size):
        ob = self.m.object()
        ob.data.set_sharp_from_angle(angle=math.radians(50))
        bake([ob], size, occlusion=3.0, margin=4)


def octagon(deep, wide, corner):
    """Half an octagon against the wall: its corners from high y to low y."""
    a, b = 12 + wide, 12 - wide
    return [(FACE, a), (FACE + deep, a - corner), (FACE + deep, b + corner), (FACE, b)]


def shaft(k, top):
    """Three faces with a red panel sunk into each dark frame, studded at its edges."""
    m, low, inside = k.m, LOW, (FACE, 12, 10)
    corners = octagon(4, 9.5, 4)
    outline, bands, studs = [corners[0]], [], []
    for (x, y), (X, Y) in zip(corners, corners[1:]):
        long = math.hypot(X - x, Y - y)
        ux, uy = (X - x) / long, (Y - y) / long
        at = lambda along, sunk, x=x, y=y, ux=ux, uy=uy: (x + ux * along + uy * sunk, y + uy * along - ux * sunk)
        rim, sunk = 1.15, 0.4
        outline += [at(rim, 0), at(rim, sunk), at(long - rim, sunk), at(long - rim, 0), (X, Y)]
        bands += [k.frame, k.frame, k.panel, k.frame, k.frame]
        studs += [(at, rim * 0.5, 1), (at, long - rim * 0.5, -1)]
    for mat, a, b in zip(bands, outline, outline[1:]):
        # The pier lies to one side of its outline all the way round.
        behind = (a[0] + b[1] - a[1], a[1] - b[0] + a[0], top / 2)
        m.face([(*a, low), (*b, low), (*b, top), (*a, top)], behind, mat)
    m.face([(*p, low) for p in outline], inside, k.frame)
    m.face([(*p, top) for p in outline], inside, k.frame)
    m.face([(*outline[0], low), (*outline[-1], low), (*outline[-1], top), (*outline[0], top)], (6, 12, 10), k.frame)
    # Pointed studs, whose tips bite into the red.
    for at, along, way in studs:
        for i in range(round(top / 2)):
            z = 2 * i + 1
            foot = [(*at(along + s * way, 0), z + t) for s, t in ((-0.55, -0.62), (0.75, -0.3), (0.75, 0.3), (-0.55, 0.62))]
            tip = (*at(along, -0.55), z)
            for a, b in zip(foot, foot[1:] + foot[:1]):
                m.face([a, b, tip], (*at(along, 1), z), k.stud)


def block(k, z0, z1, deep, wide, corner, sides, top):
    """One tier of a capital. It stands on a dark line."""
    m, inside = k.m, (FACE, 12, (z0 + z1) / 2)
    ring = octagon(deep, wide, corner)
    for a, b in zip(ring, ring[1:]):
        m.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], inside, sides)
    m.face([(*p, z1) for p in ring], inside, top)
    m.face([(*p, z0) for p in ring], inside, k.frame)
    m.face([(*ring[0], z0), (*ring[-1], z0), (*ring[-1], z1), (*ring[0], z1)], (FACE + 2, 12, (z0 + z1) / 2), k.frame)


def rails(name, heights):
    def build():
        k = Kit(name)
        for z in heights:
            k.rail(z)
            for y in (11.5, 23.2):
                k.clip(y, z)
        k.done(128)
    return build


def pier(name, heights, capital=False):
    def build():
        k = Kit(name)
        k.frame = k.paint("frame.dark", 0x2A1714, 0.55, custom=mottled(0x140C0C, 0.7))
        k.stud = k.paint("stud.dark", 0x120C0E, 0.4)
        k.panel = k.paint("panel.paint", 0xC01E0C, 0.45, custom=mottled(0x74281A, 0.6, 0.05))
        shaft(k, 13.6 if capital else HIGH)
        # Behind the end of the bow the wall shows a trace of the painted rail.
        k.m.slab((FACE - 0.2, 0.3, LOW), (FACE + 0.25, 2.6, HIGH), k.frame, 0)
        for z in heights:
            k.rail(z, bowed=True)
            k.clip(23.2, z)
            for s in (-1.9, 1.9):
                k.collar(BOW, STAND + s, z, 0.4, 0.98)
        pipe = 1.15
        if capital:
            k.cap = k.paint("cap.paint", 0x4A2A18, 0.6, custom=mottled(0x6A2218, 0.6))
            block(k, 13.6, 16.3, 4.45, 9.9, 4.45, k.panel, k.frame)
            block(k, 16.3, 16.8, 3.9, 9.4, 3.9, k.frame, k.frame)
            block(k, 16.8, 19.7, 5.6, 11.9, 5.6, k.panel, k.cap)
            # The standpipe leans out past the capital.
            path = [(BOW, STAND, LOW), (BOW, STAND, 11.6), (BOW + 0.35, STAND, 13.2), (BOW + 2, STAND - 0.5, 19.2)]
        else:
            path = [(BOW, STAND, LOW), (BOW, STAND, HIGH)]
        k.m.pipe(path, pipe, k.tube, sides=10)
        for z in heights:
            a, b, c = k.m.spot((BOW, STAND, z))
            k.m.lathe([(-1.5, 1.5), (1.5, 1.5)], k.tube, axis="z", at=(a, b, c), sides=10)
        k.done(512)
    return build


GUESSES = ["sides away from the camera", "stems in the wall"]
MODELS = {
    "temple-rail-double": (rails("temple-rail-double", LOWER), prop(["36L54", "36R52"], *GUESSES)),
    "temple-rail-single": (rails("temple-rail-single", TOP), prop(["36L55", "36R54"], *GUESSES)),
    "temple-pier": (pier("temple-pier", LOWER), prop(["36L53", "36R51"], *GUESSES)),
    "temple-pier-capital": (pier("temple-pier-capital", TOP, True), prop(["36L69", "36R53"], *GUESSES)),
}
