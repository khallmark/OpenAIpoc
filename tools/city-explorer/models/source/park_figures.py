"""Four white marble people on stone plinths from Procreation Park, two floors
tall: an officer in a peaked cap, a stout bald man, a slim youth with a crest of
hair and a man with a quiff in an open coat. Each is the library's man, dressed,
posed and turned to stone. Three stand on the maps in two directions, so their
sprites show them from both sides in front; the backs are inferred."""

from mathutils import Quaternion
from statue_people_parts import *

TOP = 1.8  # the plinth's height


def looks(R):
    marble = coat(f"{R}.marble.plate", 0xEFEEEC, 0.32, vary=(0xDDDCE2, 0.12, 0.5), grime=(0x5C5C6C, 0.95), bevel=0.05, grime_size=2.4)
    return marble, {k: marble for k in ("skin", "hair", "eye", "iris", "pupil")}


def plinth(R, wide=10.0, deep=2.4, at=9.0):
    """A slab as wide as the tile, with a brass plate at the feet."""
    slab = coat(f"{R}.slab.plate", 0xD6CEC6, 0.62, vary=(0xC2BFBC, 1.1, 0.6), grime=(0x8A8480, 0.4), bevel=0.12, grime_size=1.2)
    brass = coat(f"{R}.brass.trim", 0xE2C93E, 0.38, 0.25, vary=(0xEFE69A, 1.6, 0.45), grime=(0x7A6620, 0.6), bevel=0.05, grime_size=0.4)
    m = Prop("plinth")
    m.box((-12, -12, 0), (12, 12, TOP), slab, 0.28)
    p = Prop("plate")
    x, y = wide / 2, deep / 2
    p.box((-x, at - y, TOP - 0.2), (x, at + y, TOP + 0.34), brass, 0.10)
    # Raised lettering, as short bars.
    n = 7
    for i in range(n):
        a = lerp(-x + 0.75, x - 0.75, i / (n - 1))
        p.box((a - 0.34, at - y * 0.45, TOP + 0.3), (a + 0.34, at + y * 0.45, TOP + 0.46), brass, 0.03)
    return m, p


def sculpture(m, marble, pose, size, at, triangles=9400, tall=1.0, deep=1.0):
    """The dressed figure as one skin without the crumbs that cloth leaves inside.
    tall stretches it, deep makes all below the neck deeper from front to back."""
    body = posed(m, pose, size, (*at, TOP), triangles, 0, True, marble)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    left = set(bm.verts)
    while left:
        part = [left.pop()]
        for v in part:
            near = {e.other_vert(v) for e in v.link_edges} & left
            left -= near
            part += near
        if len(part) < 200:
            bmesh.ops.delete(bm, geom=part, context="VERTS")
    bm.to_mesh(body.data)
    for v in body.data.vertices:
        v.co.y = -at[1] + (v.co.y + at[1]) * lerp(deep, 1, smoothstep(20.2 * size, 21.4 * size, v.co.z))
    body.data.transform(Matrix.Translation((0, 0, TOP * (1 - tall))) @ Matrix.Diagonal((1, 1, tall, 1)))
    bm.free()
    return body


def buttons(m, fn, spots, mat, r=0.17):
    m.on("l").rigid("chest")
    for u, z in spots:
        m.ball(fn(u, z, 0.05), (r, r, r), mat, sides=8, rings=6)


def boot(m, s, mat, top=0.36, k=1.0, cuff=0.14):
    """A tall boot over the shin, from top (0 at the knee) down to the shoe."""
    m.on(s)
    shin = around(LIMBS["shin"][1], LIMBS["foot"][1], lambda u, v: k * curve([(0, 1.20), (0.35, 1.22), (0.75, 0.92), (1.1, 0.86)], v)[0])
    drape(m, shin, top, 1.10, mat, weight=f"shin_{s}", sides=18, rows=7, thick=0.3)
    drape(m, lambda u, v, d=0.0: shin(u, v, d + cuff), top - 0.02, top + 0.12, mat, weight=f"shin_{s}", sides=18, rows=3, thick=0.3)


