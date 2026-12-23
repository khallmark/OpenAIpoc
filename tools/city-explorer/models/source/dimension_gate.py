"""Dimension gate. Size and proportions fitted to the 32 gate frames in PTANG;
the thin bubble is from the UFOpaedia picture 13GATE. The origin is the gate's
map position. The parts are named: ../../portals.js turns the pyramid and moves
one star, one ember and one halo as many sparks. The other copies only show
the cloud at rest."""

from kit import *

R = "dimension-gate"
GLASS, FILM, HALO = f"{R}.glass", f"{R}.film.glass", f"{R}.halo.glass"
EDGE, STAR, EMBER = (f"{R}.{s}.glow" for s in ("edge", "star", "ember"))
CORNER, FOOT, TIP = 11.21, -1.71, 12.39
BUBBLE, MIDDLE = 15.5, 4.08


def crystal(n, c, r):
    """Red glass with a pale pink foot and the sprite's mottling."""
    up = n.new("SeparateXYZ", {0: n.pos}).outputs["Z"]
    cloud = n.noise(0.22, 5, distort=0.8)
    c = n.mix(n.ramp(cloud, 0.42, 0.72), c, rgb(0xD0402F))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(0.35, 4), 0.55, 0.75), 0.55), c, rgb(0x8E0A10))
    foot = n.ramp(n.math("ADD", up, n.math("MULTIPLY", cloud, 5.0)), 6.5, FOOT)
    return n.mix(n.math("MULTIPLY", foot, 0.55), c, rgb(0xCB7F9B)), r, None


def film(n, c, r):
    swirl = n.noise(0.09, 3, distort=2.5)
    return n.mix(n.ramp(swirl, 0.38, 0.62), rgb(0x2AA88E), rgb(0x3A8BFF)), r, None


def lens(name, outline, depth, mat):
    """A closed sliver facing -Y, thickest in the middle."""
    m = Mesh(name)
    front, back = m.v((0, -depth, 0)), m.v((0, depth, 0))
    ring = [m.v((x, 0, z)) for x, z in outline]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.f((front, a, b), mat)
        m.f((back, b, a), mat)
    return m.object()


def polar(radii):
    return [(r * cos(k * TAU / len(radii)), r * sin(k * TAU / len(radii))) for k, r in enumerate(radii)]


def build():
    material(GLASS, 0xC21A1C, rough=0.12, alpha=0.82, bevel=0, custom=crystal)
    material(FILM, 0x3A8BFF, rough=0.08, alpha=0.1, bevel=0, custom=film)
    material(HALO, 0x4FA8FF, rough=0.6, alpha=0.16, bevel=0)
    material(EDGE, 0xFF9E7A, glow=1.0)
    material(STAR, 0xFFFFFF, glow=1.0)
    material(EMBER, 0x309CFC, glow=1.0)

    corners = [(CORNER, 0, FOOT), (0, CORNER, FOOT), (-CORNER, 0, FOOT), (0, -CORNER, FOOT)]
    tip = (0, 0, TIP)
    m = Mesh("pyramid")
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.f([m.v(p) for p in (a, b, tip)], GLASS, False)
    m.f([m.v(p) for p in corners[::-1]], GLASS, False)
    pyramid = m.object()

    m = Mesh("edges")
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.tube([a, b], 0.2, EDGE, sides=8)
        m.tube([a, tip], 0.2, EDGE, sides=8)
    for p in (*corners, tip):
        m.ball(p, 0.2, EDGE, sides=8, rings=4)
    m.object()

    m = Mesh("bubble")
    m.ball((0, 0, MIDDLE), BUBBLE, FILM, sides=56, rings=28)
    bubble = m.object()

    star = lens("star", polar([1, 0.17] * 4), 0.12, STAR)
    ember = lens("ember", [(cos(a), 0.16 * sin(a)) for a in (k * TAU / 10 for k in range(10))], 0.1, EMBER)
    halo = lens("halo", polar([1] * 12), 0.2, HALO)
    bake([pyramid, bubble, halo], 512, occlusion=0.01)
    for name in (EDGE, STAR, EMBER):  # these have nothing to bake
        publish(bpy.data.materials[name], PAINT[name], {})

    # One of each part, then the resting cloud.
    for k in range(110):
        z, a = 1 - 2 * (k + 0.5) / 110, k * 2.39996
        r = 7.5 + 11 * random.random() ** 1.8
        at = Vector((cos(a) * math.sqrt(1 - z * z), sin(a) * math.sqrt(1 - z * z), z)) * r + Vector((0, 0, 3.3))
        sort = star if k % 5 == 0 else ember
        ob = sort if k < 2 else place(sort, f"{sort.name}_{k:03}")
        ob.matrix_world = Matrix.Translation(at) @ Euler((0, random.uniform(0, TAU) if sort is ember else 0, random.uniform(-0.6, 0.6))).to_matrix().to_4x4()
        if sort is star:
            glow = halo if k == 0 else place(halo, f"halo_{k:03}")
            glow.matrix_world = Matrix.Translation(at)


MODELS = {R: (build, {"kind": "prop", "space": "city", "status": "pilot", "covers": ["DOODAD_6_DIMENSION_GATE"], "inferred": ["underside"]})}
