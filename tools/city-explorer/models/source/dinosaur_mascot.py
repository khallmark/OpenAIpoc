"""A green dinosaur suit wearing an advertising board, with its tail in the
tile behind (12F137-140). The two sprites mirror each other."""

from shop_parts import *

USES = ["shop_parts.py"]


def mascot(m):
    """Drawn from the corner of the front tile, facing +y."""
    skin_, belly, dark, white, claw = ink(153, "cloth"), ink(152, "cloth"), ink(244), ink(230), ink(18, "stone")
    # From the back of the skull down the spine to the tip of the tail.
    limb(m, [(11, 16.4, 15.7, 1.7), (13, 15.4, 15.2, 2), (14.7, 14.4, 13.5, 2.9), (15.7, 13.9, 10.8, 3.9), (15.4, 12.8, 8, 4.1), (16.1, 9.6, 6, 3), (17.6, 4.6, 4.9, 2),
             (18.3, -1.6, 4.6, 1.5), (18.4, -7.5, 5.2, 1.1), (17.7, -12, 6.3, 0.75), (16, -14.6, 6.8, 0.4)], 18, skin_, 12)
    limb(m, [(11.7, 16.2, 16.1, 1.9), (10.4, 17.4, 16.15, 2.15), (9.2, 18.8, 15.8, 1.75), (8.4, 19.9, 15.5, 1.2)], 6, skin_, 12)
    limb(m, [(11, 16.9, 15, 1.4), (9.7, 18.4, 14.6, 1.15), (8.9, 19.5, 14.35, 0.8)], 4, belly, 8)
    for x, y in ((8.5, 17.3), (10.9, 19)):
        m.ball((x, y, 16.75), (0.62, 0.62, 0.42), white, sides=8, rings=5)
        m.ball((x - 0.25, y + 0.45, 16.85), (0.32, 0.32, 0.22), dark, sides=6, rings=4)
    for x, y, z, s in ((14.4, 12.9, 16, 0.8), (16.1, 11.3, 14.2, 1.1), (17, 10.1, 11.6, 1.2), (16.8, 8.4, 9, 1.1), (17.2, 5.6, 7, 0.9), (18, 1.6, 6.1, 0.75), (18.5, -3, 5.8, 0.6), (18.4, -7.4, 6, 0.45)):
        tip = m.v((x, y - s * 0.6, z + s * 0.7))
        foot = [m.v(p) for p in oblong(x - 0.35, y - s, x + 0.35, y + s, z - s)]
        for i in range(4):
            m.f([foot[i], foot[(i + 1) % 4], tip], ink(154, "cloth"), False)
    # One leg strides out beside the board, the other stays behind it.
    for hip, knee, ankle, foot in (((16.6, 13.4, 7, 3), (19, 15.6, 4.6, 2.3), (18.4, 15, 2, 1.4), (19, 17.4, 0.75, 1.15)), ((12.4, 13.6, 7, 2.9), (10, 15.4, 4.5, 2.2), (9.4, 14.4, 2, 1.4), (9, 16.6, 0.75, 1.15))):
        limb(m, [hip, knee, ankle], 6, skin_, 10)
        limb(m, [(ankle[0], ankle[1] - 0.3, 1, 1.1), foot, (foot[0], foot[1] + 1.4, 0.65, 0.9)], 4, skin_, 8)
        for s in (-1, 0, 1):
            turned(m, [(0.42, 0.15), (0.42, 0.7), (0, 1.1)], claw, 6, at=(foot[0] + s * 0.85, foot[1] + 2))
    # One arm steadies the board, the other waves past its far edge.
    limb(m, [(16.6, 16, 12.4, 1.3), (18.2, 17.8, 10.4, 1.05), (16, 19.2, 8.2, 0.85), (14.6, 20, 7.8, 0.8)], 6, skin_, 8)
    limb(m, [(12.2, 16.4, 12.4, 1.3), (8, 18, 10.6, 1), (4.4, 19.2, 9.4, 0.85), (2.6, 20.6, 9.9, 0.7)], 6, skin_, 8)
    for x, y, z in ((2.1, 20.7, 10.3), (1.7, 21.1, 9.8), (2.2, 21.5, 9.5), (14.3, 20.9, 8.3), (13.8, 21, 7.6)):
        m.ball((x, y, z), (0.4, 0.5, 0.26), claw, sides=5, rings=4)
    # The board, with a pink ice, two lines of print and the dinosaur itself.
    with framed(m, wall((1, 0), (0, 1), (4.6, 19.9, 0.4))):
        plate(m, [(0, 0), (9.4, 0), (9.4, 23.3), (0, 23.3)], 0, 1.2, ink(158, "lacquer"))
        stroke(m, [(0.5, 0.5), (8.9, 0.5), (8.9, 22.8), (0.5, 22.8), (0.5, 0.5)], 0.6, 1.2, 1.45, ink(96))
        flat = lambda points, mat, o=1.26: m.f([m.v((u, v, o)) for u, v in points], mat, False)
        disc = lambda x, y, a, b: [(x + a * cos(i * pi / 7), y + b * sin(i * pi / 7)) for i in range(14)]
        flat(disc(4.7, 18.6, 2.5, 2.5), ink(186, "lacquer"))
        flat([(4.7, 13.8), (6.4, 17.4), (3, 17.4)], ink(161, "lacquer"), 1.32)
        for v, w in ((12.4, 3.2), (10.2, 2.6)):
            flat([(4.7 - w, v - 0.55), (4.7 + w, v - 0.55), (4.7 + w, v + 0.55), (4.7 - w, v + 0.55)], ink(216, "lacquer"))
        flat(disc(4.7, 3.6, 3, 2.8), skin_)
        flat(disc(5.2, 3.2, 1.6, 1.9), belly, 1.32)
        flat(disc(3.6, 6.9, 1.7, 1.3), skin_, 1.32)
        flat(disc(3, 7.2, 0.35, 0.35), white, 1.38)


def left():
    m = begin("dinosaur-mascot", size=(24, 48))
    with stood(m, -12, 0):
        mascot(m)
    finished(m)


def right():
    m = begin("dinosaur-mascot-turned", size=(48, 24))
    # The other sprite swaps across and along, which mirrors the suit.
    with framed(m, Matrix(((0, 1, 0, 0), (1, 0, 0, -12), (0, 0, 1, 0), (0, 0, 0, 1)))):
        mascot(m)
    finished(m)


MORE = {"kind": "prop", "space": "ground", "status": "pilot", "inferred": ["back of the board"]}
MODELS = {"dinosaur-mascot": (left, {**MORE, "covers": ["12F138", "12F137"]}), "dinosaur-mascot-turned": (right, {**MORE, "covers": ["12F140", "12F139"]})}
