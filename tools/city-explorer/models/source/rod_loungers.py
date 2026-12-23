"""A lounge chair and a three-seat sofa with thin black rods for arms and legs.
In the slums the chair's cushions have slipped, and a slit in the back lets out
a spring."""

from seat_parts import *

USES = ["seat_parts.py"]
LEAN = -0.2


def lounger(name, half, seat, back, edge, torn=False):
    def build():
        k = Seat()
        rod = metal(f"{name}.rod", 0x282020, 0.35, 0.8)
        soft, inner = cloth(f"{name}.seat", seat), half - 0.7

        def edged(n, c, r):
            return n.mix(n.ramp(spot(n)[2], 11.05, 11.15), c, rgb(edge)), r, None
        rear = cloth(f"{name}.back", back, edged)
        bar = lambda *path: k.rod(path, 0.5, rod, 3, (False, False), 0.5)
        for s in SIDES:
            x = s * half
            bar((x, 7.8, 0), (x, 7.8, 6.9), (x, -7.4, 6.9))
            k.rod([(x, -7.4, 0), (x, -7.4, 10.6)], 0.5, rod, 3, (False, True), 0.5)
            bar((x, 7.8, 2.4), (x, -7.4, 2.4))
        for y, z in ((7.3, 2.4), (-6.6, 2.4), (-7.4, 10.3)):
            bar((-half, y, z), (half, y, z))
        n = 3 if half > 12 else 1
        marks = [i * 2 * inner / n - inner for i in range(n + 1)]
        slip = (lambda p: (p[0] + 0.4, p[1] - 0.3 - 0.1 * p[0], p[2] - 0.12 * (p[1] + 6) - 0.02 * p[0])) if torn else (lambda p: p)
        with k.within(slip):
            if torn:
                k.push([(-6, 2.7), (7, 2.7), (7, 3), (-6, 3)], 0.4 - inner, inner - 0.4, soft)
            k.quilt([(6.9, 2.8), (7.4, 3.7), (6.6, 4.9), (-6, 4.9)], (0, 3.6), marks, soft)
            k.face([(x, -6, z) for x, z in ((-inner, 2.8), (inner, 2.8), (inner, 4.7), (-inner, 4.7))], (0, 0, 4), soft)
        sag = (lambda p: (p[0] + 0.09 * (p[2] - 4), p[1] + 0.05 * (p[2] - 4), p[2] - 0.045 * p[0])) if torn else (lambda p: p)
        with k.within(sag):
            k.push(leaned([(-6.3, 3.6), (-5.1, 3.6), (-5.1, 11.4), (-5.4, 11.8), (-6, 11.8), (-6.3, 11.4)], LEAN, 4), 0.12 - inner, inner - 0.12, rear)
            if torn:
                at = lambda x, z, out=0.07: (x, -5.1 + (z - 4) * LEAN + out, z)
                k.face([at(*p) for p in ((0.2, 9.6), (0.9, 8), (0.7, 6.4), (-0.4, 5.2), (-0.7, 6.9), (-0.3, 8.6))], (0, -9, 7), flat(f"{name}.slit", 0x101010))
                coil = [at(0.2 + 0.55 * cos(i * pi / 2), 6.8 + 0.31 * sin(i * pi / 2), 0.1 + i * 0.13) for i in range(11)]
                k.rod(coil, 0.13, metal(f"{name}.spring", 0xEFEFEF), 4, (False, True))
        k.finish()
    return build


FRESH = 0xDBB68E, 0x924134, 0xBA6128
MODELS = {
    "rod-lounger": entry(lounger("rod-lounger", 7.8, *FRESH), "14F100", "14F101", "15F102", "15F103", guessed=["back"]),
    "rod-sofa": entry(lounger("rod-sofa", 22.6, *FRESH), "14F110", "14F111", guessed=["back"]),
    "rod-lounger-torn": entry(lounger("rod-lounger-torn", 7.8, 0xBAA28A, 0x651818, 0x7D3C20, True), "28F189", "28F190", guessed=["back"]),
}
