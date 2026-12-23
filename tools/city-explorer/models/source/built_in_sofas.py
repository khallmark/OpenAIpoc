"""Two sofas between shaped ends that the maps only ever place whole: the
hospital's three-seater and the Space Port's long blue one."""

from seat_parts import *

USES = ["seat_parts.py"]


def wing(k, curve, x, X, mat):
    """A panel under a (y, z) curve that runs from back to front, down to the floor."""
    x, X = sorted((x, X))
    for a, b in zip(curve, curve[1:]):
        mid = ((x + X) / 2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for v in (x, X):
            k.face([(v, a[0], 0), (v, b[0], 0), (v, *b), (v, *a)], mid, mat)
        k.face([(x, *a), (X, *a), (X, *b), (x, *b)], (mid[0], mid[1] - (b[1] - a[1]) * 0.01, mid[2] - 0.5), mat)
    for end, way in ((curve[0], 1), (curve[-1], -1)):
        k.face([(x, end[0], 0), (X, end[0], 0), (X, *end), (x, *end)], ((x + X) / 2, end[0] + way, 1), mat)


def hospital():
    k, name = Seat(), "hospital-sofa"
    arm, edge = flat(f"{name}.arm", 0x418A71, "paint", 0.5, 0.2), leather(f"{name}.edge", 0x8AAEDB)
    red, dark, rear = cloth(f"{name}.cushion", 0xA23465), flat(f"{name}.gap", 0x1C1810), cloth(f"{name}.rear", 0x512830)
    half, inner = 17.5, 15.1
    top = [(-8, 8.4), (-6.6, 8.5), (-5, 7.9), (1, 5.9), (5.6, 4.4), (7.3, 3.5), (7.9, 2.2), (7.2, 0.9), (6.4, 0)]
    for s in SIDES:
        wing(k, [(-8.4, 8), *((y, z - 0.3) for y, z in top[1:6]), (7.6, 2.2)], s * inner, s * half, arm)
        k.rod([(s * (half - 1.25), y - 0.5, max(0.75, z - 0.15)) for y, z in [(-7.6, 8), *top[1:]]], 1.25, edge, 8)
    k.push([(-7, 0), (5.6, 0), (5.6, 2.2), (-7, 2.2)], -inner, inner, dark, (False, False))
    k.push(rounded((-7, 1.8), (7.2, 3.3), 0.6), -inner, inner, arm, (False, False))
    k.push(leaned(rounded((-7, 3), (-5, 8), 0.6), -0.12, 3), -inner, inner, arm, (False, False))
    k.push([(-8.2, 0.6), (-7, 0.6), (-7.4, 7.6), (-8.2, 7.3)], -inner, inner, rear, (False, False))
    wide = inner * 2 / 3
    for i in range(3):
        x = i * wide - inner
        k.slab(rounded((-4.6, 3.1), (6.7, 4.2), 0.5), x + 0.55, x + wide - 0.55, red, 0.5)
        k.slab(leaned(rounded((-5.6, 5.1), (-3.9, 7.7), 0.5), -0.12, 3), x + 0.55, x + wide - 0.55, red, 0.4)
        k.push(leaned([(-5.3, 3.9), (-4.4, 3.9), (-4.4, 5), (-5.3, 5)], -0.12, 3), x + 0.5, x + wide - 0.5, dark)
        if i:
            k.push([(-5.4, 3.1), (6.9, 3.1), (7.1, 3.9), (2, 5), (-5.4, 6)], x - 0.45, x + 0.45, arm)
    k.finish()


def spaceport():
    k, name = Seat(), "spaceport-sofa"
    blue, trim = cloth(f"{name}.seat", 0x34344D), cloth(f"{name}.trim", 0xAA9A86)
    end, under = wood(f"{name}.end", 0x614128, "y"), flat(f"{name}.plinth", 0x1C1810)
    half = 17.4
    curve = [(-7, 8.6), (-6, 8.3), (-4.4, 6.9), (-2, 5.4), (1, 4.4), (4, 3.9), (6, 3.2), (6.8, 2)]
    for s in SIDES:
        wing(k, [(y, z - 0.1) for y, z in curve], s * (half - 2.1), s * (half - 0.5), end)
        k.block((s * (half - 1.3) - 1.2, -7.9, 0), (s * (half - 1.3) + 1.2, -6.2, 9), trim, 0.5)
        k.rod([(s * (half - 1.3), y, z) for y, z in [*curve, (6.6, 0.9), (6.2, 0.6)]], 1.25, trim, 8)
    x = half - 1.8
    k.push([(-5.8, 0), (4.6, 0), (4.6, 1.2), (-5.8, 1.2)], -x, x, under, (False, False))
    k.push(rounded((-6, 1), (6.2, 3.6), 1.1, 2), -x, x, blue, (False, False))
    k.push(leaned(rounded((-6.4, 1.4), (-3.4, 5.6), 0.9), -0.06, 2), -x, x, blue, (False, False))
    k.push(leaned(rounded((-6.5, 5), (-4, 7.4), 1, 2), -0.06, 2), -x, x, blue, (False, False))
    k.finish()


MODELS = {
    "hospital-sofa": entry(hospital, "03F75", "03F76", "03F77", "03F78", "03F79", "03F80"),
    "spaceport-sofa": entry(spaceport, "10F43", "10F44", "10F45", "10F46", "10F47", "10F48", "10F49", "10F50"),
}
