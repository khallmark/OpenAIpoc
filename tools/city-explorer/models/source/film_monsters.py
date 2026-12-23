"""The Sensodrome's film monsters: a man in a green lizard suit, and a horned
flying dragon hung over the model city. The sprites hide the lizard's tail and
both backs.

The lizard is laid out as the sprite's camera sees it: s to the right, d towards
the viewer and z up. He faces 35 degrees left of the viewer and turns his head further."""

from flesh_parts import *
from statue_parts import *


def hide(name, front, deep=0x08402C, pale=0x38AA8C):
    """Scaly suit: pale in front, dark down the back. front points out of the
    belly, in Blender's axes."""
    def paint(n, c, r):
        s = Skin(n, c, r)
        out = n.new("VectorMath", {0: n.new("NewGeometry").outputs["Normal"], 1: Vector(front).normalized()}, operation="DOT_PRODUCT").outputs["Value"]
        s.over(s.ramp(out, 0.25, -0.65), deep, 0.92)
        s.over(s.mul(s.ramp(out, 0.45, 0.95), s.blot(0.35, 0.30, 0.60)), pale, 0.75)
        grain = s.beads(2.1)
        s.over(s.ramp(grain, 0.55, 0.26), deep, 0.30)
        s.raise_(grain, 0.8)
        return s.done(0.16)
    return coat(name, 0x1F7F46, 0.55, custom=paint, grime=(0x06281E, 0.7), bevel=0, grime_size=1.6)


def teeth(R):
    return coat(f"{R}.tooth.claw", 0xD8DEDC, 0.28, grime=(0x6A6A58, 0.5), bevel=0.02)


def eyes(R):
    return coat(f"{R}.eye.visor", 0xF0A040, 0.08, bevel=0), coat(f"{R}.pupil.dark", 0x0C0A0A, 0.1, bevel=0)


def path(knots, more=4):
    """A smooth line through (x, y, z, radius), as places and radii."""
    keys = [(i, *k) for i, k in enumerate(knots)]
    line = [curve(keys, i / more) for i in range((len(knots) - 1) * more + 1)]
    return [p[:3] for p in line], [p[3] for p in line]


def plate(m, root, up, back, size, mat):
    """A jagged plate that stands on the spine: root, two directions and a size."""
    root, up, back = Vector(root), Vector(up).normalized(), Vector(back).normalized()
    side = up.cross(back)
    p = lambda b, u, s=0.0: root + (back * b + up * u + side * s) * size
    rim = [p(-0.25, -0.62), p(0.30, -0.38), p(0.62, -0.30), p(0.60, 0.05), p(1.0, 0.42), p(0.52, 0.42), p(0.48, 0.86), p(0.10, 0.55), p(-0.25, 0.5)]
    for s in (-1, 1):
        heart = p(0.05, 0.05, 0.17 * s)
        for a, b in zip(rim, rim[1:] + rim[:1]):
            m.face([a, b, heart], p(0.05, 0.05), mat)


