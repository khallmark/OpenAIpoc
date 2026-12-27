"""The fan shafts of the Power Station: one storey of the shaft with its fan, and its lid.

Sprites 32F113 to 32F137 show a storey cut open at the top, on five by five Ground tiles,
and 32F186 to 32F210 the lid on the same tiles. The maps stack four or five storeys, so
one ends where the next begins and a fan is only seen in the uppermost.

The middle is at 0, 0. Sizes were read from the outlines of the sprites: the lips have a
radius of 59 and the waist one of 55, and white panels fill bays of 18 degrees."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# The last step below the next storey, where the maps cut every object.
TOP = 19.98
# The bottom of the shaft lies on the deck, whose floor is two steps thick.
PIT = 2.3
BAYS, BAY = 20, TAU / 20


# Distance from the axis, half the width there, and how far the blade's edges rise and fall.
BLADE = [(7.5, 3.4, 1.5), (13, 8, 2), (24, 14.5, 2.1), (36, 19.6, 2), (43.5, 20.6, 1.9), (47.5, 16.5, 1.6), (49.5, 9, 1.2)]


def smooth(table, x):
    """A Catmull-Rom curve through the rows of a table, by their first number."""
    last = len(table) - 1
    i = max(1, next((k for k, row in enumerate(table) if row[0] >= x), last))
    a, b, c, d = (table[max(0, min(last, k))] for k in (i - 2, i - 1, i, i + 1))
    t = max(0, min(1, (x - b[0]) / (c[0] - b[0])))
    return [x] + [q + t / 2 * (r - p + t * (2 * p - 5 * q + 4 * r - s + t * (3 * q - p - 3 * r + s))) for p, q, r, s in list(zip(a, b, c, d))[1:]]


def polar(n):
    """Distance from the axis, angle around it, and height in map steps."""
    x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
    far = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", x, x), n.math("MULTIPLY", y, y)))
    return far, n.math("ARCTAN2", y, x), n.math("DIVIDE", z, TALL)


def every(n, angle, step, shift=0.0):
    """Angle to the nearest of the lines that repeat every step, never negative."""
    at = n.math("FRACT", n.math("ADD", n.math("DIVIDE", n.math("ADD", angle, shift), step), 100.5))
    return n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", at, 0.5)), step)


def line(n, distance, half, soft=0.35):
    """1 on a line and 0 beside it."""
    return n.math("SUBTRACT", 1.0, n.ramp(distance, half, half + soft))


def either(n, *masks):
    out = masks[0]
    for mask in masks[1:]:
        out = n.math("MAXIMUM", out, mask)
    return out


def band(n, value, lo, hi, soft=0.25):
    """1 between two values."""
    return n.math("MULTIPLY", n.ramp(value, lo - soft, lo), n.math("SUBTRACT", 1.0, n.ramp(value, hi, hi + soft)))


def panels(n, c, r):
    """White panels between dark joints, stained below the lip and above the foot."""
    far, angle, z = polar(n)
    joints = either(n, line(n, n.math("MULTIPLY", every(n, angle, BAY), far), 0.42), line(n, n.math("MULTIPLY", n.math("ABSOLUTE", n.math("SUBTRACT", z, 10.4)), TALL), 0.42))
    ends = n.math("ADD", n.ramp(z, 14.5, 19), n.math("SUBTRACT", 1.0, n.ramp(z, 0.8, 4.5)))
    stain = n.math("MULTIPLY", n.math("MULTIPLY", ends, n.ramp(n.noise(0.35, 4), 0.42, 0.66)), 0.7)
    c = n.mix(stain, c, rgb(0x857D7A))
    c = n.mix(joints, c, rgb(0x1E1D20))
    return c, n.math("ADD", r, n.math("MULTIPLY", stain, 0.25)), (n.math("SUBTRACT", 1.0, joints), 0.35)


def shell(n, c, r):
    """The lid's domed shell: four dark ribs, short slots between them, a darker hem."""
    far, angle, z = polar(n)
    side = n.math("MULTIPLY", every(n, angle, TAU / 4), far)
    ribs = n.math("MULTIPLY", line(n, side, 1.15), band(n, far, 40.5, 55.2))
    shine = n.math("MULTIPLY", band(n, side, 1.5, 2.3), band(n, far, 40.5, 55.2))
    # Slots stand in the middle third of every quarter.
    middle = n.math("SUBTRACT", 1.0, n.ramp(every(n, angle, TAU / 4, TAU / 8), 0.36, 0.38))
    slots = n.math("MULTIPLY", n.math("MULTIPLY", line(n, n.math("MULTIPLY", every(n, angle, TAU / 80, TAU / 160), far), 0.5), band(n, far, 48.6, 51.6)), middle)
    c = n.mix(n.math("MULTIPLY", n.ramp(far, 51, 55.5), 0.9), c, rgb(0x71666A))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.09, 3), 0.4, 0.7), 0.25), c, rgb(0x9FA3A2))
    c = n.mix(n.math("MULTIPLY", shine, 0.6), c, rgb(0xEDEDED))
    dark = either(n, ribs, slots)
    # A groove in the relief would ring them with sparks, so they are only paint.
    return n.mix(dark, c, rgb(0x141416)), n.math("ADD", r, n.math("MULTIPLY", dark, 0.3)), None


