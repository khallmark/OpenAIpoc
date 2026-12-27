"""Griffon AFV without its turret. Plan from the VTANK equipment screen, side
and front from the 23TANK1 plate. The turret and the engine are separate
equipment. u runs back from the nose, z up from the ground."""

from xcom_craft_parts import *

R = "griffon-afv"
RED, CHROME, DARK, VISOR = (f"{R}.{s}" for s in ("paint", "trim", "dark", "visor"))
STEEL = f"{R}.plate"
LONG, MID = 17.8, 2.9
# Lengths and heights are read off the plate; the sprites show the tank 7%
# longer and 20% taller for its width.
F = lambda u: LONG / 2 - u * 1.07
Z = lambda z: z * 1.2 - MID
TRACK, HALF = 3.8, 1.12  # centre and half width of one track
# Wheels that shape the track: (u, z, radius) of the raised idler, the front
# sprocket and the rear wheel, in city units from the nose and the ground.
IDLER, FRONT, REAR = (1.32, 5.28, 1.30), (2.65, 1.14, 1.14), (16.25, 1.52, 1.52)
AT = lambda u, z: (u - LONG / 2, z - MID)

DECK = 4.1 / 1.2  # 4.1 units above the ground
LINKS = 54  # shoes on one track


def course(shrink=0.0):
    """Tangent path around the three wheels, resampled at an even pitch."""
    pts = []
    for u, z, r in (IDLER, FRONT, REAR):
        r -= shrink
        pts += [(u + r * cos(a * TAU / 64), z + r * sin(a * TAU / 64)) for a in range(64)]
    pts = sorted(set(pts))
    return chain(pts)[:-1] + chain(pts[::-1])[:-1]


def chain(ps):
    """Lower convex hull of points sorted along u."""
    out = []
    for p in ps:
        while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
            out.pop()
        out.append(p)
    return out


def even(path, count):
    pts = [Vector(p) for p in path]
    lens = [(b - a).length for a, b in zip(pts, pts[1:] + pts[:1])]
    step, out, i, left = sum(lens) / count, [], 0, 0.0
    for k in range(count):
        want = k * step
        while left + lens[i] < want - 1e-9:
            left += lens[i]
            i += 1
        a, b = pts[i], pts[(i + 1) % len(pts)]
        d = (b - a).normalized()
        out.append((a + d * (want - left), d))
    return out


def track():
    """Belt and shoes of the left track; the right one is a copy."""
    m = Mesh("track_l")
    x = TRACK
    # Belt under the shoes, so no light shows between them.
    belt = [(p, d) for p, d in even(course(0.16), LINKS)]
    inner = [(p, d) for p, d in even(course(0.34), LINKS)]
    rows = []
    for (p, _), (q, _) in zip(belt, inner):
        rows.append([(x - HALF * 0.86, p), (x + HALF * 0.86, p), (x + HALF * 0.86, q), (x - HALF * 0.86, q)])
    ids = [[m.v((a, *AT(p.x, p.y))) for a, p in row] for row in rows]
    m.grid([*ids, ids[0]], DARK, wrap=True, smooth=False, flip=True)
    # Shoes: one wide bar with a raised pad on each side, as on the plate.
    for p, d in even(course(0.0), LINKS):
        along, out = Vector((0, d.x, d.y)), Vector((0, d.y, -d.x))
        for lo, hi, w, h in ((-HALF, HALF, 0.15, 0.0), (-HALF * 0.62, -HALF * 0.30, 0.25, -0.05), (HALF * 0.30, HALF * 0.62, 0.25, -0.05)):
            brick(m, x + lo, x + hi, Vector((0, *AT(p.x, p.y))), along * w, out, -0.22, h)
    return m.object()


def brick(m, x0, x1, c, along, out, low, high, mat=STEEL):
    """Plain 12 triangle bar; the tracks need too many for chamfers."""
    q = [[m.v(Vector((x, 0, 0)) + c + along * a + out * h) for a, h in ((-1, low), (1, low), (1, high), (-1, high))] for x in (x0, x1)]
    m.grid(q, mat, wrap=True, smooth=False, flip=True)
    m.f(q[0], mat, False)
    m.f(q[1][::-1], mat, False)


