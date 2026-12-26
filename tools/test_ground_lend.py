# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24", "pycdlib>=1.14"]
# ///
"""Which parts borrow a shape from another tileset, on made-up sprites and shapes."""
import base64
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / 'city-explorer/ground'))
from assemble import encode, lend  # noqa: E402


def shape(solid):
    z, y, x = np.indices((20, 24, 24))
    return encode(np.packbits(np.broadcast_to(solid(x, y, z), x.shape), bitorder='little'))


def picture(points):
    """A sprite of these points, as the original view shows them."""
    image = np.zeros((65, 49), np.uint8)
    for x, y, z in points:
        image[min(64, int(40 + (x+y)/2 - 2*z)), int(24 + x - y)] = 7
    return image


def box(x0, y0, z0, x1, y1, z1):
    steps = [np.arange(a, b + .1, .25) for a, b in ((x0, x1), (y0, y1), (z0, z1))]
    return picture((x, y, z) for x in steps[0] for y in steps[1] for z in steps[2]
                   if x in (x0, x1) or y in (y0, y1) or z in (z0, z1))


NOTHING = shape(lambda x, y, z: z < 0)
LATTICE = shape(lambda x, y, z: (z > 15) & ((x % 4 < 2) | (y % 4 < 2)))
POST = shape(lambda x, y, z: (abs(x-11.5) < 4) & (abs(y-11.5) < 4))
BAR = shape(lambda x, y, z: (y < 4) & (z < 6))
CORNER = shape(lambda x, y, z: ((x < 4) | (y < 4)) & (z < 4))


def borrowed(tag, image, *stored):
    """The shape that a bare part gets when other sets store these for its tag."""
    def pack(key):
        return dict(parts={1: [0, 0, False, tag, False]}, shapes=[key], art=encode(image))
    bare = pack(NOTHING)
    lend([bare, *map(pack, stored)])
    part = bare['parts'][1]
    # The game's own shape stays empty.
    assert part[1] == 0 and bare['shapes'][0] == NOTHING
    return bare['shapes'][part[5]] if len(part) > 5 else None


class Lend(unittest.TestCase):
    def test_placeholders_stay_bare(self):
        # Unrelated parts share these sprites of one pixel, and so a tag.
        dot = picture([(12, 12, 0)])
        for tag, stored in {'46F172': LATTICE, '51F72': POST, '39F158': POST, '33F150': BAR}.items():
            with self.subTest(tag=tag):
                self.assertIsNone(borrowed(tag, dot, stored))

    def test_lift_ring_stays_a_card(self):
        # A round lip isn't the two straight bars that some sets store for 01F130.
        turns = np.linspace(math.pi, 1.5*math.pi, 200)
        ring = picture((23 + r*math.cos(a), 23 + r*math.sin(a), 2) for a in turns for r in (20, 21, 22))
        self.assertIsNone(borrowed('01F130', ring, CORNER))

    def test_every_kind_borrows_what_fits(self):
        post = box(8, 8, 0, 16, 16, 20)
        for tag in ('99G1', '99L1', '99R1', '99F1'):
            with self.subTest(tag=tag):
                self.assertEqual(borrowed(tag, post, LATTICE, POST, CORNER), POST)
                self.assertIsNone(borrowed(tag, post, LATTICE))


if __name__ == '__main__':
    unittest.main()
