"""Missiles of the arms factory (22F114 to 22F119, 22F122 to 22F129).

The tall ones are the Retribution and Justice missiles of missiles.py, stood on
their tails without launch rail and mount. The maps stack their stages in
several orders, so each stage is one tile high and meets the next at the same
radius: WIDE for Retribution, SLIM for Justice. The small rockets with swept
fins follow the missile of the GLM Array.

Heights are read off the sprites in map units, 20 to a storey. A model that
stands on the floor has it at z = 0 and goes on a little below, into the floor
slab or down to a hull that has none. An upper stage starts at the bottom of
its storey. Angles are measured on the map, where y runs the other way."""

from equipment_parts import *
from equipment_parts import _line

USES = ["equipment_parts.py"]

TALL = math.sqrt(8 / 3)
WIDE, SLIM = 4.65, 3.2
stage = lambda h: h * TALL
floor = lambda h: (h - 2) * TALL
TOP = 19.97


def metal(p, name, hue, light, *rings):
    """Brushed grey sheet with engraved rings at the given heights."""
    def paint(n, c, r):
        s = n.noise(1.0, 3, n.scaled((1.1, 1.1, 0.05)), 0.6)
        c = n.mix(n.ramp(s, 0.3, 0.75), c, rgb(light))
        h, cut = 0.0, 0.0
        z = axes(n)[2]
        for at in rings:
            k = _line(n, n.math("SUBTRACT", z, at), 0.12)
            cut = n.math("MAXIMUM", cut, k)
        c = n.mix(n.math("MULTIPLY", cut, 0.7), c, rgb(0x17181C))
        return c, r, (n.math("SUBTRACT", 1.0, cut), 0.08)
    full = f"{p}.{name}"
    material(full, hue, 0.66, 0.35, custom=paint, wear=(0xA6AAAC, 0.3), bevel=0.12)
    return full


def surfaces(p, *names, rings=()):
    M = coat(p, *names)
    M.body = metal(p, "body.plate", 0x3E4344, 0x52585A, *rings)
    M.light = metal(p, "light.trim", 0x848E88, 0x9CA69E)
    return M


def turned(m, mat, rows, sides=12, **more):
    m.lathe(rows, mat, axis="z", sides=sides, **{"caps": False, "flow": 1, **more})


def about(m, angle, *steps):
    """A frame turned to an angle on the map; +X points outwards."""
    m.xf = Matrix.Rotation(math.radians(-angle), 4, "Z")
    for s in steps:
        m.xf = m.xf @ (Matrix.Translation(s) if len(s) == 3 else Matrix.Rotation(math.radians(s[0]), 4, s[1]))


def ring(m, count, first, draw):
    for i in range(count):
        about(m, first + i * 360 / count)
        draw(i)
    m.xf = Matrix()


def bell(m, mat, angle, r, z, out, rows, sides=5):
    """A canted thruster; rows run up from its mouth."""
    about(m, angle, (r, 0, z), (-out, "Y"))
    turned(m, mat, rows, sides)
    m.xf = Matrix()


def open_end(m, M, r, top):
    """The wiring a stage shows before the next one is set on it."""
    turned(m, M.light, [(top, r), (top, r - 0.5)])
    turned(m, M.black, [(top, r - 0.5), (top - 1.7, 0)])
    for i, mat in enumerate((M.copper, M.amber, M.blue, M.cable, M.copper)):
        a, d = i * 2.4, (r - 1.2) * math.sqrt((i + 0.4) / 5)
        turned(m, mat, [(top - 1.7, 0.6), (top - 0.1, 0)], 3, at=(d * cos(a), d * sin(a), 0))


WIRED = ("black", "copper", "amber", "blue", "cable")


# ------------------------------------------------------------- Retribution


def retribution_booster(m, p):
    M = surfaces(p, *WIRED, rings=(floor(6.2), floor(14.2)))
    turned(m, M.black, [(floor(0), 4.7), (floor(4.6), 4.7)])
    turned(m, M.body, [(floor(4.3), 6), (floor(15.2), 6)])
    turned(m, M.light, [(floor(15.1), 6.25), (floor(16.7), 6.25)])
    turned(m, M.body, [(floor(16.7), 6.25), (floor(18), WIDE), (floor(18), WIDE), (floor(TOP), WIDE)])
    for i in range(8):
        bell(m, M.light, 35 + 45 * i, 5.0, floor(6), 20, [(-6.9, 1.6), (0, 0.6)])
    open_end(m, M, WIDE, floor(TOP))


def barrel(m, M):
    turned(m, M.body, [(0, WIDE), (stage(TOP), WIDE)])
    open_end(m, M, WIDE, stage(TOP))


def retribution_stage(m, p):
    M = surfaces(p, *WIRED, rings=(stage(3), stage(16.5)))
    barrel(m, M)
    # A filling pipe and its cable, on the side the sprite shows.
    about(m, -40)
    m.tube([(4.4, 0, stage(6.3)), (7.2, 0, stage(6.3))], 0.55, M.light, 5, caps=False)
    m.tube([(7.0, 0, stage(6.3)), (7.9, 0, stage(6.3))], 0.95, M.light, 5)
    m.tube([(6.2, 0, stage(6)), (4.6, 0, stage(3.4))], 0.3, M.copper, 4, caps=False)
    m.xf = Matrix()


