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


BANKS = {
    "warm": (["ybkrrbyk", "bykryrkb", "rbkrybky"], "oyboyb"),
    "cool": (["cyokycyk", "ykocykcy", "cokyycko"], "ybcyby"),
}


def hooded_console(p, bank):
    """A wide blue hood with a bank of lights over a narrower plinth."""
    M = surfaces(p, plinth=("black", 0x171B21), shell=("enamel", 0x3C82D4), roof=("steel", 0x72747C), door=("black", 0x27333F),
                 shine=("plastic", 0x82CBFF), panel=("black", 0x16181C), yellow=("light", 0xE7C845, 0.7), red=("light", 0xD84A50, 0.7),
                 blue=("light", 0x5AC0E8, 0.7), pale=("light", 0x9AD8F8, 0.7), orange=("light", 0xF0A050, 0.7))
    inks = {"y": M.yellow, "r": M.red, "b": M.blue, "c": M.pale, "o": M.orange, "k": M.door}
    upper, lower = BANKS[bank]
    m = Mesh(p)
    block(m, (-9.4, -8, 0), (9.4, 8.4, 9.4), M.plinth)
    with on(m, "front", 8):
        for s in (-1, 1):
            plate(m, s * 5.2 - 3, 1, s * 5.2 + 3, 7.6, 0.3, M.door)
    for side in ("left", "right"):
        with on(m, side, 9.4):
            patch(m, -6.4, 0.8, 6.4, 8.2, 0.05, M.shine)
    side_prism(m, [(-11.8, 8.5), (11.2, 8.5), (11.4, 13.1), (4.2, 19.3), (-5, 20.2), (-11.8, 14)], -11.8, 11.8, M.shell, 0.35)
    # The gray roof lies between the two slopes.
    side_prism(m, [(3.4, 19.2), (3.4, 19.65), (-4.7, 20.45), (-4.7, 20)], -10.9, 10.9, M.roof)
    with on(m, "front", 11.3):
        for i, c in enumerate(lower):
            plate(m, -10.4 + i * 3.55, 9.4, -7.6 + i * 3.55, 12.2, 0.25, M.panel)
            patch(m, -10.1 + i * 3.55, 9.7, -7.9 + i * 3.55, 11.9, 0.3, inks[c])
    with slope(m, (11.4, 13.1), (4.2, 19.3)) as n:
        plate(m, -10.6, -n + 0.9, 10.6, n - 0.8, 0.2, M.panel)
        buttons(m, -10, -n + 1.3, 10, n - 1.2, upper, inks, 0.28, 0.66)
    done(m)


