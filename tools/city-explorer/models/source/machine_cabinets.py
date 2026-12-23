"""Tall machines that stand against a wall: warning pylons, control walls,
server cabinets, slim drink machines, site lamp housings and key walls."""

from functools import partial

from machine_consoles import key, keypad
from machine_prop_parts import *

USES = ["machine_prop_parts.py", "machine_consoles.py"]


def pylon(p, sign, mark):
    """A dark post with a sign under a sloped hood, a lit panel and bent pipes."""
    M = surfaces(p, body=("black", 0x34383A), hood=("enamel", 0x59829A), sign=("enamel", sign), mark=("plastic", mark),
                 metal=("steel", 0x9AA6AE), pipe=("chrome", 0xC4CCD4), pane=("lens", 0x4E7488), lamp=("light", 0xC82414, 0.8))
    m = Mesh(p)
    block(m, (-5.4, -6, 0), (5.4, 8, 9.2), M.body)
    block(m, (-4.9, -4.8, 9), (4.9, 7.6, 18.8), M.body)
    m.prism([(7.6, 18.2), (-4.9, 18.2), (-6, 19), (-6, 26.4), (7.6, 26.8)], -5.4, 5.4, M.body, bevel=0.3)
    # The hood is a bent sheet over the head.
    m.prism([(7.9, 26.6), (-6.3, 26.2), (-6.3, 26.9), (-5, 28.2), (6, 29.4), (7.9, 28.4)], -5.8, 5.8, M.hood, bevel=0.3)
    with on(m, "front", 6):
        plate(m, -4.8, 19.4, 4.8, 25.9, 0.3, M.sign)
        m.prism([(2.4, 25.4), (-1.8, 22.3), (-0.1, 22.4), (-2.4, 19.9), (1.9, 23.1), (0.2, 23.0)], 0.25, 0.42, M.mark, axis="z", bevel=0)
    with on(m, "front", 4.8):
        plate(m, -1.4, 9.9, 1.2, 17.2, 0.6, M.metal)
        plate(m, 1.9, 12, 3.0, 17.6, 0.4, M.pane)
        plate(m, -3.6, 15.4, -1.9, 17, 0.4, M.metal)
    with on(m, "front", 6):
        plate(m, -5.1, 1.2, 5.1, 8.2, 1.1, M.metal)
        plate(m, -3.9, 2.2, 0.4, 7.2, 1.3, M.pane)
        patch(m, 1.1, 2.4, 3.9, 7.0, 1.3, M.lamp)
    for s in (-1, 1):
        for y in (4.4, -1.6):
            m.tube([(s * 4.6, y, 9.8), (s * 6.1, y, 9.4), (s * 7.0, y, 8.2), (s * 7.3, y, 6.2), (s * 7.3, y, 0.7)], 1.0, M.pipe, sides=5, caps=False)
            m.lathe([(0, 1.6), (0.7, 1.5), (0.8, 1.1)], M.body, axis="z", at=(s * 7.3, y, 0), sides=6, caps=False)
        block(m, (min(s * 4.8, s * 5.3), 2, 10.4), (max(s * 4.8, s * 5.3), 5.8, 17.6), M.metal)
    done(m)


ROWS = ["ppry", "pppr", "ryrp", "prpp"]


