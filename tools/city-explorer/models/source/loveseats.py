"""Two one-tile loveseats: the plain cloth one that the Church lines up as pews,
and a carved settee with gilded feet from the gardens of the corporations."""

from seat_parts import *

USES = ["seat_parts.py"]


def tapestry():
    k, name = Seat(), "tapestry-loveseat"
    # The sprite's tapestry is too speckled to read as a pattern.
    body, light, seat = cloth(f"{name}.body", 0x6D6155), cloth(f"{name}.roll", 0xA68A71), cloth(f"{name}.seat", 0xAA9A86)
    k.push([(-5.6, 0), (5.4, 0), (5.4, 1.9), (-5.6, 1.9)], -10.6, 10.6, flat(f"{name}.plinth", 0x202020))
    k.push([(-6, 1.8), (6, 1.8), (6.2, 4.4), (-6, 4.4)], -9.4, 9.4, body, (False, False))
    k.slab(rounded((-4, 4.2), (6.5, 5.5), 0.7), -9.2, 9.2, seat, 0.6)
    k.push(leaned([(-6, 1.8), (-3.6, 1.8), (-3.6, 9.4), (-6, 9.4)], -0.08, 2), -11, 11, body)
    k.roll([(-10.6, -5.6, 9.4), (10.6, -5.6, 9.4)], 1.35, light, 8)
    for s in SIDES:
        k.push([(-5.6, 1.8), (6.1, 1.8), (6.1, 6.7), (-5.6, 6.7)], *sorted((s * 9.2, s * 11.3)), body)
        k.roll([(s * 10.4, -4.4, 6.9), (s * 10.4, 5.8, 6.9)], 1.3, light, 8)
    k.finish()


def settee():
    k, name = Seat(), "gilt-settee"
    oak, post, grey = wood(f"{name}.rail", 0x8A5D20), wood(f"{name}.post", 0x8A5D20, "z"), cloth(f"{name}.cushion", 0xB4B6B3)
    gilt, board = metal(f"{name}.foot", 0xCFAA5D), flat(f"{name}.board", 0x141414, "paint", 0.6)
    k.slab(rounded((-6, 4), (6.3, 5.2), 0.4), -11, 11, oak, 0.4)
    k.slab(rounded((-4.8, 5), (5.3, 6), 0.5), -9.9, 9.9, grey, 0.4)
    for s in SIDES:
        x, X = sorted((s * 11.6, s * 9.9))
        k.block((x, -6.7, 0), (X, -5, 11.4), post)
        # A knob on each post.
        ring = lambda h, e: [(x - 0.25 + e, -6.95 + e, h), (X + 0.25 - e, -6.95 + e, h), (X + 0.25 - e, -4.75 - e, h), (x - 0.25 + e, -4.75 - e, h)]
        k.loft([ring(11.3, 0.5), ring(11.8, 0), ring(13.2, 0), ring(13.8, 0.7)], post)
        k.rod([(s * 10.4, 5.5, 4.2), (s * 10.8, 6, 3), (s * 10.3, 5.4, 1.5)], [0.95, 0.8, 0.5], post, 6)
        k.rod([(s * 10.3, 5.4, 1.6), (s * 10.4, 5.5, 0.7), (s * 10.8, 6, 0.3)], [0.5, 0.42, 0.55], gilt, 6)
    # An arched frame round a padded panel, with a black board behind.
    arch = [(-1, 6), (1, 6), (1, 10.9), (0.55, 11.9), (0, 12.3), (-0.55, 11.9), (-1, 10.9)]
    ring = lambda w, by, y: [(u * w, y, z + (-by if z > 9 else by)) for u, z in arch]
    rings = [ring(10, 0, -6.4), ring(10, 0, -5.1), ring(9.2, 0.65, -5.1), ring(8.6, 1, -4.5)]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(len(arch)):
            n = (j + 1) % len(arch)
            k.face([a[j], a[n], b[n], b[j]], (0, -8 if i else -5.8, 9), grey if i > 1 else oak)
    k.face(rings[3], (0, -8, 9), grey)
    k.face(rings[0], (0, 0, 9), board)
    k.finish()


MODELS = {
    "tapestry-loveseat": entry(tapestry, "06F51", "06F52", "06F53", "06F54", "36F33", guessed=["plain cloth"]),
    "gilt-settee": entry(settee, "07F66", "07F67", "07F68"),
}
