"""The City's ground: bare land, scrub, the Space Port's apron, paving and lots."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from city_parts import Part, export  # noqa: E402

BARE, SCRUB, APRON, PAVING = range(1, 13), range(169, 177), range(875, 884), range(941, 947)
L, R, TOP = -16, 16, 16


def texel(x, y, z):
    return 32 + x - y, 32 + (x + y) / 2 - z


def ground(tile):
    # A solid block. The City draws only what its neighbours leave open of each face.
    part = Part(f"ground-{tile}")
    # Scrub is one plain colour, except for the two parts with something on it.
    front = ("waste" if tile in SCRUB and tile < 175 else "tile", texel)
    # The sprite never shows the other two sides. They have the paint of those opposite.
    west, north = ("rear", lambda x, y, z: texel(R, y, z)), ("rear", lambda x, y, z: texel(x, R, z))
    part.quad((R, L, 0), (R, R, 0), (R, R, TOP), (R, L, TOP), front, .68)
    part.quad((L, R, 0), (L, L, 0), (L, L, TOP), (L, R, TOP), west, .92)
    part.quad((R, R, 0), (L, R, 0), (L, R, TOP), (R, R, TOP), front, .87)
    part.quad((L, L, 0), (R, L, 0), (R, L, TOP), (L, L, TOP), north, .74)
    part.quad((L, L, TOP), (R, L, TOP), (R, R, TOP), (L, R, TOP), front)
    return part


def cover():
    # The top of whatever lies one level below, shown under a building that stands on pillars
    # and under the Space Port's fins. It lies a little higher, so that the two never flicker.
    part = Part("ground-cover")
    part.quad((L, L, .04), (R, L, .04), (R, R, .04), (L, R, .04),
              ("ground", lambda x, y, z: (32 + x - y, 16 + (x + y) / 2)))
    return part


export("city-ground.glb", [ground(tile) for tiles in (BARE, SCRUB, APRON, PAVING) for tile in tiles] + [cover()])
