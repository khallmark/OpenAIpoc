"""Missile launchers (plates V05 to V08 and the GLM Array; VEHEQUIP icons 9 to
12 and 26). Lengths along the missiles are read off the plates and scaled to
the icons.

The origin is the mount on top of the launcher; the GLM Array is a ground
weapon and stands on it."""

from equipment_parts import *

USES = ["equipment_parts.py"]


def fins(m, at, outline, mat, count=4, turn=0.5, thick=0.025):
    """Flat fins round a missile; outline is [(along, radius), ...]."""
    for i in range(count):
        m.xf = Matrix.Translation(at) @ Matrix.Rotation((i + turn) * TAU / count, 4, "Y")
        m.prism(outline, -thick, thick, mat, bevel=0.01)
        m.xf = Matrix()


def thrusters(m, M, at, y, r, out, long, wide, count=4, turn=0.5):
    """Small canted nozzles round the tail."""
    for i in range(count):
        m.xf = Matrix.Translation(at) @ Matrix.Rotation((i + turn) * TAU / count, 4, "Y") @ Matrix.Translation((0, y, r)) @ Matrix.Rotation(math.atan2(out - r, long), 4, "X")
        m.lathe([(0.0, wide * 0.35), (long * 0.35, wide * 0.55), (long, wide), (long, wide * 0.82), (long * 0.4, wide * 0.4), (long * 0.4, 0.0)], M.steel, sides=12, caps=False, flow=1)
        m.xf = Matrix()


def rail(m, M, front, back, z):
    """Open, pierced launch rail over a single missile."""
    for s in (-1, 1):
        m.box((s * 0.21 - 0.04, -front, z - 0.10), (s * 0.21 + 0.04, -back, z + 0.10), M.rail, 0.02)
    n = 5
    for k in range(n):
        y = -lerp(front - 0.2, back + 0.2, k / (n - 1))
        m.box((-0.24, y - 0.08, z - 0.16), (0.24, y + 0.08, z + 0.02), M.graphite, 0.02)


def janitor(m, M):
    """Fluted drum with nineteen small tubes in its face."""
    c = (0, 0, -1.02)
    saddle(m, M.black, 1.2, -1.6)
    n, rows = 30, []
    for h, r, flute in [(2.05, 0.60, 0), (2.0, 0.66, 0), (1.8, 0.685, 1), (0.05, 0.685, 1), (-0.05, 0.685, 0), (-0.18, 0.62, 0)]:
        rows.append([m.v(((r - 0.13 * flute * (i % 3 == 0)) * cos(i * TAU / n), h, c[2] + (r - 0.13 * flute * (i % 3 == 0)) * sin(i * TAU / n))) for i in range(n)])
    m.grid(rows, M.steel, wrap=True, flip=False)
    m.lathe([(2.05, 0.60), (2.12, 0.52), (2.12, 0.30), (1.95, 0.26), (1.95, 0.0)], M.steel, at=c, sides=24, caps=False, flow=1)
    m.lathe([(-0.18, 0.60), (-2.06, 0.60), (-2.15, 0.56), (-2.15, 0.50), (-2.06, 0.48), (-2.06, 0.0)], M.steel, at=c, sides=24, caps=False)
    m.lathe([(-0.25, 0.625), (-0.35, 0.625)], M.black, at=c, sides=24)
    for r, a in [(0, 0)] + [(0.18, k * TAU / 6) for k in range(6)] + [(0.36, k * TAU / 12) for k in range(12)]:
        at = (r * cos(a), 0, c[2] + r * sin(a))
        m.lathe([(-2.06, 0.085), (-2.15, 0.08), (-2.15, 0.06), (-2.02, 0.055)], M.black, at=at, sides=8, caps=False)
        m.lathe([(-2.04, 0.055), (-2.14, 0.03), (-2.19, 0.0)], M.amber, at=at, sides=6, caps=False)
    return 0, -2.19, c[2]


def justice(m, M):
    """Red nose, olive guidance section, four thrusters and a ribbed bell."""
    c = (0, 0, -0.66)
    y, r = lambda px: (px - 270) * 0.00883, 0.0095
    turned = lambda rows, mat, **k: m.lathe([(y(a), b * r) for a, b in rows], mat, at=c, **{"sides": 20, "caps": False, **k})
    saddle(m, M.black, 1.0, -0.9, deep=0.16)
    rail(m, M, 1.55, -1.60, -0.22)
    turned([(22, 0), (26, 7), (40, 15), (62, 22), (88, 27), (112, 29)], M.warhead, flow=1)
    turned([(112, 29), (113, 30), (206, 30)], M.olive)
    fins(m, c, [(y(150), 28 * r), (y(166), 42 * r), (y(220), 47 * r), (y(214), 28 * r)], M.olive)
    turned([(205, 30), (212, 35), (356, 35), (359, 20)], M.steel)
    turned([(357, 20), (409, 20)], M.olive, sides=12)
    thrusters(m, M, c, y(352), 24 * r, 38 * r, 46 * 0.00883, 13 * r)
    bell = [(400, 12), (406, 18), (420, 26)]
    for k, w in enumerate((30, 33, 36, 38, 40)):
        bell += [(424 + k * 19, w), (440 + k * 19, w + 2), (441 + k * 19, w - 1)]
    turned(bell + [(518, 41), (518, 37), (500, 30), (450, 12), (450, 0)], M.steel)
    return 0, y(22), c[2]


