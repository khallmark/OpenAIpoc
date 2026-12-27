"""Annihilator. Side view from the 11ANNIHA plate drawing, plan from the
VANNIHIL equipment screen, heights checked against the city sprites. The three
weapon bays are empty: the missiles on the plate are fitted equipment."""

from xcom_craft_parts import *
from craft_seams_parts import CraftMesh, fitted_nacelle

R = "annihilator"
RED, CHROME, DARK, VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
BAY = f"{R}.bay.paint"
LONG, MID = 29.0, 7.0
F = lambda u: LONG / 2 - u
Z = lambda z: z - MID

# The hull bends from the flat chin ring up and back into the fuselage. Each
# section joins a front or top point to a back or bottom point:
# (t, u front, z front, u back, z back, half width).
SPINE = [(0, 1.3, 1.7, 7.4, 1.7, 4.05), (1, 1.6, 3.4, 8.2, 2.1, 4.25), (2, 2.4, 5.4, 9.6, 2.7, 4.25), (3, 3.9, 7.4, 11.2, 3.3, 4.1),
         (4, 5.6, 9.6, 12.8, 3.9, 3.95), (5, 7.6, 11.9, 14.4, 4.5, 3.85), (6, 10.4, 13.1, 16.2, 5.0, 3.75), (7, 14.6, 13.2, 18.4, 5.5, 3.55),
         (8, 19.2, 12.7, 20.6, 5.9, 3.2), (9, 23.0, 12.0, 23.0, 6.3, 2.8), (10, 25.8, 11.2, 25.8, 6.9, 2.3)]


def skin(t, a, out=0.0):
    """Point on the hull. a = 0 is the front or top line, pi the belly."""
    uf, zf, ub, zb, wide = curve(SPINE, t)
    c, s = cos(a), sin(a)
    k = 2 / 2.35
    c, s = math.copysign(abs(c) ** k, c), math.copysign(abs(s) ** k, s)
    long = math.hypot(uf - ub, zf - zb) / 2
    c, s = c * (1 + out / long), s * (1 + out / wide)
    return wide * s, F((uf + ub) / 2 + (uf - ub) / 2 * c), Z((zf + zb) / 2 + (zf - zb) / 2 * c)


def to(p):
    return Vector((p[0], -p[1], p[2]))


def visor(m):
    """Wrap-round canopy. Its brow and sill rise and fall as on the plate."""
    reach = 1.62
    brow = lambda a: 2.35 + 0.85 * smoothstep(0.15, 1.0, abs(a) / reach) - 0.75 * smoothstep(0.8, 1.0, abs(a) / reach)
    sill = lambda a: 1.05 - 0.55 * smoothstep(0.1, 0.6, abs(a) / reach) + 1.2 * smoothstep(0.62, 1.0, abs(a) / reach)
    rows = []
    for j in range(9):
        v = j / 8
        edge = j in (0, 8)
        rows.append([m.v(to(skin(lerp(sill(a), brow(a), v), a, -0.12 if edge or abs(a) > reach - 0.01 else 0.10)))
                     for a in (lerp(-reach, reach, i / 24) for i in range(25))])
    # The patch faces forward; its edges sink into the hull.
    m.grid(rows, VISOR, flip=False)
    line = [to(skin(sill(a), a, 0.08)) for a in (lerp(-reach, reach, i / 24) for i in range(25))]
    line += [to(skin(brow(a), a, 0.08)) for a in (lerp(reach, -reach, i / 24) for i in range(25))]
    m.tube([*line, line[0]], 0.14, CHROME, sides=6, caps=False)
    m.tube([to(skin(lerp(sill(0), brow(0), i / 6), 0, 0.10)) for i in range(7)], 0.11, CHROME, sides=6, caps=False)


