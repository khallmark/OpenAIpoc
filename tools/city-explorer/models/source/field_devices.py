"""Human field devices: both Disruption Shields, the Missile Evasion Matrix and
the Advanced Control System (plates V38, V42 to V44; VEHEQUIP icons 38, 42 to
44). They stand upright on the middle of their underside."""

from equipment_parts import *

USES = ["equipment_parts.py"]
LIGHTS["coal"] = 0xFF6414, 1.2


def web(p):
    """The plain grey sheet between jade plates."""
    material(f"{p}.web.plate", 0x8F8D88, 0.5, 0.4, grime=(0x2A2A2C, 0.4), bevel=0.02)
    return f"{p}.web.plate"


def grid_dots(m, mat, n, r, at, size, axis="z", flow=1):
    """A ring of round holes."""
    for i in range(n):
        a = i * TAU / n
        c = (at[0] + r * cos(a), at[1] + r * sin(a), at[2]) if axis == "z" else (at[0], at[1] + r * cos(a), at[2] + r * sin(a))
        m.lathe([(0.0, size), (flow * 0.004, 0.0)], mat, axis=axis, at=c, sides=6, caps=False, flow=flow)


def petal(m, M, a0, a1, rows, thick, inner):
    """One curved plate of a skirt. rows: [(radius, height, twist)]; the edges
    are grey sheet, the outside jade."""
    n = 5
    ring = lambda d: [[m.v(((r - d) * cos(lerp(a0, a1, i / n) + t), (r - d) * sin(lerp(a0, a1, i / n) + t), z)) for i in range(n + 1)] for r, z, t in rows]
    out, back = ring(0), ring(thick)
    m.grid(out, M.jade)
    m.grid(back, inner, flip=True)
    m.grid([[r[0] for r in back], [r[0] for r in out]], inner, smooth=False, flip=True)
    m.grid([[r[-1] for r in back], [r[-1] for r in out]], inner, smooth=False)
    m.grid([back[0], out[0]], inner, smooth=False)
    m.grid([out[-1], back[-1]], inner, smooth=False)


def small_shield():
    """Four jade petals under a caged stack of coils with four aerials."""
    p = "small-disruption-shield"
    M = coat(p, "jade", "steel", "black", "white", "chrome", "graphite", "coal")
    WEB = web(p)
    m = Mesh(p)
    for i in range(4):
        a = i * TAU / 4
        petal(m, M, a - 0.60, a + 0.60, [(1.34, 0.0, 0.0), (1.10, 0.45, 0.0), (0.90, 0.95, 0.0), (0.76, 1.45, 0.0), (0.68, 1.78, 0.0)], 0.05, WEB)
        # Grey web between two petals.
        m.xf = Matrix.Rotation(a + TAU / 8, 4, "Z")
        m.prism([(0.30, 0.02), (1.42, 0.02), (1.08, 0.60), (0.80, 1.20), (0.66, 1.76), (0.30, 1.76)], -0.025, 0.025, WEB, axis="y", bevel=0)
        m.xf = Matrix()
    m.lathe([(0.05, 0.98), (1.76, 0.55)], M.graphite, axis="z", sides=16)
    m.lathe([(1.74, 0.66), (1.76, 0.72), (1.84, 0.72), (1.86, 0.66), (1.86, 0.40)], M.black, axis="z", sides=24, caps=False, flow=1)
    for i in range(16):
        a = i * TAU / 16
        m.lathe([(1.855, 0.03), (1.88, 0.0)], M.white, axis="z", at=(0.61 * cos(a), 0.61 * sin(a), 0), sides=5, caps=False, flow=1)
    m.lathe([(1.84, 0.33), (2.72, 0.33)], M.coal, axis="z", sides=12, caps=False, flow=1)
    for z in (1.92, 2.20, 2.48):
        # Notched discs.
        n = 24
        ring = lambda h, d: [m.v(((r - d) * cos(i * TAU / n), (r - d) * sin(i * TAU / n), h)) for i, r in ((i, 0.44 if i % 6 else 0.38) for i in range(n))]
        m.grid([ring(z, 0.12), ring(z, 0.01), ring(z + 0.02, 0.0), ring(z + 0.17, 0.0), ring(z + 0.19, 0.01), ring(z + 0.19, 0.12)], M.steel, wrap=True, smooth=False)
    m.lathe([(2.66, 0.36), (2.70, 0.40), (2.70, 0.30), (2.58, 0.28), (2.58, 0.0)], M.steel, axis="z", sides=20, caps=False, flow=1)
    for i in range(4):
        a = (i + 0.5) * TAU / 4
        at = lambda r, z: (r * cos(a), r * sin(a), z)
        m.tube([at(0.58, 1.84), at(0.60, 2.50), at(0.55, 2.60), at(0.42, 2.62)], 0.055, M.black, sides=6, caps=False)
        for z in (2.02, 2.30):
            m.tube([at(0.58, z), at(0.42, z)], 0.04, M.black, sides=5, caps=False)
        m.tube([at(0.57, 2.56), at(0.57, 2.76), at(0.57, 3.20)], lambda t: 0.035 if t < 0.4 else 0.014, M.chrome, sides=5)
    finish([m.object()])