def bend(s, elbow, wrist, hand, palm):
    """Pose of an arm from the ways its upper arm, forearm and hand point and the
    palm looks, for the left side. The forearm takes half of the palm's turn."""
    side = 1 if s == "l" else -1
    out = lambda v: Vector((side * v[0], v[1], v[2])).normalized()
    ways = {"upperarm": out(elbow), "forearm": out(wrist), "hand": out(hand)}

    def swing(before, bone, roll):
        rest = before @ out(Vector(LIMBS[bone][2]) - Vector(LIMBS[bone][1]))
        return Quaternion(ways[bone], roll) @ rest.rotation_difference(ways[bone]) @ before
    upper = swing(Quaternion(), "upperarm", 0)
    flat = lambda v: (v - ways["hand"] * v.dot(ways["hand"])).normalized()
    fore = swing(upper, "forearm", 0)
    have, want = flat(swing(fore, "hand", 0) @ out((-1, 0, 0))), flat(out(palm))
    turn = math.atan2(have.cross(want).dot(ways["hand"]), have.dot(want))
    fore = swing(upper, "forearm", turn / 2)
    chain_ = [Quaternion(), upper, fore, swing(fore, "hand", turn / 2)]
    return {f"{bone}_{s}": tuple(math.degrees(q) for q in (a.inverted() @ b).to_euler()) for bone, a, b in zip(ways, chain_, chain_[1:])}


def officer():
    R = "park-officer"
    marble, c = looks(R)
    skeleton()
    m = Suit("figure").on("l")
    skin_ = figure(MAN)
    trunk(m, skin_, marble, 21.4)
    # A tunic with two rows of buttons, a stiff collar and a short skirt.
    tunic = pleats(torso([(11.6, 3.05, 2.45, 0.12), (12.8, 2.92, 2.30, 0.12), (13.9, 2.70, 2.08, 0.10), (15.2, 2.46, 1.92, 0.06), (16.6, 2.66, 2.06, 0.02), (17.6, 3.00, 2.30, 0.0), (18.9, 3.36, 2.46, 0.06), (20.0, 3.20, 2.16, 0.14),
                          (20.7, 2.05, 1.52, 0.16), (21.1, 1.32, 1.24, 0.16), (21.6, 1.20, 1.20, 0.12)]), 0.10, 7, 14.6, 11.9)
    drape(m, tunic, 21.3, 11.8, marble, sides=40, rows=15, thick=0.4)
    band(m, tunic, 20.95, 22.05, marble, 0.08, thick=0.3)
    band(m, tunic, 14.75, 15.55, marble, 0.14, thick=0.3)
    strap(m, tunic, [(9, 20.8), (7, 18.0), (6, 15.0), (6, 11.9)], 0.22, marble, lift=0.10, thick=0.25)
    buttons(m, tunic, [(u, z) for u in (-21, 30) for z in (20.0, 18.9, 17.8, 16.7)] + [(u, 14.0) for u in (-17, 24)], marble, 0.2)
    trousers(m, marble, round_leg(1.0), end=0.72, hollow=False)
    for s in "lr":
        shoe(m, s, marble, marble, 2.9, 0.86, 1.05, 0.5, heel=1)
        boot(m, s, marble)
        arm(m, s, marble, 1.16, 0.95, grow=lambda v: 0.24 * bell(v - 0.24, 0.12), shape=crumple(0.05, 0.4 if s == "l" else 1.9), hollow=False)
        m.on(s)
        drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.80), 0.62, 0.95, marble, weight=f"forearm_{s}", sides=16, rows=3, thick=0.3)
        hand(m, s, marble, 1.0)
        # Shoulder boards.
        m.rigid("clavicle")
        m.ball((2.95, 0.12, 20.62), (1.20, 1.00, 0.42), marble, sides=12, rings=7)
    h = Head(m, c, MAN, 3.35, 1.02, 0.0, 22.0)
    h.hair(m, marble, lambda u, t: lerp(-0.12, 0.13, hairline(u, t, 0.80, 0.42, 0.16)), 11, 24)
    # The cap's crown stands high in front.
    high = lambda p: (p.x, p.y, p.z + smoothstep(0.5, 1.5, p.z) * (0.05 - 0.40 * p.y))
    hat(m, (0, 0.12, 24.22), [(0.0, 0), (0.0, 1.36), (0.05, 1.48), (0.55, 1.50), (0.66, 1.56), (1.05, 1.84), (1.28, 1.88), (1.50, 1.66), (1.60, 1.0), (1.62, 0)], marble, tilt=3, squash=(0.92, 1.06), sides=28, warp=high)
    cap_peak(m, h, marble, 0.68, 1.25, 62, 0.42, 0.26)
    m.rigid("head")
    m.ball(h.at(0, 0.86, 0.55), (0.26, 0.16, 0.34), marble, sides=8, rings=6)
    body = sculpture(m, marble, {**bend("l", (1.6, 3.1, -1.5), (-1.7, -1.8, -2.4), (-0.6, -0.8, -0.8), (-1, 0.3, 0)), **bend("r", (0.95, 1.5, -3.2), (-1.9, -2.3, -1.3), (-0.6, -0.8, -0.8), (-1, 0.3, 0)),
                                 "spine": (-2, 0, 0), "chest": (-3, 0, 0), "neck": (0, 0, 9), "head": (0, 0, 16),
                                 "thigh_l": (9, -5, 6), "shin_l": (2, 0, 0), "foot_l": (-6, 6, 12), "thigh_r": (-11, 7, -4), "shin_r": (4, 0, 0), "foot_r": (4, -8, -10)}, 2.22, (-1.3, -2.1), tall=1.02, deep=1.08)
    finish(body, *plinth(R), size=1024, angle=60, floors=2, occlusion=4)


