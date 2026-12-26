"""The steel frame round a round door of the X-COM base (37F31 to 37F38): two
posts with splayed, half-round ribs, a lintel under a cornice, and a double
collar over its middle. It covers four tiles along the wall and three floors.
The maps also use the lower two floors of one post alone."""

from base_equipment_parts import *

USES = ["base_equipment_parts.py"]

LINTEL = [(0.3, 40.05), (4.2, 40.05), (6.2, 42.6), (6.2, 49.2), (0.3, 49.2)]
CROWN = [(0.3, 49.2), (7, 49.2), (12.3, 51.9), (12.5, 52.1), (12.5, 53.3), (12.2, 53.5), (0.3, 53.5)]
WIDE, MID = 11, 5.3  # a post, and the middle of its rib
BACK = 6.3  # the front of a post in the cut-out above its rib
# Nothing lies right on the edge of a tile or storey, where the maps cut the frame.
# Seen along the lintel, both collars lean on the wall and bow over it.
OUTER = [(0, 40.05), (0, 56.4), (1.2, 58.2), (3.4, 59.4), (6.6, 59.9), (10.2, 59.8), (13, 58.9), (15.2, 57.2), (16.5, 54.8), (17, 51.6), (17, 40.05)]
INNER = [(0, 41.7), (0, 55), (1.4, 56.3), (4, 56.9), (7.6, 56.8), (10.2, 56), (12, 54.4), (13, 52), (13, 41.7)]


def slab(z):
    """How far a post stands out from the wall."""
    return 16 - 0.3 * min(z, 30)


def rib(z, mid):
    """An outline of the rib, a half round that leans on the post around `mid` and
    ends in a rounded shoulder. It is fuller on its left, as in the sprites."""
    end = math.sqrt(max(0, 1 - ((z - 24) / 7) ** 2)) if z > 24 else 1
    out, half, foot = (5.6 - 0.075 * z) * end, 5.25 - 0.9 * (1 - end), slab(z) - 0.4
    turns = [pi * i / 12 - pi / 2 for i in range(13)]
    bow = [0 if abs(a) > 1.57 else cos(a) ** (0.5 if (a < 0) == (mid < 6) else 0.9) for a in turns]
    return [(foot - 0.8, mid + half, z), (foot - 0.8, mid - half, z), *((foot + (out + 0.2) * b, mid + half * sin(a), z) for a, b in zip(turns, bow))]


def post(k, top, mid=MID):
    """Its inner side is at y = 0."""
    def ring(z, front, c=0.35):
        return [(0, 0, z), (front - c, 0, z), (front, c, z), (front, WIDE - c, z), (front - c, WIDE, z), (0, WIDE, z)]

    # The groove beside the rib is the dark front of the post.
    low = [0, 10, 20, 30]
    k.loft([ring(z, slab(z)) for z in low] + [ring(31, BACK), ring(top, BACK)], lambda band, side: "shade" if side in (1, 2, 3) else "steel")
    k.loft([rib(z, mid) for z in (0, 6, 12, 18, 24, 26.5, 28.5, 30, 30.8)], "rib")
    # The plate above the rib is cut out in a round where it meets the lintel.
    cut = [(29.6, 0), (35, 0), (36.6, 0.9), (38.4, 2.7), (40.4, 4.8), (42.4, 6), (44.4, 6.2), (46.2, 5.4), (47.7, 3.7), (48.7, 1.8), (49.2, 0.4)]
    if top < 49:
        cut = [*cut[:4], (top, 4.3)]
    k.loft([[(5, y, z), (7, y, z), (7, WIDE, z), (5, WIDE, z)] for z, y in cut], "steel")


def section(z, mid=MID):
    """Where a post is cut through, a little below a height."""
    def draw(k):
        front = slab(z) if z < 31 else BACK + 0.2
        inside = (3, 5, z - 1)
        k.face([(0.05, 0.05, z - 0.05), (front - 0.3, 0.05, z - 0.05), (front - 0.3, WIDE - 0.05, z - 0.05), (0.05, WIDE - 0.05, z - 0.05)], inside, "cut")
        if z < 30:
            k.face([(x - 0.05, y, z - 0.05) for x, y, _ in rib(z, mid)[2:]], inside, "cut")
    return draw


def band(k, outline, y, Y, ink):
    """A collar: an outline drawn along the lintel, with its edges cut off."""
    x, z = 6.5, 48
    ring = lambda at, by: [(max(0, X - math.copysign(by, X - x)) if X else 0, at, Z - math.copysign(by * 0.6, Z - z)) for X, Z in outline]
    k.loft([ring(y, 0.45), ring(y + 0.4, 0), ring(Y - 0.4, 0), ring(Y, 0.45)], ink)


def halves(k, draw):
    """The ribs lean the same way on both posts, though the posts are mirrored."""
    for move, mid in ((lambda p: (p[0], 72.05 + p[1], p[2]), MID), (lambda p: (p[0], 22 - p[1], p[2]), 6.35)):
        with k.within(move):
            draw(mid)