def control_wall(p, side, band, drawer, pull, one, two, three):
    """Two bays of lights over round gauges and three drawers."""
    M = surfaces(p, side=("enamel", side), dark=("black", 0x202224), band=("enamel", band), drawer=("enamel", drawer),
                 pull=("chrome", pull), rim=("steel", 0x6E7076), gauge=("lens", 0x7A2A4A),
                 one=("light", one, 0.7), two=("light", two, 0.7), three=("light", three, 0.7))
    m = Mesh(p)
    m.box((-11.8, -3.2, 0), (11.8, 3.9, 29.2), M.side, 0.5)
    block(m, (-11.7, -3.9, 27.8), (11.7, -2.9, 29.1), M.side, under=True)
    block(m, (-11.4, -3.7, 0), (11.4, -3, 1.2), M.dark)
    with on(m, "front", 3.2):
        for s in (-1, 1):
            x = s * 5.85
            plate(m, x - 5.6, 18.9, x + 5.6, 27.6, 0.35, M.dark)
            buttons(m, x - 5, 19.3, x + 5, 27.2, ROWS if s < 0 else ROWS[::-1], {"p": M.one, "r": M.two, "y": M.three}, 0.5, 0.58)
            plate(m, x - 5.6, 12.9, x + 5.6, 18.6, 0.45, M.band)
            m.xf = m.xf @ Matrix.Translation((0, 0, 0.45))
            dial(m, x, 15.75, 2.1, M.rim, M.gauge, 0.6)
            m.xf = m.xf @ Matrix.Translation((0, 0, -0.45))
            for i in range(3):
                y = 1.4 + i * 3.82
                plate(m, x - 5.6, y, x + 5.6, y + 3.55, 0.6, M.drawer)
                plate(m, x - 4.2, y + 2.3, x + 4.2, y + 2.8, 1.15, M.pull)
    with on(m, "back", 3.9):
        # Two service covers; the sprites never show the back.
        for x in (-5.8, 5.8):
            plate(m, x - 4.6, 3, x + 4.6, 25, 0.25, M.side)
    done(m)


def server(p, vent):
    """A pair of tall doors in a brown frame under an amber strip light."""
    M = surfaces(p, case=("black", 0x26262A), edge=("enamel", 0x6D5551), foot=("steel", 0x717171),
                 door=("steel", 0x66686C) if vent else ("black", 0x24242C), pane=("lens", 0x1E1E22), slot=("black", 0x101114), lamp=("light", 0xC98A1E, 0.75))
    W = 11.8
    m = Mesh(p)
    m.box((-W + 0.1, -5.6, 0), (W - 0.1, 7.8, 29), M.case, 0.4)
    for s in (-1, 1):
        lo, hi = sorted((s * W, s * (W - 1.1)))
        block(m, (lo, -7.6, 0), (hi, -5.2, 28.2), M.edge)
        with on(m, "left" if s > 0 else "right", W - 0.1):
            for y0, y1 in ((0.6, 13.8), (14.2, 28.3)):
                x0, x1 = (-5.1, 7.5) if s > 0 else (-7.5, 5.1)
                plate(m, x0, y0, x1, y1, 0.1, M.case if vent else M.edge)
    block(m, (-0.6, -7.4, 2.6), (0.6, -5.2, 28.8), M.edge)
    block(m, (1.1 - W, -7.75, 0), (W - 1.1, -5.2, 2.9), M.foot)
    for s in (-1, 1):
        lo, hi = sorted((s * 0.7, s * (W - 1.2)))
        m.prism([(-5.2, 24.4), (-7.3, 24.4), (-7.8, 25), (-7.8, 25.9), (-6.4, 28.8), (-5.2, 29.2)], lo, hi, M.edge, bevel=0)
        with on(m, "front", 7.12, tilt=26, up=27.3):
            patch(m, lo + 0.5, -1.25, hi - 0.5, 1.2, 0.2, M.lamp)
    # The frame runs on over the roof and down the back.
    block(m, (-0.6, -5.4, 28.8), (0.6, 8.1, 29.35), M.edge)
    block(m, (-0.6, 7.6, 0), (0.6, 8.1, 29), M.edge)
    with on(m, "front", 5.6):
        for s in (-1, 1):
            x = s * 5.65
            plate(m, x - 4.75, 3.3, x + 4.75, 24.3, 0.7, M.door)
            if vent:
                for y in [5 + i * 1.7 for i in range(4)] + [18 + i * 1.7 for i in range(3)]:
                    patch(m, x - 3.6, y, x + 3.6, y + 0.8, 0.82, M.slot)
                m.lathe([(0.6, 2.1), (0.95, 1.9), (0.95, 1.4), (0.75, 1.2)], M.edge, axis="z", at=(x - s * 2.6, 14.6, 0), sides=12, caps=False, flow=1)
                m.lathe([(0.75, 1.25), (0.78, 0)], M.slot, axis="z", at=(x - s * 2.6, 14.6, 0), sides=12, caps=False, flow=1)
            else:
                plate(m, x - 4, 4.6, x + 4, 23.2, 0.85, M.pane)
                for i in range(5):
                    patch(m, x - 3, 6.6 + i * 1.9, x - 0.4, 7.4 + i * 1.9, 0.95, M.slot)
            plate(m, x - s * 4.2 - 0.25, 11, x - s * 4.2 + 0.25, 16, 1.25, M.foot)
    done(m)


