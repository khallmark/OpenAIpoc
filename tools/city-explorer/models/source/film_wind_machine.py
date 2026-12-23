"""A studio wind machine: red blades in a deep steel drum on a castored stand. The
maps pair any head with any stand, so the two are separate files that meet at the
floor between them."""

from film_parts import *

USES = ["film_parts.py"]
MIDDLE = 10.6


def head():
    model = "film-wind-machine-head"
    s, pen = Stuff(model), Pen(model, center=(0, 0), floor=0)
    drum = s.new("drum", "plate", 0xC7CBC7, 0.36, 0.7)
    blade = s.new("blade", "paint", 0xCB1C0C, 0.4)
    at = lambda r, a, y: (r * cos(a), y, MIDDLE + up(r * sin(a)))
    ring = lambda r, y, n=18: [at(r, i * TAU / n, y) for i in range(n)]
    pen.rod([(0, -1.2, 0), (0, -1.2, 1.6)], 0.62, s.steel, 8)
    pen.rim([ring(8.8, 6.2), ring(9.3, 5.8), ring(9.3, -2.4), ring(8.8, -2.8)], drum)
    # The guard in front: domed wires tied by two rings.
    for i in range(8):
        a = i * TAU / 8
        pen.rod([at(8.9, a, 5.9), at(5, a, 7.5), at(0.2, a, 8)], 0.13, s.chrome, 3, caps=False)
    for r, y in ((5, 7.5), (1.6, 7.95)):
        pen.hoop(ring(r, y, 8), 0.13, s.chrome, 3)
    # Five blades, each bowed forward along its middle and closed behind.
    for i in range(5):
        def row(t, back):
            out = []
            for r, w, p in ((1.2, 0.32, 0.45), (3.4, 0.5, 0.62), (5.8, 0.48, 0.6), (7.9, 0.26, 0.3)):
                a = i * TAU / 5 + t * w + r * 0.04
                out.append(at(r, a, 3.9 + t * p * 1.6 + (1 - t * t) * 0.3 - back))
            return out
        front, rear = [row(t, 0) for t in (-1, 0, 1)], [row(t, 0.16) for t in (1, 0, -1)]
        sections = [[*(f[j] for f in front), *(b[j] for b in rear)] for j in range(4)]
        pen.loft(sections, blade)
    pen.spin([(0, 2.6), (1.5, 2.6), (1.5, 4.6), (1.1, 5.2), (0, 5.4)], s.black, at=(0, 0, MIDDLE), sides=10)
    # The motor hangs behind on a cross bar and the clamp on the pole.
    pen.spin([(0, -4.6), (2.2, -4.4), (2.6, -3.6), (2.6, 0.4), (1.2, 1.6), (0, 1.7)], s.black, at=(0, 0, MIDDLE), sides=10)
    for x, X in ((2.4, 9), (-9, -2.4)):
        pen.box((x, -2.4, MIDDLE - 0.28), (X, -1.6, MIDDLE + 0.28), s.steel)
    pen.box((-0.95, -2.5, 1.4), (0.95, -0.5, MIDDLE - 1.2), s.black, 0.2)
    pen.rod([(0.9, -1.5, 5), (2, -1.5, 5)], 0.5, s.chrome, 6)
    finish(pen)


def base():
    model = "film-wind-machine-stand"
    s, pen = Stuff(model), Pen(model, center=(0, 0), floor=0)
    stand(pen, s.steel, s.rubber, reach=10.4, hub=4.4, top=17.95)
    pen.turn([(0, 8.6), (0.95, 8.7), (0.95, 10.1), (0, 10.2)], s.black, sides=8)
    pen.rod([(0.8, 0, 9.4), (2, 0, 9.4)], 0.4, s.black, 5)
    finish(pen)


MODELS = {
    "film-wind-machine-head": prop(head, 250, 252, 254, inferred=["back of the motor"]),
    "film-wind-machine-stand": prop(base, 251, 253, 255),
}
