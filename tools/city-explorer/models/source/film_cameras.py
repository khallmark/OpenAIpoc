"""A film camera with a red lens hood on a tripod, and the bare tripod. The camera
points along the map's +y. Its sprites disagree about the arm on top: two carry it
forward over the lens and one lets it stand at the back, so there are two files."""

from film_parts import *

USES = ["film_parts.py"]


def tripod(pen, s, top, reach):
    for i in range(3):
        with pen.at((0, 0), i * 120 + 30):
            pen.rod([(0.7, 0, top - 0.4), (reach * 0.55, 0, top * 0.48)], [0.52, 0.44], s.steel, 4)
            pen.rod([(reach * 0.5, 0, top * 0.53), (reach, 0, 0.1)], 0.3, s.steel, 4)
            pen.rod([(reach * 0.53, 0, top * 0.5), (reach * 0.59, 0, top * 0.44)], 0.64, s.black, 4)
            pen.rod([(0, 0, top * 0.45), (reach * 0.55, 0, top * 0.48)], 0.2, s.steel, 3, caps=False)
    pen.rod([(0, 0, top * 0.36), (0, 0, top - 0.7), (0, 0, top - 0.4), (0, 0, top)], [0.5, 0.5, 1.6, 1.6], s.steel, 8)


def camera(model, arm):
    def build():
        s, pen = Stuff(model), Pen(model, center=(0, 0), floor=0)
        red = s.new("hood", "paint", 0xCB1C0C, 0.45)
        lining = s.new("lining", "paint", 0x82201C, 0.7)
        tripod(pen, s, 8.6, 7.6)
        pen.box((-1.4, -1.6, 8.6), (1.4, 1.6, 9.62), s.steel, 0.12)
        # The pan handle reaches back past the operator's eyepiece.
        pen.rod([(1, -1, 9.1), (1.6, -6, 8.7), (1.8, -9.2, 8.3)], 0.3, s.black, 4)
        pen.rod([(1.8, -9, 8.32), (1.9, -10.8, 8.1)], 0.45, s.chrome, 5)
        pen.box((-1.9, -5.2, 9.6), (1.9, 3.6, 14), s.leather, 0.35)
        for x in (-2.3, 1.8):
            pen.box((x, -4.4, 10.2), (x + 0.5, 2, 13.4), s.black, 0.15)
        with pen.within(lambda p: (2.3 + p[2] * TALL, -2.4 + p[0], 11.8 + up(p[1]))):
            pen.turn([(1.3, 0), (1.2, 0.2), (0, 0.3)], s.chrome, sides=9)
        pen.rod([(2.2, 0.8, 11.2), (3, 0.8, 11.2), (3, 2, 11.7)], 0.22, s.chrome, 3)
        # The film magazine: two reels in one flat case.
        for y, r in ((-3.1, 2.7), (1, 2.4)):
            with pen.within(lambda p, y=y: (p[2] * TALL, y + p[0], 14.3 + up(p[1]))):
                pen.turn([(0, -up(1.35)), (r, -up(1.3)), (r, up(1.3)), (0, up(1.35))], s.leather, sides=13)
                for z in (-1, 1):
                    pen.turn([(0.85, z * up(1.3)), (0, z * up(1.6))], s.chrome, sides=7)
        pen.rod([(-1.2, -5, 12.6), (-1.6, -6.6, 12.9), (-1.6, -7.6, 12.9)], [0.5, 0.5, 0.8], s.black, 6)
        # The lens and its square hood.
        pen.spin([(1.5, 3.4), (1.25, 4.5), (1.5, 6.4), (1, 6.45)], s.black, at=(0, 0, 11.8), sides=10)
        pen.spin([(1, 6.45), (0, 6.8)], s.new("lens", "visor", 0x101C41, 0.06), at=(0, 0, 11.8), sides=10)
        ring = lambda y, w, h: [(a, y, 11.8 + up(b)) for a, b in ((-w, -h), (w, -h), (w, h), (-w, h))]
        pen.loft([ring(5.4, 2, 2), ring(9.4, 3.1, 2.9)], red, caps=(True, False))
        pen.loft([ring(9.4, 3.1, 2.9), ring(9.41, 2.8, 2.6)], red, caps=False)
        for j in range(4):
            a, b = ring(6.3, 1.8, 1.7), ring(9.41, 2.8, 2.6)
            k = (j + 1) % 4
            pen.face([a[j], a[k], b[k], b[j]], tuple(2 * m - c for m, c in zip(middle([a[j], a[k], b[k], b[j]]), (0, 7.8, 11.8))), lining)
        pen.face(ring(6.3, 1.8, 1.7), (0, 5, 11.8), lining)
        pen.box((-1.6, -1.2, 14.9), (1.6, -0.4, 16), s.black)
        path = [(0, -0.8, 16), (0, -3.4, 16.4), (0.4, -5.4, 17.2), (0.6, -7, 17.6)] if arm == "back" else [(0, -0.8, 16), (0, 1.6, 17), (0, 5, 17.5), (0, 9.2, 17.5)]
        pen.rod(path, [0.55, 0.5, 0.45, 0.55], s.black, 5)
        finish(pen)
    return build


def bare():
    s, pen = Stuff("film-camera-tripod"), Pen("film-camera-tripod", center=(0, 0), floor=0)
    tripod(pen, s, 8.6, 8.4)
    pen.box((-1.3, -1.3, 8.6), (1.3, 1.3, 10.62), s.steel, 0.25)
    pen.box((-1.5, -1.5, 10.6), (1.5, 1.5, 11.3), s.black, 0.2)
    pen.rod([(1.2, 0, 9.6), (2.3, 0, 9.6)], 0.4, s.black, 6)
    finish(pen)


MODELS = {
    "film-camera-rear-arm": prop(camera("film-camera-rear-arm", "back"), 226),
    "film-camera-front-arm": prop(camera("film-camera-front-arm", "front"), 227, 228),
    "film-camera-tripod": prop(bare, 233),
}
