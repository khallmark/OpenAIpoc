"""Overstuffed blue leather in a thin pipe frame: a chair, and a loveseat drawn
down a little so that it fits its one tile."""

from seat_parts import *

USES = ["seat_parts.py"]


def bolster(k, path, r, mat):
    """A stuffed roll whose ends round off in two steps."""
    def end(a, b, by):
        a, b = (Vector((x, y, z * TALL)) for x, y, z in (a, b))
        x, y, z = a + (a - b).normalized() * by * r
        return x, y, z / TALL
    first, last = (path[0], path[1]), (path[-1], path[-2])
    points = [end(*first, 0.75), end(*first, 0.5), *path, end(*last, 0.5), end(*last, 0.75)]
    k.rod(points, [r * 0.45, r * 0.8, *[r] * len(path), r * 0.8, r * 0.45], mat, 8, phase=0.5)


def balloon(name, half):
    def build():
        k = Seat()
        blue, pipe, arm = leather(f"{name}.cushion", 0x4D8ADB), metal(f"{name}.frame", 0x61513C, 0.4), half - 2.2
        k.quilt([(5.4, 1.6), (6.5, 2.1), (6.9, 3), (6.6, 4), (5.7, 4.7), (4.2, 5), (-4, 5)], (0, 3), [0.8 - arm, arm - 0.8], blue, 0.8, 0.6)

        def wall(line, z, Z, inside):
            for a, b in zip(line, line[1:]):
                k.face([(*a, z), (*b, z), (*b, Z), (*a, Z)], inside, blue)
        x = half - 1.4
        corner = [(x, -3.8), (x, -5.4), (x - 0.4, -6.3), (x - 1.3, -6.6)]
        wall([*corner, *((-x, y) for x, y in corner[::-1])], 2, 8, (0, -5, 5))
        # One roll goes round the seat as arms and lower back. A fatter one tops the back.
        bolster(k, bend([(arm, 5.2, 5.6), (arm, -3.7, 5.9, 2), (-arm, -3.7, 5.9, 2), (-arm, 5.2, 5.6)], 2), 2.2, blue)
        x = arm - 0.3
        bolster(k, [(-x, -4.5, 8.6), (-x * 0.5, -4.8, 8.9), (0, -4.9, 9), (x * 0.5, -4.8, 8.9), (x, -4.5, 8.6)], 2.45, blue)
        for s in SIDES:
            a, b = s * (arm - 0.9), s * (half - 0.7)
            wall([(a, 5.6), (b - s * 0.9, 5.6), (b - s * 0.25, 5.3), (b, 4.6), (b, -4)], 1.7, 5.3, (s * arm, 0, 3))
            # Behind the gaps between the cushions.
            k.face([(a, -4, 3), (a, 5.4, 3), (a, 5.4, 5.4), (a, -4, 5.4)], (b, 0, 4), blue)
        x = half - 1.4
        k.face([(-x, -4, 4.5), (x, -4, 4.5), (x, -4, 8), (-x, -4, 8)], (0, -6, 6), blue)
        x = half + 0.3
        frame = lambda s: [(s * (half - 1.5), 4.8, 1.8), (s * x, 6.2, 0.4, 0.8), (s * x, -8, 0.4, 1.2), (s * x, -8, 8.7, 1.5)]
        k.rod(bend([*frame(-1), *frame(1)[::-1]], 2), 0.48, pipe, 4, (False, False), 0.5)
        k.finish()
    return build


MODELS = {
    "balloon-armchair": entry(balloon("balloon-armchair", 7.7), "12F95", "12F96", guessed=["back"]),
    "balloon-loveseat": entry(balloon("balloon-loveseat", 10.9), "14F95", "14F96", guessed=["back", "size, to fit one tile"]),
}
