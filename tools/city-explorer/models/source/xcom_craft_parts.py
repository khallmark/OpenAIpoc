"""Shared shapes for the X-COM craft. Scripts pass (x, forward, up) and this
file turns forward into Blender's -Y."""

from kit import *


def ring(rx, rz, power=2.0, n=32, foot=None):
    """Superellipse outline [(x, z), ...]; power 2 is round, 4 nearly square.
    foot flattens everything below that height."""
    out = []
    for i in range(n):
        c, s = cos((i + 0.5) * TAU / n), sin((i + 0.5) * TAU / n)
        x = rx * math.copysign(abs(c) ** (2 / power), c)
        z = rz * math.copysign(abs(s) ** (2 / power), s)
        out.append((x, z if foot is None else max(z, foot)))
    return out


def loft(m, rings, mat, ends=(True, True), smooth=True):
    """Skin a list of closed outlines and turn the faces outwards."""
    pts = [[Vector((x, -f, z)) for x, f, z in r] for r in rings]
    n, mid = len(pts[0]), [sum(r, Vector()) / len(r) for r in pts]
    volume = 0
    for a, b, c, d in zip(pts, pts[1:], mid, mid[1:]):
        for i in range(n):
            j = (i + 1) % n
            for p, q, r in ((a[i], a[j], b[j]), (a[i], b[j], b[i]), (c, a[j], a[i]), (d, b[i], b[j])):
                volume += (p - mid[0]).dot((q - mid[0]).cross(r - mid[0]))
    flip = volume < 0
    ids = [[m.v(p) for p in r] for r in pts]
    m.grid(ids, mat, wrap=True, smooth=smooth, flip=flip)
    if ends[0]:
        m.cap(ids[0], mat, flip=not flip)
    if ends[1]:
        m.cap(ids[-1], mat, flip=flip)
    return ids


def body(m, keys, mat, steps, power=2.0, n=32, foot=None, x=0.0, ends=(True, True)):
    """Loft along the craft from [(forward, half width, half height, centre z)]."""
    lo, hi = keys[0][0], keys[-1][0]
    rings = []
    for k in range(steps + 1):
        f = lerp(lo, hi, k / steps)
        rx, rz, z = curve(keys, f)
        rings.append([(x + u, f, z + w) for u, w in ring(max(rx, 0.01), max(rz, 0.01), power, n, foot and foot * rz)])
    return loft(m, rings, mat, ends)


def turned(m, profile, mat, at=(0, 0, 0), sides=20, caps=True, flow=None):
    """Lathe about the direction of travel from [(forward, radius)]."""
    m.lathe([(-f, r) for f, r in profile], mat, at=(at[0], -at[1], at[2]), sides=sides, caps=caps, flow=flow)


def lamp(m, x, f, z, r, mat, depth=0.6, sides=20):
    """Chrome bezel with a domed, ribbed lens."""
    turned(m, [(f - depth, r * 0.9), (f - 0.12, r * 1.08), (f, r * 1.04), (f + 0.02, r * 0.9), (f - 0.10, r * 0.84), (f + 0.06, r * 0.5), (f + 0.10, 0)], mat, (x, 0, z), sides, caps=False)


def mounts(ob, slots, exhaust):
    """Weapon and engine points as {index: (x, forward, up)}, then the exhaust."""
    for i, (x, f, z) in slots.items():
        socket(f"slot_{i:02d}", (x, -f, z), ob, aim=(0, -1, 0))
    socket("exhaust", (exhaust[0], -exhaust[1], exhaust[2]), ob, aim=(0, 1, 0))