def large_shield():
    """Two jade cones on a belt of glowing ports, with a knurled knob at each end."""
    p = "large-disruption-shield"
    M = coat(p, "jade", "steel", "black", "graphite", "coal")
    m = Mesh(p)
    c = (0, 0, 1.42)
    # The belt.
    m.lathe([(-0.30, 1.22), (0.30, 1.22)], M.black, axis="x", at=c, sides=32, caps=False, flow=1)
    for s in (-1, 1):
        m.lathe([(s * 0.20, 1.20), (s * 0.20, 1.37), (s * 0.27, 1.42), (s * 0.40, 1.42), (s * 0.50, 1.34), (s * 0.50, 1.26)], M.steel, axis="x", at=c, sides=32, caps=False, flow=s)
        m.lathe([(s * 0.48, 1.30), (s * 0.56, 1.26), (s * 1.10, 0.76), (s * 1.50, 0.38)], M.jade, axis="x", at=c, sides=32, caps=False, flow=s)
        m.lathe([(s * 1.46, 0.42), (s * 1.54, 0.40), (s * 1.56, 0.30), (s * 1.74, 0.30)], M.steel, axis="x", at=c, sides=20, caps=False, flow=s)
        n, rows = 48, []
        for x, r, k in ((1.72, 0.30, 0), (1.73, 0.42, 1), (1.78, 0.46, 1), (2.10, 0.46, 1), (2.15, 0.42, 1), (2.16, 0.34, 0), (2.19, 0.30, 0), (2.19, 0.0, 0)):
            rows.append([m.v((s * x, (r - 0.03 * k * (i % 2)) * cos(i * TAU / n), c[2] + (r - 0.03 * k * (i % 2)) * sin(i * TAU / n))) for i in range(n)])
        m.grid(rows, M.steel, wrap=True, smooth=False, flip=s < 0)
    for i in range(10):
        m.xf = Matrix.Translation(c) @ Matrix.Rotation((i + 0.5) * TAU / 10, 4, "X")
        m.lathe([(1.20, 0.265), (1.36, 0.265), (1.38, 0.255), (1.38, 0.155), (1.30, 0.15)], M.steel, axis="z", sides=16, caps=False, flow=1)
        m.box((-0.115, -0.115, 1.22), (0.115, 0.115, 1.315), M.coal, 0)
        for j in range(4):
            # Notches that cut the ring into four, as on the plate.
            a = (j + 0.5) * TAU / 4
            m.grid([[m.v((d * cos(a) - w * sin(a), d * sin(a) + w * cos(a), 1.386)) for w in (-0.034, 0.034)] for d in (0.165, 0.245)], M.black, flip=True)
        m.xf = m.xf @ Matrix.Rotation(TAU / 20, 4, "X")
        for x in (-0.09, 0.0, 0.09):
            m.box((x - 0.025, -0.16, 1.24), (x + 0.025, 0.16, 1.29), M.graphite, 0)
        m.xf = Matrix()
    finish([m.object()])


