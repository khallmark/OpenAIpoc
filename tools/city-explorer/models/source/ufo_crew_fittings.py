"""The eyed consoles and pod chairs of the UFO crew, the dark eggs in the bone
racks, and wreckage that still burns."""

from ufo_fitting_parts import *

USES = SHARED


def console():
    """A stalk on a domed foot bends back, then forward to a glowing eye over
    two feelers. It faces +x."""
    p = "ufo-eyed-console"
    m, f, u = ground(p), Flesh(1.2), Vector((0.94, 0, 0.34)).normalized()
    eye = Vector((4.2, 0, 22.4))
    # The sprites show the glow from behind too.
    lights = [u, Vector((-0.87, 0, 0.5)).normalized()]
    tips = [(9.6, s * 7.4, 14.6) for s in (-1, 1)]
    flip = lambda q: (q[0], -q[1], q[2])  # paint works in Blender's axes
    halo = [(0x4A1512, 5.2), (0x8E2A17, 3.9), (0xC2561A, 2.8), (0xE09A34, 1.9)]
    hide = dark_hide(p, [([flip(eye + w * 5.1) for w in lights], halo), ([flip(q) for q in tips], [(0x6E211A, 2.3)])])
    core, tip = glow(p, "eye", 0xF3AA55, 0.35), glow(p, "tip", 0xEB4D18, 0.3)
    f.lump((0, 0, 1.9), (10.4, 10.4, 3.9), "b", 1.0)
    f.limb([(0, 0, 3.5), (-1.5, 0, 8.6), (-3.0, 0, 13.6), (-1.9, 0, 18.4), (1.2, 0, 20.6)], (4.4, 2.9, 2.5, 2.5, 3.0), "b", 2.0)
    f.lump(eye, (5.1, 5.1, 5.1), "b", 0.8)
    for s in (-1, 1):
        f.limb([(-2.4, s * 1.4, 13.4), (2.6, s * 4.6, 11.0), (7.2, s * 6.5, 10.8), (9.4, s * 7.3, 13.4)], (1.4, 1.15, 1.1, 0.9), "b", 0.9)
    f.skin(m, hide, 0.45, 640, floor=0.0)
    # Each light has a shallow lens at its middle.
    side = Vector((0, 1, 0))
    for w in lights:
        up = w.cross(side)
        rows = [[m.v(eye + w * (5.02 + h) + (side * cos(a) + up * sin(a)) * r) for a in (i * TAU / 12 for i in range(12))] for r, h in ((1.3, -0.12), (0.8, 0.2))]
        m.grid(rows, core, wrap=True, flip=False)
        m.f([rows[1][i] for i in range(12)], core)
    for q in tips:
        m.ball(q, 1.25, tip, sides=6, rings=5)
    finish(m, organic=True)


def chair():
    """Ropes of hide curl from a hood over the sitter down to the lip of the
    seat. It faces +x."""
    p = "ufo-pod-chair"
    m, f, hide = ground(p), Flesh(0.6), dark_hide(p)

    def rope(knots, r=1.75, steps=3):
        line = sweep([(x, y, z * T) for x, y, z in knots], steps * (len(knots) - 1))
        f.limb(line, [r * (1 + 0.10 * sin(k * 1.9)) for k in range(len(line))], "b")
    for s in (-1, 1):
        rope([(3.4, s * 0.8, 16.4), (-3, s * 4.8, 15.4), (-8.6, s * 8.6, 10.6), (-9.0, s * 9.2, 6), (-5, s * 9.0, 2.6), (3, s * 8.4, 1.6), (9.2, s * 5.6, 1.4), (10.2, 0, 1.4)])
        rope([(-8.8, s * 9.1, 7), (-1.6, s * 8.2, 8.6), (2.6, s * 6.2, 5.6), (6.4, s * 6.6, 2)], 1.5)
        rope([(-6, s * 9, 3), (-8, s * 9.0, 1.7), (-9.2, s * 9.2, 1.3)], 1.8, 1)
    rope([(3.4, 0, 16.4), (-5, 0, 14.6), (-9.8, 0, 8), (-6.6, 0, 3), (1, 0, 2.4), (10.0, 0, 1.4)], 1.6)
    rope([(-8.6, -8.8, 9.6), (-10.0, 0, 9), (-8.6, 8.8, 9.6)], 1.35)
    rope([(-3, -8.8, 2.4), (-3.6, 0, 2.6), (-3, 8.8, 2.4)], 1.35, 2)
    f.skin(m, hide, 0.40, 1150, floor=0.0)
    finish(m, organic=True)