def stout_man():
    R = "park-stout-man"
    marble, c = looks(R)
    skeleton()
    m = Suit("figure").on("l")
    trunk(m, figure(MAN), marble, 21.4)
    # A thick coat over a round belly, buttoned down the middle.
    line = [(10.9, 3.62, 3.10, 0.0), (12.6, 3.72, 3.25, -0.10), (14.0, 3.72, 3.40, -0.22), (15.5, 3.60, 3.35, -0.26), (17.0, 3.62, 3.20, 0.0), (18.6, 3.85, 3.10, 0.22), (19.8, 3.75, 2.75, 0.32), (20.6, 3.10, 2.25, 0.30), (21.2, 2.10, 1.75, 0.22), (21.8, 1.50, 1.45, 0.10)]
    wide = pleats(torso(line), 0.12, 6, 15.0, 11.2)
    drape(m, wide, 21.4, 11.0, marble, sides=40, rows=16, thick=0.5)
    band(m, wide, 20.9, 22.0, marble, 0.06, thick=0.4)
    band(m, wide, 11.0, 11.6, marble, 0.10, thick=0.4)
    strap(m, wide, [(5, 20.9), (5, 17.0), (5, 13.5), (5, 11.0)], 0.4, marble, lift=0.12, thick=0.3)
    buttons(m, wide, [(-4, z) for z in (20.1, 18.6, 13.4, 12.2)], marble, 0.26)
    for s in "lr":
        m.on(s).rigid("chest")
        slanted(m, wide, lambda t: lerp(30, 14, t), lambda t: lerp(16, 3, t), 21.2, 17.4, marble, 0.12, thick=0.3)
        # Pocket flaps.
        m.on(s)
        drape(m, lambda u, z, d=0.0: wide(u, z, d + 0.16), 13.6, 12.8, marble, arc=(38, 66), sides=6, rows=3, thick=0.4)
    trousers(m, marble, round_leg(1.34), end=0.80, shape=lambda s: crumple(0.05, 0.3 if s == "l" else 1.6), hollow=False)
    for s in "lr":
        shoe(m, s, marble, marble, 3.1, 1.10, 1.35, 0.7, heel=1)
        boot(m, s, marble, 0.42, 1.34, 0.12)
        arm(m, s, marble, 1.50, 0.97, grow=lambda v: 0.34 * bell(v - 0.28, 0.20), shape=crumple(0.07, 0.4 if s == "l" else 1.9), hollow=False)
        m.on(s)
        drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.88), 0.76, 0.97, marble, weight=f"forearm_{s}", sides=16, rows=3, thick=0.3)
        hand(m, s, marble, 1.2)
    Head(m, c, MAN, 3.35, 1.10, 0.0, 22.0)
    # A thick neck.
    m.on("l").rigid("neck")
    m.ball((0, 0.20, 21.8), (1.55, 1.50, 1.35), marble, sides=16, rings=9)
    body = sculpture(m, marble, {**bend("l", (0.8, -0.7, -3.4), (-2.1, -2.7, 0.2), (-1, -0.12, -0.1), (0, 1, -0.3)), **bend("r", (0.72, -0.5, -3.6), (-2.1, -2.7, -0.5), (-1, -0.12, -0.1), (0, 1, -0.3)),
                                 "neck": (4, 0, 4), "head": (4, 0, 6),
                                 "thigh_l": (2, -8, 5), "shin_l": (2, 0, 0), "foot_l": (0, 8, 10), "thigh_r": (-4, 8, -5), "shin_r": (3, 0, 0), "foot_r": (0, -8, -10)}, 2.24, (-0.5, -2.2), tall=1.06, deep=1.24)
    finish(body, *plinth(R), size=1024, angle=60, floors=2, occlusion=4)


