"""Wolfhound APC. Plan from the VSTALAPC equipment screen, side and nose from
the 21STALAG plate. u runs back from the ram, z up from the rear skirt."""

from xcom_craft_parts import *

R = "wolfhound-apc"
RED, CHROME, DARK = (f"{R}.{s}" for s in ("paint", "trim", "dark"))
F = lambda u: 7.75 - u
Z = lambda z: z - 2.6


def vee(m, stations, mat, bevel=0.0):
    """Loft of V-nosed plan sections from the bottom up:
    (z, u at the centre line, u at the side, half width, u of the back)."""
    rows = []
    for z, mid, side, w, back in stations:
        half = [(0.0, mid), (w * 0.55, lerp(mid, side, 0.42)), (w * 0.90, side - 0.10), (w, side + 0.45), (w, lerp(side, back, 0.5)), (w, back - 0.25), (w - 0.25, back)]
        rows.append([(x, F(u), Z(z)) for x, u in half] + [(-x, F(u), Z(z)) for x, u in half[:0:-1]])
    loft(m, rows, mat, smooth=False)


def build():
    paints(R, RUST, seams=(3.2, 1.6), rough=0.46, metal=0.35, wear=0.8, worn=0.75)
    lacquer(f"{R}.lamp.paint", (0xA00808, 0xFF2418), seams=None, wear=0)
    m = Mesh("hull")
    # Ram: a splayed, undercut skirt below the bumper.
    vee(m, [(0.36, 0.02, 1.25, 2.95, 4.2), (0.50, 0.0, 1.25, 3.05, 4.2), (0.80, 0.42, 1.55, 2.85, 4.2), (1.35, 0.78, 1.75, 2.62, 4.2), (1.62, 0.70, 1.60, 2.75, 4.2)], RED)
    # Rear skirt box and the dark sill with its exhaust pipes.
    vee(m, [(0.0, 8.7, 8.7, 3.0, 15.4), (0.12, 8.55, 8.55, 3.12, 15.5), (2.0, 8.55, 8.55, 3.12, 15.5), (2.15, 8.7, 8.7, 3.0, 15.4)], RED)
    m.box((-2.5, -F(3.8), Z(0.45)), (2.5, -F(8.8), Z(1.75)), DARK, 0.08)
    # Lower hull with the lamp recess, then the bonnet that overhangs it.
    vee(m, [(1.55, 1.35, 2.35, 2.72, 15.0), (2.95, 1.45, 2.45, 2.72, 15.0)], DARK)
    vee(m, [(1.9, 3.0, 3.6, 2.98, 15.25), (2.8, 3.0, 3.4, 2.98, 15.2), (3.02, 1.05, 2.05, 2.98, 15.1)], RED)
    vee(m, [(2.98, 0.98, 1.98, 3.0, 15.1), (3.12, 1.05, 2.05, 3.0, 15.1), (3.40, 1.75, 2.7, 2.9, 15.0), (3.62, 2.9, 3.8, 2.74, 15.0), (3.82, 4.6, 5.9, 2.55, 14.9)], RED)
    # Cab and the taller troop box behind it.
    vee(m, [(3.7, 4.45, 5.75, 2.52, 9.6), (3.82, 4.55, 5.85, 2.50, 9.6), (4.72, 5.75, 6.85, 2.10, 9.6), (4.80, 5.95, 7.0, 1.98, 9.6)], RED)
    vee(m, [(3.7, 8.55, 8.9, 2.62, 14.95), (4.7, 8.8, 9.1, 2.52, 14.7), (5.32, 9.15, 9.4, 2.22, 14.35), (5.42, 9.35, 9.6, 2.08, 14.25)], RED)

    def slit(a, b, out, half=0.085, mat=DARK):
        """Horizontal louvre between two points, set into a sloping face."""
        a, b = Vector((a[0], -F(a[1]), Z(a[2]))), Vector((b[0], -F(b[1]), Z(b[2])))
        o = Vector((out[0], -out[1], out[2])).normalized()
        up = (b - a).cross(o).normalized() * half
        rows = [[(p.x, -p.y, p.z) for p in (c + o * h + w for h, w in ((-0.12, -up), (0.035, -up), (0.035, up), (-0.12, up)))] for c in (a, b)]
        loft(m, rows, mat, smooth=False)

    for s in (-1, 1):
        for k in range(3):  # windscreen and side louvres
            t = 0.22 + 0.27 * k
            z = lerp(3.82, 4.72, t)
            c0, e0, w = lerp(4.55, 5.75, t), lerp(5.85, 6.85, t), lerp(2.50, 2.10, t)
            p = lambda x: (s * x, lerp(c0, e0, 0.42 * x / (w * 0.55)) if x < w * 0.55 else lerp(lerp(c0, e0, 0.42), e0 - 0.10, (x - w * 0.55) / (w * 0.35)), z)
            slit(p(0.22), p(w * 0.54), (s * 0.35, 1.0, 1.0))
            slit(p(w * 0.60), p(w * 0.84), (s * 0.7, 1.0, 1.0))
            slit((s * w, e0 + 0.7, z), (s * w, 8.6, z), (s * 1.0, 0, 0.45))
        for z, u in ((4.92, 8.93), (5.12, 9.04)):  # louvres in the step
            slit((s * 0.45, u + 0.06, z), (s * 1.15, u + 0.12, z), (0, 1.0, 0.3), 0.06)
        # Paired headlamps in a chrome-edged eye.
        for x, u, w in ((1.10, 1.52, 0.44), (2.02, 1.95, 0.50)):
            m.xf = Matrix.Translation((s * x, -F(u), Z(2.52))) @ Matrix.Rotation(s * 0.42, 4, "Z")
            lens = [(a, b) for a, b in ring(w, 0.27, 2.8, 20)]
            shell = lambda k, f: [m.v((a * k, f, b * k)) for a, b in lens]
            m.grid([shell(0.92, 0.35), shell(1.08, 0.0), shell(1.08, -0.10), shell(0.90, -0.12), shell(0.88, -0.04)], CHROME, wrap=True, flip=False)
            m.grid([shell(0.90, -0.05), shell(0.6, -0.12), shell(0, -0.15)], f"{R}.lens.trim", wrap=True, flip=False)
            m.xf = Matrix()
        eye = [(0.42, 1.30, 2.40), (0.75, 1.32, 2.86), (1.6, 1.62, 2.99), (2.6, 2.05, 3.0), (2.96, 2.45, 2.98)]
        m.tube([(s * x, -F(u), Z(z)) for x, u, z in eye], 0.075, CHROME, sides=6)
        m.tube([(s * x, -F(u), Z(z)) for x, u, z in ((0.42, 1.30, 2.40), (0.75, 1.30, 2.14), (1.5, 1.55, 2.05))], 0.075, CHROME, sides=6)
        # Bumper halves meet in the middle and wrap round the corner.
        bar = [(0.0, 0.55, 1.88), (0.7, 0.66, 1.88), (1.6, 1.0, 1.88), (2.5, 1.45, 1.88), (2.92, 1.85, 1.88), (3.08, 2.5, 1.88), (3.08, 3.6, 1.88)]
        m.tube([(s * x, -F(u), Z(z)) for x, u, z in bar], lambda t: 0.27 * (1 - 0.35 * smoothstep(0.75, 1, t)), CHROME, sides=12)
        m.tube([(s * 3.04, -F(3.4), Z(1.88)), (s * 3.04, -F(8.7), Z(1.88))], 0.09, CHROME, sides=8)
        m.tube([(s * 3.16, -F(8.8), Z(2.02)), (s * 3.16, -F(15.3), Z(2.02))], 0.06, CHROME, sides=6)
        # Side pipe in red and chrome sleeves.
        for u0, u1, r, mat in ((2.6, 4.6, 0.30, RED), (4.6, 5.5, 0.22, CHROME), (5.5, 7.2, 0.30, RED), (7.2, 8.1, 0.22, CHROME), (8.0, 8.7, 0.30, RED)):
            turned(m, [(F(u0), r), (F(u1), r)], mat, (s * 2.72, 0, Z(1.05)), 14, flow=1)
        # Follow the centre facet of the undercut ram, not the recessed lamp box.
        for z in (0.86, 1.10):
            t = (z - 0.80) / (1.35 - 0.80)
            u, side, w = lerp(0.42, 0.78, t), lerp(1.55, 1.75, t), lerp(2.85, 2.62, t)
            slope = (side - u) * 0.42 / (w * 0.55)
            slit((s * 0.40, u + slope * 0.40, z), (s * 1.43, u + slope * 1.43, z), (s * slope, 1.0, 0.6), 0.05)
        # Roof hatches, tail fins and rear lamps.
        m.box((s * 1.0 - 0.5, -F(9.75), Z(5.36)), (s * 1.0 + 0.5, -F(11.4), Z(5.50)), RED, 0.05)
        upright(m, s * 1.72, [(F(11.6), Z(5.35)), (F(14.2), Z(5.78)), (F(14.6), Z(5.66)), (F(14.5), Z(4.9)), (F(12.4), Z(5.1))], 0.14, RED, 0.05)
        m.box((s * 1.9 - 0.42, -F(14.4), Z(3.3)), (s * 1.9 + 0.42, -F(15.15), Z(4.75)), RED, 0.12)
        for z in (2.45, 4.35):
            m.box((s * 1.95 - 0.26, -F(15.05), Z(z)), (s * 1.95 + 0.26, -F(15.32), Z(z + 0.22)), f"{R}.lamp.paint", 0.03)
    # Rear door.
    m.box((-1.25, -F(14.7), Z(2.3)), (1.25, -F(15.22), Z(4.5)), RED, 0.06)
    m.box((-1.12, -F(15.18), Z(2.42)), (-0.03, -F(15.30), Z(4.38)), RED, 0.04)
    m.box((0.03, -F(15.18), Z(2.42)), (1.12, -F(15.30), Z(4.38)), RED, 0.04)
    m.box((-0.5, -F(15.26), Z(3.3)), (0.5, -F(15.38), Z(3.42)), CHROME, 0.03)

    ob = m.object()
    bake([ob], 1024, occlusion=2.5)
    # Cells (7,8) 2x2 stand on the troop box, (6,11) 4x4 are inside it.
    mounts(ob, {0: (0, F(10.4), Z(5.50)), 1: (0, F(12.7), Z(2.4))}, (0, F(15.4), Z(1.0)))


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_WOLFHOUND_APC"],
                      "slots": {"slot_00": "weapon", "slot_01": "engine"}, "hidden": ["slot_01"],
                      "inferred": ["underside", "rear doors", "sides of the troop box"]})}
USES = ["xcom_craft_parts.py"]
