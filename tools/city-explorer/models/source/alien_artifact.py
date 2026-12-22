"""Alien Artifact. Its only picture is Equip Unit icon 78, which was drawn for
the Alien Egg's Vomit Tube: a bent tube of flesh with a slit for a mouth, torn
off at the base, where violet strands hold ragged skin. Points are icon pixels."""

from item_parts import *
from flesh_parts import Flesh, sweep
from creature_parts import Skin

USES = ["item_parts.py", "flesh_parts.py", "creature_parts.py"]

# The icon is 42 pixels high, made for 3 x 3 cells. The artifact fills only
# 2 x 2, so the shape is fitted to 32 pixels at 0.173 units each, the middle
# value of the other personal items.
U = 32 * 0.173 / 42


def at(px, py, side=0.0):
    """Icon pixel to model; side is the depth in pixels, negative towards the viewer."""
    return side * U, (10.0 - px) * U, (21.0 - py) * U


# x, y and half thickness down the middle of the tube, base first
TUBE = [(8.0, 34.6, 6.5), (7.5, 30.0, 6.2), (8.4, 24.0, 5.5), (11.0, 18.0, 5.7), (15.6, 12.2, 6.4), (21.6, 8.1, 6.7), (28.2, 6.4, 6.0), (33.6, 4.4, 4.0), (37.2, 2.6, 2.1), (39.4, 1.5, 0.9)]
SLIT = [(27.6, 9.4), (29.4, 7.9), (31.3, 6.3), (33.2, 4.7), (34.8, 3.4)]


