"""Square stone lanterns: pale blocks with a round socket in every face, between
slate bands. 01F16, 05F12 and 35F35 stand on four sloping buttresses. 05F13 and
35F37 are bare shafts for a tile without a floor slab, on top of another tile.

A band comes every 40/7 steps, so seven of them span two floors. The shaft 35F37
starts half a step later than 05F13 and goes on from the cap of 35F35 below it.
35TUBES has its own palette, where the slate is mossy and the caps are violet."""

from statue_parts import *

PITCH, THICK = 40 / 7, 1.5
TOP = 19.998  # a hair under the next storey
SHAFT, BAND = 3.5, 4.5
SOCKET, DEEP, SIDES = 1.25, 0.55, 12
FOOT, SPREAD, LIP = 11.999, 7.3, 0.7  # a buttress at the floor: reach, half its width, height of its edge
KNEE, PANEL = 5.7, 3.0  # where two buttresses meet, and half the panel on each
SLATE = dict(band=0x4F5251, tint=0x363939, cap=0x363636, border=0x71716F, speck=0x4E5254)
MOSS = dict(band=0x4C5548, tint=0x363C2E, cap=0x35333E, border=0x70746E, speck=0x4E5B47)


def true(z):
    """The true height over the floor slab of a map height, 20 to a storey."""
    return (z - 2) * T


class Stone:
    def __init__(self, R, look):
        self.block = stone(f"{R}.block.plate", 0xB4B4B3, 0x8E908F, 0.7)
        self.panel = stone(f"{R}.panel.plate", 0x9E9E9D, 0x7C7E7D, 0.7)
        self.band = coat(f"{R}.band.plate", look["band"], 0.66, vary=(look["tint"], 0.8, 0.5), bevel=0.12)
        self.cap = coat(f"{R}.cap.plate", look["cap"], 0.7, vary=(look["tint"], 0.5, 0.35), bevel=0.12)
        self.border = coat(f"{R}.border.plate", look["border"], 0.78, vary=(look["speck"], 1.1, 0.6), grime=(look["tint"], 0.5), bevel=0.12)
        self.socket = coat(f"{R}.socket.dark", 0x303433, 0.5, bevel=0)


def socketed(m, spot, half, low, high, hole, mats):
    """A flat face with a round socket. spot(u, v, h) gives the point u across, v up
    and h out; hole is the height of the socket's middle, or None."""
    face, dark = mats
    corners = [(half, low), (half, high), (-half, high), (-half, low)]
    if hole is None:
        m.face([spot(u, v, 0) for u, v in corners], spot(0, (low + high) / 2, -1), face)
        return
    ring = [(SOCKET * cos(a), hole + SOCKET * sin(a)) for a in ((i + 0.5) * TAU / SIDES for i in range(SIDES))]
    inside, quarter = spot(0, hole, -1), SIDES // 4
    for k in range(4):
        # Each corner takes a quarter of the ring, and a triangle joins it to the next.
        own = [ring[(k * quarter + j - quarter) % SIDES] for j in range(quarter)]
        after, a, b = ring[k * quarter % SIDES], corners[k], corners[(k + 1) % 4]
        for p, q in zip(own, own[1:]):
            m.face([spot(*a, 0), spot(*p, 0), spot(*q, 0)], inside, face)
        m.face([spot(*a, 0), spot(*own[-1], 0), spot(*after, 0), spot(*b, 0)], inside, face)
    for p, q in zip(ring, ring[1:] + ring[:1]):
        out = [(2 * u, hole + 2 * (v - hole)) for u, v in (p, q)]
        m.face([spot(*p, 0), spot(*q, 0), spot(*q, -DEEP), spot(*p, -DEEP)], spot((out[0][0] + out[1][0]) / 2, (out[0][1] + out[1][1]) / 2, -DEEP / 2), dark)
    m.face([spot(*p, -DEEP) for p in ring], spot(0, hole, -1), dark)


def around(m):
    for k in range(4):
        with m.at(turn=90 * k):
            yield


