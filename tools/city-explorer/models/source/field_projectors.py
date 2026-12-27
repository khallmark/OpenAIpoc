"""Dimension Force Field (W53), ForceWeb (W32) and Dimension Destabiliser (W37).

Drawn in pixels of the side views: y runs from the muzzle to the rear."""

from item_parts import *

USES = ["item_parts.py"]


def ribbed_grip(m, look, path, r, folds=4, wide=0.82):
    """Rubber grip along a path: finger ribs, then a flared butt."""
    n = 14
    keys = [(i / (len(path) - 1), *p) for i, p in enumerate(path)]
    m.tube([curve(keys, i / n) for i in range(n + 1)], lambda t: r * (1 + 0.11 * sin(t * folds * TAU) + 0.28 * smoothstep(0.72, 0.95, t)), look.rubber, sides=12,
           shape=lambda t, a: wide + (1 - wide) * abs(sin(a)))


def force_field():
    look = Look("dimension-force-field")
    jade, chrome, void = look.jade, look.chrome, look.void
    m = begin("projector", 0.0094, (0, 1620, 80))
    up = lambda py: 160 - py  # plate rows grow downwards; row 80 is the grip
    axis = up(225)
    # Drum with a toothed front lip.
    m.lathe([(1148, 60), (1146, 100), (1146, 100), (1010, 104), (992, 102), (976, 96), (976, 96), (976, 78)], jade, at=(0, 0, axis), sides=16, caps=False)
    m.lathe([(978, 88), (958, 84)], void, at=(0, 0, axis), sides=16, caps=False)
    m.lathe([(964, 80), (960, 92), (948, 82), (938, 66), (936, 52), (936, 52), (960, 44), (964, 0)], jade, at=(0, 0, axis), sides=16, caps=False, flow=-1)
    for k in range(10):
        with moved(m, (0, 0, axis), (36 * k, "Y")):
            m.prism([(-9, 82), (9, 82), (3, 95), (-3, 95)], 956, 980, jade, axis="y", bevel=0)
    # Stem, dish and needle.
    m.lathe([(964, 14), (920, 12), (906, 18)], chrome, at=(0, 0, axis), sides=10)
    m.lathe([(912, 14), (904, 34), (884, 62), (879, 62), (879, 58), (896, 28), (900, 0)], chrome, at=(0, 0, axis), sides=14, caps=False, flow=-1)
    m.lathe([(902, 4), (850, 0)], chrome, at=(0, 0, axis), sides=6, caps=False)
    # Neck and rear box.
    ring = lambda y, w, lo, hi: [(-w, y, lo + 14), (-w + 14, y, lo), (w - 14, y, lo), (w, y, lo + 14), (w, y, hi - 12), (w - 12, y, hi), (-w + 12, y, hi), (-w, y, hi - 12)]
    neck = [ring(1545, 86, up(250), up(175)), ring(1400, 86, up(250), up(175)), ring(1385, 90, up(252), up(172)), ring(1300, 116, up(262), up(164)), ring(1210, 96, up(292), up(152)), ring(1140, 84, up(302), up(150))]
    loft(m, jade, neck, smooth=False)
    m.box((-30, 1440, up(176)), (30, 1500, up(172)), void, 1)
    # Handle, its forward brace, and the grip.
    m.tube([(0, 1412, up(180)), (0, 1412, up(110)), (0, 1418, up(80)), (0, 1440, up(66)), (0, 1470, up(64)), (0, 1545, up(64))], 20, chrome, sides=8)
    m.lathe([(up(178), 36), (up(170), 34), (up(160), 24)], chrome, axis="z", at=(0, 1412, 0), sides=14)
    m.tube([(0, 1412, up(118)), (0, 1320, up(118)), (0, 1290, up(126)), (0, 1280, up(146)), (0, 1280, up(170))], 11, chrome, sides=6)
    m.lathe([(up(172), 20), (up(164), 18)], chrome, axis="z", at=(0, 1280, 0), sides=6)
    ribbed_grip(m, look, [(0, 1528, up(68)), (0, 1590, up(72)), (0, 1650, up(76)), (0, 1712, up(82))], 38, 3)
    # Sighting tube on the far shoulder, cells on the near one.
    with moved(m, (46, 0, axis + 116)):
        m.lathe([(1146, 18), (1144, 22), (1010, 22), (1004, 18)], jade, sides=8)
        m.lathe([(1048, 25), (1024, 25)], chrome, sides=8)
        m.lathe([(1006, 16), (998, 10), (970, 3)], chrome, sides=8)
    for turn in (-52, -100, 100):
        with moved(m, (0, 0, axis), (turn, "Y"), (0, 0, 107)):
            m.lathe([(1118, 15), (1040, 15)], look.new("cell.paint", 0xC0700C, 0.3, 0.2, vary=(0x8A4A04, 2, 0.5)), sides=8, caps=False)
            for y in (1122, 1036):
                m.lathe([(y + 5, 19), (y - 5, 19)], chrome, sides=6)
    # Three-cornered cell housing on the right, with a cross pipe.
    outline = [(-70, 1210), (-70, 1300), (-196, 1392), (-222, 1384), (-268, 1196), (-250, 1176)]
    m.prism(outline[::-1], up(252), up(178), jade, axis="z", bevel=9)
    for x, y in ((-206, 1322), (-216, 1262)):
        m.lathe([(up(180), 16), (up(174), 15), (up(174), 11)], chrome, axis="z", at=(x, y, 0), sides=10, caps=False)
        m.lathe([(up(177), 12), (up(177), 0)], void, axis="z", at=(x, y, 0), sides=10, caps=False, flow=1)
    m.box((-160, 1240, up(180)), (-60, 1262, up(166)), chrome, 0)
    m.box((-134, 1206, up(180)), (-114, 1300, up(166)), chrome, 0)
    m.lathe([(1330, 14), (1250, 14), (1250, 8), (1226, 8)], jade, at=(-262, 0, up(218)), sides=8)
    done(m.object())