def artifact():
    look = Look("alien-artifact")
    skin = Flesh(0.12)
    skin.limb([at(x, y) for x, y, _ in TUBE], [r * U for *_, r in TUBE], "tube")

    def front(px, py, side=-1):
        """The point of the skin that the icon shows at this pixel."""
        return skin.on(at(px, py), (side, 0, 0))[0]

    lips = [tuple(front(*p)) for p in SLIT]

    # The lip follows the whole skin, so find it before the slit is cut.
    (x0, y0), (x1, y1) = SLIT[0], SLIT[-1]
    rim = []
    for k in range(16):
        a = TAU * k / 16
        along, across = 0.5 - 0.62 * cos(a), 2.0 * sin(a)
        rim.append(tuple(front(lerp(x0, x1, along) + 0.64 * across, lerp(y0, y1, along) + 0.77 * across)))

    def hide(n, c, r):
        s = Skin(n, c, r)
        px, py = s.add(10.0, s.mul(s.y, -1 / U)), s.add(21.0, s.mul(s.z, -1 / U))
        lean = s.add(px, py)  # runs down across the arch
        s.over(s.blot(1.1, 0.36, 0.62), 0x742447, 0.75)
        s.over(s.blot(1.9, 0.52, 0.66), 0xBE5A7C, 0.70)
        # Violet along the back, maroon shade under the arch and at the base.
        back = s.ramp(s.add(s.add(py, s.mul(px, 0.72)), s.mul(s.n.noise(1.3, 3), 7.0)), 26.0, 21.0)
        s.over(back, 0x74386F, 0.90)
        s.over(s.mul(s.ramp(py, 17.0, 23.0), s.blot(1.6, 0.25, 0.48)), 0x55262F, 0.90)
        s.over(s.mul(s.ramp(py, 23.0, 28.0), s.blot(2.4, 0.46, 0.62)), 0x8E3152, 0.80)
        # Pale mottling on the crown: grey, tan and cream.
        crown = s.mul(s.ramp(px, 9.0, 13.0), s.ramp(px, 29.0, 25.0), s.ramp(py, 17.0, 12.0))
        s.over(s.mul(crown, s.blot(2.6, 0.48, 0.58)), 0xBE7CA0, 0.80)
        s.over(s.mul(crown, s.blot(4.2, 0.54, 0.60)), 0x8C8A8C, 0.85)
        s.over(s.mul(crown, s.blot(5.1, 0.57, 0.62, distort=0.6)), 0xB08864, 0.90)
        s.over(s.mul(crown, s.blot(6.3, 0.60, 0.65)), 0xE2D2C0, 0.95)
        s.over(s.near(lips, 1.3 * U, 3.4 * U), 0xC8587C, 0.85)
        wrinkle = s.folds(s.mul(lean, 0.13), 7.0, 1.6, 1.0)
        s.over(s.inv(wrinkle), 0x5A1434, 0.28)
        s.raise_(wrinkle, 0.7)
        s.raise_(s.beads(5.0), 0.25)
        s.gloss(s.blot(1.4, 0.40, 0.70), 0.14)
        return s.done(0.06)

    def raw(n, c, r):
        s = Skin(n, c, r)
        s.over(s.blot(2.2, 0.42, 0.62), 0x5C2C58, 0.6)
        s.raise_(s.folds(s.y, 16.0, 1.4, 1.2), 0.6)
        return s.done(0.04)

    flesh = look.new("tube.hide", 0x9A3A60, 0.27, 0.0, custom=hide, grime=(0x260410, 0.7), grime_size=0.5, bevel=0)
    inner = look.new("mouth.gill", 0x221418, 0.30, 0.0, custom=raw, bevel=0)
    lip = look.new("lip.skin", 0xCC6488, 0.22, 0.0, custom=fleshy(4.0, 0xA03C64, 0.03), grime=(0x240610, 0.5), bevel=0)
    strand = look.new("strand.gill", 0x944488, 0.28, 0.0, custom=fleshy(4.0, 0x552C4E, 0.03), grime=(0x1C0818, 0.6), bevel=0)
    torn = look.new("torn.skin", 0x8E3154, 0.32, 0.0, custom=fleshy(3.2, 0x5E2830, 0.05), grime=(0x240610, 0.6), bevel=0)

    # The slit opens on the side that the icon shows; the base is hollow.
    for (x, y), p, w in zip(SLIT, lips, (0.9, 1.35, 1.5, 1.25, 0.7)):
        skin.cut(p, (2.6 * U, w * U, w * U), 0.05)
    skin.cut(at(8.2, 42.2), (4.6 * U, 4.6 * U, 4.6 * U), 0.05)
    m = Mesh("artifact")
    skin.skin(m, flesh, 0.085, 1080, inside=inner)

    def vein(points, r, count, ends=(0.6, 0.6)):
        m.tube(sweep(points, count), lambda t: r * U * min(1, lerp(ends[0], 1, t * 5), lerp(ends[1], 1, (1 - t) * 4)), strand, sides=6)

    # A smooth, paler lip round the slit.
    rings = []
    for k, p in enumerate(rim):
        ahead = (Vector(rim[(k + 1) % 16]) - Vector(rim[k - 1])).normalized()
        up = Vector((-1, 0, 0))
        up = (up - ahead * up.dot(ahead)).normalized()
        turn = [(cos(a), sin(a)) for a in (TAU * i / 5 for i in range(5))]
        rings.append([m.v(Vector(p) + (ahead.cross(up) * c + up * s) * 0.85 * U) for c, s in turn])
    m.grid([*rings, rings[0]], lip, wrap=True, flip=True)

    # One strand down the back and under the base, two across each flank.
    vein([at(8.4, 13.2), at(5.0, 17.2), at(2.8, 22.4), at(1.1, 28.0), at(1.2, 33.4), at(3.0, 38.0), at(7.6, 40.4), at(13.0, 40.2), at(19.6, 39.4)], 1.5, 14, (0.3, 0.35))
    for side in (-1, 1):
        s = lambda px, py: tuple(front(px, py, side))
        vein([s(5.2, 19.6), s(8.0, 22.8), s(10.6, 25.4), at(13.8, 26.8, side * 4.2), at(17.8, 25.2, side * 3.4)], 1.0, 9, (0.7, 0.35))
        vein([s(11.0, 26.0), s(11.2, 29.6), s(11.0, 33.6), at(13.4, 37.2, side * 4.2), at(18.4, 39.2, side * 1.6)], 1.0, 9, (0.7, 0.4))
        # Ragged skin between the ends of the strands.
        edge = [(11.0, 23.6), (15.0, 23.0), (18.8, 23.4), (17.6, 25.8), (16.6, 27.2), (17.5, 28.6), (16.6, 31.0), (15.4, 32.2), (17.2, 33.6), (16.6, 35.2), (18.6, 36.6), (18.0, 38.8), (11.0, 39.0)]
        rows = []
        for d in (-0.35, 0.35):
            rows.append([m.v(at(x, y, side * (3.4 - 0.20 * (x - 11)) + 0.5 * sin(y * 1.1 + side) + d * (1.4 if x < 12 else 0.6))) for x, y in edge])
        m.grid(rows, torn, wrap=True, smooth=False)
        m.cap(rows[0], torn, flip=True)
        m.cap(rows[1], torn)
    done(m.object())


MODELS = {
    "alien-artifact": entry(artifact, "ALIEN_ARTIFACT", "the whole look: the icon was drawn for the Alien Egg's Vomit Tube", "size: the icon fitted to the 2 x 2 footprint",
                            "depth of the tube", "far side", "hollow underside of the base", "grip above the base"),
}