def evasion():
    """Domed head on a jade drum with four fins and four ball-tipped aerials."""
    p = "missile-evasion-matrix"
    M = coat(p, "jade", "steel", "black", "chrome")
    WEB = web(p)
    m = Mesh(p)
    m.lathe([(0.0, 0.49), (0.66, 0.49)], M.jade, axis="z", sides=24)
    for k in range(3):
        z = 0.62 + 0.13 * k
        m.lathe([(z, 0.48), (z, 0.59), (z + 0.03, 0.61), (z + 0.07, 0.59), (z + 0.07, 0.48)], M.steel, axis="z", sides=28, caps=False, flow=1)
    m.lathe([(0.60, 0.53), (0.98, 0.53)], M.jade, axis="z", sides=24)
    m.lathe([(0.96, 0.55), (0.98, 0.59)] + [(0.98 + 0.58 * sin(t), 0.59 * cos(t)) for t in (pi / 2 * k / 8 for k in range(1, 9))], M.steel, axis="z", sides=28, caps=False, flow=1)
    for i in range(4):
        # Curved jade tail plate on two grey webs.
        m.xf = Matrix.Rotation(i * TAU / 4, 4, "Z")
        prof = [(1.27, 0.0), (0.86, 0.36), (0.47, 0.68)]
        rows = [[m.v((x + 0.05 * cos(u * 1.4), 0.22 * u, z)) for u in (-1, -0.5, 0, 0.5, 1)] for x, z in prof]
        m.grid(rows, M.jade)
        for s in (-1, 1):
            lo, hi = sorted((s * 0.185, s * 0.215))
            m.prism([(0.40, 0.0), (1.27, 0.0), (0.47, 0.68), (0.40, 0.68)], lo, hi, WEB, axis="y", bevel=0)
        m.xf = Matrix.Rotation((i + 0.5) * TAU / 4, 4, "Z")
        d = Vector((0.66, 0, 0.75)).normalized()
        a = Vector((0.0, 0, 0.98)) + d * 0.56
        m.lathe([(0.0, 0.065), (0.03, 0.06), (0.03, 0.0)], M.black, axis="z", at=tuple(a + d * 0.01), sides=8, caps=False, flow=1)
        tip = Vector((1.86 * 0.707, 0, 2.49))
        m.tube([a, tip], 0.022, M.chrome, sides=6, caps=False)
        m.ball(tuple(tip), 0.065, M.steel, sides=10, rings=6)
        m.xf = Matrix()
    finish([m.object()])


