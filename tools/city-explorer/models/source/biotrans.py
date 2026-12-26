"""Biotrans. Plan from the VBIOTRAN equipment screen, side and nose from the
14ATRAN plate. u runs back from the nose cone, z up from the floor; the floor
of the side pods is 0."""

from xcom_craft_parts import *
from craft_seams_parts import CraftMesh

R = "biotrans"
RED, CHROME, DARK, VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
F = lambda u: 6.95 - u
Z = lambda z: z - 1.7


def build():
    paints(R, seams=(2.4, 1.2), wear=0.3)
    material(f"{R}.claw", 0xD27A1C, 0.35, 0.1, bevel=0)
    m = CraftMesh("hull")
    # Bus body with a domed roof and a glazed, sloping face.
    hull = Hull([(F(1.45), 1.35, Z(0.75), Z(1.65)), (F(2.2), 1.85, Z(0.62), Z(2.25)), (F(3.4), 2.20, Z(0.55), Z(3.0)), (F(4.6), 2.34, Z(0.5), Z(3.32)),
                 (F(7.0), 2.40, Z(0.5), Z(3.45)), (F(9.6), 2.34, Z(0.55), Z(3.38)), (F(11.6), 2.05, Z(0.7), Z(3.12)), (F(12.9), 1.62, Z(0.9), Z(2.75))], 3.4)
    hull.skin(m, RED, F(12.9), F(1.45), 26, 40)
    hull.pane(m, lambda s, t: (F(lerp(1.62 + 0.35 * abs(2 * s - 1) ** 3, 3.75 - 0.55 * abs(2 * s - 1) ** 3, t)), (2 * s - 1) * 1.38), VISOR, CHROME, 0.055, 26, 10)
    # Side windows behind the face.
    for s in (-1, 1):
        hull.pane(m, lambda a, t: (F(lerp(4.35, 5.6, a) - 0.25 * (1 - t)), s * lerp(1.35, 0.98, t)), VISOR, CHROME, 0.035, 8, 5, 0.03)
    # Roof scoop with its chrome peak.
    m.box((-0.85, -F(3.75), Z(3.05)), (0.85, -F(5.1), Z(3.62)), RED, 0.14)
    m.box((-0.62, -F(3.55), Z(3.16)), (0.62, -F(3.85), Z(3.40)), CHROME, 0.05)
    m.box((-0.42, -F(4.2), Z(3.55)), (0.42, -F(4.75), Z(3.66)), DARK, 0.04)
    # Tail fin with a bare, notched tip.
    upright(m, 0, [(F(8.4), Z(3.3)), (F(11.0), Z(3.78)), (F(13.1), Z(4.28)), (F(12.9), Z(2.9)), (F(12.2), Z(2.6)), (F(9.0), Z(2.9))], 0.10, RED)
    upright(m, 0, [(F(12.95), Z(4.2)), (F(13.75), Z(4.62)), (F(13.5), Z(4.05)), (F(13.7), Z(3.75)), (F(13.2), Z(3.0)), (F(12.85), Z(3.0))], 0.08, CHROME, 0.03)
    # Rear hatch.
    m.box((-1.25, -F(12.75), Z(1.15)), (1.25, -F(12.98), Z(2.35)), DARK, 0.05)
    m.box((-1.1, -F(12.8), Z(1.28)), (-0.06, -F(13.05), Z(2.22)), RED, 0.04)
    m.box((0.06, -F(12.8), Z(1.28)), (1.1, -F(13.05), Z(2.22)), RED, 0.04)

    # Nose turbine: chrome ring, spokes and a bullet.
    y = Z(0.72)
    turned(m, [(F(2.6), 0), (F(2.6), 0.55), (F(1.7), 0.80), (F(1.2), 0.98), (F(0.8), 0.98), (F(0.62), 0.88), (F(0.62), 0.78), (F(0.8), 0.72), (F(1.35), 0.68)], CHROME, (0, 0, y), 30, caps=False, flow=-1)
    turned(m, [(F(1.3), 0.70), (F(1.3), 0)], DARK, (0, 0, y), 30, caps=False, flow=-1)
    for i in range(10):
        m.xf = Matrix.Translation((0, -F(1.0), y)) @ Matrix.Rotation(i * TAU / 10, 4, "Y")
        m.box((-0.03, -0.12, 0.15), (0.03, 0.16, 0.76), CHROME, 0.01)
    m.xf = Matrix()
    turned(m, [(F(1.3), 0.26), (F(0.7), 0.25), (F(0.3), 0.15), (F(0.0), 0)], CHROME, (0, 0, y), 14, caps=False, flow=-1)

    for s in (-1, 1):
        # Chrome lamp prong that runs from the turbine up beside the cab.
        rows = []
        for u, x, w, lo, hi in ((1.02, 1.86, 0.50, 0.02, 1.42), (1.10, 1.86, 0.56, -0.04, 1.48), (2.0, 1.98, 0.50, 0.12, 1.55), (3.2, 2.12, 0.40, 0.45, 1.75), (4.4, 2.25, 0.25, 0.9, 1.9)):
            rows.append([(s * x + a, F(u) - 0.10 * b, Z((lo + hi) / 2) + b) for a, b in ring(w, (hi - lo) / 2, 4.5, 20)])
        loft(m, rows[::-1], CHROME)
        m.box((s * 1.2 - 0.6, -F(1.35), Z(0.45)), (s * 1.2 + 0.6, -F(2.4), Z(1.0)), CHROME, 0.1)
        for z in (0.38, 1.02):
            lamp(m, R, s * 1.80, F(0.98) - 0.08 * (z - 0.7), Z(z), 0.23, 0.25, 14)
        lamp_x = s * 2.2
        m.ball((lamp_x, -F(1.04), Z(1.1)), 0.10, f"{R}.claw", 8, 6)
        # Side pod: long box with a bulged flank and a stepped tail.
        rows = []
        for u, c, w, lo, hi in ((3.0, 3.20, 0.62, 0.25, 1.62), (3.12, 3.22, 0.74, 0.14, 1.75), (4.2, 3.28, 0.84, 0.02, 1.95), (7.0, 3.30, 0.92, 0.0, 1.98), (10.0, 3.22, 0.86, 0.0, 1.88), (11.4, 3.10, 0.76, 0.0, 1.78),
                                (11.5, 3.08, 0.70, 0.05, 1.45), (13.7, 3.02, 0.70, 0.05, 1.35), (13.85, 3.02, 0.62, 0.12, 1.25)):
            rows.append([(s * c + a, F(u) - 0.16 * b, Z((lo + hi) / 2) + b) for a, b in ring(w, (hi - lo) / 2, 5, 28)])
        loft(m, rows[::-1], RED)
        lamp(m, R, s * 3.24, F(2.92) - 0.05, Z(1.18), 0.30, 0.4, 16)
        # Chrome bumper that wraps the front and runs along the outside.
        path = [(2.55, 3.30, 0.72), (2.75, 2.92, 0.70), (3.75, 2.92, 0.72), (4.08, 3.25, 0.76), (4.18, 4.6, 0.84), (4.30, 7.0, 0.90), (4.14, 9.6, 0.90), (3.92, 11.2, 0.88)]
        m.tube([(s * x, -F(u), Z(z)) for x, u, z in path], lambda t: 0.13 * (1 - 0.5 * smoothstep(0.7, 1, t)), CHROME, sides=8)
        # Root between pod and body.
        m.box((min(s * 2.0, s * 2.7), -F(4.2), Z(0.55)), (max(s * 2.0, s * 2.7), -F(11.0), Z(1.35)), DARK, 0.1)
        # Spotlight and four gills on the shoulder, four roof ports behind.
        lamp(m, R, s * 2.42, F(4.05), Z(2.62), 0.20, 0.55, 12)
        # Close the exposed lamp back and seat it against the curved shoulder.
        turned(m, [(F(4.60), 0.184), (F(4.73), 0.14), (F(4.78), 0)], CHROME,
               (s * 2.42, 0, Z(2.62)), 12, caps=False, flow=1)
        m.box((min(s * 2.0, s * 2.42), -F(4.23), Z(2.49)),
              (max(s * 2.0, s * 2.42), -F(4.58), Z(2.72)), RED, 0.04)
        for k in range(4):
            u = 4.75 + 0.27 * k
            a, b = hull.at(F(u), s * 1.0, 0.03), hull.at(F(u), s * 0.72, 0.03)
            m.tube([(p[0], -p[1], p[2]) for p in (a, hull.at(F(u), s * 0.86, 0.06), b)], 0.05, CHROME, sides=5)
        for k in range(4):
            x, f, z = hull.at(F(6.55 + 0.72 * k), s * 0.98, 0.0)
            m.ball((x, -f, z), (0.24, 0.13, 0.13), CHROME, 10, 6)

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # Cells (7,1) 2x2 hang below the nose turbine.
    mounts(ob, {0: (0, F(2.0), Z(0.12))}, (0, F(13.0), Z(1.7)))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_BIOTRANS"],
                      "slots": {"slot_00": "weapon"}, "inferred": ["underside", "rear hatch"]})}
USES = ["xcom_craft_parts.py", "craft_seams_parts.py"]
