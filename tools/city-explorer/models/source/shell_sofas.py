"""Upholstered seats in a blue shell: an armchair and a three-seat sofa.

Every sprite, from both sides, shows one arm and one open end, so the models
have the same. The maps always place the sofa's two tiles together."""

from seat_parts import *

USES = ["seat_parts.py"]
RAKE = -0.26
SEAT, BACK = [(8, 2.8), (7.7, 4.4), (-5.9, 4.7)], leaned([(-3.1, 4.4), (-3.4, 9.7), (-6.1, 10.1)], RAKE, 4.5)
SHELL = leaned([(-6, 9.4), (-6, 10.6), (-7.2, 10.6), (-7.5, 10.2), (-7.5, 1.6)], RAKE, 4.5)


def shell_seat(name, half, s, color):
    """s is the side of the arm: -1 left, 1 right."""
    def build():
        k = Seat()
        soft, shell, leg = cloth(f"{name}.cushion", color), cloth(f"{name}.shell", 0x4D69A6), wood(f"{name}.leg", 0x794930, "z")

        def turn(p):
            return s * p[0], p[1], p[2]
        with k.within(turn):
            room, sofa = half - 3.7, half > 12
            marks = [0.5 - half, room]
            if sofa:
                wide = (2 * half - 3.7) / 3
                marks = [0.5 - half, wide - half, 2 * wide - half, room]
            a, b = 0.4 - half, half - 0.4
            k.face([(a, 7.4, 0.8), (b, 7.4, 0.8), (b, 7.4, 3), (a, 7.4, 3)], (0, 0, 2), shell)
            k.face([(a, -6.4, 0.8), (b, -6.4, 0.8), (b, 7.4, 0.8), (a, 7.4, 0.8)], (0, 0, 2), shell)
            k.face([(b, -6.4, 0.8), (b, 7.4, 0.8), (b, 7.4, 3), (b, -6.4, 3)], (0, 0, 2), shell)
            k.loft([[(x, *p) for p in SHELL] for x in (-half, half)], shell, (False, False), wrap=False)
            k.quilt(SEAT, (0, 3), marks, soft)
            k.quilt(BACK, (-5, 6), [*marks[:-1], half - 0.4], soft, corner=leaned([(-6.1, 4.4)], RAKE, 4.5)[0])
            k.quilt([(7.6, 2.8), (7.6, 6), (6.3, 6.9), (-6.5, 6.9)], (0, 3), [room, half - 0.12], soft, 0.9, 1)
            k.push([(7.4, 2.8), (7.9, 2.8), (7.9, 5.6), (7.4, 5.6)], room + 0.9, half - 0.9, shell)
            # The open end, with its short raised corner.
            k.push([(-6.8, 0.9), (8.1, 0.9), (8.1, 4.8), (5.2, 4.9), (4.6, 3.4), (-6.8, 3.4)], -half, 0.5 - half, shell)
            # The shell's ends, each with a lip round the cushions.
            for x, low in ((-half, 3.4), (half, 1.6)):
                lip = leaned([(-6, low), (-5.6, low), (-5.6, 10.6), (-6, 10.6)], RAKE, 4.5)
                k.face([(x, *p) for p in leaned([(-7.5, low), (-5.6, low), (-5.6, 10.6), (-7.2, 10.6), (-7.5, 10.2)], RAKE, 4.5)], (0, -6, 6), shell)
                within = x - math.copysign(0.5, x)
                k.face([(x, *lip[1]), (within, *lip[1]), (within, *lip[2]), (x, *lip[2])], (x, -9, 6), shell)
                k.face([(x, *lip[2]), (within, *lip[2]), (within, *lip[3]), (x, *lip[3])], (x, -7, 6), shell)
                k.face([(within, *p) for p in lip], (x, -6, 6), shell)
            for x in SIDES:
                for y in (-5.2, 6.2):
                    a, b = x * (half - 1.6), 0.45
                    k.push([(a - b, y - b), (a + b, y - b), (a, y + b)], 0, 0.9, leg, (False, False), "z")
        k.finish()
    return build


MODELS = {
    name: entry(shell_seat(name, half, s, color), *tags, guessed=["back"])
    for name, half, s, color, tags in (
        ("shell-sofa-cream-left", 18, -1, 0xCFBAA6, ("14F48", "14F49")),
        ("shell-sofa-cream-right", 18, 1, 0xCFBAA6, ("14F39", "14F38")),
        ("shell-sofa-grey-left", 18, -1, 0xBEBEBE, ("50F104", "50F105", "05F142", "05F143")),
        ("shell-sofa-grey-right", 18, 1, 0xBEBEBE, ("50F103", "05F133", "05F132")),
        ("shell-armchair-cream-left", 8.8, -1, 0xCFBAA6, ("14F50", "15F117")),
        ("shell-armchair-cream-right", 8.8, 1, 0xCFBAA6, ("14F51", "15F118")),
        ("shell-armchair-grey-right", 8.8, 1, 0xBEBEBE, ("50F113",)),
    )
}
