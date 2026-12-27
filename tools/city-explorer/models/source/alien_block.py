"""Blocks, walls and corners of the alien corridors: tilesets 44, 46 and 47.

The maps cut the corridors out of solid flesh. A block shows purple flesh where a floor
or the next block cuts it, and green skin where it borders a corridor. The sprites paint
a cut across y purple and one across x nearly black, and the plain blocks (39F1) next to
these keep that paint, so it is the material here too. The light of the viewer lifts dark
sprite paint but not a model's, so the cuts are a little brighter than their sprites.

The skin is hollow between two floors. All tiles share one curve for that, waist(), so
the end of a round corner lies on the notch of the block it meets, in every storey.

Heights are in steps from the storey's own zero, because the storeys stack without a gap."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

TOP = 19.98
# How far the skin lies behind the edge of the floor, by height. Read from the outlines.
WAIST = ((0, 0), (1, 0.6), (2, 1.5), (4, 3.1), (6, 4), (9, 4.7), (11, 5), (13, 4.7), (15, 3.8), (17, 2.6), (19, 1), (TOP, 0))
LEVELS = (0, 1.5, 3.5, 6.5, 11, 14.5, 17.5, TOP)
# A round corner starts and ends with a short step, so its light runs on over the joint.
ARC = (0, 0.04, 0.18, 0.34, 0.5, 0.66, 0.82, 0.96, 1)


def waist(z):
    a, b = next((p, q) for p, q in zip(WAIST, WAIST[1:]) if z <= q[0])
    return lerp(a[1], b[1], (z - a[0]) / (b[0] - a[0]))


# ------------------------------------------------------------------ paint


def place(n):
    """Place on the tile from its middle, y as on the maps, and height in steps."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    return x, n.math("MULTIPLY", y, -1), n.math("DIVIDE", z, TALL)


def inner(n):
    """1 on the tile and 0 at its sides, so that no stain ends at a joint."""
    x, y, _ = place(n)
    return n.math("SUBTRACT", 1.0, n.ramp(n.math("MAXIMUM", n.math("ABSOLUTE", x), n.math("ABSOLUTE", y)), 8, 11.6))


def flesh(stain, streak, much):
    def make(n, c, r):
        blot = n.math("MULTIPLY", n.ramp(n.noise(0.3, 3, n.scaled((1, 1.7, 1.2))), 0.52, 0.68), inner(n))
        line = n.ramp(n.noise(1.0, 3, n.scaled((0.9, 0.9, 0.4)), distort=0.8), 0.52, 0.64)
        fine = n.noise(1.7, 3)
        c = n.mix(n.math("MULTIPLY", blot, 0.7), c, rgb(stain))
        c = n.mix(n.math("MULTIPLY", line, much), c, rgb(streak))
        c = n.mix(n.math("MULTIPLY", n.ramp(fine, 0.5, 0.66), 0.45), c, rgb(stain))
        return c, r, (fine, 0.05)
    return make


def skin(pale=None, rough=None, shade=None, light=0xD8D4B8):
    """Grainy green skin. pale, rough and shade give where it is bleached, scabby and dark."""
    def make(n, c, r):
        grain, coarse = n.noise(1.5, 3), n.noise(0.55, 3)
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.5, 0.64), 0.85), c, rgb(0xA3A068))
        c = n.mix(n.math("MULTIPLY", n.ramp(grain, 0.5, 0.36), 0.85), c, rgb(0x4A5024))
        c = n.mix(n.math("MULTIPLY", n.ramp(coarse, 0.5, 0.65), 0.45), c, rgb(0x5F6A2C))
        at = place(n)
        if shade:
            c = n.mix(shade(n, *at), c, rgb(0x2E3019))
        if pale:
            edge = n.math("ADD", pale(n, *at), n.math("MULTIPLY", n.math("SUBTRACT", grain, 0.5), 0.9))
            much = n.math("MULTIPLY", n.ramp(edge, 0.15, 1.0), 0.75)
            c = n.mix(much, c, rgb(light))
        if rough:
            scab = n.math("MULTIPLY", n.ramp(n.noise(0.7, 4, rough=0.75), 0.5, 0.62), rough(n, *at))
            c = n.mix(n.math("MULTIPLY", scab, 0.7), c, rgb(0xC9BB8E))
        return c, r, (grain, 0.22)
    return make


