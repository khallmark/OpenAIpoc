"""The steel gantry around the wall fans of the base workshops: two legs, each
propped by a leaning jack, and a capped beam with a clamp over its middle.

Sprites 37F23 to 37F30 cut it into eight tiles, four across and three storeys
high. A lower right leg also stands alone in the maps. The legs and the beam
have a section where two tiles meet, for when the next tile is gone or hidden."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

MIDDLE = 48
BACK = 0.5
# The jack from the floor up, as (depth, height, radius). It bends at its sleeves.
JACK = [(19.4, 0, 4.3), (19.3, 1.6, 4.4), (15.5, 22.2, 3.8), (13, 26.6, 3.5), (10, 31.4, 3.3)]
JACK_X = 17.4


def jack_at(z):
    return next(tuple(lerp(p, q, (z - a[1]) / (b[1] - a[1])) for p, q in zip(a, b)) for a, b in zip(JACK, JACK[1:]) if z <= b[1])


def solid(k, outline, a, b, ink, place, rim=None):
    """Extrude an outline that may have hollows. `place` puts (u, v, depth) on the
    map, and `rim` is the ink of the sides that stand upright."""
    area = sum(u * V - U * v for (u, v), (U, V) in zip(outline, outline[1:] + outline[:1]))
    s = 0.01 if area > 0 else -0.01
    with k.joined():
        for (u, v), (U, V) in zip(outline, outline[1:] + outline[:1]):
            long = math.hypot(U - u, V - v)
            inside = place((u + U) / 2 - s * (V - v) / long, (v + V) / 2 + s * (U - u) / long, (a + b) / 2)
            k.face([place(u, v, a), place(U, V, a), place(U, V, b), place(u, v, b)], inside, rim if rim and abs(V - v) > abs(U - u) else ink)
        for end, other in ((a, b), (b, a)):
            k.face([place(u, v, end) for u, v in outline], place(*outline[0], other), ink)


front = lambda x, z, y: (x, y, z)  # an outline seen from the front
side = lambda y, z, x: (x, y, z)  # and one seen from the side


def section(k, outline, x):
    """The cut through the beam. The half on each side keeps the face that looks
    at the other, so it stands just inside its own tile."""
    for s in (-1, 1):
        k.face([(x - s * 0.03, y, z) for y, z in outline], (x - s, 5, 45), "cut")


def leg(k):
    # The leg and the face of the beam are one plate. Its inner edge is an arch.
    arch = [(46, 48.5), (34.7, 48.1), (28, 47.2), (22.6, 45.4), (19.2, 42.8), (17.7, 39.5), (17.5, 35.4), (18.3, 34.3), (23.5, 34)]
    solid(k, [(12, 0), (12, 51.7), (46, 51.7), *arch, (23.5, 0)], BACK, 7.5, "steel", front, "flank")
    # A thinner brace fills the corner behind it.
    solid(k, [(17, 33), (23.4, 33), (23.4, 41.2), (27.5, 43.6), (33, 45), (46, 45.6), (46, 50), (17, 50)], BACK + 0.2, 6.9, "brace", front, "flank")
    k.slab((12.3, 7.4, 49.5), (46, 8.2, 50.6), "edge")

    # The web that carries the jack, and the dark bed the jack lies in.
    rise = [(y, z) for y, z, _ in JACK]
    solid(k, [(7.4, 0), *((y - 2.6, z) for y, z in rise), (7.4, 33.2)], 13.8, 21, "web", side)
    solid(k, [*((y - 3.6, z) for y, z in rise[:-1]), *((y - 0.8, z) for y, z in reversed(rise[:-1]))], 13.3, 21.5, "dark", side)

    def ring(z, grow=0.0):
        y, _, r = jack_at(z)
        return circle(14, r + grow, (JACK_X, y), z, pi / 14)

    # Dark seams part the sleeves. Their steps are steep, so the light stays off them.
    k.loft([ring(0), ring(1.6), ring(12), ring(22)], "tube")
    k.loft([ring(22, -0.5), ring(22.35, -0.5)], "dark")
    k.loft([ring(22.35), ring(26.4)], "sleeve")
    k.loft([ring(26.4, -0.5), ring(26.75, -0.5)], "dark")
    k.loft([ring(26.75), ring(30.9), ring(31.3, -1)], "sleeve")

    # Sections of the leg at the storeys above. The upper one crosses the arch.
    for x, X, y, Y, z in ((12.1, 23.4, 0.6, 7.4, 19.95), (12.1, 17.7, 0.6, 7.4, 39.95), (17.6, 23.3, 0.8, 6.8, 39.95)):
        k.face([(x, y, z), (X, y, z), (X, Y, z), (x, Y, z)], (x + 1, 4, z - 1), "cut")
    y = jack_at(19.95)[0]
    k.face([(13.9, 7.4, 19.95), (20.9, 7.4, 19.95), (20.9, y - 2.6, 19.95), (13.9, y - 2.6, 19.95)], (17, 9, 19), "cut")
    k.face(ring(19.95, -0.1), (JACK_X, y, 19), "cut")
    section(k, [(0.6, 41.1), (3.5, 41.1), (3.5, 41.7), (6.8, 41.7), (6.8, 46), (7.4, 46), (7.4, 51.7), (12.9, 51.9), (12.9, 53), (0.6, 53)], 24)


def rounded(y, top, r, bottom, back):
    """An upright block from the side, round where the front meets the top."""
    return [(back, bottom), (y, bottom), *((y - r[0] + r[0] * cos(i * pi / 8), top - r[1] + r[1] * sin(i * pi / 8)) for i in range(5)), (back, top - 0.8)]


def gantry(k):
    worn(("steel", 0.6), ("brace", 0.6), ("flank", 0.85), ("web", 0.7), ("clamp", 0.6), ("top", 0.5), ("panel", 0.4), ("cut", 0.9))
    gleam()
    leg(k)
    with k.within(lambda p: (2 * MIDDLE - p[0], p[1], p[2])):
        leg(k)
    k.slab((17, BACK - 0.2, 41), (79, 3.6, 51.6), "panel")

    # The cap: a flat board with a thin lip.
    lo, hi = (9, 0.3), (87, 13.2)
    ring = lambda z, i: [(lo[0] + i, lo[1], z), (hi[0] - i, lo[1], z), (hi[0] - i, hi[1] - i, z), (lo[0] + i, hi[1] - i, z)]
    k.loft([ring(51.6, 0.5), ring(52.1, 0), ring(52.9, 0), ring(53.25, 0.5)], "top")

    # The clamp: a block over the beam, and a band around its front and top.
    block, band = rounded(14, 58.6, (5, 2.6), 41.7, BACK), rounded(18.5, 59.85, (7, 6), 41, 3)
    solid(k, block, 41, 55, "flank", side, "clamp")
    solid(k, band, 43.7, 52.5, "flank", side, "clamp")
    for outline in (block, band):
        y, z = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
        section(k, [(y + (v - y) * 0.985, z + (w - z) * 0.985) for v, w in outline], MIDDLE)


def worn(*inks):
    """Long stains down the plates, olive and rust, as the sprites have them."""
    for ink, amount in inks:
        name = next(m.name for m in bpy.data.materials if m.name.startswith(f"base-strut-gantry.{ink}."))
        n, paint = Existing(bpy.data.materials[name]), PAINT[name]
        stain = n.ramp(n.noise(1.0, 4, n.scaled((0.42, 0.42, 0.13)), 0.6, 0.4), 0.42, 0.68)
        rust = n.ramp(n.noise(1.0, 4, n.scaled((0.3, 0.3, 0.17)), 0.65, 0.8), 0.54, 0.74)
        color = n.mix(n.math("MULTIPLY", stain, amount), paint["color"], rgb(0x3E4032))
        paint["color"] = n.mix(n.math("MULTIPLY", rust, amount * 0.7), color, rgb(0x5A3E30))
        paint["rough"] = n.math("ADD", paint["rough"], n.math("MULTIPLY", stain, 0.16))


def gleam():
    """The pale light that the sprites paint on the lower end of a jack."""
    name = "base-strut-gantry.tube.trim"
    n = Existing(bpy.data.materials[name])
    height = n.new("SeparateXYZ", {0: n.pos}).outputs["Z"]
    band = n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", height, 7 * TALL)), 7.5 * TALL, 1.5 * TALL)
    PAINT[name]["color"] = n.mix(n.math("MULTIPLY", band, 0.7), PAINT[name]["color"], rgb(0xC0B8A2))


LOOK = {
    "steel": ("plate", 0x7B766C, "steel"), "brace": ("plate", 0x69645B, "steel"), "flank": ("plate", 0x4C473D, "steel"), "web": ("plate", 0x6B5D50, "paint"),
    "edge": ("trim", 0xB4AD90, "steel"), "panel": ("paint", 0x735E42, "paint"), "top": ("plate", 0x2F3025, "satin"), "clamp": ("plate", 0x6C675D, "steel"),
    "tube": ("trim", 0x4C504D, "chrome"), "sleeve": ("trim", 0x989082, "steel"), "dark": ("dark", 0x17150F, "rubber"), "cut": ("plate", 0x6E6450, "case"),
}
MODELS = library(base_strut_gantry=prop(range(23, 31), gantry, LOOK, tiles=(4, 1), size=1024, crease=40, guesses=["the plain back"]))