def frame(k):
    halves(k, lambda mid: post(k, 49.2, mid))
    k.loft([[(x, y, z) for x, z in LINTEL] for y in (21.7, 72.3)], lambda band, side: "shade" if side == 2 else "steel")
    # The cornice runs round the ends too, where the sprites have a pale edge.
    ring = lambda x, over, z: [(0.3, 11 - over, z), (x, 11 - over, z), (x, 72 + WIDE + over, z), (0.3, 72 + WIDE + over, z)]
    k.loft([ring(7, 0, 49.2), ring(12.3, 3.4, 51.9), ring(12.5, 3.6, 52.1), ring(12.5, 3.6, 53.3), ring(12.2, 3.3, 53.5)],
           lambda band, side: "pale" if band == 0 and side in (0, 2) else "crown")
    band(k, INNER, 42.4, 54.1, "collar")
    band(k, OUTER, 45, 51.5, "collar")


def frame_cuts(k):
    for z in (20, 40):
        halves(k, lambda mid: section(z, mid)(k))
    for y in (24, 48, 72):
        for way in (-1, 1):
            # At the edge of the last tile the side of its post closes the lintel.
            for outline in ([OUTER] if y == 48 else [CROWN] if (y, way) == (72, 1) else [LINTEL, CROWN]):
                k.face([(x, y + 0.05 * way, z) for x, z in outline], (5, y + way, 48), "cut")


LOOK = {
    "steel": ("plate", 0x4C4A44, 0.52, 0.30), "crown": ("plate", 0x2F2F29, 0.52, 0.30), "collar": ("plate", 0x494844, 0.50, 0.30),
    "shade": ("dark", 0x24231D, 0.60, 0.15), "pale": ("plate", 0xC4C0A6, 0.50, 0.10), "rib": ("plate", 0x7A7264, 0.42, 0.15),
    "cut": ("plate", 0x716F65, 0.70, 0.20),
}


def stained(n, c, r):
    """Tan and dark streaks that run down the steel, as in the sprites."""
    streak = n.noise(1.0, 4, n.scaled((0.30, 0.30, 0.15)), 0.62, 1.2)
    c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.50, 0.66), 0.5), c, n.mix(1.0, c, (2.5, 2.3, 1.8), "MULTIPLY"))
    c = n.mix(n.math("MULTIPLY", n.ramp(streak, 0.47, 0.34), 0.5), c, n.mix(1.0, c, (0.5, 0.48, 0.44), "MULTIPLY"))
    return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", streak, 0.5), 0.3)), None


def polished(middles):
    """One bright stripe runs down each rib, left of its middle, between dark flanks.
    The sprites have it so, and the dim base has nothing bright for steel to mirror."""
    def make(n, c, r):
        across = n.new("SeparateXYZ", {0: n.pos}).outputs["Y"]
        far = None
        for middle in middles:
            off = n.math("ABSOLUTE", n.math("SUBTRACT", across, middle - 2.3))
            far = off if far is None else n.math("MINIMUM", far, off)
        wave = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(1.0, 3, n.scaled((0.5, 0.5, 0.09))), 0.5), 2.2)
        far = n.math("ADD", far, wave)
        c = n.mix(n.ramp(far, 1.0, 3.0), c, rgb(0x0E0C0A))
        return n.mix(n.ramp(far, 1.4, 0.2), c, rgb(0xF0E4C8)), r, None
    return make


def torn(n, c, r):
    """The rough metal inside, where a part is cut through."""
    patch = n.noise(0.45, 5, None, 0.65, 0.8)
    c = n.mix(n.ramp(patch, 0.52, 0.36), c, rgb(0x3A322A))
    return n.mix(n.math("MULTIPLY", n.ramp(patch, 0.55, 0.7), 0.6), c, rgb(0xB8B4A2)), r, (patch, 0.25)


def model(name, tiles, tags, draw, cuts, size, middles, guesses):
    def build():
        inks = {ink: f"{name}.{ink}.{slot}" for ink, (slot, *_) in LOOK.items()}
        for ink, (_, color, rough, metal) in LOOK.items():
            inside = ink == "cut"
            material(inks[ink], color, rough, metal, custom=torn if inside else polished(middles) if ink == "rib" else stained, bevel=0 if inside else 0.2,
                     wear=None if ink in ("cut", "rib") else (tint(color, 0.35), 0.18), grime=None if inside else (tint(color, -0.7), 0.4), grime_size=1.6)
        parts = []
        # The cuts are a mesh of their own, so that they don't mark the seams outside.
        for part, make in ((name, draw), (name + "-cuts", cuts)):
            k = Canvas(part, tiles)
            plain = k.f
            k.f = lambda ids, ink, smooth=True, plain=plain: plain(ids, inks[ink], smooth)
            make(k)
            parts.append(k.object())
        bake(parts, size, occlusion=2.6, margin=8)
    return build, {"kind": "prop", "space": "ground", "status": "pilot", "covers": [f"37F{n}" for n in tags], "inferred": guesses}


def loose_post(k):
    post(k, 39.9)


def loose_cuts(k):
    section(20)(k)
    k.face([(0.05, 0.05, 39.95), (BACK - 0.05, 0.05, 39.95), (BACK - 0.05, WIDE - 0.05, 39.95), (0.05, WIDE - 0.05, 39.95)], (3, 5, 39), "cut")


MODELS = {
    "base-gate-frame": model("base-gate-frame", (1, 4), range(31, 39), frame, frame_cuts, 1024, (48 - 72 - MID, 48 - 22 + 6.35), ["the side at the wall", "the sides that face away from the camera of the sprites"]),
    "base-gate-post": model("base-gate-post", (1, 1), (35, 37), loose_post, loose_cuts, 512, (12 - MID,), ["the side at the wall", "the side that faces away from the camera of the sprites"]),
}