def lizard():
    R = "film-lizard"
    look = math.radians(35)
    ahead = Vector((-sin(look), cos(look), 0))  # out of his chest, in (s, d, z)
    beside = Vector((cos(look), sin(look), 0))  # to the viewer's right
    turned = lambda v: (Matrix.Rotation(math.radians(-45), 3, "Z") @ Vector(v)) * Vector((1, -1, 1))
    green = hide(f"{R}.suit.hide", turned(ahead + Vector((0, 0, 0.15))))
    spine = coat(f"{R}.plate.claw", 0x145A5A, 0.4, vary=(0x1E8076, 0.8, 0.5), grime=(0x062420, 0.7), bevel=0.05)
    tooth, (eye, pupil) = teeth(R), eyes(R)
    mouth = coat(f"{R}.mouth.gill", 0xB02848, 0.2, grime=(0x3A0814, 0.8), bevel=0)
    m = Prop()
    with m.at(turn=-45):
        body = Flesh(0.9)
        limb = lambda *knots, blend=None: body.limb(*path(knots), "skin", blend)
        neck = Vector((1.0, -0.3, 0))
        place = lambda a, b, z, base=neck: tuple(base + ahead * a + beside * b + Vector((0, 0, z)))
        # Trunk: a heavy belly between narrow shoulders and wide hips.
        limb((*place(-0.8, 0, 8.6), 2.7), (*place(0.1, 0, 11.0), 3.45), (*place(0.3, 0, 13.6), 3.55), (*place(0, 0, 16.8), 3.1), (*place(-0.4, 0, 19.6), 2.45), (*place(-0.3, 0, 22.0), 2.1))
        # Head: a broad skull and a long muzzle with an open mouth.
        stare = Matrix.Rotation(math.radians(24), 3, "Z")
        front, wide = stare @ ahead, stare @ beside
        head = lambda a, b, z: tuple(neck + Vector((-0.3, 0.2, z)) + (front * a + wide * b) * 0.88)
        body.lump(head(0.2, 0, 25.6), (2.6, 2.6, 2.45), "skin", 0.7)
        limb((*head(1.0, 0, 25.9), 2.2), (*head(3.6, 0, 25.9), 1.8), (*head(6.0, 0, 25.6), 1.5), (*head(7.4, 0, 25.0), 1.25), blend=0.5)
        limb((*head(0.2, 0, 22.4), 2.2), (*head(2.6, 0, 20.6), 1.7), (*head(4.8, 0, 19.4), 1.3), (*head(5.7, 0, 19.3), 0.95), blend=0.5)
        for b in (-1, 1):
            limb((*head(3.4, 1.0 * b, 27.3), 0.5), (*head(1.8, 1.9 * b, 28.1), 0.8), (*head(-0.4, 2.2 * b, 27.6), 0.5), blend=0.3)
            body.lump(head(7.3, 0.7 * b, 26.1), (0.5, 0.5, 0.45), "skin", 0.3)
        with_jaws = [(4.0, 22.9, 2.7, 1.25), (6.0, 22.4, 2.4, 1.5)]
        for a, z, r, h in with_jaws:
            body.cut(head(a, 0, z), (r, r, h), 0.25)
        # The arm on the left reaches out, the other hangs away from the hip.
        limb((-1.6, 0.4, 18.4, 1.7), (-4.4, 0.9, 18.4, 1.3), (-8.2, 0.9, 17.7, 0.9), (-11.6, 0.7, 17.2, 0.72), (-13.2, 0.6, 16.9, 0.9), blend=0.6)
        limb((3.4, -1.0, 18.0, 1.7), (5.9, -1.0, 17.2, 1.4), (8.6, -0.6, 15.6, 1.05), (10.6, 0.0, 14.4, 0.78), (11.5, 0.2, 13.7, 0.92), blend=0.6)
        # Heavy legs wide apart; the one on the left steps forward.
        limb((-1.0, 0.2, 9.8, 2.2), (-3.9, 1.7, 9.3, 2.35), (-5.4, 3.1, 6.3, 1.9), (-4.9, 2.8, 3.0, 1.45), (-4.5, 2.4, 1.6, 1.4))
        limb((3.0, -0.8, 9.8, 2.2), (6.0, 0.0, 9.1, 2.35), (7.8, 1.1, 6.3, 1.9), (8.4, 0.6, 3.0, 1.45), (8.4, 0.2, 1.6, 1.4))
        toes = []
        for (s, d), yaw in (((-4.5, 2.2), 14), ((8.4, 0.0), 48)):
            way = Vector((-sin(math.radians(yaw)), cos(math.radians(yaw)), 0))
            off = Vector((way.y, -way.x, 0))
            foot = Vector((s, d, 0))
            limb((*(foot - way * 1.2 + Vector((0, 0, 1.1))), 1.35), (*(foot + way * 1.2 + Vector((0, 0, 0.95))), 1.55), (*(foot + way * 2.7 + Vector((0, 0, 0.7))), 1.2), blend=0.6)
            for k in (-1, 0, 1):
                a, b = foot + way * 2.7 + off * k * 1.0, foot + way * (4.3 - 0.35 * abs(k)) + off * k * 1.5
                limb((*a, 0.75), (*(a.lerp(b, 0.6) + Vector((0, 0, 0.45))), 0.6), blend=0.3)
                toes.append((a.lerp(b, 0.75) + Vector((0, 0, 0.6)), b + way * 0.3 + Vector((0, 0, 0.12))))
        # The tail sweeps round behind the leg on the right.
        limb((*place(-1.8, 0, 7.6), 2.5), (*place(-4.8, 0.3, 4.4), 1.9), (*place(-7.6, 1.6, 2.2), 1.6), (*place(-8.6, 4.2, 1.4), 1.1), (*place(-7.8, 6.8, 0.9), 0.75), (*place(-6.6, 8.4, 0.6), 0.35))
        body.skin(m, green, 0.3, 3000, floor=0.0, inside=mouth)
        m.tube([head(1.6, 0, 21.8), head(3.6, 0, 21.4), head(5.2, 0, 21.4), head(6.1, 0, 21.9)], lambda t: lerp(1.0, 0.4, t), mouth, sides=7)
        for b in (-1, 1):
            at = Vector(head(2.0, 1.95 * b, 26.9))
            m.ball(at, 0.9, eye, sides=10, rings=7)
            m.ball(at + front * 0.45 + wide * 0.35 * b + Vector((0, 0, 0.06)), 0.46, pupil, sides=8, rings=6)
            m.cone(head(6.7, 1.0 * b, 24.6), head(6.9, 1.05 * b, 22.0), 0.45, tooth)
            for a, w, long in ((5.4, 1.45, 1.3), (4.2, 1.75, 1.1), (3.0, 1.95, 0.9)):
                m.cone(head(a, w * b, 24.4), head(a, w * b * 0.98, 23.8 - long), 0.33, tooth, 5)
            for a, w in ((5.4, 0.7), (4.4, 1.15), (3.3, 1.45)):
                m.cone(head(a, w * b, 20.0), head(a, w * b, 21.7), 0.3, tooth, 5)
        for (s, d, z), way in (((-13.2, 0.6, 16.9), Vector((-1, 0.0, -0.35))), ((11.5, 0.2, 13.7), Vector((0.75, 0.55, -0.6)))):
            way = way.normalized()
            off = way.cross(Vector((0, 0, 1))).normalized()
            for k in (-1, 0, 1):
                a = Vector((s, d, z)) + way * 0.5 + off * k * 0.55
                m.cone(a, a + way * 1.35 + off * k * 0.45, 0.32, tooth, 5)
        for a, b in toes:
            m.cone(a, b, 0.42, tooth, 5)
        # Plates down the back, the largest between the shoulders.
        back = -ahead
        for a, z, size, lean in ((-2.0, 26.2, 2.4, 0.4), (-2.5, 23.2, 3.2, 0.3), (-2.9, 19.6, 3.8, 0.3), (-3.6, 15.8, 4.0, 0.25), (-4.0, 11.8, 3.6, 0.2), (-4.3, 8.4, 2.8, 0.3), (-5.2, 5.8, 2.0, 0.9)):
            plate(m, place(a, 0, z), Vector((0, 0, 1)) + back * lean, back + Vector((0, 0, 0.35 - lean * 0.5)), size, spine)
    finish(m, size=1024, angle=60)


