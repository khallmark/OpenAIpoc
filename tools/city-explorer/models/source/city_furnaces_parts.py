"""Build city-furnaces.glb in Blender 5.3 without game art."""

import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from city_landmarks_parts import Landmark, plant_shell  # noqa: E402
from city_parts import export  # noqa: E402


def stack(m, y, rim, floor):
    # The mouth projects wider along Y. A narrow rolled lip turns back into
    # the throat, with the upper lining still visible in the classic view.
    def point(i, scale, z):
        a = i*pi/10
        if z in (53, rim-7) and i % 2:
            scale -= .045
        return 2+11*scale*cos(a), y+17*scale*sin(a), z

    for i in range(20):
        # Narrow recessed seams break up the vertical highlights on both sides.
        skin = (87, 87, 147, 87, 146, 145, 86, 147, 87, 147)[i % 10]
        gain = (.55, .72, .61, .54, .7, .88, .94, .82, .58, .64)[i % 10]
        profile = [(1.16, 43.8, 0, 1), (1.16, 45, 122, .76), (.89, 53, skin, gain),
                   (.87, rim-7, skin, gain), (1, rim-1, skin, gain), (1.02, rim, 145, .85),
                   (.88, rim, 195, 1), (.82, rim-6, 87, .88), (.75, floor, 244, 1)]
        for (r, z, *_), (R, Z, ink, light) in pairwise(profile):
            m.quad(point(i, r, z), point(i+1, r, z), point(i+1, R, Z), point(i, R, Z), ink, light)
        if i % 2 == 0:
            m.quad((2, y, floor), *(point(j, .75, floor) for j in range(i, i+3)), 244)


def twin(s):
    # Preserve the twin plant's composite-painted arch and stepped glazing.
    m = plant_shell(s)
    m.name = "kiln-front" if s > 0 else "kiln-back"
    stack(m, -5.9+s*41, 70, 47)
    for side in (-1, 1):
        def edge(x, z):
            return side*x, s*63.35-8, z

        m.quad(edge(34, 40), edge(47, 40), edge(47, 42), edge(34, 42), 180)
        for x in (37, 40, 43):
            m.quad(edge(x, 42), edge(x+1, 42), edge(x+1, 44), edge(x, 44), 29)
    return m


def hall(kind):
    # Offsets from the 698/673 cell. The first and last halls face away
    # from the link. The intervening cells carry only the square cross hall.
    m = Landmark("kiln-" + kind)
    s = 1 if kind in ("single", "last") else -1
    origin = {"first": 15, "middle": 8, "last": 1, "single": 1}[kind]
    inner = -20

    def at(x, y, z):
        return x, origin+s*y, z

    for side in (-1, 1):
        x = side*47
        for a, b, ink in ((inner, 0, 24), (0, 22, 178)):
            m.quad(at(0, a, 44), at(x, a, 44), at(x, b, 44), at(0, b, 44), ink)
        for y in (inner, 22):
            m.quad(at(0, y, 0), at(x, y, 0), at(x, y, 44), at(0, y, 44), 26, .78)
        m.quad(at(x, inner, 0), at(x, 22, 0), at(x, 22, 26), at(x, inner, 26), 27, .8)
        m.quad(at(x, inner, 26), at(x, 0, 26), at(x, 0, 44), at(x, inner, 44), 27, .8)
        m.quad(at(x, 0, 26), at(x, 22, 26), at(x, 22, 44), at(x, 0, 44), 87)
        for y, ink in ((-10, 147), (-9, 21), (-8, 87)):
            u = x+side*.1
            m.quad(at(u, y, 0), at(u, y+1, 0), at(u, y+1, 44), at(u, y, 44), ink)
        for z, top, ink in ((26, 40, 122), (40, 42, 179), (42, 44, 31)):
            m.quad(at(side*35, 22.1, z), at(x, 22.1, z), at(x, 22.1, top), at(side*35, 22.1, top), ink)
        m.quad(at(side*36, 20, 44.1), at(x, 20, 44.1), at(x, 22, 44.1), at(side*36, 22, 44.1), 30)

        # Three interlocking blue-glass fins step down to the link wall.
        if kind != "single":
            for j in range(3):
                u, v = 2+side*(24-4*j), inner-4*j
                a, b, c = (u, v), (u, v-4), (u-side*4, v-4)
                for p, q, ink in ((a, b, 229), (b, c, 226)):
                    m.quad(at(*p, 0), at(*q, 0), at(*q, 44), at(*p, 44), ink)
                m.quad(at(*b, 44), at(*c, 44), at(c[0], inner, 44), at(u, inner, 44), 224)

    if kind == "single":
        # CITY 694-696 close the short hall without another chimney.
        def rear(i, z):
            a = i*pi/16
            return at(34*cos(a), inner-25*sin(a), z)

        for i in range(16):
            j = i+1
            for low, high, ink in ((0, 22, 226+i//5), (22, 42, 87), (42, 44, 180)):
                m.quad(rear(i, low), rear(j, low), rear(j, high), rear(i, high), ink)
            m.quad(at(0, inner, 44), rear(i, 44), rear(j, 44), at(0, inner, 44), 178)

    if kind != "middle":
        def bay(i, z):
            a = i*pi/20
            return at(33*cos(a), 22+32*sin(a), z)

        def head(k):
            return bay(k, 22+12*sin((k-7)*pi/6) if 7 < k < 13 else 22)

        for i in range(20):
            j = i+1
            arch = 7 <= i < 13
            glass = 224+12-i if arch else (229 if i < 10 else 226)
            m.quad(bay(i, 0), bay(j, 0), head(j), head(i), 146 if i in (6, 13) else glass)
            m.quad(head(i), head(j), bay(j, 42), bay(i, 42), 146 if arch else 87)
            m.quad(bay(i, 42), bay(j, 42), bay(j, 44), bay(i, 44), 25 if arch else 180)
            m.quad(at(0, 22, 44), bay(i, 44), bay(j, 44), at(0, 22, 44), 24 if arch else 178)
        y = origin+s*32
        m.course(0, y, 13, 44, 0, y, 13, 49, 146, 147)
        m.course(0, y, 12, 49, 0, y, 12, 56, [146, 86, 147, 87], 18)
    stack(m, origin+2, 70 if s > 0 else 64, 46)
    return m


def link():
    m = Landmark("kiln-link")
    # One three-row interval. The ends disappear inside the adjoining halls.
    m.span(-10, 14, [(26, 0), (26, 43.9), (92, 43.9), (92, 0)], [27, 24, 27], 27)
    m.tube([(2, 21, 47), (2, 95, 47)], 5, [87, 86, 85, 145, 86, 87, 87, 244, 87, 87], (1, 0, 0))
    return m


if __name__ == "__main__":
    parts = [twin(1), twin(-1), link()]
    parts.extend(hall(kind) for kind in ("single", "first", "middle", "last"))
    export("city-furnaces.glb", parts)
