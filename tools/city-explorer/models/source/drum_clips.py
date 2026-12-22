"""Marsec drums: the M4000 clip and the three Auto Cannon clips.

Plates W09 and W13 to W15. One drum, seen from the front along -Y: a face with
bored chambers, a hub, and a skirt cut into fingers over a black core. The big
pictures stretch the face to a point; the line drawings and the M4000 pilot
show it round, so it is round here. Lengths are fractions of the radius."""

from item_parts import *

USES = ["item_parts.py"]


def bored(m, look, front, inner, outer, cells, deep, sides):
    """A flat ring of cells, each with one chamfered chamber.

    cells holds (middle, half angle, hole distance, hole radius) in degrees.
    Returns the rim angles, so the skirt can meet the face."""
    arc, rim = (sides - 4) // 2, []
    mat, wall, dark = look.steel, look.chrome, look.void
    at = lambda a, r, y=front: m.v((r * sin(a), y, r * cos(a)))
    for mid, half, far, size in cells:
        mid, half = math.radians(mid), math.radians(half)
        top = [mid + half * (2 * i / arc - 1) for i in range(arc + 1)]
        rim += top[:-1]
        edge = [(a, outer) for a in top] + [(top[-1], (inner + outer) / 2)] + [(a, inner) for a in top[::-1]] + [(top[0], (inner + outer) / 2)]
        cx, cz = far * sin(mid), far * cos(mid)
        first = math.atan2(outer * sin(top[0]) - cx, outer * cos(top[0]) - cz)
        hole = lambda r, y: [m.v((cx + r * sin(first + i * TAU / sides), y, cz + r * cos(first + i * TAU / sides))) for i in range(sides)]
        m.grid([[at(a, r) for a, r in edge], hole(size + 0.035, front)], mat, wrap=True, smooth=False, flip=True)
        m.grid([hole(size + 0.035, front), hole(size, front + 0.04)], wall, wrap=True, flip=True)
        m.grid([hole(size, front + 0.04), hole(size * 0.96, front + deep)], wall, wrap=True, flip=True)
        m.cap(hole(size * 0.96, front + deep), dark, flip=True)
    return rim


def skirt(m, look, rim, rows):
    """Outer wall through the same angles as the face; rows are (y, radius)."""
    m.grid([[m.v((r * sin(a), y, r * cos(a))) for a in rim] for y, r in rows], look.steel, wrap=True)


def fingers(m, look, spans, start, stop, thick=0.13, segments=2):
    for mid, half in spans:
        a = [math.radians(mid - half + 2 * half * i / segments) for i in range(segments + 1)]
        r = (1 - thick / 2) / (cos(math.radians(half / segments)) ** 0.5)
        strap(m, look.steel, [(r * sin(t), (start + stop) / 2, r * cos(t)) for t in a], (0, 1, 0), stop - start, thick)


def back(m, look, front, rear):
    """Black core behind the fingers, closed by a chrome ring."""
    m.lathe([(front, 0.84), (rear - 0.10, 0.84)], look.black, sides=20)
    m.lathe([(rear - 0.11, 0.74), (rear - 0.05, 0.72), (rear - 0.05, 0.60), (rear - 0.09, 0.58)], look.chrome, sides=20, caps=False, flow=1)


def hub(m, look, front, size, long, bore):
    m.lathe([(front + 0.02, size), (front - long + 0.03, size), (front - long, size - 0.03), (front - long, size - 0.03), (front - long, bore + 0.03),
             (front - long, bore + 0.03), (front - long + 0.03, bore), (front + 0.05, bore)], look.chrome, sides=18, caps=False, flow=-1)
    m.lathe([(front + 0.03, bore), (front + 0.04, 0)], look.void, sides=12, caps=False, flow=-1)


def round_nose(m, mat, x, y, z, size, long, sides=6):
    m.lathe([(y, size), (y - long * 0.45, size * 0.9), (y - long, 0)], mat, at=(x, 0, z), sides=sides, caps=False)


def m4000():
    look = Look("marsec-m4000-gun-clip")
    m = begin("clip", 1.42)
    f, b = -0.58, 0.58
    cells = [c for k in range(4) for c in ((45 + 90 * k, 30, 0.59, 0.27), (90 + 90 * k, 15, 0.74, 0.085))]
    rim = bored(m, look, f, 0.14, 0.93, cells, 0.30, 12)
    skirt(m, look, rim, [(f, 0.93), (f + 0.02, 0.975), (f + 0.08, 1), (f + 0.62, 1)])
    fingers(m, look, [(11.25 + 22.5 * k, 9.6) for k in range(16)], f + 0.60, b, segments=1)
    back(m, look, f + 0.5, b)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        for i in range(5):
            t = i * TAU / 5 + a
            round_nose(m, look.brass, 0.59 * sin(a) + 0.155 * sin(t), f + 0.31, 0.59 * cos(a) + 0.155 * cos(t), 0.075, 0.24, 5)
    m.lathe([(f + 0.02, 0.17), (f - 0.12, 0.165), (f - 0.20, 0.13), (f - 0.25, 0.06), (f - 0.26, 0)], look.chrome, sides=14, caps=False)
    done(m.object())


