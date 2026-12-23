"""Consoles and desks that people work at."""

from functools import partial

from machine_prop_parts import *

USES = ["machine_prop_parts.py"]


class slope:
    """Draw on a face that leans back. It runs from (y, z) at its lower edge to
    (Y, Z) at its upper edge, y counted towards the front. Local x runs right,
    y up the face from its middle; `n` is half its length."""

    def __init__(self, m, low, high):
        (y, z), (Y, Z) = low, high
        self.n = math.hypot(Y - y, Z - z) / 2
        self.on = on(m, "front", (y + Y) / 2, tilt=math.degrees(math.atan2(y - Y, Z - z)), up=(z + Z) / 2)

    def __enter__(self):
        self.on.__enter__()
        return self.n

    def __exit__(self, *_):
        self.on.__exit__()


def side_prism(m, outline, x0, x1, mat, bevel=0.0):
    """An outline of (towards the front, up) points, carried from x0 to x1."""
    m.prism([(-y, z) for y, z in outline], min(x0, x1), max(x0, x1), mat, axis="x", bevel=bevel)


# Controls. Each is drawn on the current side or slope, x right, y up, z out.


def key(m, x0, y0, x1, y1, h, mat):
    """A keycap with sloping sides."""
    e = min(x1 - x0, y1 - y0) * 0.16
    a, b, c, d = (m.v((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
    A, B, C, D = (m.v((x, y, h)) for x, y in ((x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)))
    for q in ((a, b, B, A), (b, c, C, B), (d, a, A, D), (c, d, D, C), (A, B, C, D)):
        m.f(q, mat, smooth=False)


def keypad(m, x0, y0, x1, y1, rows, mats, h=0.4, fill=0.76):
    """Rows of keycaps, the top row first. A space leaves a gap."""
    dy, dx, gap = (y1 - y0) / len(rows), (x1 - x0) / len(rows[0]), (1 - fill) / 2
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            if c != " ":
                key(m, x0 + (j + gap) * dx, y1 - (i + 1 - gap) * dy, x0 + (j + 1 - gap) * dx, y1 - (i + gap) * dy, h, mats[c])


def screen(m, x0, y0, x1, y1, rim, glass, w=0.4, h=0.4, h0=0.0):
    """Glass sunk in a raised frame."""
    rings = [[m.v((x, y, z)) for x, y in ((x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d))]
             for d, z in ((0, h0), (0, h0 + h), (w, h0 + h), (w, h0 + h * 0.3))]
    for a, b in zip(rings, rings[1:]):
        m.grid([a, b], rim, wrap=True, smooth=False)
    patch(m, x0 + w, y0 + w, x1 - w, y1 - w, h0 + h * 0.3, glass)


def trace(m, points, w, h, mat):
    """A bright line across a screen."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        m.f([m.v(q) for q in ((x0, y0 - w / 2, h), (x1, y1 - w / 2, h), (x1, y1 + w / 2, h), (x0, y0 + w / 2, h))], mat, smooth=False)


def slider(m, x, y0, y1, t, track, cap, w=0.9, h=0.6):
    """A fader: a cap that rides at the share t of its track."""
    patch(m, x - w * 0.2, y0, x + w * 0.2, y1, 0.2, track)
    y = lerp(y0 + 0.4, y1 - 0.4, t)
    key(m, x - w / 2, y - 0.45, x + w / 2, y + 0.45, h, cap)


def knob(m, x, y, r, mat, mark, turn=0.6, h=0.8):
    """A round knob with a pointer."""
    m.lathe([(0, r), (h, r * 0.82), (h, 0)], mat, axis="z", at=(x, y, 0), sides=7, caps=False, flow=1)
    u, v = cos(turn) * r * 0.8, sin(turn) * r * 0.8
    m.f([m.v((x + a * u - b * v * 0.22, y + a * v + b * u * 0.22, h + 0.03)) for a, b in ((0, -1), (1, -1), (1, 1), (0, 1))], mark, smooth=False)


def lever(m, x, y0, y1, up, track, stem, grip):
    """A lever in a slot, thrown up or down."""
    y, k = (y0 + y1) / 2, 0.8 if up else -0.8
    patch(m, x - 0.3, y0, x + 0.3, y1, 0.2, track)
    m.tube([(x, y, 0), (x, y + k * 0.8, 1.0)], 0.17, stem, sides=3, caps=False)
    m.lathe([(0.8, 0.2), (1.05, 0.46), (1.6, 0.36), (1.75, 0)], grip, axis="z", at=(x, y + k, 0), sides=5, caps=False, flow=1)


def meter(m, x0, y0, x1, y1, value, mat, h, part=0.7):
    """A level meter: segments from the bottom up to `value`. mat may be a list of
    colors, the lowest first."""
    n = 5 if isinstance(mat, str) else len(mat)
    d = (y1 - y0) / n
    for i in range(round(value * n)):
        patch(m, x0, y0 + i * d, x1, y0 + (i + part) * d, h, mat if isinstance(mat, str) else mat[i])


def needle(m, x, y, r, turn, h, mat):
    """The pointer of a gauge."""
    u, v = cos(turn) * r, sin(turn) * r
    m.f([m.v(q) for q in ((x - v * 0.14, y + u * 0.14, h), (x + v * 0.14, y - u * 0.14, h), (x + u, y + v, h))], mat, smooth=False)


WARM = dict(yellow=0xE9D61C, amber=0xD2A55A, red=0xCB4A78, blue=0x82CBFF, violet=0x7A62A8, teal=0x38A898)
COOL = dict(yellow=0xC8E05A, amber=0xC8A860, red=0xB0583A, blue=0x9AC4E4, violet=0x8090A8, teal=0x86A0A8)


def hooded_console(p, hues, flip=False):
    """A wide blue hood over a narrower plinth. The slope carries five groups of
    controls above a hand rest, and the lip under it four instruments. The sprites
    that face the other way mirror the groups on the slope and have black doors."""
    k = -1 if flip else 1
    M = surfaces(p, plinth=("black", 0x171B21), shell=("enamel", 0x3C82D4), roof=("steel", 0x72747C), door=("black", 0x27333F),
                 shine=("plastic", 0x82CBFF), panel=("black", 0x121316), rim=("steel", 0x8E98A6), rest=("plastic", 0x8AB4EE),
                 yellow=("plastic", hues["yellow"]), red=("plastic", hues["red"]), blue=("plastic", hues["blue"]), violet=("plastic", hues["violet"]), teal=("plastic", hues["teal"]),
                 lit=("light", hues["yellow"], 0.7), amber=("light", hues["amber"], 0.7), glare=("light", hues["blue"], 0.7), hot=("light", hues["red"], 0.7))
    inks = {"y": M.yellow, "r": M.red, "b": M.blue, "v": M.violet, "t": M.teal}
    m = Mesh(p)
    block(m, (-9.4, -8, 0), (9.4, 8.4, 9.4), M.plinth)
    with on(m, "front", 8):
        for s in (-1, 1):
            plate(m, s * 5.4 - 3.2, 1, s * 5.4 + 3.2, 7.8, 0.3, M.plinth if flip else M.shell)
            patch(m, s * 5.4 - 2.4, 1.8, s * 5.4 + 2.4, 7, 0.35, M.door if flip else M.shine)
        patch(m, -1.6, 1, 1.6, 7.8, 0.05, M.door)
    for side in ("left", "right"):
        with on(m, side, 9.4):
            patch(m, -6.4, 0.8, 6.4, 8.2, 0.05, M.shine)
    side_prism(m, [(-11.8, 8.5), (11.2, 8.5), (11.4, 13.1), (4.2, 19.3), (-5, 20.2), (-11.8, 14)], -11.8, 11.8, M.shell, 0.35)
    # The gray roof lies between the two slopes.
    side_prism(m, [(3.4, 19.2), (3.4, 19.65), (-4.7, 20.45), (-4.7, 20)], -10.9, 10.9, M.roof)
    with on(m, "front", 11.3):
        patch(m, -11, 9.1, 11, 12.7, 0.03, M.panel)
        for x in (-8.1, 2.7, 8.1, -2.7):
            screen(m, x - 1.9, 9.3, x + 1.9, 12.5, M.rim, M.panel, 0.35, 0.45)
        # A meter at each end, a gauge and a pair of tubes between them.
        for x, value in ((-8.1, 0.6), (8.1, 1)):
            for i in range(3):
                meter(m, x - 1.2 + i * 0.9, 9.8, x - 0.6 + i * 0.9, 12, value - 0.2 * (i == 1), M.lit, 0.2)
        m.f([m.v((-2.7 + 1.3 * cos(a), 10.4 + 1.5 * sin(a), 0.18)) for a in (i * pi / 6 for i in range(7))], M.amber, smooth=False)
        needle(m, -2.7, 10.4, 1.5, 2.1, 0.24, M.panel)
        for x, mat in ((2, M.glare), (3.4, M.hot)):
            patch(m, x - 0.3, 9.8, x + 0.3, 12, 0.2, mat)
    with slope(m, (11.4, 13.1), (4.2, 19.3)) as n:
        lo, hi = -n + 2.4, n - 0.7
        plate(m, -10.7, lo, 10.7, hi, 0.2, M.panel)
        for x in (-5.4, 5.4):
            key(m, x - 4.6, -n + 0.5, x + 4.6, lo - 0.3, 0.35, M.rest)
        old, m.xf = m.xf, m.xf @ Matrix.Translation((0, 0, 0.2))
        for x, y, mat, a in ((-9.6, hi - 1.6, M.blue, 0.7), (-7.9, hi - 1.6, M.teal, 2.3), (-9.6, lo + 1.6, M.teal, 1.6), (-7.9, lo + 1.6, M.blue, 0.3)):
            knob(m, k * x, y, 0.72, mat, M.panel, a)
        for x, t in ((-6, 0.75), (-4.8, 0.35), (-3.6, 0.6)):
            slider(m, k * x, lo + 0.5, hi - 0.5, t, M.lit, M.rim)
        keypad(m, k * -0.6 - 2, lo + 0.5, k * -0.6 + 2, hi - 0.5, ["bvb", "tbv", "bbt", "vtb"], inks)
        for i, up in enumerate((True, False, True)):
            lever(m, k * (2.6 + i * 1.5), lo + 0.6, hi - 0.6, up, M.hot, M.rim, M.red)
        keypad(m, k * 8.6 - 1.8, lo + 0.5, k * 8.6 + 1.8, hi - 0.5, ["yyy", "yry", "yyy", "yyy"], inks)
        m.xf = old
    done(m)


def twin_console(p, a, b):
    """Two instrument bays on a cabinet of four drawers."""
    grid = a == "pads"
    M = surfaces(p, body=("enamel", 0xC7CBC7), side=("enamel", 0xB8B03C), inset=("enamel", 0x8A968E), panel=("black", 0x121316), rim=("steel", 0x9ABEA6),
                 red=("light", 0xCB2A1C, 0.7), yellow=("light", 0xE7CF5D, 0.7), blue=("light", 0x309EFF, 0.7), pale=("light", 0x9AD8F8, 0.7),
                 redcap=("plastic", 0xCB2A1C), **(dict(pink=("plastic", 0xD8489C), rose=("plastic", 0xE87AB0), violet=("plastic", 0x6A88D8), orange=("plastic", 0xF0A050)) if grid else {}),
                 **(dict(well=("enamel", 0x7A2018), post=("plastic", 0xA08070)) if b == "hatch" else dict(glass=("lens", 0xC8D0D4))),
                 **(dict(yellowcap=("plastic", 0xE7CF5D)) if a in ("traces", "meters") else {}))
    m = Mesh(p)
    block(m, (-10.9, -4, 0), (10.9, 5.6, 14.1), M.body)
    for s in (-1, 1):
        side_prism(m, [(-5.8, 0), (4.6, 0), (5.8, 2), (5.8, 14.4), (-5.4, 21.9), (-5.8, 21.6)], s * 10.8, s * 11.8, M.side)
    side_prism(m, [(-5.6, 14.1), (5.7, 14.1), (5.7, 14.5), (-5.4, 21.7), (-5.6, 21.7)], -10.9, 10.9, M.body)
    with on(m, "front", 4):
        for s in (-1, 1):
            for y0, y1 in ((0.9, 6.4), (7.2, 13.2)):
                plate(m, s * 5.5 - 5, y0, s * 5.5 + 5, y1, 1.3, M.body)
                patch(m, s * 5.5 - 3.6, y0 + 1.2, s * 5.5 + 3.6, y1 - 1.2, 1.36, M.inset)

    def pads():
        # A keypad over a window with a red bar readout and its two rockers.
        keypad(m, -4.5, -1.6, 4.5, 5.2, ["rpvprp", "pvrpop", "vrpovr", "prorpv"], {"p": M.pink, "r": M.rose, "v": M.violet, "o": M.orange}, 0.45)
        screen(m, -4.6, -5.3, 1.8, -2, M.rim, M.panel, 0.35, 0.4, 0.1)
        for i, y in enumerate((4, 5, 4, 3, 5, 2)):
            patch(m, -4 + i * 0.92, -4.7, -3.4 + i * 0.92, -4.8 + y * 0.45, 0.3, M.red)
        for x in (2.7, 4.1):
            key(m, x - 0.55, -5.1, x + 0.55, -2.2, 0.55, M.redcap)

    def meters():
        # Two red level meters, a small blue screen, lamps, a readout and a slide.
        for x, v in ((-4.2, 1), (-2.8, 0.6)):
            meter(m, x - 0.45, -5, x + 0.45, 5.2, v, M.red, 0.2)
        screen(m, -1.4, 1.2, 3.2, 5.4, M.rim, M.blue, 0.4, 0.45, 0.1)
        for x0, y0, x1, y1 in ((-0.2, 2.2, 0.6, 4.4), (0.6, 2.2, 2.2, 3)):
            patch(m, x0, y0, x1, y1, 0.32, M.yellow)
        for x, up in ((-1, True), (0.6, False), (2.2, True)):
            lever(m, x, -2.4, 0.6, up, M.yellow, M.rim, M.yellowcap)
        slider(m, 4.2, -2.2, 5, 0.65, M.red, M.yellowcap)
        screen(m, -1.6, -5.4, 4.7, -2.8, M.rim, M.pale, 0.35, 0.4, 0.1)
        for i in range(4):
            key(m, 0.9 + i * 0.85, -4.9, 1.6 + i * 0.85, -3.3, 0.4, M.redcap)

    def bars():
        # Six level meters, blue at the foot and red at the top, over their faders.
        ink = [M.blue, M.pale, M.yellow, M.yellow, M.red, M.red]
        for i, v in enumerate((0.84, 1, 0.67, 1, 0.84, 0.5)):
            x = -4 + i * 1.6
            meter(m, x - 0.5, -1.6, x + 0.5, 5.4, v, ink, 0.2, 0.74)
            slider(m, x, -5.4, -2, (0.7, 0.3, 0.9, 0.5, 0.2, 0.6)[i], M.blue, M.rim if i % 2 else M.redcap)

    def traces():
        # A screen with two waves over a row of faders.
        screen(m, -4.7, -0.2, 4.7, 5.6, M.rim, M.panel, 0.45, 0.5, 0.1)
        wave = [(-4.1 + i * 0.82, 1.4 + y) for i, y in enumerate((0.2, 0.5, 2.6, 0.3, 1.6, 0.1, 2.9, 0.6, 1.2, 0.3, 0.4))]
        trace(m, wave, 0.32, 0.32, M.blue)
        trace(m, [(x, 4.6 - (y - 1.4) * 0.35) for x, y in wave], 0.22, 0.34, M.pale)
        for i, t in enumerate((0.3, 0.7, 0.5, 0.9, 0.2)):
            slider(m, -4 + i * 2, -5.3, -0.9, t, M.yellow, M.redcap if i % 2 else M.yellowcap, 1.1)

    def bezel():
        """The square frame round the dish or the dial."""
        plate(m, -4.6, -4.6, 4.6, 5.2, 0.45, M.body)
        m.xf = m.xf @ Matrix.Translation((0, 0.3, 0.45))

    def lamps(x, y):
        """Pairs of lamps at the four sides of a dial."""
        for sx, sy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            for k, mat in ((-0.5, M.yellow), (0.5, M.red)):
                u, v = sx * x + (k if sx == 0 else 0), sy * y + (k if sy == 0 else 0)
                key(m, u - 0.4, v - 0.4, u + 0.4, v + 0.4, 0.35, mat)

    def globe():
        bezel()
        m.lathe([(0, 4.1), (0.6, 3.9), (0.7, 3.3), (0.3, 3.2), (0.4, 3.1, M.glass), (1.6, 2.5, M.glass), (2.4, 1.2, M.glass), (2.6, 0)], M.rim, axis="z", sides=12, caps=False, flow=1)

    def oval():
        bezel()
        dial(m, 0, 0, 2.7, M.rim, M.panel, 0.6, 12)
        # The cross of bright marks on its face.
        for x, y, mat in ((-1.1, 0.5, M.red), (0.3, 0.5, M.yellow), (-1.1, -1.1, M.yellow), (0.3, -1.1, M.red)):
            patch(m, x, y, x + 0.8, y + 0.7, 0.4, mat)
        needle(m, 0, 0, 1.8, 0.8, 0.5, M.pale)
        lamps(3.7, 3.9)

    def hatch(n):
        # An open bay: a rust-red well split by a post, under a raised box.
        lit = a == "meters"
        patch(m, -4.9, -n + 0.9, 4.9, n - 0.7, 0.12, M.well)
        block(m, (-0.5, -n + 0.9, 0), (0.5, -0.8, 1.6), M.post)
        for x, y, up in ((-3.6, -3.4, True), (-2, -3.4, False)):
            lever(m, x, y - 1.7, y + 1.7, up, M.panel, M.rim, M.redcap)
        for i in range(6):
            key(m, 1.2 + i % 3 * 1.2, -5 + i // 3 * 1.9, 2.2 + i % 3 * 1.2, -3.6 + i // 3 * 1.9, 0.5, M.redcap if (i + i // 3) % 2 else (M.yellowcap if lit else M.orange))
        m.prism([(-1, 0), (n - 0.7, 0), (n - 0.7, 2.6), (-1, 3.6)], -5, 5, M.body, axis="x", bevel=0)
        m.xf = m.xf @ Matrix.Translation((0, n * 0.4, 3.12)) @ Matrix.Rotation(math.atan2(1, n + 0.3), 4, "X").inverted()
        if lit:
            screen(m, -2.5, -1.3, 2.5, 1.3, M.panel, M.panel, 0.4, 0.45)
            for i in range(4):
                patch(m, -1.7 + i * 0.9, -0.6, -1 + i * 0.9, 0.6, 0.25, M.red if i in (1, 3) else M.yellow)
            lamps(3.7, 2.2)
        else:
            dial(m, 0, 0, 3.0, M.rim, M.inset, 0.5, 12, (1.15, 0.72))
            m.f([m.v((1.7 * cos(i * TAU / 8), 1.0 * sin(i * TAU / 8), 0.4)) for i in range(8)], M.rim, smooth=False)
            for x in (-4.3, 4.3):
                knob(m, x, -1.6, 0.45, M.inset, M.panel, 1.2, 0.5)

    bays = dict(pads=pads, meters=meters, bars=bars, traces=traces, globe=globe, oval=oval)
    with slope(m, (5.7, 14.5), (-5.4, 21.7)) as n:
        for name, x in ((a, -5.4), (b, 5.4)):
            old, m.xf = m.xf, m.xf @ Matrix.Translation((x, 0, 0))
            if name == "hatch":
                hatch(n)
            else:
                patch(m, -4.9, -n + 0.9, 4.9, n - 0.7, 0.1, M.inset if name in ("globe", "oval") else M.panel)
                bays[name]()
            m.xf = old
    done(m)


def grain(dark):
    """Straight wood grain that runs up the boards."""
    def paint(n, c, r):
        s = n.ramp(n.noise(1.0, 3, n.scaled((1.3, 1.3, 0.07)), 0.5), 0.3, 0.7)
        return n.mix(n.math("MULTIPLY", s, 0.45), c, rgb(dark)), r, None
    return paint


def kiosk():
    """A wooden stand with a tilted screen and a row of keys."""
    p = "wooden-kiosk"
    M = surfaces(p, screen=("lens", 0x4A6076), text=("light", 0x8AA6C0, 0.5), pane=("lens", 0x7A86A0), lit=("light", 0xE8EEF4, 0.6),
                 red=("plastic", 0xB8402A), orange=("plastic", 0xD87A30), white=("plastic", 0xECE8DC), frame=("black", 0x3C4A44))
    wood = f"{p}.wood.paint"
    material(wood, 0x966A54, 0.6, 0.0, custom=grain(0x7A5040), bevel=0.14)
    m = Mesh(p)
    side_prism(m, [(-8.2, 0), (8.2, 0), (8.2, 10.4), (-2.4, 20.6), (-3.2, 21.1), (-8.2, 21.1)], -5.8, 5.8, wood, 0.25)
    with slope(m, (8.2, 10.4), (-2.4, 20.6)) as n:
        for x0, y0, x1, y1 in ((-5.4, -n + 0.4, -4.5, n - 0.4), (4.5, -n + 0.4, 5.4, n - 0.4), (-4.5, n - 1.2, 4.5, n - 0.4), (-4.5, -n + 0.4, 4.5, -n + 1.1)):
            plate(m, x0, y0, x1, y1, 0.5, wood)
        screen(m, -4.5, -n + 3.6, 4.5, n - 1.2, M.frame, M.screen, 0.45, 0.45, 0.05)
        # Three panes, a picture and lines of text.
        for x0, y0, x1, y1 in ((-3.8, 3.2, 3.8, 5), (0.4, -1.6, 3.8, 2.6)):
            patch(m, x0, y0, x1, y1, 0.24, M.pane)
        for x0, y0, x1, y1, mat in ((0.6, 3.7, 2.6, 4.4, M.lit), (-3.4, 3.8, -0.6, 4.2, M.text), (-3.8, -1.6, -2.4, 2.6, M.lit), (0.9, 1.4, 3.3, 1.9, M.text),
                                    (0.9, 0.2, 2.6, 0.7, M.text), (0.9, -1, 3, -0.5, M.lit), (-1.8, 1.4, -0.2, 1.9, M.text), (-1.8, 0.2, -0.8, 0.7, M.text)):
            patch(m, x0, y0, x1, y1, 0.3, mat)
        # The keys stand on a ledge that juts out under the screen.
        m.prism([(-n - 0.2, 0), (-n + 3.4, 0), (-n + 3.4, 0.5), (-n - 0.2, 1.3)], -5, 5, wood, axis="x", bevel=0)
        m.xf = m.xf @ Matrix.Translation((0, 0, 0.55)) @ Matrix.Rotation(-math.atan2(0.8, 3.6), 4, "X")
        keypad(m, -4.7, -n, 4.7, -n + 3.1, ["wowrwo", "owrwow"], {"o": M.orange, "w": M.white, "r": M.red}, 0.6, 0.78)
    done(m)


def booth(p, flip):
    """A booth of orange panels round a blue counter with two domes, and a
    screen that hangs over the back."""
    M = surfaces(p, orange=("enamel", 0xBA6128), blue=("enamel", 0x5F88B0), panel=("enamel", 0x8AAEDB), shade=("enamel", 0x3C4A5C), board=("steel", 0x7A9484),
                 lamp=("light", 0xE8E4D8, 0.7), screen=("lens", 0x82201C), rim=("steel", 0xA2AEAE), dome=("chrome", 0xA8B8C4))
    k = -1 if flip else 1
    m = Mesh(p)

    def wall(a, y0, z0, b, y1, z1, mat, under=False):
        lo, hi = sorted((k * a, k * b))
        block(m, (lo, -y1, z0), (hi, -y0, z1), mat, under)
    wall(-10.2, -7, 0, 10.2, 6.6, 10.4, M.blue)
    side_prism(m, [(-7.8, 0), (7.8, 0), (7.8, 10.1), (4.6, 13.4), (-7.8, 13.4)], k * -11.8, k * -9.4, M.orange)
    wall(-11.8, -7.8, 13.4, -3.4, 0.6, 20.2, M.orange, True)
    wall(-11.2, 0.5, 13.7, -4, 1, 19.3, M.shade, True)
    side_prism(m, [(-7.8, 0), (7.8, 0), (7.8, 10.8), (5.2, 16.3), (-7.8, 17)], k * 9.4, k * 11.8, M.orange)
    wall(-9.5, -7.7, 0, 9.5, -6.4, 16.3, M.orange)
    wall(-9.4, -6.5, 10.3, 9.4, -6, 15.7, M.blue)
    side_prism(m, [(4, 10.4), (7.9, 10.4), (7.9, 11.4), (4.6, 14.3), (4, 14.3)], k * -11.5, k * -8.2, M.lamp)
    with on(m, "front", 6.6):
        def face(a, y0, b, y1, h, mat):
            lo, hi = sorted((k * a, k * b))
            plate(m, lo, y0, hi, y1, h, mat)
        face(-9.4, 0.8, 9.4, 9.8, 0.4, M.panel)
        for i in range(3):
            face(-8.4 + i * 2.4, 1.6, -7 + i * 2.4, 9, 0.6, M.blue)
        face(1.2, 2.6, 8.4, 8.2, 0.7, M.orange)
        lo, hi = sorted((k * 1.8, k * 7.8))
        patch(m, lo, 3.2, hi, 7.6, 0.8, M.screen)
    for x, y, r in ((2.4, 2.6, 2.6), (1.6, -2.6, 1.9)):
        m.lathe([(10.4, r * 1.25), (11, r * 1.25), (11.2, r, M.dome), (13.2, r * 0.8, M.dome), (14.4, r * 0.4, M.dome), (14.7, 0)], M.rim, axis="z", at=(k * x, y, 0), sides=12, caps=False, flow=1)
    wall(4.8, -7.4, 16.2, 6.2, -6.2, 23.4, M.shade)
    side_prism(m, [(-7.6, 23.4), (-6.8, 24.3), (3, 21), (2.6, 20), (-6.4, 22.8)], k * -1.6, k * 9.6, M.shade, 0.12)
    with slope(m, (3, 21), (-6.8, 24.3)) as n:
        lo, hi = sorted((k * -1, k * 9))
        patch(m, lo, -n + 0.7, hi, n - 0.7, 0.06, M.board)
    done(m)


def lab_colors(p, **more):
    return surfaces(p, white=("enamel", 0xD2D4D4), blue=("enamel", 0x5478C4), dark=("black", 0x1C2022), pink=("plastic", 0xD84A98), rose=("plastic", 0xE880BC), sky=("plastic", 0x4C8CE0), teal=("plastic", 0x36A898),
                    glare=("light", 0xD84A98, 0.7), rim=("steel", 0xA0A8AC), **more)


def monitor_desk():
    """A white bench with an open blue knee space, a keypad and a small monitor."""
    p = "lab-monitor-desk"
    M = lab_colors(p, wave=("light", 0x48C0D8, 0.7))
    keys = {"m": M.pink, "r": M.rose, "b": M.sky, "t": M.teal}
    m = Mesh(p)
    m.box((-9.8, -9.6, 12.4), (9.8, 9.6, 14.2), M.white, 0.25)
    block(m, (-9.8, -9.6, 0), (9.8, 9.6, 1.3), M.white)
    block(m, (-9.8, 8.4, 1.3), (9.8, 9.6, 12.4), M.white)
    block(m, (-9.8, -9.6, 1.3), (-8.6, 8.4, 12.4), M.white)
    block(m, (8.4, -9.6, 1.3), (9.8, 8.4, 12.4), M.white)
    with on(m, "front", -8.4):
        patch(m, -8.6, 1.3, 8.4, 12.4, 0.05, M.blue)
    m.f([m.v(q) for q in ((-8.6, -9.4, 1.36), (8.4, -9.4, 1.36), (8.4, 8.4, 1.36), (-8.6, 8.4, 1.36))], M.blue, smooth=False)
    # The computer under the bench: two teal screens and a row of switches.
    with on(m, "front", -8.4):
        for x in (-7.6, -3.4):
            screen(m, x, 5, x + 3.8, 11, M.rim, M.wave, 0.35, 0.5, 0.05)
            patch(m, x + 0.8, 6.4, x + 1.6, 9.6, 0.24, M.dark)
        keypad(m, -7.6, 2.4, 0.4, 4.4, ["tbtbtb"], keys, 0.4)
    with on(m, "left", 9.8):
        for x0, x1 in ((-8.4, -0.5), (0.5, 8.4)):
            patch(m, x0, 1.8, x1, 11.8, 0.06, M.dark)
    side_prism(m, [(2, 14.1), (9, 14.1), (9, 14.9), (2, 16.7)], -8, 1.6, M.white, 0.15)
    with slope(m, (9, 14.9), (2, 16.7)) as n:
        patch(m, -7.4, -n + 0.7, 1, n - 0.7, 0.08, M.dark)
        keypad(m, -7.2, -n + 0.9, 0.8, n - 0.9, ["mrmrm", "rmrmb", "mrbtb", "mbtbt"], keys)
    block(m, (2.6, 3.4, 14.1), (7, 6.4, 15.4), M.white)
    side_prism(m, [(-6, 15.1), (-3.2, 15.1), (-4.4, 22.9), (-6.4, 22.9)], -0.4, 9.2, M.white, 0.25)
    with slope(m, (-3.2, 15.1), (-4.4, 22.9)) as n:
        # A wide screen of two charts, and a narrow one beside it.
        for x0, x1 in ((0.2, 6.2), (6.4, 8.8)):
            screen(m, x0, -n + 0.6, x1, n - 0.5, M.rim, M.dark, 0.35, 0.4)
        for i, row in enumerate(("34254 ", "23453 ")):
            for j, c in enumerate(row[:5]):
                y = -n + 1.2 + (1 - i) * 3.2
                patch(m, 0.8 + j * 1.0, y, 1.5 + j * 1.0, y + int(c) * 0.52, 0.2, M.glare)
        meter(m, 7, -n + 1.2, 7.5, n - 1.1, 0.8, M.glare, 0.2)
        meter(m, 7.8, -n + 1.2, 8.3, n - 1.1, 0.6, M.glare, 0.2)
        for x in (1.2, 2.6):
            knob(m, x, -n - 0.1, 0.4, M.rim, M.dark, 1.9, 0.5)
    done(m)


def flask_desk():
    """A side cabinet with a flask on it, and a keypad on a shelf that sticks out."""
    p = "lab-flask-desk"
    M = lab_colors(p, top=("plastic", 0x4A3230), flask=("plastic", 0xDCE0E2), tray=("plastic", 0x9A5A30), lamp=("light", 0xE03018, 0.8))
    m = Mesh(p)
    block(m, (-1, -7.6, 0), (11.6, 7.6, 12.4), M.white)
    m.box((-1.2, -7.8, 12.4), (11.8, 7.8, 14), M.white, 0.25)
    m.f([m.v(q) for q in ((-0.4, -7, 14.06), (11, -7, 14.06), (11, 7, 14.06), (-0.4, 7, 14.06))], M.top, smooth=False)
    block(m, (-11.6, -7.4, 0), (-1, 7.8, 1.2), M.white)
    block(m, (-11.6, 6.6, 1.2), (-1, 7.8, 12.4), M.white)
    m.f([m.v(q) for q in ((-11, -6.8, 1.26), (-1, -6.8, 1.26), (-1, 6.6, 1.26), (-11, 6.6, 1.26))], M.blue, smooth=False)
    with on(m, "front", -6.6):
        patch(m, -11, 1.2, -1, 12.4, 0.05, M.blue)
    with on(m, "front", 7.6):
        plate(m, 0.4, 1.2, 10.4, 11.4, 0.3, M.white)
    with on(m, "left", 11.6):
        patch(m, -6.6, 1.3, 6.6, 11.4, 0.06, M.dark)
    side_prism(m, [(-7.8, 12.4), (7.8, 12.4), (7.8, 13.4), (-4, 16.3), (-7.8, 16.3)], -11.8, -1.4, M.white, 0.2)
    with slope(m, (7.8, 13.4), (-4, 16.3)) as n:
        patch(m, -11, -n + 1.2, -2.2, n - 4, 0.08, M.dark)
        keypad(m, -10.7, -n + 1.5, -5, n - 4.3, ["mrmr", "rmrm", "btrb", "tbtb", "btbt"], {"m": M.pink, "r": M.rose, "b": M.sky, "t": M.teal})
        for i, t in enumerate((0.7, 0.25)):
            slider(m, -4 + i * 1.3, -n + 1.6, n - 4.4, t, M.rim, M.white, 1)
        # A rack of slides with one lamp lit, and card slots under it.
        screen(m, -10.6, n - 2.9, -2.4, n - 0.7, M.rim, M.tray, 0.35, 0.4)
        for i in range(5):
            block(m, (-9.9 + i * 1.35, n - 2.4, 0.1), (-9.1 + i * 1.35, n - 1.2, 0.8), M.lamp if i == 3 else M.flask)
        for x in (-10.4, -7.6, -4.8):
            patch(m, x, n - 3.7, x + 2.2, n - 3.3, 0.1, M.dark)
    m.lathe([(14, 3.4), (14.7, 3.5), (17, 2.8), (20.6, 1.3), (23.5, 1.1), (24, 1.4), (24, 0)], M.flask, axis="z", at=(4, 0.6, 0), sides=14, caps=False, flow=1)
    done(m)


def wraparound(p, part=None):
    """A control desk in three facets round its operator. One map repeats the
    middle tile, so `part` (-1, 0, 1) makes one tile of the desk with its cut
    ends closed; without it the desk is whole. The desk stands 12 units behind
    the middle of its tiles, with its open side to the front."""
    pale = part is not None
    M = surfaces(p, case=("enamel", 0xB6B6B6 if pale else 0xA6A6A6), face=("enamel", 0x8A968E if pale else 0x8A9AA2), roof=("enamel", 0x8E8E8E if pale else 0x787878),
                 rust=("enamel", 0xBA6128), panel=("black", 0x17181A), plate=("steel", 0x9ABEA6 if pale else 0x8A9AA2), red=("light", 0xCB2A1C, 0.7),
                 yellow=("light", 0xE7CF5D, 0.7), blue=("light", 0x309EFF, 0.7), white=("light", 0xE8E8E8, 0.6), rim=("steel", 0x8A8E92),
                 redcap=("plastic", 0xCB2A1C), yellowcap=("plastic", 0xE8CE30), orangecap=("plastic", 0xCC7A28), bluecap=("plastic", 0x3C82E0), cap=("plastic", 0xE4E4E0))
    path = [((-23.6, 11.4), (0.707, 0.707)), ((-12.2, 0.6), (0.414, 1)), ((12.2, 0.6), (-0.414, 1)), ((23.6, 11.4), (-0.707, 0.707))]
    lo, hi = (-99, 99) if part is None else (24 * part - 12, 24 * part + 12)
    m = Mesh(p)

    def cut(poly, limit, sign):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = sign * (a[0] - limit), sign * (b[0] - limit)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append(tuple(lerp(u, v, t) for u, v in zip(a, b)))
        return out

    def put(poly, mat):
        """poly in map axes (x, y to the front, z), ordered to face outward here."""
        kept = cut(cut(list(poly), lo, 1), hi, -1)
        kept = [q for i, q in enumerate(kept) if math.dist(q, kept[i - 1]) > 1e-5]
        if len(kept) > 2:
            m.f([m.v((x - 24 * (part or 0), 11.6 - y, z)) for x, y, z in kept], mat, smooth=False)

    def at(i, d, z):
        (x, y), (a, b) = path[i]
        return x + a * d, y + b * d, z

    def section(x, line):
        """The slice of a swept shape at one x, for closing a cut."""
        rings = [[at(i, d, z) for d, z in line] for i in range(4)]
        out = []
        for j in range(len(line)):
            for a, b in zip(rings, rings[1:]):
                p0, p1 = a[j], b[j]
                if p0[0] <= x <= p1[0]:
                    t = (x - p0[0]) / (p1[0] - p0[0])
                    out.append(tuple(lerp(u, v, t) for u, v in zip(p0, p1)))
                    break
        return out

    def sweep(line, mats):
        """line runs clockwise seen from the desk's left end: (depth, height)."""
        mats = [mats] * len(line) if isinstance(mats, str) else mats
        rings = [[at(i, d, z) for d, z in line] for i in range(4)]
        for a, b in zip(rings, rings[1:]):
            for j in range(len(line)):
                k = (j + 1) % len(line)
                put((a[j], b[j], b[k], a[k]), mats[j])
        put(rings[0], M.case)
        put(rings[-1][::-1], M.case)
        if part is not None:
            for x, turn in ((lo, 1), (hi, -1)):
                if abs(x) < 23:
                    s = section(x, line)
                    if len(s) == len(line):
                        m.f([m.v((q[0] - 24 * part, 11.6 - q[1], q[2])) for q in s[::turn]], M.case, smooth=False)

    C = M.case
    # One outline: kick plate, knee space, key shelf, screens and roof.
    sweep([(0, 0), (9.6, 0), (9.6, 1.6), (5, 3.6), (2.4, 8.2), (2.4, 10.1), (11.4, 10.8), (11.8, 12.1), (11.4, 13.4), (6.4, 15.2), (6.4, 17.6),
           (4.4, 24.5), (3, 26.8), (0, 26.8)],
          [M.plate, M.plate, M.plate, M.plate, C, C, M.rust, M.rust, M.panel, C, M.face, M.roof, M.roof, C])

    def spot(i, low, high):
        """Places on facet i: u runs along it, t up the slope, h out of it."""
        (d, z), (D, Z) = low, high
        n = math.hypot(D - d, Z - z)

        def at_(u, t, h):
            e, w = d + (D - d) * t + h * (Z - z) / n, z + (Z - z) * t + h * (d - D) / n
            return tuple(lerp(q, r, u) for q, r in zip(at(i, e, w), at(i + 1, e, w)))
        return at_

    def cell(P, u, t, U, T, mat, h=0.12):
        """A flat light."""
        put((P(u, t, h), P(U, t, h), P(U, T, h), P(u, T, h)), mat)

    def cap(P, u, t, U, T, mat, h=0.6):
        """A keycap or a fader."""
        e, f = (U - u) * 0.14, (T - t) * 0.14
        low = [P(*q, 0) for q in ((u, t), (U, t), (U, T), (u, T))]
        top = [P(*q, h) for q in ((u + e, t + f), (U - e, t + f), (U - e, T - f), (u + e, T - f))]
        put(top, mat)
        for a in range(4):
            b = (a + 1) % 4
            put((low[a], low[b], top[b], top[a]), mat)

    def window(P, u, t, U, T, h=0.45):
        """A black screen in a raised steel frame."""
        e, f = (U - u) * 0.05, (T - t) * 0.09
        rings = [[P(*q) for q in ((u + k * e, t + k * f, g), (U - k * e, t + k * f, g), (U - k * e, T - k * f, g), (u + k * e, T - k * f, g))]
                 for k, g in ((0, 0), (0, h), (1, h), (1, 0.15))]
        for a, b in zip(rings, rings[1:]):
            for q in range(4):
                put((a[q], a[(q + 1) % 4], b[(q + 1) % 4], b[q]), M.rim)
        put(rings[3], M.panel)

    shelf, face = ((11.4, 13.4), (6.4, 15.2)), ((6.4, 17.6), (4.4, 24.5))
    # Facet 0: a fader on a two-tone track for each channel, under a red readout.
    P = spot(0, *shelf)
    for j in range(7):
        u, t = (j + 0.5) / 7, (0.3, 0.6, 0.45, 0.75, 0.2, 0.55, 0.35)[j]
        for y0, y1, mat in ((0.1, 0.5, (M.red, M.blue)[j % 2]), (0.5, 0.92, (M.yellow, M.white)[j % 2])):
            cell(P, u - 0.022, y0, u + 0.022, y1, mat)
        cap(P, u - 0.05, t - 0.1, u + 0.05, t + 0.1, M.cap, 0.8)
    P = spot(0, *face)
    for u, U in ((0.06, 0.48), (0.54, 0.94)):
        window(P, u, 0.12, U, 0.88)
        for t, row in ((0.28, "110111"), (0.56, "111011")):
            w = (U - u - 0.1) / 6
            for j, c in enumerate(row):
                if c == "1":
                    cell(P, u + 0.05 + (j + 0.1) * w, t, u + 0.05 + (j + 0.9) * w, t + 0.17, M.red, 0.22)
    # Facet 1: three rows of keys that end in a blue one, a blue level screen, a
    # yellow one, and two dials with their switches between them.
    P = spot(1, *shelf)
    for r in range(3):
        for j in range(11):
            mat = M.bluecap if j == 10 else (M.redcap, M.yellowcap, M.redcap, M.orangecap)[(j + r * 3) % 4]
            cap(P, (j + 0.14) / 11, 0.07 + r * 0.31, (j + 0.86) / 11, 0.3 + r * 0.31, mat)
    P = spot(1, *face)
    for u, U, mat, bars in ((0.04, 0.34, M.blue, (0.9, 0.45, 0.8, 0.6)), (0.66, 0.96, M.yellow, (0.8, 0.8, 0.95, 0.5))):
        window(P, u, 0.12, U, 0.88)
        for j, v in enumerate(bars):
            x = u + 0.035 + j * 0.061
            cell(P, x, 0.24, x + 0.036, 0.24 + 0.54 * v, mat, 0.22)
    for u in (0.43, 0.57):
        ring = [(u + 0.055 * cos(a), 0.66 + 0.19 * sin(a)) for a in (i * TAU / 10 for i in range(10))]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            put((P(*a, 0), P(*b, 0), P(*b, 0.5), P(*a, 0.5)), M.rim)
        put([P(*q, 0.5) for q in ring], M.panel)
        put((P(u - 0.007, 0.64, 0.56), P(u + 0.007, 0.64, 0.56), P(u + 0.03, 0.8, 0.56), P(u + 0.02, 0.81, 0.56)), M.white)
        for k in (-0.03, 0.03):
            cap(P, u + k - 0.016, 0.16, u + k + 0.016, 0.38, M.redcap if k < 0 else M.yellowcap, 0.8)
    # Facet 2: rows of paired keys under a yellow readout.
    P = spot(2, *shelf)
    for r in range(3):
        for j in range(6):
            cap(P, (j + 0.14) / 6, 0.07 + r * 0.31, (j + 0.86) / 6, 0.3 + r * 0.31, M.yellowcap if (j + r) % 2 else M.orangecap)
    P = spot(2, *face)
    for u, U in ((0.06, 0.48), (0.54, 0.94)):
        window(P, u, 0.12, U, 0.88)
        for j in range(3):
            for t in (0.26, 0.44, 0.62):
                if (j, t) != (1, 0.62):
                    x = u + 0.05 + j * 0.115
                    cell(P, x, t, x + 0.08, t + 0.12, M.yellow, 0.22)
    # The rust drawers under the shelf, split by gray posts.
    for i in range(3):
        for P in (spot(i, (11.4, 10.8), (11.8, 12.1)), spot(i, (11.8, 12.1), (11.4, 13.4))):
            for u in ((0.02, 0.5, 0.98) if i != 1 else (0.02, 0.26, 0.5, 0.74, 0.98)):
                cell(P, u - 0.012, 0, u + 0.012, 1, C, 0.1)
    done(m, size=1024 if part is None else 512)


HIDDEN = "back and far side"
MODELS = {
    "hooded-console": (partial(hooded_console, "hooded-console", WARM), prop(["03F165", "33F6"], HIDDEN)),
    "hooded-console-mirrored": (partial(hooded_console, "hooded-console-mirrored", WARM, True), prop(["03F164", "05F78", "33F5"], HIDDEN)),
    "hooded-console-cool": (partial(hooded_console, "hooded-console-cool", COOL), prop(["11F199"], HIDDEN)),
    "hooded-console-cool-mirrored": (partial(hooded_console, "hooded-console-cool-mirrored", COOL, True), prop(["11F198"], HIDDEN)),
    "twin-bay-console-hatch": (partial(twin_console, "twin-bay-console-hatch", "pads", "hatch"), prop(["11F202", "11F203"], HIDDEN)),
    "twin-bay-console-globe": (partial(twin_console, "twin-bay-console-globe", "pads", "globe"), prop(["11F204", "11F205"], HIDDEN)),
    "twin-bay-console-meters": (partial(twin_console, "twin-bay-console-meters", "meters", "hatch"), prop(["11F213", "11F214", "33F7", "33F8"], HIDDEN)),
    "twin-bay-console-traces": (partial(twin_console, "twin-bay-console-traces", "traces", "oval"), prop(["11F215", "33F9"], HIDDEN)),
    "twin-bay-console-bars": (partial(twin_console, "twin-bay-console-bars", "bars", "globe"), prop(["11F216", "33F10"], HIDDEN)),
    "wooden-kiosk": (kiosk, prop(["02F134", "02F135", "03F148"], HIDDEN)),
    "orange-control-booth": (partial(booth, "orange-control-booth", False), prop(["02F205", "05F68"], HIDDEN)),
    "orange-control-booth-mirrored": (partial(booth, "orange-control-booth-mirrored", True), prop(["02F206", "03F136"], HIDDEN)),
    "lab-monitor-desk": (monitor_desk, prop(["03F166"], HIDDEN)),
    "lab-flask-desk": (flask_desk, prop(["03F167", "04F206", "05F65"], HIDDEN)),
    "wraparound-control-desk": (partial(wraparound, "wraparound-control-desk"), prop(["19F9", "19F10", "19F11"], "back")),
    "wraparound-control-desk-left": (partial(wraparound, "wraparound-control-desk-left", -1), prop(["20F11"], "back")),
    "wraparound-control-desk-middle": (partial(wraparound, "wraparound-control-desk-middle", 0), prop(["20F9"], "back")),
    "wraparound-control-desk-right": (partial(wraparound, "wraparound-control-desk-right", 1), prop(["20F10"], "back")),
}