def youth():
    R = "park-crested-youth"
    marble, c = looks(R)
    skeleton()
    m = Suit("figure").on("l")
    slim = [(z, rx * 0.86, ry * 0.90, cy) for z, rx, ry, cy in MAN]
    skin_ = figure(slim)
    trunk(m, skin_, marble, bare=True)
    # A tight sleeveless jacket, a belt and narrow trousers.
    vest = torso([(z, rx + 0.12, ry + 0.12, cy) for z, rx, ry, cy in slim])
    drape(m, vest, 20.7, 14.6, marble, weight=lambda p: trunk_weight(p.z), arc=lambda t: (lerp(30, 5, smoothstep(0, 0.7, t)), 360 - lerp(30, 5, smoothstep(0, 0.7, t))), sides=36, rows=11, thick=0.3)
    band(m, vest, 14.3, 15.0, marble, 0.16, thick=0.3)
    band(m, vest, 20.6, 21.5, marble, 0.10, thick=0.3)
    trousers(m, marble, round_leg(0.90), end=0.80, hollow=False)
    for s in "lr":
        shoe(m, s, marble, marble, 3.2, 0.80, 1.05, 0.35, heel=1)
        boot(m, s, marble, 0.50, 0.90, 0.10)
        arm(m, s, marble, 0.80, 0.97, wrist=0.40, onto=skin_, hollow=False)
        hand(m, s, marble, 0.96)
        m.on(s)
        band(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.60), 0.70, 0.95, marble, 0.05, weight=f"forearm_{s}", sides=14, thick=0.25)
    h = Head(m, c, MAN, 3.35, 0.98, 0.25, 22.0, bare=True)
    h.hair(m, marble, lambda u, t: lerp(-0.12, 0.06, hairline(u, t, 0.80, 0.50, 0.20)), 11, 24)
    # The crest runs from the brow to the nape and leans back.
    m.on("l").rigid("head")
    rows = []
    for i in range(15):
        a = math.radians(lerp(-62, 92, i / 14))
        root = Vector((0, 0.17 + 1.36 * sin(a), 23.75 + 1.42 * cos(a)))
        long = lerp(0.6, 1.7, bell(i / 14 - 0.45, 0.34))
        tip = root + Vector((0, sin(a + 0.1), cos(a + 0.1))) * long
        rows.append([m.v(root + Vector((0.34, 0, 0))), m.v(root.lerp(tip, 0.6) + Vector((0.22, 0, 0))), m.v(tip), m.v(root.lerp(tip, 0.6) - Vector((0.22, 0, 0))), m.v(root - Vector((0.34, 0, 0)))])
    m.grid(rows, marble, wrap=True)
    m.cap(rows[0], marble, flip=True)
    m.cap(rows[-1], marble)
    body = sculpture(m, marble, {**bend("l", (2.6, 0.3, -3.0), (-2.9, -0.8, -1.7), (-0.6, -0.8, -0.8), (-1, 0.3, 0)), **bend("r", (2.6, 0.3, -3.0), (-3.3, -0.25, -1.75), (-0.9, -0.5, -0.8), (-1, 0.3, 0)),
                                 "spine": (0, 3, 0), "chest": (0, 3, 0), "neck": (0, 0, 16), "head": (0, 0, 26),
                                 "thigh_l": (6, -7, 5), "shin_l": (2, 0, 0), "foot_l": (-4, 9, 12), "thigh_r": (-8, 7, -5), "shin_r": (3, 0, 0), "foot_r": (3, -9, -12)}, 1.86, (-0.2, -1.3), 8800)
    finish(body, *plinth(R), size=1024, angle=60, floors=2, occlusion=4)


