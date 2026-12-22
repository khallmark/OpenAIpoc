"""Stormdog. Plan from the VROADWAR equipment screen, side and nose from the
20ROADWR plate. u runs back from the nose, z up from the sill."""

from xcom_craft_parts import *

R = "stormdog"
RED, CHROME, DARK, VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
F = lambda u: 6.35 - u
Z = lambda z: z - 1.1


def build():
    paints(R, seams=None, wear=0.25)
    material(f"{R}.grip", 0x101012, 0.7, 0.0, bevel=0.03)
    m = Mesh("hull")
    # Slab-sided body with a beaked nose; the sill is flat.
    hull = Hull([(F(0.30), 0.55, Z(0.42), Z(1.05)), (F(0.62), 1.45, Z(0.20), Z(1.22)), (F(1.2), 1.95, Z(0.06), Z(1.36)), (F(2.6), 2.16, Z(0.0), Z(1.46)), (F(4.6), 2.22, Z(0.0), Z(1.52)),
                 (F(8.0), 2.26, Z(0.0), Z(1.50)), (F(10.4), 2.22, Z(0.02), Z(1.42)), (F(12.0), 2.10, Z(0.08), Z(1.28)), (F(12.35), 1.95, Z(0.16), Z(1.18))], 4.2)
    hull.skin(m, RED, F(12.35), F(0.30), 34, 44)
    # Bonnet scoop, V badge and nose crease.
    scoop = Hull([(F(1.75), 0.46, Z(1.0), Z(1.62)), (F(2.2), 0.66, Z(1.0), Z(1.72)), (F(3.2), 0.60, Z(1.0), Z(1.66)), (F(4.2), 0.20, Z(1.0), Z(1.50))], 4)
    scoop.skin(m, RED, F(4.2), F(1.75), 8, 20)
    m.box((-0.40, -F(1.70), Z(1.36)), (0.40, -F(1.82), Z(1.54)), DARK, 0.03)
    for s in (-1, 1):
        m.tube([(0, -F(0.70), Z(1.24)), (s * 0.14, -F(1.0), Z(1.37)), (s * 0.40, -F(1.45), Z(1.44))], lambda t: 0.05 * (1 - 0.6 * t), CHROME, sides=5)
    # Cabin: glass all round under a red roof with chrome frames.
    cab = Hull([(F(4.45), 1.45, Z(1.2), Z(1.50)), (F(4.9), 1.72, Z(1.2), Z(1.90)), (F(5.6), 1.80, Z(1.2), Z(2.26)), (F(6.4), 1.80, Z(1.2), Z(2.42)), (F(7.8), 1.78, Z(1.2), Z(2.40)),
                (F(8.7), 1.72, Z(1.2), Z(2.20)), (F(9.5), 1.55, Z(1.2), Z(1.76)), (F(9.9), 1.35, Z(1.2), Z(1.48))], 3.0)
    cab.skin(m, VISOR, F(9.9), F(4.45), 24, 36)
    cab.pane(m, lambda s, t: (F(lerp(5.95 + 0.30 * abs(2 * s - 1) ** 2, 8.45 - 0.2 * abs(2 * s - 1) ** 2, t)), (2 * s - 1) * 0.94), RED, CHROME, 0.045, 20, 8, 0.05)
    to = lambda p: (p[0], -p[1], p[2])
    for s in (-1, 1):
        for a, b in ((6.15, 6.0), (8.3, 8.5)):  # door posts
            m.tube([to(cab.at(F(lerp(a, b, k / 5)), s * lerp(0.92, 1.45, k / 5), 0.02)) for k in range(6)], 0.06, CHROME, sides=6)
    m.tube([to(cab.at(F(4.85 + 0.35 * abs(a) ** 2), a * 1.02, 0.03)) for a in (k / 8 - 1 for k in range(17))], 0.05, CHROME, sides=6)
    m.tube([to(cab.at(F(9.45 - 0.35 * abs(a) ** 2), a * 1.02, 0.03)) for a in (k / 8 - 1 for k in range(17))], 0.05, CHROME, sides=6)

    # Mouth between the lamps: a dark slot with chrome teeth.
    m.box((-1.15, -F(0.42), Z(0.42)), (1.15, -F(0.9), Z(0.82)), DARK, 0.06)
    for k in range(9):
        x = -0.96 + 0.24 * k
        m.box((x - 0.035, -F(0.36 + 0.10 * abs(x)), Z(0.44)), (x + 0.035, -F(0.8), Z(0.80)), CHROME, 0.012)
    for s in (-1, 1):
        # Wing crest that juts over the headlamp and fades into the door.
        rows = []
        for u, x, w, lo, hi in ((0.16, 1.66, 0.40, 1.12, 1.62), (0.30, 1.66, 0.50, 0.92, 1.76), (0.9, 1.68, 0.55, 0.7, 1.80), (2.4, 1.72, 0.52, 0.7, 1.76), (4.2, 1.80, 0.42, 0.7, 1.64), (5.8, 1.88, 0.28, 0.7, 1.50)):
            rows.append([(s * x + a, F(u) + 0.22 * b, Z((lo + hi) / 2) + b) for a, b in ring(w, (hi - lo) / 2, 2.6, 22)])
        loft(m, rows[::-1], RED)
        m.tube([(s * 1.68, -F(u), Z(z)) for u, z in ((0.7, 1.80), (1.8, 1.79), (3.2, 1.72), (4.4, 1.63))], 0.032, CHROME, sides=5)
        lamp(m, R, s * 1.64, F(0.38), Z(0.98), 0.27, 0.4, 16)
        # Bumper blade that sweeps round the corner, with a rubber cone.
        path = [(0.35, 0.40, 0.34), (0.75, 0.24, 0.26), (1.3, 0.26, 0.27), (1.85, 0.55, 0.33), (2.12, 1.0, 0.36), (2.24, 1.9, 0.36)]
        m.tube([(s * x, -F(u), Z(z)) for x, u, z in path], lambda t: 0.17 * (1 - 0.55 * smoothstep(0.55, 1, t)), CHROME, sides=10)
        turned(m, [(F(0.45), 0.26), (F(0.12), 0.21), (F(0.08), 0.20)], CHROME, (s * 0.86, 0, Z(0.42)), 14, caps=False, flow=-1)
        turned(m, [(F(0.10), 0.20), (F(-0.12), 0.13), (F(-0.28), 0)], f"{R}.grip", (s * 0.86, 0, Z(0.42)), 14, caps=False, flow=-1)
        # Rear wing: spat over the wheel line, then the raked fin.
        spat = [(7.3, 2.24, 0.04), (8.2, 2.30, 0.20), (9.6, 2.30, 0.30), (10.8, 2.24, 0.24), (11.7, 2.12, 0.06)]
        loft(m, [[(s * x + a, F(u), Z(0.60) + b) for a, b in ring(w, 0.52, 2.6, 20)] for u, x, w in spat[::-1]], RED)
        fin = [(-F(7.6), Z(1.30)), (-F(9.2), Z(1.56)), (-F(11.4), Z(1.92)), (-F(12.62), Z(2.28)), (-F(12.30), Z(1.62)), (-F(12.42), Z(0.9)), (-F(9.0), Z(1.0))]
        upright(m, s * 1.98, [(-a, b) for a, b in fin], 0.14, RED, 0.07, 0.12 * s)
        upright(m, s * 2.12, [(F(12.38), Z(1.50)), (F(12.78), Z(2.34)), (F(12.58), Z(1.70)), (F(12.66), Z(1.1)), (F(12.44), Z(0.92))], 0.10, CHROME, 0.02, 0.10 * s)
        turned(m, [(F(12.2), 0.24), (F(12.62), 0.24), (F(12.8), 0.14), (F(12.84), 0)], CHROME, (s * 1.98, 0, Z(0.74)), 14, caps=False, flow=1)
    # Tail: bumper bar and a ribbed panel between the fins.
    m.box((-1.7, -F(12.25), Z(0.62)), (1.7, -F(12.44), Z(1.02)), DARK, 0.04)
    slats(m, 1.6, Z(0.62), Z(1.02), F(12.3), F(12.5), 4, CHROME, thick=0.03)
    m.box((-2.1, -F(12.2), Z(0.20)), (2.1, -F(12.70), Z(0.46)), CHROME, 0.09)

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # Cells (7,8) 2x2 lie on the roof, (7,1) 2x4 under the bonnet.
    mounts(ob, {0: (0, F(7.2), Z(2.45)), 1: (0, F(2.6), Z(0.75))}, (0, F(12.6), Z(0.5)))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_STORMDOG"],
                      "slots": {"slot_00": "weapon", "slot_01": "engine"}, "hidden": ["slot_01"],
                      "inferred": ["underside", "tail panel", "centre of the front grille"]})}
USES = ["xcom_craft_parts.py"]
