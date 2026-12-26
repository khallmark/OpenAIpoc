"""One tile of the studio's lighting truss with a green spotlight, with rails and a
can as thick as in the sprite. It replaces the thin one in film_lights.py."""

import film_lights
from film_parts import *

USES = ["film_lights.py", "film_parts.py"]


def truss():
    """One room holds 80 of these, so each part has few sides.
    It hangs clear of the walls, which are 2 to 3 units thick."""
    s, pen = Stuff("film-truss-spotlight"), Pen("film-truss-spotlight")
    green = s.new("can", "paint", 0x349251, 0.4)
    for z in (11.7, 5.7):
        pen.rod([(4, 0, z), (4, 24, z)], 1.25, s.steel, 4, caps=False)
    for y in (13, 18):
        pen.rod([(4, y, 5.7), (4, y, 11.7)], 0.85, s.iron, 4, caps=False)
    pen.rod([(4, 7.5, 11.7), (6.6, 6.9, 8.4)], 0.6, s.steel, 3, caps=False)
    # The can: a pale back, a green barrel and a lit gel, tipped outward.
    # The gel's middle is where ground/lamps.js starts the beam.
    ring = lambda z, r: [(7.8 + a + (4.3 - z) * 0.35, 6.9 + b, z) for a, b in circle(r, 6)]
    pen.loft([ring(4.3, 2.6), ring(8.2, 2.4), ring(9.6, 1.2)], lambda band, side: (s.white if band else s.glow("gel", 0x65C3AA, 1.0)) if side < 0 else s.white if band else green)
    finish(pen, 256)


MODELS = {"film-truss-spotlight": prop(truss, 200)}
# build.py reads this file first, so the truss is built once.
for name in MODELS:
    film_lights.MODELS.pop(name)
