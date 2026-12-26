"""Build city-catwalks.glb with Blender in factory mode. No sprite data is needed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def catwalk(tile, k, w, trim):
    """The open suspension walk of the industrial district. Part 209 runs along X, 210 along Y."""
    part = Part(f"catwalk-{tile}")

    def at(u, v, z):
        return (-v, u, z) if k else (u, v, z)

    def post(x, y, r, height):
        lower, upper = ([(x + i * r, y + j * r, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        for z in (0, height))
        for i, (ink, light) in enumerate(zip((87, 147, 195, 86), (.86, .83, 1, .97), strict=True)):
            j = (i + 1) % 4
            part.quad(lower[i], lower[j], upper[j], upper[i], ink, light)
        part.quad(*upper, 195)

    # Project only the deck. A rail painted onto the deck disappears on edge.
    deck = "tile", lambda x, y, z: (32 + x - y, 29 + (x + y) / 2)
    part.quad(at(-16, -w, 3), at(16, -w, 3), at(16, w, 3), at(-16, w, 3), deck)
    part.quad(at(-16, -w, 0), at(16, -w, 0), at(16, w, 0), at(-16, w, 0), 87)
    for v in (-w, w):
        part.quad(at(-16, v, 0), at(16, v, 0), at(16, v, 3), at(-16, v, 3), trim)
        for u in (-15.6, 15.6):
            x, y, _ = at(u, v, 0)
            post(x, y, .42, 11)
        for u in range(-16, 16, 4):
            a = u + 4
            h, e = (6 + 5 * (n / 16) ** 2 for n in (u, a))
            part.quad(at(u, v, h), at(a, v, e), at(a, v, e - .6), at(u, v, h - .6), 87)
            part.quad(at(u, v - .32, h), at(a, v - .32, e), at(a, v + .32, e), at(u, v + .32, h), trim)
    return part


if __name__ == "__main__":
    export("city-catwalks.glb", [catwalk(209, 0, 6, 195), catwalk(210, 1, 8, 147)])
