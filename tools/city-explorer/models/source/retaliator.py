"""Retaliator. Plan from the VRTLIATR equipment screen, side and nose from the
19RETALI plate, wing droop from the city sprites. u runs back from the nose;
height 0 lies between the upper and lower nacelles."""

from xcom_craft_parts import *

R = "retaliator"
RED, CHROME, DARK, VISOR, PALE = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor", "white.paint"))
F = lambda u: 11.2 - u


def build():
    paints(R, seams=(2.4, 1.2))
    lacquer(PALE, WHITE, seams=(3.0, 1.1), rough=0.26, metal=0.55, wear=0.2)
    glow(f"{R}.glow")
    m = Mesh("hull")
    # Pale cockpit section, then the red spine that rises out of a collar.
    nose = Hull([(F(0.0), 0.25, -0.75, -0.25), (F(0.5), 1.25, -1.25, 0.55), (F(1.8), 2.25, -1.8, 1.75), (F(3.6), 2.9, -2.2, 2.75), (F(5.6), 3.05, -2.5, 3.35), (F(8.0), 2.7, -2.5, 3.5)])
    nose.skin(m, PALE, F(8.0), F(0.0), 16)
    for s in (-1, 1):
        nose.pane(m, lambda a, t: (F(lerp(1.0 + 1.3 * a, 5.5 - 0.3 * a, t)), s * (0.05 + 1.22 * a * (0.72 + 0.28 * sin(pi * t)))), VISOR, CHROME, 0.075, 10, 10)
        nose.pane(m, lambda a, t: (F(lerp(1.25, 2.15, t)), s * (1.48 + 0.22 * a)), DARK, nu=5, nv=6)
    spine = Hull([(F(6.0), 3.0, -2.55, 3.7), (F(7.4), 2.95, -2.75, 4.5), (F(9.5), 2.6, -2.75, 4.95), (F(13), 2.4, -2.5, 4.75), (F(16.5), 2.25, -2.1, 4.1), (F(19.2), 2.1, -1.8, 3.3)])
    spine.skin(m, RED, F(19.2), F(6.0), 18)
    loft(m, [[spine.at(F(u), (i + 0.5) * TAU / 32, o) for i in range(32)] for u, o in ((6.5, -0.1), (6.3, 0.14), (5.75, 0.10), (5.6, -0.12))], RED, (False, False))
    # Slatted chin, pale like the nose above it.
    mouth(m, R, 0, -2.25, 1.75, 1.15, F(2.9), F(9.5), lean=-0.35, bars=0, grow=0.75, hood="white.paint")
    for k in range(6):
        h = -0.82 + 0.27 * k
        w = 1.58 * (1 - abs(h / 1.15) ** 2.8) ** (1 / 2.8)
        f = F(3.05) + 0.35 * h
        m.box((-w, -f, h - 2.29), (w, -f + 0.45, h - 2.21), CHROME, 0.015)

    # Tail: chrome nozzle between two pipes, and a low fin.
    turned(m, [(F(18.9), 1.75), (F(19.6), 1.7), (F(20.1), 1.45), (F(20.1), 1.2), (F(19.5), 1.05)], CHROME, (0, 0, 0.6), 24, caps=False, flow=1)
    turned(m, [(F(19.55), 1.1), (F(19.5), 0)], f"{R}.glow", (0, 0, 0.6), 24, caps=False, flow=1)
    upright(m, 0, [(F(11.6), 4.6), (F(14.2), 5.7), (F(18.6), 5.5), (F(19.6), 4.8), (F(17.5), 3.4)], 0.28, RED, 0.1)
    upright(m, 0, [(F(15.4), 5.6), (F(18.4), 5.4), (F(19.2), 6.0), (F(17.6), 6.1)], 0.2, DARK, 0.06)

    for s in (-1, 1):
        # Pipes along the tail.
        turned(m, [(F(13.6), 0.1), (F(13.9), 0.42), (F(14.6), 0.52), (F(19.4), 0.50), (F(20.0), 0.40), (F(20.0), 0.26), (F(19.5), 0.24), (F(19.5), 0)], CHROME, (s * 0.85, 0, 3.95), 14, caps=False, flow=1)
        # Two nacelles, one above the other, in a common red cheek.
        for z in (1.5, -1.5):
            nacelle(m, R, s * 5.0, z, F(5.6), F(10.6), 1.42, 2.9, 1.0)
            # The plate's chrome cuffs seat the domes inside the red lips.
            at = (s * 5.0, 0, z)
            turned(m, [(F(5.68), 1.37), (F(5.55), 1.37), (F(4.60), 1.29), (F(4.56), 1.20)], CHROME, at, caps=False, flow=-1)
            turned(m, [(F(10.52), 1.01), (F(10.58), 1.04), (F(10.64), 0.94)], RED, at, caps=False, flow=1)
        cheek = [(s * 2.0, 2.5), (s * 5.0, 2.2), (s * 5.5, 0.0), (s * 5.0, -2.2), (s * 2.0, -2.0)]
        m.prism([(a, b) for a, b in cheek], -F(6.4), -F(10.4), RED, axis="y", bevel=0.35)
        # Pale tank beside the spine.
        turned(m, [(F(8.6), 0.0), (F(8.75), 0.5), (F(9.3), 0.95), (F(10.4), 1.2), (F(14.5), 1.15), (F(16.6), 0.75), (F(17.6), 0.2), (F(17.7), 0)], PALE, (s * 2.75, 0, 3.0), 20, caps=False, flow=1)
        # Long pale wing that droops to the tip pod.
        foil(m, [(s * 1.8, F(10.9), F(19.0), 0.7, 0.85), (s * 3.2, F(11.2), F(18.4), 0.25, 0.75), (s * 7.5, F(10.9), F(17.2), -1.35, 0.52), (s * 11.8, F(10.7), F(15.8), -3.0, 0.38), (s * 12.6, F(10.7), F(15.5), -3.3, 0.36)], PALE)
        for k in range(2):  # raised spars
            a, b = (12.2, 11.6) if k == 0 else (15.8, 13.7)
            m.tube([(s * 3.2, -F(a), 0.98 - 0.12 * k), (s * 7.5, -F((a + b) / 2), -0.88 - 0.08 * k), (s * 11.8, -F(b), -2.66 - 0.05 * k)], 0.09, CHROME, sides=5)
        # Tip pod: rounded box, chrome band in the open front, step and aerial.
        x = s * 13.9
        pod = lambda u, wx, wz, z=-3.85: [(x + a, F(u), z + b) for a, b in ring(wx, wz, 4.5, 28)]
        loft(m, [pod(15.6, 1.7, 0.8), pod(15.3, 2.05, 1.12), pod(12, 2.25, 1.3), pod(9.7, 2.2, 1.28), pod(9.45, 2.05, 1.15), pod(9.45, 1.95, 1.0), pod(9.75, 1.9, 0.95)], RED)
        m.box((x - 2.0, -F(9.36), -4.25), (x + 2.0, -F(9.9), -3.55), CHROME, 0.12)
        m.box((x - 1.85, -F(9.33), -3.99), (x + 1.85, -F(9.5), -3.83), RED, 0.03)
        loft(m, [pod(14.6, 1.0, 0.5, -2.45), pod(14.3, 1.35, 0.62, -2.45), pod(10.9, 1.4, 0.62, -2.45), pod(10.5, 1.15, 0.5, -2.5)], RED)
        upright(m, x, [(F(12.2), -2.0), (F(13.6), -2.0), (F(13.7), -0.75), (F(13.0), -0.75)], 0.09, CHROME, 0.02)

    ob = m.object()
    bake([ob], 1024, occlusion=3)
    # Cells (7,1) 2x3 under the chin, (3,4) and (11,4) 2x4 under the nacelles.
    mounts(ob, {0: (0, F(3.6), -3.35), 1: (5.0, F(7.8), -2.85), 2: (-5.0, F(7.8), -2.85)}, (0, F(20.1), 0.6))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_RETALIATOR"],
                      "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "weapon"},
                      "inferred": ["underside", "tail end"]})}
USES = ["xcom_craft_parts.py"]