def wheel(m, s, u, z, r, teeth=0, faces=(-1, 1), sides=16):
    """Hub, dished rim and chrome cap; teeth reach into the belt. One closed
    drum: the frame plate does not cover every wheel, and the far track shows
    the backs of its wheels. A side without a dish is a flat disc."""
    x = s * TRACK
    profile = []
    for t in (-1, 1):
        w = t * HALF
        half = [(w * 0.6, r), (w * 0.6, r), (w * 0.6, 0)]
        if t in faces:
            half = [(w * 0.6, r), (w * 0.90, r), (w * 0.90, r), (w * 0.74, r * 0.80), (w * 0.74, r * 0.80), (w * 0.74, r * 0.46), (w * 0.74, r * 0.46, CHROME), (w * 1.08, r * 0.40, CHROME), (w * 1.08, r * 0.40, CHROME), (w * 1.12, 0, CHROME)]
            for k in range(teeth):
                a = k * TAU / teeth
                out = Vector((0, cos(a), sin(a)))
                brick(m, x + w * 0.80 - 0.07, x + w * 0.80 + 0.07, Vector((0, *AT(u, z))), Vector((0, -sin(a), cos(a))) * 0.08, out, r * 0.8, r + 0.14)
        # From one end to the other; the doubled stations keep each band's metal.
        profile += half[::-1] if t < 0 else half
    m.lathe(profile, STEEL, axis="x", at=(x, *AT(u, z)), sides=sides, caps=False, flow=1)


def side(m, outline, lo, hi, bevel=0.06, mat=RED):
    m.prism([(-F(u), Z(z)) for u, z in outline], min(lo, hi), max(lo, hi), mat, bevel=bevel)


