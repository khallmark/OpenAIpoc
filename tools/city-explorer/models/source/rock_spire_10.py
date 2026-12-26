"""Corners of the brown rock in the Astrodome, sprites 10F73 to 10F82.

The rock's face leans back by half a tile in every storey. Over two storeys it goes
from the edge of one tile to the far edge, at 24 steps, 12 and 0. So where two faces
meet, one plane runs on through both storeys. These parts are only the corners: the outer
ones of the upper storey, which stand alone as a pointed rock where four of them
meet, and the inner ones of both storeys.

Each is drawn with the rock at low x and low y and turned on the map. All sides that
touch another tile lie on the edge of the tile, so the parts close against each other
and against the full block 10F83."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# A storey has 20 steps, and the maps want an object to end below the next.
HALF, STOREY = 12, 19.99


def sandstone(f):
    """Broad pale and dark stains, small chips, and a little olive dust."""
    def make(n, c, r):
        broad = n.ramp(n.noise(0.2, 5), 0.45, 0.55)
        fine = n.ramp(n.noise(1.3, 3), 0.46, 0.56)
        c = n.mix(n.math("MULTIPLY", broad, 0.85), c, rgb(0x865432))
        c = n.mix(n.math("MULTIPLY", fine, 0.5), c, rgb(0x76482D))
        c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.3, 2, distort=0.6), 0.62, 0.74), 0.45), c, rgb(0x715A3C))
        relief = n.noise(0.55, 5)
        return c, n.math("ADD", r, n.math("MULTIPLY", fine, 0.05)), (relief, 0.30)
    return f.paint("stone", 0x9F6F4D, 0.88, custom=make)


def spot(x, y, z):
    """From steps inside the tile to the middle of the model."""
    return (x - HALF, y - HALF, z)


def outer(foot):
    """What lies behind both faces: a quarter of a pyramid, with its tip over the corner."""
    def draw(k, ink):
        low = [spot(*p, 0) for p in ((0, 0), (foot, 0), (foot, foot), (0, foot))]
        inside = spot(foot / 4, foot / 4, STOREY / 4)
        with k.part():
            k.face(low, inside, ink)
            for a, b in zip(low, low[1:] + low[:1]):
                k.face([a, b, spot(0, 0, STOREY)], inside, ink)
    return draw


def inner(foot, head):
    """What lies behind either face: an angle round the open corner at high x and y."""
    def draw(k, ink):
        T = 2 * HALF
        ring = lambda f, z: [spot(*p, z) for p in ((0, 0), (T, 0), (T, f), (f, f), (f, T), (0, T))]
        low, high = ring(foot, 0), ring(head, STOREY)
        # Behind each side in turn. The body is bent, so no single point serves all.
        behind = [spot(HALF, .01, 1), spot(0, .01, 1), spot(HALF, 0, 0), spot(0, HALF, 0), spot(.01, 0, 1), spot(.01, HALF, 1)]
        with k.part():
            for ring_, way in ((low, 1), (high, -1)):
                for half in ((0, 1, 2, 3), (0, 3, 4, 5)):
                    face = list(dict.fromkeys(ring_[i] for i in half))
                    if len(face) > 2:
                        k.face(face, (*face[0][:2], face[0][2] + way), ink)
            for i in range(6):
                j = (i + 1) % 6
                face = list(dict.fromkeys([low[i], low[j], high[j], high[i]]))
                if len(face) > 2:
                    k.face(face, behind[i], ink)
    return draw


def rock(name, draw, size):
    def build():
        k, f = Plan("rock"), Finish(name, bevel=0)
        draw(k, sandstone(f))
        # The parts touch, so shade in the corners would show as a line at each tile.
        k.done(size, occlusion=0.01, sharp=10, margin=6)
    return build


MODELS = {
    "rock-spire-point": entry(rock("rock-spire-point", outer(12), 256), "10F75-78", "far sides"),
    "rock-spire-notch": entry(rock("rock-spire-notch", inner(12, 0), 512), "10F79-82", "far sides"),
    "rock-spire-notch-low": entry(rock("rock-spire-notch-low", inner(24, 12), 512), "10F73-74", "far sides"),
}
