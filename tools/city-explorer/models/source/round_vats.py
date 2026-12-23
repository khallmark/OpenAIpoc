"""Broad round vats, five Ground tiles across: the Hydro Farm's hold open water
and the sewage plant's lie under a grating. No map places the corner tile at the
far right, so that side is flat instead of round."""

from vat_parts import *

USES = ["vat_parts.py"]
MID, SIDES = 60, 40
# (radius, height, part) from the floor up, over the rim and down to the water.
WALL = [(59.4, 2, "wall"), (59.4, 3, "wall"), (58.4, 3.6, "wall"), (55.6, 9, "wall"), (52.8, 15, "wall"), (52.2, 16.8, "wall"),
        (52.1, 18.0, "rim"), (51.3, 18.7, "rim"), (48.6, 18.7, "rim"), (47.8, 18.1, "rim"), (47.4, None, "lining")]


def flat(p):
    x, y, z = p
    d = (2 * MID - x - y) * math.sqrt(0.5) - 50.6
    return (x + d * math.sqrt(0.5), y + d * math.sqrt(0.5), z) if d > 0 else p


def ring(r, z):
    return [flat((MID + r * cos((i + 0.5) * TAU / SIDES), MID + r * sin((i + 0.5) * TAU / SIDES), z)) for i in range(SIDES)]


def around(n):
    """The direction round the vat, for marks that run up and down the wall."""
    x = axes(n)
    size = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x[0], x[0]), n.math("MULTIPLY", x[1], x[1])))
    return n.math("DIVIDE", x[0], size), n.math("DIVIDE", x[1], size), x[2]


def streaks(n, scale, up=0.02):
    a, b, z = around(n)
    at = n.new("CombineXYZ", {0: n.math("MULTIPLY", a, scale), 1: n.math("MULTIPLY", b, scale), 2: n.math("MULTIPLY", z, up)}).outputs[0]
    return n.new("TexNoise", {"Vector": at, "Scale": 1.0, "Detail": 4}).outputs[0]


def polished(n, c, r):
    """Pale enamel with faint rings."""
    c = n.mix(n.ramp(streaks(n, 5), 0.35, 0.7), c, rgb(0xA9C6E2))
    band = n.noise(1.0, 2, n.scaled((0.01, 0.01, 0.9)))
    return c, r, (band, 0.12)


def plated(n, c, r):
    """Blue-gray steel under yellow paint that ran down before it dried."""
    s = streaks(n, 6)
    c = n.mix(n.ramp(s, 0.38, 0.66), c, rgb(0x5C5E72))
    edge = n.math("ADD", axes(n)[2], n.math("MULTIPLY", n.math("SUBTRACT", streaks(n, 11, 0), 0.5), 9))
    k = n.ramp(edge, high(14.6), high(15.0))
    return n.mix(k, c, rgb(0xDDBE3C)), n.math("SUBTRACT", r, n.math("MULTIPLY", k, 0.1)), (k, 0.12)


def ripples(light, amount):
    def pattern(n, c, r):
        # The middle tile of the water also stands in for the four beside it.
        wide, fine = everywhere(n, 0.7), everywhere(n, 2.6)
        c = n.mix(n.math("MULTIPLY", n.ramp(wide, 0.42, 0.66), amount), c, rgb(light))
        return c, r, (n.math("ADD", wide, n.math("MULTIPLY", fine, 0.35)), 0.55)
    return pattern


def vat(name, level, wall, rim, lining, water):
    m = Plan("vat", (5, 5))
    mats = dict(wall=wall, rim=rim, lining=lining)
    rows = [(ring(r, z if z is not None else level), mats[part]) for r, z, part in WALL]
    m.sheet([r for r, _ in rows], (MID, MID, 5), lambda k: rows[k + 1][1], wrap=True, test=(2, 3))
    # The ring keeps the wall's shade near the wall. Without it, the middle tile that
    # the maps repeat would look lighter than the rest.
    m.sheet([ring(47.4, level), ring(38, level)], (MID, MID, 0), water, wrap=True, smooth=False)
    m.face(ring(38, level), (MID, MID, 0), water)
    return m


def water():
    p = "round-vat-water"
    m = vat(p, 15.6,
            coat(f"{p}.wall.paint", 0xE4EDF3, 0.28, 0.05, pattern=polished),
            coat(f"{p}.rim.paint", 0xA9C4DC, 0.25, 0.3, edge=0xE4F0F6),
            coat(f"{p}.lining.dark", 0x2C4A6C, 0.4, 0.1),
            coat(f"{p}.water.visor", 0x2A6CB8, 0.12, 0.0, soot=0, bevel=0, pattern=ripples(0x2E7CA8, 0.5)))
    bake([m.object()], 1024, occlusion=6, margin=16)


def grate():
    p = "round-vat-grate"
    m = vat(p, 16.2,
            coat(f"{p}.plate", 0x747A84, 0.45, 0.5, pattern=plated),
            coat(f"{p}.rim.paint", 0xB08A34, 0.45, 0.1, tint=0x94652A, edge=0xE8CC58),
            coat(f"{p}.lining.dark", 0x4C4A40, 0.6, 0.1),
            coat(f"{p}.sewage.visor", 0x56809A, 0.12, 0.0, soot=0.2, bevel=0, pattern=ripples(0x8E9AA0, 0.7)))
    bar = coat(f"{p}.bar.dark", 0x15160F, 0.6, 0.2, bevel=0)
    # Flat bars run corner to corner of the tiles, straight across the camera's view.
    w, h = 0.55, math.sqrt(0.5)
    for turn in (1, -1):
        top = 18.3 if turn > 0 else 18.2
        for d in range(-42, 43, 6):
            reach = math.sqrt(48.4**2 - d * d)
            at = lambda s, o, z: flat((MID + (s * turn + o) * h, MID + (s - o * turn) * h, z))
            m.face([at(-reach, d - w, top), at(reach, d - w, top), at(reach, d + w, top), at(-reach, d + w, top)], at(0, d, 0), bar)
    bake([m.object()], 1024, occlusion=6, margin=16)


MODELS = {
    "round-vat-water": (water, prop(["18F171-177", "18F179-181", "18F185-194"], "far side, which is flat")),
    "round-vat-grate": (grate, prop(["19F115-137"], "far side, which is flat")),
}