def vendor(p, small):
    """A slim drink machine with rounded shoulders and a lit front."""
    M = surfaces(p, shell=("enamel", 0x4F8199), top=("enamel", 0x7590CC), trim=("steel", 0x516979), badge=("plastic", 0x8A7088),
                 panel=("light", 0xD0DAE4, 0.6), blue=("plastic", 0x2861D3), cream=("plastic", 0xE7E3B6), pink=("plastic", 0xE59AC0), slot=("black", 0x17191C))
    m = Mesh(p)

    def ring(z, i, c=1.7, n=4):
        a, b = 7.2 - i, 3.9 - i
        c = max(0.4, c)
        return [m.v((sx * (a - c) + c * cos(t), sy * (b - c) + c * sin(t), z))
                for sx, sy, t0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for t in (t0 + pi / 2 * k / n for k in range(n + 1))]
    low = [ring(0, 0.5), ring(1.1, 0.4), ring(1.3, 0.0)]
    m.grid(low, M.trim, wrap=True)
    shell = [ring(1.3, 0.0), ring(26.6, 0.0)]
    m.grid(shell, M.shell, wrap=True)
    top = [ring(26.6, 0.0), ring(28.0, 0.35), ring(28.9, 1.1), ring(29.3, 2.2)]
    m.grid(top, M.top, wrap=True)
    m.cap(top[-1], M.top)
    m.cap(low[0], M.trim, flip=True)
    with on(m, "front", 3.9):
        m.lathe([(-0.05, 2.6), (0.4, 2.4), (0.5, 0)], M.badge, axis="z", at=(0, 24.6, 0), sides=16, caps=False, squash=(1.4, 0.75), flow=1)
        a, y0, y1 = (4, 5.2, 18.6) if small else (5.4, 3.2, 22)
        plate(m, -a - 0.4, y0 - 0.4, a + 0.4, y1 + 0.4, 0.3, M.trim)
        patch(m, -a, y0, a, y1, 0.42, M.panel)
        if small:
            patch(m, -2.6, 6, -0.2, 13.4, 0.55, M.blue)
            patch(m, 0.4, 6, 2.8, 10.4, 0.55, M.cream)
        else:
            patch(m, -4.8, 4, -2, 9.4, 0.55, M.blue)
            patch(m, -1.4, 4, 4.8, 9.4, 0.55, M.cream)
            patch(m, 0.8, 11.6, 4.4, 19, 0.55, M.pink)
            for i in range(3):
                patch(m, -4.4, 12 + i * 2.6, -0.8, 13.6 + i * 2.6, 0.55, M.top)
        plate(m, 4.6 if small else -3, 1.5 if not small else 8, 6 if small else 3, 2.6 if not small else 13, 0.4, M.slot)
    done(m)


