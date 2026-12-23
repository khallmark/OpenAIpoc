"""Seats whose back sweeps down into the seat in one curve, piped in dark red.
The armchair stands on the floor. The sofa has a striped fringe, and the Posh
Apartments cover it in a purple and blue check."""

from seat_parts import *

USES = ["seat_parts.py"]
# Back to front: y, z and the share of the half width.
SWEEP = [
    (-6.2, 9.9, 0.55), (-5.95, 9.65, 0.74), (-5.5, 9.0, 0.89), (-4.8, 8.05, 0.97), (-3.8, 6.9, 1), (-2.7, 6, 1), (-1.2, 5.3, 1),
    (0.6, 4.85, 1), (2.8, 4.5, 1), (4.7, 4.25, 1), (5.7, 3.9, 1), (6.2, 3.3, 1), (6.3, 2.4, 1),
]
FULL = 4  # the first row at full width
REAR = -6.9


def checked(n, c, r):
    x, y, z = spot(n)
    a, b = n.math("FLOOR", n.math("DIVIDE", x, 2.27)), n.math("FLOOR", n.math("DIVIDE", n.math("SUBTRACT", y, z), 2.2))
    odd = n.math("FLOORED_MODULO", n.math("ADD", a, b), 2.0)
    return n.mix(odd, c, rgb(0x3851EF)), r, None


def fringed(n, c, r):
    x, y, z = spot(n)
    gap = n.math("LESS_THAN", n.math("FRACT", n.math("DIVIDE", n.math("ADD", x, y), 1.52)), 0.45)
    return n.mix(gap, c, rgb(0x181818)), r, (n.math("MULTIPLY", gap, -1.0), 0.15)


def swoop(name, half, color, custom=None):
    chair = half < 10

    def build():
        k = Seat()
        seat, trim, side = cloth(f"{name}.seat", color, custom), cloth(f"{name}.piping", 0x651818), cloth(f"{name}.side", 0x412414)
        low = 0 if chair else 1.5
        edge = [(half * w if chair else half - (1 - w) * 7.6, y, z) for y, z, w in SWEEP]
        # Three strips: piping, cloth, piping.
        if chair:
            edge.append((half, 6.3, 0.9))
        puff = [0.3] * (len(edge) - 1) + [0]
        rows = [[(-x, y, z), (0.75 - x, y + 0.1, z + h), (x - 0.75, y + 0.1, z + h), (x, y, z)] for (x, y, z), h in zip(edge, puff)]
        for a, b in zip(rows, rows[1:]):
            for j, mat in enumerate((trim, seat, trim)):
                k.face([a[j], a[j + 1], b[j + 1], b[j]], ((a[j][0] + a[j + 1][0]) / 2, a[0][1] - 3, a[0][2] - 3), mat)
        for s in SIDES:
            # The rounded shoulders run straight back; below them the side is flat.
            for a, b in zip(edge[:FULL], edge[1:FULL + 1]):
                k.face([(s * a[0], *a[1:]), (s * b[0], *b[1:]), (s * b[0], REAR, b[2]), (s * a[0], REAR, a[2])], (0, -6, 3), trim)
            line = [(REAR, edge[FULL][2]), *(p[1:] for p in edge[FULL:])]
            k.face([*((s * half, y, z) for y, z in line), (s * half, 6.3, low), (s * half, REAR, low)], (0, 0, 4), side)
        back = [(p[0], REAR, p[2]) for p in edge[:FULL + 1]]
        k.face([*back, (half, REAR, low), (-half, REAR, low), *((-x, y, z) for x, y, z in back[::-1])], (0, 0, 5), side)
        x, y, z = edge[0]
        k.face([(-x, REAR, z), (x, REAR, z), (x - 0.75, y + 0.1, z + 0.3), (0.75 - x, y + 0.1, z + 0.3)], (0, -6, 3), trim)
        for s in SIDES:
            k.face([(s * x, REAR, z), (s * x, y, z), (s * (x - 0.75), y + 0.1, z + 0.3)], (0, -6, 3), trim)
        k.face([(-half, 6.3, low), (half, 6.3, low), (half, 6.3, edge[-1][2]), (half - 0.75, 6.4, edge[-1][2]), (0.75 - half, 6.4, edge[-1][2]), (-half, 6.3, edge[-1][2])], (0, 0, 2), trim)
        if not chair:
            fringe = cloth(f"{name}.fringe", 0x7D3C20, fringed)
            k.push([(-half, REAR), (half, REAR), (half, 6.35), (-half, 6.35)], 0, 1.6, fringe, (False, False), "z")
        k.finish(soft=60)
    return build


MODELS = {
    "swoop-armchair": entry(swoop("swoop-armchair", 7.6, 0x9A4596), "12F94", "12F125", guessed=["back"]),
    "swoop-sofa": entry(swoop("swoop-sofa", 15.9, 0x9A4596), "14F77", "14F78", guessed=["back"]),
    "swoop-sofa-checked": entry(swoop("swoop-sofa-checked", 15.9, 0xA682BA, checked), "15F147", "15F148", guessed=["back", "size of the check"]),
}
