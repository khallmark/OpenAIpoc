"""Marsec Proximity Mine (W04) and High Explosive (W05).

Both are carried on edge, as the held sprites show: the mine's lamp and the
charge's top plate face forward."""

from item_parts import *

USES = ["item_parts.py"]


def mine():
    look = Look("marsec-proximity-mine")
    steel = look.chrome
    shell = look.new("shell.paint", 0xA24E1C, 0.26, 0.6, vary=(0x5A2408, 1.1, 0.8), grime=(0x140804, 0.8), wear=(0xE8935A, 0.4))
    m = Mesh("mine")
    m.xf = Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Scale(0.0118, 4) @ Matrix.Translation((0, 0, -45))
    m.lathe([(8, 0), (2, 120), (0, 172)], shell, axis="z", sides=24, caps=False, flow=1)  # the sprites show an orange back
    m.lathe([(0, 172), (4, 186), (18, 190), (30, 184), (34, 176)], look.black, axis="z", sides=24, caps=False, flow=1)
    m.lathe([(33, 178), (46, 130), (58, 90), (64, 66)], shell, axis="z", sides=24, caps=False, flow=1)
    m.lathe([(62, 62), (76, 70), (96, 84), (112, 92), (116, 90), (116, 86), (100, 74)], look.new("bowl.paint", 0x5A1410, 0.28, 0.5, vary=(0x300806, 1.4, 0.7), wear=(0xB05040, 0.4)), axis="z", sides=24, caps=False, flow=1)
    m.lathe([(98, 76), (101, 40), (102, 0)], look.glow("lamp", 0xC40628, 0.3), axis="z", sides=20, caps=False, flow=1)
    m.lathe([(100, 12), (112, 9), (116, 4), (172, 2.5)], look.black, axis="z", sides=6)
    m.ball((0, 0, 174), 5, look.black, sides=6, rings=4)
    path = [(198, -2), (199, 20), (190, 36), (132, 52), (80, 68), (74, 76), (86, 98), (98, 118), (92, 126), (80, 124), (74, 104)]
    for k in range(8):
        with moved(m, (45 * k, "Z")):
            strap(m, steel, [(0, -r, z) for r, z in path], (-1, 0, 0), lambda t: lerp(30, 17, min(1, t * 1.6)), 7)
    done(m.object())


SEGMENTS = {"2": "abged", "6": "acdefg", "0": "abcdef"}


def charge():
    look = Look("marsec-high-explosive")

    def ribs(n, c, r):
        """Moulded bars run through the thickness; the broad faces stay smooth."""
        x, y, z = split(n)[:3]
        a, b, d = (n.math("ABSOLUTE", v) for v in n.new("SeparateXYZ", {0: n.new("NewGeometry").outputs["Normal"]}).outputs)
        along = n.mix(n.math("GREATER_THAN", a, 0.7), x, z)
        w = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", along, 3.4)), 0.5))
        edge = n.math("LESS_THAN", b, 0.7)
        c = n.mix(n.math("MULTIPLY", edge, n.ramp(w, 0.32, 0.46)), c, rgb(0xF2D24A))
        return n.mix(n.math("MULTIPLY", edge, n.math("SUBTRACT", 1.0, n.ramp(w, 0.04, 0.2))), c, rgb(0x33240A)), r, (n.math("MULTIPLY", edge, w), 0.04)

    slab = look.new("slab.paint", 0xA48A1C, 0.2, 0.1, custom=ribs, grime=(0x2A2404, 0.5))
    m = begin("charge", 0.0146)
    # Depth y: the lid is ahead, the base with the handle behind it.
    m.box((-170, -133, -170), (170, -80, 170), slab, 5)
    m.box((-170, 80, -170), (170, 133, 170), slab, 5)
    for x in (-128, 128):
        for z in (-128, 128):
            m.box((x - 21, -84, z - 21), (x + 21, 84, z + 21), look.gunmetal, 3)
            m.lathe([(-131, 17), (-150, 17), (-150, 17), (-150, 10), (-168, 10)], look.chrome, at=(x, 0, z), sides=6)
    # The timer stands on the base and is read from the side of the handle,
    # so the reader's left is +x.
    m.box((-32, -22, -40), (140, 82, 136), look.black, 5)
    m.box((-20, -14, 134), (128, 34, 142), look.void, 2)
    lamp = look.glow("digit", 0xC8060E, 0.4)
    bars = dict(a=(0, 15, 1), b=(8, 7.5, 0), c=(8, -7.5, 0), d=(0, -15, 1), e=(-8, -7.5, 0), f=(-8, 7.5, 0), g=(0, 0, 1))
    for i, figure in enumerate("260"):
        for s in SEGMENTS[figure]:
            u, v, flat = bars[s]
            w, h = (7, 1.4) if flat else (1.4, 6.5)
            at = lambda p, q: (lerp(96, 12, i / 2) - (u + p) * 1.5, 11 - (v + q), 142.6)
            m.f([m.v(at(-w, -h)), m.v(at(-w, h)), m.v(at(w, h)), m.v(at(w, -h))][::-1], lamp, False)
    for x in (104, 52):
        m.lathe([(136, 5), (150, 8), (172, 4), (174, 0)], look.chrome, axis="z", at=(x, 58, 0), sides=8, caps=False)
    m.ball((-6, 56, 146), 10, look.chrome, sides=8, rings=6)
    # Two geared detonators on black stands beside the timer.
    for z in (-14, 88):
        m.ball((-100, -4, z), (40, 40, 40), look.chrome, sides=12, rings=8)
        m.lathe([(-10, 40), (-10, 47), (2, 47), (2, 40)], look.black, at=(-100, 0, z), sides=14, caps=False)
        for x in (-62, -138):
            m.tube([(x, 0, z), (x, 40, z), (x, 82, z)], 5, look.black, sides=5)
    m.box((-130, -30, -150), (140, 82, -84), look.gunmetal, 5)
    m.tube([(-84, 106, 160), (-84, 106, 214), (-80, 106, 232), (-62, 106, 243), (62, 106, 243), (80, 106, 232), (84, 106, 214), (84, 106, 160)], 12, look.black, sides=8)
    done(m.object(), (0, 1.55, 3.55))


MODELS = {
    "marsec-proximity-mine": entry(mine, "MARSEC_PROXIMITY_MINE", "underside"),
    "marsec-high-explosive": entry(charge, "MARSEC_HIGH_EXPLOSIVE", "lower half between the plates", "underside of the base"),
}
