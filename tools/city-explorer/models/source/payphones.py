"""Hooded wall payphones on a checkered foot plate, in two looks.

Sprites 01F139, 03F100, 04F38, 06F73 and 50F27 in blue, and 07F79 in navy on a
pale green plate. The wall is behind -y and the handset faces +y."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

BACK, FRONT = -7.2, -3.55


def upright(spot):
    """Lays the axis of a turned shape along +y, from this spot."""
    x, y, z = spot
    return lambda p: (x + p[0], y + p[2] * TALL, z + p[1] / TALL)


def outline(w, foot, y, n=14):
    """A slab with a round top, seen from the front."""
    return [(w, y, foot), *((w * cos(i * pi / n), y, 14.9 + w * sin(i * pi / n) / TALL) for i in range(n + 1)), (-w, y, foot)]


def slot(k, ink, x, X, y, z, Z):
    """A dark opening, flat and just clear of what is behind it."""
    k.face([(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], ((x + X) / 2, -5, z), ink)


def shell(k, f, color):
    paint, steel, bead = f.paint("shell", color, 0.3), f.steel("face", 0xBCC0C6, 0.4, 0.25), f.steel("bead", 0xA6A6A6, 0.3, 0.85)
    k.loft([outline(w, 0, y) for w, y in ((4.4, BACK), (4.68, -7.08), (4.8, -6.8), (4.8, -3.95), (4.68, -3.7), (4.42, FRONT))], paint)
    # A steel bead runs round the front edge of the hood.
    k.tube(outline(4.55, 0.05, FRONT), 0.2, bead, 4)
    k.loft([outline(4.05, 0.9, -3.6), outline(3.95, 0.95, -3.4), outline(3.8, 1.05, -3.3)], steel)
    # The service panel at the back has three vents.
    k.block((-3, -7.35, 2), (3, -7.1, 12), f.paint("panel", 0x59829A, 0.4))
    for z in (3, 4, 5):
        slot(k, f.dark("slot", 0x26272B, 0.6), -2, 2, -7.42, z, z + 0.4)


def handset(k, f):
    chrome, black = f.chrome("chrome", 0xDBDFE7), f.dark("handset", 0x26272B, 0.4)
    # A chrome ring with a rolled lip round a dished, dark recess.
    with k.within(upright((0, -3.3, 13.4))):
        k.lathe([(3.8, 0), (3.85, 0.35), (3.7, 0.7), (3.4, 0.82), (3, 0.78), (2.85, 0.62)], chrome, sides=18, squash=(1, 1.35))
        k.lathe([(2.85, 0.62), (2.5, 0.12), (0, 0.06)], f.dark("recess", 0x4A4D52, 0.6), sides=18, squash=(1, 1.35))
    for z in (12.1, 14.7):
        # A curved clip holds each end, earpiece up.
        k.tube([(-0.75, -3.25, z - 0.12), (-0.75, -2.2, z - 0.05), (-0.35, -1.95, z), (0.35, -1.95, z), (0.75, -2.2, z - 0.05), (0.75, -3.25, z - 0.12)], 0.15, chrome, 4)
        with k.within(upright((0, -2.85, z))):
            k.lathe([(0, 0), (0.75, 0.04), (1.1, 0.18), (1.2, 0.4), (1.05, 0.8), (0.75, 1.05), (0, 1.15)], black, sides=8)
    k.tube([(0, -2, 11.7), (0, -1.6, 12.3), (0, -1.4, 13), (0, -1.4, 13.8), (0, -1.6, 14.5), (0, -2, 15.1)], [0.62, 0.56, 0.5, 0.5, 0.56, 0.62], black, 8)
    # The armored cord hangs in a stiff loop from the mouthpiece to a ferrule by the keypad.
    cord = []
    for i in range(13):
        t = i / 12
        cord.append((2.7 * t + 0.6 * sin(t * pi), -2.15 - 1.05 * t + 0.9 * sin(t * pi), 11.5 - 5 * t - 1.6 * sin(t * pi)))
    k.tube(cord, 0.3, f.steel("cord", 0x6E7378, 0.4, 0.8), 5)
    with k.within(upright((2.7, -3.4, 6.5))):
        k.lathe([(0.4, 0), (0.4, 0.35), (0.28, 0.5), (0, 0.5)], chrome, sides=6)


def controls(k, f):
    chrome, dark = f.chrome("chrome", 0xDBDFE7), f.dark("slot", 0x26272B, 0.6)
    # The display in a chrome bezel. The viewer makes a material called screen flicker.
    k.block((-3.4, -3.4, 8.2), (0.6, -3, 9.8), chrome)
    k.face([(-3.1, -2.9, 8.4), (0.3, -2.9, 8.4), (0.3, -2.9, 9.6), (-3.1, -2.9, 9.6)], (-1.4, -4, 9), f.new("screen.glow", 0x38AA9A, 0.4, glow=1.0, bevel=0))
    k.block((-3.4, -3.4, 3.9), (1.5, -3.05, 7.8), f.paint("keypad", 0x59829A, 0.4))
    key = f.paint("key", 0x758ECF, 0.35)
    for i in range(3):
        for j in range(4):
            x, z = -3 + i * 1.45, 4.2 + j * 0.87
            ring = lambda e, y: [(x + e, y, z + e / TALL), (x + 1.15 - e, y, z + e / TALL), (x + 1.15 - e, y, z + 0.65 - e / TALL), (x + e, y, z + 0.65 - e / TALL)]
            k.loft([ring(0, -3.06), ring(0.03, -2.84), ring(0.16, -2.73)], key)
    # A coin slot in a raised bezel, and a coin return with a flap.
    k.block((1.9, -3.4, 4.2), (3.4, -3.05, 5.8), chrome)
    k.block((2.3, -3.1, 4.35), (3, -2.9, 5.65), chrome)
    slot(k, dark, 2.5, 2.8, -2.87, 4.5, 5.5)
    k.block((-3.4, -3.4, 1.6), (3.4, -3.1, 3.3), chrome)
    k.block((0, -3.15, 1.8), (3.1, -2.95, 3.1), chrome)
    slot(k, dark, 0.2, 2.9, -2.93, 1.95, 3)
    k.block((0.25, -2.95, 2.75), (2.85, -2.7, 2.95), chrome)


def plate(k, f, light, dark):
    """A checkered foot plate with a raised steel rim."""
    k.board((-4.8, -3.7), (4.8, 7.3), (0, 0.75), f.steel("bead", 0xA6A6A6, 0.3, 0.85), corner=0.3, ease=0.2)
    tiles = f.glaze("light", light), f.glaze("dark", dark)
    for i in range(4):
        for j in range(5):
            x, y, e = -4.4 + i * 2.2, -3.4 + j * 2.06, 0.06
            k.face([(x + e, y + e, 0.8), (x + 2.2 - e, y + e, 0.8), (x + 2.2 - e, y + 2.06 - e, 0.8), (x + e, y + 2.06 - e, 0.8)], (x + 1, y + 1, 0), tiles[(i + j) % 2 == 0])


def payphone(name, color, light, dark):
    def build():
        k, f = Plan("payphone"), Finish(name, bevel=0.08)
        shell(k, f, color)
        handset(k, f)
        controls(k, f)
        plate(k, f, light, dark)
        k.done(512, occlusion=2.5, sharp=40, margin=4)
    return build


MODELS = {name: entry(payphone(name, *look), tags, "back", "top of the hood") for name, look, tags in (
    ("payphone", (0x456DCF, 0x4D8ADB, 0x2861D3), "01F139 03F100 04F38 06F73 50F27"),
    ("payphone-navy", (0x4D69A6, 0x9ABEA6, 0x758ECF), "07F79"),
)}