def intake(m):
    """Slatted mouth above the canopy: a hood that leans out of the hull."""
    def lip(u, z, wide, high, lean):
        # Flat on top, narrower at the chin, as on the plate.
        return [(x * (1 + 0.16 * w / high), F(u - lean * w), Z(z + w)) for x, w in ring(wide, high, 2.8, 28)]
    rows = [lip(9.6, 10.1, 1.9, 1.6, -0.25), lip(6.3, 10.2, 1.95, 1.75, -0.25), lip(5.3, 10.2, 1.85, 1.72, -0.25), lip(5.15, 10.2, 1.66, 1.52, -0.25), lip(6.4, 10.2, 1.5, 1.38, -0.25)]
    loft(m, rows, RED, ends=(False, True))
    for k in range(7):
        w = -1.12 + 0.37 * k
        m.box((-1.62, -F(5.45 + 0.25 * w), Z(10.2 + w - 0.055)), (1.62, -F(6.3 + 0.25 * w), Z(10.2 + w + 0.055)), DARK, 0.02)


def blade(m, root, tip, thick, mat=CHROME):
    """Thin tapered fin; root and tip are ((x, u, z) front, (x, u, z) back)."""
    a, b = [[Vector((x, F(u), Z(z))) for x, u, z in pair] for pair in (root, tip)]
    along = (Vector(b[0]) - Vector(a[0]))
    n = along.cross(a[1] - a[0]).normalized()
    rows = []
    for (p, q), t in ((a, thick), (b, thick * 0.4)):
        rows.append([p, p.lerp(q, 0.3) + n * t, p.lerp(q, 0.8) + n * t * 0.8, q, p.lerp(q, 0.8) - n * t * 0.8, p.lerp(q, 0.3) - n * t])
    loft(m, rows, mat, smooth=False)


def pod(m, s):
    """Weapon housing with an open front. The bay behind it is 3 x 4 cells."""
    x = s * 7.0
    lean = lambda u, z: u + 2.4 * (8.4 - z) / 7.2  # the mouth slopes back to the chin
    outline = [(-1.95, 8.4), (1.95, 8.4), (1.95, 3.6), (1.0, 1.2), (-1.35, 1.2), (-1.95, 3.0)]
    inner = [(-1.6, 7.95), (1.6, 7.95), (1.6, 3.7), (0.82, 1.65), (-1.15, 1.65), (-1.6, 3.15)]
    mid = [(a * 1.0, b) for a, b in outline]
    row = lambda pts, u, k=1.0: [(x + s * a * k, F(lean(u, z) if u < 12 else u), Z(z)) for a, z in pts]
    small = [(a * 0.72, lerp(5.6, z, 0.72)) for a, z in outline]
    rows = [row(small, 21.8), row(outline, 18.5), row(mid, 6.2), row([(a * 0.97, lerp(5, z, 0.97)) for a, z in outline], 6.05), row([(a * 1.02, lerp(5, z, 1.02)) for a, z in inner], 6.05), row(inner, 6.3), row(inner, 12.1)]
    first = len(m.mats)
    loft(m, rows, RED, smooth=False)
    # The walls and the back of the bay: matt, as gloss glares in the rim light.
    for k in [*range(first + 4 * len(outline), first + 6 * len(outline)), len(m.mats) - 1]:
        m.mats[k] = m.slot(BAY)
    # Launch rails on the bay walls and a clamp under its roof.
    for t in (-1, 1):
        for z in (6.9, 5.4, 3.9):
            m.box((x + t * 1.52 - 0.12, -F(lean(6.8, z)), Z(z - 0.08)), (x + t * 1.52 + 0.12, -F(12.2), Z(z + 0.08)), DARK, 0)
    m.box((x - 0.35, -F(7.6), Z(7.62)), (x + 0.35, -F(11.8), Z(8.0)), DARK, 0.05)


