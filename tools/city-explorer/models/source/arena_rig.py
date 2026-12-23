"""The Astrodrome's lamp banks and loudspeakers. Their boxes stand on twin
posts that stack from floor to floor, so posts and boxes are separate models.
Each faces the map's +y, which is the library's forward."""

from fairground_parts import *

USES = ["fairground_parts.py"]

REACH, BACK, THICK = 5.75, 4.8, 1.75


def surfaces(p, case=0x5E7466, mottle=0x52675A, grime=0x2F3A33, rough=0.48, metal=0.2):
    return {
        "post": paint(f"{p}.post.paint", 0x7C3F6C, rough=0.42, metal=0.15, vary=(0x673158, 0.25, 0.35), grime=(0x35182F, 0.3), bevel=0.08),
        "case": paint(f"{p}.case.paint", case, rough=rough, metal=metal, vary=(mottle, 0.18, 0.4), grime=(grime, 0.35), bevel=0.15),
    }


def posts():
    M = surfaces("arena-twin-posts")
    m = Mesh("posts")
    for x in (-REACH, REACH):
        turned(m, [(0.0, THICK), (TOP, THICK), (TOP, 0.0)], [M["post"]] * 2, 10, centre=(x, -BACK))
    rod(m, (-REACH, -BACK, 9.7), (REACH, -BACK, 9.7), 0.8, M["post"], sides=8)
    bake([m.object()], 512, occlusion=2.0)


def stubs(m, mat, y):
    for x in (-REACH, REACH):
        rod(m, (x, y, 0), (x, y, 6.5), THICK, mat, sides=10)


def frame(x, y, z):
    return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]


def cabinet(m, X, Y, D, steps, mat):
    """A box with stepped moldings in its front. Each step is (half width,
    half height, depth); the caller fills the last one."""
    e = 0.5
    rings = [(X - e, Y - e, -D), (X, Y, e - D), (X, Y, D - e), (X - e, Y - e, D), *steps]
    ids = [[m.v(p) for p in frame(*r)] for r in rings]
    m.grid(ids, mat, wrap=True, smooth=False)
    m.f([m.v(p) for p in frame(*rings[0])][::-1], mat, False)


def lamps():
    p = "arena-lamp-bank"
    # Deeper and duller than the loudspeaker's case. The lamp's own pink light
    # falls on this one, and brings it back to the gray-green of the sprites.
    M = surfaces(p, 0x1E5638, 0x1A4B31, 0x112E1F, rough=0.75, metal=0)
    M["pink"] = paint(f"{p}.panel.glow", 0xD0408F, glow=1.1)
    M["halo"] = paint(f"{p}.halo.glow", 0xFF9AD6, glow=1.6)
    M["lens"] = paint(f"{p}.lens.glow", 0xFFF2FA, glow=2.4)
    m = Mesh("lamps")
    stubs(m, M["post"], -BACK)
    m.xf = leaning((0, -1.5, 11.4), 16)
    X, Y, z = 9.4, 10.9, 1.9
    cabinet(m, 11, 12.5, 2.7, [(X, Y, 2.7), (X, Y, z)], M["case"])
    m.f([m.v(q) for q in frame(X, Y, z)], M["pink"], False)
    for x in (-4.6, 4.6):
        for y in (-7.1, 0, 7.1):
            rings = [[m.v((x + 3.8 * r * cos(a), y + 2.95 * r * sin(a), z + h)) for a in (i * TAU / 14 for i in range(14))] for r, h in ((1, 0.02), (0.84, 0.42), (0.45, 0.66))]
            m.grid(rings[:2], M["halo"], wrap=True)
            m.grid(rings[1:], M["lens"], wrap=True)
            m.f(rings[2], M["lens"])
    bake([m.object()], 512, occlusion=2.0)


def speaker():
    p = "arena-loudspeaker"
    M = surfaces(p)
    M["dark"] = paint(f"{p}.cavity.dark", 0x141414, rough=0.85, bevel=0.0)
    M["bars"] = paint(f"{p}.grille.trim", 0x6A6E6C, rough=0.4, metal=0.8, bevel=0.0)
    m = Mesh("speaker")
    stubs(m, M["post"], BACK)
    m.xf = leaning((0, -0.9, 11.4), -17)
    X, Y, z = 4.4, 7.9, 4.2
    cabinet(m, 10.4, 12.2, 5, [(6.9, 10.2, 5), (6.5, 9.8, 5.45), (5.4, 8.8, 5.45), (X, Y, z)], M["case"])
    m.f([m.v(q) for q in frame(X, Y, z)], M["dark"], False)
    for i in range(8):
        y = -7.2 + i * 2.06
        bare(m, (-X, y - 0.3, z + 0.1), (X, y + 0.3, z + 0.45), M["bars"])
    for x in (-2.2, 0, 2.2):
        bare(m, (x - 0.2, -Y, z + 0.1), (x + 0.2, Y, z + 0.62), M["bars"])
    bake([m.object()], 512, occlusion=2.0)


SAME = {"kind": "prop", "space": "ground", "status": "pilot"}
MODELS = {
    "arena-twin-posts": (posts, {**SAME, "covers": ["10F236", "10F238", "10F240", "10F245"], "inferred": []}),
    "arena-lamp-bank": (lamps, {**SAME, "covers": ["10F235", "10F244"], "inferred": ["the plain back"]}),
    "arena-loudspeaker": (speaker, {**SAME, "covers": ["10F237", "10F239"], "inferred": ["the plain back"]}),
}