def low(top, soft=5.0):
    """1 at the floor and 0 above a height."""
    return lambda n, x, y, z: n.math("SUBTRACT", 1.0, n.ramp(z, top - soft, top))


def blaze(n, x, y, z):
    """The bleached foot of a round corner, on the side that lies toward y."""
    side = n.math("DIVIDE", n.math("ADD", n.math("SUBTRACT", x, y), 9), 19)
    far = n.math("SQRT", n.math("ADD", n.math("POWER", side, 2), n.math("POWER", n.math("DIVIDE", z, 11), 2)))
    return n.math("SUBTRACT", 1.0, n.ramp(far, 0.2, 1.1))


class Hide(Finish):
    def __init__(self, model):
        super().__init__(model, bevel=0)
        self.top = self.new("cut.hide", 0x5A2C4A, 0.95, custom=flesh(0x462034, 0x653655, 0.35))
        self.y = self.new("cut-y.hide", 0x4C2434, 0.95, custom=flesh(0x3A1620, 0x5D2E4B, 0.8))
        self.x = self.new("cut-x.hide", 0x150E0E, 0.95, custom=flesh(0x060303, 0x421C1F, 0.7))

    def skin(self, name="skin", color=0x757C3C, **more):
        return self.new(f"{name}.hide", color, 0.72, custom=skin(**more))


# ------------------------------------------------------------------ shape


def tidy(points):
    """Without the points that fall together where the skin has no depth."""
    out = []
    for p in points:
        if not out or max(abs(a - b) for a, b in zip(p, out[-1])) > 1e-3:
            out.append(p)
    while len(out) > 1 and max(abs(a - b) for a, b in zip(out[0], out[-1])) < 1e-3:
        out.pop()
    return out


def body(k, outline, top, levels=LEVELS, foot=None):
    """A body from outline(z), a list of (x, y, ink of the side to the next point). The
    foot is left out where the maps always put a block or the ground below."""
    held = lambda v: max(-E, min(E, v - 12))
    rows = [[(held(x), held(y), z, ink) for x, y, ink in outline(z)] for z in levels]
    with k.part():
        for a, b in zip(rows, rows[1:]):
            mid = _mid([p[:3] for p in a + b])
            for j, (p, q) in enumerate(zip(a, a[1:] + a[:1])):
                s, t = b[j], b[(j + 1) % len(b)]
                ring = tidy([p[:3], q[:3], t[:3], s[:3]])
                if len(ring) > 2:
                    k.face(ring, mid, p[3])
    for row, ink, way in ((rows[-1], top, -1), (rows[0], foot, 1)):
        if ink:
            ring = tidy([p[:3] for p in row])
            k.face(ring, (*_mid(ring)[:2], row[0][2] + way), ink)


def _mid(points):
    return [sum(p[i] for p in points) / len(points) for i in range(3)]


def notched(f, ink):
    """A block with one hollow edge, a quarter circle that runs on into the round corners on
    both sides of it. The sprite hints at more on its outline, but there the maps always put
    flat blocks, and a hollow would open a crack between the two."""
    def outline(z):
        r = waist(z)
        steps = (0, 0.08, 0.36, 0.64, 0.92, 1)
        edge = [(24 - r * sin(t * pi / 2), 24 - r * cos(t * pi / 2), ink if t < 1 else f.y) for t in steps]
        return [(0, 0, f.y), (24, 0, f.x), *edge, (0, 24, f.x)]
    return outline


def quarter(f, ink, ends=(1, 1), square=2, corner=(0, 0)):
    """A round corner about one corner of the tile. ends tells how hollow it is where it
    meets the tile's x side and its y side."""
    def outline(z):
        out = []
        for i, t in enumerate(ARC):
            a = t * pi / 2
            part = lerp(ends[0], ends[1], smoothstep(0.1, 0.9, t))
            c, s = (abs(v) ** (2 / square) for v in (cos(a), sin(a)))
            r = 1 - waist(z) * part / 24
            out.append((24 * c * r, 24 * s * r, ink if i < len(ARC) - 1 else f.x))
        out.append((0, 0, f.y))
        return out if corner == (0, 0) else [(24 - x, 24 - y, m) for x, y, m in out]
    return outline


