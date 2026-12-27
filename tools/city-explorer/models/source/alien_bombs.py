"""Alien bomb launchers: organic casings in a net of veins (plates V35 to V37;
VEHEQUIP icons 13 to 15). The Stasis and the Multi-Bomb Launcher carry three
bombs abreast.

The bombs hang below the mount. The icons set length, width and spacing, the
plates the shapes."""

from alien_parts import *

USES = ["alien_parts.py", "equipment_parts.py"]
PITCH = 0.78  # between two bombs of a rack


def pod_shell(m, mat, at, y0, y1, r, sides=9, tail=0.35):
    """A long seed pod beside a bomb, pointed at both ends."""
    prof = [(0.0, 0.0), (0.04, 0.45), (0.16, 0.85), (0.42, 1.0), (0.74, 0.86), (0.92, 0.5), (1.0, 0.0)]
    m.lathe([(lerp(y0, y1, t), r * k) for t, k in prof], mat, at=at, sides=sides, caps=False, flow=1)


def veins(m, mat, y0, r0, y1, r1, count, turn=0.0, r=0.025, lift=0.0):
    """Roots that run along a bomb from one radius to another."""
    for i in range(count):
        m.xf = m.xf @ Matrix.Rotation((i + turn) * TAU / count, 4, "Y")
        m.tube([(0, y0, r0), (0, lerp(y0, y1, 0.35), max(r0, r1) + lift), (0, y1, r1)], r, mat, sides=4, caps=False)
        m.xf = m.xf @ Matrix.Rotation(-(i + turn) * TAU / count, 4, "Y")


# ------------------------------------------------------------------ one bomb


def scoop(m, M, turn, tip):
    """A pointed wing that is hollow at the back, with a black mouth."""
    y = lambda px: (287 - px) * 0.01007
    m.xf = m.xf @ Matrix.Rotation(turn, 4, "Y")
    front, point = Vector((0, y(278), 0.26)), Vector((0, y(195), tip))
    w, back, low = 0.40, y(150), 0.30
    a, b = Vector((-w, back, low)), Vector((w, back, low))
    ridge = Vector((0, back - 0.10, 0.80))
    side = lambda pts: m.f([m.v(p) for p in reversed(pts)], M.web_hide, False)
    side((front, a, point)), side((front, point, b))
    side((a, ridge, point)), side((point, ridge, b)), side((a, b, ridge))
    # The mouth sits on the rear slope.
    m.xf = m.xf @ Matrix.Translation((0, back - 0.03, 0.50)) @ Matrix.Rotation(math.radians(6), 4, "X")
    m.lathe([(-0.10, 0.17), (0.07, 0.20), (0.07, 0.165), (-0.06, 0.13), (-0.06, 0.0)], M.black, sides=14, caps=False, flow=1)


def disruptor():
    """A round tail, scoops, a narrow neck with canards and a red fuze."""
    p = "disruptor-bomb-launcher"
    M = coat(p, "green_hide", "web_hide", "vein", "warhead", "black", "graphite")
    m = Mesh(p)
    c = (0, 0, -0.86)
    y = lambda px: (287 - px) * 0.01007
    base = Matrix.Translation(c)
    m.lathe([(y(486), 0.17), (y(498), 0.15), (y(503), 0.09), (y(505), 0.0)], M.warhead, at=c, sides=14, caps=False, flow=-1)
    m.lathe([(y(486), 0.16), (y(485), 0.24), (y(478), 0.26), (y(380), 0.27), (y(290), 0.27), (y(262), 0.33), (y(205), 0.40), (y(150), 0.44)], M.green_hide, at=c, sides=16, caps=False)
    ball, r = y(128), 0.58
    m.lathe([(ball - r * cos(t), r * 1.08 * sin(t)) for t in (pi * (0.16 + 0.84 * k / 9) for k in range(10))], M.green_hide, at=c, sides=20, caps=False, flow=1)
    for turn in (0.25, 0.5, 0.75):
        m.xf = base.copy()
        scoop(m, M, turn * TAU, 1.46)
    for turn in (0.25, 0.75):
        m.xf = base @ Matrix.Rotation(turn * TAU, 4, "Y")
        m.prism([(y(484), 0.2), (y(462), 0.80), (y(442), 1.16), (y(436), 1.16), (y(430), 0.2)], -0.045, 0.045, M.web_hide, bevel=0.02)
    m.xf = base @ Matrix.Rotation(0.5 * TAU, 4, "Y")
    m.prism([(y(484), 0.2), (y(455), 0.62), (y(438), 0.62), (y(430), 0.2)], -0.045, 0.045, M.web_hide, bevel=0.02)
    m.xf = Matrix()
    # Two claws from the block hold the neck.
    m.box((-0.16, -0.95, -0.62), (0.16, 0.55, 0.0), M.black, 0.05)
    for at in (-0.72, 0.28):
        m.tube([(0.31 * cos(a), at, c[2] + 0.31 * sin(a)) for a in (pi * k / 6 for k in range(-1, 8))], 0.055, M.graphite, sides=5)
    finish([m.object()], (0, y(505), c[2]))


# ------------------------------------------------------------------ racks of three


