"""Dimension Probe. Plan from the VDIMPROB equipment screen, side and top from
the 15PROBE plate. u runs back from the probe tip; its axis is at height 0."""

from xcom_craft_parts import *

R = "dimension-probe"
RED, CHROME, DARK = (f"{R}.{s}" for s in ("paint", "trim", "dark"))
F = lambda u: 7.4 - u


def build():
    paints(R, seams=(1.8, 0.9), wear=0.3)
    m = Mesh("hull")
    # Needle, chrome sleeve and stepped red collar.
    turned(m, [(F(3.2), 0.24), (F(1.0), 0.20), (F(0.98), 0.24), (F(0.90), 0.24), (F(0.88), 0.09), (F(0.0), 0.0)], CHROME, sides=14, caps=False, flow=-1)
    turned(m, [(F(5.0), 0.95), (F(4.2), 0.72), (F(4.15), 0.62), (F(3.0), 0.42), (F(2.95), 0.34), (F(2.95), 0.2)], RED, sides=22, caps=False, flow=-1)
    # Body: a ridged centre section between lower shoulders.
    hull = Hull([(F(4.0), 0.75, -0.50, 0.55), (F(4.7), 1.55, -0.70, 0.85), (F(5.6), 2.25, -0.82, 1.15), (F(7.2), 2.55, -0.86, 1.45), (F(9.2), 2.45, -0.84, 1.42), (F(10.6), 2.05, -0.74, 1.15), (F(11.3), 1.70, -0.60, 0.90)], 2.4)
    hull.skin(m, RED, F(11.3), F(4.0), 18, 36)
    ridge = Hull([(F(4.3), 1.02, -0.3, 0.80), (F(5.4), 1.58, -0.3, 1.25), (F(7.2), 1.72, -0.3, 1.66), (F(9.2), 1.66, -0.3, 1.62), (F(11.0), 1.38, -0.3, 1.20)], 2.7)
    ridge.skin(m, RED, F(11.0), F(4.3), 14, 32)
    for s in (-1, 1):  # chrome strips along the ridge
        m.tube([(lambda p: (p[0], -p[1], p[2]))(ridge.at(F(lerp(4.5, 10.8, k / 12)), s * 0.72, 0.02)) for k in range(13)], 0.05, CHROME, sides=6)
        ridge.pane(m, lambda a, t: (F(lerp(5.75, 6.9, t) + 0.5 * a), s * (0.16 + 0.55 * a)), DARK, None, 0, 8, 6, 0.02)
        for k in range(6):
            t = (k + 0.5) / 6
            m.tube([(lambda p: (p[0], -p[1], p[2]))(ridge.at(F(lerp(5.75, 6.9, t) + 0.5 * a), s * (0.16 + 0.55 * a), 0.018)) for a in (0.02, 0.35, 0.68, 0.98)], 0.032, RED, sides=6)
    # Dorsal fin behind a chrome spear head.
    upright(m, 0, [(F(6.3), 1.50), (F(8.6), 2.15), (F(11.9), 2.85), (F(11.3), 1.0), (F(10.6), 0.9), (F(7.0), 1.35)], 0.09, RED, 0.03)
    turned(m, [(F(7.6), 0.05), (F(7.2), 0.10), (F(6.5), 0.09), (F(5.9), 0.0)], CHROME, (0, 0, 1.66), 8, caps=False, flow=-1)
    # Slatted tail.
    m.box((-1.45, -F(11.1), -0.45), (1.45, -F(11.55), 0.75), DARK, 0.08)
    slats(m, 1.35, -0.35, 0.65, F(11.3), F(11.65), 5, CHROME, thick=0.045)

    for s in (-1, 1):
        nacelle(m, R, s * 3.36, 0.0, F(5.1), F(10.5), 0.86, 1.35, 1.2)
        foil(m, [(s * 1.8, F(5.6), F(10.4), 0.1, 0.42), (s * 3.3, F(6.2), F(10.0), 0.0, 0.34)], RED)
        # Louvred dark panel on top of the main nacelle.
        for k in range(5):
            m.box((s * 3.36 - 0.36, -F(6.6 + 0.3 * k), 0.70), (s * 3.36 + 0.36, -F(6.82 + 0.3 * k), 0.93), DARK, 0.03)
        # Curved outer fin.
        foil(m, [(s * 3.9, F(6.9), F(9.7), -0.05, 0.20), (s * 4.5, F(7.4), F(9.65), -0.12, 0.15), (s * 5.0, F(8.2), F(9.6), -0.18, 0.09), (s * 5.25, F(9.2), F(9.6), -0.2, 0.04)], RED, CHROME, 0.05)
        # Upper nacelle on a pylon, with a saddle block and a dish.
        x, z = s * 2.25, 2.0
        nacelle(m, R, x, z, F(7.7), F(12.3), 0.50, 0.75, 1.7, 16)
        # Roll the aft edges in over the smaller fluted nozzles.
        for at, u, r, sides in (((x, 0, z), 12.3, 0.50, 16), ((s * 3.36, 0, 0), 10.5, 0.86, 20)):
            turned(m, [(F(u - 0.05), 0.71 * r), (F(u - 0.01), 0.74 * r), (F(u + 0.03), 0.65 * r)], RED, at, sides, caps=False, flow=1)
        upright(m, x, [(F(8.2), 0.7), (F(8.0), 1.8), (F(11.6), 1.8), (F(10.8), 0.7)], 0.22, RED, 0.06)
        upright(m, x, [(F(9.7), 2.35), (F(9.95), 2.72), (F(11.6), 2.72), (F(12.0), 2.35)], 0.24, RED, 0.08)
        m.box((x + s * 0.47 - 0.07, -F(9.4), 1.92), (x + s * 0.47 + 0.07, -F(11.4), 2.12), DARK, 0.03)
        turned(m, [(F(9.05), 0.0), (F(9.0), 0.16), (F(8.7), 0.16), (F(8.65), 0.0)], RED, (x, 0, 2.52), 10, caps=False, flow=-1)
        m.tube([(x, -F(8.85), 2.45), (x, -F(8.85), 3.0), (x, -F(8.70), 3.31)], 0.05, DARK, sides=6)
        m.xf = Matrix.Translation((x, -F(8.62), 3.32)) @ Matrix.Rotation(math.radians(-14), 4, "X")
        m.lathe([(0.10, 0.0), (0.06, 0.24), (-0.08, 0.48), (-0.20, 0.60), (-0.21, 0.57), (-0.10, 0.44), (0.02, 0.22), (0.05, 0.0)], CHROME, axis="y", sides=20, caps=False, flow=-1)
        m.lathe([(0.08, 0.04), (-0.42, 0.03), (-0.44, 0.07), (-0.50, 0.0)], DARK, axis="y", sides=6, caps=False, flow=-1)
        m.xf = Matrix()

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # Cells (7,5) 2x2 lie under the front of the body.
    mounts(ob, {0: (0, F(6.4), -0.82)}, (0, F(11.6), 0.15))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_DIMENSION_PROBE"],
                      "slots": {"slot_00": "weapon"}, "inferred": ["underside", "tail end"]})}
USES = ["xcom_craft_parts.py"]
