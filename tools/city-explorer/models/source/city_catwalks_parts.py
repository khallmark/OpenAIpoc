"""Build city-catwalks.glb with Blender in factory mode. No sprite data is needed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def catwalk(tile, k, w, trim, bar, plate):
    """The open suspension walk of the industrial district. Part 209 runs along X, 210 along Y.

    The sprite shows a trough: a floor between two solid parapets, with a gate of two posts and
    a bar at each end, and a cable from each post down to the parapet. Each surface takes its
    paint from where the sprite shows that surface and nothing in front of it. Past the outline
    the sprite is empty, which would come out black.

    The height map and the light grid sample the tops of a shape in the middle of each unit. The
    parapets and bars lie between those points. They would count as solid blocks otherwise.
    """
    part = Part(f"catwalk-{tile}")
    rail, top, inner = 6.2, 11, w - .4

    def at(u, v, z):
        return (-v, u, z) if k else (u, v, z)

    def along(x, y):
        return (y, -x) if k else (x, y)

    def boards(x, y, z):
        # The clear piece of the floor, 17 by 5, drawn out to the whole of it.
        u, v = along(x, y)
        a, b = 17 * u / 32 - 4.5, 5 * v / inner / 2 - 2.2
        x, y = (-b - 4.4, a) if k else (a, b)
        return 32 + x - y, 29.5 + (x + y) / 2

    def panel(x, y, z):
        # The parapet in front, on all four faces.
        (left, right), (high, low) = plate
        c = left + (right - left) * (along(x, y)[0] + 16) / 32
        return c, high + (low - high) * (rail - z) / rail + (-c if k else c) / 2

    def beam(a, b, r, inks, cap=None):
        """A square bar from a to b along u or z, or both. The lights are those of City posts."""
        rise = abs(b[2] - a[2]) > abs(b[0] - a[0])
        ends = []
        for u, v, z in (a, b):
            ring = ((-r, -r), (r, -r), (r, r), (-r, r))
            ends.append([at(u + i, v + j, z) if rise else at(u, v + i, z + j) for i, j in ring])
        for i, (ink, light) in enumerate(zip(inks, (.86, .83, 1, .97), strict=True)):
            j = (i + 1) % 4
            part.quad(ends[0][i], ends[0][j], ends[1][j], ends[1][i], ink, light)
        if cap:
            part.quad(*ends[1], cap)

    part.quad(at(-16, -inner, 3), at(16, -inner, 3), at(16, inner, 3), at(-16, inner, 3), ("tile", boards))
    for u in (-15.95, 15.95):
        part.quad(at(u, -w, 0), at(u, w, 0), at(u, w, 3), at(u, -w, 3), 86)
    part.quad(at(-16, -w, 0), at(16, -w, 0), at(16, w, 0), at(-16, w, 0), 87)
    for s in (-1, 1):
        for v, foot in ((s * w, 0), (s * inner, 3)):
            part.quad(at(-16, v, foot), at(16, v, foot), at(16, v, rail), at(-16, v, rail), ("tile", panel))
        part.quad(at(-16, s * inner, rail), at(16, s * inner, rail), at(16, s * w, rail), at(-16, s * w, rail), 87)
        for u in (-1, 1):
            # Both posts of neighbouring tiles meet at the seam.
            beam((u * 15.6, s * w, 0), (u * 15.6, s * w, top), .42, (87, 147, 195, 86), 195)
            beam((u * 15.6, s * w, top - .4), (u * 8.6, s * w, rail), .24, (trim,) * 4)
            part.quad(at(u * 16, s * inner, 3), at(u * 16, s * w, 3), at(u * 16, s * w, rail),
                      at(u * 16, s * inner, rail), trim)
    for near, far in ((-15.95, -15.55), (15.55, 15.95)):
        for u, light in ((near, .9), (far, 1)):
            part.quad(at(u, -w, top - .8), at(u, w, top - .8), at(u, w, top - .1), at(u, -w, top - .1), bar, light)
        for z, light in ((top - .8, .8), (top - .1, 1)):
            part.quad(at(near, -w, z), at(far, -w, z), at(far, w, z), at(near, w, z), bar, light)
    return part


if __name__ == "__main__":
    export("city-catwalks.glb", [
        catwalk(209, 0, 6, 195, 86, ((18.5, 43), (15.75, 19.2))),
        catwalk(210, 1, 8, 147, 87, ((43.5, 21.5), (47.75, 50.6)))])