def rack(p, M, bomb, outer, bars, drop, tip):
    """Three bombs under one frame; outer adds the pods that only the outside
    has room for."""
    bomb.name = "bomb_1"
    m = Mesh("rack")
    outer(m)
    for y0, y1 in bars:
        m.box((-1.37, y0, drop + 0.02), (1.37, y1, drop + 0.20), M.graphite, 0.04)
        for x in (-PITCH / 2, PITCH / 2):
            m.box((x - 0.07, y0 + 0.03, drop), (x + 0.07, y1 - 0.03, -0.14), M.graphite, 0.02)
    m.box((-0.62, bars[0][0] - 0.05, -0.22), (0.62, bars[-1][1] + 0.05, -0.10), M.graphite, 0.03)
    m.box((-0.20, -0.95, -0.14), (0.20, 0.95, 0.0), M.black, 0.04)
    frame = m.object()
    # The bombs share one map, so the frame may not shade the first.
    bomb.location.z = 50
    finish([bomb, frame], (0, tip, drop))
    bomb.location = 0, 0, drop
    for k, x in ((2, PITCH), (3, -PITCH)):
        place(bomb, f"bomb_{k}", (x, 0, drop))


def stasis():
    """Dark green nose on a grey neck, and a red_hide casing with side pods."""
    p, A, R = "stasis-bomb-launcher", 0.01224, 0.0114
    M = coat(p, "red_hide", "vein", "black", "graphite", "gunmetal")
    material(f"{p}.nose.claw", 0x0B330F, 0.25, 0.1, vary=(0x145A1A, 1.5, 0.4), bevel=0)
    y = lambda px: (1311.5 - px) * A
    m = Mesh("bomb")
    turned = lambda rows, mat, **k: m.lathe([(y(a), b * R) for a, b in rows], mat, **{"sides": 16, "caps": False, **k})
    turned([(1550, 0), (1546, 7), (1530, 16), (1500, 27), (1470, 33), (1447, 34)], f"{p}.nose.claw", flow=1)
    turned([(1447, 34), (1445, 31), (1410, 21), (1375, 19), (1340, 23)], M.gunmetal)
    for i in range(4):
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 4, 4, "Y")
        m.prism([(y(1408), 17 * R), (y(1392), 36 * R), (y(1386), 36 * R), (y(1380), 17 * R)], -0.02, 0.02, M.gunmetal, bevel=0)
        m.xf = Matrix()
    turned([(1352, 20), (1346, 31), (1335, 34), (1310, 31), (1280, 33), (1230, 32), (1180, 34), (1130, 32), (1102, 34), (1097, 26)], M.red_hide)
    turned([(1097, 26), (1095, 24), (1073, 24), (1073, 19), (1088, 17), (1088, 0)], M.black)
    veins(m, M.vein, y(1385), 17 * R, y(1318), 29 * R, 6, r=0.022, lift=0.107)
    for s in (-1, 1):
        pod_shell(m, M.red_hide, (0, 0, s * 0.47), y(1268), y(1068), 0.125)

    def outer(f):
        for s in (-1, 1):
            pod_shell(f, M.red_hide, (s * (PITCH + 0.53), 0, -0.74), y(1268), y(1068), 0.14)
            for px in (1230, 1110):
                f.tube([(s * (PITCH + 0.30), y(px), -0.74), (s * (PITCH + 0.50), y(px - 8), -0.74)], 0.035, M.vein, sides=4, caps=False)
    rack(p, M, m.object(), outer, ((-1.20, -0.95), (0.55, 0.80)), -0.74, y(1550))


def multi():
    """Claws round an open mouth, straps, a black band and rear pods."""
    p, A, R = "disruptor-multi-bomb-launcher", 0.01224, 0.0113
    M = coat(p, "green_hide", "vein", "black", "graphite", "web_hide")
    y = lambda px: -2.92 + (px - 173) * A
    m = Mesh("bomb")
    turned = lambda rows, mat, **k: m.lathe([(y(a), b * R) for a, b in rows], mat, **{"sides": 16, "caps": False, **k})
    turned([(232, 0), (232, 20), (212, 25), (208, 31), (220, 34), (250, 31), (287, 33)], M.green_hide, flow=1)
    turned([(287, 33), (287, 34.5), (301, 34.5), (301, 33)], M.black)
    turned([(301, 33), (340, 32), (400, 34), (470, 32), (540, 34), (610, 33), (634, 34), (640, 26)], M.green_hide)
    turned([(640, 26), (642, 24), (650, 24), (650, 18), (640, 16), (640, 0)], M.black)
    for i in range(4):
        # Beak-like claws.
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 4, 4, "Y")
        m.tube([(0, y(222), 28 * R), (0, y(196), 36 * R), (0, y(180), 27 * R), (0, y(173), 12 * R)], lambda t: 0.085 * (1 - t) + 0.008, M.web_hide, sides=6)
        m.xf = Matrix()
    veins(m, M.vein, y(262), 31 * R, y(368), 32 * R, 6, turn=0.5, r=0.024, lift=0.05)
    for s in (-1, 1):
        pod_shell(m, M.green_hide, (0, 0, s * 0.49), y(420), y(650), 0.125)

    def outer(f):
        for s in (-1, 1):
            pod_shell(f, M.green_hide, (s * (PITCH + 0.53), 0, -0.74), y(420), y(650), 0.14)
            for px in (455, 610):
                f.tube([(s * (PITCH + 0.30), y(px), -0.74), (s * (PITCH + 0.50), y(px + 8), -0.74)], 0.035, M.vein, sides=4, caps=False)
    rack(p, M, m.object(), outer, ((-1.05, -0.80), (0.40, 0.65)), -0.74, y(173))


MODELS = {
    "disruptor-bomb-launcher": (disruptor, pod([2, 3], "weapon", "DISRUPTOR_BOMB_LAUNCHER", inferred=["block and claws", "number of scoops"])),
    "stasis-bomb-launcher": (stasis, pod([2, 4], "weapon", "STASIS_BOMB_LAUNCHER", inferred=["frame over the bombs"])),
    "disruptor-multi-bomb-launcher": (multi, pod([2, 4], "weapon", "DISRUPTOR_MULTI-BOMB_LAUNCHER", inferred=["frame over the bombs", "tail"])),
}
