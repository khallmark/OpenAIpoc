"""The rib gate of the incubator, sprite 39L5. Bony ribs grow down from the top
and up from the floor and close between each other like teeth, over a dark skin.
It is a door in the left wall of its tile, so it reaches from edge to edge."""

from alien_growth_parts import *


def bone(name):
    """Pale and smooth, with fibres along the ribs and shade under them."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        fibre = n.noise(1.0, 4, n.scaled((2.2, 2.2, 0.22)))
        s.over(s.ramp(fibre, 0.50, 0.34), 0x8A8A82, 0.45)
        s.over(s.blot(0.35, 0.54, 0.72), 0xBEBA9A, 0.4)
        # The points are worn dark where the two rows meet.
        near = n.math("ABSOLUTE", s.add(s.z, -7 * TALL))
        s.over(s.mul(s.ramp(near, 5.0, 0.5), s.blot(0.6, 0.3, 0.6)), 0x55695D, 0.7)
        s.raise_(fibre, 1.0)
        return s.done(0.35)
    material(name, 0xEFEFEA, 0.42, custom=paint, grime=(0x494141, 0.75), grime_size=1.6, bevel=0)
    return name


def gate(R):
    m = Growth(R)
    ribs, skin = bone(f"{R}.rib.claw"), hide(f"{R}.skin.hide", 0x303018, 0.5, dark=0x1C1C10, light=0x494138, folds=(1.1, 0.4), depth=0.1)
    f = Flesh(0.45)

    def rib(rows):
        """rows are (x, y, height, radius) on the map."""
        f.limb([m.at(p) for p in rows], [p[3] for p in rows], "b")

    # The upper row hangs from a scalloped ridge.
    rib([(3.0, 0.4, 18.9, 0.8), (3.0, 23.6, 18.9, 0.8)])
    for y in (16.1, 11.1, 6.1, 1.3):
        rib([(2.9, y, 18.7, 1.8), (3.0, y, 16.6, 1.6), (3.1, y, 12.5, 1.25), (3.4, y, 8.5, 0.75), (3.7, y, 5.4, 0.2)])
    # The lower row stands in the gaps with its feet forward.
    for y in (13.9, 8.9, 4.1, 0.9):
        rib([(6.0, y + 0.7, 0.6, 1.25), (5.5, y + 0.5, 3, 1.2), (4.9, y + 0.2, 7, 0.95), (4.5, y, 10, 0.6), (4.1, y, 12.8, 0.2)])
    # A stout post closes the front end.
    rib([(3.2, 20.8, 18.3, 2.0), (3.4, 21.1, 14, 1.75), (4.0, 21.5, 8, 1.8), (5.2, 21.7, 2.6, 2.1), (5.9, 21.7, 0.8, 2.3)])
    f.skin(m, ribs, 0.38, 2100)

    # The skin follows the middle of the ribs, so both sides show them.
    line = [(5.9, 0.02), (5.3, 4), (4.4, 8), (3.4, 13), (3.0, 18.6)]
    outline = [(x + 0.3, z) for x, z in line] + [(x - 0.3, z) for x, z in line[::-1]]
    rows = [[m.v(m.at((x, y, z))) for x, z in outline] for y in (0, 6, 12, 18, 24)]
    m.grid(rows, skin, wrap=True)
    m.cap(rows[0], skin, flip=True)
    m.cap(rows[-1], skin)
    finish(m)


MODELS = {"alien-rib-gate": (lambda: gate("alien-rib-gate"), prop("39L5", ["the back, which the sprite never shows"]))}
