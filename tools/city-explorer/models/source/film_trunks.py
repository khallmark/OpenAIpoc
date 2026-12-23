"""The film crew's equipment trunks: a tall and a flat one bound in steel, and a
plain dark case. The sprites show the front and one end; the others repeat them."""

from film_parts import *

USES = ["film_parts.py"]


def trunk(model, w, d, h, bound):
    def build():
        s = Stuff(model)
        case = s.new("case", "grip", 0x201818 if bound else 0x2C2424, 0.5, custom=lambda n, c, r: (c, r, (n.noise(5.0, 3), 0.02)))
        edge = s.steel if bound else s.black
        pen = Pen(model, center=(0, 0), floor=0)
        W, D, lid, t = w / 2, d / 2, h * 0.7, 0.85 if bound else 0.5
        ring = lambda z, e: [(-W + e, -D + e, z), (W - e, -D + e, z), (W - e, D - e, z), (-W + e, D - e, z)]
        # The panels lie behind the frame, with a dark gap under the lid.
        pen.loft([ring(0.2, 0.35), ring(lid - 0.12, 0.35)], case)
        pen.loft([ring(lid - 0.1, 0.55), ring(lid + 0.15, 0.55)], s.rubber, caps=False)
        pen.loft([ring(lid + 0.14, 0.35), ring(h - 0.06, 0.35)], case)
        for z, Z in ((0.1, 0.65), (lid - 0.55, lid - 0.1), (lid + 0.15, lid + 0.6), (h - 0.5, h)):
            pen.rim([ring(z, t), ring(z, 0), ring(Z, 0), ring(Z, t)], edge)
        # Posts at the corners.
        for x in (-1, 1):
            for y in (-1, 1):
                for z, Z in ((0.6, lid - 0.5), (lid + 0.55, h - 0.45)):
                    a = sorted((x * W, x * (W - t))), sorted((y * D, y * (D - t)))
                    pen.box((a[0][0], a[1][0], z), (a[0][1], a[1][1], Z), edge)
        # The clasp in front, two catches beside it and a handle on each end.
        metal = s.chrome if bound else s.iron
        pen.box((-1.5, D - 0.1, lid - 2), (1.5, D + 0.3, lid + 0.8), metal, 0.1)
        pen.box((-0.5, D + 0.25, lid - 1.4), (0.5, D + 0.5, lid - 0.4), s.iron)
        for x in (-0.62, 0.62):
            pen.box((x * W - 0.7, D - 0.1, lid - 1.1), (x * W + 0.7, D + 0.25, lid + 0.6), metal)
        for x in (-1, 1):
            pen.box((min(x * (W - 0.3), x * (W + 0.12)), -2.6, h * 0.36), (max(x * (W - 0.3), x * (W + 0.12)), 2.6, h * 0.52), metal)
            pen.rod([(x * W, -2, h * 0.45), (x * (W + 0.75), -1.7, h * 0.4), (x * (W + 0.75), 1.7, h * 0.4), (x * W, 2, h * 0.45)], 0.26, s.black, 4)
        finish(pen)
    return build


MODELS = {
    "film-trunk-tall": prop(trunk("film-trunk-tall", 19.6, 12.8, 8.6, True), 230, inferred=["back", "far end"]),
    "film-trunk-dark": prop(trunk("film-trunk-dark", 20.8, 13.4, 6.6, False), 231, inferred=["front", "far end"]),
    "film-trunk-square": prop(trunk("film-trunk-square", 16.6, 14.2, 7.7, True), 232, inferred=["back", "far end"]),
}
