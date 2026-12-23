"""Freestanding baths two tiles long: a clawfoot tub, a gilt-rimmed one and a
red one with rolled sides. They lie along X with the taps at -X."""

import sanitary_parts
from sanitary_parts import *

USES = sanitary_parts.USES


def tub(m, half, wide, tap, end, rows, steps=(4, 4)):
    """rows are (inset, height, material). tap and end are the corner radii at
    either end, and steps the facets of each corner there."""
    steps = (steps[1], steps[0], steps[0], steps[1])
    radii = lambda i: tuple(max(0.6, r - i) for r in (end, tap, tap, end))
    skin(m, [(outline(half - i, wide - i, radii(i), z, steps), mat) for i, z, mat in rows])


def clawfoot():
    look = Home("clawfoot-bath")
    white = look.new("enamel.paint", 0xEFEFEF, 0.16)
    m = Mesh("bath")
    tub(m, 20.5, 8.4, 7.6, 7.6, [
        (4.6, 3.0, white), (2.2, 4.8, white), (1.1, 10.2, white), (0.0, 11.0, white), (0.1, 12.0, white),
        (0.9, 12.2, white), (1.6, 11.4, white), (2.7, 5.8, white), (5.0, 4.2, white)])
    # The cap below: the hull is seen from the side between its long feet.
    m.cap([m.v(p) for p in outline(15.9, 3.8, 3.0, 3.0, 4)], white, flip=True)
    for x in (-1, 1):
        for y in (-1, 1):
            m.tube([(x * 13.2, y * 5.0, 5.2), (x * 15.0, y * 6.7, 4.0), (x * 16.0, y * 7.6, 1.2), (x * 17.2, y * 8.5, 0.75)],
                   lambda t: 1.25 - 0.75 * sin(pi * min(1, t * 1.15) / 2) + 0.35 * smoothstep(0.8, 1, t), white, sides=6)
    m.box((-19.4, -3.9, 11.6), (-17.0, 3.9, 12.5), white, 0)
    for y in (-2.5, 2.5):
        pillar_tap(m, look.brass, (-18.2, y, 12.4), size=0.95)
    finish(m.object())


def gilt():
    look = Home("gilt-bath")
    gray = look.new("enamel.paint", 0xA2AEAE, 0.2)
    gold = look.new("gilt.trim", 0xD9B24A, 0.26, 0.6)
    m = Mesh("bath")
    # A foot, a waist and a belly under the rolled rim.
    tub(m, 23, 8, 1.6, 7.7, [
        (0.8, 0, gray), (1.55, 4.2, gray), (0.75, 8.4, gray), (0.9, 14.3, gray), (0.9, 14.3, gold), (0.0, 15.1, gold),
        (0.7, 16.1, gold), (1.6, 15.2, gold), (1.6, 15.2, gray), (2.7, 6.2, gray), (4.9, 3.6, gray)], steps=(1, 4))
    m.box((-22.5, -7.0, 14.9), (-17.4, 7.0, 16.2), gold, 0)
    for y in (-3.7, 3.7):
        pillar_tap(m, look.chrome, (-20, y, 16.1), size=1.1)
    finish(m.object())


def red():
    look = Home("red-roll-bath")
    lacquer = look.new("side.paint", 0x9E180C, 0.22)
    seam = look.new("seam.paint", 0x651818, 0.35)
    white = look.new("enamel.paint", 0xEFEFEF, 0.15)
    m = Mesh("bath")
    # Two fat rolls with a dark seam between them, and a third under the rim.
    tub(m, 23, 8, 6.5, 7.5, [
        (1.5, 0, seam), (0.2, 1.8, lacquer), (0.2, 5.6, lacquer), (1.4, 7.6, seam), (0.2, 9.8, lacquer), (0.2, 13.2, lacquer),
        (1.2, 15.1, seam), (0.1, 17.2, lacquer), (1.2, 18.9, lacquer), (1.2, 18.9, white),
        (2.6, 6.8, white), (5.0, 4.4, white)], steps=(2, 3))
    m.box((-21.8, -2.4, 18.0), (-18.6, 2.4, 19.4), white, 0)
    with moved(m, (-20.4, 0, 19.3), (90, "Z")):
        mixer(m, look.new("tap.trim", 0x2861D3, 0.2, 0.4, bevel=0.06), (0, 0, 0), 1.6)
    finish(m.object())


MODELS = {
    "clawfoot-bath": prop(clawfoot, "14F28 14F29", "underside", "far side"),
    "gilt-bath": prop(gilt, "14F91 14F92 14F93 14F94 15F131 15F132", "end wall behind the taps in full light"),
    "red-roll-bath": prop(red, "14F72 14F90 15F129 15F130", "end and far side"),
}