def force_web():
    look = Look("forceweb")
    chrome, void = look.chrome, look.void
    tube = look.new("tube.dark", 0x23242E, 0.34, 0.5, vary=(0x343644, 1.3, 0.7), wear=(0x7A7C8A, 0.5), scratch=0.5)
    m = begin("projector", 0.0222, (0, 960, 0))
    up = lambda py: 855 - py
    axis = up(773)
    c = (0, 0, axis)
    m.lathe([(966, 24), (964, 28), (868, 28), (858, 34), (850, 36), (790, 36), (786, 35)], tube, at=c, sides=18)
    m.lathe([(722, 35), (716, 37), (662, 37), (650, 35), (650, 35), (646, 30)], tube, at=c, sides=18)
    # Muzzle: slotted chrome ring, dark throat, four claws.
    m.lathe([(650, 31), (640, 33), (622, 33), (616, 30), (616, 24)], chrome, at=c, sides=18)
    m.lathe([(618, 24), (580, 22), (580, 0)], look.black, at=c, sides=14, caps=False)
    for k in range(4):
        with moved(m, c, (45 + 90 * k, "Y")):
            m.prism([(-13, 20), (13, 20), (11, 30), (-11, 30)], 545, 622, chrome, axis="y", bevel=2)
            m.prism([(-5, 25), (5, 25), (5, 31), (-5, 31)], 560, 606, void, axis="y", bevel=0)
        with moved(m, c, (45 * k * 2, "Y")):
            m.prism([(-4, 30), (4, 30), (4, 34), (-4, 34)], 624, 642, void, axis="y", bevel=0)
    m.prism([(642, axis + 34), (680, axis + 34), (654, axis + 52)], -2.5, 2.5, look.iron, axis="x", bevel=0)
    # Saddle: a band round the tube that runs down to a pivot.
    m.lathe([(792, 36), (790, 39), (726, 39), (718, 37)], chrome, at=c, sides=18)
    m.prism([(732, up(790)), (738, up(818)), (776, up(846)), (806, up(846)), (814, up(826)), (792, up(790))], -30, 30, chrome, axis="x", bevel=4)
    m.lathe([(-40, 8), (-38, 12), (-28, 14), (28, 14), (38, 12), (40, 8)], look.black, axis="x", at=(0, 794, up(828)), sides=12)
    m.box((-14, 806, up(824)), (14, 930, up(798)), chrome, 4)
    m.tube([(0, 806, up(838)), (0, 840, up(852)), (0, 866, up(858)), (0, 896, up(856)), (0, 914, up(844)), (0, 922, up(822))], 7, chrome, sides=7)
    m.tube([(0, 880, up(822)), (0, 884, up(836)), (0, 878, up(848))], 3.5, look.black, sides=5)
    ribbed_grip(m, look, [(0, 934, up(806)), (0, 946, up(836)), (0, 962, up(866)), (0, 978, up(894))], 16, 4)
    projector = m.object()
    done(projector)
    socket("muzzle", m.xf @ Vector((0, 580, axis)), projector, aim=(0, -1, 0))
    # It takes both hands in the game. The left one goes under the tube ahead of
    # the saddle: palm up, knuckles to the right, thumb forward. The tube is as wide
    # as the fist, which cannot close around it, so the point lies below its skin.
    socket("support", (0, (690 - 960) * 0.0222, (axis - 62) * 0.0222), projector, aim=(-0.62, 0.0, 0.78), up=(0, -1, 0))