def skirt(n, c, r):
    """Steel teeth around the foot."""
    far, angle, z = polar(n)
    teeth = n.math("MULTIPLY", line(n, n.math("MULTIPLY", every(n, angle, TAU / 90), far), 0.75, 0.5), n.math("SUBTRACT", 1.0, n.ramp(z, 1.7, 2.6)))
    return n.mix(teeth, c, rgb(0x18181A)), n.math("ADD", r, n.math("MULTIPLY", teeth, 0.3)), None


def target(n, c, r):
    """The cap's rings: navy, white, red and white, each in a black outline and cut in four."""
    far, angle, z = polar(n)
    cuts = n.math("MULTIPLY", line(n, n.math("MULTIPLY", every(n, angle, TAU / 4), far), 0.95), either(n, band(n, far, 12, 16.4), band(n, far, 23.2, 34)))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.12, 3), 0.4, 0.7), 0.2), c, rgb(0x9FA3A2))
    c = n.mix(band(n, far, 17.4, 21.8), c, rgb(0xCB170A))
    c = n.mix(n.math("SUBTRACT", 1.0, n.ramp(far, 10.8, 11.05)), c, rgb(0x0F1B50))
    black = either(n, band(n, far, 11, 12.1), band(n, far, 16.2, 17.4), band(n, far, 21.8, 23.2), cuts)
    return n.mix(black, c, rgb(0x121214)), n.math("ADD", r, n.math("MULTIPLY", black, 0.3)), None


