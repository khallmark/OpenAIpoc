"""Three-drum Janitor, rail-mounted Justice and framed GLM rack."""

from equipment_parts import *
from missiles import fins, rail, thrusters, MARKS, MODELS as family

USES = ["missiles.py", "equipment_parts.py"]


def janitor():
    """V19 shows three seven-bore drums. Icon 9 supplies the fluted rear housing."""
    p = "janitor-missile-array"
    M = coat(p, "steel", "black", "graphite")
    m = Mesh(p)
    c = (0, 0, -1.02)
    saddle(m, M.black, 0.17, -1.6)
    n, rows = 30, []
    for h, r, flute in [(2.05, 0.60, 0), (2.0, 0.66, 0), (1.8, 0.685, 1), (0.05, 0.685, 1), (-0.05, 0.685, 0), (-0.18, 0.62, 0)]:
        # Both rims meet the half-step rings made by Mesh.lathe.
        row = []
        for i in range(n):
            a = (i + 0.5) * TAU / n
            radius = r - 0.13 * flute * (i % 3 == 0)
            row.append(m.v((radius * cos(a), h, c[2] + radius * sin(a))))
        rows.append(row)
    m.grid(rows, M.steel, wrap=True, flip=False)
    m.lathe([(2.05, 0.60), (2.12, 0.52), (2.12, 0.30), (1.95, 0.26), (1.95, 0.0)], M.steel, at=c, sides=n, caps=False, flow=1)
    m.lathe([(-0.18, 0.62), (-0.24, 0.56), (-0.24, 0.0)], M.steel, at=c, sides=n, caps=False, flow=-1)
    m.box((-0.70, -0.43, -1.28), (0.70, -0.20, -0.76), M.graphite, 0.05)
    drum = Mesh("tube_center")
    drum.lathe([(-0.38, 0.22), (-0.55, 0.22), (-0.58, 0.205), (-1.95, 0.205), (-1.98, 0.22), (-2.16, 0.22), (-2.19, 0.21), (-2.19, 0.0)], M.steel, at=c, sides=24, caps=False)
    for r, a in [(0, 0)] + [(0.13, k * TAU / 6) for k in range(6)]:
        at = (r * cos(a), 0, c[2] + r * sin(a))
        drum.lathe([(-2.18, 0.063), (-2.21, 0.063), (-2.21, 0.055, M.black), (-2.193, 0.051, M.black), (-2.193, 0.0)], M.steel, at=at, sides=12, caps=False, flow=-1)
    center = drum.object()
    place(center, "tube_l", (0.47, 0, 0))
    place(center, "tube_r", (-0.47, 0, 0))
    finish([m.object(), center], (0, -2.21, c[2]))


def justice(m, M):
    """Red nose, olive guidance section, four thrusters and a ribbed bell."""
    c = (0, 0, -0.66)
    y, r = lambda px: (px - 270) * 0.00883, 0.0095
    turned = lambda rows, mat, **k: m.lathe([(y(a), b * r) for a, b in rows], mat, at=c, **{"sides": 20, "caps": False, **k})
    saddle(m, M.black, 1.0, -0.9, deep=0.24)
    rail(m, M, 1.55, -1.60, -0.22)
    turned([(22, 0), (26, 7), (40, 15), (62, 22), (88, 27), (112, 29)], M.warhead, flow=1)
    turned([(112, 29), (113, 30), (206, 30)], M.olive)
    fins(m, c, [(y(150), 28 * r), (y(166), 42 * r), (y(220), 47 * r), (y(214), 28 * r)], M.olive)
    turned([(206, 30), (212, 35), (356, 35), (359, 20)], M.steel)
    turned([(359, 20), (409, 20)], M.olive)
    thrusters(m, M, c, y(352), 24 * r, 38 * r, 46 * 0.00883, 13 * r)
    bell = [(409, 20), (420, 26)]
    for k, w in enumerate((30, 33, 36, 38, 40)):
        bell += [(424 + k * 19, w), (440 + k * 19, w + 2), (441 + k * 19, w - 1)]
    turned(bell + [(518, 41), (518, 37), (500, 30), (450, 12), (450, 0)], M.steel)
    return 0, y(22), c[2]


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
        m.box((x, 0.98, 0.0), (x + 0.12, 1.24, 1.94), M.graphite, 0.02)
        for k in range(7):
            for s in (-1, 1):
                m.lathe([(s * 0.055, 0.06), (s * 0.062, 0.055), (s * 0.062, 0.0)], M.black, axis="x", at=(x + 0.06, 1.11, 0.20 + 0.25 * k), sides=8, caps=False, flow=s)
        m.box((x + 0.02, -0.95, 0.0), (x + 0.10, 1.1, 0.24), M.graphite, 0.02)
        m.box((x, 1.10, 0.02), (x + 0.12, 1.53, 0.16), M.graphite, 0.02)
        m.box((x, 1.41, 0.08), (x + 0.12, 1.53, 1.94), M.graphite, 0.02)
        m.box((x, 1.14, 1.78), (x + 0.12, 1.48, 1.92), M.graphite, 0.02)
        m.tube([(x + 0.06, 1.08, 1.37), (x + 0.06, 0.35, foot + h - 0.02)], 0.035, M.black, sides=6)
    for z in (1.32, 1.76):
        m.box((x0 + 0.10, 1.06, z), (x1 - 0.10, 1.18, z + 0.10), M.graphite, 0.02)
    # Missile on two low chocks.
    c = (-0.82, 0, 0.60)
    m.lathe([(-1.50, 0.0), (-1.46, 0.04), (-1.30, 0.11), (-1.05, 0.18), (-0.80, 0.215), (-0.62, 0.225)], M.warhead, at=c, sides=18, caps=False, flow=1)
    m.lathe([(-0.62, 0.225), (-0.61, 0.23), (1.36, 0.23), (1.40, 0.20), (1.40, 0.14, M.black), (1.25, 0.10, M.black), (1.25, 0.0)], M.white, at=c, sides=18, caps=False)
    fins(m, c, [(0.35, 0.21), (0.85, 0.585), (1.51, 0.585), (1.36, 0.21)], M.white, turn=0.5)
    for y in (-0.35, 0.22):
        m.prism([(-1.02, 0.0), (-0.62, 0.0), (-0.62, 0.42), (-0.72, 0.38), (-0.92, 0.38), (-1.02, 0.42)], y - 0.05, y + 0.05, M.graphite, axis="y", bevel=0.01)
    return -0.82, -1.50, 0.60


def launcher(p, shape, *names):
    def make():
        M = coat(p, "steel", "black", "graphite", *names)
        if shape is justice:
            M.steel = worked(p, "body", "steel", *MARKS["justice"])
            M.rail = worked(p, "rail", "graphite", pierced(0.26, 0.055, -0.22), ink=0x08090B)
        else:
            M.case = worked(p, "case", "white", hatch((-0.60, 0.34), (0.90, 0.78), (1, 2)), pierced(0.25, 0.018, 0.29), pierced(0.25, 0.018, 0.85))
        m = Mesh(p)
        tip = shape(m, M)
        finish([m.object()], tip)
    return make


MODELS = {
    "janitor-missile-array": (janitor, pod([1, 3], "weapon", "JANITOR_MISSILE_ARRAY")),
    "justice-missile-launcher": (launcher("justice-missile-launcher", justice, "olive", "warhead"), family["justice-missile-launcher"][1]),
    "glm-array": (launcher("glm-array", glm, "white", "red", "warhead"), family["glm-array"][1]),
}
