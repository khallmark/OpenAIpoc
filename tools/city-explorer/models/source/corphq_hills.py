"""Grass slopes of the Corporate HQ grounds: two tiles climb one storey.

Sprites 07F159 to 07F172. The surface is the one the maps already use: 2 to 12 steps in
the lower tile and 12 to 20 in the upper. The sprites end each storey in a strip of bare
earth, which the storey above covers from the front only. Here the grass runs through, also
over the two steps from one storey to the next.

A straight slope climbs towards +x. A corner climbs towards +x and +y and folds along its
diagonal, where the two slopes meet. The sprites light the grass: pale where it climbs
towards +x or -y of the map, dark where it climbs towards -x or +y."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The upper tile ends below 20, where the next storey begins.
LOWER, UPPER = (2, 12), (12, 19.99)
# Two greens in equal parts, a few blades of a third, and dry ones. They are a little darker
# and further apart than in the sprites, because the light on a prop lifts and evens them.
INKS = {"pale": (0x008E27, 0x859E46, 0x008E27, 0xBEA019), "dark": (0x1A5F00, 0x008328, 0x0E6740, 0x6B6F38)}


def turf(second, third, dry):
    def make(n, c, r):
        # Seen from above, so that the pattern runs on over a ledge.
        flat = n.new("VectorMath", {0: n.pos, 1: (1, 1, 0)}, operation="MULTIPLY").outputs[0]
        blades = n.noise(0.6, 2, flat, 0.6)
        c = n.mix(n.ramp(blades, 0.485, 0.515), c, rgb(second))
        for ink, spot, least in ((third, 17.0, 0.62), (dry, 41.0, 0.655)):
            away = n.new("VectorMath", {0: flat, 1: (spot, spot, spot)}, operation="ADD").outputs[0]
            c = n.mix(n.ramp(n.noise(0.9, 1, away), least, least + 0.03), c, rgb(ink))
        return c, r, (blades, 0.05)
    return make


def finishes(name, shades):
    f = Finish(name, bevel=0)
    grass = [f.new(f"grass-{shade}.suit", INKS[shade][0], 0.95, custom=turf(*INKS[shade][1:])) for shade in shades]
    return grass, f.new("earth.suit", 0x5F513E, 0.95, vary=(0x3C2E22, 0.7, 0.75), custom=soft(1.6, 0.05, 0.35))


def body(name, top, faces, foot, earth):
    """A block of earth under these faces. The edge listed as foot carries grass."""
    k, inside = Plan("hill"), (0, 0, 0.5)
    for ids, ink in faces:
        k.face([top[i] for i in ids], inside, ink)
    for i, p in enumerate(top):
        q = top[(i + 1) % 4]
        k.face([(*p[:2], 0), (*q[:2], 0), q, p], inside, foot if i == 3 and foot else earth)
    k.face([(*p[:2], 0) for p in top], (0, 0, 1), earth)
    # From afar a picture shrinks 16 times. A wide margin keeps its ground out of the edges,
    # which would draw a dark grid on the hill.
    k.done(512, occlusion=0.5, sharp=5, margin=32)


def straight(shade, half):
    def build(name):
        (grass,), earth = finishes(name, [shade])
        a, b = half
        body(name, [(-12, -12, a), (12, -12, b), (12, 12, b), (-12, 12, a)], [((0, 1, 2, 3), grass)], half is LOWER and grass, earth)
    return build


def corner(shades, half):
    def build(name):
        grass, earth = finishes(name, shades)
        a, b = half
        body(name, [(-12, -12, a), (12, -12, b), (12, 12, b), (-12, 12, b)], [((0, 1, 2), grass[0]), ((0, 2, 3), grass[-1])], None, earth)
    return build


MODELS = {name: entry(lambda make=make, name=name: make(name), tags, "hidden sides") for name, make, tags in (
    ("corphq-hill-pale-lower", straight("pale", LOWER), "07F161 07F169"),
    ("corphq-hill-pale-upper", straight("pale", UPPER), "07F162 07F170"),
    ("corphq-hill-dark-lower", straight("dark", LOWER), "07F160 07F165"),
    ("corphq-hill-dark-upper", straight("dark", UPPER), "07F159 07F166"),
    ("corphq-hill-fold-pale-dark-lower", corner(("pale", "dark"), LOWER), "07F171"),
    ("corphq-hill-fold-pale-dark-upper", corner(("pale", "dark"), UPPER), "07F172"),
    ("corphq-hill-fold-dark-pale-lower", corner(("dark", "pale"), LOWER), "07F164"),
    ("corphq-hill-fold-dark-pale-upper", corner(("dark", "pale"), UPPER), "07F163"),
    ("corphq-hill-fold-dark-lower", corner(("dark",), LOWER), "07F168"),
    ("corphq-hill-fold-dark-upper", corner(("dark",), UPPER), "07F167"),
)}