def retribution(m, M):
    """Amber nose, a collar of eight tanks, a stepped body and four bells."""
    c = (0, 0, -0.93)
    y, r = lambda px: (px - 266) * 0.01227, 0.0119
    turned = lambda rows, mat, **k: m.lathe([(y(a), b * r) for a, b in rows], mat, at=c, **{"sides": 24, "caps": False, **k})
    saddle(m, M.black, 0.9, -1.3, deep=0.26)
    rail(m, M, 1.6, -2.1, -0.30)
    turned([(28, 0), (31, 9), (42, 18), (62, 25), (90, 29), (124, 31)], M.amber, flow=1)
    turned([(122, 26), (230, 26)], M.black, sides=16)
    for i in range(8):
        a = (i + 0.5) * TAU / 8
        m.lathe([(y(122), 0), (y(123), 7 * r), (y(130), 12 * r), (y(218), 12 * r), (y(226), 7 * r), (y(227), 0)], M.graphite, at=(26 * r * cos(a), 0, c[2] + 26 * r * sin(a)), sides=10, caps=False)
    turned([(222, 20), (227, 29), (306, 29), (328, 41), (332, 42), (462, 42), (466, 40), (467, 18)], M.steel)
    turned([(465, 18), (486, 18), (486, 10), (474, 9), (474, 0)], M.black, sides=14)
    thrusters(m, M, c, y(458), 26 * r, 45 * r, 46 * 0.01227, 14 * r)
    return 0, y(28), c[2]


def prophet(m, M):
    """Two stacks of four tubes, stepped at the front, on a pierced frame."""
    for s in (-1, 1):
        for k in range(4):
            at, front = (s * 0.505, 0, -0.42 - 0.40 * k), -1.38 - 0.27 * k
            m.lathe([(2.12, 0.0), (2.15, 0.14), (2.05, 0.215), (front + 0.05, 0.215), (front, 0.205), (front, 0.165, M.black), (front + 0.35, 0.16, M.black), (front + 0.35, 0.0)], M.steel, at=at, sides=14, caps=False, flow=-1)
            m.lathe([(front + 0.36, 0.13), (front + 0.20, 0.09), (front + 0.08, 0.0)], M.warhead, at=at, sides=8, caps=False)
            for y in (0.0, 1.70):
                m.lathe([(y, 0.20), (y + 0.01, 0.232), (y + 0.10, 0.232), (y + 0.11, 0.20)], M.graphite, at=at, sides=14, caps=False)
    # Frame between the stacks: two pierced plates, black boxes and silver rams.
    for s in (-1, 1):
        lo, hi = sorted((s * 0.20, s * 0.26))
        m.box((lo, -1.45, -1.70), (hi, 2.05, -0.30), M.graphite, 0.01)
    for a, b, z in ((-1.35, -0.85, -0.42), (-0.55, 0.15, -0.34), (0.75, 1.55, -0.38)):
        m.box((-0.21, a, -1.55), (0.21, b, z), M.black, 0.03)
    for y in (0.42, 1.76):
        for x in (-0.09, 0.09):
            m.lathe([(y - 0.17, 0.05), (y - 0.16, 0.075), (y + 0.16, 0.075), (y + 0.17, 0.05)], M.chrome, at=(x, 0, -0.42), sides=10)
        m.box((-0.21, y - 0.2, -1.2), (0.21, y + 0.2, -0.50), M.graphite, 0.02)
    m.box((-0.16, -0.95, -0.40), (0.16, 1.25, 0.0), M.black, 0.05)
    return 0, -2.19, -1.02


