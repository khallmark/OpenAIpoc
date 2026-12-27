"""The ramps and the sloping roof edge of the People Tubes.

A ramp climbs a storey over two tiles, so it has a lower and an upper half: sprites
35F21 and 35F22, 35F24 and 35F26, and 35F27. The edge of the flat station roof is a
lower half by itself: 35F41 and 35F44, of which the maps hold 420.

Every half climbs along x. People stand on it, so its top is the plane that the maps
already had: from 2 steps up, where the floor ends, to 12, and from there to 20. The
faces stop at the tile's border, where the next tile's begin, so they carry no bevel.

A ramp's deck lies off the middle, between a blue band 3 units wide and one of 5."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

HALF = 12
# The maps cut every object a hair below the next storey.
TOP = 19.99
# The floor's slab, whose dark edge shows where a run ends over a drop. The foot leans out
# by a hair, so that it covers that edge and the two never share a face.
SLAB, OUT = 2, 0.06


def line(n, value, lo, hi, soft=0.12):
    """1 between two values and 0 outside."""
    return n.math("MULTIPLY", n.ramp(value, lo - soft, lo + soft), n.math("SUBTRACT", 1.0, n.ramp(value, hi - soft, hi + soft)))


def mottle(n, c, dark, light, amount, size=1.0):
    """Blotches of two more shades. They are a unit or two wide, too small to show where a tile ends."""
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.62 / size, 2), 0.5, 0.6), amount), c, rgb(light))
    return n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.85 / size, 2), 0.55, 0.65), amount), c, rgb(dark))


def deck(wide, rim, shine, dark, light):
    """The way up between its two bands. wide: the side of the broad band."""
    def make(n, c, r):
        _, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
        # Distance from the edge with the broad band. Blender's y runs against the maps'.
        far = n.math("ADD", n.math("MULTIPLY", y, wide), HALF)
        c = mottle(n, c, dark, light, 0.65, 1.2)
        bands = n.math("SUBTRACT", 1.0, line(n, far, 5, 21))
        glint = n.math("MAXIMUM", line(n, far, 1, 3), line(n, far, 22, 23))
        blue = n.mix(n.math("MULTIPLY", glint, 0.75), rgb(rim), rgb(shine))
        blue = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.7, 2), 0.5, 0.62), 0.35), blue, rgb(shine))
        seam = n.math("MAXIMUM", line(n, far, 4.8, 5.1), line(n, far, 20.9, 21.2))
        c = n.mix(bands, c, blue)
        c = n.mix(n.math("MULTIPLY", seam, 0.45), c, rgb(0x2C3A58))
        return c, n.math("SUBTRACT", r, n.math("MULTIPLY", bands, 0.25)), (n.math("SUBTRACT", 1.0, seam), 0.08)
    return make


def panels(dark):
    """Upright panels, three to a tile, with a soft joint inside each."""
    def make(n, c, r):
        x, y, _ = n.new("SeparateXYZ", {0: n.pos}).outputs
        # A side runs along x and an end along y; the other of the two is 12 and does nothing.
        near = lambda v: n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", n.math("ADD", v, 48), 8)), 0.5)), 8)
        nx, ny, _ = n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs
        end = n.ramp(n.math("ABSOLUTE", nx), 0.4, 0.6)
        at = n.math("ADD", n.math("MULTIPLY", near(y), end), n.math("MULTIPLY", near(x), n.math("SUBTRACT", 1.0, end)))
        joint = n.math("SUBTRACT", 1.0, n.ramp(at, 0.1, 1.3))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(1.9, 3), 0.42, 0.7), 0.25), c, rgb(dark))
        return n.mix(n.math("MULTIPLY", joint, 0.5), c, rgb(dark)), r, (n.math("SUBTRACT", 1.0, joint), 0.12)
    return make


def grained(dark, light, amount, size=1.0):
    return lambda n, c, r: (mottle(n, c, dark, light, amount, size), r, None)


def half(k, foot, head, top, side, back, front):
    """Half a climb, or the whole of a low one. foot and head: heights at its ends."""
    e, inside = HALF, (0, 0, 1)
    low = [(-e, -e), (e, -e), (e, e), (-e, e)]
    high = lambda x: head if x > 0 else foot
    k.face([(x, y, high(x)) for x, y in low], inside, top)
    for (p, q), ink in zip(zip(low, low[1:] + low[:1]), (side, back, side, front)):
        if min(high(p[0]), high(q[0])) > SLAB:
            k.face([(*p, SLAB), (*q, SLAB), (*q, high(q[0])), (*p, high(p[0]))], inside, ink)
        elif p[0] != q[0]:
            # The side of a lower half runs out to nothing on the floor.
            u, v = (p, q) if p[0] > 0 else (q, p)
            k.face([(*u, SLAB), (*u, head), (*v, SLAB)], inside, ink)
        a, b = [[c + math.copysign(OUT, c) for c in s] for s in (p, q)]
        k.face([(*a, 0), (*b, 0), (*q, SLAB), (*p, SLAB)], inside, ink)


def ramp(name, upper, wide, deck_ink, cheek, end):
    def build():
        k, f = Plan("ramp"), Finish(name, bevel=0)
        color, rim, shine, dark, light = deck_ink
        top = f.paint("deck", color, 0.8, custom=deck(wide, rim, shine, dark, light))
        side = f.paint("side", cheek[0], 0.45, custom=panels(cheek[1]))
        back = side if end == cheek else f.paint("end", end[0], 0.45, custom=panels(end[1]))
        # Only seen when the lower half is shot away.
        front = f.paint("core", 0x4A4436, 0.85, custom=grained(0x1E130B, 0x6F6450, 0.9, 0.7)) if upper else side
        half(k, *((12, TOP) if upper else (SLAB, 12)), top, side, back, front)
        k.done(256, occlusion=2.0, margin=4)
    return build


def roof_edge():
    """Yellow sheeting that climbs to the flat roof. The roof lies a step below its crest."""
    k, f = Plan("roof"), Finish("tube-roof-edge", bevel=0)
    top = f.paint("sheet", 0xDC9C3E, 0.85, custom=grained(0xB87A2C, 0xE8C43C, 0.75, 1.9))
    side = f.paint("gable", 0xFFCB46, 0.85, custom=grained(0xEB9E3A, 0xFFF452, 0.8, 1.9))
    half(k, SLAB, 12, top, side, f.paint("crest", 0xB07A32, 0.85, custom=grained(0x7B572A, 0xC98A3A, 0.8, 1.9)), top)
    k.done(256, occlusion=2.0, margin=4)


# Deck, band, its glint, dark and light grain. The original lights the ramps that climb
# away from the camera to the right and leaves the others in the shade. The viewer shows a
# model's paint brighter than a sprite's, and its blue most, so these are darker than the art.
LIT = (0xD6B872, 0x3F72BC, 0x64A2D2, 0xC8A05C, 0xDAC268)
SHADED = (0x9C6A3A, 0x284C8A, 0x325A9C, 0x7C5426, 0xAE7C52)
NAVY, BLUE = (0x111C38, 0x080F2C), (0x4F7ED0, 0x3F66B4)

GUESS = ("the sides away from the map's camera",)
MODELS = {name: entry(ramp(name, upper, wide, ink, cheek, end), tags, *GUESS) for name, upper, wide, ink, cheek, end, tags in (
    ("tube-ramp-lit-lower", False, 1, LIT, NAVY, NAVY, "35F21"),
    ("tube-ramp-lit-upper", True, 1, LIT, NAVY, NAVY, "35F22"),
    ("tube-ramp-shaded-lower", False, -1, SHADED, BLUE, BLUE, "35F24"),
    ("tube-ramp-shaded-upper", True, -1, SHADED, BLUE, BLUE, "35F26"),
    # It climbs away from the camera, on from 35F28, whose bands lie the other way round.
    ("tube-ramp-far-upper", True, 1, SHADED, NAVY, BLUE, "35F27"),
)}
MODELS["tube-roof-edge"] = entry(roof_edge, "35F41 35F44", *GUESS)
