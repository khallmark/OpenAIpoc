"""Phoenix Hovercar. Plan from the VPHEONIX equipment screen, side and nose
from the 18PHEONX plate. Forward is measured from the nose, up from the floor;
at() moves both to the middle of the craft."""

from xcom_craft_parts import *

R = "phoenix-hovercar"
RED, CHROME, DARK, VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
CREAM_ = f"{R}.cream.paint"
LONG, MID = 15.8, 1.45
F = lambda u: LONG / 2 - u
Z = lambda z: z - MID


def bubble(m):
    """Canopy: low screen in front, highest a third back, on a chrome rim."""
    rows = []
    for j in range(9):
        t = j / 8 * pi / 2
        row = []
        for i in range(28):
            a = i * TAU / 28
            c, s = cos(a), sin(a)
            # Blunt at the screen, long and narrower at the back.
            u = 7.6 - 2.15 * s if s > 0 else 7.6 - 3.45 * s
            x = 1.72 * math.copysign(abs(c) ** 0.8, c) * (1 if s > 0 else 1 - 0.18 * s * s)
            k = cos(t) ** 0.8
            row.append((x * k, F(7.3 + (u - 7.3) * k), Z(1.95 + 1.2 * sin(t) - (0.1 * (j == 0) + 0.24 * (x / 1.72) ** 2) * k)))
        rows.append(row)
    loft(m, rows, VISOR, ends=(True, False))
    rim = [Vector((x * 1.02, -f, z + 0.22)) for x, f, z in rows[0]]
    m.tube([*rim, rim[0]], 0.075, CHROME, sides=6, caps=False)


