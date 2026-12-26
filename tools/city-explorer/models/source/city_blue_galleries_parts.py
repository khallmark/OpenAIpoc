"""Build city-blue-galleries.glb in Blender without reference files."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_parts import Part, export  # noqa: E402
from city_landmarks_parts import Landmark  # noqa: E402


def vault(t):
    part = Landmark(f"gallery-{t}")
    north_south = t in (481, 489)
    if north_south:
        glass = (10, 11, 11, 10, 9, 8, 7, 7, 6, 7, 7, 8, 9, 10, 11, 11)
    else:
        glass = (8, 8, 9, 9, 9, 8, 7, 6, 7, 7, 7, 8, 9, 9, 10, 10)

    def point(u, v, z):
        return (v, u, z) if north_south else (u, v, z)

    # The viewer tests the actual facets for flight and camera picks. Retain
    # the two radii, the spring line and the raised bands of the old vault.
    def arc(u, i, r=10):
        return point(u, r * cos(i*pi/16), 6 + r * sin(i*pi/16))

    for i, ink in enumerate(glass):
        part.quad(arc(-16, i), arc(16, i), arc(16, i+1), arc(-16, i+1), ink, .95 if t == 491 else 1)
        if t == 489:
            brass = (75, 73, 71, 69, 68, 69, 71, 74)[i//2]
            for u in (-9, 7):
                part.quad(arc(u, i, 10.5), arc(u+2, i, 10.5), arc(u+2, i+1, 10.5), arc(u, i+1, 10.5), brass)
        for u in (-16, 16):
            part.quad(arc(u, i), arc(u, i+1), arc(u, i+1, 7), arc(u, i, 7), 10 if 4 <= i < 12 else 11)

    for side in (-1, 1):
        v = side * 10
        if t == 481:
            # Splayed feet flank the dark arch. Keep the shadow panel in the
            # same plane: a literal hole lets an oblique pick through the wall.
            for s in (-1, 1):
                part.quad(point(16*s, v, 0), point(11*s, v, 0), point(3*s, v, 6), point(16*s, v, 6), 85)
            part.quad(point(-11, v, 0), point(11, v, 0), point(3, v, 6), point(-3, v, 6), 130, .32)
        elif t == 489:
            # Repeat the intact run of stone and brass under each roof strap.
            for center in (-8, 8):
                def shoe(x, y, z):
                    along = y - center + 2
                    return 40.5 - along, 34.3 + along/2 - z*.65

                part.quad(point(center-8, v, 0), point(center+8, v, 0), point(center+8, v, 6),
                          point(center-8, v, 6), ("tile", shoe))
        else:
            part.quad(point(-16, v, 0), point(16, v, 0), point(16, v, 6), point(-16, v, 6),
                      24 if t == 491 else 23)
        w = side * 7
        part.quad(point(-16, w, 0), point(16, w, 0), point(16, w, 6), point(-16, w, 6), 87)
    part.quad(point(-16, -10, 0), point(16, -10, 0), point(16, 10, 0), point(-16, 10, 0), 87)
    return part


def link(t):
    part = Part(f"gallery-{t}")
    z = 2 if t == 400 else 0
    # Preserve both clearance planes. Only the lower link reflects the sky.
    base = [(x, y, z) for x, y in ((-6, -16), (6, -16), (6, 16), (-6, 16))]
    top = [(x, y, z+5) for x, y, _ in base]
    part.quad(*base, 27 if t == 400 else 229, .68)
    for i, ink in enumerate((25, 27, 26, 27) if t == 400 else (227, 229, 226, 228)):
        j = (i+1) % 4
        part.quad(base[i], base[j], top[j], top[i], ink, .67 if ink == 27 else 1)
    if t == 400:
        part.quad(*top, 23)
    else:
        part.quad(*top, ("tile", lambda x, y, z: (30 + x*.67 - y*.29, 24 + y*.4)))
    return part


if __name__ == "__main__":
    export("city-blue-galleries.glb", [vault(481), vault(483), vault(489), vault(491), link(400), link(409)])