def retribution_plumbed(m, p):
    M = surfaces(p, *WIRED, rings=(stage(3), stage(16.5)))
    barrel(m, M)
    about(m, -20)
    m.tube([(4.4, 0, stage(18.6)), (5.5, 0, stage(18.2)), (5.5, 0, stage(8.8)), (4.4, 0, stage(8.2))], 0.5, M.light, 8, caps=False)
    for z in (10.4, 13.2, 17.6):
        m.box((4.4, -0.95, stage(z)), (6.3, 0.95, stage(z + 0.8)), M.light, 0.12)
    about(m, -42)
    m.tube([(4.4, 0, stage(5.6)), (7.2, 0, stage(5.3))], 0.6, M.light, 8, caps=False)
    m.tube([(7.0, 0, stage(5.3)), (8.0, 0, stage(5.2))], 0.95, M.blue, 8)
    m.tube([(4.95, 0, stage(3.8)), (4.95, 0, stage(1.4))], 0.35, M.copper, 6)
    # A bright elbow round the front.
    m.xf = Matrix()
    m.tube([(5 * cos(math.radians(-a)), 5 * sin(math.radians(-a)), stage(4.6)) for a in (-2, 14, 30, 46)], 0.6, M.light, 8)


def retribution_warhead(m, p):
    M = surfaces(p, "black", "graphite", "amber", rings=(stage(0.9),))
    turned(m, M.body, [(0, WIDE), (stage(3.4), WIDE)])
    turned(m, M.black, [(stage(3.4), WIDE), (stage(3.8), 3.4)])
    turned(m, M.black, [(stage(3.7), 3.5), (stage(11.6), 3.5)], 8)

    def tank(i):
        turned(m, M.graphite, [(stage(3.2), 1.0), (stage(10.8), 1.0), (stage(11.9), 0)], 5, at=(4.2, 0, 0))

    ring(m, 8, 0, tank)
    turned(m, M.amber, [(stage(z), r) for z, r in ((11.2, 3.5), (12.7, 4.05), (15.2, 3.65), (17.8, 2.25), (19.6, 0))])


# ----------------------------------------------------------------- Justice


def justice_booster(m, p):
    M = surfaces(p, *WIRED, "olive", rings=(floor(13), floor(18.4)))
    # A smooth bell, as in the sprite. The launcher's has concertina folds.
    turned(m, M.body, [(floor(z), r) for z, r in ((0, 3.9), (6.9, 3.75), (8.2, 2.4))])
    turned(m, M.olive, [(floor(8), 2.4), (floor(11.2), 2.4)], 10)
    turned(m, M.body, [(floor(11), SLIM), (floor(TOP), SLIM)])
    for i in range(8):
        bell(m, M.light, 45 * i, 3.0, floor(11.8), 22, [(-4.6, 1.05), (0, 0.4)])
    open_end(m, M, SLIM, floor(TOP))


def justice_warhead(m, p):
    M = surfaces(p, "olive", "warhead", rings=(stage(5.2),))
    turned(m, M.olive, [(0, SLIM), (stage(0.7), SLIM), (stage(0.7), SLIM), (stage(1.3), 2.4)])
    turned(m, M.body, [(stage(1.2), 2.4), (stage(5.9), 2.4)])
    turned(m, M.warhead, [(stage(z), r) for z, r in ((5.9, 2.4), (6.9, 2.55), (8.6, 2.05), (10.2, 1.0), (11.4, 0))])
    blade = [(x, stage(z)) for x, z in ((2.2, 0.6), (6.8, 0.1), (7.1, 3.7), (2.2, 5.6))]
    ring(m, 4, 0, lambda i: m.prism(blade, -0.3, 0.3, M.olive, axis="y", bevel=0))


# --------------------------------------------------------- exposed guidance


def post(m, x, X, w, z, Z, mat):
    """An upright block without its base and the side that touches the core."""
    bm = bmesh.new()
    p = [bm.verts.new(v) for h in (stage(z), stage(Z)) for v in ((x, -w, h), (X, -w, h), (X, w, h), (x, w, h))]
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7)):
        bm.faces.new([p[i] for i in f])
    m.bm(bm, mat, smooth=False)


def guidance(wired):
    def draw(m, p):
        M = surfaces(p, "black", *(("copper", "blue") if wired else ()), rings=(stage(0.9),))
        turned(m, M.body, [(0, WIDE - 0.1), (stage(1.7), WIDE - 0.1), (stage(1.7), WIDE - 0.1), (stage(3.5), 3.5), (stage(3.5), 3.5), (stage(3.6), 0)])
        ring(m, 4, 0, lambda i: post(m, 2.9, 4.1, 0.7, 2.8, 5, M.light))
        turned(m, M.black, [(stage(3.5), 2.1), (stage(8.9), 2.1), (stage(8.9), 2.1), (stage(9.4), 0)], 8)
        ring(m, 4, 45, lambda i: post(m, 1.7, 2.5, 0.45, 3.4, 8.6, M.body))
        if wired:
            for a, mat in ((-45, M.copper), (-20, M.copper), (150, M.blue)):
                about(m, a)
                turned(m, mat, [(stage(3.5), 0.3), (stage(8.7), 0.3), (stage(9), 0)], 3, at=(2.6, 0, 0))
            m.xf = Matrix()
        # The probe on top.
        turned(m, M.light, [(stage(9.1), 0.62), (stage(13.4), 0.5)], 5)
        turned(m, M.body, [(stage(13.4), 0.5), (stage(17.4), 0.38), (stage(17.6), 0)], 5)
    return draw


