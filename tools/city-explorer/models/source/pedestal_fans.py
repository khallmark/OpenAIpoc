"""Fans on a pole with five castors: the cream one of the hospital, the offices
and the appliance store, and the studio's broader one in chrome.

Sprites 03F234 to 03F237, 06F143 to 06F146, 50F223 and 50F224. A fan stands on
z = 0 about the origin and blows toward +y, its head tipped up. The hub and its
four blades are a node called spin, which the Ground viewer turns about its
origin and the way it faces; native battles draw it standing still."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

TIP, HUB = 9, 2.6


def head(k, pivot, size):
    """Scales the head about its pivot and tips its nose up."""
    co, si = cos(math.radians(TIP)), sin(math.radians(TIP))
    return k.within(lambda p: (p[0] * size, (p[1] * co - p[2] * TALL * si) * size, pivot + (p[2] * co + p[1] * si / TALL) * size))


def ahead(k):
    """What is drawn about z now lies about the line ahead. Heights along it are y / TALL."""
    return k.within(lambda p: (p[0], p[2] * TALL, p[1] / TALL))


def turned(k, profile, ink, sides):
    with ahead(k):
        k.lathe([(r, y / TALL) for r, y in profile], ink, sides=sides)


def stand(k, f, body, wide, low, top):
    dark, band = f.dark("castor", 0x1E1D1F, 0.5), f.dark("band", 0x5C5C5E, 0.5)
    with k.at((0, 0, 0), 0, (wide, wide, low)):
        for i in range(5):
            with k.at((0, 0), i * 72 + 18):
                k.tube([(.4, 0, 1.7), (3.2, 0, 1.6), (5.2, 0, 1.15), (5.9, 0, .75)], [.55, .47, .4, .36], body, 6)
                # A castor: a fork round a small wheel.
                k.block((5.5, -.35, .5), (6.2, .35, .8), dark)
                k.tube([(5.85, -.28, .28), (5.85, .28, .28)], .45, dark, 6)
        k.lathe([(0, 1.1), (1.1, 1.1), (1.1, 1.9), (.6, 2.3), (.48, 2.5), (.48, 7.2)], body, sides=8)
        k.lathe([(.48, 7.2), (.75, 7.3), (.75, 8), (.33, 8.1)], band, sides=8)
        # The height lock on the collar.
        k.tube([(.7, 0, 7.65), (1.3, 0, 7.65)], [.15, .3], dark, 6)
    k.lathe([(.33, 8.1 * low), (.33, top)], body, sides=8)


def fan(name, body, blades, wide=1, low=1, pivot=14):
    def build():
        k, f = Plan(name), Finish(name, bevel=.06)
        shell = body(f)
        dark, wire, badge = f.dark("motor", 0x1C1B1E, 0.45), f.dark("back", 0x2B2B2E, 0.5), f.paint("badge", 0xC0445A, 0.3)
        stand(k, f, shell, wide, low, pivot - 1.5 * wide)
        with head(k, pivot, wide):
            # The pole ends in a clamp behind the guard, tightened by a tilt knob.
            k.block((-.6, -.8, -2), (.6, .6, -.7), dark)
            k.tube([(.6, -.1, -1.1), (1.05, -.1, -1.1), (1.1, -.1, -1.1), (1.4, -.1, -1.1)], [.15, .15, .42, .42], dark, 8)
            # A rounded motor can with a vent rib round its middle.
            turned(k, [(0, -2.75), (.65, -2.7), (1, -2.5), (1.1, -2.1), (1.1, -1.55), (1.5, -1.45), (1.6, -1.1), (1.68, -.9), (1.6, -.7), (1.6, 1), (1.4, 1.35), (1.1, 1.5), (0, 1.5)], dark, 10)
            # The hoop of the guard, rolled at the front.
            turned(k, [(5.1, 1.7), (5.65, 1.7), (5.75, 2.6), (5.7, 3.2), (5.4, 3.45), (5.1, 3.3), (5.1, 1.7)], shell, 24)
            front = lambda r: 3.35 + 1.25 * math.sqrt(max(0, 1 - (r / 5.4) ** 2))
            with ahead(k):
                at = lambda a, r, y: (r * cos(a), r * sin(a), y / TALL)
                # Fine domed ribs at the front, flatter dark ones behind.
                for i in range(16):
                    a = (i + .5) * TAU / 16
                    k.tube([at(a, r, front(r)) for r in (5.2, 4, 2.5, 1.1)], .09, shell, 3, caps=False)
                for i in range(12):
                    a = i * TAU / 12
                    k.tube([at(a, 5.3, 1.75), at(a, 3.6, 1.1), at(a, 1.4, .9)], .1, wire, 3, caps=False)
                # Rings tie the ribs together.
                for r, y, ink in ((4.3, front(4.3), shell), (2.7, front(2.7), shell), (3.4, 1.08, wire)):
                    with k.at((0, 0, y / TALL)):
                        k.ring(r, .09, ink, 16, 3)
            turned(k, [(0, 4.4), (1.2, 4.5), (1.15, 4.75), (.8, 4.95), (0, 5)], badge, 10)
        parts = [k.mesh.object(), spin(f, blades, wide, pivot)]
        for ob in parts:
            ob.data.set_sharp_from_angle(angle=math.radians(40))
        bpy.context.view_layer.update()
        bake(parts, 512, occlusion=2.5, margin=4)
    return build


def spin(f, blades, size, pivot):
    """The hub and four blades about the origin. A quarter turn lays each blade on
    the next, so the cage looks the same whichever way a level of detail falls."""
    k = Plan("spin")
    with k.at((0, 0, 0), 0, size), ahead(k):
        k.lathe([(r, y / TALL) for r, y in ((0, -.9), (.95, -.9), (.95, .3), (.75, .8), (.4, 1.1), (0, 1.18))], f.dark("hub", 0x3A3436, 0.4), sides=8)
        for i in range(4):
            with k.at((0, 0, 0), i * 90):
                flat = [(.7, -.4), (2.1, -1.45), (3.9, -1.6), (4.75, -.5), (4.5, .9), (2.8, 1.45), (.7, .45)]
                k.loft([[(x, y, (-.05 + y * .3 + lift) / TALL) for x, y in flat] for lift in (0, .09)], blades(f, i))
    ob = k.mesh.object()
    co, si = cos(math.radians(TIP)), sin(math.radians(TIP))
    ob.matrix_world = Matrix.Translation((0, -HUB * co * size, pivot * TALL + HUB * si * size)) @ Matrix.Rotation(math.radians(-TIP), 4, "X")
    return ob


cream = lambda f: f.paint("body", 0xDCD5B6, 0.4)
chrome = lambda f: f.chrome("body", 0xD0D3D8, 0.22)
brown = lambda f, i: f.paint("blade", 0x9A6C50, 0.45)
# The studio's blades are painted, one colour each.
PAINTS = (("red", 0xC8322A), ("blue", 0x2E62C8), ("green", 0x2E9A52), ("orange", 0xE08A2A))
painted = lambda f, i: f.paint(f"blade-{PAINTS[i][0]}", PAINTS[i][1], 0.4)

GUESSES = ("the number of blades", "the motor and the clamp behind the guard")
MODELS = {
    "pedestal-fan": entry(fan("pedestal-fan", cream, brown), "03F234 03F235 03F236 03F237 06F143 06F144 06F145 06F146", *GUESSES),
    # The gray model has a broader head and base on a shorter pole.
    "pedestal-fan-broad": entry(fan("pedestal-fan-broad", chrome, painted, 1.3, .79, 12.8), "50F223 50F224", *GUESSES, "one paint for each blade"),
}