def straight(f, ink, along):
    """A wall with skin on both sides, hollow on both. along: the way it runs."""
    def outline(z):
        w = waist(z)
        if along == "x":
            return [(0, w, ink), (24, w, f.x), (24, 24 - w, ink), (0, 24 - w, f.x)]
        return [(w, 0, f.y), (24 - w, 0, ink), (24 - w, 24, f.y), (w, 24, ink)]
    return outline


def simple(name, make, size=512, foot=False):
    def build():
        k, f = Plan("block"), Hide(name)
        outline = make(f)
        body(k, outline, f.top, foot=f.y if foot else None)
        k.done(size, occlusion=2.0, margin=6)
    return build


def overhang():
    """A round corner that spreads until it fills the tile at the ceiling."""
    k, f = Plan("block"), Hide("alien-block-overhang")
    under = f.skin("under", 0x4C5124, pale=lambda n, x, y, z: n.math("MULTIPLY", low(3.5, 3)(n, x, y, z), 0.55), light=0x8C9150, shade=lambda n, x, y, z: n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(z, 1.5, 5), n.math("SUBTRACT", 1.0, n.ramp(n.math("SUBTRACT", x, y), 13, 23))), 0.6))
    # How far the body reaches along the sides of the tile, by height.
    side = ((0, 0), (1.5, 5), (3, 8.5), (5, 12), (8, 16.2), (11, 19), (15, 21.4), (TOP, 24))

    def outline(z):
        a, b = next((p, q) for p, q in zip(side, side[1:]) if z <= q[0])
        s = lerp(a[1], b[1], (z - a[0]) / (b[0] - a[0]))
        far, first = math.hypot(24, s), math.atan2(s, 24)
        turn = [lerp(first, pi / 2 - first, t) for t in ARC]
        return [(0, 0, f.y), (24, 0, under), *[(far * cos(a), far * sin(a), under) for a in turn[:-1]], (s, 24, f.y), (0, 24, f.x)]
    body(k, outline, f.top, levels=[z for z, _ in side], foot=under)
    k.done(512, occlusion=2.0, margin=6)


def wedge():
    """Half a block behind a slanting wall. The skin folds over its upper edge."""
    k, f = Plan("block"), Hide("alien-block-wedge")
    hide = f.skin()
    body(k, lambda z: [(0, 0, f.y), (24, 0, f.x), (24, 24, hide)], None, levels=(0, TOP), foot=f.y)
    rim = [(24 * sin(t * pi / 16), 24 - 24 * cos(t * pi / 16)) for t in range(9)]
    at = lambda p: (max(-E, min(E, p[0] - 12)), max(-E, min(E, p[1] - 12)), TOP)
    with k.part():
        k.face([at(p) for p in rim], (0, 0, 0), hide)
        k.face([at(p) for p in [*rim, (24, 0)]], (0, 0, 0), f.top)
    k.done(256, occlusion=2.0, margin=4)


# ------------------------------------------------------------------- spur