# ----------------------------------------------------------- small missiles


def swept(r, nose, shoulder, tip, root, fin, reach, head):
    """The GLM missile in factory grey: two swept fins, two short strakes."""
    def draw(m, p):
        M = surfaces(p, "black", head, rings=(floor(shoulder - 1.2), floor(root + 0.8)))
        z = lambda f: floor(shoulder + (tip - shoulder) * f)
        turned(m, M.black, [(floor(0), r * 0.75), (floor(3.1), r * 0.75)], 12)
        turned(m, M.body, [(floor(2.7), r * 0.85), (floor(3.1), r), (floor(shoulder), r), (floor(shoulder), nose * 0.93)], 16)
        turned(m, getattr(M, head), [(z(0), nose * 0.93), (z(0.14), nose), (z(0.38), nose * 0.93), (z(0.62), nose * 0.7), (z(0.84), nose * 0.38), (z(1), 0)], 16)
        broad = [(x, floor(h)) for x, h in ((r - 0.4, 3.4), (reach, 2), (reach, fin), (r - 0.4, root))]
        ring(m, 2, 0, lambda i: m.prism(broad, -0.28, 0.28, M.body, axis="y", bevel=0))
        short = [(x, floor(h)) for x, h in ((r - 0.4, 3.4), (r + 0.75, 3.4), (r + 0.75, 6.8), (r - 0.4, 8.4))]
        ring(m, 2, 90, lambda i: m.prism(short, -0.4, 0.4, M.light, axis="y", bevel=0))
    return draw


def folding(spread):
    """A tube-launched missile: four thin fins hinged on a collar at the tail."""
    def draw(m, p):
        M = surfaces(p, "warhead", "olive", rings=())
        r = 2.1
        turned(m, M.olive, [(floor(0), r), (floor(11.4), r)], 16)
        turned(m, M.body, [(floor(3.4), r + 0.05), (floor(3.6), r + 0.4), (floor(3.6), r + 0.4), (floor(4.9), r + 0.4), (floor(4.9), r + 0.4), (floor(5.1), r + 0.05)], 16)
        turned(m, M.warhead, [(floor(z), a) for z, a in ((11.4, r), (12, 2.25), (13, 2.05), (14.1, 1.5), (15, 0.75), (15.6, 0))], 16)
        if spread:
            blade, thick = [(2.2, 3.8), (11, 4), (11, 4.6), (2.2, 4.7)], 0.2
        else:
            blade, thick = [(2.0, 3.7), (3.0, 3.7), (3.0, 10.7), (2.0, 11.2)], 0.4
        blade = [(x, floor(h)) for x, h in blade]
        ring(m, 4, 0, lambda i: m.prism(blade, -thick, thick, M.light, axis="y", bevel=0))
    return draw


def prop(name, draw, tags, *inferred):
    def make():
        m = Mesh(name)
        draw(m, name)
        bake([m.object()], 512, occlusion=2.5)
    return make, {"kind": "prop", "space": "ground", "status": "pilot", "covers": tags, "inferred": ["far side", *inferred]}


LARGE = (3.1, 2.65, 14.4, 19.7, 9.8, 7.4, 8.0, "amber")
SMALL = (2.4, 2.35, 15.2, 19.8, 10.2, 8.0, 5.6, "warhead")

MODELS = {
    name: prop(name, draw, tags, *inferred)
    for name, draw, tags, *inferred in (
        ("retribution-factory-booster", retribution_booster, ["22F124"]),
        ("retribution-factory-stage", retribution_stage, ["22F126"]),
        ("retribution-factory-plumbed-stage", retribution_plumbed, ["22F128"]),
        ("retribution-factory-warhead", retribution_warhead, ["22F125"]),
        ("justice-factory-booster", justice_booster, ["22F122"]),
        ("justice-factory-warhead", justice_warhead, ["22F123"]),
        ("missile-guidance-core", guidance(False), ["22F127"]),
        ("missile-guidance-core-wired", guidance(True), ["22F129"]),
        ("swept-fin-missile-amber", swept(*LARGE), ["22F116", "22F117"], "tail nozzle"),
        ("swept-fin-missile-red", swept(*SMALL), ["22F118", "22F119"], "tail nozzle"),
        ("spring-fin-missile-open", folding(True), ["22F114"], "fin hinges"),
        ("spring-fin-missile-folded", folding(False), ["22F115"], "fin hinges"),
    )
}
