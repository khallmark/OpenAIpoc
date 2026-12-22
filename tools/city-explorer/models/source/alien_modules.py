"""Alien devices: Cloaking Field, Teleporter and Dimension Shifter (plates V45
to V47; VEHEQUIP icons 45 to 47). They stand on the middle of their underside.
The Teleporter's icon shows its side, the other two are seen from above."""

from alien_parts import *

USES = ["alien_parts.py", "equipment_parts.py"]
LIGHTS["lime"] = 0x20FF08, 1.2


def bulb(m, mat, rows, sides=18):
    """Skin over ellipses: rows of (y, centre x, half width, centre z, half height)."""
    grid = [[m.v((cx + w * cos(i * TAU / sides), y, cz + h * sin(i * TAU / sides))) for i in range(sides)] for y, cx, w, cz, h in rows]
    m.grid(grid, mat, wrap=True, flip=True)
    m.cap(grid[0], mat, flip=False)
    m.cap(grid[-1], mat, flip=True)


def cloak():
    """Scaly body with a loop at the front, three ribbed arms, a glowing port
    and a block of green crystal."""
    p, S = "cloaking-field", 0.09125
    M = coat(p, "grey_hide", "black", "steel", "graphite", "lime")
    material(f"{p}.crystal.claw", 0x0A260A, 0.3, 0.2, custom=netted(0x2C9A20, 2.2, 0.08, 0.02, 0x041004), bevel=0.03)
    at = lambda px, py: ((21 - px) * S, (py - 32) * S)  # icon pixel to (x, y), seen from above
    Z = 0.95
    m = Mesh(p)
    cx = at(21.5, 0)[0]
    bulb(m, M.grey_hide, [(at(0, py)[1], cx, w, Z, h) for py, w, h in ((21, 0.40, 0.24), (23, 0.50, 0.34), (28, 0.60, 0.46), (34, 0.78, 0.62), (41, 0.86, 0.70), (49, 0.80, 0.66), (55, 0.60, 0.50), (59, 0.36, 0.30), (60.5, 0.14, 0.12))])
    # The loop and the bright needle inside it.
    x0, x1 = cx - 0.38, cx + 0.38
    ya, yb = at(0, 24)[1], at(0, 5.8)[1]
    loop = [(x0, ya, Z)] + [(cx - 0.38 * cos(t), yb - 0.36 * sin(t), Z) for t in (pi * k / 6 for k in range(7))] + [(x1, ya, Z)]
    m.tube(loop, 0.155, M.grey_hide, sides=10, caps=False)
    m.tube([(cx, ya - 0.05, Z), (cx, at(0, 9)[1], Z)], 0.05, M.steel, sides=6)
    m.ball((cx, at(0, 5.0)[1], Z), 0.17, M.steel, sides=10, rings=6)
    # Port on the left with the green light.
    px, py = at(9, 40)
    prof = [(at(12, 0)[0] - 0.25, 0.46, 0.40), (px, 0.44, 0.34), (at(3, 0)[0], 0.46, 0.32), (at(1, 0)[0], 0.47, 0.33)]
    grid = [[m.v((x, py + w * cos(i * TAU / 16), Z + h * sin(i * TAU / 16))) for i in range(16)] for x, w, h in prof]
    m.grid(grid, M.grey_hide, wrap=True)
    x = at(1, 0)[0]
    rim = [[m.v((x + d, py + (0.47 + e) * cos(i * TAU / 16), Z + (0.33 + e) * sin(i * TAU / 16))) for i in range(16)] for d, e in ((-0.04, 0.0), (-0.02, 0.03), (0.03, 0.03), (0.04, -0.03))]
    m.grid(rim, M.steel, wrap=True)
    m.cap(rim[-1], M.lime)
    # Ribbed arms, two of them with green lamps.
    for a, b, lamps in (((14, 31), (4.5, 21), True), ((28, 32), (38.5, 21.5), False), ((13, 50), (4.5, 58.5), True)):
        a, b = Vector((*at(*a), Z)), Vector((*at(*b), Z))
        d = b - a
        n = d.length
        m.xf = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
        m.box((-0.15, -0.20, -0.24), (n - 0.02, 0.20, 0.24), M.black, 0.03)
        for k in range(6):
            t = lerp(0.18, n - 0.10, k / 5)
            m.box((t - 0.05, -0.26, -0.32), (t + 0.05, 0.26, 0.32), M.graphite, 0.035)
        if lamps:
            for z in (-0.13, 0.13):
                m.lathe([(n - 0.06, 0.115), (n, 0.115), (n, 0.09), (n - 0.01, 0.085)], M.steel, axis="x", at=(0, 0, z), sides=10, caps=False, flow=1)
                m.lathe([(n - 0.012, 0.09), (n + 0.01, 0.0)], M.lime, axis="x", at=(0, 0, z), sides=10, caps=False, flow=1)
        m.xf = Matrix()
    # Crystal block under the right rear.
    corners = [at(*q) for q in ((20, 47), (28, 43), (38, 43), (38, 58), (31, 64), (20, 64))]
    m.prism(corners, 0.0, 0.85, f"{p}.crystal.claw", axis="z", bevel=0.05)
    finish([m.object()])