def lamp_housing(p):
    """A heavy housing whose wide lamp leans out over a ribbed waist."""
    M = surfaces(p, body=("enamel", 0x4C5A50), rib=("enamel", 0x5C6A5C), waist=("black", 0x3A3E3A), foot=("steel", 0x6E6858),
                 frame=("steel", 0xB4A99C), glass=("lens", 0x55564F), hot=("light", 0xD8C0A6, 0.6), dark=("black", 0x1A1C1C))
    W = 11.7
    m = Mesh(p)
    m.prism([(7.6, 0), (-7.6, 0), (-5.4, 4.2), (6.6, 4.2)], -W + 0.5, W - 0.5, M.foot, bevel=0)
    block(m, (1.2 - W, -3.6, 4), (W - 1.2, 6.6, 17), M.waist)
    for i in range(3):
        block(m, (0.5 - W, -4.2, 5.4 + i * 3.6), (W - 0.5, 7.2, 7.1 + i * 3.6), M.rib, under=True)
    m.prism([(6.6, 16.4), (-4, 16.4), (-7.2, 17.6), (-4.8, 27.1), (-2.2, 28.7), (3.6, 29.1), (6.8, 24.5)], -W, W, M.body, bevel=0.35)
    # The lamp follows the slope between the lip and the brow.
    with on(m, "front", 6.0, tilt=14.2, up=22.35):
        for x0, y0, x1, y1 in ((-11.2, -4.6, 11.2, -3.4), (-11.2, 3.4, 11.2, 4.6), (-11.2, -3.5, -10, 3.5), (10, -3.5, 11.2, 3.5)):
            plate(m, x0, y0, x1, y1, 0.9, M.frame)
        plate(m, -10.1, -3.5, 10.1, 3.5, 0.25, M.glass)
        m.lathe([(0.2, 2.7), (0.42, 2.2), (0.5, 0)], M.hot, axis="z", at=(2.4, 0, 0), sides=14, caps=False, squash=(1.5, 1), flow=1)
    for x in (-7.5, 7.5):
        m.prism([(7.0, 17), (6.5, 16.6), (6.5, 24.4), (3.4, 28.9), (3.5, 29.35), (7.1, 24.7)], x - 0.6, x + 0.6, M.rib, bevel=0)
    with on(m, "front", 3.6):
        plate(m, -2.2, 0.6, 2.2, 16.6, 1.6, M.frame)
    with on(m, "back", 6.75):
        plate(m, -6.6, 18, 6.6, 23.4, 0.3, M.dark)
    done(m)


# Small keys of the wall, the top row first, read from the sprites.
STRIP = "gygwoowbwoog"
SMALL = ["gwow", "owgb", "gbow", "wogw"]
MATRIX = ["wobwow", "owwbwo", "wbowob", "owwowr"]
FOOT = "grogwboygwor"