def armour_piercing():
    look = Look("auto-cannon-ap-clip")
    m = begin("clip", 1.40)
    f, b = -0.55, 0.55
    m.lathe([(f, 0.40), (f, 0.72), (f + 0.03, 0.86), (f + 0.09, 0.95), (f + 0.17, 0.99), (f + 0.24, 1), (f + 0.42, 1), (f + 0.42, 1), (f + 0.42, 0.85)], look.steel, sides=36, caps=False, flow=1)
    hub(m, look, f, 0.43, 0.18, 0.21)
    fingers(m, look, [(15 + 30 * k, 13.2) for k in range(12)], f + 0.40, b)
    # Every second slot stops half way.
    fingers(m, look, [(60 * k, 2.4) for k in range(6)], f + 0.40, f + 0.72, 0.15, 1)
    m.lathe([(f + 0.38, 0.86), (b - 0.12, 0.86)], look.red, sides=20)
    back(m, look, b - 0.2, b)
    done(m.object())


def high_explosive():
    look = Look("auto-cannon-he-clip")
    m = begin("clip", 1.42)
    f, b = -0.5, 0.5
    rim = bored(m, look, f, 0.24, 0.93, [(22.5 + 45 * k, 22.5, 0.62, 0.155) for k in range(8)], 0.24, 10)
    skirt(m, look, rim, [(f, 0.93), (f + 0.02, 0.975), (f + 0.08, 1), (f + 0.36, 1), (f + 0.36, 1), (f + 0.36, 0.84)])
    hub(m, look, f, 0.28, 0.16, 0.13)
    # Eight claws with slanted tips.
    for k in range(8):
        a = [math.radians(45 * k + d) for d in (-12, 0, 12)]
        low, high = f + 0.34, [b, b - 0.06, b - 0.14]
        ring = lambda t, y: [(r * sin(t), y, r * cos(t)) for r in (1, 0.87)]
        cut = [(ring(t, low), ring(t, y)) for t, y in zip(a, high)]
        rings = [[lo[0], hi[0], hi[1], lo[1]] for lo, hi in cut]
        for i in range(4):
            j = (i + 1) % 4
            m.grid([[m.v(r[i]), m.v(r[j])] for r in rings], look.steel, flip=True)
        m.f([m.v(p) for p in rings[0]], look.steel, False)
        m.f([m.v(p) for p in rings[-1][::-1]], look.steel, False)
    back(m, look, f + 0.3, b)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        for s in (-1, 1):
            round_nose(m, look.chrome, 0.62 * sin(a) + s * 0.07 * cos(a), f + 0.25, 0.62 * cos(a) - s * 0.07 * sin(a), 0.07, 0.2, 5)
    done(m.object())


def incendiary():
    look = Look("auto-cannon-in-clip")
    m = begin("clip", 1.18)
    f, b = -0.95, 0.95
    rim = bored(m, look, f, 0.38, 0.93, [(15 + 30 * k, 15, 0.655, 0.105) for k in range(12)], 0.22, 8)
    skirt(m, look, rim, [(f, 0.93), (f + 0.03, 0.98), (f + 0.10, 1), (f + 0.37, 1), (f + 0.37, 1), (f + 0.37, 0.8)])
    hub(m, look, f, 0.41, 0.20, 0.22)
    m.lathe([(f + 0.30, 0.86), (b - 0.38, 0.86)], look.steel, sides=24)
    m.lathe([(b - 0.40, 0.80), (b - 0.40, 1), (b - 0.40, 1), (b - 0.04, 1), (b, 0.95), (b, 0.95), (b, 0.62), (b, 0.62), (b - 0.05, 0.60), (b - 0.05, 0)], look.steel, sides=30, caps=False, flow=1)
    cap = look.new("cap.paint", 0xF2D818, 0.4, 0.0, grime=(0x6A4A08, 0.4))
    for k in range(12):
        a = math.radians(30 * k)
        m.lathe([(f + 0.36, 0.17), (f + 0.36, 0.17), (b - 0.39, 0.17)], look.rust, at=(0.98 * sin(a), 0, 0.98 * cos(a)), sides=8, caps=False)
        m.lathe([(f + 0.355, 0.17), (f + 0.355, 0)], cap, at=(0.98 * sin(a), 0, 0.98 * cos(a)), sides=8, caps=False, flow=-1)
    done(m.object())


REAR = "rear face"
MODELS = {
    "marsec-m4000-gun-clip": entry(m4000, "MARSEC_M4000_GUN_CLIP", REAR),
    "auto-cannon-ap-clip": entry(armour_piercing, "AUTO_CANNON_AP_CLIP", REAR),
    "auto-cannon-he-clip": entry(high_explosive, "AUTO_CANNON_HE_CLIP", REAR),
    "auto-cannon-in-clip": entry(incendiary, "AUTO_CANNON_IN_CLIP", REAR),
}