def build():
    paints(R, seams=None)
    lacquer(CREAM_, CREAM, seams=None, metal=0.1)
    m = Mesh("hull")
    # Centre body: round nose, long bonnet, flat floor, tapering tail.
    keys = [(F(15.2), 2.15, 0.72, Z(0.80)), (F(13), 2.3, 0.95, Z(0.95)), (F(10), 2.35, 1.10, Z(1.05)), (F(6.5), 2.3, 1.15, Z(1.08)),
            (F(3.6), 2.12, 1.08, Z(1.05)), (F(1.8), 1.78, 0.95, Z(1.0)), (F(0.95), 1.36, 0.82, Z(0.98)), (F(0.50), 0.69, 0.68, Z(0.98))]
    body(m, keys, RED, 26, power=2.5, n=36, foot=-0.86, ends=(True, False))
    # Chrome nose ring with the spoked fan of the plate. It belongs to the
    # hull; the engine in slot 2 sits out of sight behind it.
    turned(m, [(F(0.95), 0.80), (F(0.70), 0.86), (F(0.25), 0.80), (F(0.02), 0.66), (F(0.0), 0.56), (F(0.12), 0.50), (F(0.6), 0.52), (F(0.6), 0.0)], CHROME, (0, 0, Z(0.98)), 28, caps=False)
    turned(m, [(F(0.62), 0.16), (F(0.22), 0.12), (F(0.08), 0)], CHROME, (0, 0, Z(0.98)), 12, caps=False)
    for i in range(10):
        m.xf = Matrix.Translation((0, -F(0.42), Z(0.98))) @ Matrix.Rotation(i * TAU / 10, 4, "Y") @ Matrix.Rotation(0.6, 4, "Z")
        m.box((-0.07, -0.015, 0.10), (0.07, 0.015, 0.53), CHROME, 0.006)
    m.xf = Matrix()
    bubble(m)
    # V badge on the bonnet.
    for s in (-1, 1):
        path = []
        for k in range(9):
            t = k / 8
            x, f = 0.52 * t, F(1.15 + 1.35 * t)
            w, h, z = curve(keys, f)
            path.append((s * x, -f, z + h * (1 - (x / w) ** 2.5) ** 0.4))
        m.tube(path, lambda t: 0.065 * (1 - 0.65 * t), CHROME, sides=8)

    for s in (-1, 1):
        x = s * 2.46
        # Fender: a torpedo from the headlight to the bullet tail light.
        fender = [(F(15.75), 0.10, 0.14, Z(0.95)), (F(15.0), 0.30, 0.34, Z(0.95)), (F(12.5), 0.48, 0.66, Z(0.95)), (F(8.5), 0.72, 0.90, Z(0.98)),
                  (F(4.5), 0.82, 0.92, Z(1.0)), (F(2.0), 0.76, 0.80, Z(0.98)), (F(0.95), 0.64, 0.66, Z(0.95))]
        # The tail fin is drawn out of the fender's crest.
        rows = []
        for k in range(25):
            u = lerp(15.3, 0.95, (k / 24) ** 0.9)
            rx, rz, z = curve(fender, F(u))
            tall = 1.62 * max(0, (u - 6.5) / 8.8) ** 1.5
            rows.append([(x + a * (1 - 0.3 * min(1, tall)), F(u), z + b + tall * max(0, b / rz) ** 5) for a, b in ring(rx, rz, 2.2, 24)])
        loft(m, rows, RED)
        lamp(m, R, x, F(0.75), Z(0.95), 0.60, 0.5)
        # Swept, notched tip of the fin.
        fin = [(-F(13.2), Z(1.6)), (-F(13.2), Z(2.25)), (-F(15.8), Z(3.05)), (-F(15.35), Z(2.3)), (-F(15.6), Z(2.1)), (-F(15.25), Z(1.2))]
        m.prism(fin, x - 0.08, x + 0.08, CHROME, bevel=0.04)
        # Chrome line along the crest.
        m.tube([(x + s * 0.02, -F(u), Z(z)) for u, z in ((1.3, 1.63), (2.8, 1.86), (4.8, 1.95), (7, 1.93), (8.6, 1.86))], 0.045, CHROME, sides=5)
        # Cream skirt that flares out below the fin.
        rows = []
        for k in range(11):
            t = k / 10
            u = lerp(3.6, 15.05, t)
            out = 3.16 + 0.80 * smoothstep(0.25, 1, t) - 0.35 * (1 - t) ** 3
            high = lerp(0.35, 1.0, smoothstep(0, 0.35, t)) - 0.2 * smoothstep(0.6, 1, t)
            rows.append([(s * a, F(u), Z(b)) for a, b in ((2.3, 0.12), (out - 0.12, 0.12), (out, 0.24), (out - 0.10, 0.42), (out - 0.42, high * 0.85), (2.3, high + 0.1))])
        loft(m, rows, CREAM_)
        # Slotted grille below each side of the bonnet and louvres before the screen.
        for k in range(5):
            m.xf = Matrix.Translation((s * 1.15, -F(0.86), Z(0.80 + 0.075 * k))) @ Matrix.Rotation(s * 0.80, 4, "Z")
            m.box((-0.42, -0.10, -0.02), (0.42, 0.10, 0.02), CHROME, 0.008)
        m.xf = Matrix.Translation((s * 1.15, -F(0.90), Z(0.95))) @ Matrix.Rotation(s * 0.80, 4, "Z")
        for a, b in (((-0.5, -0.09, -0.24), (0.5, 0.09, -0.19)), ((-0.5, -0.09, 0.19), (0.5, 0.09, 0.24)), ((-0.5, -0.09, -0.24), (-0.43, 0.09, 0.24)), ((0.43, -0.09, -0.24), (0.5, 0.09, 0.24))):
            m.box(a, b, CHROME, 0.015)
        m.box((-0.46, -0.02, -0.21), (0.46, 0.09, 0.21), DARK, 0.01)
        m.xf = Matrix()
        for k in range(8):
            m.box((s * (0.27 + 0.145 * k) - 0.035, -F(4.72), Z(2.02)), (s * (0.27 + 0.145 * k) + 0.035, -F(5.25), Z(2.24 - 0.003 * k * k)), DARK, 0.012)
    # Tail: bumper bar and the slatted exhaust box between the fins.
    m.box((-2.3, -F(14.9), Z(0.28)), (2.3, -F(15.35), Z(0.62)), CHROME, 0.07)
    m.box((-0.95, -F(13.3), Z(1.05)), (0.95, -F(14.9), Z(1.72)), RED, 0.08)
    for k in range(5):
        m.box((-0.85, -F(14.8), Z(1.14 + 0.11 * k)), (0.85, -F(15.05), Z(1.18 + 0.11 * k)), DARK, 0.01)

    ob = m.object()
    bake([ob], 1024, occlusion=2)
    # Cells (5,1) 1x3 and (10,1) 1x3 lie on the fenders, (7,1) 2x4 on the nose.
    mounts(ob, {0: (2.46, F(2.6), Z(0.16)), 1: (-2.46, F(2.6), Z(0.16)), 2: (0, F(3.1), Z(1.05))}, (0, F(15.05), Z(1.38)))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_PHOENIX_HOVERCAR"],
                      "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "engine"}, "hidden": ["slot_02"],
                      "inferred": ["underside", "weapon mounts below the fenders"]})}
USES = ["xcom_craft_parts.py"]
