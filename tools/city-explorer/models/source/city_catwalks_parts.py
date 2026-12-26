"""Build city-catwalks.glb with Blender in factory mode. No sprite data is needed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402


def catwalk(tile, k, center, trim, bar):
    """The open suspension walk of the industrial district. Part 209 runs along X, 210 along Y.

    The sprite shows a trough: a floor between two solid parapets, with a gate of two posts and
    a bar at each end, and a cable from each post down to the parapet. Both lie off the
    middle of their tiles. Each surface takes its paint from where the sprite shows that surface
    and nothing in front of it. Past the outline the sprite is empty, which would come out black.

    The height map and the light grid sample the tops of a shape in the middle of each unit. The
    parapets and bars lie between those points. They would count as solid blocks otherwise.
    """
    part = Part(f"catwalk-{tile}")
    w, deck, rail, top = 5.45, 1.5, 4.8, 9
    inner, base = w - .4, .8

    def at(u, v, z):
        return (center - v, u, z) if k else (u, center + v, z)

    def paint(u, v, z):
        x, y, z = at(u, v, z)
        return 32 + x - y, 32 + (x + y) / 2 - z

    def along(x, y):
        return (y, center - x) if k else (x, y - center)

    near = -1 if k else 1

    def boards(x, y, z):
        # The near parapet hides its side of the floor, which takes the paint of the far side.
        u, v = along(x, y)
        return paint(.94 * u, v - near * 3.9 if shaded else v, z)

    def panel(x, y, z):
        # The parapet in front, on all four faces. In 209 a dark seam lies right above it, and
        # its foot reaches the lower edge of the sprite, so its paint starts lower and is shorter.
        length, foot = (.94, 1.4) if k else (.9, 0)
        return paint(length * along(x, y)[0], near * w, foot + (z - base) * .75)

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

    for a, b in ((-inner, 0), (0, inner)):
        shaded = (a + b) * near > 0
        part.quad(at(-16, a, deck), at(16, a, deck), at(16, b, deck), at(-16, b, deck), ("tile", boards))
    for u in (-15.95, 15.95):
        part.quad(at(u, -w, base), at(u, w, base), at(u, w, deck), at(u, -w, deck), 86)
    part.quad(at(-16, -w, base), at(16, -w, base), at(16, w, base), at(-16, w, base), 87)
    for s in (-1, 1):
        for v, foot in ((s * w, base), (s * inner, deck)):
            part.quad(at(-16, v, foot), at(16, v, foot), at(16, v, rail), at(-16, v, rail), ("tile", panel))
        part.quad(at(-16, s * inner, rail), at(16, s * inner, rail), at(16, s * w, rail), at(-16, s * w, rail), 87)
        for u in (-1, 1):
            # Both posts of neighbouring tiles meet at the seam.
            beam((u * 15.6, s * w, base), (u * 15.6, s * w, top), .42, (87, 147, 195, 86), 195)
            beam((u * 15.6, s * w, top - .4), (u * 7.6, s * w, rail), .24, (trim,) * 4)
            part.quad(at(u * 16, s * inner, deck), at(u * 16, s * w, deck), at(u * 16, s * w, rail),
                      at(u * 16, s * inner, rail), trim)
    for near, far in ((-15.95, -15.55), (15.55, 15.95)):
        for u, light in ((near, .9), (far, 1)):
            part.quad(at(u, -w, top - .8), at(u, w, top - .8), at(u, w, top - .1), at(u, -w, top - .1), bar, light)
        for z, light in ((top - .8, .8), (top - .1, 1)):
            part.quad(at(near, -w, z), at(far, -w, z), at(far, w, z), at(near, w, z), bar, light)
    return part


if __name__ == "__main__":
    export("city-catwalks.glb", [catwalk(209, 0, -2, 195, 86), catwalk(210, 1, -2.5, 147, 87)])