def egg():
    """Bright at the crown and black below, like a coal behind smoked glass."""
    p = "ufo-smoked-egg"
    m = ground(p)

    def paint(n, c, r):
        s = Skin(n, c, r)
        for tone, low, high in ((0x24240F, 11.0, 15.0), (0x4E1A10, 15.0, 17.8), (0x863E1E, 17.6, 19.6), (0xBE8234, 19.4, 21.2), (0xECD67C, 21.2, 22.4)):
            s.over(s.ramp(s.z, low, high), tone)
        s.raise_(n.noise(0.5, 2), 0.3)
        return s.done(0.1)
    material(f"{p}.visor", 0x070707, 0.3, custom=paint, bevel=0)
    rings = [(max(0.0, (5.5 + 8.4 * cos(t)) * T), 10.7 * sin(t)) for t in (0.02, 0.4, 0.8, 1.2, 1.6, 2.0, 2.27)]
    m.lathe(rings, f"{p}.visor", axis="z", sides=16, flow=-1)
    finish(m, 256)


def wreckage():
    """Charred lumps with embers in their cracks, under flames that lean one way."""
    p = "ufo-burning-wreckage"
    m, f = ground(p), Flesh(0.9)

    def char(n, c, r):
        s = Skin(n, c, r)
        edge = n.cells(0.42, "DISTANCE_TO_EDGE")
        hot = s.mul(s.ramp(edge, 0.16, 0.03), s.blot(0.18, 0.40, 0.55))
        s.over(s.blot(0.5, 0.45, 0.65), 0x4A2A1C, 0.6)
        s.over(hot, 0xF0641C, 0.95)
        s.raise_(s.ramp(edge, 0.0, 0.2), 1.0)
        s.raise_(n.noise(1.2, 4), 0.6)
        return s.done(0.7)
    material(f"{p}.dark", 0x1C1614, 0.8, custom=char, bevel=0)
    for x, y, z, a, b, c in ((2.5, -1.5, 2.2, 7.4, 6.4, 3.6), (-4.6, 3.2, 1.8, 5.2, 4.8, 3.0), (6.4, 4.0, 1.6, 3.6, 3.4, 2.4), (-3.0, -6.4, 1.4, 3.6, 3.2, 2.2)):
        f.lump((x, y, z), (a, b, c), "b")
    f.skin(m, f"{p}.dark", 0.6, 150, floor=0.0)

    def flames(mat, tongues, triangles):
        """Tongues of one color, grown together at their feet."""
        g = Flesh(1.6)
        for x, y, h, r, lean in tongues:
            top = h * T
            path = sweep([(x, y, 2.5), (x + 1.0, y + 0.4, lerp(2.5, top, 0.32)), (x + lean * 0.15, y - 0.3, lerp(2.5, top, 0.6)), (x + lean * 0.7, y + 0.2, lerp(2.5, top, 0.84)), (x + lean, y, top)], 7)
            g.limb(path, [max(0.12, r * (0.80 + 1.1 * t) * (1 - t) ** 0.95) for t in (k / 7 for k in range(8))], "b")
        g.skin(m, mat, 0.5, triangles)
    flames(glow(p, "flame", 0xCB1C0C, 0.4), ((3.6, -1.6, 13.6, 4.4, -5.0), (-1.4, -4.8, 10.0, 3.0, -3.6), (6.4, 2.8, 8.6, 3.2, -3.0), (-1.6, 1.2, 8.4, 3.6, -2.6)), 240)
    flames(glow(p, "amber", 0xEF7D34, 0.3), ((7.4, -3.6, 9.0, 3.2, -3.0), (4.6, -5.8, 7.0, 2.9, -2.0), (8.0, 0.4, 6.4, 2.5, -1.4)), 130)
    flames(glow(p, "violet", 0x8E2851, 0.3), ((-0.2, 2.6, 12.0, 2.6, -5.0), (-5.0, 4.4, 9.0, 2.4, -3.2), (-5.4, -1.0, 7.4, 2.2, -2.6)), 150)
    finish(m, 256)


MODELS = {
    "ufo-eyed-console": (console, prop("51F163 51F164 51F165 51F166 52F163 52F164 52F165 52F166", inferred=["that both feelers are there at once"])),
    "ufo-pod-chair": (chair, prop("51F159 51F160 51F161 51F162")),
    "ufo-smoked-egg": (egg, prop("51F190 52F190 53F192 54F192")),
    "ufo-burning-wreckage": (wreckage, prop("51F25", inferred=["the charred lumps under the flames"])),
}