def advanced():
    """Eight-sided satin housing with a grille on top and four black units
    plugged in round it. The small view on the plate gives the plan."""
    p, S, H = "advanced-control-system", 0.0308, 1.48
    M = coat(p, "steel", "black", "chrome", "label")

    def studs(n, c, r):
        x = n.new("SeparateXYZ", {0: n.pos}).outputs
        a, b = (n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", v, 0.11)), 0.5) for v in (n.math("ADD", x[0], x[1]), x[2]))
        k = n.math("SUBTRACT", 1.0, n.ramp(n.math("SQRT", n.math("ADD", n.math("MULTIPLY", a, a), n.math("MULTIPLY", b, b))), 0.22, 0.36))
        return n.mix(n.math("MULTIPLY", k, 0.5), c, rgb(0x33343A)), r, (k, 0.015)
    material(f"{p}.unit.dark", 0x121215, 0.55, 0.4, custom=studs, wear=(0x55575E, 0.5), bevel=0.03)
    COATS["satin"] = ("satin.plate", 0x8C878D, 0.45, 0.45, dict(vary=(0x7B7479, 1.0, 0.7), grime=(0x2A282C, 0.4), wear=(0xD8D8DE, 0.6), bevel=0.05))
    SATIN, UNIT = worked(p, "case", "satin", seam(0.0, 0.010, 0), seam(0.16, 0.014, 2), seam(H - 0.36, 0.012, 2)), f"{p}.unit.dark"
    m = Mesh(p)
    at = lambda px, py: ((px - 1296) * S, (py - 148) * S)
    plan = [at(*q) for q in ((1279, 107), (1313, 107), (1327, 138), (1327, 164), (1316, 181), (1276, 181), (1265, 164), (1265, 138))]
    ring = lambda k, z: [m.v((x * k, y * k, z)) for x, y in plan]
    rows = [ring(0.95, 0.0), ring(1.0, 0.05), ring(1.0, H - 0.22), ring(0.95, H - 0.12)]
    m.grid(rows, SATIN, wrap=True, smooth=False)
    m.cap(rows[0], SATIN, flip=True)
    top = [rows[-1], ring(0.90, H - 0.10), ring(0.45, H - 0.03)]
    m.grid(top, SATIN, wrap=True, smooth=False)
    m.cap(top[-1], SATIN)
    # Seam and round grille.
    gx, gy = at(1296, 128)
    m.lathe([(H - 0.10, 0.25), (H + 0.005, 0.25), (H + 0.005, 0.205), (H - 0.02, 0.20, M.black), (H - 0.02, 0.0, M.black)], M.steel, axis="z", at=(gx, gy, 0), sides=20, caps=False, flow=1)
    grid_dots(m, M.steel, 7, 0.13, (gx, gy, H - 0.018), 0.033)
    grid_dots(m, M.steel, 1, 0.0, (gx, gy, H - 0.018), 0.033)
    # Black units: two beside the front, two at the rear corners.
    for s in (-1, 1):
        for px, py, turn, w, d in ((1325, 117, 0, 0.30, 0.44), (1332, 184, 45, 0.24, 0.40)):
            x, y = at(px, py)
            m.xf = Matrix.Translation((s * x, y, 0)) @ Matrix.Rotation(math.radians(-s * turn), 4, "Z")
            m.box((-w, -d, 0.16), (w, d, H - 0.20), UNIT, 0.045)
            m.box((-w * 0.6, -d * 0.7, H - 0.22), (w * 0.6, d * 0.7, H - 0.12), M.black, 0.03)
            m.xf = Matrix()
            # Bright hooks from the housing into the unit.
            for k in range(4):
                z = 0.34 + 0.25 * k
                a = Vector((s * 0.93, at(0, 140)[1] if turn == 0 else at(0, 166)[1], z))
                b = Vector((s * (1.10 if turn == 0 else 1.06), a.y, z))
                c = Vector((b.x, a.y + (-0.30 if turn == 0 else 0.34), z + 0.03))
                m.tube([a, b, c], 0.03, M.chrome, sides=5, caps=False)
    # Maker's plate on the back.
    y = at(0, 181)[1]
    m.box((-0.24, y - 0.02, 0.30), (0.24, y + 0.025, 1.05), M.chrome, 0.01)
    m.box((-0.20, y - 0.02, 0.34), (0.20, y + 0.035, 1.01), M.label, 0)
    finish([m.object()])


MODELS = {
    "small-disruption-shield": (small_shield, pod([2, 2], "general", "SMALL_DISRUPTION_SHIELD", inferred=["underside"])),
    "large-disruption-shield": (large_shield, pod([3, 3], "general", "LARGE_DISRUPTION_SHIELD")),
    "missile-evasion-matrix": (evasion, pod([2, 2], "general", "MISSILE_EVASION_MATRIX", inferred=["underside"])),
    "advanced-control-system": (advanced, pod([2, 2], "general", "ADVANCED_CONTROL_SYSTEM", inferred=["underside", "side that carries the maker's plate"])),
}
