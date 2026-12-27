"""SkyDome, in Toronto bake axes relative to (290,3595,16). Blender 5.3:
blender -b -t 2 --factory-startup --python-exit-code 1 -P stadium.py
Pass -- /path/to/stadium.blend to keep a packed editable copy of the high mesh.

IBI Group interior: torontosocietyofarchitects.ca/buildings/skydome-now-rogers-centre/
Roof tracks and stack: commons.wikimedia.org/wiki/File:Rogers_Centre_open_and_closed.jpg
Hotel: www.marriott.com/en-us/hotels/yyzcc-toronto-marriott-city-centre-hotel/photos/
The tears, surviving bays and collapsed panel are imagined. No photographic textures.
"""

import json
import random
import struct
import sys
import zlib
from math import cos, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

OUT = Path(__file__).parent
STONE, LEDGE, CHAR, GLASS, RUST, STEEL, SKIN, BLUE, GOLD, RED, SIGN, SEATS = range(12)


def atlas():
    # Left half: four light levels of each finish. Right half: the whole playing field.
    rng = np.random.default_rng(1989)
    y, x = np.mgrid[:768, :768]

    def noise(w, h):
        a = rng.standard_normal((h + 1, w + 1))
        u, v = x * w / 768, y * h / 768
        i, j = u.astype(int), v.astype(int)
        a0 = a[j, i] * (1 - u % 1) + a[j, i + 1] * (u % 1)
        a1 = a[j + 1, i] * (1 - u % 1) + a[j + 1, i + 1] * (u % 1)
        return a0 * (1 - v % 1) + a1 * (v % 1)

    grain = noise(750, 740) * 10 + noise(120, 120) * 9 + noise(29, 28) * 12
    stains = np.maximum(0, noise(220, 11) + noise(32, 9) - 0.45)
    image = np.zeros((768, 1536, 3), dtype=np.uint8)
    for row, color in enumerate(
        [
            "ae9f88",
            "d2c4aa",
            "413939",
            "34434a",
            "995638",
            "73685a",
            "d5d0bd",
            "315377",
            "d69b42",
            "984236",
            "242528",
            "366699",
        ]
    ):
        yy, xx = np.s_[row * 64 : row * 64 + 64], np.s_[:192]
        u, v = x[yy, xx], y[yy, xx] % 64
        paint = np.array(list(bytes.fromhex(color))) + grain[yy, xx, None] * 0.8
        if row == GLASS:
            paint[:] = [41, 55, 64]
            paint += (u // 12 % 3)[..., None] * 6
            paint[(u % 12 < 2) | (v % 20 < 2)] = [122, 119, 104]
        elif row == SEATS:
            paint += (np.cos(u * tau / 12) * 17 - (v / 64) ** 2 * 54)[..., None]
            paint[u % 12 < 2] *= 0.21
            paint[(v < 9) & (u % 12 > 1)] += 46
            paint[(u // 12 % 11 == 4)] *= 0.58
        elif row == SKIN:
            paint[u % 24 < 2] *= 0.65
            paint[u % 24 == 2] += 25
        elif row == STONE:
            paint[(u % 48 == 0) | (v % 32 == 0)] *= 0.65
        if row != GLASS:
            paint -= stains[yy, xx, None] * [24, 34, 39]
            paint += (np.sin(v / 64 * np.pi) * 22 - 16)[..., None]
        for col, gain in enumerate((0.45, 0.64, 0.81, 1.0)):
            image[yy, col * 192 : (col + 1) * 192] = np.clip(paint * gain, 0, 255)

    X, Y = (x - 384) / 3, (y - 384) / 3
    d = np.hypot(X, Y)
    field = (
        np.array([100, 105, 70])
        + (grain + noise(9, 10) * 16 + (x // 36 % 2) * 6)[..., None]
    )
    home = 77 - Y
    clay = (
        (home > abs(X)) & (np.hypot(X, home - 30) < 62) & (abs(home - 32) + abs(X) > 29)
    )
    clay |= (abs(home - abs(X)) < 3) & (home > 0) & (home < 35)
    clay |= (np.hypot(X, home) < 8) | (np.hypot(X, home - 31) < 5) | (d > 101)
    field[clay] = [139, 89, 61] + grain[clay, None]
    chalk = (abs(home - abs(X)) < 0.55) & (home > 0)
    for a, b in [(0, 0), (32, 32), (-32, 32), (0, 64)]:
        chalk |= abs(X - a) + abs(home - b) < 1.7
    field[chalk] += 85
    field -= np.maximum(0, noise(23, 20) + grain * 0.024)[..., None] * [22, 27, 24]
    image[:, 768:] = np.clip(
        field * np.clip((119 - d[..., None]) / 20, 0.42, 1), 0, 255
    )

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data))
        )

    # Faded raised lettering, in the unused margin above the circular field.
    letters = {
        "R": [30, 17, 17, 30, 20, 18, 17],
        "O": [14, 17, 17, 17, 17, 17, 14],
        "G": [15, 16, 16, 23, 17, 17, 15],
        "E": [31, 16, 16, 30, 16, 16, 31],
        "S": [15, 16, 16, 14, 1, 1, 30],
        "C": [15, 16, 16, 16, 16, 16, 15],
        "N": [17, 25, 25, 21, 19, 19, 17],
        "T": [31, 4, 4, 4, 4, 4, 4],
        "M": [17, 27, 21, 21, 17, 17, 17],
        "A": [14, 17, 17, 31, 17, 17, 17],
        "I": [14, 4, 4, 4, 4, 4, 14],
        "1": [4, 12, 4, 4, 4, 4, 14],
        "5": [31, 16, 16, 30, 1, 1, 30],
        " ": [0] * 7,
    }
    for label, start, color in [
        ("ROGERS CENTRE", 768, [151, 43, 28]),
        ("MARRIOTT", 1120, [231, 222, 201]),
        ("GATE 15", 1344, [231, 222, 201]),
    ]:
        width = 24 * len(label)
        line = np.zeros((7, 6 * len(label)), bool)
        for j, letter in enumerate(label):
            line[:, 6 * j : 6 * j + 5] = np.array(letters[letter])[:, None] & (
                16,
                8,
                4,
                2,
                1,
            )
        sign = image[:40, start : start + width]
        sign[:] = image[:40, 384 : 384 + width] if start == 768 else [29, 43, 61]
        mask = line.repeat(4, 0).repeat(4, 1)
        sign[8:36][mask] //= 3
        sign[5:33][mask] = np.clip(color + grain[:28, :width, None][mask] * 1.6, 0, 255)

    # Three unused scoreboard swatches hold smoked hotel glazing. The alternating
    # spandrels, parted drapes and mullions belong to the room, not the stadium.
    u, v = x[:64, :192], y[:64, :192]
    for k in range(3):
        glass = [40, 66, 95] + (16 * k - 0.5 * v + 9 * np.sin(u / 35))[..., None]
        curtains = (u % 46 < 9) | (u % 46 > 39)
        glass[curtains] += (14 + 10 * np.cos(u[curtains] * 0.9))[:, None]
        glass[v > 46] *= 0.57
        glass[(u % 23 < 1) | (v == 46) | (v == 5)] = [147, 155, 155]
        image[640:704, 192 * k : 192 * (k + 1)] = np.clip(glass, 0, 255)
    raw = b"".join(b"\0" + line.tobytes() for line in image)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1536, 768, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def section(name, *rests):
    global points, faces, uv
    points, faces, uv = [], [], []
    sections[name] = (rests, points, faces, uv)


def face(mat, a, b, c, d, light=3):
    k = len(points)
    points.extend((a, b, c, d))
    faces.append((k, k + 1, k + 2, k + 3))
    if mat is None:
        uv.extend(((1152 + 3 * p.x) / 1536, 0.5 + p.y / 256) for p in (a, b, c, d))
    else:
        uv.extend(
            ((light * 192 + u) / 1536, (mat * 64 + v) / 768)
            for u, v in [(3, 60), (188, 60), (188, 3), (3, 3)]
        )


def solid(mat, bottom, top, light=3):
    face(mat, *top, light)
    face(mat, *reversed(bottom), 0)
    for i in range(4):
        j = (i + 1) % 4
        face(
            mat,
            bottom[i],
            bottom[j],
            top[j],
            top[i],
            max(0, light - (1 if i % 2 else 2)),
        )


def bar(a, b, w, mat=RUST):
    axis = (b - a).normalized()
    u = (
        axis.cross(
            Vector((0, 0, 1)) if abs(axis.z) < 0.95 else Vector((1, 0, 0))
        ).normalized()
        * w
        * 0.5
    )
    v = axis.cross(u)
    solid(mat, *[[p - u - v, p + u - v, p + u + v, p - u + v] for p in (a, b)])


def polar(t, r, z):
    return Vector((cos(t * tau / 24) * r, sin(t * tau / 24) * r, z))


def bay(a, b, r, R, z, Z, mat=STONE, light=3):
    solid(
        mat,
        *[
            [polar(a, r, h), polar(a, R, h), polar(b, R, h), polar(b, r, h)]
            for h in (z, Z)
        ],
        light,
    )


def wall(a, b, r, z, Z, mat, light=3):
    face(mat, polar(a, r, z), polar(b, r, z), polar(b, r, Z), polar(a, r, Z), light)


def marriott_sign(a, b, r, z, height):
    wall(b, a, r, z, z + height, SIGN)
    uv[-4:] = [
        (x / 1536, y / 768) for x, y in [(1121, 39), (1311, 39), (1311, 1), (1121, 1)]
    ]


def hotel_front(i, low):
    # Blue Jays Way. The ribbon of rooms steps up over the covered arrival court.
    section(f"marriott_{i}", f"grandstand_{i}")
    for j in range(4):
        a, b = i + j / 4, i + (j + 1) / 4
        top = 90 if 16.75 <= a < 18.5 else 80
        bay(a, b, 192, 204, top - 2, top, STEEL)
        if top > 80:
            bay(a, b, 191, 198, 78, 89, CHAR)
        for floor, z in enumerate(range(20, top, 10)):
            bay(a, b, 194, 203, z, z + 1, STEEL, 2)
            if (i, j, floor) in (
                (15, 1, 3),
                (15, 2, 3),
                (16, 0, 1),
                (18, 2, 4),
                (19, 1, 0),
            ):
                bar(polar(a, 203, z), polar(b, 205, z + 7), 0.65, STEEL)
                continue
            wall(a, b, 203, z + 0.6, z + 10, SIGN, (i + 2 * j + floor // 2) % 3)
        bar(polar(a, 203, 20), polar(a, 203, top), 0.55, LEDGE)
        if not low:
            for z in range(20, top, 10):
                bar(polar(a, 203, z), polar(b, 203, z), 0.4, LEDGE)
    if i == 16:
        bay(16.03, 16.71, 196, 204, 79, 86, STEEL)
        marriott_sign(16.04, 16.7, 205, 79.5, 6)
        section("marriott_canopy", "arcade_16")
        bay(16.08, 16.95, 185, 214, 15, 17, LEDGE)
        marriott_sign(16.32, 16.71, 214, 14.7, 3.6)
        for a in (16.14, 16.89):
            bay(a, a + 0.035, 210, 212, 0, 15, STEEL)
            if not low:
                for j in range(6):
                    bar(polar(a, 187 + 4 * j, 15), polar(a, 191 + 4 * j, 12), 0.35)
                    bar(
                        polar(a, 191 + 4 * j, 12),
                        polar(a, 191 + 4 * j, 15),
                        0.35,
                        STEEL,
                    )
                bar(polar(a, 187, 12), polar(a, 211, 12), 0.5, STEEL)
        for j, a in enumerate((16.1, 16.2, 16.82, 16.92)):
            bar(polar(a, 213, 0), polar(a, 213, 39 + j % 3 * 3), 0.36, LEDGE)
            if j in (1, 3):
                p = polar(a, 213, 38 + j % 3 * 3)
                face(
                    RED,
                    p,
                    p + Vector((-3, 1, -0.5)),
                    p + Vector((-4, 1, -3)),
                    p - Vector((0, 0, 2)),
                )


def bowl(low):
    section("diamond")
    for i in range(24):
        face(
            None,
            polar(i, 114, 0.6),
            polar(i + 0.5, 114, 0.6),
            polar(i + 1, 114, 0.6),
            Vector((0, 0, 0.6)),
        )
        wall(i, i + 1, 114, 0, 0.6, CHAR)
    for i in range(24):
        hotel = 16 <= i <= 19
        breach = i in (2, 10, 11, 21)
        base, deck = f"arcade_{i}", f"grandstand_{i}"
        section(base)
        bay(i, i + 1, 110, 201, 0, 2, CHAR)
        bay(i, i + 1, 110, 115, 1, 7, BLUE)
        bay(i, i + 1, 150, 183, 1, 25, CHAR, 2)
        bay(i, i + 1, 147, 200, 23, 26)
        for j in range(4):
            t = i + j / 4
            bay(t, t + 0.056, 182, 201, 1, 24, STONE)
            if not low and not 15 <= i <= 19:
                wall(t + 0.056, t + 0.25, 184, 2, 14, GLASS, 1)
                bay(t + 0.05, t + 0.25, 192, 202, 13, 15, LEDGE)
                bay(t + 0.05, t + 0.25, 199, 201, 15, 18, RED if i % 3 == 0 else BLUE)
        if 15 <= i <= 19:
            for j in range(4):
                a = i + j / 4
                wall(a, a + 0.25, 201.5, 2, 20, SIGN, 1)
            if i == 15:
                bay(15.41, 15.91, 199, 205, 10, 15, LEDGE)
                wall(15.88, 15.44, 205.5, 10.5, 14.5, SIGN)
                uv[-4:] = [
                    (x / 1536, y / 768)
                    for x, y in [(1345, 39), (1511, 39), (1511, 1), (1345, 1)]
                ]
                for j in range(5):
                    a = 15.41 + 0.1 * j
                    wall(a, a + 0.1, 202, 0, 10, GLASS, 1)
                    bar(polar(a, 203, 0), polar(a, 203, 10), 0.5, STEEL)
            if i == 16:
                bay(16.27, 16.76, 199, 205, 0, 2, LEDGE)
                for step in range(5):
                    bay(
                        16.27,
                        16.76,
                        204 + step,
                        205 + step,
                        0,
                        1.8 - 0.36 * step,
                        LEDGE,
                    )
                for a in (16.29, 16.74):
                    bar(polar(a, 204, 2), polar(a, 204, 3.7), 0.16, STEEL)
                    bar(polar(a, 208, 0), polar(a, 208, 2.1), 0.16, STEEL)
                    bar(polar(a, 204, 3.7), polar(a, 208, 2.1), 0.16, STEEL)
                for j in range(4):
                    a = 16.32 + j * 0.1
                    bay(a, a + 0.1, 201, 202, 2, 10, CHAR)
                    wall(a, a + 0.1, 202.3, 2, 10, SIGN, 0)
                    for t in (a, a + 0.098):
                        bar(polar(t, 202.5, 2), polar(t, 202.5, 10), 0.3, LEDGE)
                    bar(
                        polar(a + 0.08, 202.6, 4),
                        polar(a + 0.08, 202.6, 6),
                        0.18,
                        LEDGE,
                    )
        elif not i % 3:
            bay(i + 0.25, i + 0.8, 198, 209, 0, 12)
            for j in range(1 if low else 6):
                n = 1 if low else 6
                bay(
                    i + 0.27,
                    i + 0.78,
                    208 + 6 * j / n,
                    208 + 6 * (j + 1) / n,
                    0,
                    3 * (1 - j / n),
                    LEDGE,
                )
            wall(i + 0.3, i + 0.75, 209.1, 3, 11, GLASS)
            bay(i + 0.22, i + 0.82, 198, 212, 11, 13, LEDGE)
        if not breach:
            section(deck, base)
            for z in (26, 43, 60):
                bay(i, i + 1, 163, 196, z, z + 2, LEDGE)
                bay(i, i + 1, 170, 174, z, z + 17, CHAR)
                if hotel or (i % 5 != 1 and i % 4 != 0):
                    wall(i, i + 1, 190, z + 2, z + 16, GLASS, 2)
                for j in range(2 if low else 4):
                    t = i + j / (2 if low else 4)
                    bay(t, t + 0.06, 187, 198, z, z + 17)
                if not low:
                    bay(i, i + 1, 193, 197, z + 2, z + 6, STONE)
                    if i % 5 == 1:
                        bar(polar(i, 189, z + 2), polar(i + 0.99, 189, z + 17), 1.3)
            bay(i, i + 1, 168, 198, 76, 79, STONE)
            bay(i, i + 1, 177, 180, 79, 81, STEEL)
            # Precast skin outside the column line. At a breach the surviving
            # panels hang off the edge beams, revealing the galleries behind.
            for j in range(4):
                a, b = i + j / 4, i + (j + 1) / 4
                if i in (1, 9, 20, 23) and j > 0:
                    if not low:
                        for z in (29, 46, 63):
                            p, q = polar(a, 197, z), polar(b, 197, z)
                            face(
                                STONE,
                                p,
                                q,
                                polar(b, 201, z - random.uniform(1, 9)),
                                polar(a, 204, z - random.uniform(2, 13)),
                                2,
                            )
                            bar(q, polar(b - 0.09, 201, z - 11), 0.55)
                    continue
                if i % 4 == 0 and j in (1, 2):
                    continue
                for z in (26, 43, 60):
                    if (i * 13 + j * 5 + z) % 17 < 3:
                        continue
                    bay(a, b, 196, 200, z, z + 12, STONE)
                    wall(a, b, 199, z + 12, z + 16, GLASS, 1)
            bay(i, i + 1, 192, 201, 66, 79, STONE)
            if not low and i % 4 == 0:
                # Switchback escape stairs visible behind the stripped bays.
                for flight in range(3):
                    start = 28 + 17 * flight
                    for step in range(12):
                        a = i + 0.25 + (11 - step if flight % 2 else step) / 24
                        z = start + step * 17 / 12
                        bay(a, a + 0.045, 177, 187, z - 2, z, STONE, 2)
                    a, b = (i + 0.75, i + 0.25) if flight % 2 else (i + 0.25, i + 0.75)
                    bar(polar(a, 187, start + 2), polar(b, 187, start + 19), 0.6, RUST)
                    for t in (a, b):
                        bay(t - 0.045, t + 0.045, 174, 189, start - 2, start, STEEL)
            if i in (5, 6):
                for j in range(4):
                    a = i + j * 0.25
                    u = 768 + 39 * (7 - (i - 5) * 4 - j)
                    face(
                        STONE,
                        polar(a + 0.25, 202, 67),
                        polar(a, 202, 67),
                        polar(a, 202, 78),
                        polar(a + 0.25, 202, 78),
                    )
                    uv[-4:] = [
                        ((u + x) / 1536, y / 768)
                        for x, y in [(0, 39), (39, 39), (39, 1), (0, 1)]
                    ]
            if hotel:
                bay(i, i + 1, 135, 171, 26, 78, STONE)
                for z in (33, 44, 55, 66):
                    for j in range(3):
                        a, b = i + j / 3, i + (j + 1) / 3
                        wall(b, a, 133, z, z + 8, SIGN, (j + i + z) % 3)
                        bay(a, b, 132, 136, z - 1, z, LEDGE)
                        bay(a, a + 0.036, 132, 136, z, z + 9, STONE)
                if i in (17, 18):
                    bay(i, i + 1, 127, 135, 31, 62, STEEL)
                    wall(i + 1, i, 126, 33, 60, SIGN)
            if 15 <= i <= 19:
                hotel_front(i, low)
        else:
            for t, h in [(i + 0.03, 49), (i + 0.72, 36)]:
                bay(t, t + 0.08, 183, 194, 26, h)
                bar(polar(t, 188, h), polar(t + 0.27, 168, 26), 2)
            for j in range(5):
                r = 139 + j * 11
                a, b = i + 0.05, i + random.uniform(0.58, 0.95)
                z = 24 + random.uniform(0, 4)
                slab = [
                    polar(a, r, z + 6),
                    polar(a, r + 11, z + 11),
                    polar(b, r + 9, 24),
                    polar(b - 0.12, r, 21),
                ]
                solid(STONE, slab, [p + Vector((0, 0, 3)) for p in slab], 2)
                if not low:
                    for k in range(4):
                        p = slab[0].lerp(slab[1], 0.15 + k * 0.2)
                        bar(
                            p,
                            polar(i - 0.06, r + k * 2, z + random.uniform(1, 13)),
                            0.48,
                        )
                    bar(slab[1], polar(i + 0.7, 194, 27), 2, STEEL)

        for level, (r, R, z, Z) in enumerate(
            [(114, 153, 6, 25), (141, 165, 31, 43), (148, 174, 49, 75)]
        ):
            if level and (hotel or breach):
                continue
            section(f"tier_{level}_{i}", deck if level else base)
            end = 0.64 if i in (1, 9, 20) and level == 2 else 1
            if level:
                bay(i, i + end, R - 5, 171, Z - 6, Z - 2, CHAR)
                bay(i, i + end, r, 171, z - 5, z - 3, CHAR)
                wall(i + end, i, 162, z - 10, z - 5, GLASS, 1)
            count = (18, 9, 16)[level] if not low else (4, 2, 4)[level]
            for j in range(count):
                f, g = j / count, (j + 1) / count
                u, v = r + (R - r) * f, r + (R - r) * g
                h, H = z + (Z - z) * f, z + (Z - z) * g
                edge = i + end - (0.16 * random.random() if end < 1 else 0)
                if low:
                    bay(i, edge, u, v, h - 3, H, BLUE, 2)
                else:
                    bay(i, edge, u, v, h - 3, h, STONE, 2)
                    tunnel = level != 1 and j in (6, 7, 8, 9) and end == 1
                    gap = 0.11 if tunnel else 0.035
                    for a, b in [
                        (i + 0.04, i + 0.5 - gap),
                        (i + 0.5 + gap, edge - 0.01),
                    ]:
                        if b - a < 0.04 or random.random() < 0.065:
                            continue
                        # Twisted and missing banks under the failed spans.
                        scorched = i in (0, 2, 10, 21) and j < 12
                        light = random.choice([0, 1, 2] if scorched else [2, 3, 3])
                        if scorched:
                            a += random.random() * 0.15
                            b -= random.random() * 0.1
                            if b - a < 0.04:
                                continue
                        wall(b, a, v - 0.29, h, h + 1.45, SEATS, light)
                        face(
                            SEATS,
                            polar(a, u + 0.16, h + 0.5),
                            polar(b, u + 0.16, h + 0.5),
                            polar(b, v - 0.27, h + 0.5),
                            polar(a, v - 0.27, h + 0.5),
                            light,
                        )
                        wall(b, a, u + 0.16, h + 0.22, h + 0.5, BLUE, 1)
                    if tunnel:
                        bay(i + 0.39, i + 0.61, u, v, h, h + 0.25, CHAR, 0)
                        for t in (i + 0.38, i + 0.6):
                            bay(t, t + 0.025, u, v, h, h + 1.8, LEDGE)
                        if j == 9:
                            bay(i + 0.38, i + 0.625, u, v, h, h + 3, CHAR, 1)
                            bay(i + 0.37, i + 0.63, u, v, h + 3, h + 3.5, LEDGE)
                    if j % 3 == 0:
                        bay(i, i + 0.04, u, v, h, h + 0.15, GOLD)
            bay(i, i + end, r - 1, r + 1, z - 4, z, BLUE)
            if not low:
                bay(i, i + end, r - 2, r + 1, z, z + 0.6, LEDGE)
                for t in (i + 0.02, i + end - 0.02):
                    bar(polar(t, r, z + 1), polar(t, R, Z + 1), 0.45, GOLD)
                    bar(polar(t, r, z - 3), polar(t, R, Z - 3), 2, STEEL)


def roof(low):
    # Front chords of the nested panels ride on the east and west rail beds.
    for side, i in [(-1, 13), (1, 22)]:
        section(f"rail_{i}", f"grandstand_{i}")
        for x in (166, 179):
            bar(Vector((side * x, -104, 81)), Vector((side * x, -21, 81)), 5, LEDGE)
        for y in (-87, -52, -30):
            bar(Vector((side * 162, y, 84)), Vector((side * 181, y, 84)), 5, STEEL)

    def arch(x, y):
        return Vector(
            (
                x,
                y,
                89
                + (54 - panel * 5) * (1 - (x / 171) ** 2)
                - 0.0029 * (y - front) ** 2,
            )
        )

    down = Vector((0, 0, 12))
    for panel, (front, back) in enumerate([(-92, -178), (-59, -98), (-28, -64)]):
        for side, i in [(-1, 13), (1, 22)]:
            section(f"shell_{panel}_{i}", f"rail_{i}")
            n = (10, 8, 6)[panel] if side < 0 else (10, 5, 3)[panel]
            for k in range(n):
                x, X = side * (170 - 17 * k), side * (153 - 17 * k)
                a, b = arch(x, front), arch(X, front)
                bar(a, b, 2.6, LEDGE)
                bar(a - down, b - down, 2, STEEL)
                bar(a - down, b, 1.4)
                bar(a, b - down if not low else a - down, 1.1, STEEL)

                c, d = (
                    arch(u, back + 76 * (u / 170) ** 2 if panel == 0 else back)
                    for u in (x, X)
                )
                bar(a, c, 1.5, STEEL)
                bar(c, d, 1.7)
                if panel == 0:
                    # Deep fixed rear drum descends to the hotel roof.
                    foot, heel = Vector((x, c.y, 78)), Vector((X, d.y, 78))
                    bar(c, foot, 2, STEEL)
                    bar(foot, d, 1.4)
                    if k not in (2, 7):
                        face(SKIN, foot, heel, d, c, 2)
                if k not in (n - 1, n - 2) and (k + panel + i) % 6:
                    face(
                        SKIN,
                        a + Vector((0, 1.5, 2)),
                        b + Vector((0, 1.5, 2)),
                        b + Vector((0, 1.5, -5)),
                        a + Vector((0, 1.5, -5)),
                    )
                if not low:
                    bar(a - down, c, 1.2)
                    bar(c, b, 1, STEEL)
                if (k + panel + i) % 7 == 0 or (k == n - 1 and panel):
                    continue
                strips = 1 if low else 4
                torn = (k + panel + i) % 5 in (0, 1) or k == n - 2
                for j in range(strips):
                    u, v = j / strips, (j + 1) / strips
                    p, q = a.lerp(b, u), a.lerp(b, v)
                    e, f = c.lerp(d, u), c.lerp(d, v)
                    if torn:
                        p = p.lerp(e, random.uniform(0.05, 0.78))
                        q = q.lerp(f, random.uniform(0.05, 0.58))
                        p.z -= random.uniform(2, 13)
                        q.z -= random.uniform(1, 7)
                    face(
                        SKIN,
                        p + Vector((0, 0, 1)),
                        q + Vector((0, 0, 1)),
                        f + Vector((0, 0, 1)),
                        e + Vector((0, 0, 1)),
                    )
                    if not low:
                        bar(p, e, 0.55, STEEL)

    # The rotating south panel has peeled away from its ring.
    for i in (4, 5, 6, 7, 8):
        section(f"visor_{i}", f"grandstand_{i}")
        for j in range(2 if low else 5):
            a, b = i + j / (2 if low else 5), i + (j + 1) / (2 if low else 5)
            p, q = polar(a, 179, 81), polar(b, 179, 81)
            h = 104 - 5 * abs(a - 6)
            r, s = polar(a, 144, h), polar(b, 144, 104 - 5 * abs(b - 6))
            bar(p, r, 1.6, STEEL)
            bar(r, s, 1.8, LEDGE)
            bar(p, s, 1.1)
            bar(p, q, 2, STEEL)
            if not low:
                bar(r - down * 0.55, s - down * 0.55, 1.4, STEEL)
                bar(p, r - down * 0.55, 1.2)
                bar(r, s - down * 0.55, 1.1)
            if i != 7 and j != 1:
                face(SKIN, p, q, q.lerp(s, random.uniform(0.45, 1)), r)

    section("fallen_slider")

    def bent(k, y):
        return Vector((19 + k * 15, y, 1.2 + max(0, k - 5) * 8))

    for j in range(10):
        a, b, c, d = bent(j, 18), bent(j + 1, 18), bent(j + 1, 52), bent(j, 52)
        for p, q in [(a, b), (d, c)]:
            bar(p, q, 2.4, STEEL)
            bar(p + down, q + down, 2, LEDGE)
            bar(p, q + down, 1.5)
            bar(p + down, q, 1.1, STEEL)
        bar(a + down, d + down, 2)
        bar(a, c, 1.3, STEEL)
        if j not in (2, 6, 7):
            for k in range(4):
                l, r = k / 4, (k + 1) / 4
                p, q = a.lerp(b, l) + down, b.lerp(a, 1 - r) + down
                s, t = d.lerp(c, l) + down, d.lerp(c, r) + down
                if j in (0, 3, 5, 8):
                    s = p.lerp(s, random.uniform(0.25, 1)) - down * random.uniform(
                        0.15, 0.8
                    )
                    t = q.lerp(t, random.uniform(0.55, 1)) - down * 0.25
                face(SKIN, p, q, t, s, 2)
                if not low:
                    bar(p, s, 0.6, STEEL)
        if j < 6:
            tip = Vector((a.x + random.uniform(-7, 9), random.uniform(59, 73), 1))
            bar(d + down, tip, 1.4, STEEL)
            face(STEEL, d, c, tip + Vector((8, 0, 0)), tip, 2)


def export(path, png):
    # Preserve raw Z-up coordinates, empty support lists and identity nodes. The
    # standard glTF exporter changes axes and omits empty custom array properties.
    data = bytearray()
    views, accessors, nodes, meshes = [], [], [], []

    def view(raw):
        data.extend(bytes(-len(data) % 4))
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw)})
        data.extend(raw)
        return len(views) - 1

    def accessor(a, kind):
        item = {
            "bufferView": view(a.tobytes()),
            "componentType": 5123 if kind == "SCALAR" else 5126,
            "count": len(a),
            "type": kind,
        }
        views[-1]["target"] = 34963 if kind == "SCALAR" else 34962
        if kind == "VEC3":
            item.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        accessors.append(item)
        return len(accessors) - 1

    for name, (rests, verts, quads, tex) in sections.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], quads)
        mesh.materials.append(material)
        layer = mesh.uv_layers.new()
        layer.data.foreach_set(
            "uv", np.array([(u, 1 - v) for u, v in tex], "f").ravel()
        )
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj["supports"] = list(rests)
        pos = np.empty((len(mesh.vertices), 3), "f")
        mesh.vertices.foreach_get("co", pos.ravel())
        mesh.calc_loop_triangles()
        idx = np.empty((len(mesh.loop_triangles), 3), "i")
        mesh.loop_triangles.foreach_get("vertices", idx.ravel())
        assert len(pos) < 65536
        attrs = {
            "POSITION": accessor(pos, "VEC3"),
            "TEXCOORD_0": accessor(np.array(tex, "f"), "VEC2"),
        }
        primitive = {
            "attributes": attrs,
            "indices": accessor(idx.astype("<u2").ravel(), "SCALAR"),
            "material": 0,
        }
        nodes.append({"name": name, "mesh": len(meshes), "extras": {"supports": rests}})
        meshes.append({"name": name, "primitives": [primitive]})
    image = {"bufferView": view(png), "mimeType": "image/png"}
    pbr = {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1}
    doc = {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": len(data)}],
        "images": [image],
        "textures": [{"source": 0}],
        "materials": [{"doubleSided": True, "pbrMetallicRoughness": pbr}],
    }
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    data.extend(bytes(-len(data) % 4))
    path.write_bytes(
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(header) + len(data), len(header), b"JSON"
        )
        + header
        + struct.pack("<I4s", len(data), b"BIN\0")
        + data
    )


png = atlas()
for low in (True, False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = bpy.data.materials.new("Oxidised steel, precast and faded enamel")
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.new(
        "SkyDome.png", width=1536, height=768, alpha=False
    )
    texture.image.pack(data=png, data_len=len(png))
    texture.image.source = "FILE"
    material.node_tree.links.new(
        texture.outputs[0], material.node_tree.nodes["Principled BSDF"].inputs[0]
    )
    random.seed(1989)
    sections = {}
    bowl(low)
    roof(low)
    export(OUT / ("stadium-low.glb" if low else "stadium.glb"), png)
if "--" in sys.argv:
    bpy.ops.wm.save_as_mainfile(
        filepath=str(Path(sys.argv[-1]).resolve()), compress=True
    )