def spur():
    """The flank of the ribbed stairs: a fold that starts at the wall and runs out over
    the floor in a quarter circle. Its back lies against the stairs in the next tile."""
    k, f = Plan("spur"), Finish("alien-stair-spur", bevel=0)

    def folds(n, c, r):
        x, y, z = place(n)
        far = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("ADD", x, 12), 2), n.math("POWER", n.math("SUBTRACT", y, 12), 2)))
        wave = n.math("SINE", n.math("ADD", n.math("MULTIPLY", far, 1.25), n.math("MULTIPLY", n.noise(0.3, 2), 9)))
        c = n.mix(n.math("MULTIPLY", n.ramp(wave, 0.1, 0.9), 0.35), c, rgb(0xA9A283))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.3, 3), 0.5, 0.7), 0.5), c, rgb(0x5C6233))
        dark = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(z, 3, 7)), n.math("SUBTRACT", 1.0, n.ramp(y, 5, 9.5)))
        return n.mix(n.math("MULTIPLY", dark, 0.85), c, rgb(0x3A3B1F)), r, (wave, 0.25)
    hide = f.new("skin.hide", 0x676A37, 0.6, custom=folds)
    far = (0, 2, 4.5, 7.5, 11, 15, 19, 22, 23.6)
    # Height above the floor along the stairs, and along the wall.
    fin, foot = (17.6, 15.2, 12.6, 10.3, 8, 6, 4.4, 2.6, 0.2), (17.6, 13, 7.6, 5, 3.4, 2.2, 1.2, 0.5, 0.1)
    rows = []
    for i in range(9):
        a = i / 8 * pi / 2
        t = smoothstep(0, 0.75, i / 8)
        rows.append([(min(E, r * cos(a) - 12 + 0.001), max(-E, 12 - r * sin(a) - 0.001), lerp(p, q, t)) for r, p, q in zip(far, fin, foot)])
    with k.part():
        for a, b in zip(rows, rows[1:]):
            for j in range(len(far) - 1):
                ring = tidy([a[j], a[j + 1], b[j + 1], b[j]])
                k.face(ring, (*_mid(ring)[:2], -9), hide)
    # The two sides that stand against the stairs and the wall.
    for row, inside in ((rows[0], (0, 0, 2)), (rows[-1], (0, 12, 2))):
        for p, q in zip(row, row[1:]):
            k.face([p, q, (*q[:2], 0), (*p[:2], 0)], inside, hide)
    for a, b in zip(rows, rows[1:]):
        k.face([a[-1], b[-1], (*b[-1][:2], 0), (*a[-1][:2], 0)], (-12, 12, 0), hide)
    k.done(256, occlusion=2.0, margin=4)


toward_x = lambda n, x, y, z: n.ramp(n.math("SUBTRACT", x, y), -4, 8)
toward_y = lambda n, x, y, z: n.ramp(n.math("SUBTRACT", y, x), -10, 4)
scabs = lambda n, x, y, z: n.math("SUBTRACT", 1.0, n.math("MULTIPLY", n.ramp(z, 4, 15), 0.65))
under_ledge = lambda n, x, y, z: n.math("MULTIPLY", n.ramp(z, 8.5, 12.5), 0.6)
front_shade = lambda n, x, y, z: n.math("MULTIPLY", n.math("MULTIPLY", n.ramp(z, 11, 16), n.ramp(n.math("SUBTRACT", x, y), 6, 16)), 0.55)
dim_side = lambda n, x, y, z: n.math("MULTIPLY", n.ramp(n.math("SUBTRACT", x, y), -2, 14), 0.35)

HIDDEN = "sides that face away from the original camera"
MODELS = {
    "alien-block-notched": entry(simple("alien-block-notched", lambda f: notched(f, f.skin(pale=low(9, 7)))), "47F12", HIDDEN),
    "alien-block-round-pale": entry(simple("alien-block-round-pale", lambda f: quarter(f, f.skin(pale=blaze, shade=front_shade))), "47F28", HIDDEN),
    "alien-block-round-scabby": entry(simple("alien-block-round-scabby", lambda f: quarter(f, f.skin(rough=scabs), ends=(1, 0))), "47F22", HIDDEN),
    "alien-block-round-worn": entry(simple("alien-block-round-worn", lambda f: quarter(f, f.skin(pale=blaze, rough=toward_x), ends=(0, 1))), "47F23", HIDDEN),
    "alien-block-round-plain": entry(simple("alien-block-round-plain", lambda f: quarter(f, f.skin(shade=dim_side), ends=(0, 0), square=3)), "47F15", HIDDEN),
    "alien-block-wall-pale": entry(simple("alien-block-wall-pale", lambda f: straight(f, f.skin(pale=low(10, 9), light=0xBDB99C), "x")), "47F4", HIDDEN),
    "alien-block-wall-dim": entry(simple("alien-block-wall-dim", lambda f: straight(f, f.skin(shade=under_ledge), "y")), "47F7", HIDDEN),
    "alien-block-round-cut": entry(simple("alien-block-round-cut", lambda f: quarter(f, f.skin(), corner=(24, 24)), foot=True), "47F13", "the round side"),
    "alien-block-overhang": entry(overhang, "44F48 47F48", HIDDEN),
    "alien-block-wedge": entry(wedge, "44F26", "the slanting wall, which the sprite shows from its edge"),
    "alien-stair-spur": entry(spur, "46F168", HIDDEN),
}
