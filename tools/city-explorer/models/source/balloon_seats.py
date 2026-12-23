"""Overstuffed blue leather in a thin pipe frame: a chair, and a loveseat drawn
down a little so that it fits its one tile."""

from seat_parts import *

USES = ["seat_parts.py"]


def balloon(name, half):
    def build():
        k = Seat()
        blue, pipe, arm = leather(f"{name}.cushion", 0x4D8ADB), metal(f"{name}.frame", 0x61513C, 0.4), half - 2.2
        k.quilt([(6.6, 1.7), (6.7, 3.9), (4.6, 5), (-4, 5)], (0, 3), [0.8 - arm, arm - 0.8], blue, 0.8, 0.6)
        x = half - 1.4
        k.face([(-x, -6.6, 2), (x, -6.6, 2), (x, -6.6, 8), (-x, -6.6, 8)], (0, 0, 5), blue)
        for s in SIDES:
            k.face([(s * x, y, z) for y, z in ((-6.6, 2), (-3.8, 2), (-3.8, 8), (-6.6, 8))], (0, -5, 5), blue)
        # One roll goes round the seat as arms and lower back. A fatter one tops the back.
        side = [(arm, 5.2, 5.6), (arm - 0.3, -3.3, 5.7)]
        k.roll([*side, *((-x, y, z) for x, y, z in side[::-1])], 2.2, blue, 5)
        k.roll([(0.3 - arm, -4.5, 8.6), (0, -5, 8.9), (arm - 0.3, -4.5, 8.6)], 2.45, blue, 5)
        for s in SIDES:
            a, b = s * (arm - 0.9), s * (half - 0.7)
            k.face([(a, 5.4, 1.7), (b, 5.4, 1.7), (b, 5.6, 5), (a, 5.6, 5)], (a, 0, 3), blue)
            k.face([(b, -4, 1.7), (b, 5.4, 1.7), (b, 5.6, 5.2), (b, -4, 6)], (0, 0, 3), blue)
            # Behind the gaps between the cushions.
            k.face([(a, -4, 3), (a, 5.4, 3), (a, 5.4, 5.4), (a, -4, 5.4)], (b, 0, 4), blue)
        k.face([(0.3 - arm, -4.4, 4.5), (arm - 0.3, -4.4, 4.5), (arm - 0.3, -4.4, 9), (0.3 - arm, -4.4, 9)], (0, -6, 6), blue)
        x = half + 0.3
        frame = lambda s: [(s * x, 6.2, 0.4), (s * x, -8, 0.4), (s * (x - 0.4), -8, 8.6)]
        k.rod([*frame(-1), *frame(1)[::-1]], 0.48, pipe, 3, (True, True), 0.5)
        k.finish()
    return build


MODELS = {
    "balloon-armchair": entry(balloon("balloon-armchair", 7.7), "12F95", "12F96", guessed=["back"]),
    "balloon-loveseat": entry(balloon("balloon-loveseat", 10.9), "14F95", "14F96", guessed=["back", "size, to fit one tile"]),
}