def dragon():
    R = "film-dragon"
    green = hide(f"{R}.skin.hide", (0.4, -0.8, 0.5))
    web = coat(f"{R}.web.skin", 0x12583E, 0.55, vary=(0x0C3C2E, 0.5, 0.5), bevel=0)
    spine = coat(f"{R}.spike.claw", 0x145A5A, 0.4, bevel=0.03)
    pole = coat(f"{R}.pole.plate", 0x9A9690, 0.5, bevel=0.05)
    tooth, (eye, pupil) = teeth(R), eyes(R)
    mouth = coat(f"{R}.mouth.gill", 0xC04C84, 0.2, grime=(0x3A0814, 0.6), bevel=0)
    m = Prop()
    # Hung in the hall, where the tile has no floor slab.
    with m.at((0, 0, -SLAB), -45):
        body = Flesh(0.8)
        limb = lambda *knots, blend=None: body.limb(*path(knots), "skin", blend)
        limb((0.6, -2.4, 24.6, 2.2), (0.8, -2.8, 20, 3.2), (0.9, -3, 14.6, 3.3), (0.9, -3.1, 10.4, 2.2), (0.9, -3.1, 7.6, 0.9))
        limb((0.6, -1.8, 25.2, 1.9), (0.8, 0.2, 25.3, 2.8), (1.2, 2.4, 22.6, 3.0), (1.9, 4.2, 19.2, 2.6), (2.5, 5.4, 16.9, 1.9), blend=0.5)
        limb((1.3, -0.2, 18.4, 2.2), (2, 2.0, 14.8, 1.9), (2.7, 4.0, 11.9, 1.4), blend=0.4)
        # A crest runs down the muzzle to the nostrils.
        limb((0.9, 3.6, 25.3, 0.5), (1.5, 5.6, 22.2, 0.55), (2.2, 6.8, 18.8, 0.45), blend=0.4)
        for x, y, z in ((-1.5, 2.4, 25.3), (3.3, 2.0, 25.6)):
            limb((x - 0.5, y - 0.8, z, 0.6), (x, y + 0.5, z, 0.7), blend=0.4)
        for s in (-1, 1):
            body.lump((2.6 + 0.8 * s, 6.6, 17.2), (0.6, 0.6, 0.55), "skin", 0.3)
        body.cut((2.7, 5.4, 14.4), (2.7, 3.2, 1.2), 0.25)
        limb((-1.2, -2, 17.6, 1.8), (-4.2, -1.7, 13.4, 1.2), (-8.6, -1.3, 9.2, 0.85), (-14.2, -0.6, 5, 0.3))
        limb((2.8, -2, 18.4, 1.8), (8, -1.8, 16.4, 1.2), (14.0, -1, 13, 1.0), (13.2, -1.4, 8.8, 0.8), (15.2, -0.6, 2.7, 0.28))
        body.skin(m, green, 0.3, 2400, inside=mouth)
        m.tube([(2.0, 1.8, 14.8), (2.4, 3.4, 14.1), (2.6, 4.6, 13.8), (2.8, 5.6, 13.6), (2.9, 6.2, 13.6)], lambda t: 1.5 * (1 - 0.9 * t ** 3), mouth, sides=8)
        m.cone((0.5, 2.6, 25.4), (-0.1, 4.6, 32.4), 1.5, tooth, 10)
        m.cone((1.6, 5.0, 21.4), (1.6, 6.6, 24.2), 0.7, tooth, 7)
        for x, y, z in ((-1.7, 2.7, 24.3), (3.5, 2.3, 24.6)):
            m.ball((x, y, z), 1.0, eye, sides=10, rings=7)
            m.ball((x * 1.05 - 0.1, y + 0.72, z), 0.45, pupil, sides=8, rings=6)
        for s in (-1, 1):
            for a, x in ((0.0, 0.85), (0.45, 1.2)):
                m.cone((2.6 + x * s, 5.4 - a * 3, 16.2), (2.6 + x * s, 5.5 - a * 3, 15.0), 0.26, tooth, 5)
        for x, z in ((2.6, 27), (-0.9, 26.6)):
            m.cone((x, -0.4, z - 2), (x * 1.3, -2.2, z + 1.6), 0.7, spine)
        for z, y, size in ((22.6, -5.2, 1.5), (19.0, -5.7, 1.9), (15.2, -5.8, 1.9), (11.6, -5.0, 1.4)):
            plate(m, (0.85, y, z), (0, -0.2, 1), (0, -1, 0.3), size, spine)
        # Skin stretched from the arm bones back to the body, sagging between.
        def sail(top, bottom):
            """Closed sheet between two lines of (x, height, y)."""
            n, k = 12, 4
            t_, b_ = ([curve([(i / (len(line) - 1), *p) for i, p in enumerate(line)], j / n) for j in range(n + 1)] for line in (top, bottom))
            point = lambda j, i, s: (lerp(t_[j][0], b_[j][0], i / k), lerp(t_[j][2], b_[j][2], i / k) - 0.6 * sin(pi * i / k) + 0.09 * s, lerp(t_[j][1], b_[j][1], i / k))
            m.loft([[point(j, i, 1) for i in range(k + 1)] + [point(j, i, -1) for i in range(k, -1, -1)] for j in range(n + 1)], web)
        sail([(-0.8, 17.6, -2), (-4.2, 13.2, -1.7), (-8.6, 9, -1.3), (-13.8, 5, -0.6)], [(0, 6.4, -2.4), (-3.6, 6.8, -2), (-8.2, 6.6, -1.4), (-13.8, 4.8, -0.6)])
        sail([(2.4, 18.2, -2), (8, 16.2, -1.8), (13.8, 12.8, -1)], [(1.6, 6.4, -2.4), (8.6, 5.2, -1.7), (14.9, 3, -0.6)])
        m.tube([(8.6, -1.0, 16.6), (8.6, -1.1, 10), (8.6, -1.3, 4.6)], lambda t: lerp(0.55, 0.4, t), pole, sides=7)
    finish(m, size=1024, angle=60, low=-SLAB)


USES = ["statue_parts.py", "flesh_parts.py", "creature_parts.py"]
MODELS = {
    "film-lizard": prop(lizard, ["50F194"], ["back", "tail"]),
    "film-dragon": prop(dragon, ["50F208"], ["back", "body behind the head"]),
}
