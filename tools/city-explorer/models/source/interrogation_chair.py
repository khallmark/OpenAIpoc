"""The interrogation chair of the Police Station and the warehouses: blue steel tube
on a floor frame, a red seat, a lamp over the sitter and two wheels to tip it onto.

Sprites 02F102 and 02F103 are drawn as each other's mirror image, wheels toward the
camera, so one cannot stand in for the other turned round. Only the loose cord
differs: it lies over the plain arm in 02F103 and hangs behind the wheels in 02F102.
The front is +y, and the wheels are at +x before mirroring."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

POST, REAR, FRONT = 5.2, -2.8, 5.8  # where the four legs stand
SEAT, ARM = 6.5, 9.6
WHEEL, AXLE = 4.9, 3.35  # radius, and how far to the side the axle lies
CORDS = {
    "arm": [(-5.6, -2.6, 12.6), (-5.8, -1.2, 13.3), (-5.9, .4, 13.9), (-6, 2, 14.2), (-6, 3.6, 14.4), (-6, 5.2, 14.3), (-6, 6.6, 14), (-6, 7.7, 13.4), (-6, 8.3, 12.5), (-6, 8.4, 11.5), (-5.8, 8.1, 10.4)],
    "behind": [(5.7, -3.2, 12.3), (6.2, -4.2, 12.3), (6.9, -5.2, 12), (7.4, -5.9, 11.4), (7.7, -6.2, 10.6), (7.6, -6.1, 9.8), (7.2, -5.6, 9.2), (6.6, -4.6, 9), (5.9, -3.2, 9.3)],
}


def aimed(spot, way):
    """Points a shape turned about z along a true direction."""
    axis = Vector(way).normalized()
    side = axis.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(axis)

    def turn(p):
        q = side * p[0] + up * p[1] + axis * p[2] * TALL
        return (spot[0] + q.x, spot[1] + q.y, spot[2] + q.z / TALL)
    return turn


def wheel(k, f, y):
    with k.within(aimed((AXLE, y, WHEEL / TALL), (0, 1, 0))):
        k.ring(WHEEL - .5, .5, f.tire, 28, 6)
        k.ring(WHEEL - 1.15, .28, f.dark_blue, 24, 5)
        k.lathe([(0, -.55 / TALL), (.8, -.5 / TALL), (.8, .5 / TALL), (0, .55 / TALL)], f.pale, sides=10)
        for i in range(8):
            a = i * TAU / 8
            k.tube([(.6 * cos(a), .6 * sin(a), 0), ((WHEEL - 1.1) * cos(a), (WHEEL - 1.1) * sin(a), 0)], .16, f.pale, 4, caps=False)


def lamp(k, f):
    """A shade on a bent pole. It hangs before the sitter, turned to the wheels' side."""
    k.tube([(0, -4.3, 12.4), (0, -4.3, 16.7), (0, -4.0, 17.2), (0, -3.3, 17.45), (-1.2, 1.2, 17.25), (-2.0, 2.2, 17.0), (-2.2, 2.4, 16.4)], .32, f.pole, 6)
    for z in (12.5, 13.7):
        k.block((-.6, -4.7, z - .25), (.6, -3.4, z + .25), f.pole)
    with k.within(aimed((-1.9, 2.4, 16.1), (.93, -.2, -.25))):
        deep = lambda z: z / TALL
        dome = lambda r, a: (r * sin(a), deep(3 - r * cos(a)))
        k.lathe([dome(2.95, i * pi / 16) for i in range(9)], f.shade, sides=24)
        k.lathe([dome(2.95, pi / 2), *[dome(2.65, i * pi / 12) for i in range(6, -1, -1)]], lambda i: f.shade if i == 0 else f.lining, sides=24)
        k.lathe([(.6, deep(.8)), (.6, deep(1.4)), (1.15, deep(2)), (1.3, deep(2.6)), (1.0, deep(3.2)), (0, deep(3.5))], f.bulb, sides=12)


