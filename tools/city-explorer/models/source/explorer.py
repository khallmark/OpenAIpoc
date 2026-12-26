"""Explorer. Plan from the VEXPLORE equipment screen, side and nose from the
16EXPLOR plate. u runs back from the nose lamp; height 0 is the chrome nose."""

from xcom_craft_parts import *
from craft_seams_parts import CraftMesh, fitted_nacelle

R = "explorer"
RED, CHROME, DARK, VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
F = lambda u: 8.7 - u


def build():
    paints(R, seams=(2.2, 1.1))
    glow(f"{R}.glow")
    m = CraftMesh("hull")
    hull = Hull([(F(0.5), 0.35, -0.35, 0.30), (F(1.2), 1.05, -0.70, 0.85), (F(2.8), 2.05, -1.10, 1.95), (F(5.0), 2.75, -1.40, 2.75), (F(7.4), 3.10, -1.75, 3.15),
                 (F(9.0), 3.75, -2.00, 3.45), (F(10.8), 4.15, -2.10, 3.55), (F(13.6), 4.15, -2.05, 3.45), (F(15.4), 3.85, -1.80, 3.05), (F(16.4), 3.30, -1.40, 2.50)], 2.5)
    hull.skin(m, RED, F(16.4), F(0.5), 30, 40)
    # Canopy: one bubble from the nose to a rounded arch, on a chrome sill.
    hull.pane(m, lambda s, t: (F(lerp(1.0 + 0.5 * abs(2 * s - 1) ** 2, 7.3 - 2.1 * abs(2 * s - 1) ** 3, t)), (2 * s - 1) * (1.0 + 0.42 * sin(pi * min(1, t * 1.15)))), VISOR, CHROME, 0.10, 24, 14, 0.10)
    # Chrome beak: a band round the nose that runs out along both flanks.
    for s in (-1, 1):
        rows = []
        for k in range(15):
            t = k / 14
            u, a0, a1 = lerp(0.52, 5.6, t), lerp(1.05, 1.62, t ** 0.7), lerp(2.45, 1.70, t ** 0.7)
            o = -0.05 if k in (0, 14) else 0.13 * (1 - t) + 0.03
            rows.append([hull.at(F(u), s * lerp(a0, a1, j / 7), o * (1 - abs(2 * j / 7 - 1) ** 3) - 0.05 * (j in (0, 7))) for j in range(8)])
        m.grid([[m.v((x, -f, z)) for x, f, z in r] for r in rows], CHROME, flip=s < 0)
    turned(m, [(F(1.4), 0), (F(1.4), 0.85), (F(0.8), 0.62), (F(0.45), 0.42), (F(0.2), 0.36), (F(0.2), 0.30)], CHROME, (0, 0, -0.04), 20, caps=False, flow=-1)
    lamp(m, R, 0, F(-0.15), -0.04, 0.36, 0.5, 16)
    # Flared chin scoop.
    mouth(m, R, 0, -2.35, 1.75, 1.75, F(4.9), F(13.5), lean=0.45, power=2.6, bars=8, grow=0.62)

    # Spine: a red hump that carries a small chrome gun fairing.
    hump = Hull([(F(9.0), 0.5, 2.6, 3.5), (F(10.4), 0.95, 2.6, 4.7), (F(12.4), 1.0, 2.6, 5.1), (F(14.6), 0.85, 2.4, 4.9), (F(16.2), 0.5, 2.0, 3.8)], 2.6)
    hump.skin(m, RED, F(16.2), F(9.0), 10, 20)
    turned(m, [(F(12.6), 0.42), (F(10.6), 0.44), (F(10.55), 0.36), (F(10.2), 0.36), (F(10.15), 0.44), (F(9.6), 0.40), (F(9.0), 0.18), (F(8.9), 0)], CHROME, (0, 0, 4.75), 16, flow=-1)
    foil(m, [(-2.0, F(11.6), F(12.9), 4.35, 0.10), (0, F(10.6), F(12.9), 4.6, 0.14), (2.0, F(11.6), F(12.9), 4.35, 0.10)], CHROME)
    upright(m, 0, [(F(13.4), 4.9), (F(14.9), 4.7), (F(15.5), 5.6), (F(14.6), 5.6)], 0.10, CHROME, 0.02)
    # Tail nozzle, built in: the original layout has no engine slot.
    turned(m, [(F(16.1), 1.75), (F(16.9), 1.62), (F(17.2), 1.42), (F(17.2), 1.2), (F(16.6), 1.05)], CHROME, (0, 0, 0.5), 24, caps=False, flow=1)
    turned(m, [(F(16.65), 1.08), (F(16.6), 0)], f"{R}.glow", (0, 0, 0.5), 24, caps=False, flow=1)

    for s in (-1, 1):
        # Upper nacelles sit closer in and further back than the lower pair.
        fitted_nacelle(m, R, s * 5.2, 2.65, F(7.2), F(14.6), 1.36, 2.1, 1.7)
        fitted_nacelle(m, R, s * 5.8, -2.0, F(6.0), F(13.0), 1.42, 2.5, 1.7)
        for z, x in ((2.2, 5.2), (-1.35, 5.8)):  # blended roots
            foil(m, [(s * 3.2, F(8.0), F(15.4), z * 0.55, 1.15), (s * 4.3, F(8.6), F(14.8), z * 0.82, 0.8), (s * x, F(9.0), F(14.0), z, 0.62)], RED)
        # Swept cowl horn over the upper nacelle with a chrome fin.
        horn = Hull([(F(9.4), 0.30, 3.2, 3.9), (F(11.0), 0.62, 3.2, 4.6), (F(12.8), 0.66, 3.2, 5.0), (F(14.3), 0.45, 3.2, 4.8)], 2.4)
        loft(m, [[(s * 5.2 + x, f, z) for x, f, z in (horn.at(F(u), (i + 0.5) * TAU / 18) for i in range(18))] for u in (14.3, 13.6, 12.8, 11.9, 11.0, 10.2, 9.4)], RED)
        upright(m, s * 5.2, [(F(12.6), 4.8), (F(14.2), 4.7), (F(14.8), 5.6), (F(13.8), 5.6)], 0.09, CHROME, 0.02)
        foil(m, [(s * 5.4, F(12.0), F(14.0), 3.7, 0.12), (s * 7.4, F(13.2), F(14.4), 3.9, 0.05)], CHROME)
        # Hinge discs on the outer flanks.
        m.lathe([(s * 6.9, 1.0), (s * 7.45, 1.0), (s * 7.55, 0.9), (s * 7.55, 0.62), (s * 7.45, 0.56), (s * 7.45, 0)], RED, axis="x", at=(0, -F(9.9), -2.0), sides=20, caps=False)
        m.lathe([(s * 7.4, 0.5), (s * 7.62, 0.46), (s * 7.68, 0.3), (s * 7.68, 0)], CHROME, axis="x", at=(0, -F(9.9), -2.0), sides=16, caps=False)

    ob = m.object()
    bake([ob], 1024, occlusion=3)
    # Cells (7,2) 2x3 under the nose, (3,4) and (12,4) 1x4 under the nacelles.
    mounts(ob, {0: (0, F(3.1), -1.15), 1: (5.8, F(8.4), -3.4), 2: (-5.8, F(8.4), -3.4)}, (0, F(17.2), 0.5))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_EXPLORER"],
                      "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "weapon"},
                      "inferred": ["underside", "tail end"]})}
USES = ["xcom_craft_parts.py", "craft_seams_parts.py"]