def key_wall(p, back):
    """A gray board of keys. A ringed oval dial sits at the upper right, bars and
    small keys around it, and two rows of three large buttons below."""
    M = surfaces(p, back=("enamel", back), cap=("black", 0x2C3234), board=("enamel", 0x62676A), frame=("steel", 0x9EA4A6), slot=("black", 0x16191B),
                 white=("plastic", 0xB8BCBA), green=("plastic", 0x18A818), moss=("plastic", 0x2C7A1C), red=("plastic", 0xB81C10), yellow=("plastic", 0xC8AA1C),
                 amber=("plastic", 0xB87436), blue=("plastic", 0x5E86B4), spot=("light", 0xC83C9C, 0.5))
    ink = {"g": M.moss, "o": M.amber, "w": M.white, "b": M.blue, "r": M.red, "y": M.yellow}
    m = Mesh(p)
    m.box((-11.8, -4.6, 0), (11.8, 5.8, 28.5), M.back, 0.3)
    m.box((-11.8, -5.8, 28.2), (11.8, 5.8, 29.2), M.cap, 0.3)
    for s in (-1, 1):
        lo, hi = sorted((s * 11, s * 11.8))
        block(m, (lo, -5.75, 0), (hi, -4.2, 28.3), M.back)
    with on(m, "front", 4.6):
        patch(m, -11, 0, 11, 28.2, 0.05, M.board)
        # Dark recesses that the small keys stand in.
        for x0, y0, x1, y1 in ((-10.7, 25, 10.7, 28), (-10.7, 17.9, -3.2, 24.3), (1.6, 10.4, 10.7, 15.6), (-10.7, 0.2, 10.7, 1.9)):
            patch(m, x0, y0, x1, y1, 0.1, M.slot)
        plate(m, -10.9, 16.3, 10.9, 17.4, 0.55, M.frame)
        keypad(m, -10.6, 25.5, 10.6, 27.9, [STRIP], ink, 0.75, 0.72)
        keypad(m, -10.6, 18, -3.3, 24.2, SMALL, ink, 0.7, 0.72)
        buttons(m, 1.7, 10.5, 10.6, 15.5, MATRIX, ink, 0.2, 0.7)
        buttons(m, -10.6, 0.3, 10.6, 1.8, [FOOT], ink, 0.2, 0.72)
        # The dial: a dark well, a pale ring and a dark hub.
        wide = (1, 0.62)
        for r, h, mat in ((6.3, 0.6, M.slot), (4.9, 0.95, M.frame), (3.2, 1.05, M.slot), (1.7, 1.3, M.frame)):
            m.lathe([(0, r), (h, r * 0.97), (h + 0.02, 0)], mat, axis="z", at=(4, 21, 0), sides=16, caps=False, squash=wide, flow=1)
        key(m, -10.6, 13.9, -1.9, 15.6, 0.8, M.red)
        key(m, -10.6, 10.5, -1.9, 12.9, 0.8, M.moss)
        for x in (-7.9, -5.2):
            patch(m, x, 11.4, x + 0.8, 12.2, 0.84, M.spot)
        key(m, -1.2, 10.5, 0.9, 15.6, 0.95, M.yellow)
        for y in (6.5, 2.4):
            for x, mat in ((-10.3, M.green), (-3, M.yellow), (4.6, M.red)):
                plate(m, x - 0.4, y - 0.35, x + 6.2, y + 3.55, 0.3, M.slot)
                key(m, x, y, x + 5.8, y + 3.2, 0.9, mat)
            patch(m, -7.9, y + 1.2, -7, y + 2.1, 0.94, M.spot)
    done(m)


POST = "back and far side"
MODELS = {
    "warning-pylon": (partial(pylon, "warning-pylon", 0xCBAA2C, 0x141414), prop(["02F104", "02F105", "28F74", "30F177"], POST)),
    "warning-pylon-red": (partial(pylon, "warning-pylon-red", 0x8E8651, 0x9E180C), prop(["01F15"], POST)),
    "control-wall": (partial(control_wall, "control-wall", 0xC7CBC7, 0x8A8C88, 0x9A7446, 0xB09478, 0xDF75BA, 0xE0281C, 0xE7CF3D),
                     prop(["03F158"], "back")),
    "control-wall-yellow": (partial(control_wall, "control-wall-yellow", 0xC7CBC7, 0xDCDCDA, 0xCFC345, 0xEEE68A, 0xD08038, 0xF0A050, 0x70C4F0),
                            prop(["03F159", "05F77", "11F191", "33F2"], "back")),
    "server-cabinet": (partial(server, "server-cabinet", False), prop(["04F60", "19F32", "19F35"], "far side")),
    "server-cabinet-vented": (partial(server, "server-cabinet-vented", True), prop(["04F61", "04F62", "19F33", "19F34"], "far side")),
    "slim-drink-machine": (partial(vendor, "slim-drink-machine", False), prop(["21F30", "27F48"], "back")),
    "slim-drink-machine-small": (partial(vendor, "slim-drink-machine-small", True), prop(["21F31"], "back")),
    "site-lamp-housing": (partial(lamp_housing, "site-lamp-housing"),
                          prop(["22F28", "22F29", "22F30", "27F102", "27F103", "27F104", "27F105", "27F106"], "underside")),
    "key-wall": (partial(key_wall, "key-wall", 0x7F9FD2), prop(["32F99", "32F102"], "back")),
    "key-wall-grey": (partial(key_wall, "key-wall-grey", 0xA6BEDE), prop(["32F100", "32F101"], "front")),
}
