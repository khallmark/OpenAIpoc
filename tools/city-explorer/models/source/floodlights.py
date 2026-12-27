"""The floodlight on a post, of the port, the farm, the water works, the power
plant and the studio.

Sprites 08F206 to 08F209, 18F238 to 18F241, 20F45 to 20F48, 32F74 to 32F77 and
50F80 to 50F83: one lamp seen from four sides. It stands on z = 0 about the
origin and shines toward +y, tipped a little down. The lens is a node of its own
with a glow material called blink, which the viewers draw as a lamp, and the lit
air before it one called haze, which only the Ground viewer draws. The middle of
the lens is LENS, which ground/lamps.js repeats for the light it throws."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

PIVOT, TIP = 14.6, -8
# The middle of the lens before the head is tipped: ahead of the post, and above the pivot.
LENS = (4.05, 0)


def tipped(k):
    """Tips the head about the line through its pivots, nose down."""
    co, si = cos(math.radians(TIP)), sin(math.radians(TIP))
    return k.within(lambda p: (p[0], p[1] * co - p[2] * TALL * si, PIVOT + p[2] * co + p[1] * si / TALL))


def oblong(w, h, r, n=3):
    """A rounded rectangle about the origin, counterclockwise."""
    out = []
    for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            t = (q + i / n) * pi / 2
            out.append((a * (w - r) + r * cos(t), b * (h - r) + r * sin(t)))
    return out


def ring(y, w, h, r):
    """Such an outline across the head, y ahead of the pivot. Heights are true lengths."""
    return [(a, y, b / TALL) for a, b in oblong(w, h, r)]


def ahead(k, profile, ink, sides):
    """Turns a [(radius, y)] profile about the line ahead through the pivot."""
    with k.within(lambda p: (p[0], p[2] * TALL, p[1] / TALL)):
        k.lathe([(r, y / TALL) for r, y in profile], ink, sides=sides)


def rim(k, loops, ink):
    """Joins closed loops into a frame with a hole. The loops go round its section,
    which is open where it stands on the housing."""
    n = len(loops[0])
    with k.part():
        for j in range(n):
            i = (j + 1) % n
            pts = [p for loop in loops for p in (loop[j], loop[i])]
            inside = [sum(p[c] for p in pts) / len(pts) for c in range(3)]
            for a, b in zip(loops, loops[1:]):
                k.face([a[j], a[i], b[i], b[j]], inside, ink)


def stand(k, f):
    foot, collar, band, post, cap = f.dark("foot", 0x34352F, 0.6), f.paint("collar", 0x4D8ADB, 0.4), f.paint("band", 0x2F7F96, 0.4), f.dark("post", 0x232426, 0.45), f.dark("cap", 0x4D4D4D)
    k.lathe([(0, 0), (3.7, 0), (3.7, .3), (3.5, .42), (3.2, .5), (3, .72), (1.8, .9), (0, .9)], foot, sides=14)
    for i in range(4):
        a = (i + .5) * pi / 2
        k.lathe([(.34, .4), (.34, .6), (0, .64)], cap, (2.9 * cos(a), 2.9 * sin(a)), sides=6)
    k.lathe([(1.75, .7), (1.85, 1.1)], band, sides=10)
    k.lathe([(1.85, 1.1), (1.85, 3.2)], collar, sides=10)
    k.lathe([(1.85, 3.2), (1.85, 3.7), (1.6, 4), (1.1, 4)], band, sides=10)
    k.lathe([(1.1, 3.9), (1.1, 10.9), (1.35, 11)], post, sides=10)
    k.lathe([(1.35, 11), (1.55, 11.1), (1.55, 11.8), (1.3, 11.9), (0, 11.9)], cap, sides=10)


def yoke(k, f):
    iron = f.dark("yoke", 0x232020, 0.5)
    k.tube([(-5, 0, 14.7), (-5, 0, 12.6), (-4.9, 0, 12.2), (-4.5, 0, 11.95), (4.5, 0, 11.95), (4.9, 0, 12.2), (5, 0, 12.6), (5, 0, 14.7)], .42, iron, 6)
    # Pivot knobs, a washer under a grip.
    for s in (-1, 1):
        with k.within(lambda p, s=s: (s * (4.3 + p[2] * TALL), p[1], PIVOT + p[0] / TALL)):
            k.lathe([(1.15, 0), (1.15, .2 / TALL), (.95, .28 / TALL), (.95, .78 / TALL), (.7, .9 / TALL), (0, .9 / TALL)], iron, sides=8)
    # A cable runs from the gland at the back down into the post.
    k.tube([(0, -5.4, 14.5), (0, -6, 13.7), (0, -5.6, 12.5), (0, -3.4, 11.75), (0, -1.2, 11.6)], .3, f.dark("cable", 0x3A3B3F, 0.7), 5)


def head(k, f):
    shell, back, frame, wire, slot = f.paint("shell", 0xE6E9EC, 0.38), f.paint("back", 0xBFC4C2, 0.4), f.paint("frame", 0x4D8ADB, 0.4), f.paint("guard", 0x2A8F98, 0.4), f.dark("slot", 0x3C3D40)
    with tipped(k):
        k.loft([ring(*r) for r in ((-4.5, 1.9, 1.7, 1.2), (-4.1, 3, 2.7, 1.5), (-3, 3.9, 3.6, 1.6), (-1, 4.3, 4, 1.4), (2.4, 4.3, 4, 1.1))], shell)
        # Cooling fins stand round the back half of the housing.
        for y, w, h, r in ((-3.55, 3.4, 3.1, 1.6), (-2.75, 3.9, 3.6, 1.6), (-1.95, 4.1, 3.8, 1.5), (-1.15, 4.27, 3.97, 1.4)):
            rim(k, [ring(y + e, w + d, h + d, r + d) for d, e in ((-.1, 0), (.6, .06), (.6, .24), (-.1, .3))], shell)
        ahead(k, [(0, -5.05), (.9, -5), (1.5, -4.85), (1.8, -4.3), (0, -4.3)], back, 10)
        ahead(k, [(0, -5.45), (.45, -5.4), (.45, -4.95), (0, -4.95)], slot, 6)
        # Cooling slots across the top.
        for i in range(4):
            k.block((-2.8, -1.1 + i * .9, 3.9 / TALL), (2.8, -.65 + i * .9, 4.06 / TALL), slot)
        # The frame of the lens, deeper than the housing, and a guard of round wires.
        rim(k, [ring(*r) for r in ((2.3, 4.2, 3.9, 1), (2.6, 4.7, 4.4, 1), (4.3, 4.8, 4.5, 1), (4.3, 4.1, 3.8, .7), (LENS[0] - .1, 3.9, 3.6, .6))], frame)
        for i in range(-2, 3):
            k.tube([(-4.2, 4.1, i * 1.3 / TALL), (4.2, 4.1, i * 1.3 / TALL)], .13, wire, 4)
        for x in (-1.4, 1.4):
            k.tube([(x, 4, -3.9 / TALL), (x, 4, 3.9 / TALL)], .15, wire, 4)


def lens(f):
    k = Plan("lens")
    with tipped(k):
        k.face(ring(LENS[0], 3.95, 3.65, .6), (0, 0, 0), f)
    return k.mesh.object()


def beam(ink):
    """The lit air before the lens: a cone without ends, seen from both sides."""
    k = Plan("beam")
    with tipped(k):
        # The inner side is a hair narrower, so the two are sheets and enclose nothing.
        for less, inside in ((0, (0, 7, 0)), (.03, None)):
            a, b = ([((r - less) * cos(i * TAU / 12), y, (r - less) * sin(i * TAU / 12) / TALL) for i in range(12)] for y, r in ((LENS[0] + .4, 3.5), (9.4, 4.7)))
            for i in range(12):
                j = (i + 1) % 12
                out = tuple(2 * (a[i][c] + b[j][c]) / 2 - m for c, m in enumerate((0, 7, 0)))
                k.face([a[i], a[j], b[j], b[i]], inside or out, ink)
    return k.mesh.object()


def floodlight():
    name = "floodlight"
    k, f = Plan(name), Finish(name, bevel=.08)
    light = material(f"{name}.blink-lens.glow", 0xA2EFFF, 0.2, glow=1).name
    air = material(f"{name}.haze-beam.glow", 0xA2EFFF, 0.2, glow=1).name
    stand(k, f)
    yoke(k, f)
    head(k, f)
    k.done(512, occlusion=2.5, sharp=40, margin=4)
    # The lens has no picture, so the bake doesn't finish its material.
    for glow in (light, air):
        publish(bpy.data.materials[glow], PAINT[glow], {})
    lens(light)
    beam(air)


TAGS = "08F206 08F207 08F208 08F209 18F238 18F239 18F240 18F241 20F45 20F46 20F47 20F48 32F74 32F75 32F76 32F77 50F80 50F81 50F82 50F83"
MODELS = {"floodlight": entry(floodlight, TAGS, "the cable and its gland", "the underside of the head")}
