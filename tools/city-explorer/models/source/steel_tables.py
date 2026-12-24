"""Steel work tables, plain and with a shelf. Each top fills its tile, so a row of
them reads as one counter. The brushed streaks only change across the tile, so
they run on from one table to the next. The rim has no bevel, which would light
up as a line at every joint."""

from garden_parts import *

USES = ["garden_parts.py", "item_parts.py"]
EDGE = 11.999


def brushed(n, c, r):
    y = split(n)[1]
    streak = lambda pitch, detail: n.new("TexNoise", {"W": n.math("MULTIPLY", y, pitch), "Detail": detail, "Roughness": .6}, noise_dimensions="1D").outputs[0]
    line = streak(1.1, 5.0)
    c = n.mix(n.ramp(streak(.2, 1.5), .3, .7), n.mix(1.0, c, (.4, .4, .42), "MULTIPLY"), c)
    c = n.mix(n.ramp(line, .3, .7), n.mix(1.0, c, (.88, .88, .89), "MULTIPLY"), c)
    return c, n.math("ADD", r, n.math("MULTIPLY", n.math("SUBTRACT", line, .5), .12)), (line, .012)


def square(r, z):
    return [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]


def top(m, z, e, sheet, dark):
    """A sheet folded down into a rim, with a flat underside set up inside it."""
    middle = (0, 0, z - .7)
    m.face(square(e, z), middle, sheet)
    rings = [square(e, z), square(e, z - 1.3), square(e - .7, z - 1.3)]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(4):
            j = (i + 1) % 4
            m.face([a[i], a[j], b[j], b[i]], middle, dark if k else sheet)
    lip, high = square(e - .7, z - 1.3), square(e - .7, z - .4)
    for i in range(4):
        j = (i + 1) % 4
        out = tuple(1.2 * (p + q) / 2 for p, q in zip(lip[i][:2], lip[j][:2]))
        m.face([lip[i], lip[j], high[j], high[i]], (*out, z - .8), dark)
    m.face(high, (0, 0, z), dark)


def frame(m, z, tube, dark, foot):
    for x in (-10, 10):
        for y in (-10, 10):
            m.turned([(.95, .75), (.95, z - 1.3)], tube, (x, y), 8)
            m.turned([(1.1, 0), (1.1, .2), (.45, .5), (.45, .8)], foot, (x, y), 8)
    for turn in range(0, 360, 90):
        m.xf = Matrix.Rotation(math.radians(turn), 4, "Z")
        # A folded rail between the legs, and a plate across the corner.
        m.loft([[(x, a, b) for a, b in ((9.95, z - 3), (10.4, z - 3), (10.4, z - .4), (9.95, z - .4))] for x in (-9.2, 9.2)], dark, caps=(False, False))
        m.loft([[(7.4, 9.7, k), (7.55, 9.85, k), (9.85, 7.55, k), (9.7, 7.4, k)] for k in (z - 2.8, z - .45)], dark)
    m.xf = Matrix()


def table(name, high, shelf=False):
    def build():
        sheet, tube, dark, foot = (f"{name}.{part}" for part in ("sheet.plate", "leg.plate", "rail.plate", "foot.dark"))
        material(sheet, 0x989A9C, .42, .75, bevel=0, custom=brushed)
        material(tube, 0x909294, .38, .8, bevel=0)
        material(dark, 0x666A6E, .5, .7, bevel=.06)
        material(foot, 0x303034, .7, bevel=.06)
        m = Garden(name)
        top(m, high, EDGE, sheet, dark)
        frame(m, high, tube, dark, foot)
        if shelf:
            top(m, 7.4, 10.4, sheet, dark)
            # A lip keeps things from rolling off the shelf.
            for turn in range(0, 360, 90):
                m.xf = Matrix.Rotation(math.radians(turn), 4, "Z")
                m.loft([[(x, a, b) for a, b in ((10.1, 7.3), (10.4, 7.3), (10.4, 7.95), (10.1, 7.95))] for x in (-10.1, 10.1)], tube)
            m.xf = Matrix()
        finish(m, 512, 3.0)
    return build


MODELS = {
    "steel-table": prop(table("steel-table", 10.8), "01F187 01F188 01F191 01F192 02F81 04F160 04F161 05F96 05F97 26F93 26F94".split(), inferred=["underside", "feet"]),
    "steel-shelf-table": prop(table("steel-shelf-table", 16, True), "01F189 01F190 04F158 04F159 06F139 06F140 10F186 10F187 11F114 50F64 50F70".split(), inferred=["underside", "feet"]),
}