def teleporter():
    """Fluted column through a swollen ring that stands on four webbed feet."""
    p = "teleporter"
    M = coat(p, "green_hide", "vein", "black")
    m = Mesh(p)
    n = 24
    flute = lambda i: 1 - 0.13 * (i % 3 == 0)
    rows = []
    # Above the ring the column rises in thorny tiers.
    tiers = [(1.40 + 0.18 * i + up, w, 1) for i in range(6) for up, w in ((0.0, 0.47), (0.12, 0.55))]
    for z, r, k in ((0.03, 0.34, 0), (0.06, 0.45, 1), (0.60, 0.50, 1), (1.28, 0.52, 1), *tiers, (2.50, 0.46, 1), (2.60, 0.40, 1), (2.62, 0.30, 0), (2.50, 0.24, 0)):
        rows.append([m.v((r * (flute(i) if k else 1) * cos(i * TAU / n), r * (flute(i) if k else 1) * sin(i * TAU / n), z)) for i in range(n)])
    m.grid(rows, M.green_hide, wrap=True)
    m.cap(rows[0], M.green_hide, flip=True)
    m.cap(rows[-1], M.black)
    # The ring, a little uneven like living tissue.
    major, minor, R = 28, 12, 1.08
    ring = []
    for i in range(major):
        a = i * TAU / major
        w = 1 + 0.05 * sin(a * 5 + 0.7)
        ring.append([m.v(((R + 0.33 * w * cos(b)) * cos(a), (R + 0.33 * w * cos(b)) * sin(a), 1.28 + 0.28 * w * sin(b))) for b in (j * TAU / minor for j in range(minor))])
    m.grid(ring + ring[:1], M.green_hide, wrap=True, flip=True)
    m.lathe([(1.20, 0.50), (1.22, 0.86)], M.green_hide, axis="z", sides=20, caps=False, flow=-1)
    m.lathe([(1.36, 0.86), (1.38, 0.50)], M.green_hide, axis="z", sides=20, caps=False, flow=1)
    for i in range(8):
        a = (i + 0.5) * TAU / 8
        at = lambda r, z: (r * cos(a), r * sin(a), z)
        m.tube([at(0.82, 1.40), at(0.82, 2.45), at(0.76, 2.72), at(0.60, 2.88), at(0.44, 2.82), at(0.36, 2.58)], 0.032, M.vein, sides=5, caps=False)
        for z in (1.70, 2.0, 2.3):
            m.tube([at(0.82, z), at(0.46, z - 0.03)], 0.022, M.vein, sides=3, caps=False)
    for i in range(4):
        # A fan that spreads to the floor in folds.
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 4, 4, "Z")
        front, back, k = [], [], 9
        for z, w, x in ((1.12, 0.09, 1.10), (0.70, 0.12, 1.12), (0.35, 0.22, 1.16), (0.12, 0.34, 1.24), (0.0, 0.42, 1.34)):
            fold = lambda j: 0.055 * (1 if j % 2 else -1) * min(1, (w - 0.08) * 5)
            row = [(lerp(-w, w, j / (k - 1)), j) for j in range(k)]
            front.append([m.v((x + 0.07 + fold(j) - 0.25 * u * u, u, z + (0.05 if z == 0 and j % 2 == 0 else 0))) for u, j in row])
            back.append([m.v((x - 0.07 + fold(j) - 0.25 * u * u, u, z + (0.05 if z == 0 and j % 2 == 0 else 0))) for u, j in row])
        loops = [f + b[::-1] for f, b in zip(front, back)]
        m.grid(loops, M.green_hide, wrap=True, flip=True)
        m.grid([front[-1], back[-1]], M.green_hide, flip=True)
        m.xf = Matrix()
    finish([m.object()])