def chair(cord, mirrored=False):
    def draw(k, f):
        blue, side = f.blue, f.dark_blue
        # The floor frame is open at the back, and stops short of the wheels.
        k.tube([(-7, -3.6, .55), (-7, 9.4, .55), (-6.7, 10.1, .55), (-6, 10.4, .55), (6, 10.4, .55), (6.7, 10.1, .55), (7, 9.4, .55), (7, FRONT, .55)], .55, f.pale, 8)
        k.tube([(-7, FRONT, .55), (7, FRONT, .55)], .45, side, 6)
        k.tube([(-7, REAR, .55), (POST, REAR, .55)], .45, side, 6)
        for x in (-POST, POST):
            k.tube([(x, REAR, .3), (x, REAR, 13.4)], .6, blue, 8)
            k.tube([(x, FRONT, .3), (x, FRONT, ARM)], .6, blue, 8)
            k.tube([(x, REAR, SEAT), (x, FRONT, SEAT)], .55, f.light, 8)
            k.tube([(x, REAR, 3.6), (x, FRONT, 3.6)], .4, side, 6)
            # The arms run on past the front legs, each with a painted pad.
            s = math.copysign(1, x)
            k.tube([(x + s * .4, -3.0, ARM), (x + s * .4, 8.3, ARM)], .5, blue, 8)
            k.board((x + s * .4 - .85, -2.2), (x + s * .4 + .85, 8.6), (ARM + .2, ARM + 1), f.pad, ease=.2)
        for y, ink in ((FRONT, f.light), (REAR, side)):
            k.tube([(-POST, y, SEAT), (POST, y, SEAT)], .55, ink, 8)
            for a in (-1, 1):
                k.tube([(-POST * a, y, 1), (POST * a, y, SEAT - .4)], .32, side, 6)
        k.board((-4.8, -2.4), (4.8, 5.4), (SEAT - .2, SEAT + .7), f.seat, corner=.6, ease=.35)
        # The back is one deep rail across the top of the legs.
        k.board((-6, -3.5), (6, -2.1), (12, 14.2), blue, ease=.25, edge=side)
        k.block((-5.3, -2.15, 12.5), (5.3, -1.95, 13.7), f.light)
        for y in (-4.6, 2.2):
            wheel(k, f, y)
        k.tube([(AXLE, -5.3, WHEEL / TALL), (AXLE, 2.9, WHEEL / TALL)], .4, f.pole, 8)
        for y in (REAR, 1.2):
            k.tube([(AXLE, y, WHEEL / TALL), (POST, y, SEAT)], .35, side, 6)
        lamp(k, f)
        k.tube(CORDS[cord], .36, lambda i, _: f.cord if i % 2 else f.cord_dark, 6)

    def named(name):
        def build():
            f, k = Finish(name), Plan(name)
            tube = dict(wear=(0xB8DAF4, .35), grime=(0x1C2A44, .4), grime_size=1.0)
            f.blue = f.paint("frame", 0x559BCB, .34, **tube)
            f.dark_blue = f.paint("rail", 0x3A72B4, .38, **tube)
            f.light = f.paint("edge", 0x9CCAF8, .32, **tube)
            f.pale = f.steel("foot", 0xA2C2DE, .4, .1)
            f.pole = f.steel("pole", 0x4C5A5E, .45, .5)
            f.tire = f.new("tire.grip", 0xDDE8EE, .6, grime=(0x3A4A60, .5))
            f.seat = f.new("seat.suit", 0x99241C, .55, custom=soft(5.0, .02), vary=(0x451612, .35, .6))
            f.pad = f.new("arm.suit", 0xCB5C24, .5, vary=(0x82201C, .5, .5))
            f.shade = f.paint("shade", 0xDCA868, .4)
            f.lining = f.paint("lining", 0xF8E8B8, .5)
            f.bulb = f.new("bulb.glow", 0xF2EE9A, .3, glow=1.0)
            f.cord, f.cord_dark = f.new("cord.grip", 0xDBB68E, .7), f.new("cord-band.grip", 0xBA9669, .7)
            if mirrored:
                with k.within(lambda p: (-p[0], *p[1:])):
                    draw(k, f)
            else:
                draw(k, f)
            k.done(512)
        return build
    return named


def one(name, make, covers):
    return name, entry(make(name), covers, "back", "far side", "underside", "what the cord belongs to")


MODELS = dict([
    one("interrogation-chair", chair("arm"), "02F103"),
    one("interrogation-chair-mirrored", chair("behind", True), "02F102"),
])