def shaft(m, s, tops, low):
    """Bands with their upper sides at these map heights, and blocks between them."""
    for z in tops:
        a, b, e = true(z - THICK), true(min(z, TOP)), 0.18
        m.loft([square(BAND - e, a), square(BAND, a + e), square(BAND, b - e), square(BAND - e, b)], s.cap if z == 20 else s.band)
    # A socket is in the middle of its block, also where a storey cuts the block off.
    room = SOCKET + 0.25
    for z in [tops[-1] - PITCH, *reversed(tops)]:
        a, b = max(z, low), min(z + PITCH - THICK, TOP)
        if b - a < 0.1:
            continue
        middle = true(z + (PITCH - THICK) / 2)
        hole = min(max(middle, true(a) + room), true(b) - room) if true(b) - true(a) > 2 * room else None
        for _ in around(m):
            socketed(m, lambda u, v, h: (u, SHAFT + h, v), SHAFT, true(a), true(b), hole, (s.block, s.socket))
        if a == low:
            m.face(square(SHAFT, true(a)), (0, 0, true(a) + 1), s.block)
        if b == TOP:
            m.face(square(SHAFT, true(b)), (0, 0, true(b) - 1), s.block)


def buttresses(m, s, top):
    """Four sloping slabs against the shaft. They meet in hips above the knee, and
    leave a notch at each corner of the tile below it."""
    high, reach = true(top), BAND - 0.1
    rise, run = high - LIP, FOOT - reach
    long = math.hypot(rise, run)
    up, out = (-run / long, rise / long), (rise / long, run / long)
    slope = lambda u, v, h: (u, FOOT + up[0] * v + out[0] * h, LIP + up[1] * v + out[1] * h)
    bend, middle = (FOOT - KNEE) / run * long, long * 0.5
    corner, foot = slope(KNEE, bend, 0), SPREAD
    frame = lambda r: [(r, middle - r), (r, middle + r), (-r, middle + r), (-r, middle - r)]
    hem, plate, inside = frame(PANEL + 0.45), frame(PANEL), slope(0, middle, -2)
    for _ in around(m):
        # The border lies round a square panel that stands out from it.
        a, b, c, d = hem
        for ring in ([(foot, 0), (KNEE, bend), b, a], [(KNEE, bend), (reach, long), b], [(reach, long), (-reach, long), c, b],
                     [(-reach, long), (-KNEE, bend), c], [(-KNEE, bend), (-foot, 0), d, c], [(-foot, 0), (foot, 0), a, d]):
            m.face([slope(*p, 0) for p in ring], inside, s.border)
        for k in range(4):
            n = (k + 1) % 4
            m.face([slope(*hem[k], 0), slope(*hem[n], 0), slope(*plate[n], 0.4), slope(*plate[k], 0.4)], inside, s.panel)
        socketed(m, lambda u, v, h: slope(u, v, h + 0.4), PANEL, middle - PANEL, middle + PANEL, middle, (s.panel, s.socket))
        # The upright edge at the floor, and the sides of the notches.
        m.face([(foot, FOOT, 0), (foot, FOOT, LIP), (-foot, FOOT, LIP), (-foot, FOOT, 0)], (0, 0, 0), s.border)
        for q in (-1, 1):
            deep, tip = (q * foot, foot, 0), (q * foot, FOOT, LIP)
            m.face([deep, (q * foot, FOOT, 0), tip], (0, 9, 0), s.border)
            m.face([deep, tip, (q * corner[0], corner[1], corner[2])], (0, 9, 0), s.border)


def lantern(R, look, tops, low):
    def build():
        m, s = Prop(), Stone(R, look)
        shaft(m, s, tops, tops[-1] if low else 0)
        if low:
            buttresses(m, s, tops[-1] - THICK)
        finish(m, low=0 if low else -SLAB)
    return build


# Upper sides of the bands, from the top down.
FULL, HALF = [20 - PITCH * k for k in range(4)], [20 - PITCH * (k + 0.5) for k in range(3)]
USES = ["statue_parts.py"]
MODELS = {name: prop(lantern(name, *how), covers, ["back"]) for name, covers, *how in (
    ("stone-lantern", ["01F16", "05F12"], SLATE, FULL[:3], True),
    ("stone-lantern-mossy", ["35F35"], MOSS, FULL[:3], True),
    ("stone-lantern-shaft", ["05F13"], SLATE, FULL, False),
    ("stone-lantern-shaft-mossy", ["35F37"], MOSS, HALF, False),
)}