def shifter():
    """Two swollen rings on one axis with a dark ball between them, tied by
    four jointed rods. Feelers curl out of one end."""
    p, R = "dimension-shifter", 1.46
    M = coat(p, "red_hide", "web_hide", "vein", "black")
    m = Mesh(p)
    c = (0, 0, R)
    prof = [(0.62, 0.50), (0.56, 0.72), (0.58, 1.02), (0.72, 1.28), (0.98, 1.43), (1.28, R), (1.60, 1.38), (1.90, 1.16), (2.09, 0.86), (2.145, 0.62), (2.08, 0.42), (1.88, 0.30), (1.50, 0.25)]
    for s in (-1, 1):
        n = 26
        rows = [[m.v((s * x, c[1] + r * (1 + 0.012 * sin(5 * i * TAU / n + 9 * x)) * cos(i * TAU / n), c[2] + r * (1 + 0.012 * sin(5 * i * TAU / n + 9 * x) - (0.012 if r > 1.4 else 0)) * sin(i * TAU / n))) for i in range(n)] for x, r in prof]
        m.grid(rows, M.red_hide, wrap=True, flip=s < 0)
        m.cap(rows[-1], M.black, flip=s < 0)
        m.lathe([(s * 0.63, 0.52), (s * 0.60, 0.0)], M.red_hide, axis="x", at=c, sides=14, caps=False, flow=-s)
    m.ball(c, 0.72, M.web_hide, sides=20, rings=12)
    for i in range(4):
        m.xf = Matrix.Translation(c) @ Matrix.Rotation((i + 0.5) * TAU / 4, 4, "X")
        m.tube([(-0.80, 0, 1.20), (0.0, 0, 1.12), (0.80, 0, 1.20)], 0.055, M.vein, sides=6, caps=False)
        m.ball((0, 0, 1.12), 0.12, M.vein, sides=10, rings=6)
        m.tube([(0, 0, 1.12), (0, 0, 0.66)], 0.055, M.vein, sides=6, caps=False)
        m.xf = Matrix()
    for i in range(10):
        m.xf = Matrix.Translation(c) @ Matrix.Rotation(i * TAU / 10, 4, "X")
        m.tube([(1.62, 0, 0.16), (2.02, 0, 0.18), (2.20, 0, 0.36), (2.23, 0, 0.62), (2.16, 0, 0.86), (1.98, 0, 1.00)], 0.034, M.vein, sides=5, caps=False)
        m.xf = Matrix()
    finish([m.object()])


MODELS = {
    "cloaking-field": (cloak, pod([3, 4], "general", "CLOAKING_FIELD", inferred=["underside", "back of the crystal"])),
    "teleporter": (teleporter, pod([2, 2], "general", "TELEPORTER")),
    "dimension-shifter": (shifter, pod([3, 3], "general", "DIMENSION_SHIFTER", inferred=["far end"])),
}
