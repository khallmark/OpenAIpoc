"""Posts under the people tubes, original parts 91-93, and three vents of the city wall that stand
without the rest of their vent, 122, 124 and 128."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_parts import Part, export  # noqa: E402

# Ink of each texel across the shaft, from its bright left edge to its dark right edge.
FLUTES = (18, 69, 70, 189, 74, 73, 74, 19, 87, 87, 194)
RADIUS, GROOVE = 3.9, .25

# Bottom and top of each case. The foot goes below a post whose support ends under its own level.
POSTS = {"plain": (0, 16.6), "stacked": (0, 16), "extended": (-14, 16.6), "gap": (0, 32.6), "foot": (-3.2, 0)}

# The hood of a whole vent, measured from its sprites in all four turns: height in its
# three levels, how far it bulges, and half its width. The louvre is flat, BACK behind the middle.
HOOD = ((16, 13.6, 14.5), (22, 12.25, 13.75), (26, 12, 13.75), (32, 10.5, 12.5), (37, 10.2, 10.75),
        (40, 9.5, 9.25), (43, 6.75, 7.75), (45.5, 3.5, 4.75), (47.7, .3, 2))
BACK, STEPS, EDGE = 7, 10, 1.2


def post(case):
    """A fluted shaft with the sprite's eleven inks on its front, and again on its back."""
    part = Part(f"tube-post-{case}")
    low, high = POSTS[case]
    n = len(FLUTES)
    # Clockwise from the left edge over the front to the right edge, then back behind.
    half = [math.radians(135 - 180 * i / n) for i in range(n + 1)]
    angles = half + [math.radians(-90) - a for a in half[-2:0:-1]]
    ring = [((RADIUS - GROOVE * (i % 2)) * math.cos(a), (RADIUS - GROOVE * (i % 2)) * math.sin(a))
            for i, a in enumerate(angles)]
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        part.quad((*b, low), (*a, low), (*a, high), (*b, high), FLUTES[min(i, 2 * n - 1 - i)])
    return part


def vent(tile, base, turned, red):
    """One level of the hood: a grey shell that bulges towards +X, or towards -X when
    turned, then a red rim of ink red, then the louvre."""
    part = Part(f"scenery-{tile}")
    sign = -1 if turned else 1
    hood = [ring for ring in HOOD if base <= ring[0] <= base + 16]

    def section(z, bulge, wide):
        arc = [math.pi * (i / STEPS - .5) for i in range(STEPS + 1)]
        points = [(-BACK, -wide), *((bulge * math.cos(a), wide * math.sin(a)) for a in arc), (-BACK, wide)]
        return [(sign * x, sign * y, z - base) for x, y in points]

    def shade(p, q, r):
        """The sprites light the shell from +Y and above. Inks 16 to 27 run from white to dark."""
        u, v = [q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        light = (.35 * n[0] + .7 * n[1] + .62 * n[2]) / math.hypot(*n)
        return round(min(27, max(16, 16 + 11 * (.95 - light) / 1.35)))

    rings = [section(*ring) for ring in hood]
    for low, high in zip(rings, rings[1:]):
        for i in range(len(low) - 1):
            points = low[i], low[i + 1], high[i + 1], high[i]
            if i in (0, len(low) - 2):
                ink = red if (i > 0) != turned else 38
            else:
                ink = shade(*points[:3])
            part.quad(*points, ink)

    def width(z):
        for (a, _, wa), (b, _, wb) in zip(hood, hood[1:]):
            if a <= z <= b:
                return wa + (wb - wa) * (z - a) / (b - a)

    # Slats are 3 high with a dark gap of 1.5 between them. The red rim ends in a dark edge.
    heights = {ring[0] for ring in hood}
    z = base
    while z < hood[-1][0]:
        heights |= {h for h in (z, z + 3) if h < hood[-1][0]}
        z += 4.5
    heights = sorted(heights)
    for a, b in zip(heights, heights[1:]):
        ink = 85 if (a - base) % 4.5 < 3 else 87
        wa, wb = width(a), width(b)
        ea, eb = max(0, wa - EDGE), max(0, wb - EDGE)
        for p, q, r, t, paint in ((wa, ea, eb, wb, 183), (ea, -ea, -eb, eb, ink), (-ea, -wa, -wb, -eb, 183)):
            part.quad(*((-sign * BACK, sign * y, h - base) for y, h in ((p, a), (q, a), (r, b), (t, b))), paint)
    return part, rings


def lid(part, ring, ink, up):
    for i in range(len(ring) // 2 - 1):
        points = [ring[i], ring[i + 1], ring[-2 - i], ring[-1 - i]]
        part.quad(*(points if up else points[::-1]), ink)


def vents():
    # Only the top of its vent is left of 122, so its louvre and its underside are open to view.
    top, rings = vent(122, 32, False, 33)
    lid(top, rings[0], 87, False)
    lid(top, rings[-1], 33, True)
    upper, rings = vent(124, 32, True, 33)
    lid(upper, rings[-1], 33, True)
    # 128 stands on a people tube. Its ring ends 2.75 below this level, and its glass lies lower.
    middle, rings = vent(128, 16, True, 36)
    lid(middle, rings[0], 87, False)
    foot = [(-6, -4), (6, -4), (6, 4), (-6, 4)]
    for a, b in zip(foot, foot[1:] + foot[:1]):
        middle.quad((*a, -7), (*b, -7), (*b, 0), (*a, 0), 87)
    return [top, upper, middle]


export("city-posts.glb", [*map(post, POSTS), *vents()])
