"""The Port's roof pylon: a white eight-sided tent for a foot, and a banded
shaft that repeats on every floor above it."""

from fairground_parts import *

USES = ["fairground_parts.py"]

R, DIP, EDGE = 9.8, 1.2, 8.0
# [height, distance from the middle to a corner]
TENT = [(0.0, 24.4), (4.6, 24.4), (7.0, 23.8), (8.7, 22.5), (10.1, 20.2), (11.7, 16.4), (12.9, 8.0)]


def surfaces(p):
    return {
        "shell": paint(f"{p}.shell.paint", 0xB9B9B7, rough=0.42, vary=(0xA9A9A6, 0.12, 0.35), grime=(0x77746C, 0.25), bevel=0.12),
        "band": paint(f"{p}.band.trim", 0x9A8F50, rough=0.38, metal=0.75, vary=(0x7C713C, 0.5, 0.4), bevel=0.1),
    }


def shaft():
    p = "port-pylon-shaft"
    M = surfaces(p)
    M["wall"] = paint(f"{p}.channel.plate", 0x8C8E90, rough=0.55, metal=0.45, vary=(0x7B7D80, 0.15, 0.4), grime=(0x4A4844, 0.3), bevel=0.1)
    M["pipe"] = paint(f"{p}.pipe.trim", 0x6C7074, rough=0.35, metal=0.8, bevel=0.05)
    m = Mesh("shaft")
    # Three quarters of a round shaft. The fourth tile is empty in the maps.
    profile, mats = [(0.0, R)], []
    for i in range(4):
        h = 0.6 + 5 * i
        profile += [(h, R), (h + 0.15, R - 0.4), (h + 1.05, R - 0.4), (h + 1.2, R)]
        mats += [M["shell"], M["shell"], M["band"], M["shell"]]
    profile.append((TOP, R))
    turned(m, profile, mats + [M["shell"]], 15, start=-pi / 2, sweep=1.5 * pi)
    # A shallow service channel closes each side that faces the empty quarter.
    line = [(-EDGE, 0), (-EDGE, DIP), (DIP, DIP), (DIP, -EDGE), (0, -EDGE)]
    looks = [(1, 0), (0, -1), (-1, 0), (0, 1)]
    for (x, y), (X, Y), (u, v) in zip(line, line[1:], looks):
        plate(m, [at(x, y, 0), at(X, Y, 0), at(X, Y, TOP), at(x, y, TOP)], M["wall"], (u, -v, 0))
    # The cut edges follow the bands, so nothing shows through the grooves.
    for (h, r), (H, S) in zip(profile, profile[1:]):
        plate(m, [at(-r, 0, h), at(-EDGE, 0, h), at(-EDGE, 0, H), at(-S, 0, H)], M["shell"], (0, 1, 0))
        plate(m, [at(0, -r, h), at(0, -EDGE, h), at(0, -EDGE, H), at(0, -S, H)], M["shell"], (-1, 0, 0))
    rim = [at(R * cos(a), R * sin(a), TOP) for a in (-pi / 2 + 1.5 * pi * i / 15 for i in range(16))]
    plate_top = rim + [at(x, y, TOP) for x, y in line]
    m.f([m.v(v) for v in plate_top][::-1], M["shell"], False)
    for x, y in ((-4.6, 0.62), (0.62, -4.6)):
        rod(m, (x, y, 0), (x, y, TOP), 0.5, M["pipe"], sides=6)
        # Only the top end can show, when the floor above is cut away.
        m.f([m.v(at(x + 0.5 * cos(a), y - 0.5 * sin(a), TOP)) for a in (i * TAU / 6 for i in range(6))], M["pipe"], False)
        for h in (5, 15):
            a, b = (0.9, 0.55) if y > 0 else (0.55, 0.9)
            bare(m, (x - a, -y - b, h * TALL), (x + a, -y + b, h * TALL + 0.6), M["wall"])
    bake([m.object()], 512, occlusion=3.0)


def base():
    p = "port-pylon-base"
    M = surfaces(p)
    M["cloth"] = paint(f"{p}.cloth.suit", 0xF1F0EC, rough=0.62, bevel=0.15)
    M["crown"] = paint(f"{p}.crown.suit", 0xE3DD80, rough=0.62, bevel=0.15)
    M["cord"] = paint(f"{p}.cord.paint", 0x0F2FB8, rough=0.35, bevel=0.0)
    m = Mesh("tent")

    def corner(i, level):
        a = (i + 0.5) * TAU / 8
        return Vector(at(level[1] * cos(a), level[1] * sin(a), level[0]))

    for i in range(8):
        a, b = ([corner(n, level) for level in TENT] for n in (i, i + 1))
        hub = [Vector((0, 0, min(6, h) * TALL)) for h, _ in TENT]
        # Each side swells a little between its cords.
        out = ((a[0] + b[0]) / 2).normalized()
        ids = skin(m, [[p_, (p_ + q) / 2 + out * (0.35 if 0 < k < 6 else 0), q] for k, (p_, q) in enumerate(zip(a[:5], b[:5]))], M["cloth"], hub)
        # The white of each side ends in a point, under a yellow crown.
        left, mid, right = ids[4]
        l5, r5, peak = m.v(a[5]), m.v(b[5]), m.v((a[5] + b[5]) / 2 + out * 0.35)
        l6, r6 = m.v(a[6]), m.v(b[6])
        away = (m.verts[right] - m.verts[left]).cross(m.verts[peak] - m.verts[left]).dot(out) > 0

        def tri(ids, mat):
            m.f(ids if away else ids[::-1], mat)
        tri([left, mid, peak], M["cloth"])
        tri([mid, right, peak], M["cloth"])
        dl, dr, dp = (m.v(m.verts[n]) for n in (left, right, peak))
        tri([dl, dp, l5], M["crown"])
        tri([dr, r5, dp], M["crown"])
        tri([l5, dp, r5, r6, l6], M["crown"])
        m.tube([p_ + Vector((p_.x, p_.y, 0)).normalized() * 0.05 + Vector((0, 0, 0.05)) for p_ in a], lambda t: 0.5 - 0.15 * t, M["cord"], sides=3, caps=False)
    turned(m, [(12.5, 8.5), (16.1, 8.5), (16.15, R), (TOP, R), (TOP, 0.0)], [M["band"], M["shell"], M["shell"], M["shell"]], 24)
    bake([m.object()], 1024, occlusion=3.0)


SAME = {"kind": "prop", "space": "ground", "status": "pilot"}
MODELS = {
    "port-pylon-shaft": (shaft, {**SAME, "covers": ["08F94", "08F96", "08F98"],
        "inferred": ["service channel and pipes on the back; the maps have no tile for that quarter"]}),
    "port-pylon-base": (base, {**SAME, "covers": ["08F95", "08F97", "08F99", "08F100"],
        "inferred": ["the back three sides, which repeat the front"]}),
}