def twin_console(p, a, b):
    """Two instrument bays on a cabinet of four drawers."""
    M = surfaces(p, body=("enamel", 0xC7CBC7), side=("enamel", 0xB8B03C), inset=("enamel", 0x8A968E), panel=("black", 0x17181A),
                 pink=("light", 0xD070A8, 0.7), violet=("light", 0x5A68C0, 0.7), red=("light", 0xCB2A1C, 0.7), yellow=("light", 0xE7CF5D, 0.7),
                 blue=("light", 0x309EFF, 0.7), **({"well": ("enamel", 0x7A2018)} if b == "hatch" else {}),
                 **({"rim": ("steel", 0x9ABEA6), "glass": ("lens", 0xC8D0D4)} if b != "none" else {}))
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
        buttons(m, -4.6, -2.2, 4.4, 3.9, ["mpmpm", "pmpmp", "mpmpm", "pmpmp"], {"m": M.pink, "p": M.violet}, 0.2, 0.72)

    def meters():
        buttons(m, -4.7, 0.2, 4.5, 3.9, ["yrbry", "rybyr"], {"y": M.yellow, "r": M.red, "b": M.blue}, 0.2, 0.6)
        patch(m, -4.4, -2.4, 4.2, -0.4, 0.2, M.inset)

    def bars():
        for mat, y in ((M.red, 2.3), (M.red, 0.6), (M.yellow, -1.1), (M.blue, -2.8)):
            patch(m, -4.5, y, 4.3, y + 1.1, 0.2, mat)

    def traces():
        buttons(m, -4.6, -2.6, 4.4, 3.9, ["bbbb ", " bbbb", "yryry", "ryryr"], {"y": M.yellow, "r": M.red, "b": M.blue}, 0.2, 0.6)

    def globe():
        m.lathe([(0, 4.1), (0.6, 3.9), (0.7, 3.4, M.glass), (1.9, 2.6, M.glass), (2.6, 1.3, M.glass), (2.8, 0)], M.rim, axis="z", at=(0, 0.3, 0), sides=12, caps=False, flow=1)

    def oval():
        dial(m, 0, 0.3, 4.3, M.rim, M.glass, 0.6, 14, (1, 0.85))
        for i in range(6):
            patch(m, -2.2 + i % 3 * 1.7, 0.4 if i < 3 else -1.6, -1.2 + i % 3 * 1.7, 1.4 if i < 3 else -0.6, 0.45, M.yellow if i % 2 else M.red)

    bays = dict(pads=pads, meters=meters, bars=bars, traces=traces, globe=globe, oval=oval)
    with slope(m, (5.7, 14.5), (-5.4, 21.7)) as n:
        for name, x in ((a, -5.4), (b, 5.4)):
            old, m.xf = m.xf, m.xf @ Matrix.Translation((x, 0, 0))
            if name == "hatch":
                # An open bay: a rust-red well with a dish on its raised lid.
                patch(m, -4.9, -n + 0.9, 4.9, n - 0.7, 0.12, M.well)
                m.prism([(-1, 0), (n - 0.7, 0), (n - 0.7, 2.6), (-1, 3.6)], -5, 5, M.body, axis="x", bevel=0)
                m.xf = m.xf @ Matrix.Translation((0, n * 0.4, 3.0))
                dial(m, 0, 0, 3.4, M.rim, M.glass, 0.6, 14, (1.1, 0.7))
            else:
                patch(m, -4.9, -n + 0.9, 4.9, n - 0.7, 0.1, M.inset if name == "globe" else M.panel)
                bays[name]()
                if name in ("pads", "meters"):
                    for x0, x1 in ((-4.4, -0.2), (0.6, 4.2)):
                        patch(m, x0, -5.4, x1, -3.2, 0.2, M.red)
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
    M = surfaces(p, screen=("lens", 0x4A6076), text=("light", 0x8AA6C0, 0.5), orange=("light", 0xEF7D34, 0.7), white=("light", 0xE8E8E8, 0.6))
    wood = f"{p}.wood.paint"
    material(wood, 0x966A54, 0.6, 0.0, custom=grain(0x7A5040), bevel=0.14)
    m = Mesh(p)
    side_prism(m, [(-8.2, 0), (8.2, 0), (8.2, 10.4), (-2.4, 20.6), (-3.2, 21.1), (-8.2, 21.1)], -5.8, 5.8, wood, 0.25)
    with slope(m, (8.2, 10.4), (-2.4, 20.6)) as n:
        for x0, y0, x1, y1 in ((-5.4, -n + 0.4, -4.5, n - 0.4), (4.5, -n + 0.4, 5.4, n - 0.4), (-4.5, n - 1.2, 4.5, n - 0.4), (-4.5, -n + 0.4, 4.5, -n + 1.1)):
            plate(m, x0, y0, x1, y1, 0.5, wood)
        patch(m, -4.5, -n + 3.4, 4.5, n - 1.2, 0.12, M.screen)
        for y, x in ((3.6, 2.6), (1.6, 3.4), (-0.4, 1.8)):
            patch(m, -3.4, y, x - 1, y + 0.6, 0.2, M.text)
        buttons(m, -4.4, -n + 1.2, 4.4, -n + 3, ["owowow"], {"o": M.orange, "w": M.white}, 0.3, 0.7)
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
    return surfaces(p, white=("enamel", 0xD2D4D4), blue=("enamel", 0x5478C4), dark=("black", 0x1C2022), pink=("light", 0xD84A98, 0.7), violet=("light", 0x4A9AC0, 0.7), **more)


