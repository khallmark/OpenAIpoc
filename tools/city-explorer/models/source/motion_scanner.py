"""Motion Scanner. Shape follows the side and top views of plate W56.

The origin is the middle of the pistol grip; the antenna points forward."""

from item_parts import *

USES = ["item_parts.py"]

U = 4 / 624  # antenna tip to grip in the W56 side view
TILT = math.radians(11)  # the dish leans towards the ground ahead


def at(x, y):
    """Three-fold enlarged W56 side view to (back, up)."""
    return x - 690, 200 - y


def build():
    look = Look("motion-scanner")
    chrome = look.chrome
    m = Mesh("motion-scanner")
    size = Matrix.Scale(U, 4)

    # Dish, rim, hub, antenna and its three discs share one tilted axis.
    m.xf = dish = size @ Matrix.Translation((0, *at(370, 238))) @ Matrix.Rotation(TILT, 4, "X")
    m.lathe([(12, 85), (-3, 236), (-13, 243), (-15, 253), (-6, 264), (4, 262), (4, 262, look.jade), (12, 271, look.jade), (26, 269, look.jade), (34, 254, look.jade), (34, 254), (52, 116), (52, 116), (52, 0)], look.new("dish.trim", 0xD4D6DE, 0.3, 0.8, vary=(0x9CA0B0, 1.6, 0.6), grime=(0x2A2A30, 0.6)), sides=28, caps=False, flow=1)
    m.lathe([(20, 91), (-50, 91), (-50, 91), (-50, 80), (-50, 80), (-38, 74), (-38, 74), (-38, 0)], chrome, sides=18, caps=False, flow=-1)
    m.lathe([(-36, 29), (-205, 9), (-222, 14), (-236, 13), (-246, 0)], look.steel, sides=8, caps=False)
    for d, r in ((-92, 62), (-132, 40), (-168, 26)):
        m.lathe([(d + 3, r), (d - 3, r)], look.glass("disc", 0xF08CC8, 0.7, 0.25), sides=14)
    # Faceted housing behind the top of the rim.
    m.prism([(28, 160), (28, 262), (62, 318), (85, 312), (113, 215), (105, 180), (80, 150)], -95, 95, look.gunmetal, bevel=20)

    # Bent tube from the back of the dish into the grip.
    m.xf = size
    bend = [(415, 192), (462, 182), (482, 200), (485, 260), (485, 390), (497, 445), (530, 482), (568, 484), (602, 455), (630, 405), (652, 335)]
    m.tube([(0, *at(*q)) for q in bend], 26, chrome, sides=8)

    # Grip: (row, front, back, half width) read from both views.
    keys = [(18, 610, 690, 42), (28, 562, 736, 86), (52, 546, 746, 97), (78, 556, 745, 97), (102, 590, 744, 90), (132, 620, 748, 86), (165, 616, 754, 86),
            (190, 640, 755, 84), (214, 652, 755, 84), (238, 632, 754, 82), (262, 648, 748, 78), (296, 616, 722, 70), (340, 594, 692, 62), (362, 584, 692, 62), (380, 546, 712, 70)]
    pistol_grip(m, look.rubber, [(200 - y, front - 690, back - 690, wide) for y, front, back, wide in keys])
    done(m.object())


MODELS = {
    "motion-scanner": entry(build, "MOTION_SCANNER", "top and sides of the housing behind the dish, which the plate cuts off", "back of the dish"),
}