def coated_man():
    R = "park-coated-man"
    marble, c = looks(R)
    skeleton()
    m = Suit("figure").on("l")
    skin_ = figure(MAN)
    trunk(m, skin_, marble, bare=True)
    band(m, skin_, 14.3, 15.1, marble, 0.20, thick=0.3)
    m.on("l").rigid("hips")
    m.ball(skin_(0, 14.7, 0.25), (0.55, 0.22, 0.42), marble, sides=12, rings=6)
    # A long coat, open all the way, with wide lapels and a raised collar.
    coat_ = pleats(torso([(8.6, 3.70, 3.10, 0.45), (10.5, 3.35, 2.75, 0.35), (12.6, 3.02, 2.32, 0.22), (14.2, 2.62, 1.98, 0.15), (15.4, 2.40, 1.80, 0.08), (17.0, 2.80, 2.05, 0.06), (18.9, 3.20, 2.34, 0.10), (20.0, 3.05, 2.08, 0.16), (20.7, 1.95, 1.48, 0.16), (21.3, 1.45, 1.32, 0.16)]), 0.16, 8, 14.6, 9.0)
    gap = lambda t: lerp(24, 40, smoothstep(0.1, 1.0, t))
    drape(m, coat_, 21.2, 9.0, marble, arc=lambda t: (gap(t), 360 - gap(t)), sides=38, rows=16, thick=0.5)
    for s in "lr":
        m.on(s)
        slanted(m, coat_, lambda t: gap(0.45 * t) + lerp(15, 3, t), lambda t: lerp(16, 4, t), 21.2, 15.6, marble, 0.14, thick=0.35)
    m.on("l")
    drape(m, lambda u, z, d=0.0: coat_(u, min(z, 21.3), d + 0.10 + 0.32 * smoothstep(21.0, 22.8, z)), lambda u: 22.7 - 0.5 * cos(math.radians(u)), 20.8, marble, weight=lambda p: trunk_weight(min(21.4, p.z)), arc=(42, 318), sides=24, rows=5, thick=0.35)
    trousers(m, marble, round_leg(1.02), end=0.97, shape=lambda s: crumple(0.03, 0.3 if s == "l" else 1.6), hollow=False)
    for s in "lr":
        shoe(m, s, marble, marble, 3.2, 1.00, 1.35, 0.6, heel=1)
        arm(m, s, marble, 1.24, 0.93, grow=lambda v: 0.36 * bell(v - 0.26, 0.16), shape=crumple(0.06, 0.4 if s == "l" else 1.9), hollow=False)
        m.on(s)
        drape(m, around(LIMBS["forearm"][1], LIMBS["hand"][1], 0.86), 0.66, 0.96, marble, weight=f"forearm_{s}", sides=16, rows=3, thick=0.35)
        hand(m, s, marble, 1.05)
        m.rigid("clavicle")
        m.ball((2.95, 0.12, 20.62), (1.35, 1.05, 0.50), marble, sides=12, rings=7)
    h = Head(m, c, MAN, 3.35, 1.02, 0.0, 22.0, bare=True)
    # Thick hair, swept up into a high roll over the brow and back over the ears.
    roll = lambda u, t: 0.95 * bell((u + 180) % 360 - 180, 64) * bell(t - 0.87, 0.085) + 0.62 * smoothstep(0.72, 0.95, t)
    h.hair(m, marble, lambda u, t: lerp(-0.12, 0.40 + roll(u, t) + 0.12 * strands(u, t, 7) * smoothstep(1.0, 0.9, t), hairline(u, t, 0.76, 0.40, 0.10)), 22, 40)
    body = sculpture(m, marble, {**bend("l", (0.9, -0.1, -3.8), (0.5, -0.6, -3.3), (0, -0.3, -1), (-1, 0.3, 0)), **bend("r", (0.8, 0.9, -3.7), (0.1, 0.0, -3.4), (0, -0.3, -1), (-1, 0.3, 0)),
                                 "chest": (-3, 0, 0), "neck": (0, 0, -16), "head": (-2, 0, -30),
                                 "thigh_l": (6, -5, 5), "shin_l": (2, 0, 0), "foot_l": (-4, 5, 8), "thigh_r": (-8, 5, -5), "shin_r": (3, 0, 0), "foot_r": (3, -5, -8)}, 2.19, (-1.2, -2.8), tall=1.03, deep=1.10)
    finish(body, *plinth(R, 9.0, 4.2, 8.6), size=1024, angle=60, floors=2, occlusion=4)


def stand(build, *ids):
    return prop(build, [f"11F{n}" for n in ids], ["back", "face"])


USES = ["statue_parts.py", "statue_people_parts.py", "civilian_parts.py", "humanoid_parts.py"]
MODELS = {
    "park-officer": stand(officer, 176, 177, 180, 181),
    "park-stout-man": stand(stout_man, 178, 179, 188, 189),
    "park-crested-youth": stand(youth, 182, 183, 184, 185),
    "park-coated-man": stand(coated_man, 186, 187),
}
