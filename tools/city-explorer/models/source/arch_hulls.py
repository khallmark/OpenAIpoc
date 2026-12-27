"""White storage hulls, a half barrel three tiles wide with a flat door at each end.

Sprites 05F110 to 05F118, 23F173, 23F178 and 23F183. The maps lay a hull out of slices one
tile deep: an end, any number of slices with a ribbed band or plain ones, and an end again,
which is the same shape turned round. So every slice stops in the same outline and is open
there. The shell has an inside, which shows once a neighbor is shot away.

Some hulls are four tiles wide, for which the maps repeat the middle sprite. The wide slices
bridge both middle tiles with one crown. They leave the outer tiles as they are: at 12 units
from the middle of a narrow hull, height and slope are the same in both.

Every hull lies on the trough of frame_tanks.py in the storey below. Its foot and its door
go on where the rim and the door of the trough end, so both read as one tank."""

from tabletop_parts import *

USES = ["tabletop_parts.py"]

# Half the width, the height, and the thickness of the shell. In true lengths it is round.
WIDE, HIGH, THICK = 30.4, 19.4, 2.2
# The cut edge of the shell starts this far inside, or it would glint through the joints.
CUT = .3
# The skin runs this far under the next slice, or the background would show in the joints.
TUCK = .15
# Half the width of the trough's rim, which the foot stands on.
FOOT = 28.5
# Where the outer tiles meet the middle, and the faces up to there and beyond.
JOINT, INNER, OUTER = 12, 6, 6
# How far the crown of a wide hull rises over the joint: its slope runs out at this power.
CROWN = 3.1
# The end rounds off like the trough's: how far along, and the size of the outline there.
ROUNDING = ((-12, 1), *((6 - 11 * t, .68 + .32 * (1 - (1 - t) ** 2.4) ** (1 / 2.4)) for t in (1, .66, .4, .2, .06, 0)))
# Half the width and the height of the door, and where it starts and ends.
DOOR, SILL, BACK, FRONT = 18.5, 12.2, 5.6, 9
# Degrees from one rib of the band to the next. Six of them fill a middle tile.
RIB = 2 * math.degrees(math.asin(JOINT / WIDE)) / 6


def outline(size, wide, inner=0):
    """The arch from the left foot to the right one, as (x, z)."""
    r, h = WIDE * size - inner, HIGH * size - inner / TALL
    turn = math.asin(JOINT / r)
    side = [turn + (pi / 2 - turn) * i / OUTER for i in range(OUTER + 1)]
    half = [(r * sin(a), h * cos(a)) for a in side[:-1]] + [(FOOT * size - inner, 0)]
    if not wide:
        mid = [(r * sin(a), h * cos(a)) for a in (turn * i / (INNER / 2) for i in range(int(INNER / 2)))]
        right = mid + half
        return [(-x, z) for x, z in right[:0:-1]] + right
    # One crown over both middle tiles, 24 to each side.
    base, slope = half[0][1], h * JOINT / r / r / cos(turn)
    rise = slope * 24 / CROWN
    mid = [(24 * i / INNER, base + rise * (1 - (i / INNER) ** CROWN)) for i in range(INNER)]
    right = mid + [(x + JOINT, z) for x, z in half]
    return [(-x, z) for x, z in right[:0:-1]] + right


def strip(k, a, b, ink, away):
    """Join two open lines of points. The faces turn from the points that away gives."""
    for i in range(len(a) - 1):
        quad = [a[i], a[i + 1], b[i + 1], b[i]]
        k.face(quad, away([sum(p[n] for p in quad) / 4 for n in range(3)]), ink)


def within(p):
    return p[0] * .9, p[1], p[2] - 2


def beyond(p):
    return p[0] * 1.1, p[1], p[2] + 2


