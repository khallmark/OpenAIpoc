"""Dimension gate. Size, spin axis, palette and sparks are measured from the 32
gate frames in PTANG. The marbled ball, the clear foot and the straight rods
are from the UFOpaedia picture 13GATE. The origin is the gate's map position.
The parts are named: ../../portals.js turns the pyramid and the ball and flies
one white and one blue rod as many sparks. The other copies only show the
cloud at rest."""

from kit import *

R = "dimension-gate"
GLASS, FILM = f"{R}.glass", f"{R}.film.glass"
EDGE, HOT, COOL = (f"{R}.{s}.glow" for s in ("edge", "hot", "cool"))
CORNER, FOOT, TIP = 11.31, -2.15, 13.0
BUBBLE, MIDDLE = 18.0, 5.4


def crystal(n, c, r):
    """The sprite's paint: dusty red broken by level bands of bright red, over a
    foot that turns mauve, grey and clear."""
    split = n.new("SeparateXYZ", {0: n.pos}).outputs
    flat = n.new("CombineXYZ", {0: n.math("MULTIPLY", split["X"], 0.3), 1: n.math("MULTIPLY", split["Y"], 0.3), 2: split["Z"]}).outputs[0]
    bands, blots = n.noise(0.42, 4, distort=0.6, vector=flat), n.noise(0.3, 4)
    c = n.mix(n.ramp(bands, 0.5, 0.55), c, rgb(0xC02424))
    c = n.mix(n.math("MULTIPLY", n.ramp(blots, 0.55, 0.6), 0.85), c, rgb(0xD01010))
    height = n.math("ADD", split["Z"], n.math("MULTIPLY", bands, 7.0))
    c = n.mix(n.math("MULTIPLY", n.ramp(height, 5.8, 4.2), 0.9), c, rgb(0xB47498))
    c = n.mix(n.math("MULTIPLY", n.ramp(height, 3.0, 1.8), 0.8), c, rgb(0xA0A8AC))
    return c, r, None


def film(n, c, r):
    """Green and blue marble with a pale cloud at each pole."""
    up = n.math("ABSOLUTE", n.math("SUBTRACT", n.new("SeparateXYZ", {0: n.pos}).outputs["Z"], MIDDLE))
    swirl, vein = n.noise(0.075, 3, distort=3.0), n.noise(0.11, 4, distort=4.0)
    c = n.mix(n.ramp(swirl, 0.47, 0.56), rgb(0x1F9458), rgb(0x1C62D0))
    c = n.mix(n.math("MULTIPLY", n.ramp(vein, 0.54, 0.6), 0.8), c, rgb(0x0C3F86))
    pole = n.math("ADD", up, n.math("MULTIPLY", vein, 6.0))
    return n.mix(n.math("MULTIPLY", n.ramp(pole, 18.5, 22.5), 0.7), c, rgb(0xDCF2E6)), r, None


def rod(name, mat):
    """A straight bar along X, as long as a middling spark."""
    m = Mesh(name)
    m.tube([(-0.7, 0, 0), (0.7, 0, 0)], 0.2, mat, sides=6)
    return m.object()


def build():
    material(GLASS, 0xB05454, rough=0.12, alpha=0.94, bevel=0, custom=crystal)
    material(FILM, 0x1F9458, rough=0.08, alpha=0.46, bevel=0, custom=film)
    material(EDGE, 0xD88478, glow=1.0)
    material(HOT, 0xFFFFFF, glow=1.0)
    material(COOL, 0x309CFC, glow=1.0)

    corners = [(CORNER, 0, FOOT), (0, CORNER, FOOT), (-CORNER, 0, FOOT), (0, -CORNER, FOOT)]
    tip = (0, 0, TIP)
    m = Mesh("pyramid")
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.f([m.v(p) for p in (a, b, tip)], GLASS, False)
    m.f([m.v(p) for p in corners[::-1]], GLASS, False)
    pyramid = m.object()

    m = Mesh("edges")
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.tube([a, b], 0.13, EDGE, sides=8)
        m.tube([a, tip], 0.13, EDGE, sides=8)
    for p in (*corners, tip):
        m.ball(p, 0.13, EDGE, sides=8, rings=4)
    m.object()

    m = Mesh("bubble")
    m.ball((0, 0, MIDDLE), BUBBLE, FILM, sides=56, rings=28)
    bubble = m.object()

    hot, cool = rod("hot", HOT), rod("cool", COOL)
    bake([pyramid, bubble], 1024, occlusion=0.01)
    for name in (EDGE, HOT, COOL):  # these have nothing to bake
        publish(bpy.data.materials[name], PAINT[name], {})

    # One rod of each color, then the resting cloud: white near, blue far.
    for k in range(150):
        z, a = 1 - 2 * (k + 0.5) / 150, k * 2.39996
        way = Vector((cos(a) * math.sqrt(1 - z * z), sin(a) * math.sqrt(1 - z * z), z))
        far = random.random()
        sort = (hot, cool)[k] if k < 2 else cool if far > random.random() * 0.8 else hot
        ob = sort if k < 2 else place(sort, f"{sort.name}_{k:03}")
        ob.matrix_world = Matrix.Translation(way * (9 + 10 * far) + Vector((0, 0, 3))) @ way.to_track_quat("X", "Z").to_matrix().to_4x4()


MODELS = {R: (build, {"kind": "prop", "space": "city", "status": "pilot", "covers": ["DOODAD_6_DIMENSION_GATE"], "inferred": ["underside"]})}