def destabiliser():
    look = Look("dimension-destabiliser")
    chrome, black = look.chrome, look.black
    m = begin("projector", 0.0165, (0, 1888, 0))
    up = lambda py: 850 - py
    axis = up(766)
    c = (0, 0, axis)
    # Blunt muzzle, cage of bright slats, chrome collar.
    m.lathe([(1640, 25), (1580, 24), (1576, 30), (1566, 32), (1552, 30), (1545, 24), (1542, 14), (1542, 0)], black, at=c, sides=18, caps=False)
    for k in range(12):
        with moved(m, c, (30 * k, "Y")):
            m.box((-3.2, 1572, 25), (3.2, 1616, 33), chrome, 0.8)
    m.lathe([(1624, 30), (1622, 36), (1610, 36), (1607, 31)], chrome, at=c, sides=18)
    # Body swells, then draws out into a raised tail.
    keys = [(1612, 0, 32, 31), (1660, -1, 31, 34), (1720, 0, 27, 35), (1780, 3, 25, 34), (1840, 8, 23, 27), (1890, 16, 20, 19), (1940, 24, 15, 13), (1990, 34, 8, 6)]
    n = 14
    loft(m, black, [[(w * cos(i * TAU / n), y, axis + z + h * sin(i * TAU / n)) for i in range(n)][::-1] for y, z, w, h in keys])
    m.box((-9, 1690, axis + 32), (9, 1780, axis + 39), look.gunmetal, 3)
    # Three rods bow from the collar to the tail.
    m.tube([(0, 1616, axis + 34), (0, 1640, axis + 56), (0, 1690, axis + 76), (0, 1750, axis + 78), (0, 1820, axis + 64), (0, 1880, axis + 42), (0, 1900, axis + 28)], 5.5, chrome, sides=7)
    m.ball((0, 1898, axis + 32), 8, chrome, sides=8, rings=5)
    for s in (-1, 1):
        m.tube([(s * 33, 1616, axis - 4), (s * 42, 1650, axis - 4), (s * 44, 1700, axis - 6), (s * 39, 1760, axis - 8), (s * 26, 1800, axis - 6)], 5.5, chrome, sides=7)
    m.tube([(0, 1616, axis - 34), (0, 1650, axis - 42), (0, 1700, axis - 42), (0, 1770, axis - 34)], 5, chrome, sides=7)
    # Trigger guard and grip.
    m.tube([(0, 1756, axis - 26), (0, 1758, up(826)), (0, 1772, up(848)), (0, 1800, up(850)), (0, 1838, up(828)), (0, 1850, up(808))], 6, look.gunmetal, sides=7)
    m.tube([(0, 1800, axis - 26), (0, 1806, up(816)), (0, 1800, up(828))], 3.5, chrome, sides=5)
    ribbed_grip(m, look, [(0, 1856, up(792)), (0, 1872, up(828)), (0, 1892, up(864)), (0, 1914, up(900))], 19, 4)
    projector = m.object()
    done(projector)
    socket("muzzle", m.xf @ Vector((0, 1542, axis)), projector, aim=(0, -1, 0))


MODELS = {
    "dimension-force-field": entry(force_field, "DIMENSION_FORCE_FIELD", "underside", "left flank"),
    "forceweb": entry(force_web, "FORCEWEB", "rear end"),
    "dimension-destabiliser": entry(destabiliser, "DIMENSION_DESTABILISER", "right flank", "end of the tail"),
}