def shell(k, wide, skin, lining, sections):
    at = lambda y, size, inner=0: [(x, y, z) for x, z in outline(size, wide, inner)]
    first, last = sections[0], sections[-1]
    closed = last[1] < 1
    under = lambda y: y * (1 + TUCK / 12) if abs(y) == 12 else y
    # The inside is plain and has half the faces. It ends in a wall behind the rounding.
    lined = lambda y, inner: at(y, 1, inner)[::2]
    back = 2 if closed else last[0]
    # One part, so that the rounded end shades as one surface.
    with k.part():
        for (y, s), (Y, S) in zip(sections, sections[1:]):
            strip(k, at(under(y), s), at(under(Y), S), skin, within)
        strip(k, lined(first[0], THICK), lined(back, THICK), lining, beyond)
        for y, way in ((first[0], 1), *(() if closed else ((last[0], -1),))):
            strip(k, lined(y, CUT), lined(y, THICK), lining, lambda p: (p[0], p[1] + way, p[2]))
        if closed:
            k.face(at(*last), (0, last[0] - 1, 5), skin)
            k.face(lined(back, THICK), (0, back + 1, 5), lining)


def ribs(wide):
    """Ribs along the hull, each olive, gold and olive between dark gaps, and the white
    edges of the slice. In a wide hull each middle tile repeats the ribs of a narrow one."""
    def make(n, c, r):
        x, y, z = n.new("SeparateXYZ", {0: n.pos}).outputs
        if wide:
            side = n.math("SUBTRACT", n.math("MULTIPLY", n.math("GREATER_THAN", x, 0.0), 2.0), 1.0)
            x = n.math("SUBTRACT", x, n.math("MULTIPLY", side, 12.0))
        angle = n.math("MULTIPLY", n.math("ARCTAN2", x, z), 180 / pi)
        # 0 in the middle of a rib and 0.5 in the gap.
        at = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("ADD", n.math("DIVIDE", angle, RIB), 100.0)), 0.5))
        along = n.math("MULTIPLY", y, -1.0)
        # The band covers 18 of the 24 units. A dark seam closes it off.
        far = n.math("ABSOLUTE", n.math("SUBTRACT", along, 1.2))
        band = n.math("SUBTRACT", 1.0, n.ramp(far, 8.8, 8.95))
        seam = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.ramp(far, 9.1, 9.3)), n.ramp(far, 8.7, 8.85))
        gold = n.mix(n.ramp(n.noise(0.35, 3), 0.4, 0.65), rgb(0xD0B02E), rgb(0xBFA336))
        rib = n.mix(n.ramp(at, 0.05, 0.17), gold, rgb(0x869A28))
        rib = n.mix(n.ramp(at, 0.28, 0.35), rib, rgb(0x34190F))
        c = n.mix(band, c, rib)
        c = n.mix(seam, c, rgb(0x3A2A1C))
        height = n.math("SUBTRACT", 1.0, n.math("MULTIPLY", band, n.ramp(at, 0.24, 0.38)))
        return c, n.math("ADD", r, n.math("MULTIPLY", band, 0.2)), (height, 0.35)
    return make


def hull(name, part, wide):
    def build():
        k, f = Plan("hull"), Finish(name, bevel=0)
        worn = dict(vary=(0xC9CDD2, 0.11, 0.35))
        skin = f.paint("shell", 0xE9EAEB, 0.42, **worn, **({"custom": ribs(wide)} if part == "band" else {}))
        lining = f.paint("lining", 0x8D9094, 0.7)
        if part != "end":
            shell(k, wide, skin, lining, ((-12, 1), (12, 1)))
        else:
            shell(k, wide, skin, lining, ROUNDING)
            # The door is a slab of its own. Its rubber edge is the dark slot of the sprite.
            x, door, edge = DOOR + 12 * wide, f.paint("door", 0xEFEFEE, 0.4, **worn), f.dark("seal", 0x3C3D40, 0.7)
            corners = lambda y: [(-x, y, 0), (x, y, 0), (x, y, SILL), (-x, y, SILL)]
            a, b = corners(BACK), corners(FRONT)
            for i, ink in ((1, edge), (2, door), (3, edge)):
                k.face([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], (0, 7, 6), ink)
            k.face(b, (0, 7, 6), door)
        k.done(512, occlusion=5.0, sharp=50, margin=4)
    return build


BAND, PLAIN, ENDS = "05F111 05F114 05F117", "23F173 23F178 23F183", "05F110 05F112 05F113 05F115 05F116 05F118"
MODELS = {f"arch-hull-{part}{'-wide' * wide}": entry(hull(f"arch-hull-{part}{'-wide' * wide}", part, wide), tags, "far side", "inside", *more)
          for part, tags, *more in (("band", BAND), ("plain", PLAIN), ("end", ENDS, "face of the rear door")) for wide in (0, 1)}
