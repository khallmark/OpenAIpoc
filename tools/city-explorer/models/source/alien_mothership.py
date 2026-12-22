"""Alien Mothership: a broad limpet, a crown of vein roots and pods under the
belly. Follows the 12UFO-F plate and the city sprites; one hull was fitted to
both outlines. It covers 2 x 2 city tiles and overhangs them as the sprite does."""

from saucer_parts import *

R = "alien-mothership"
USES = ["saucer_parts.py"]
RIM = [36.8, 36.1, 36.2, 36.5, 36.9, 38.0, 39.2, 38.9, 37.0, 35.5, 35.5, 36.6, 37.7, 38.5, 38.8, 38.0]
PROFILE = [(0, 14.4), (0.14, 13.9), (0.26, 12.4), (0.4, 10.1), (0.55, 7.9), (0.7, 5.5), (0.84, 2.9), (0.94, 1.0), (1, 0.0)]
SAG = (-0.9, 0.86, 0.03, 0.84)

# (radius, [(degrees, v), ...]). The first group shows on both plate and sprite.
VEINS = [
    (1.15, [(-70, 0.12), (-70, 0.24), (-76, 0.42), (-82, 0.64), (-87, 0.84), (-90, 0.985)]),
    (1.05, [(4, 0.12), (2, 0.28), (-10, 0.40), (-11, 0.55), (-10, 0.72), (-14, 0.86), (-26, 0.97)]),
    (0.95, [(49, 0.12), (53, 0.40), (39, 0.66), (30, 0.80), (27, 0.97)]),
    (1.05, [(80, 0.12), (82, 0.35), (75, 0.58), (77, 0.79), (82, 0.975)]),
    (0.95, [(180, 0.12), (182, 0.36), (186, 0.60), (192, 0.86), (194, 0.97)]),
    # Branches on the plate.
    (0.60, [(-76, 0.46), (-68, 0.58), (-65, 0.72), (-68, 0.82), (-64, 0.93)]),
    (0.55, [(-73, 0.34), (-65, 0.50), (-58, 0.68), (-48, 0.86), (-50, 0.95)]),
    (0.55, [(-10, 0.42), (-28, 0.48), (-41, 0.55), (-44, 0.68)]),
    (0.40, [(-28, 0.48), (-32, 0.62), (-28, 0.74)]),
    (0.55, [(-10, 0.70), (-7, 0.84), (-8, 0.95)]),
    (0.45, [(-14, 0.86), (-22, 0.88), (-36, 0.90)]),
    (0.55, [(6, 0.24), (9, 0.39), (-1, 0.56), (5, 0.76), (12, 0.92)]),
    (0.45, [(49, 0.33), (27, 0.47), (19, 0.67), (14, 0.78), (17, 0.92)]),
    (0.50, [(30, 0.78), (40, 0.86), (44, 0.96)]),
    (0.55, [(75, 0.56), (57, 0.73), (55, 0.90)]),
    # The far side, where no art shows the detail.
    (0.85, [(125, 0.12), (122, 0.36), (130, 0.58), (124, 0.80), (128, 0.96)]),
    (0.80, [(-130, 0.12), (-128, 0.36), (-136, 0.60), (-130, 0.82), (-133, 0.96)]),
    (0.50, [(130, 0.58), (146, 0.70), (150, 0.90)]),
    (0.50, [(-136, 0.60), (-118, 0.74), (-114, 0.92)]),
    (0.50, [(184, 0.50), (166, 0.66), (168, 0.88)]),
]


def crown(m, hull, mat, dark):
    """Low, lumpy mass where the trunks meet, with three openings."""
    trunks = [-70, 4, 49, 80, 125, 180, -130]
    holes = [(-48, 0.115), (6, 0.125), (98, 0.12)]
    sides, rows = 56, []
    for k in range(12):
        t = k / 11
        row = []
        for i in range(sides):
            d = 360 * i / sides
            near = max(math.exp(-(((d - a + 180) % 360 - 180) / 15) ** 2) for a in trunks)
            v = t * (0.17 + 0.06 * near)
            p = hull(d, v)
            high = 2.7 * (1 - t**2.4) + 0.35 * noise.noise(p * 0.5) - 0.35 * smoothstep(0.8, 1, t)
            for a, w in holes:
                high -= 2.6 * (1 - smoothstep(0.25, 1, (p - hull(a, w)).length / 1.9))
            row.append(m.v(p + Vector((0, 0, high))) if k else row[0] if row else m.v(p + Vector((0, 0, high))))
        rows.append(row)
    m.grid(rows, mat, wrap=True, flip=True)
    for a, w in holes:
        m.ball(hull(a, w) + Vector((0, 0, 0.1)), (1.0, 1.0, 0.35), dark, sides=10, rings=6)


def pod(m, at, r, mat):
    """Pitted sac pressed against the belly."""
    seed = Vector(at)
    rows = []
    for j in range(13):
        t = pi * j / 12
        row = []
        for i in range(20 if 0 < j < 12 else 1):
            n = Vector((sin(t) * cos(i * TAU / 20), sin(t) * sin(i * TAU / 20), cos(t)))
            row.append(m.v(seed + n * r * (1 + 0.05 * noise.noise(n * 3.2 + seed))))
        rows.append(row if len(row) > 1 else row * 20)
    m.grid(rows, mat, wrap=True, flip=True)


def build():
    hide, red, sac, dark = f"{R}.clay", f"{R}.vein.clay", f"{R}.pod.clay", f"{R}.hole.clay"
    material(hide, 0xA9A58A, 0.8, bevel=0)
    material(red, 0xA8584E, 0.7, bevel=0)
    material(sac, 0xB08080, 0.7, bevel=0)
    material(dark, 0x2A1A1A, 0.8, bevel=0)
    hull = limpet(RIM, PROFILE, ripple=0.5, sag=SAG)
    m = Mesh(R)
    shell(m, hull, hide, 1.3, [(0.90, -1.7), (0.6, -2.7), (0.3, -3.2), (0, -3.3)])
    crown(m, hull, red, dark)
    for size, path in VEINS:
        vein(m, hull, path, size, red, tip=0.3)
    # Measured on the plate; how far they sit towards the front is a guess.
    for at, r in (((10.2, -10, -7.8), 5.4), ((-1.3, -10, -9.3), 6.2), ((-13.5, -10, -9.0), 4.2), ((-8.7, -11, -12.4), 1.5)):
        pod(m, at, r, sac)
    finish(m)


MODELS = {R: (build, {"kind": "ufo", "space": "city", "status": "blockout", "covers": ["VEHICLETYPE_ALIEN_MOTHERSHIP"],
                      "inferred": ["belly, the depth of the pods below it and any pods on the far side", "branch veins behind the crown"]})}