def monitor_desk():
    """A white bench with an open blue knee space, a keypad and a small monitor."""
    p = "lab-monitor-desk"
    M = lab_colors(p)
    keys = {"m": M.pink, "v": M.violet}
    m = Mesh(p)
    m.box((-9.8, -9.6, 12.4), (9.8, 9.6, 14.2), M.white, 0.25)
    block(m, (-9.8, -9.6, 0), (9.8, 9.6, 1.3), M.white)
    block(m, (-9.8, 8.4, 1.3), (9.8, 9.6, 12.4), M.white)
    block(m, (-9.8, -9.6, 1.3), (-8.6, 8.4, 12.4), M.white)
    block(m, (8.4, -9.6, 1.3), (9.8, 8.4, 12.4), M.white)
    with on(m, "front", -8.4):
        patch(m, -8.6, 1.3, 8.4, 12.4, 0.05, M.blue)
    m.f([m.v(q) for q in ((-8.6, -9.4, 1.36), (8.4, -9.4, 1.36), (8.4, 8.4, 1.36), (-8.6, 8.4, 1.36))], M.blue, smooth=False)
    with on(m, "left", 9.8):
        for x0, x1 in ((-8.4, -0.5), (0.5, 8.4)):
            patch(m, x0, 1.8, x1, 11.8, 0.06, M.dark)
    side_prism(m, [(2, 14.1), (9, 14.1), (9, 14.9), (2, 16.7)], -8, 1.6, M.white, 0.15)
    with slope(m, (9, 14.9), (2, 16.7)) as n:
        patch(m, -7.4, -n + 0.7, 1, n - 0.7, 0.08, M.dark)
        buttons(m, -7.2, -n + 0.9, 0.8, n - 0.9, ["mvmvm", "vmvmv", "mvmvm"], keys, 0.16, 0.66)
    block(m, (2.6, 3.4, 14.1), (7, 6.4, 15.4), M.white)
    side_prism(m, [(-6, 15.1), (-3.2, 15.1), (-4.4, 22.9), (-6.4, 22.9)], -0.4, 9.2, M.white, 0.25)
    with slope(m, (-3.2, 15.1), (-4.4, 22.9)) as n:
        patch(m, 0.6, -n + 0.9, 8.1, n - 0.8, 0.08, M.dark)
        buttons(m, 0.8, -n + 1.1, 7.9, n - 1, ["mm v", "vmmm", "m vm", "mmv "], keys, 0.16, 0.84)
    done(m)


def flask_desk():
    """A side cabinet with a flask on it, and a keypad on a shelf that sticks out."""
    p = "lab-flask-desk"
    M = lab_colors(p, top=("plastic", 0x4A3230), flask=("plastic", 0xDCE0E2))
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
        buttons(m, -10.7, -n + 1.5, -2.5, n - 4.3, ["mvmvm", "vmvmv", "mvmvm", "vmvmv"], {"m": M.pink, "v": M.violet}, 0.16, 0.66)
        patch(m, -10.4, n - 3, -2.8, n - 1, 0.1, M.top)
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
                 yellow=("light", 0xE7CF5D, 0.7), blue=("light", 0x309EFF, 0.7), white=("light", 0xE8E8E8, 0.6))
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

    def cell(i, low, high, u, t, U, T, mat, h=0.12):
        """A light on facet i: u runs along it, t up the slope."""
        (d, z), (D, Z) = low, high
        n = math.hypot(D - d, Z - z)

        def point(u, t):
            e, w = d + (D - d) * t + h * (Z - z) / n, z + (Z - z) * t + h * (d - D) / n
            a, b = at(i, e, w), at(i + 1, e, w)
            return tuple(lerp(q, r, u) for q, r in zip(a, b))
        put((point(u, t), point(U, t), point(U, T), point(u, T)), mat)

    for i in range(3):
        keys = ((11.4, 13.4), (6.4, 15.2))
        n = (6, 11, 6)[i]
        for j in range(n):
            cell(i, *keys, (j + 0.2) / n, 0.12, (j + 0.8) / n, 0.46, (M.blue, M.yellow)[(i + j) % 2])
            cell(i, *keys, (j + 0.2) / n, 0.56, (j + 0.8) / n, 0.9, (M.red, M.white, M.yellow)[(i + j) % 3])
        face = ((6.4, 17.6), (4.4, 24.5))
        for q, (u, U) in enumerate(((0.08, 0.46), (0.54, 0.92))):
            cell(i, *face, u, 0.14, U, 0.86, M.panel)
            kind = (i + q) % 3
            c = 5 if kind else 4
            w = (U - u) / c
            for j in range(c):
                if kind == 1:
                    cell(i, *face, u + w * (j + 0.25), 0.24, u + w * (j + 0.75), 0.76, M.blue, 0.2)
                else:
                    for t in (0.24, 0.56):
                        cell(i, *face, u + w * (j + 0.2), t, u + w * (j + 0.8), t + 0.2, M.yellow if kind else M.red, 0.2)
    done(m, size=1024 if part is None else 512)


HIDDEN = "back and far side"
MODELS = {
    "hooded-console": (partial(hooded_console, "hooded-console", "warm"), prop(["03F164", "03F165", "05F78", "33F5", "33F6"], HIDDEN)),
    "hooded-console-cool": (partial(hooded_console, "hooded-console-cool", "cool"), prop(["11F198", "11F199"], HIDDEN)),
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