def glm(m, M):
    """Flat launch box with nine wells and a red rolled front, and one missile
    beside it, as on the icon. The rack behind the box is from the plate."""
    x0, x1, h, foot = -0.38, 1.41, 0.70, 0.22
    r = h / 2
    arc = [(-1.12 - r * sin(a), foot + r - r * cos(a)) for a in (pi * k / 10 for k in range(11))]
    m.prism([(-0.86, foot), *arc, (-0.86, foot + h)], x0, x1, M.red, bevel=0.02)
    m.prism([(-0.86, foot), (-0.86, foot + h), (0.95, foot + h), (1.10, foot + h - 0.10), (1.10, foot + 0.22), (0.80, foot)], x0, x1, M.case, bevel=0.03)
    for i in range(3):
        for k in range(3):
            at = (lerp(x0 + 0.35, x1 - 0.35, i / 2), lerp(-0.55, 0.62, k / 2), 0)
            m.lathe([(foot + h - 0.01, 0.17), (foot + h + 0.025, 0.165), (foot + h + 0.025, 0.125), (foot + h + 0.004, 0.12), (foot + h + 0.004, 0.0)], M.graphite, axis="z", at=at, sides=14, caps=False, flow=1)
            m.lathe([(foot + h + 0.003, 0.085), (foot + h + 0.05, 0.05), (foot + h + 0.07, 0.0)], M.red, axis="z", at=at, sides=8, caps=False)
    for x in (x0 + 0.05, x1 - 0.17):
        # Pierced uprights and their arms.
        m.box((x, 0.98, 0.0), (x + 0.12, 1.24, 1.15), M.graphite, 0.02)
        for k in range(4):
            for s in (-1, 1):
                m.lathe([(s * 0.055, 0.06), (s * 0.062, 0.055), (s * 0.062, 0.0)], M.black, axis="x", at=(x + 0.06, 1.11, 0.20 + 0.25 * k), sides=8, caps=False, flow=s)
        m.box((x + 0.02, -0.95, 0.0), (x + 0.10, 1.1, 0.24), M.graphite, 0.02)
        m.tube([(x + 0.06, 1.08, 1.02), (x + 0.06, 0.35, foot + h - 0.02)], 0.035, M.black, sides=6, caps=False)
    m.box((x0 + 0.05, 1.06, 0.98), (x1 - 0.05, 1.18, 1.10), M.graphite, 0.02)
    # Missile on two low chocks.
    c = (-0.82, 0, 0.60)
    m.lathe([(-1.50, 0.0), (-1.46, 0.04), (-1.30, 0.11), (-1.05, 0.18), (-0.80, 0.215), (-0.62, 0.225)], M.warhead, at=c, sides=18, caps=False, flow=1)
    m.lathe([(-0.62, 0.225), (-0.61, 0.23), (1.36, 0.23), (1.40, 0.20), (1.40, 0.14, M.black), (1.25, 0.10, M.black), (1.25, 0.0)], M.white, at=c, sides=18, caps=False)
    fins(m, c, [(0.35, 0.21), (0.85, 0.585), (1.51, 0.585), (1.36, 0.21)], M.white, turn=0.5)
    for y in (-0.35, 0.22):
        m.prism([(-1.02, 0.0), (-0.62, 0.0), (-0.62, 0.42), (-0.72, 0.38), (-0.92, 0.38), (-1.02, 0.42)], y - 0.05, y + 0.05, M.graphite, axis="y", bevel=0.01)
    return -0.82, -1.50, 0.60


# Joints, hatches and rivets of each launcher, as the plates draw them.
MARKS = {
    "janitor": (seam(-1.86), rivets(-1.95, 24, 0.60, 0.022, -1.02), seam(-0.62), rivets(-0.52, 24, 0.60, 0.022, -1.02), panel(-1.72, -0.80, -28, 22, 0.60, -1.02)),
    "justice": (seam(-0.36), rivets(-0.43, 20, 0.33, 0.017, -0.66), seam(0.64), rivets(0.71, 20, 0.33, 0.017, -0.66), panel(-0.22, 0.46, -30, 12, 0.33, -0.66)),
    "prophet": tuple(seam(y) for y in (-1.10, 0.60, 1.30)),
    "retribution": (seam(0.98), rivets(1.07, 24, 0.50, 0.020, -0.93), seam(2.22), rivets(2.14, 24, 0.50, 0.020, -0.93), panel(1.2, 2.0, -30, 12, 0.50, -0.93), seam(0.42, 0.010)),
    "glm": (),
}


def launcher(p, shape, *names):
    def make():
        M = coat(p, "steel", "black", "graphite", *names)
        if MARKS[shape.__name__]:
            M.steel = worked(p, "body", "steel", *MARKS[shape.__name__])
        if shape in (justice, retribution):
            M.rail = worked(p, "rail", "graphite", pierced(0.26, 0.055, -0.22 if shape is justice else -0.30), ink=0x08090B)
        if shape is glm:
            M.case = worked(p, "case", "white", hatch((-0.60, 0.34), (0.90, 0.78), (1, 2)), pierced(0.25, 0.018, 0.29), pierced(0.25, 0.018, 0.85))
        m = Mesh(p)
        tip = shape(m, M)
        finish([m.object()], tip)
    return make


MODELS = {
    "janitor-missile-array": (launcher("janitor-missile-array", janitor, "amber"), pod([1, 3], "weapon", "JANITOR_MISSILE_ARRAY")),
    "justice-missile-launcher": (launcher("justice-missile-launcher", justice, "olive", "warhead"), pod([1, 3], "weapon", "JUSTICE_MISSILE_LAUNCHER")),
    "prophet-missile-array": (launcher("prophet-missile-array", prophet, "warhead", "chrome"), pod([1, 3], "weapon", "PROPHET_MISSILE_ARRAY", inferred=["underside"])),
    "retribution-missile-launcher": (launcher("retribution-missile-launcher", retribution, "amber"), pod([1, 4], "weapon", "RETRIBUTION_MISSILE_LAUNCHER")),
    "glm-array": (launcher("glm-array", glm, "white", "red", "warhead"), pod([2, 2], "weapon", "GLM_ARRAY", inferred=["chocks under the missile"])),
}
