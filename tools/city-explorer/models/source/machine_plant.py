"""Larger plant and one-off machines: the power core, display stand, floor
intake, barrel machine, instrument tower, floor units, bed scanner, exam lamp
and treatment chair."""

from functools import partial

from machine_consoles import side_prism, slope
from machine_prop_parts import *

USES = ["machine_consoles.py", "machine_prop_parts.py"]


def sheet(m, points, mat):
    """A flat face that looks up."""
    m.f([m.v(q) for q in points], mat, smooth=False)


def rect(x0, y0, x1, y1, z):
    return ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))


def rings(m, rows, mat, cap=True):
    """Square rings, [(half width, height), ...], from the floor up."""
    ids = [[m.v((x * r, y * r, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in rows]
    m.grid(ids, mat, wrap=True, smooth=False)
    if cap:
        m.cap(ids[-1], mat)


def power_core():
    """A pale stone block with blue slots and grilles under a heap of broken fuel."""
    p = "stone-power-core"
    M = surfaces(p, slot=("enamel", 0x59829A), bar=("enamel", 0x305D92), grille=("black", 0x1C1810), crown=("black", 0x26282A))
    stone, fuel = f"{p}.stone.plate", f"{p}.fuel.plate"
    material(stone, 0xC2BEB6, 0.8, 0.0, grime=(0x8A8680, 0.35), grime_size=1.2, bevel=0.3)
    material(fuel, 0x66686A, 0.85, 0.1, grime=(0x2A2A2C, 0.5), grime_size=1.5, bevel=0.2)
    m = Mesh(p)
    rings(m, [(11.6, 0), (11.6, 21.6), (10.8, 22.6), (7, 22.9)], stone)
    for side in ("front", "back"):
        with on(m, side, 11.6):
            for x in (-5.9, 1.1, 8.1):
                patch(m, x - 0.6, 2.4, x + 0.6, 19.6, 0.06, M.slot)
    for side in ("left", "right"):
        with on(m, side, 11.6):
            patch(m, -11.2, 0.4, 11.2, 21.2, 0.05, M.grille)
            for x in (-8.1, -1.1, 5.9):
                plate(m, x - 1.4, 2, x + 1.4, 19.8, 0.3, M.slot)
                patch(m, x - 0.5, 2.4, x + 0.5, 19.4, 0.36, M.bar)
    block(m, (-6.6, -6.6, 22.8), (6.6, 6.6, 27.3), M.crown)
    for side in FACES:
        with on(m, side, 6.6):
            for i in range(5):
                plate(m, -6.5 + i * 2.65, 22.9, -4.4 + i * 2.65, 27.4, 0.5, M.bar if i % 2 else M.slot)
    for x, y, r, h, turn in ((-3.2, 3, 3.4, 28.8, 0), (3, 3.3, 3.2, 28.4, 1), (3.3, -2.8, 3.3, 29, 0.4), (-3, -3.3, 3.2, 28.6, 0.9), (0.2, 0, 3.8, 29.3, 0.2)):
        low, top = ([m.v((x + r * k * cos(i * TAU / 6 + turn + t), y + r * k * sin(i * TAU / 6 + turn + t), z)) for i in range(6)] for k, t, z in ((1, 0, 27.2), (0.6, 0.4, h)))
        m.grid([low, top], fuel, wrap=True, smooth=False)
        m.cap(top, fuel)
    done(m)


def display_stand(p, flip):
    """A wall with a wing, lit windows and a brown cornice."""
    M = surfaces(p, base=("enamel", 0x514C44), plinth=("enamel", 0x5C78C8), body=("enamel", 0x6590A8), frieze=("enamel", 0x5C7CB4), cornice=("enamel", 0x55513C),
                 dark=("black", 0x202020), pane=("lens", 0x305D92), orange=("plastic", 0xBA6128), blue=("plastic", 0x2861D3), white=("plastic", 0xE0E0E0),
                 stud=("chrome", 0x9AB4D8), lamp=("light", 0xE8D8B0, 0.8))
    k = -1 if flip else 1
    m = Mesh(p)

    def span(a, b):
        return sorted((k * a, k * b))

    def wall(a, y0, z0, b, y1, z1, mat, under=False):
        x0, x1 = span(a, b)
        block(m, (x0, -y1, z0), (x1, -y0, z1), mat, under)
    for z0, z1, out, mat in ((0, 4.3, 0.7, M.base), (4.2, 7.9, 0.4, M.plinth), (7.8, 19.7, -0.2, M.body), (19.6, 24.3, 0.3, M.frieze), (24.2, 29, 0.8, M.cornice)):
        over = z0 > 15
        wall(-11.3 - out * 0.4, -7.4 - out * 0.4, z0, 11.3 + out * 0.4, -2.8 + out, z1, mat, over)
        wall(-7 - out, -2.9 + out, z0, -1.6 + out, 7 + out, z1, mat, over)
    # The wing's broad sides: a window with rows of goods, and a plain one behind.
    for x, s, goods in ((-1.8, 1, ["obwbo", "bbowb", "owbbo"]), (-6.8, -1, None)):
        near = s * k > 0
        with on(m, "left" if near else "right", abs(x) if s > 0 and k > 0 or s < 0 and k > 0 else abs(x)):
            # The left side of the wing stands at -x, so step back across the middle.
            m.xf = m.xf @ Matrix.Translation((0, 0, -2 * abs(x) if (k * x > 0) != near else 0))
            a, b = (-6.2, 2) if near else (-2, 6.2)
            patch(m, a, 8.8, b, 18.8, 0.08, M.dark if goods else M.pane)
            if goods:
                buttons(m, a + 0.4, 9.2, b - 0.4, 18.4, goods, {"o": M.orange, "b": M.blue, "w": M.white}, 0.16, 0.8)
            for i in range(3):
                m.lathe([(0, 0.6), (0.9, 0.45), (0.9, 0)], M.stud, axis="z", at=(a + 1.2 + i * 2.9, 21.8, 0), sides=6, caps=False, flow=1)
    with on(m, "front", 6.8):
        x0, x1 = span(-6, -2.6)
        patch(m, x0, 8.8, x1, 18.6, 0.08, M.orange)
        patch(m, x0 + 0.6, 9.8, x1 - 0.6, 13.7, 0.14, M.dark)
    with on(m, "front", -3):
        for a, b, mat in ((-0.6, 2.4, M.orange), (4.6, 10.4, M.pane)):
            x0, x1 = span(a, b)
            patch(m, x0, 8.8, x1, 18.6, 0.08, mat)
    for x, y in ((-4.3, 7.6), (9.8, -2.2)):
        wall(x - 1.6, y - 0.6, 24.8, x + 1.6, y + 0.35, 27.8, M.lamp, True)
    done(m)


def floor_intake():
    """A tray between curved fins, a rounded housing with a louvered slope, and
    two low ridges behind it. It lies across two tiles."""
    p = "floor-intake"
    M = surfaces(p, shell=("steel", 0x80888E), light=("steel", 0xA2AEAE), dark=("black", 0x33373A), ridge=("steel", 0x717986))
    W = 6.9
    m = Mesh(p)
    block(m, (-W, -18, 0), (W, -7, 1.6), M.shell)
    block(m, (-W, -19.6, 0), (W, -18, 2.6), M.light)
    side_prism(m, [(7, 0), (7, 13.4), (5.6, 14.7), (-4, 14.7), (-6.5, 13.4), (-13, 3.3), (-13, 0)], -W, W, M.shell, 0.25)
    with on(m, "front", 7):
        patch(m, -5.4, 1.9, 5.4, 12.6, 0.06, M.dark)
    block(m, (-4.4, 13, 0), (4.4, 20, 0.8), M.dark)
    for s in (-1, 1):
        side_prism(m, [(-13, 0), (-13, 3.3), (-22.6, 1), (-22.6, 0)], s * 4.4, s * W, M.ridge)
        with on(m, "left" if s > 0 else "right", W):
            for i in range(4):
                x = -s * (i * 1.7 - 4.4)
                patch(m, x - 0.4, 2.2, x + 0.4, 11.4 - i * 0.9, 0.06, M.dark)
    for x0, x1 in ((-W, -5.6), (-0.6, 0.6), (5.6, W)):
        side_prism(m, [(7, 1.6), (7, 13.4), (9.6, 12.8), (13, 8.8), (16.4, 2.6), (16.6, 1.6)], x0, x1, M.light)
    # Louvers on the slope behind the housing.
    turn = math.atan2(13.4 - 3.3, 6.5)
    with on(m, "back", 9.75, tilt=math.degrees(pi / 2 - turn), up=8.35):
        for i in range(5):
            plate(m, -6.4, -5.4 + i * 2.2, 6.4, -4.2 + i * 2.2, 0.8, M.light)
    done(m)


def barrel_machine(p, shell, glow):
    """Two end plates hold a drum with a screen over a basin of blue bulbs."""
    M = surfaces(p, shell=("enamel", shell), cheek=("enamel", 0x7CA0D4), deep=("enamel", 0x305D92), grid=("plastic", 0x344171), glow=("light", glow, 0.6),
                 green=("light", 0x38AA9A, 0.7), bulb=("plastic", 0x4AA4F4))
    m = Mesh(p)
    for s in (-1, 1):
        side_prism(m, [(-5.6, 0), (5.6, 0), (5.6, 2.6), (4.4, 4.9), (4.4, 20.2), (2.8, 22.2), (-1.8, 22.7), (-2.4, 25.5), (-5, 25.8), (-5.6, 24.5)], s * 9.6, s * 11.5, M.shell, 0.2)
        with on(m, "left" if s > 0 else "right", 11.5):
            patch(m, -3.4, 4.9, 3.4, 19, 0.05, M.cheek)
            patch(m, -2.6, 9, 2.6, 18, 0.1, M.grid)
    block(m, (-9.7, 3.6, 0), (9.7, 5.4, 21), M.deep)
    m.lathe([(-9.7, 4.3), (9.7, 4.3)], M.cheek, axis="x", at=(0, -0.6, 17), sides=14)
    # The screen lies on the drum's upper front.
    with on(m, "front", 0.6, tilt=45, up=17):
        plate(m, -7, -1.8, 7, 1.8, 4.4, M.deep, sink=-3)
        patch(m, -6.4, -1.4, 6.4, 1.4, 4.45, M.glow)
        for i in range(6):
            patch(m, -5 + i * 1.8, -0.7, -3.8 + i * 1.8, 0.7, 4.52, M.green if i % 3 else M.deep)
    block(m, (-9.7, -2.6, 8.5), (9.7, 3.7, 9.8), M.shell, True)
    side_prism(m, [(-3.7, 0), (5, 0), (5.4, 1.3), (5, 4.9), (2, 6.5), (-3.7, 6.5)], -9.7, 9.7, M.cheek)
    for i in range(4):
        m.lathe([(5.2, 1.7), (7.2, 1.4), (8.2, 0.7), (8.3, 0)], M.bulb, axis="z", at=(-6.9 + i * 4.6, -2.6, 0), sides=8, caps=False, flow=1)
    done(m)


def instrument_tower():
    """Two towers joined by a lower console."""
    p = "twin-instrument-tower"
    M = surfaces(p, shell=("enamel", 0x7F9CD2), deep=("enamel", 0x516979), white=("light", 0xC3DBEB, 0.6), pink=("light", 0xDF75BA, 0.7), glow=("light", 0x8AAEDB, 0.6),
                 amber=("light", 0xE7CF5D, 0.7), green=("light", 0x41A878, 0.7))
    m = Mesh(p)
    for s in (-1, 1):
        a, b = sorted((s * 5.4, s * 11.6))
        m.box((a, -5.6, 0), (b, 5.6, 20.2), M.shell, 0.5)
        with on(m, "front", 5.6):
            plate(m, a + 0.9, 12.6, b - 0.9, 18.4, 0.3, M.shell)
            patch(m, a + 1.3, 13, b - 1.3, 18, 0.36, M.white)
            plate(m, a + 0.9, 6, b - 0.9, 11.6, 0.3, M.deep)
            patch(m, a + 1.6, 7.4, b - 1.6, 10.2, 0.36, M.glow)
            patch(m, a + 1, 2, a + 2.4, 3.9, 0.08, M.amber)
            patch(m, b - 2.6, 2, b - 1.2, 3.9, 0.08, M.pink)
    block(m, (-5.5, -2.6, 0), (5.5, 5.4, 9.2), M.deep)
    side_prism(m, [(-5.4, 9.1), (3.4, 9.1), (4.2, 10.8), (3.4, 12.7), (-1, 16.3), (-5.4, 16.3)], -5.5, 5.5, M.shell)
    with slope(m, (3.4, 12.7), (-1, 16.3)) as n:
        buttons(m, -4.6, -n + 0.4, 4.6, n - 0.4, ["gwgpg", "pggwg"], {"g": M.green, "w": M.white, "p": M.pink}, 0.1, 0.7)
    with on(m, "front", 2.6):
        buttons(m, -4.4, 1.6, 4.4, 8.4, ["gg g", "a gp"], {"g": M.green, "a": M.amber, "p": M.pink}, 0.08, 0.6)
    done(m)


def floor_unit(p, h):
    """A dark unit with paneled sides. Units join into larger platforms."""
    M = surfaces(p, side=("black", 0x2E1D16), trim=("black", 0x453A32), panel=("black", 0x17110D), rim=("steel", 0xC7CBC7))
    top = f"{p}.top.plate"
    material(top, 0x302D2A, 0.85, 0.0, bevel=0)
    E = 11.95
    m = Mesh(p)
    block(m, (-E, -E, 0), (E, E, h), M.side)
    sheet(m, rect(-E, -E, E, E, h + 0.03), top)
    for side in FACES:
        with on(m, side, E):
            patch(m, -10.4, 1.2, 10.4, h - 1.2, 0.02, M.trim)
            patch(m, -9.8, 1.8, 9.8, h - 1.8, 0.04, M.panel)
    # A bright strip runs along the two back edges.
    block(m, (-E, E - 0.9, h), (E, E, h + 1.1), M.rim)
    block(m, (-E, -E, h), (-E + 0.9, E - 0.9, h + 1.1), M.rim)
    done(m, size=256)


def scanner(p, part):
    """The scanner is three units in a row: a control desk, a bed and a cabinet.
    Any of them can stand alone, so each closes its own ends."""
    white = dict(white=("enamel", 0xC7CBC7), dark=("black", 0x222828))
    m = Mesh(p)
    if part == "bed":
        M = surfaces(p, **white, brown=("enamel", 0x3A1E14))
        pad = f"{p}.pad.suit"
        material(pad, 0x696971, 0.85, 0.0, bevel=0.2)
        block(m, (-10.6, -11.9, 4.9), (10.6, 11.9, 9.1), M.brown, True)
        m.box((-11, -11.9, 9.1), (11, 10.5, 11.1), pad, 0.4)
        block(m, (-11.4, 10.4, 9.1), (11.4, 11.9, 14.7), M.white, True)
        for y in (6.8, -9.4):
            for s in (-1, 1):
                lo, hi = sorted((s * 6, s * 9.4))
                block(m, (lo, y, 0), (hi, y + 2.6, 5), M.dark)
        return done(m)
    M = surfaces(p, **white, yellow=("light", 0xD8B838, 0.7), **(dict(red=("light", 0xC82A1C, 0.7)) if part == "desk" else dict(gray=("enamel", 0x8A8A88), blue=("lens", 0x4A9AC8))))
    desk, Z = part == "desk", 11.8
    block(m, (-11.4, -7.6 if desk else -11.4, 0), (11.4, 11.9, Z), M.white)
    for side in ("left", "right"):
        with on(m, side, 11.4):
            for y0, y1 in ((0.8, 5.5), (6.2, 11)):
                for x in (-7.2, 2.4) if desk and side == "left" else (-11, -1.4) if desk else (-11, 0.4):
                    w = 9 if desk else 10.6
                    plate(m, x, y0, x + w, y1, 0.35, M.white)
                    patch(m, x + 1, y0 + 0.7, x + w - 1, y1 - 0.7, 0.4, M.dark)

    def hood(y):
        """A rounded monitor with a yellow screen that looks along the bed."""
        side_prism(m, [(y - 4.6, Z - 0.1), (y + 3.2, Z - 0.1), (y + 4, Z + 2), (y + 1, Z + 8.8), (y - 3, Z + 9.8), (y - 4.6, Z + 7.2)], -7, 4.6, M.white, 0.35)
        with slope(m, (y + 4, Z + 2), (y + 1, Z + 8.8)) as n:
            patch(m, -5.8, -n + 0.8, 3.4, n - 0.8, 0.08, M.dark)
            patch(m, -4.8, -n + 1.6, 1.4, n - 1.6, 0.16, M.yellow)
    if desk:
        for x in (-11.4, -2.2, 7):
            block(m, (x, -11.2, 0), (x + 4.4, -7.6, 9.4), M.white)
        with on(m, "front", 7.6):
            patch(m, -7, 0.4, -2.2, 9, 0.05, M.dark)
            patch(m, 2.2, 0.4, 7, 9, 0.05, M.dark)
        side_prism(m, [(2.4, 11.7), (2.4, 14.7), (11.7, 11.4), (11.7, 9.4), (7.6, 9.4)], -11.6, 11.6, M.white, 0.15)
        with slope(m, (11.7, 11.4), (2.4, 14.7)) as n:
            patch(m, -10.8, -n + 0.7, 10.8, n - 0.6, 0.08, M.dark)
            buttons(m, -10.4, -n + 1, 10.4, n - 0.9, ["ryrryrryry", "rryryyrryr", "yrryrryrry"], {"r": M.red, "y": M.yellow}, 0.16, 0.62)
        hood(-4)
    else:
        with on(m, "front", 11.4):
            for i in range(5):
                plate(m, -10 + i * 4.3, 1, -7.4 + i * 4.3, 10.8, 0.25, M.gray)
                patch(m, -9.4 + i * 4.3, 2, -8 + i * 4.3, 9.8, 0.3, M.dark)
        hood(2)
        sheet(m, rect(5.6, 4, 10.4, 9, Z + 0.06), M.blue)
    done(m)


def exam_lamp():
    """A five-legged foot, a jointed arm and a tilted dish."""
    p = "exam-lamp"
    M = surfaces(p, arm=("enamel", 0x758ECF), joint=("chrome", 0xDBDFE7), dish=("enamel", 0xD7D7DB), glow=("light", 0xEFEFE8, 0.8), grip=("plastic", 0xBA6128))
    B = -6.8
    m = Mesh(p)
    for i in range(5):
        a = -(i + 0.25) * TAU / 5
        x, y = B + 8.2 * cos(a), 8.2 * sin(a)
        m.tube([(B, 0, 2.4), (x, y, 1.3), (x, y, 0.1)], lambda t: 1.0 - 0.3 * t, M.arm, sides=6)
    m.tube([(B, 0, 1.3), (B, 0, 8.8)], 1.0, M.arm, sides=8)
    m.ball((B, 0, 9.3), 1.7, M.joint, sides=10, rings=6)
    m.tube([(B, 0, 9.8), (-8.6, 0, 17.3)], 0.85, M.arm, sides=8)
    m.tube([(-8.6, 0, 17.3), (0.4, 0, 27.4), (2.6, 0, 24.4)], 0.85, M.arm, sides=8)
    m.ball((-8.6, 0, 17.4), 1.6, M.joint, sides=10, rings=6)
    m.ball((0.4, 0, 27.4), 1.3, M.joint, sides=8, rings=5)
    # The dish opens outward and down; its focusing grip sits in the middle.
    m.xf = Matrix.Translation((3, 0, 21.8)) @ Matrix.Rotation(math.radians(-72), 4, "Z") @ Matrix.Rotation(math.radians(90 + 8), 4, "Y")
    m.lathe([(-1.4, 0), (-0.9, 2.9), (0.9, 5.5), (2.2, 5.8), (2.4, 5.3), (1.3, 4.6, M.glow), (0.5, 0)], M.dish, axis="z", sides=18, caps=False, flow=1)
    m.tube([(0, 0, 0.4), (0, 0, 4.6)], 0.7, M.grip, sides=8)
    m.xf = Matrix()
    done(m)


def treatment_chair():
    """A tubular chair on a stepped plate, with a lamp and three hoses."""
    p = "treatment-chair"
    M = surfaces(p, frame=("enamel", 0x59829A), dark=("black", 0x202020), red=("plastic", 0xCB1C0C), pole=("enamel", 0x495D55), hose=("rubber", 0xBE8651),
                 white=("plastic", 0xB4C0C4), glow=("light", 0xF0DCB0, 0.8))
    pad = f"{p}.pad.hide"
    material(pad, 0x82281C, 0.5, 0.0, bevel=0.2)
    m = Mesh(p)
    m.box((-6.6, -8.4, 0), (6.6, 6.4, 1.6), M.frame, 0.4)
    sheet(m, rect(-5.4, -7.4, 5.4, 5, 1.66), M.dark)
    block(m, (-2.6, -6.8, 1.6), (2.6, -2.6, 2.6), M.red)
    for s in (-1, 1):
        x = s * 5
        m.tube([(x, 4.6, 1.5), (x, 4.6, 21.2)], 0.7, M.frame, sides=8)
        m.tube([(x, -3.8, 1.5), (x, -3.8, 14.4)], 0.6, M.frame, sides=8)
        m.tube([(x, 4.6, 8.8), (x, -3.8, 8.8)], 0.5, M.frame, sides=6)
        m.box((x - 1, -5, 14.4), (x + 1, 4.4, 15.5), M.frame, 0.25)
    m.box((-4.6, -4.2, 9.1), (4.6, 4.4, 10.8), pad, 0.4)
    for z0, z1 in ((12.1, 15.7), (16.7, 20.6)):
        m.box((-4.6, 3.8, z0), (4.6, 5, z1), pad, 0.3)
    m.tube([(4.6, 5.4, 19.6), (4.6, 5.4, 27.6), (4, 4.9, 28.6), (2, 4, 28.4), (1.2, 3.4, 27.2)], 0.4, M.pole, sides=6)
    m.lathe([(24.6, 0), (24.5, 2.1), (24.4, 2.3, M.frame), (26.1, 1.6, M.frame), (27.8, 0.6, M.frame), (27.9, 0)], M.glow, axis="z", at=(1.2, 3.4, 0), sides=12, caps=False, flow=1)
    m.tube([(-5.2, 4.4, 20.6), (-7.2, 3, 21.6), (-8, 0, 20.6), (-7.6, -2.6, 16.3), (-5.6, -3.4, 15)], 0.35, M.hose, sides=6)
    for y in (4, 1.4, -1.2):
        m.tube([(5, y, 7.2), (7.2, y, 7.2), (8.8, y, 4.9), (9.2, y, 0.3)], 0.75, M.white, sides=8)
    done(m)


BACKS = "back and far side"
MODELS = {
    "stone-power-core": (power_core, prop(["01F92"], BACKS)),
    "display-stand": (partial(display_stand, "display-stand", False), prop(["02F128", "03F137", "05F70"], BACKS)),
    "display-stand-mirrored": (partial(display_stand, "display-stand-mirrored", True), prop(["02F129"], BACKS)),
    "floor-intake": (floor_intake, prop(["02F92", "02F93", "05F171", "05F172"], "far side")),
    "blue-barrel-machine": (partial(barrel_machine, "blue-barrel-machine", 0x6590B0, 0x2479FF), prop(["04F85", "27F49"], BACKS)),
    "blue-barrel-machine-gray": (partial(barrel_machine, "blue-barrel-machine-gray", 0x516979, 0x758ECF), prop(["21F29"], BACKS)),
    "twin-instrument-tower": (instrument_tower, prop(["04F83", "04F84"], BACKS)),
    "dark-floor-unit": (partial(floor_unit, "dark-floor-unit", 7.5), prop(["28F154"], "back")),
    "dark-floor-unit-tall": (partial(floor_unit, "dark-floor-unit-tall", 17.3), prop(["28F155"], "back")),
    "bed-scanner-desk": (partial(scanner, "bed-scanner-desk", "desk"), prop(["03F170", "05F47"], BACKS)),
    "bed-scanner-bed": (partial(scanner, "bed-scanner-bed", "bed"), prop(["03F171", "05F48"], BACKS)),
    "bed-scanner-cabinet": (partial(scanner, "bed-scanner-cabinet", "cabinet"), prop(["03F172", "05F49"], BACKS)),
    "exam-lamp": (exam_lamp, prop(["02F132"], "none")),
    "treatment-chair": (treatment_chair, prop(["03F210"], "back")),
}
