"""Hawk Air Warrior. Plan from the VHAWK equipment screen, form from the 17HAWK
plate, heights and the hidden tail from the city sprites. u runs back from the
nose; the long axis is at height 0."""

from xcom_craft_parts import *

R = "hawk-air-warrior"
RED, CHROME, DARK, PALE, GOLD = (f"{R}.{s}" for s in ("paint", "trim", "dark", "white.paint", "gold.paint"))
# The sprites turn about a point aft of the middle, so the hull sits forward.
F = lambda u: 15.9 - u


def build():
    paints(R, seams=(1.7, 0.85), mark=0.8)
    lacquer(PALE, WHITE, seams=None, rough=0.3, metal=0.1, wear=0.1)
    lacquer(GOLD, (0xC79A08, 0xFFE126), seams=None, rough=0.35, metal=0.1, wear=0.1)
    m = Mesh("hull")
    # Bare nose cone, then the painted bullet that runs into the collar. The
    # bullet starts as a disc behind the shoulder of the cone, which closes it.
    turned(m, [(F(0), 0), (F(0.15), 0.07), (F(2.6), 1.12), (F(3.3), 1.52), (F(3.32), 1.52), (F(3.4), 1.44)], CHROME, sides=36, caps=False, flow=1)
    turned(m, [(F(3.36), 1.38), (F(3.36), 1.50), (F(3.42), 1.58), (F(3.6), 1.66), (F(5.2), 2.32), (F(7.2), 2.96), (F(9.4), 3.42), (F(11.6), 3.66), (F(13.5), 3.7)], RED, sides=36, caps=False, flow=1)

    def hood(u0, u1, r, r1, cut, wall=0.16, back=None):
        """Rolled sleeve whose front edge sweeps back towards the flanks.
        Returns its two open ends: the inner rim of the lip and the tail."""
        rows = []
        for u, k in ((u0 + 1.6, r - wall * 2.4), (u0 + 0.12, r - wall * 1.4), (u0 - 0.02, r - wall * 0.6), (u0 + 0.10, r), (u0 + 0.6, r + 0.05), (lerp(u0, u1, 0.55), r + 0.10), (u1, r1)):
            t = 1 - (u - u0) / (u1 - u0)
            rows.append([(k * cos(a), F(u + cut * max(0, t) * abs(cos(a)) ** 1.6), k * sin(a)) for a in ((i + 0.5) * TAU / 36 for i in range(36))])
        tube_wall(m, rows, RED)
        return rows[0], rows[-1]

    def throat(inner, outer):
        """Dark wall from one ring out to the next, facing forwards. Each
        sleeve is a single skin, so these walls are what closes the hull."""
        a, b = ([Vector((x, -f, z)) for x, f, z in ring] for ring in (inner, outer))
        aft = sum((a[i] - b[i - 1]).cross(b[i] - a[i - 1]).y for i in range(36))
        m.grid([[m.v(p) for p in a], [m.v(p) for p in b]], DARK, wrap=True, flip=aft > 0)

    collar = hood(11.2, 18.6, 4.22, 4.1, 1.5)
    drum = hood(17.0, 26.6, 5.45, 5.35, 2.0)
    # Behind the lip of the collar, from the end of the bullet. Between the
    # sleeves, from the tail of the collar back along the swept lip of the drum.
    throat([(3.7 * cos(a), F(13.5), 3.7 * sin(a)) for a in ((i + 0.5) * TAU / 36 for i in range(36))], collar[0])
    throat(collar[1], drum[0])
    # Chrome band round the drum.
    for u, r in ((20.3, 5.60),):
        turned(m, [(F(u - 0.02), r - 0.2), (F(u), r), (F(u + 0.3), r + 0.02), (F(u + 0.32), r - 0.2)], CHROME, sides=36, caps=False, flow=1)
    # Tail lip and the open duct that holds the engine of slot 3.
    turned(m, [(F(26.4), 5.36), (F(26.5), 5.46), (F(27.0), 5.40), (F(27.1), 5.22), (F(27.0), 5.0), (F(26.8), 4.95)], PALE, sides=36, caps=False, flow=1)
    turned(m, [(F(26.8), 4.95), (F(23.5), 4.5), (F(22.6), 4.0)], RED, sides=36, caps=False, flow=1)
    turned(m, [(F(22.6), 4.0), (F(20.6), 2.6), (F(20.6), 0)], DARK, sides=36, caps=False, flow=1)
    for i in range(16):  # stator vanes
        m.xf = Matrix.Rotation(i * TAU / 16, 4, "Y")
        m.box((-0.05, -F(21.2), 1.2), (0.05, -F(23.4), 4.4), DARK, 0.015)
    m.xf = Matrix()

    # Dorsal pipe: ringed grille in front, pointed tail with its own fin.
    top = 5.35
    turned(m, [(F(16.0), 1.05), (F(16.1), 1.22), (F(17.5), 1.32), (F(21), 1.36), (F(25), 1.12), (F(27.4), 0.55), (F(28.2), 0.18)], RED, (0, 0, top), 22, caps=False, flow=1)
    turned(m, [(F(16.05), 1.02), (F(15.7), 1.12), (F(15.55), 1.20), (F(15.5), 1.32), (F(15.6), 1.42), (F(16.0), 1.42), (F(16.15), 1.2)], PALE, (0, 0, top), 22, caps=False, flow=1)
    turned(m, [(F(16.0), 1.1), (F(16.0), 0)], DARK, (0, 0, top), 22, caps=False, flow=-1)
    for k in range(7):
        x = -0.84 + 0.28 * k
        h = math.sqrt(1.1 - x * x)
        m.box((x - 0.05, -F(15.72), top - h), (x + 0.05, -F(16.1), top + h), RED, 0.01)
    turned(m, [(F(28.1), 0.24), (F(28.3), 0.26), (F(28.5), 0.12), (F(28.5), 0)], CHROME, (0, 0, top), 12, caps=False, flow=1)
    upright(m, 0, [(F(22.4), top + 1.0), (F(26.6), top + 2.25), (F(28.0), top + 2.25), (F(27.2), top + 0.4)], 0.13, RED)
    upright(m, 0, [(F(18.0), 4.2), (F(27.0), 4.2), (F(27.0), 5.3), (F(17.2), 5.3)], 0.5, RED, 0.08)
    # Ventral keel.
    upright(m, 0, [(F(22.2), -5.2), (F(26.8), -5.2), (F(27.6), -7.4), (F(26.3), -7.4)], 0.16, RED)

    for s in (-1, 1):
        # Forward-swept wing with a white leading edge and tip.
        foil(m, [(s * 3.3, F(11.7), F(17.4), 0.0, 0.42), (s * 5.2, F(11.2), F(15.8), -0.75, 0.36), (s * 7.4, F(10.1), F(13.6), -1.75, 0.27), (s * 9.15, F(9.0), F(11.75), -2.58, 0.16)], RED, PALE, 0.07)
        foil(m, [(s * 9.1, F(9.0), F(11.8), -2.55, 0.2), (s * 9.35, F(9.2), F(11.6), -2.66, 0.1)], PALE)
        # Six missiles on short posts above the wings. The plate and the
        # sprites show them whatever is fitted, and no slot covers them.
        for x, u, z in ((5.75, 10.6, -0.98), (7.35, 9.85, -1.73), (8.75, 9.05, -2.40)):
            y = z + 0.72
            m.box((s * x - 0.07, -F(u + 1.1), z - 0.05), (s * x + 0.07, -F(u + 2.0), y - 0.2), DARK, 0.02)
            at = (s * x, 0, y)
            turned(m, [(F(u - 0.35), 0), (F(u), 0.13), (F(u + 0.55), 0.27), (F(u + 0.7), 0.29)], GOLD, at, 12, caps=False, flow=1)
            turned(m, [(F(u + 0.66), 0.27), (F(u + 0.7), 0.31), (F(u + 2.0), 0.36), (F(u + 3.4), 0.36)], DARK, at, 12, caps=False, flow=1)
            for a, b in ((2.0, 2.18), (2.42, 2.60), (3.05, 3.4)):
                turned(m, [(F(u + a), 0.34), (F(u + a + 0.03), 0.40), (F(u + b - 0.03), 0.40), (F(u + b), 0.34)], PALE, at, 12, caps=False, flow=1)
            turned(m, [(F(u + 3.4), 0.36), (F(u + 3.42), 0.2), (F(u + 3.2), 0)], DARK, at, 12, caps=False, flow=1)
        # Swept tail planes low on the drum.
        foil(m, [(s * 4.9, F(20.2), F(25.4), -1.5, 0.34), (s * 7.0, F(22.0), F(26.2), -2.5, 0.26), (s * 8.8, F(23.8), F(26.8), -3.4, 0.17), (s * 9.0, F(24.3), F(26.7), -3.48, 0.05)], RED)

    ob = m.object()
    bake([ob], 1024, occlusion=3)
    # Cells (7,1) 2x3 under the chin, (4,7) and (11,7) 1x4 under the wing
    # roots, (6,12) 4x4 in the tail duct.
    mounts(ob, {0: (0, F(4.6), -2.05), 1: (5.2, F(13.4), -1.08), 2: (-5.2, F(13.4), -1.08), 3: (0, F(22.8), 0)}, (0, F(27.1), 0))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_HAWK_AIR_WARRIOR"],
                      "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "weapon", "slot_03": "engine"},
                      "inferred": ["underside", "inside of the tail duct"]})}
USES = ["xcom_craft_parts.py"]