def storey():
    k, f = Plan("shaft"), Finish("power-fan-storey", bevel=0)
    panel = f.paint("panel", 0xEDEDEB, 0.34, custom=panels)
    lip = f.paint("lip", 0xB4B2AA, 0.38, vary=(0x9A9790, 0.2, 0.4))
    k.lathe([(59, 0), (57.3, 2.4), (55.7, 6), (55.2, 10), (55.7, 14), (57.3, 17.2), (58.6, 18.5)], panel, sides=60)
    k.lathe([(58.6, 18.5), (59.3, 18.8), (59.4, 19.6), (59, TOP), (55.6, TOP), (55, 19.5), (54.8, 18.9)], lip, sides=60)
    k.lathe([(54.8, 18.9), (52.7, 15.6), (51.8, 10.4), (52.6, 5.2), (53.6, PIT)], panel, sides=60)
    pit = f.dark("pit", 0x1B1B1E, 0.7, vary=(0x2A2A2E, 0.12, 0.5))
    k.lathe([(53.6, PIT), (9.5, PIT)], pit, sides=60)
    housing = f.dark("housing", 0x3A3A3E, 0.5)
    k.lathe([(9.5, PIT), (8.2, 3.6), (7.4, 6), (7.6, 9), (8.7, 10.2)], housing, sides=24)

    rotor = Plan("spin")
    dome = f.paint("hub", 0xF0F0EE, 0.25)
    rotor.lathe([(8.7, 10.2), (8.7, 13), (8.1, 14.6), (6.4, 16.1), (3.9, 17), (0, 17.3)], dome, sides=24)

    # Four broad blades from 9 to 49. The edge that leads round to +y stands higher.
    blade = f.steel("blade", 0xA9A9A7, 0.42, 0.35, vary=(0x8B938A, 0.08, 0.5))
    under = f.steel("under", 0x6F6863, 0.5, 0.35)
    for turn in range(4):
        with rotor.at((0, 0, 0), turn * 90):
            rings = []
            for step in range(15):
                far, half, tilt = smooth(BLADE, 7.5 + 42 * step / 14)
                thick = 0.95 - 0.012 * far
                # The root leans out of the hub, and the tip is round.
                spot = lambda v, lift: (far - 1.2 * abs(v) * min(1, (49.5 - far) / 8), v * half, 12.2 + v * tilt + (1 - v * v) * 0.35 + lift)
                sides = [i / 3 for i in range(-3, 4)]
                rings.append([spot(v, thick * (1 - v * v) ** 0.5) for v in sides] + [spot(v, -thick * (1 - v * v) ** 0.5) for v in sides[-2:0:-1]])
            rotor.loft(rings, lambda i, side: blade if side < 6 else under)
    # The viewer turns a node called spin about the way it faces (Blender -Y).
    shaft, turning = k.mesh.object(), rotor.mesh.object()
    up = Matrix.Translation((0, 0, 12.2 * TALL)) @ Matrix.Rotation(math.radians(-90), 4, "X")
    turning.data.transform(up.inverted())
    turning.matrix_world = up
    for ob in (shaft, turning):
        ob.data.set_sharp_from_angle(angle=math.radians(38))
    bpy.context.view_layer.update()
    # The lamp on the hub has no picture, so the bake does not finish its material.
    light = material("power-fan-storey.beacon.glow", 0x4C86F2, glow=0.9).name
    bake([shaft, turning], 1024, occlusion=9.0, margin=8)
    publish(bpy.data.materials[light], PAINT[light], {})
    lamp = Plan("lamp")
    s, c = 2.3, .35
    ring = lambda z, e: [(x, y, z) for x, y in rect((-s + e, -s + e), (s - e, s - e), c)]
    lamp.loft([ring(17, 0), ring(19.1, 0), ring(19.4, c)], light)
    lamp.mesh.object()


def lid():
    k, f = Plan("lid"), Finish("power-fan-lid", bevel=0)
    foot = f.steel("foot", 0x9C9698, 0.36, 0.5, custom=skirt)
    skin = f.steel("shell", 0xD2D3D2, 0.3, 0.3, custom=shell)
    rim = f.steel("rim", 0x8C8688, 0.28, 0.6)
    neck = f.dark("neck", 0x232224, 0.5)
    cap = f.paint("cap", 0xD6D6D4, 0.55, custom=target)
    k.lathe([(59, 0), (59.3, 1.2), (58.8, 2.9), (57.4, 4.4)], foot, sides=60)
    k.lathe([(57.4, 4.4), (55.8, 6.2), (52.6, 8.5), (47.5, 11), (41.5, 13.2), (36, 14.5)], skin, sides=60)
    k.lathe([(36, 14.5), (34.2, 14.9), (33.8, 16), (35.4, 16.9)], neck, sides=60)
    k.lathe([(35.4, 16.9), (37.6, 17.4), (38.3, 18.3), (38.1, 19.3), (37.2, TOP), (35.6, TOP), (34.9, 19.6), (34.6, 19.2)], rim, sides=60)
    k.lathe([(34.6, 19.2), (22.6, 19.35), (0, 19.45)], cap, sides=60)
    k.done(1024, occlusion=6.0, margin=8)


MODELS = {
    "power-fan-storey": entry(storey, "32F113-137", "blades and wall below the cut", "foot of the hub"),
    "power-fan-lid": entry(lid, "32F186-210", "far side"),
}