def build():
    paints(R, seams=(3.4, 1.7))
    lacquer(BAY, (0x240203, 0x4A0608), seams=None, rough=0.9, metal=0.0, wear=0.1)
    glow(f"{R}.glow")
    m = CraftMesh("hull")
    n = 36
    rows = []
    for k in range(33):
        t = k / 3.2
        rows.append([skin(t, (i + 0.5) * TAU / n) for i in range(n)])
    loft(m, rows, RED, ends=(True, True))
    visor(m)
    intake(m)

    # Chrome chin ring: two rolls with a groove, squared off at the grille.
    def chin(z, grow):
        out = []
        for i in range(32):
            a = (i + 0.5) * TAU / 32
            u = 3.95 - (3.55 + grow) * math.copysign(abs(cos(a)) ** 0.9, cos(a))
            out.append(((4.35 + grow) * math.copysign(abs(sin(a)) ** 0.9, sin(a)), F(max(u, 0.55 - grow)), Z(z)))
        return out
    loft(m, [chin(z, g) for z, g in ((0.35, -0.55), (0.05, -0.15), (0.2, 0.08), (0.62, 0.10), (0.78, -0.06), (0.95, -0.06), (1.1, 0.12), (1.5, 0.05), (1.85, -0.25))], CHROME)
    m.box((-1.75, -F(-0.10), Z(0.12)), (1.75, -F(0.9), Z(0.34)), CHROME, 0.05)
    m.box((-1.75, -F(-0.10), Z(1.10)), (1.75, -F(0.9), Z(1.32)), CHROME, 0.05)
    for k in range(8):
        x = -1.6 + 3.2 * k / 7
        m.box((x - 0.09, -F(-0.16), Z(0.2)), (x + 0.09, -F(0.8), Z(1.25)), CHROME, 0.03)
    for s in (-1, 1):
        lamp(m, R, s * 2.45, F(-0.35), Z(0.78), 0.62, 1.7)
        turned(m, [(F(1.8), 0.4), (F(1.2), 0.66), (F(0.6), 0.70), (F(0.5), 0.60)], CHROME, (s * 2.45, 0, Z(0.78)), 16)

    # Scoop and swept tail fin in one piece on the spine.
    # Start the closed fin behind the slats, inside the scoop's outer wall.
    keys = [(F(17.9), 1.02, 1.12, Z(13.5)), (F(19), 0.95, 1.35, Z(13.4)), (F(22), 0.62, 1.55, Z(13.3)), (F(25), 0.34, 1.30, Z(13.7)), (F(27.5), 0.20, 0.72, Z(14.3)), (F(29.2), 0.10, 0.16, Z(14.8))]
    body(m, keys[::-1], RED, 14, power=2.8, n=20)
    rows = [[(x * g, F(16.6 + d + 0.35 * w), Z(13.5) + w * g) for x, w in ring(1.02, 1.12, 2.8, 20)] for g, d in ((0.98, 2.4), (1.06, 0.0), (1.06, -0.25), (0.86, -0.3), (0.8, 0.9))]
    loft(m, rows, RED)
    for k in range(6):
        w = -0.72 + 0.29 * k
        m.box((-0.86, -F(16.45 + 0.35 * w), Z(13.5 + w - 0.045)), (0.86, -F(17.2 + 0.35 * w), Z(13.5 + w + 0.045)), DARK, 0.015)

    # Tail: one large nozzle, built in, because this craft has no engine slot.
    turned(m, [(F(25.6), 0), (F(25.6), 2.0), (F(26.6), 1.85), (F(27.0), 1.62), (F(27.0), 1.42), (F(26.2), 1.25)], CHROME, (0, 0, Z(8.6)), 28, caps=False, flow=1)
    turned(m, [(F(26.25), 1.27), (F(26.2), 0)], f"{R}.glow", (0, 0, Z(8.6)), 28, caps=False, flow=1)

    for s in (-1, 1):
        # Side barrels beside the intake.
        turned(m, [(F(12.4), 0.42), (F(9.2), 0.42), (F(9.0), 0.27), (F(7.0), 0.27), (F(6.95), 0.36), (F(5.7), 0.36), (F(5.6), 0.24), (F(5.8), 0.2), (F(5.8), 0)], RED, (s * 2.75, 0, Z(10.7)), 14, caps=False, flow=-1)
        for k in range(3):
            turned(m, [(F(8.1 - 0.45 * k), 0.33), (F(7.9 - 0.45 * k), 0.33)], CHROME, (s * 2.75, 0, Z(10.7)), 14)
        # Mid wing from the hull through the pod to the outer nacelle.
        wing = [(2.5, 8.2, 20.0, 8.3, 0.85), (5.0, 8.6, 19.0, 8.0, 0.62), (9.0, 9.4, 18.2, 7.3, 0.55), (12.0, 10.0, 17.6, 6.6, 0.5)]
        rows = []
        for x, front, back, z, t in wing:
            rows.append([(s * x, F(lerp(front, back, c)), Z(z + h * t)) for c, h in ((0, 0), (0.08, 0.7), (0.4, 1), (1, 0.25), (1, -0.25), (0.4, -1), (0.08, -0.7))])
        loft(m, rows, RED, smooth=False)
        # Shoulder that carries the upper nacelle.
        rows = []
        for x, front, back, z, t in ((2.0, 12.0, 23.6, 10.4, 1.55), (3.6, 12.8, 22.8, 10.6, 1.15), (5.2, 13.4, 22.2, 10.8, 0.95), (7.0, 13.8, 21.8, 11.0, 0.9)):
            rows.append([(s * x, F((front + back) / 2 + a), Z(z + b)) for a, b in ring((back - front) / 2, t, 2.6, 20)])
        loft(m, rows, RED)
        fitted_nacelle(m, R, s * 7.0, Z(11.0), F(12.0), F(23.8), 1.85, 1.9)
        m.box((s * 7.0 - 0.7, -F(14.6), Z(12.5)), (s * 7.0 + 0.7, -F(17.8), Z(13.2)), RED, 0.16)
        fitted_nacelle(m, R, s * 12.3, Z(6.1), F(7.6), F(21.4), 2.0, 2.4)
        for k in range(3):  # gills on the outer nacelle
            m.box((s * 12.3 - 0.9 + 0.62 * k, -F(14.6), Z(7.7)), (s * 12.3 - 0.62 + 0.62 * k, -F(17.6), Z(8.62)), CHROME, 0.08)
        x = s * 12.3
        blade(m, ((x, 20.0, 6.9), (x, 23.0, 6.6)), ((x, 23.2, 9.3), (x, 24.6, 9.3)), 0.16)
        for t in (-1, 1):
            blade(m, ((x + t * 0.8, 20.0, 6.1), (x + t * 0.5, 23.0, 6.1)), ((x + t * 2.6, 23.2, 6.0), (x + t * 2.6, 24.6, 6.0)), 0.16)
        # Tail fins splayed down from the fuselage.
        blade(m, ((s * 1.6, 20.0, 7.3), (s * 1.4, 25.4, 7.4)), ((s * 7.2, 25.6, 3.6), (s * 7.0, 28.0, 3.8)), 0.24, RED)
        pod(m, s)

    ob = m.object()
    bake([ob], 1024, occlusion=3, margin=4)
    # Cells (6,0) 4x4 hang from the chin, (1,5) and (12,5) 3x4 in the pods.
    mounts(ob, {0: (0, F(3.95), Z(0.35)), 1: (7.0, F(9.7), Z(7.62)), 2: (-7.0, F(9.7), Z(7.62))}, (0, F(27.0), Z(8.6)))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_ANNIHILATOR"],
                      "slots": {"slot_00": "weapon", "slot_01": "weapon", "slot_02": "weapon"},
                      "inferred": ["underside", "tail end", "inside of the empty weapon bays"]})}
USES = ["xcom_craft_parts.py", "craft_seams_parts.py"]