def build():
    paints(R, rough=0.34, wear=0.7, worn=0.25)
    material(STEEL, 0x2A2A2C, 0.52, 0.85, vary=(0x15130F, 1.4, 0.9), wear=(0x9A968E, 0.8), grime=(0x1B130B, 0.7), bevel=0.05)
    m = Mesh("hull")
    # Hull tub between the tracks: undercut nose, sloped glacis, flat deck.
    side(m, [(1.5, 1.55), (2.7, 0.55), (15.4, 0.55), (16.2, 1.2), (16.2, 2.75), (14.4, 3.25), (6.8, 3.25), (3.2, 2.45), (1.7, 2.1)], -2.62, 2.62)
    # Cab ahead of the turret with a slanted three-part screen.
    m.prism([(-2.05, Z(2.2)), (2.05, Z(2.2)), (1.45, Z(3.62)), (-1.45, Z(3.62))], -F(4.4), -F(6.7), RED, axis="y", bevel=0.08)
    rows = [[(x, F(u), Z(z)) for x, u, z in row] for row in (
        [(-2.05, 6.6, 2.4), (2.05, 6.6, 2.4), (1.45, 6.6, 3.6), (-1.45, 6.6, 3.6)],
        [(-2.05, 3.7, 2.4), (2.05, 3.7, 2.4), (1.45, 5.1, 3.6), (-1.45, 5.1, 3.6)])]
    loft(m, rows, RED, smooth=False)
    glass(m, [(-1.35, 4.02, 2.68), (1.35, 4.02, 2.68), (1.05, 4.78, 3.34), (-1.05, 4.78, 3.34)])
    for s in (-1, 1):
        m.tube([(s * 1.72, -F(4.0), Z(2.62)), (s * 1.32, -F(5.0), Z(3.5))], 0.07, CHROME, sides=6)
    # Deck hatches of the equipment screen, three abreast and then a pair.
    # Their tops are the level the turret of slot 0 stands on.
    for x in (-1.40, 0, 1.40):
        m.box((x - 0.58, -F(7.9), Z(3.2)), (x + 0.58, -F(10.0), Z(DECK)), RED, 0.04)
    for x in (-1.40, 1.40):
        m.box((x - 0.58, -F(11.95), Z(3.2)), (x + 0.58, -F(14.3), Z(DECK)), RED, 0.04)
    # Chrome roll bar with two heavy ends on brackets.
    m.lathe([(-1.5, 0.24), (1.5, 0.24)], CHROME, axis="x", at=(0, -F(0.95), Z(2.05)), sides=14)
    for s in (-1, 1):
        m.lathe([(s * 0.95, 0.22), (s * 0.95, 0.30), (s * 0.98, 0.40), (s * 1.1, 0.42), (s * 2.25, 0.42), (s * 2.5, 0.34), (s * 2.62, 0.15), (s * 2.64, 0)], CHROME, axis="x", at=(0, -F(0.95), Z(2.05)), sides=18, caps=False)
        m.prism([(-F(0.95), Z(1.95)), (-F(0.95), Z(2.75)), (-F(1.35), Z(2.78)), (-F(2.4), Z(2.4)), (-F(2.4), Z(1.8))], s * 1.75 - 0.13, s * 1.75 + 0.13, CHROME, bevel=0.05)
    # Closed rear, plain in every sprite.
    m.box((-2.5, -F(16.0), Z(2.2)), (2.5, -F(16.4), Z(2.45)), DARK, 0.05)

    for s in (-1, 1):
        wheel(m, s, *IDLER[:2], IDLER[2] - 0.30, 12)
        wheel(m, s, *FRONT[:2], FRONT[2] - 0.30, 12)
        wheel(m, s, *REAR[:2], REAR[2] - 0.30, 0, (s,))
        for k in range(6):
            wheel(m, s, 4.55 + 1.84 * k, 0.78, 0.52, 0, (s,), 12)
        # Frame plate that fills the track loop, with the wedge-shaped blister
        # and lamp block of the turret plates on its outer face.
        side(m, [(2.35, 4.5), (3.0, 1.75), (3.9, 1.15), (14.0, 1.15), (14.3, 2.15), (7.0, 3.65)], s * (TRACK - HALF * 0.8), s * (TRACK + HALF * 0.8))
        side(m, [(7.7, 1.9), (7.7, 3.0), (9.0, 3.05), (13.4, 1.95), (9.0, 1.45)], s * (TRACK + HALF * 0.7), s * (TRACK + HALF + 0.16), 0.1)
        side(m, [(7.45, 2.0), (7.45, 3.05), (7.95, 3.05), (7.95, 2.0)], s * (TRACK + HALF * 0.7), s * (TRACK + HALF + 0.28), mat=CHROME)
        # Guard over the rear part of the upper run, with a louvred box and a
        # flap that folds down behind the track.
        side(m, [(6.6, 4.32), (6.6, 4.55), (8.0, 4.42), (15.4, 3.05), (16.5, 2.2), (16.4, 2.05), (15.3, 2.82), (8.0, 4.2)], s * 2.62, s * (TRACK + HALF + 0.16))
        side(m, [(9.4, 4.05), (9.5, 4.42), (12.4, 3.88), (12.7, 3.45)], s * (TRACK - HALF * 0.75), s * (TRACK + HALF * 0.75))
        for k in range(2):
            side(m, [(10.0 + 1.1 * k, 4.2 - 0.2 * k), (10.0 + 1.1 * k, 4.42 - 0.2 * k), (10.5 + 1.1 * k, 4.33 - 0.2 * k), (10.5 + 1.1 * k, 4.1 - 0.2 * k)], s * (TRACK - HALF * 0.6), s * (TRACK + HALF * 0.6), 0.03, DARK)

    ob = m.object()
    belt = track()
    place(belt, "track_r", (-2 * TRACK, 0, 0))
    bake([ob, belt], 1024, occlusion=2, margin=3)
    # The sprites stand the turret 11 units behind the nose, further back than
    # its cells (6,6) 4x4. The engine, cells (6,11) 4x4, is closed in.
    mounts(ob, {0: (0, LONG / 2 - 11.0, 4.1 - MID), 1: (0, F(13.4), Z(1.72))}, (0, F(16.3), Z(1.72)))


def glass(m, corners):
    a, b, c, d = [Vector((x, -F(u), Z(z))) for x, u, z in corners]
    n = (b - a).cross(d - a).normalized()
    n = n if n.y < 0 else -n
    rows = [[(p.x, -p.y, p.z) for p in (q + n * h for q in (a, b, c, d))] for h in (-0.1, 0.07)]
    loft(m, rows, VISOR, smooth=False)


MODELS = {R: (build, {"kind": "craft", "space": "city", "status": "pilot", "covers": ["VEHICLETYPE_GRIFFON_AFV"],
                      "slots": {"slot_00": "weapon", "slot_01": "engine"}, "hidden": ["slot_01"],
                      "inferred": ["underside", "detail of the rear plate"]})}
USES = ["xcom_craft_parts.py"]
